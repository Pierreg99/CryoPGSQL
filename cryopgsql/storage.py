"""Experimental WAL-only persistence, one trusted local writer/session.

Every committed record is a full logical snapshot. Idle checkpoint available. No multiwriter,
network filesystem or power-loss certification. A stale lock requires explicit
operator recovery after confirming the prior process is dead.
"""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import struct
import tempfile
from .engine import Engine

MAGIC = b"SQL-OM-WAL-1\n"
HEADER = struct.Struct(">I32s")
MAX_FRAME = 16 * 1024 * 1024
MAX_WAL = 64 * 1024 * 1024

class CorruptWAL(ValueError):
    pass

def serialize(engine):
    return json.dumps({
        "tables": {name: {"columns": columns, "rows": rows}
                   for name,(columns,rows) in engine.tables.items()},
        "indexes": [list(key) for key in engine._indexes]
    },sort_keys=True,ensure_ascii=True,allow_nan=False,separators=(",",":")).encode("utf-8")

def restore(payload):
    try:
        data=json.loads(payload)
        if set(data) != {"tables","indexes"}:
            raise ValueError("Invalid snapshot keys")
        e=Engine()
        for name, table in data["tables"].items():
            e.create(name,table["columns"])
            for row in table["rows"]:
                e.insert(name,row)
        for table,column in data["indexes"]:
            e.create_index(table,column)
        return e
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as exc:
        raise CorruptWAL("Invalid snapshot") from exc

class PersistentEngine:
    def __init__(self, path):
        self.path=Path(path).resolve()
        self.lock=self.path.with_name(self.path.name+".lock")
        self._closed=False
        self._poisoned=False
        self._active=False
        self._engine=Engine()
        self._file=None
        fd=os.open(self.lock,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        os.close(fd)
        try:
            if not self.path.exists():
                fd=os.open(self.path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
                with os.fdopen(fd,"wb") as initial:
                    initial.write(MAGIC)
                    initial.flush()
                    os.fsync(initial.fileno())
                if os.name == "posix":
                    directory=os.open(self.path.parent,os.O_RDONLY)
                    try:
                        os.fsync(directory)
                    finally:
                        os.close(directory)
            self._file=self.path.open("r+b")
            self._recover()
        except BaseException:
            self.close()
            raise

    def _recover(self):
        f=self._file
        if os.fstat(f.fileno()).st_size > MAX_WAL or f.read(len(MAGIC)) != MAGIC:
            raise CorruptWAL("Invalid or oversized WAL")
        while True:
            start=f.tell()
            header=f.read(HEADER.size)
            if not header:
                break
            if len(header)<HEADER.size:
                self._truncate_tail(start)
                break
            size,digest=HEADER.unpack(header)
            if not 0<size<=MAX_FRAME:
                raise CorruptWAL("Invalid frame size")
            payload=f.read(size)
            if len(payload)<size:
                self._truncate_tail(start)
                break
            if hashlib.sha256(payload).digest()!=digest:
                raise CorruptWAL("Snapshot checksum mismatch")
            self._engine=restore(payload)

    def _truncate_tail(self, offset):
        self._file.seek(offset)
        self._file.truncate()
        self._file.flush()
        os.fsync(self._file.fileno())

    def _check(self):
        if self._closed or self._poisoned:
            raise RuntimeError("Storage unavailable; close and recover")

    def _write(self):
        self._check()
        if not self._active:
            raise RuntimeError("Explicit transaction required")

    def begin(self):
        self._check()
        if self._active:
            raise RuntimeError("Nested transactions unsupported")
        self._engine.begin()
        self._active=True

    def create(self, name, columns):
        self._write()
        self._engine.create(name,columns)

    def insert(self, name, values):
        self._write()
        self._engine.insert(name,values)

    def create_index(self, table, column):
        self._write()
        self._engine.create_index(table,column)

    def execute_write(self, sql, params=()):
        self._write()
        return self._engine.execute_write(sql,params)

    def select(self, sql, params=()):
        self._check()
        return self._engine.select(sql,params)

    def schema(self):
        self._check()
        return self._engine.schema()

    def rollback(self):
        self._write()
        self._engine.rollback()
        self._active=False

    def commit(self):
        self._write()
        try:
            payload=serialize(self._engine)
            f=self._file
            f.seek(0,os.SEEK_END)
            if len(payload)>MAX_FRAME or f.tell()+HEADER.size+len(payload)>MAX_WAL:
                raise ValueError("WAL budget exceeded")
        except BaseException:
            self.rollback()
            raise
        frame=HEADER.pack(len(payload),hashlib.sha256(payload).digest())+payload
        try:
            if f.write(frame)!=len(frame):
                raise OSError("Short WAL write")
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            # Commit outcome may be ambiguous. Do not retry or continue on this handle.
            self._poisoned=True
            self._engine.rollback()
            self._active=False
            raise
        self._engine.commit()
        self._active=False

    @contextmanager
    def transaction(self):
        self.begin()
        try:
            yield self
        except BaseException:
            self.rollback()
            raise
        else:
            self.commit()

    def checkpoint(self):
        """Compact committed state via same-directory atomic replacement.
        On ambiguous I/O failure poison the handle; reopen to recover.
        """
        self._check()
        if self._active:
            raise RuntimeError("Checkpoint requires idle transaction state")
        payload=serialize(self._engine)
        if not 0<len(payload)<=MAX_FRAME:
            raise ValueError("Checkpoint budget exceeded")
        frame=MAGIC+HEADER.pack(len(payload),hashlib.sha256(payload).digest())+payload
        fd,name=tempfile.mkstemp(prefix=".sqlom-checkpoint-",dir=self.path.parent)
        try:
            with os.fdopen(fd,"wb") as target:
                if target.write(frame)!=len(frame):
                    raise OSError("Short checkpoint write")
                target.flush()
                os.fsync(target.fileno())
            self._file.close()
            self._file=None
            os.replace(name,self.path)
            if os.name=="posix":
                directory=os.open(self.path.parent,os.O_RDONLY)
                try:
                    os.fsync(directory)
                finally:
                    os.close(directory)
            self._file=self.path.open("r+b")
            self._file.seek(0,os.SEEK_END)
        except BaseException:
            self._poisoned=True
            raise
        finally:
            Path(name).unlink(missing_ok=True)

    def close(self):
        if self._closed:
            return
        self._closed=True
        try:
            if self._active:
                self._engine.rollback()
                self._active=False
            if self._file is not None:
                self._file.close()
        finally:
            self.lock.unlink(missing_ok=True)

    def __enter__(self):
        self._check()
        return self

    def __exit__(self, *exc):
        self.close()
