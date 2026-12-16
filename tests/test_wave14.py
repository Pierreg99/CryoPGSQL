import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
from release.verify_preview import verify

class Wave14Tests(unittest.TestCase):
    def test_preview_rejects_unrecorded_package(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            p=root/"sample.zip"
            data=b"package"
            record={"source_sha":"a"*40,"run_id":"42","signed":False,
                    "artifacts":[{"path":"demo.deb","bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}]}
            with zipfile.ZipFile(p,"w") as z:
                z.writestr("dist/demo.deb",data)
                z.writestr("dist/extra.rpm",b"unrecorded")
                z.writestr("evidence/build-evidence.json",json.dumps(record))
            manifest={"checkout_sha":"a"*40,"run_id":42,"archives":[{"name":"sample","sha256":hashlib.sha256(p.read_bytes()).hexdigest()}]}
            with self.assertRaisesRegex(ValueError,"Unrecorded package"):
                verify(root,manifest)
