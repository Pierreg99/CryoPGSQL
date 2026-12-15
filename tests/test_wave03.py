import sqlite3
import unittest
from contextlib import closing
from cryopgsql.core import demo, query
from cryopgsql.engine import Engine
from cryopgsql.sqlast import parse, Column
from cryopgsql.schema import inspect_schema

class WarningConnection(sqlite3.Connection):
    def execute(self, sql, *args, **kwargs):
        if sql == "SELECT 1; SELECT 2":
            raise sqlite3.Warning("legacy multi statement")
        return super().execute(sql, *args, **kwargs)

class Wave03Tests(unittest.TestCase):
    def fixture(self):
        e = Engine()
        e.create("a", ["id", "name"])
        e.create("b", ["id", "label"])
        for row in [(1,"one"),(2,"two"),(None,"null")]:
            e.insert("a",row)
        for row in [(1,"x"),(1,"y"),(None,"z")]:
            e.insert("b",row)
        return e

    def test_ast(self):
        ast = parse("SELECT a.name, b.label FROM a INNER JOIN b ON a.id=b.id WHERE a.id = ?;")
        self.assertEqual(ast.columns,(Column("a","name"),Column("b","label")))
        self.assertEqual(ast.join.table,"b")
        self.assertEqual(ast.where,Column("a","id"))

    def test_parse_rejects_multiple_and_mutation(self):
        for sql in ("SELECT * FROM a; SELECT * FROM b","DELETE FROM a","SELECT * FROM a JOIN b ON 1=1"):
            with self.subTest(sql=sql), self.assertRaises(ValueError):
                parse(sql)

    def test_join_differential(self):
        e = self.fixture()
        sql = "SELECT a.name,b.label FROM a JOIN b ON a.id=b.id WHERE a.id = ?"
        with closing(sqlite3.connect(":memory:")) as c:
            c.execute("CREATE TABLE a(id,name)")
            c.execute("CREATE TABLE b(id,label)")
            for table in ("a","b"):
                c.executemany("INSERT INTO "+table+" VALUES (?,?)",e.tables[table][1])
            expected = c.execute(sql,(1,)).fetchall()
        self.assertEqual(e.select(sql,(1,))[1],expected)
        e.create_index("b","id")
        self.assertEqual(e.select(sql,(1,))[1],expected)

    def test_ambiguity_and_null(self):
        e=self.fixture()
        with self.assertRaises(ValueError):
            e.select("SELECT id FROM a JOIN b ON a.id=b.id")
        self.assertEqual(e.select("SELECT a.id FROM a JOIN b ON a.id=b.id")[1],[(1,),(1,)])
        self.assertEqual(e.select("SELECT id FROM a WHERE id = ?",(None,))[1],[])

    def test_index_insert(self):
        e=self.fixture()
        e.create_index("a","id")
        e.insert("a",(1,"extra"))
        self.assertEqual(e.select("SELECT name FROM a WHERE id = ?",(1,))[1],[("one",),("extra",)])
        self.assertEqual(e.schema()["a"]["indexes"],["id"])

    def test_transaction_rollback_index_and_schema(self):
        e=self.fixture()
        e.create_index("a","id")
        with self.assertRaisesRegex(ValueError,"rollback"):
            with e.transaction():
                e.insert("a",(1,"extra"))
                e.create("temp_table",["id"])
                raise ValueError("rollback")
        self.assertNotIn("temp_table",e.schema())
        self.assertEqual(e.select("SELECT name FROM a WHERE id = ?",(1,))[1],[("one",)])

    def test_transaction_commit_and_nested_rejection(self):
        e=self.fixture()
        with e.transaction():
            e.insert("a",(3,"three"))
            with self.assertRaises(RuntimeError):
                e.begin()
        self.assertEqual(e.select("SELECT name FROM a WHERE id = ?",(3,))[1],[("three",)])
        with self.assertRaises(RuntimeError):
            e.rollback()

    def test_schema_readonly(self):
        with closing(demo()) as c:
            schema=inspect_schema(c)
            self.assertEqual([x["name"] for x in schema["tables"]],["projects"])
            self.assertIn("CREATE TABLE",schema["tables"][0]["definition"])
            with self.assertRaises(sqlite3.Error):
                query(c,"DROP TABLE projects")

    def test_legacy_warning_normalized(self):
        with closing(sqlite3.connect(":memory:",factory=WarningConnection)) as c:
            with self.assertRaises(sqlite3.ProgrammingError):
                query(c,"SELECT 1; SELECT 2")
            self.assertEqual(query(c,"SELECT 1").rows,[(1,)])
