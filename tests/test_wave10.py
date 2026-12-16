import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from cryopgsql.evidence import artifact_inventory,write_evidence
from cryopgsql.formatter import format_sql
from cryopgsql.localapi import strict_json

class Wave10Tests(unittest.TestCase):
    def test_artifact_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"dist"; root.mkdir()
            (root/"demo.deb").write_bytes(b"fixture")
            record=write_evidence(root,Path(d)/"evidence","a"*40)
            self.assertFalse(record["signed"])
            self.assertEqual(record["artifacts"],[{"path":"demo.deb","sha256":hashlib.sha256(b"fixture").hexdigest(),"bytes":7}])
            sbom=json.loads((Path(d)/"evidence/python-sbom.cdx.json").read_text())
            self.assertEqual(sbom["bomFormat"],"CycloneDX")
            self.assertEqual(sbom["metadata"]["properties"][0]["value"],"installed Python distributions only")
    def test_no_fake_artifacts(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): artifact_inventory(d)
            with self.assertRaises(ValueError): write_evidence(d,d,"bad")
    def test_strict_json(self):
        self.assertEqual(strict_json(b'{"sql":"SELECT 1","params":[1]}')["params"],[1])
        for raw in [b'{"sql":"SELECT 1","sql":"SELECT 2"}',b'{"params":[NaN]}',b'{"params":[Infinity]}',b'{"params":[-Infinity]}']:
            with self.subTest(raw=raw),self.assertRaises(ValueError): strict_json(raw)
    def test_mariadb_formatter(self):
        self.assertEqual(format_sql("SELECT name FROM projects WHERE id=?","mariadb"),"SELECT `name`\nFROM `projects`\nWHERE `id` = %s;")
