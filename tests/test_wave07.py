import hashlib
import http.client
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from contextlib import closing
from http.server import HTTPServer
from cryopgsql.catalog import verify_manifest
from cryopgsql.roles import RoleTokens
from cryopgsql.localapi import make_role_handler
from cryopgsql.storage import PersistentEngine

class Wave07Tests(unittest.TestCase):
    def test_role_matrix(self):
        reader="r"*40
        analyst="a"*40
        roles=RoleTokens({reader:"reader",analyst:"analyst"})
        self.assertEqual(roles.authorize("Bearer "+reader,"/v1/query"),200)
        self.assertEqual(roles.authorize("Bearer "+reader,"/v1/explain"),403)
        self.assertEqual(roles.authorize("Bearer "+analyst,"/v1/explain"),200)
        self.assertEqual(roles.authorize("Bearer "+analyst,"/unknown"),404)
        self.assertEqual(roles.authorize("bad","/v1/query"),401)
        with self.assertRaises(ValueError): RoleTokens({"short":"reader"})
    def test_role_http(self):
        reader="r"*40
        analyst="a"*40
        with HTTPServer(("127.0.0.1",0),make_role_handler({reader:"reader",analyst:"analyst"})) as server:
            t=threading.Thread(target=server.serve_forever,daemon=True)
            t.start()
            try:
                def post(path,token,sql):
                    with closing(http.client.HTTPConnection("127.0.0.1",server.server_port,timeout=3)) as c:
                        c.request("POST",path,json.dumps({"sql":sql}),{"Authorization":"Bearer "+token,"Content-Type":"application/json"})
                        response=c.getresponse()
                        return response.status,json.loads(response.read())
                self.assertEqual(post("/v1/explain",reader,"SELECT 1")[0],403)
                self.assertEqual(post("/v1/explain",analyst,"SELECT * FROM projects")[0],200)
                self.assertEqual(post("/v1/query",analyst,"DELETE FROM projects")[0],400)
            finally:
                server.shutdown()
                t.join(5)
    def test_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            artifact=Path(d)/"sample"
            artifact.write_bytes(b"example")
            data={"name":"example","version":"1.0.0","api_version":1,"sha256":hashlib.sha256(b"example").hexdigest()}
            self.assertEqual(verify_manifest(data,artifact).name,"example")
            artifact.write_bytes(b"modified")
            with self.assertRaises(ValueError): verify_manifest(data,artifact)
    def test_crash_after_commit_and_uncommitted(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"crash.wal"
            script="from cryopgsql.storage import PersistentEngine\nimport os,sys\ndb=PersistentEngine(sys.argv[1])\nwith db.transaction():\n db.create('t',['id'])\n db.insert('t',(1,))\ndb.begin()\ndb.insert('t',(2,))\nos._exit(37)\n"
            proc=subprocess.run([sys.executable,"-c",script,str(path)],timeout=20,capture_output=True)
            self.assertEqual(proc.returncode,37,proc.stderr.decode(errors="replace"))
            with self.assertRaises(FileExistsError): PersistentEngine(path)
            # Child has exited; explicitly recover its stale lock in disposable test dir.
            path.with_name(path.name+".lock").unlink()
            with PersistentEngine(path) as db:
                self.assertEqual(db.select("SELECT id FROM t")[1],[(1,)])
                with db.transaction(): db.insert("t",(3,))
                db.checkpoint()
            with PersistentEngine(path) as db:
                self.assertEqual(db.select("SELECT id FROM t ORDER BY 1")[1],[(1,),(3,)])
    def test_crash_during_checkpoint(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"crash.wal"
            with PersistentEngine(path) as db:
                with db.transaction(): db.create("t",["id"]); db.insert("t",(1,))
            script="from cryopgsql.storage import PersistentEngine\nimport os,sys\nfrom unittest.mock import patch\ndb=PersistentEngine(sys.argv[1])\nwith patch('cryopgsql.storage.os.replace',side_effect=lambda *a: os._exit(38)):\n db.checkpoint()\n"
            proc=subprocess.run([sys.executable,"-c",script,str(path)],timeout=20,capture_output=True)
            self.assertEqual(proc.returncode,38,proc.stderr.decode(errors="replace"))
            path.with_name(path.name+".lock").unlink()
            with PersistentEngine(path) as db:
                self.assertEqual(db.select("SELECT id FROM t")[1],[(1,)])
