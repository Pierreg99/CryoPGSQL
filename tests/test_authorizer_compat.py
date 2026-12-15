import sqlite3
import unittest
from contextlib import closing
from cryopgsql.core import demo, query, setup_authorizer

class LegacyConnection(sqlite3.Connection):
    def set_authorizer(self, callback):
        if callback is None:
            raise AssertionError("Do not rely on disabling the authorizer")
        return super().set_authorizer(callback)

class AuthorizerCompatibilityTests(unittest.TestCase):
    def test_callable_only_and_repeated_queries(self):
        with closing(sqlite3.connect(":memory:", factory=LegacyConnection)) as conn:
            conn.execute("CREATE TABLE t(id INTEGER)")
            conn.execute("INSERT INTO t VALUES (1)")
            conn.commit()
            for _ in range(3):
                self.assertEqual(query(conn, "SELECT id FROM t").rows, [(1,)])
            with self.assertRaises(sqlite3.Error):
                query(conn, "DELETE FROM t")
            self.assertEqual(query(conn, "SELECT count(*) FROM t").rows, [(1,)])

    def test_setup_authorizer_is_narrow(self):
        for name, value in [("query_only","off"),("trusted_schema","on"),("writable_schema","on"),("journal_mode","wal")]:
            with self.subTest(name=name):
                self.assertEqual(setup_authorizer(sqlite3.SQLITE_PRAGMA,name,value,None,None),sqlite3.SQLITE_DENY)
        for name, value in [("query_only","ON"),("trusted_schema","OFF")]:
            self.assertEqual(setup_authorizer(sqlite3.SQLITE_PRAGMA,name,value,None,None),sqlite3.SQLITE_OK)
        self.assertEqual(setup_authorizer(sqlite3.SQLITE_SELECT,None,None,None,None),sqlite3.SQLITE_DENY)

    def test_user_cannot_reuse_setup_permissions(self):
        with closing(demo()) as conn:
            self.assertEqual(query(conn, "SELECT 1").rows, [(1,)])
            for sql in ("PRAGMA query_only=ON", "PRAGMA trusted_schema=OFF", "PRAGMA query_only=OFF", "PRAGMA trusted_schema=ON"):
                with self.subTest(sql=sql), self.assertRaises(sqlite3.Error):
                    query(conn, sql)
            with self.assertRaises(sqlite3.Error):
                conn.execute("DELETE FROM projects")
            self.assertEqual(query(conn,"SELECT count(*) FROM projects").rows,[(3,)])

    def test_setup_failure_restores_strict_authorizer(self):
        class FailingSetup(LegacyConnection):
            def execute(self, sql, *args, **kwargs):
                if sql == "PRAGMA trusted_schema=OFF":
                    raise sqlite3.OperationalError("simulated setup failure")
                return super().execute(sql, *args, **kwargs)
        with closing(sqlite3.connect(":memory:", factory=FailingSetup)) as conn:
            with self.assertRaisesRegex(sqlite3.OperationalError,"simulated"):
                query(conn,"SELECT 1")
            with self.assertRaises(sqlite3.Error):
                conn.execute("PRAGMA query_only=ON")
            self.assertEqual(conn.execute("SELECT 1").fetchone(),(1,))
