import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
from release.verify_preview import verify

class Wave12Tests(unittest.TestCase):
    def test_preview_integrity(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            p=root/"sample.zip"
            payload=b"package"
            record={"source_sha":"a"*40,"run_id":"42","signed":False,
                    "artifacts":[{"path":"demo.deb","bytes":len(payload),"sha256":hashlib.sha256(payload).hexdigest()}]}
            with zipfile.ZipFile(p,"w") as z:
                z.writestr("dist/demo.deb",payload)
                z.writestr("evidence/build-evidence.json",json.dumps(record))
            manifest={"checkout_sha":"a"*40,"run_id":42,"archives":[{"name":"sample","sha256":hashlib.sha256(p.read_bytes()).hexdigest()}]}
            self.assertEqual(verify(root,manifest),["sample.zip"])
            manifest["archives"][0]["sha256"]="0"*64
            with self.assertRaises(ValueError): verify(root,manifest)
