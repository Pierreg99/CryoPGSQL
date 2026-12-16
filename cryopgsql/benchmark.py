"""Deterministic SQLite fixture and observed timings; no performance promises."""
import argparse
import json
import sqlite3
import statistics
import time
from contextlib import closing

def measure(rows=10000,repeats=5):
    if not 100<=rows<=100000 or not 1<=repeats<=30:
        raise ValueError("Benchmark budget exceeded")
    with closing(sqlite3.connect(":memory:")) as conn:
        conn.execute("CREATE TABLE bench(id INTEGER PRIMARY KEY, category INTEGER NOT NULL)")
        conn.executemany("INSERT INTO bench VALUES (?,?)",((i,i%100) for i in range(rows)))
        sql="SELECT count(*) FROM bench WHERE category=?"
        def sample():
            plan=conn.execute("EXPLAIN QUERY PLAN "+sql,(42,)).fetchall()
            times=[]
            for _ in range(repeats):
                start=time.perf_counter_ns()
                result=conn.execute(sql,(42,)).fetchone()[0]
                times.append(time.perf_counter_ns()-start)
                if result!=(rows+57)//100:
                    raise AssertionError("Unexpected benchmark result")
            return {"median_ns":statistics.median(times),"samples_ns":times,"plan":[r[-1] for r in plan],"count":result}
        baseline=sample()
        conn.execute("CREATE INDEX bench_category ON bench(category)")
        indexed=sample()
        return {"rows":rows,"repeats":repeats,"sqlite":sqlite3.sqlite_version,"scan":baseline,"indexed":indexed}

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--rows",type=int,default=10000)
    parser.add_argument("--repeats",type=int,default=5)
    args=parser.parse_args()
    print(json.dumps(measure(args.rows,args.repeats),indent=2))
