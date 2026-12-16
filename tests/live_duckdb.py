"""Actual embedded DuckDB driver integration, explicitly invoked by CI."""
from contextlib import closing
from cryopgsql.adapters import connect
from cryopgsql.formatter import format_sql

with closing(connect("duckdb",database=":memory:")) as c:
    c.execute("CREATE TABLE projects(id INTEGER, name VARCHAR)")
    c.execute("INSERT INTO projects VALUES (?,?)",[1,"demo"])
    sql=format_sql("SELECT name FROM projects WHERE id=?","duckdb")
    assert c.execute(sql,[1]).fetchall()==[("demo",)]
    print("LIVE_DUCKDB_OK")
