"""SQLite query plan inspection; advice is advisory and never executes DDL."""
from .core import query

def explain(conn, sql, params=()):
    result = query(conn, "EXPLAIN QUERY PLAN " + sql, params)
    details = [str(row[-1]) for row in result.rows]
    hints = []
    if any("SCAN " in d.upper() for d in details):
        hints.append("Review full scans against selectivity and table size; benchmark candidate indexes.")
    if any("TEMP B-TREE" in d.upper() for d in details):
        hints.append("Review ordering/grouping and existing indexes.")
    return {"plan": details, "hints": hints, "truncated": result.truncated}
