"""Token-authenticated, loopback-only demo API; never expose via proxy."""
import json
import math
import sqlite3
from contextlib import closing
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, HTTPServer
from secrets import token_urlsafe
from .core import demo, query
from .agents import advise
from .roles import RoleTokens

def strict_json(raw):
    def pairs(items):
        result={}
        for key,value in items:
            if key in result:
                raise ValueError("Duplicate JSON key")
            result[key]=value
        return result
    def invalid(value):
        raise ValueError("Nonfinite JSON constant")
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=invalid)

def make_handler(token):
    return make_role_handler({token:"reader"})

def make_role_handler(tokens):
    policy=RoleTokens(tokens)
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
            if any(len(self.headers.get_all(h,[]))>1 for h in ("Host","Authorization","Content-Length","Content-Type","Transfer-Encoding")):
                return self.reply(400,{"error":"Ambiguous headers"})
            if self.headers.get("Host")!="127.0.0.1:"+str(self.server.server_port) or self.headers.get("Origin") is not None:
                return self.reply(403,{"error":"Forbidden host/origin"})
            status=policy.authorize(self.headers.get("Authorization",""),self.path)
            if status!=200:
                return self.reply(status,{"error":"Unauthorized or forbidden endpoint"})
            if self.headers.get_content_type()!="application/json" or self.headers.get("Transfer-Encoding"):
                return self.reply(415,{"error":"JSON body required"})
            try:
                length=int(self.headers.get("Content-Length","0"))
                if not 0<length<=20000:
                    return self.reply(413,{"error":"Body budget"})
                raw=self.rfile.read(length)
                if len(raw)!=length:
                    raise ValueError("Incomplete body")
                data=strict_json(raw)
                params=data.get("params",[])
                if not isinstance(params,list) or len(params)>128 or any(
                    type(v) not in (str,int,float,type(None))
                    or (type(v) is int and not -(2**63)<=v<2**63)
                    or (type(v) is float and not math.isfinite(v))
                    for v in params
                ):
                    raise ValueError("Invalid params")
                with closing(demo()) as conn:
                    result=asdict(query(conn,data["sql"],params)) if self.path=="/v1/query" else advise(conn,data["sql"],params)
                self.reply(200,result)
            except (ValueError,TypeError,KeyError,AttributeError,OverflowError,RecursionError,sqlite3.Error):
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
