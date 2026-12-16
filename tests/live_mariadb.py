"""MariaDB server compatibility gate via MySQL Connector/Python, not native Connector/C."""
import os
from contextlib import closing
from cryopgsql.adapters import connect
from cryopgsql.formatter import format_sql

with closing(connect("mariadb",host="127.0.0.1",port=53307,user="sqlom",password=os.environ["SQL_OM_MARIA_PASSWORD"],database="sqlom",connection_timeout=5,use_pure=True,charset="utf8mb4")) as c:
    with closing(c.cursor()) as setup:
        setup.execute("CREATE TABLE projects(id INTEGER PRIMARY KEY,name VARCHAR(64))")
    with closing(c.cursor(prepared=True)) as cur:
        cur.execute("INSERT INTO projects VALUES (%s,%s)",(1,"demo"))
        c.commit()
    with closing(c.cursor()) as setup:
        setup.execute("START TRANSACTION READ ONLY")
    with closing(c.cursor(prepared=True)) as cur:
        cur.execute(format_sql("SELECT name FROM projects WHERE id=?","mariadb"),(1,))
        assert cur.fetchall()==[("demo",)]
        try:
            cur.execute("INSERT INTO projects VALUES (%s,%s)",(2,"denied"))
        except Exception as exc:
            assert getattr(exc,"errno",None)==1792,str(exc)
        else:
            raise AssertionError("Expected read-only write denial")
    c.rollback()
    print("LIVE_MARIADB_COMPAT_OK")
