"""Token-authenticated, loopback-only demo API; never expose via proxy."""
import json
import hmac
import sqlite3
from contextlib import closing
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, HTTPServer
from secrets import token_urlsafe
from .core import demo, query

def make_handler(token):
    if not isinstance(token,str) or len(token)<32 or not token.isascii():
        raise ValueError("Require a high-entropy ASCII token")
    expected=("Bearer "+token).encode("ascii")
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass
        def setup(self):
            super().setup()
            self.connection.settimeout(3)
        def reply(self,status,data):
            body=json.dumps(data,default=str).encode()
            self.send_response(status)
            self.send_header("Content-Type","application/json")
            self.send_header("Content-Length",str(len(body)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.end_headers()
            self.wfile.write(body)
        def do_POST(self):
            if self.headers.get("Host")!="127.0.0.1:"+str(self.server.server_port) or self.headers.get("Origin") is not None:
                return self.reply(403,{"error":"Forbidden host/origin"})
            if not hmac.compare_digest(self.headers.get("Authorization","").encode("utf-8"),expected):
                return self.reply(401,{"error":"Unauthorized"})
            if self.path!="/v1/query":
                return self.reply(404,{"error":"Not found"})
            if self.headers.get_content_type()!="application/json" or self.headers.get("Transfer-Encoding"):
                return self.reply(415,{"error":"JSON body required"})
            try:
                length=int(self.headers.get("Content-Length","0"))
                if not 0<length<=20000:
                    return self.reply(413,{"error":"Body budget"})
                data=json.loads(self.rfile.read(length))
                params=data.get("params",[])
                if not isinstance(params,list) or len(params)>128:
                    raise ValueError("Invalid params")
                with closing(demo()) as conn:
                    result=query(conn,data["sql"],params)
                self.reply(200,asdict(result))
            except (ValueError,TypeError,KeyError,AttributeError,sqlite3.Error):
                self.reply(400,{"error":"Invalid or unauthorized SQL"})
    return Handler

def serve():
    token=token_urlsafe(32)
    with HTTPServer(("127.0.0.1",8766),make_handler(token)) as server:
        print("Local demo API: http://127.0.0.1:8766/v1/query",flush=True)
        print("Session bearer token (keep private): "+token,flush=True)
        server.serve_forever()

if __name__=="__main__":
    serve()
