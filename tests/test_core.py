import sqlite3
import tempfile
import unittest
from pathlib import Path
from contextlib import closing
from cryopgsql.core import demo, query, open_readonly
from cryopgsql.engine import Engine
from cryopgsql.adapters import REGISTRY, connect
from cryopgsql.agents import advise
from cryopgsql.operations import migrate, backup

class CoreTests(unittest.TestCase):
    def test_query_params(self):
        with closing(demo()) as c:
            self.assertEqual(query(c,"SELECT name FROM projects WHERE id=?",(1,)).rows,[("CryoPGSQL",)])
    def test_limit(self):
        with closing(demo()) as c:
            self.assertTrue(query(c,"SELECT * FROM projects",limit=1).truncated)
    def test_denial(self):
        for sql in ("DELETE FROM projects","DROP TABLE projects","ATTACH DATABASE ':memory:' AS other","PRAGMA query_only=OFF","SELECT load_extension('x')","SELECT 1; SELECT 2"):
            with self.subTest(sql=sql), closing(demo()) as c:
                with self.assertRaises(sqlite3.Error):
                    query(c,sql)
                self.assertEqual(query(c,"SELECT count(*) FROM projects").rows,[(3,)])
    def test_budget(self):
        with closing(demo()) as c:
            with self.assertRaises(sqlite3.OperationalError):
                query(c,"WITH RECURSIVE x(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM x) SELECT sum(n) FROM x",seconds=.01)
    def test_injection_parameter(self):
        with closing(demo()) as c:
            self.assertEqual(query(c,"SELECT * FROM projects WHERE name=?",("' OR 1=1 --",)).rows,[])
    def test_engine(self):
        e=Engine(); e.create("t",["id","name"]); e.insert("t",[1,"demo"]); e.insert("t",[2,None])
        self.assertEqual(e.select("SELECT name FROM t WHERE id = ?",[1]),(("name",),[("demo",)]))
        self.assertEqual(e.select("SELECT id FROM t WHERE name = ?",[None]),(("id",),[]))
        with self.assertRaises(ValueError): e.select("DELETE FROM t")
    def test_registry(self):
        self.assertEqual(len(REGISTRY),15)
        with closing(connect("sqlite",database=":memory:")) as c:
            self.assertEqual(c.execute("SELECT 1").fetchone(),(1,))
    def test_advisor(self):
        with closing(demo()) as c:
            data=advise(c,"SELECT * FROM projects")
            self.assertTrue(data["plan"])
            self.assertFalse(data["executed_changes"])
    def test_migration_rollback_backup(self):
        with tempfile.TemporaryDirectory() as d, closing(sqlite3.connect(":memory:")) as c:
            migrate(c,1,["CREATE TABLE t(id INTEGER)","INSERT INTO t VALUES (1)"])
            with self.assertRaises(sqlite3.Error):
                migrate(c,2,["INSERT INTO t VALUES (2)","INSERT INTO missing VALUES (3)"])
            self.assertEqual(c.execute("SELECT * FROM t").fetchall(),[(1,)])
            path=backup(c,Path(d)/"backup.db")
            with closing(open_readonly(path)) as restored:
                self.assertEqual(query(restored,"SELECT * FROM t").rows,[(1,)])
            with self.assertRaises(FileExistsError): backup(c,path)

if __name__=="__main__": unittest.main()
