import hashlib
from pathlib import Path
import tempfile
import unittest
from cryopgsql.marketplace import Marketplace

class Wave08Tests(unittest.TestCase):
    def test_review_and_search(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"plugin.txt"; p.write_bytes(b"demo")
            m={"name":"sql-helper","version":"1.0.0","api_version":1,"sha256":hashlib.sha256(b"demo").hexdigest()}
            catalog=Marketplace()
            with self.assertRaises(PermissionError): catalog.add(m,p)
            catalog.add(m,p,reviewed=True)
            self.assertEqual(catalog.search("SQL"),[m])
            self.assertEqual(catalog.search("missing"),[])
            with self.assertRaises(ValueError): catalog.add(m,p,reviewed=True)
            catalog.remove("sql-helper","1.0.0")
            self.assertEqual(catalog.search(),[])
    def test_artifact_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"plugin.txt"; p.write_bytes(b"tamper")
            catalog=Marketplace()
            with self.assertRaises(ValueError):
                catalog.add({"name":"demo","version":"1.0.0","api_version":1,"sha256":"0"*64},p,reviewed=True)
            self.assertEqual(catalog.search(),[])
