import hashlib
from pathlib import Path
import tempfile
import unittest
import zipfile
from release.wheel_lock import generate
from release.android_sbom import convert

class Wave13Tests(unittest.TestCase):
    def test_hash_lock_matches_exact_wheel(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            pins=root/"pins.txt"
            pins.write_text("demo_pkg==1.0\n",encoding="utf-8")
            wheel=root/"demo_pkg-1.0-py3-none-any.whl"
            with zipfile.ZipFile(wheel,"w") as z:
                z.writestr("demo_pkg-1.0.dist-info/METADATA","Name: demo-pkg\nVersion: 1.0\n")
            self.assertEqual(generate(pins,root),"demo-pkg==1.0 --hash=sha256:"+hashlib.sha256(wheel.read_bytes()).hexdigest()+"\n")
            pins.write_text("demo_pkg==2.0\n",encoding="utf-8")
            with self.assertRaises(ValueError): generate(pins,root)
    def test_android_sbom_dependency_graph(self):
        data={"variants":{"debug":{"components":[{"id":"a","group":"org.demo","name":"a","version":"1"},{"id":"b","name":"b","version":"2"}],"edges":[{"from":"a","to":"b"}]}}}
        bom=convert(data,"debug")
        self.assertEqual(bom["bomFormat"],"CycloneDX")
        self.assertEqual(bom["components"][0]["purl"],"pkg:maven/org.demo/a@1")
        self.assertIn({"ref":bom["components"][0]["bom-ref"],"dependsOn":[bom["components"][1]["bom-ref"]]},bom["dependencies"])
        data["variants"]["debug"]["edges"][0]["to"]="missing"
        with self.assertRaises(KeyError): convert(data,"debug")
