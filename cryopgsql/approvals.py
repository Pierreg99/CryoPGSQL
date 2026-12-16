"""Single-process, explicit approval for local read-only query proposals.
Not an authentication service. No provider, network or mutation privileges.
"""
from secrets import token_urlsafe
import math
from itertools import islice
from time import monotonic
from .core import query

class ApprovalQueue:
    def __init__(self):
        self._pending={}
    def propose(self,sql,params=()):
        if not isinstance(sql,str) or not sql.strip() or len(sql.encode())>16000:
            raise ValueError("Invalid proposal")
        params=tuple(islice(iter(params),129))
        if len(params)>128 or any(
            type(v) not in (str,int,float,type(None))
            or (type(v) is str and len(v.encode("utf-8"))>16384)
            or (type(v) is int and not -(2**63)<=v<2**63)
            or (type(v) is float and not math.isfinite(v))
            for v in params
        ) or sum(len(v.encode("utf-8")) for v in params if type(v) is str)>65536:
            raise ValueError("Invalid parameters")
        now=monotonic()
        self._pending={k:v for k,v in self._pending.items() if v[0]>now}
        if len(self._pending)>=16:
            raise ValueError("Approval queue full")
        token=token_urlsafe(24)
        self._pending[token]=(now+120,sql,params)
        return token
    def review(self,token):
        expiry,sql,params=self._pending[token]
        if expiry<=monotonic():
            del self._pending[token]
            raise ValueError("Proposal expired")
        return {"sql":sql,"params":params,"expires_in_seconds":max(0,int(expiry-monotonic()))}
    def reject(self,token):
        del self._pending[token]
    def approve(self,token,conn,*,confirmed=False):
        if confirmed is not True:
            raise PermissionError("Explicit confirmation required")
        expiry,sql,params=self._pending.pop(token)
        if expiry<=monotonic():
            raise ValueError("Proposal expired")
        return query(conn,sql,params)
