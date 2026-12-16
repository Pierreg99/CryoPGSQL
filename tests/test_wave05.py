import io
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch, Mock
from cryopgsql.core import demo
from cryopgsql.importer import import_csv
from cryopgsql.plugins import Plugin, Registry
from cryopgsql.approvals import ApprovalQueue
from cryopgsql.benchmark import measure
from cryopgsql.adapters import REGISTRY, connect
from cryopgsql.storage import PersistentEngine
from cryopgsql.engine import Engine

class Wave05Tests(unittest.TestCase):
    def test_import_atomic(self):
        with closing(sqlite3.connect(":memory:")) as c:
            c.execute("CREATE TABLE items(name TEXT UNIQUE)")
            self.assertEqual(import_csv(c,"items",["name"],io.StringIO("name\nhello\nworld\n")),2)
            with self.assertRaises(sqlite3.IntegrityError):
                import_csv(c,"items",["name"],io.StringIO("name\nnew\nhello\n"))
            self.assertEqual(c.execute("SELECT count(*) FROM items").fetchone(),(2,))
    def test_import_reject_shape_identifier_budget(self):
        with closing(sqlite3.connect(":memory:")) as c:
            c.execute("CREATE TABLE t(name TEXT)")
            for table,raw,limit in [("t;DROP","name\na",1),("t","bad\na",1),("t","name\na\nb",1),("t","name\na,b",1)]:
                with self.subTest(table=table,raw=raw), self.assertRaises(ValueError):
                    import_csv(c,table,["name"],io.StringIO(raw),max_rows=limit)
            self.assertEqual(c.execute("SELECT count(*) FROM t").fetchone(),(0,))
    def test_plugin_lifecycle(self):
        events=[]
        r=Registry()
        p=Plugin("demo",1,lambda d:d["x"]+1,lambda:events.append("start"),lambda:events.append("stop"))
        r.register(p)
        self.assertEqual(r.invoke("demo",{"x":3}),4)
        self.assertEqual(r.names(),("demo",))
        with self.assertRaises(ValueError): r.register(p)
        r.unregister("demo")
        self.assertEqual(events,["start","stop"])
    def test_plugin_contract(self):
        r=Registry()
        with self.assertRaises(ValueError): r.register(Plugin("bad",2,lambda d:d))
        with self.assertRaises(RuntimeError): r.register(Plugin("fail",1,lambda d:d,Mock(side_effect=RuntimeError)))
        self.assertEqual(r.names(),())
    def test_approval_single_use(self):
        q=ApprovalQueue()
        token=q.propose("SELECT name FROM projects WHERE id=?",(1,))
        with closing(demo()) as c:
            self.assertEqual(q.review(token)["params"],(1,))
            with self.assertRaises(PermissionError): q.approve(token,c)
            self.assertEqual(q.approve(token,c,confirmed=True).rows,[("CryoPGSQL",)])
            with self.assertRaises(KeyError): q.approve(token,c,confirmed=True)
    def test_approval_write_denied(self):
        q=ApprovalQueue()
        token=q.propose("DELETE FROM projects")
        with closing(demo()) as c, self.assertRaises(sqlite3.Error):
            q.approve(token,c,confirmed=True)
    def test_approval_expiry(self):
        q=ApprovalQueue()
        with patch("cryopgsql.approvals.monotonic",return_value=10):
            token=q.propose("SELECT 1")
        with patch("cryopgsql.approvals.monotonic",return_value=131):
            with self.assertRaises(ValueError): q.review(token)
    def test_connector_factory_contracts(self):
        for name,spec in REGISTRY.items():
            with self.subTest(driver=name), patch("cryopgsql.adapters.import_module") as loader:
                factory=Mock(return_value=object())
                setattr(loader.return_value,spec.factory,factory)
                self.assertIs(connect(name,example="value"),factory.return_value)
                loader.assert_called_once_with(spec.module)
                factory.assert_called_once_with(example="value")
    def test_benchmark(self):
        data=measure(1000,2)
        self.assertEqual(data["scan"]["count"],data["indexed"]["count"])
        self.assertEqual(len(data["indexed"]["samples_ns"]),2)
        self.assertTrue(any("INDEX" in x.upper() for x in data["indexed"]["plan"]))
    def test_engine_differential(self):
        e=Engine(); e.create("t",["id","value"])
        with closing(sqlite3.connect(":memory:")) as c:
            c.execute("CREATE TABLE t(id INTEGER,value INTEGER)")
            for row in [(1,3),(1,None),(2,5),(2,7)]:
                c.execute("INSERT INTO t VALUES (?,?)",row); e.insert("t",row)
            sql="SELECT id,COUNT(value),SUM(value) FROM t GROUP BY id ORDER BY 1"
            self.assertEqual(e.select(sql)[1],c.execute(sql).fetchall())
    def test_recovery_drill(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"demo.wal"
            with PersistentEngine(path) as db:
                with db.transaction():
                    db.create("t",["id"]); db.insert("t",(1,))
            with path.open("ab") as out: out.write(b"\x00\x00")
            with PersistentEngine(path) as db:
                self.assertEqual(db.select("SELECT id FROM t")[1],[(1,)])
                with db.transaction(): db.insert("t",(2,))
            with PersistentEngine(path) as db:
                self.assertEqual(db.select("SELECT id FROM t ORDER BY 1")[1],[(1,),(2,)])
