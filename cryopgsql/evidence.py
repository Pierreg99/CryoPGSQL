"""Unsigned CI artifact inventory and scoped Python environment SBOM."""
import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import re
import sys
import uuid

def digest(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b""):
            h.update(chunk)
    return h.hexdigest()

def artifact_inventory(root):
    root=Path(root)
    if not root.is_dir():
        raise ValueError("Artifact directory missing")
    result=[]
    for p in sorted(root.rglob("*")):
        if p.is_symlink():
            raise ValueError("Symlink in artifact directory")
        if p.is_file() and p.suffix.lower() in {".apk",".msi",".pkg",".deb",".rpm",".whl"}:
            result.append({"path":p.relative_to(root).as_posix(),"sha256":digest(p),"bytes":p.stat().st_size})
    if not result:
        raise ValueError("No matching build artifacts")
    return result

def python_sbom():
    components={}
    for dist in importlib.metadata.distributions():
        name=dist.metadata.get("Name")
        if not name or not dist.version:
            continue
        key=(re.sub(r"[-_.]+","-",name).lower(),dist.version)
        components[key]={"type":"library","name":name,"version":dist.version}
    return {"bomFormat":"CycloneDX","specVersion":"1.5","serialNumber":"urn:uuid:"+str(uuid.uuid4()),
            "version":1,"metadata":{"properties":[{"name":"sqlom:scope","value":"installed Python distributions only"}]},
            "components":[components[k] for k in sorted(components)]}

def write_evidence(root,out,source_sha):
    if not re.fullmatch(r"[a-f0-9]{40}",source_sha):
        raise ValueError("Expected full source SHA")
    artifacts=artifact_inventory(root)
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    record={"schema":"sqlom-ci-evidence-v1","signed":False,
            "source_sha":source_sha,"github_sha":os.getenv("GITHUB_SHA",""),
            "run_id":os.getenv("GITHUB_RUN_ID",""),"run_attempt":os.getenv("GITHUB_RUN_ATTEMPT",""),
            "runner_os":platform.system(),"python":platform.python_version(),"artifacts":artifacts}
    for name,value in (("build-evidence.json",record),("python-sbom.cdx.json",python_sbom())):
        (out/name).write_text(json.dumps(value,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    return record

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--root",required=True)
    p.add_argument("--out",required=True)
    p.add_argument("--source-sha",required=True)
    a=p.parse_args()
    print(json.dumps(write_evidence(a.root,a.out,a.source_sha),indent=2))
