"""Local reviewed plugin manifest catalog. Does not install or execute code."""
from dataclasses import dataclass
import re
from pathlib import Path
import hashlib
import hmac

@dataclass(frozen=True)
class Manifest:
    name: str
    version: str
    api_version: int
    sha256: str

def verify_manifest(data, artifact):
    if not isinstance(data,dict) or set(data)!={"name","version","api_version","sha256"}:
        raise ValueError("Invalid manifest fields")
    if type(data["api_version"]) is not int or data["api_version"]!=1:
        raise ValueError("Unsupported API")
    for key,pattern in (("name",r"[a-z][a-z0-9-]{0,62}"),("version",r"[0-9]{1,6}\.[0-9]{1,6}\.[0-9]{1,6}"),("sha256",r"[0-9a-f]{64}")):
        if not isinstance(data[key],str) or not re.fullmatch(pattern,data[key]):
            raise ValueError("Invalid manifest field: "+key)
    with Path(artifact).open("rb") as stream:
        raw=stream.read(1_048_577)
    if len(raw)>1_048_576 or not hmac.compare_digest(hashlib.sha256(raw).hexdigest(),data["sha256"]):
        raise ValueError("Artifact size or hash mismatch")
    return Manifest(**data)
