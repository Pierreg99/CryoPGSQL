import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from cryopgsql.engine import Engine
from cryopgsql.storage import PersistentEngine
from cryopgsql.formatter import format_sql

class SQLCompletionTests(unittest.TestCase):
    def fixture(self):
        rows=[(1,"a",2),(2,"a",None),(3,"a",2),(4,"b",8),(5,None,3),(6,None,None)]
        e=Engine();e.create("t",["id","g","v"])
        for row in rows:e.insert("t",row)
        return e,rows

    def test_select_differential(self):
        e,rows=self.fixture()
        queries=[
            ("SELECT DISTINCT g,v FROM t ORDER BY 1,2 LIMIT 3 OFFSET 1",()),
            ("SELECT g,COUNT(*) FROM t GROUP BY g HAVING COUNT(*) >= ? ORDER BY 1",(2,)),
            ("SELECT g FROM t WHERE g = ? GROUP BY g HAVING SUM(v) > ?",("a",3)),
            ("SELECT g,SUM(v) FROM t GROUP BY g HAVING SUM(v) <> ? ORDER BY 1",(4,)),
            ("SELECT COUNT(*) FROM t HAVING COUNT(*) = ?",(6,)),
            ("SELECT g,COUNT(v) FROM t GROUP BY g HAVING COUNT(v) > ? ORDER BY 1 LIMIT 2 OFFSET 10",(0,)),
            ("SELECT DISTINCT g FROM t ORDER BY g LIMIT 0 OFFSET 2",()),
            ("SELECT g FROM t GROUP BY g HAVING g = ?",(None,))
        ]
        with closing(sqlite3.connect(":memory:")) as c:
            c.execute("CREATE TABLE t(id,g,v)");c.executemany("INSERT INTO t VALUES (?,?,?)",rows)
            for sql,params in queries:
                with self.subTest(sql=sql,params=params):
                    self.assertEqual(e.select(sql,params)[1],c.execute(sql,params).fetchall())
                    self.assertEqual(c.execute(format_sql(sql),params).fetchall(),c.execute(sql,params).fetchall())

    def test_invalid_select(self):
        e,_=self.fixture()
        for sql,params in [("SELECT v FROM t HAVING v > ?",(1,)),("SELECT g FROM t GROUP BY g HAVING v = ?",(2,)),
                           ("SELECT v FROM t LIMIT 1 OFFSET -1",()),("SELECT v FROM t LIMIT 1 OFFSET 10001",()),
                           ("SELECT g FROM t GROUP BY g HAVING COUNT(*) > ?",())]:
            with self.subTest(sql=sql),self.assertRaises(ValueError):e.select(sql,params)

    def test_write_differential_and_index_rebuild(self):
        e,rows=self.fixture();e.create_index("t","g");e.create_index("t","id")
        with closing(sqlite3.connect(":memory:")) as c:
            c.execute("CREATE TABLE t(id,g,v)");c.executemany("INSERT INTO t VALUES (?,?,?)",rows)
            for sql,params in [("UPDATE t SET g=?,v=? WHERE id=?",("z",7,1)),("DELETE FROM t WHERE g=?",("a",)),("DELETE FROM t WHERE g=?",(None,)),("UPDATE t SET id=? WHERE g=?",(9,"b"))]:
                self.assertEqual(e.execute_write(sql,params),c.execute(sql,params).rowcount)
                for q,p in [("SELECT * FROM t ORDER BY id",()),("SELECT id FROM t WHERE g=? ORDER BY id",("z",)),("SELECT g FROM t WHERE id=?",(9,))]:
                    self.assertEqual(e.select(q,p)[1],c.execute(q,p).fetchall())

    def test_write_validation_atomic(self):
        e,_=self.fixture();e.create_index("t","id")
        before=e.select("SELECT * FROM t ORDER BY id")[1]
        for sql,params in [("DELETE FROM t",()),("UPDATE t SET v=?",(9,)),("UPDATE t SET v=?,v=? WHERE id=?",(1,2,3)),("UPDATE t SET missing=? WHERE id=?",(1,2)),("UPDATE t SET v=? WHERE id=?",(float("nan"),1)),("DELETE FROM t WHERE id=?; SELECT * FROM t",(1,))]:
            with self.subTest(sql=sql),self.assertRaises(ValueError):e.execute_write(sql,params)
        self.assertEqual(e.select("SELECT * FROM t ORDER BY id")[1],before)

    def test_persistent_dml_rollback_checkpoint(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"db.wal"
            with PersistentEngine(path) as db:
                with db.transaction():
                    db.create("t",["id","v"]);db.insert("t",(1,10));db.insert("t",(2,20));db.create_index("t","v")
                with self.assertRaises(RuntimeError):db.execute_write("DELETE FROM t WHERE id=?",(1,))
                db.begin();db.execute_write("UPDATE t SET v=? WHERE id=?",(99,1));db.rollback()
                self.assertEqual(db.select("SELECT id FROM t WHERE v=?",(10,))[1],[(1,)])
                with db.transaction():
                    db.execute_write("UPDATE t SET v=? WHERE id=?",(30,1));db.execute_write("DELETE FROM t WHERE id=?",(2,))
                before=path.stat().st_size;db.checkpoint()
                self.assertLess(path.stat().st_size,before)
            with PersistentEngine(path) as db:
                self.assertEqual(db.select("SELECT id FROM t WHERE v=?",(30,))[1],[(1,)])
                self.assertEqual(db.select("SELECT * FROM t")[1],[(1,30)])

class CrashCompletionTests(unittest.TestCase):
    def seed(self,path):
        with PersistentEngine(path) as db:
            with db.transaction():db.create("t",["id"]);db.insert("t",(1,))
            with db.transaction():db.insert("t",(2,))

    def crash(self,path,script,code):
        proc=subprocess.run([sys.executable,"-c",script,str(path)],timeout=30,capture_output=True)
        self.assertEqual(proc.returncode,code,proc.stderr.decode(errors="replace"))
        with self.assertRaises(FileExistsError):PersistentEngine(path)
        # Only the just-exited test child owned this disposable lock.
        path.with_name(path.name+".lock").unlink()

    def test_process_exit_after_atomic_replace(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"db.wal";self.seed(path);before=path.stat().st_size
            script="""import os,sys
from unittest.mock import patch
from cryopgsql.storage import PersistentEngine
db=PersistentEngine(sys.argv[1])
real_replace=os.replace
def replace_then_exit(src,dst):
    real_replace(src,dst)
    os._exit(51)
with patch('cryopgsql.storage.os.replace',side_effect=replace_then_exit):
    db.checkpoint()
"""
            self.crash(path,script,51)
            self.assertLess(path.stat().st_size,before)
            with PersistentEngine(path) as db:
                self.assertEqual(db.select("SELECT * FROM t ORDER BY id")[1],[(1,),(2,)])
                with db.transaction():db.insert("t",(3,))
            with PersistentEngine(path) as db:self.assertEqual(db.select("SELECT * FROM t ORDER BY id")[1],[(1,),(2,),(3,)])

    def test_process_exit_during_partial_frame_write(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"db.wal";self.seed(path);before=path.stat().st_size
            script="""import os,sys
from cryopgsql.storage import PersistentEngine,HEADER
db=PersistentEngine(sys.argv[1])
db.begin();db.insert('t',(3,))
class Torn:
    def __init__(self,f):self.f=f
    def __getattr__(self,name):return getattr(self.f,name)
    def write(self,data):
        self.f.write(data[:HEADER.size+3])
        self.f.flush()
        os.fsync(self.f.fileno())
        os._exit(52)
db._file=Torn(db._file)
db.commit()
"""
            self.crash(path,script,52)
            self.assertGreater(path.stat().st_size,before)
            with PersistentEngine(path) as db:
                self.assertEqual(path.stat().st_size,before)
                self.assertEqual(db.select("SELECT * FROM t ORDER BY id")[1],[(1,),(2,)])

    def test_process_exit_after_commit_fsync(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"db.wal";self.seed(path)
            script="""import os,sys
from unittest.mock import patch
from cryopgsql.storage import PersistentEngine
db=PersistentEngine(sys.argv[1])
db.begin();db.insert('t',(3,))
real_fsync=os.fsync
def sync_then_exit(fd):
    real_fsync(fd)
    os._exit(53)
with patch('cryopgsql.storage.os.fsync',side_effect=sync_then_exit):
    db.commit()
"""
            self.crash(path,script,53)
            with PersistentEngine(path) as db:
                self.assertEqual(db.select("SELECT * FROM t ORDER BY id")[1],[(1,),(2,),(3,)])
