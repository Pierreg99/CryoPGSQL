"""Opt-in local Ollama adapter; suggestions are never executed automatically."""
import http.client
import json
import re
from .approvals import ApprovalQueue

def propose_local(model, question, queue, *, port=11434):
    if not isinstance(queue,ApprovalQueue) or not re.fullmatch(r"[A-Za-z0-9._:/-]{1,128}",model) or not isinstance(question,str) or not 1<=len(question)<=2000 or not 1<=port<=65535:
        raise ValueError("Invalid provider request")
    # Fixed local endpoint, no redirects/proxies, no database contents or credentials.
    prompt="Return a single read-only SQLite SELECT for demo table projects(id,name,status). No markdown. User question: "+question
    body=json.dumps({"model":model,"prompt":prompt,"stream":False,"options":{"num_predict":256}})
    conn=http.client.HTTPConnection("127.0.0.1",port,timeout=10)
    try:
        conn.request("POST","/api/generate",body,{"Content-Type":"application/json"})
        response=conn.getresponse()
        if response.status!=200:
            raise RuntimeError("Local provider request failed")
        raw=response.read(32769)
        if len(raw)>32768:
            raise ValueError("Provider response budget exceeded")
        sql=json.loads(raw)["response"]
        return queue.propose(sql)
    finally:
        conn.close()
