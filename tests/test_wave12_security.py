import unittest
from unittest.mock import patch
from cryopgsql.adapters import REGISTRY,connect
from cryopgsql.formatter import format_sql

class Wave12SecurityTests(unittest.TestCase):
    def test_quarantined_native_binding_not_loaded(self):
        self.assertEqual(REGISTRY["mariadb"].package,"mysql-connector-python")
        with patch("cryopgsql.adapters.import_module") as loader:
            connect("mariadb",use_pure=True,charset="utf8mb4")
            loader.assert_called_once_with("mysql.connector")
            loader.return_value.connect.assert_called_once_with(use_pure=True,charset="utf8mb4")
        self.assertTrue(format_sql("SELECT name FROM projects WHERE id=?","mariadb").endswith("= %s;"))
