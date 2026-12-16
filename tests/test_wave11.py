import itertools
import tempfile
from pathlib import Path
import unittest
from cryopgsql.evidence import write_evidence,verify_evidence
from cryopgsql.approvals import ApprovalQueue

class Wave11Tests(unittest.TestCase):
    def test_artifact_tamper_and_extra(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"dist"; root.mkdir()
            p=root/"demo.deb"; p.write_bytes(b"fixture")
            record=write_evidence(root,Path(d)/"evidence","a"*40)
            self.assertTrue(verify_evidence(root,record))
            p.write_bytes(b"changed")
            with self.assertRaises(ValueError): verify_evidence(root,record)
            p.write_bytes(b"fixture")
            (root/"extra.rpm").write_bytes(b"extra")
            with self.assertRaises(ValueError): verify_evidence(root,record)
    def test_proposal_parameter_budgets(self):
        q=ApprovalQueue()
        for params in [itertools.repeat(1),[float("nan")],[2**80],["x"*16385],["x"*16000]*5]:
            with self.assertRaises(ValueError):
                q.propose("SELECT ?",params)
        self.assertEqual(q.review(q.propose("SELECT ?",[42]))["params"],(42,))
