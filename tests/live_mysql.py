"""Actual MySQL 8.4 local CI server; disposable credentials only."""
import os
from contextlib import closing
from cryopgsql.adapters import connect
from cryopgsql.formatter import format_sql

with closing(connect("mysql",host="127.0.0.1",port=53306,user="sqlom",password=os.environ["SQL_OM_MYSQL_PASSWORD"],database="sqlom",connection_timeout=5)) as c:
    with closing(c.cursor()) as cur:
        cur.execute("CREATE TABLE projects(id INTEGER PRIMARY KEY,name VARCHAR(64))")
        cur.execute("INSERT INTO projects VALUES (%s,%s)",(1,"demo"))
        c.commit()
        cur.execute("START TRANSACTION READ ONLY")
        cur.execute(format_sql("SELECT name FROM projects WHERE id=?","mysql"),(1,))
        assert cur.fetchall()==[("demo",)]
        try:
            cur.execute("INSERT INTO projects VALUES (2,'forbidden')")
        except Exception as exc:
            assert getattr(exc,"errno",None)==1792,str(exc)
        else:
            raise AssertionError("Server allowed write in read-only transaction")
        c.rollback()
    print("LIVE_MYSQL_OK")
