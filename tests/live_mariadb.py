"""MariaDB native connector on disposable loopback CI database."""
import os
from contextlib import closing
from cryopgsql.adapters import connect
from cryopgsql.formatter import format_sql

with closing(connect("mariadb",host="127.0.0.1",port=53307,user="sqlom",password=os.environ["SQL_OM_MARIA_PASSWORD"],database="sqlom",connect_timeout=5)) as c:
    with closing(c.cursor()) as cur:
        cur.execute("CREATE TABLE projects(id INTEGER PRIMARY KEY,name VARCHAR(64))")
        cur.execute("INSERT INTO projects VALUES (?,?)",(1,"demo"))
        c.commit()
        cur.execute("START TRANSACTION READ ONLY")
        cur.execute(format_sql("SELECT name FROM projects WHERE id=?","mariadb"),(1,))
        assert cur.fetchall()==[("demo",)]
        try:
            cur.execute("INSERT INTO projects VALUES (?,?)",(2,"denied"))
        except Exception as exc:
            assert getattr(exc,"errno",None)==1792,str(exc)
        else:
            raise AssertionError("Expected read-only write denial")
        c.rollback()
    print("LIVE_MARIADB_OK")
