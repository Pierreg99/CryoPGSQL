import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
from cryopgsql.engine import Engine
from cryopgsql.storage import PersistentEngine, CorruptWAL, HEADER

class RelationalTests(unittest.TestCase):
    def fixture(self):
        e=Engine()
        e.create("t",["g","v"])
        rows=[("a",2),("a",None),("a",4),("b",8),(None,3),(None,None)]
        for row in rows:
            e.insert("t",row)
        return e,rows

    def test_group_differential(self):
        e,rows=self.fixture()
        sql="SELECT g,COUNT(*),COUNT(v),SUM(v),AVG(v),MIN(v),MAX(v) FROM t GROUP BY g ORDER BY g"
        with closing(sqlite3.connect(":memory:")) as c:
            c.execute("CREATE TABLE t(g,v)")
            c.executemany("INSERT INTO t VALUES (?,?)",rows)
            self.assertEqual(e.select(sql)[1],c.execute(sql).fetchall())

    def test_order_limit_differential(self):
        e,rows=self.fixture()
        queries=["SELECT g,v FROM t ORDER BY v DESC,g ASC LIMIT 4",
                 "SELECT g,SUM(v) FROM t GROUP BY g ORDER BY SUM(v) DESC,1 LIMIT 2",
                 "SELECT g,v FROM t ORDER BY 2,1 LIMIT 0"]
        with closing(sqlite3.connect(":memory:")) as c:
            c.execute("CREATE TABLE t(g,v)")
            c.executemany("INSERT INTO t VALUES (?,?)",rows)
            for sql in queries:
                with self.subTest(sql=sql):
                    self.assertEqual(e.select(sql)[1],c.execute(sql).fetchall())

    def test_empty_aggregates(self):
        e=Engine();e.create("t",["v"])
        self.assertEqual(e.select("SELECT COUNT(*),COUNT(v),SUM(v),AVG(v),MIN(v),MAX(v) FROM t")[1],[(0,0,None,None,None,None)])
        self.assertEqual(e.select("SELECT v,COUNT(*) FROM t GROUP BY v")[1],[])

    def test_join_aggregate(self):
        e,rows=self.fixture()
        e.create("u",["g","label"]);e.insert("u",("a","x"));e.insert("u",("b","y"))
        self.assertEqual(e.select("SELECT u.label,SUM(t.v) FROM t JOIN u ON t.g=u.g GROUP BY u.label ORDER BY 1")[1],[("x",6),("y",8)])

    def test_invalid_queries(self):
        e,_=self.fixture()
        for sql in ("SELECT g,SUM(v) FROM t","SELECT SUM(*) FROM t","SELECT v FROM t ORDER BY g","SELECT v FROM t ORDER BY 0","SELECT v FROM t LIMIT 10001","SELECT v FROM t LIMIT -1"):
            with self.subTest(sql=sql),self.assertRaises(ValueError):
                e.select(sql)

    def test_mixed_sort_and_numeric_policy(self):
        e=Engine();e.create("t",["v"])
        for v in ("1",2,None,1.5):e.insert("t",(v,))
        self.assertEqual(e.select("SELECT v FROM t ORDER BY v")[1],[(None,),(1.5,),(2,),("1",)])
        with self.assertRaises(ValueError):e.select("SELECT SUM(v) FROM t")

class StorageTests(unittest.TestCase):
    def seed(self,path):
        with PersistentEngine(path) as e:
            with e.transaction():
                e.create("t",["id"])
                e.insert("t",(1,))
                e.create_index("t","id")

    def test_reopen_and_index(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"data.wal";self.seed(p)
            with PersistentEngine(p) as e:
                self.assertEqual(e.select("SELECT id FROM t WHERE id = ?",(1,))[1],[(1,)])
                self.assertEqual(e.schema()["t"]["indexes"],["id"])
                with e.transaction():e.insert("t",(2,))
            with PersistentEngine(p) as e:
                self.assertEqual(e.select("SELECT id FROM t ORDER BY id")[1],[(1,),(2,)])

    def test_rollback_and_uncommitted_close(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"data.wal";self.seed(p)
            with PersistentEngine(p) as e:
                with self.assertRaises(RuntimeError):e.insert("t",(9,))
                with self.assertRaises(ValueError):
                    with e.transaction():
                        e.insert("t",(2,))
                        raise ValueError("abort")
                e.begin();e.insert("t",(3,))
            with PersistentEngine(p) as e:
                self.assertEqual(e.select("SELECT * FROM t")[1],[(1,)])

    def test_torn_tail_recovery(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"data.wal";self.seed(p)
            size=p.stat().st_size
            with p.open("ab") as f:f.write(HEADER.pack(100,b"x"*32)+b"partial")
            with PersistentEngine(p) as e:
                self.assertEqual(e.select("SELECT * FROM t")[1],[(1,)])
                self.assertEqual(p.stat().st_size,size)
                with e.transaction():e.insert("t",(2,))
            with PersistentEngine(p) as e:self.assertEqual(e.select("SELECT * FROM t")[1],[(1,),(2,)])

    def test_checksum_fail_closed(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"data.wal";self.seed(p)
            data=bytearray(p.read_bytes());data[-1]^=1;p.write_bytes(data)
            with self.assertRaises(CorruptWAL):PersistentEngine(p)
            self.assertFalse(p.with_name(p.name+".lock").exists())
            self.assertEqual(p.read_bytes(),data)

    def test_exclusive_lock(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"data.wal"
            with PersistentEngine(p):
                with self.assertRaises(FileExistsError):PersistentEngine(p)
            with PersistentEngine(p):pass

    def test_fsync_failure_poisoned(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"data.wal";self.seed(p)
            with PersistentEngine(p) as e:
                e.begin();e.insert("t",(2,))
                with patch("cryopgsql.storage.os.fsync",side_effect=OSError("disk")):
                    with self.assertRaises(OSError):e.commit()
                with self.assertRaises(RuntimeError):e.select("SELECT * FROM t")
