# SQL Engineering Masterclass — EN

Use the disposable demo database, not production data.

1. Projection: `cryopgsql query "SELECT id, name FROM projects"`. Explain why only necessary columns are selected.
2. Filtering: `cryopgsql query "SELECT name FROM projects WHERE status='active'"`. Predict two rows.
3. Aggregation: `cryopgsql query "SELECT status, count(*) FROM projects GROUP BY status"`. Predict active=2 and planned=1.
4. Parameters: in Python call `query(conn, "SELECT name FROM projects WHERE id=?", (1,))` on a fresh demo connection. Never concatenate untrusted input.
5. Optimization: `cryopgsql explain "SELECT * FROM projects WHERE id=1"`. Compare with a full scan.
6. Security: attempt `DELETE FROM projects` via the demo CLI. It must fail; distinguish authorization from syntax.
7. Engine: instantiate Engine, create a table, insert a row, project with a bound WHERE. Compare its limited semantics with SQLite.
8. Recovery: inspect tests/test_core.py; practice backup and migration rollback on disposable data.

Further modules on joins, window functions, transactions, distributed databases, query planning, DB administration and vendor-specific labs are roadmap work.
