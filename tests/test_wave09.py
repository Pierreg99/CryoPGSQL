import http.client
import json
import threading
import unittest
from contextlib import closing
from http.server import HTTPServer
from cryopgsql.localapi import make_role_handler

class Wave09Tests(unittest.TestCase):
    def test_api_parameter_types_and_header_ambiguity(self):
        token="x"*40
        with HTTPServer(("127.0.0.1",0),make_role_handler({token:"reader"})) as server:
            t=threading.Thread(target=server.serve_forever,daemon=True)
            t.start()
            try:
                def post(params,duplicate=False):
                    body=json.dumps({"sql":"SELECT ?","params":params})
                    with closing(http.client.HTTPConnection("127.0.0.1",server.server_port,timeout=3)) as c:
                        c.putrequest("POST","/v1/query")
                        c.putheader("Authorization","Bearer "+token)
                        if duplicate: c.putheader("Authorization","Bearer "+token)
                        c.putheader("Content-Type","application/json")
                        c.putheader("Content-Length",str(len(body.encode())))
                        c.endheaders(body.encode())
                        res=c.getresponse()
                        return res.status,json.loads(res.read())
                self.assertEqual(post([1])[0],200)
                for params in [[True],[{}],[[]],[float("inf")],[2**80]]:
                    with self.subTest(params=params):
                        self.assertEqual(post(params)[0],400)
                self.assertEqual(post([1],True)[0],400)
            finally:
                server.shutdown()
                t.join(5)
