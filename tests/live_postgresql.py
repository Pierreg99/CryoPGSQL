"""Live disposable PostgreSQL integration, no external account required."""
import os
from contextlib import closing
from cryopgsql.adapters import connect
from cryopgsql.formatter import format_sql

with closing(connect("postgresql",host="127.0.0.1",port=55432,dbname="sqlom",user="sqlom",password=os.environ["SQL_OM_TEST_PASSWORD"],connect_timeout=5)) as c:
    with c.cursor() as cur:
        cur.execute("CREATE TEMP TABLE projects(id INTEGER PRIMARY KEY, name TEXT)")
        cur.execute("INSERT INTO projects VALUES (%s,%s)",(1,"demo"))
        c.commit()
        c.read_only=True
        cur.execute("SET LOCAL statement_timeout = '2s'")
        sql=format_sql("SELECT name FROM projects WHERE id=?","postgresql")
        cur.execute(sql,(1,))
        assert cur.fetchall()==[("demo",)]
        c.rollback()
        # Verify actual server-side read-only policy against a permanent DDL operation.
        try:
            cur.execute("CREATE TABLE forbidden(id INTEGER)")
        except Exception as exc:
            assert getattr(exc,"sqlstate",None)=="25006", str(exc)
            c.rollback()
        else:
            c.rollback()
            raise AssertionError("Expected read-only transaction denial")
    print("LIVE_POSTGRESQL_OK")
