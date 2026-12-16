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

## Wave 05 — advanced exercises

- CSV ingestion: create a disposable SQLite table with a UNIQUE text column; call import_csv with matching headers. Deliberately duplicate a value and check atomic rollback.
- Benchmark: run `python -m cryopgsql.benchmark --rows 10000 --repeats 5`. Compare plans and timing samples; no speedup is guaranteed. Repeat with representative sizes.
- Approval: use ApprovalQueue.propose, review and approve(confirmed=True) on a fresh demo connection. Verify a DELETE proposal is denied even after confirmation.
- Plugin lifecycle: register a trusted Plugin with API version 1, invoke with a dict, unregister and inspect start/stop events. Never install arbitrary untrusted Python plugins.
- Recovery: run the recovery drill in test_wave05.py; distinguish a synthetic torn tail from a real process crash.
- Packaging: build the unsigned DEB on Debian/Ubuntu using install/build-deb.sh. Inspect it using dpkg-deb --info and extract into a disposable directory. This is not a signed release.

## Wave 06
Compare format_sql for sqlite/postgresql/mysql/duckdb using the restricted SELECT grammar. Test checkpoint only on disposable WALs. Explore the demo schema graph. Run python -m cryopgsql.localapi for local authenticated read-only queries; keep the token private. Ollama adapter is explicit opt-in, local only, and requires separate model provisioning. Never automatically execute provider output.

## Wave 07
Explore the native Tk desktop with a local demo query. Compare PostgreSQL server-side read-only transactions with SQLite authorization. Review reader/analyst endpoint permissions, certificate verification, and the child-process WAL recovery tests. Plugin checksums are not signatures. Use disposable fixtures only.

## Wave 08
Build the Android debug app and inspect its offline demo filters; compare the platform SQLite API with Python SQLite. Explore reviewed marketplace metadata and tamper rejection. Use the disposable MySQL test to observe server-side transaction protection. Build and inspect unsigned RPM artifacts only in a test environment. See docs/wave-08.md for evidence gates.
