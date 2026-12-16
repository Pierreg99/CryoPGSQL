"""Verify exact CI archive bytes and the enclosed package inventories."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import sys
import zipfile

def sha(data):
    return hashlib.sha256(data).hexdigest()

def verify(root, manifest):
    root=Path(root)
    verified=[]
    for archive in manifest["archives"]:
        path=root/(archive["name"]+".zip")
        if sha(path.read_bytes())!=archive["sha256"]:
            raise ValueError("Archive digest mismatch: "+path.name)
        with zipfile.ZipFile(path) as z:
            names=z.namelist()
            if len(names)!=len(set(names)) or any(PurePosixPath(n).is_absolute() or ".." in PurePosixPath(n).parts for n in names):
                raise ValueError("Unsafe archive paths")
            evidence=[n for n in names if PurePosixPath(n).name=="build-evidence.json"]
            if len(evidence)!=1:
                raise ValueError("Expected one build record")
            record=json.loads(z.read(evidence[0]))
            if record["source_sha"]!=manifest["checkout_sha"] or str(record["run_id"])!=str(manifest["run_id"]) or record["signed"] is not False:
                raise ValueError("Incorrect build identity")
            seen=set()
            for item in record["artifacts"]:
                relative=item["path"]
                matches=[n for n in names if n==relative or n.endswith("/"+relative)]
                if len(matches)!=1 or matches[0] in seen:
                    raise ValueError("Missing or ambiguous package")
                data=z.read(matches[0])
                if len(data)!=item["bytes"] or sha(data)!=item["sha256"]:
                    raise ValueError("Package integrity failure")
                seen.add(matches[0])
            actual={n for n in names if PurePosixPath(n).suffix.lower() in {".apk",".msi",".pkg",".deb",".rpm",".whl"}}
            if not seen or actual!=seen:
                raise ValueError("Unrecorded package payload")
        verified.append(path.name)
    return verified

if __name__=="__main__":
    print(json.dumps(verify(sys.argv[1],json.loads(Path(sys.argv[2]).read_text())),indent=2))
