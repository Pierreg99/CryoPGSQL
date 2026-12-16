"""Loopback-only demo studio; no user database paths or remote access."""
import json
from contextlib import closing
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, HTTPServer
from importlib.resources import files
from .core import demo, query
from .agents import advise
from .schema import inspect_schema
from .diagram import graph

ORIGIN = "http://127.0.0.1:8765"

class Handler(BaseHTTPRequestHandler):
    def reply(self, status, body, kind="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(body)
    def valid_host(self):
        return self.headers.get("Host") == "127.0.0.1:8765"
    def do_GET(self):
        if not self.valid_host():
            return self.reply(403,b"{}")
        if self.path == "/diagram":
            with closing(demo()) as conn:
                return self.reply(200,json.dumps(graph(conn)).encode())
        if self.path == "/schema":
            with closing(demo()) as conn:
                return self.reply(200,json.dumps(inspect_schema(conn)).encode())
        assets = {"/":("index.html","text/html; charset=utf-8"),"/app.js":("app.js","text/javascript"),"/style.css":("style.css","text/css")}
        if self.path not in assets:
            return self.reply(404,b"{}")
        name, kind = assets[self.path]
        self.reply(200, files("cryopgsql").joinpath("static",name).read_bytes(),kind)
    def do_POST(self):
        if not self.valid_host() or self.headers.get("Origin") != ORIGIN or self.headers.get_content_type() != "application/json":
            return self.reply(403,b"{}")
        if self.path not in ("/query","/explain"):
            return self.reply(404,b"{}")
        try:
            length = int(self.headers.get("Content-Length","0"))
            if not 0 < length <= 20000:
                return self.reply(413,b"{}")
            data = json.loads(self.rfile.read(length))
            with closing(demo()) as conn:
                result = asdict(query(conn,data["sql"])) if self.path == "/query" else advise(conn,data["sql"])
            self.reply(200,json.dumps(result,default=str).encode())
        except (ValueError, KeyError, TypeError, __import__("sqlite3").Error):
            self.reply(400,b'{"error":"Invalid or unauthorized SQL"}')
    def setup(self):
        super().setup()
        self.connection.settimeout(3)

def serve():
    print(ORIGIN, flush=True)
    with HTTPServer(("127.0.0.1",8765),Handler) as server:
        server.serve_forever()
