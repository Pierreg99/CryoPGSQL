"""Explicit local API capability mapping; not remote identity management."""
import hmac

CAPABILITIES={"reader":frozenset({"/v1/query"}),"analyst":frozenset({"/v1/query","/v1/explain"})}

class RoleTokens:
    def __init__(self,tokens):
        if not isinstance(tokens,dict) or not tokens or len(tokens)>16:
            raise ValueError("Invalid token mapping")
        self._tokens=[]
        for token,role in tokens.items():
            if not isinstance(token,str) or not 32<=len(token)<=256 or not token.isascii() or not token.isprintable() or " " in token or role not in CAPABILITIES:
                raise ValueError("Invalid role token")
            self._tokens.append((("Bearer "+token).encode("ascii"),role))
    def authorize(self,header,path):
        value=header.encode("utf-8")
        role=None
        for expected,candidate in self._tokens:
            if hmac.compare_digest(value,expected):
                role=candidate
        if role is None:
            return 401
        if path not in {"/v1/query","/v1/explain"}:
            return 404
        return 200 if path in CAPABILITIES[role] else 403
