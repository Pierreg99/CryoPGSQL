import io
import unittest
from cryopgsql.core import Result
from cryopgsql.pipeline import export_csv

class PipelineTests(unittest.TestCase):
    def test_formula_prefix(self):
        target = io.StringIO()
        meta = export_csv(Result(["name"], [("=1+1",),("ordinary",)], True), target)
        self.assertIn("'=1+1",target.getvalue())
        self.assertEqual(meta,{"rows":2,"truncated":True})
