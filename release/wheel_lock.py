"""Build a target-specific hash lock from downloaded wheels and exact input pins."""
import argparse
from email.parser import BytesParser
import hashlib
from pathlib import Path
import re
import zipfile

def canonical(name):
    return re.sub(r"[-_.]+","-",name).lower()

def generate(requirements,wheels):
    expected={}
    for line in Path(requirements).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        if not re.fullmatch(r"[A-Za-z0-9_.-]+==[A-Za-z0-9_.!+-]+",line.strip()):
            raise ValueError("Only exact version pins supported")
        name,version=line.strip().split("==")
        key=canonical(name)
        if key in expected:
            raise ValueError("Duplicate pin: "+key)
        expected[key]=version
    actual={}
    for p in sorted(Path(wheels).glob("*.whl")):
        with zipfile.ZipFile(p) as z:
            names=[n for n in z.namelist() if n.endswith(".dist-info/METADATA")]
            if len(names)!=1:
                raise ValueError("Invalid wheel metadata")
            meta=BytesParser().parsebytes(z.read(names[0]))
        name=canonical(meta["Name"])
        version=meta["Version"]
        if expected.get(name)!=version or name in actual:
            raise ValueError("Unexpected or duplicate wheel: "+p.name)
        actual[name]=hashlib.sha256(p.read_bytes()).hexdigest()
    if not expected or actual.keys()!=expected.keys():
        raise ValueError("Missing or unexpected distributions")
    return "".join(f"{n}=={expected[n]} --hash=sha256:{actual[n]}\n" for n in sorted(expected))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("requirements")
    p.add_argument("wheels")
    p.add_argument("output")
    a=p.parse_args()
    Path(a.output).write_text(generate(a.requirements,a.wheels),encoding="utf-8")
