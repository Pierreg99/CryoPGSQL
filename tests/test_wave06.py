import http.client
import json
import sqlite3
import tempfile
import threading
import unittest
from contextlib import closing
from http.server import HTTPServer
from pathlib import Path
from unittest.mock import patch, Mock
from cryopgsql.formatter import format_sql
from cryopgsql.localapi import make_handler
from cryopgsql.diagram import graph
from cryopgsql.storage import PersistentEngine
from cryopgsql.providers import propose_local
from cryopgsql.approvals import ApprovalQueue
from cryopgsql.core import demo

class Wave06Tests(unittest.TestCase):
    def test_format_dialects(self):
        sql="select id, count(*) from projects where id=? group by id order by 1 desc limit 2"
        rendered=format_sql(sql)
        self.assertEqual(rendered,format_sql(rendered.replace('"','')))
        self.assertIn('WHERE "id" = %s',format_sql(sql,"postgresql"))
        self.assertIn('FROM `projects`',format_sql(sql,"mysql"))
        with closing(demo()) as c:
            self.assertEqual(c.execute(rendered,(1,)).fetchall(),[(1,1)])
        with self.assertRaises(ValueError): format_sql("DELETE FROM projects")
    def test_graph(self):
        with closing(sqlite3.connect(":memory:")) as c:
            c.executescript("CREATE TABLE parent(id INTEGER PRIMARY KEY); CREATE TABLE child(pid REFERENCES parent(id));")
            data=graph(c)
            self.assertEqual([n["name"] for n in data["nodes"]],["child","parent"])
            self.assertEqual(data["edges"],[{"source":"child","target":"parent","from":"pid","to":"id"}])
    def test_api_http(self):
        token="x"*40
        with HTTPServer(("127.0.0.1",0),make_handler(token)) as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True)
            thread.start()
            try:
                def post(sql,auth=None,origin=None):
                    c=http.client.HTTPConnection("127.0.0.1",server.server_port,timeout=3)
                    with closing(c):
                        h={"Content-Type":"application/json"}
                        if auth: h["Authorization"]="Bearer "+auth
                        if origin: h["Origin"]=origin
                        c.request("POST","/v1/query",json.dumps({"sql":sql}),h)
                        res=c.getresponse()
                        return res.status,json.loads(res.read())
                self.assertEqual(post("SELECT 1")[0],401)
                self.assertEqual(post("SELECT 1",token,"http://example.test")[0],403)
                self.assertEqual(post("DELETE FROM projects",token)[0],400)
                self.assertEqual(post("SELECT count(*) FROM projects",token),(200,{"columns":["count(*)"],"rows":[[3]],"truncated":False}))
            finally:
                server.shutdown()
                thread.join(3)
    def test_provider_proposal(self):
        q=ApprovalQueue()
        with patch("cryopgsql.providers.http.client.HTTPConnection") as factory:
            response=Mock(status=200)
            response.read.return_value=b'{"response":"SELECT 1"}'
            factory.return_value.getresponse.return_value=response
            token=propose_local("demo","count rows",q)
            factory.assert_called_once_with("127.0.0.1",11434,timeout=10)
            self.assertEqual(q.review(token)["sql"],"SELECT 1")
            with closing(demo()) as c:
                self.assertEqual(q.approve(token,c,confirmed=True).rows,[(1,)])
    def test_checkpoint_reopen(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"db.wal"
            with PersistentEngine(path) as db:
                with db.transaction(): db.create("t",["id"]); db.insert("t",(1,))
                with db.transaction(): db.insert("t",(2,))
                before=path.stat().st_size
                db.checkpoint()
                self.assertLess(path.stat().st_size,before)
                with db.transaction(): db.insert("t",(3,))
            with PersistentEngine(path) as db:
                self.assertEqual(db.select("SELECT id FROM t ORDER BY 1")[1],[(1,),(2,),(3,)])
                with db.transaction():
                    with self.assertRaises(RuntimeError): db.checkpoint()
    def test_checkpoint_replace_failure(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"db.wal"
            with PersistentEngine(path) as db:
                with db.transaction(): db.create("t",["id"]); db.insert("t",(1,))
                before=path.read_bytes()
                with patch("cryopgsql.storage.os.replace",side_effect=OSError("test")):
                    with self.assertRaises(OSError): db.checkpoint()
                self.assertEqual(path.read_bytes(),before)
                with self.assertRaises(RuntimeError): db.select("SELECT * FROM t")
            with PersistentEngine(path) as db:
                self.assertEqual(db.select("SELECT * FROM t")[1],[(1,)])
