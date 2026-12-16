"""Loopback HTTPS handshake with certificate verification, generated test cert only."""
import http.client
import json
import ssl
import sys
import threading
from contextlib import closing
from http.server import HTTPServer
from cryopgsql.localapi import make_role_handler
from cryopgsql.tls import server_context

cert,key=sys.argv[1:3]
token="t"*40
with HTTPServer(("127.0.0.1",0),make_role_handler({token:"analyst"})) as server:
    server.socket=server_context(cert,key).wrap_socket(server.socket,server_side=True)
    thread=threading.Thread(target=server.serve_forever,daemon=True)
    thread.start()
    try:
        context=ssl.create_default_context(cafile=cert)
        with closing(http.client.HTTPSConnection("127.0.0.1",server.server_port,context=context,timeout=5)) as client:
            client.request("POST","/v1/query",json.dumps({"sql":"SELECT 1"}),{"Authorization":"Bearer "+token,"Content-Type":"application/json"})
            res=client.getresponse()
            assert res.status==200 and json.loads(res.read())["rows"]==[[1]]
        print("LIVE_TLS_OK")
    finally:
        server.shutdown()
        thread.join(5)
