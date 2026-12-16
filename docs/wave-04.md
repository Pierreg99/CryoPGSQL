# SQL-OM Master Wave 04 / Engineering evidence

## Verified baseline
PR #3 at 5324d8e2501b65e4e306ab2292d7241c43bb6d98 merged before this wave. Main `3cf2b5c257e3a2d85a4a358020b320c4a0981859` tree dea1d463b8b48de97f0a05c827447460195079d6. CI [49457151135](https://github.com/Pierreg99/SQL-OM/actions/runs/49457151135): six job logs individually inspected, each Ran 23 tests and OK. Ubuntu, Windows, macOS x Python 3.10/3.12: 138 successful test executions. No confirmed failure to repair.

## New dialect
SELECT projection FROM table [INNER JOIN ... ON col=col] [WHERE col=?] [GROUP BY col,...] [ORDER BY projected expression or ordinal [ASC|DESC],...] [LIMIT integer].
COUNT(*) includes NULL rows; COUNT(col) ignores NULL; SUM/AVG/MIN/MAX return NULL for empty/all-null input. SUM/AVG accept numeric input only, not SQLite text coercion. Integer SUM checks signed 64-bit overflow. Sort NULL < numeric < text, binary codepoint order. Nonaggregate projections must be grouped. No aliases, HAVING, DISTINCT, arbitrary expressions, nested queries, OFFSET or full dialect compliance. Result/intermediate input cap 10,000 rows, ORDER/projection cap 128, join work cap from prior wave. LIMIT is applied after sorting/aggregation, not an execution budget bypass.

## Persistent storage SDK
```python
from cryopgsql.storage import PersistentEngine
with PersistentEngine("local-demo.wal") as db:
    with db.transaction():
        db.create("sales", ["category", "amount"])
        db.insert("sales", ("tools", 12))
        db.create_index("sales", "category")
with PersistentEngine("local-demo.wal") as db:
    print(db.select("SELECT category,SUM(amount) FROM sales GROUP BY category ORDER BY 1"))
```
Use a fresh dedicated trusted path for the first run. File format: magic SQL-OM-WAL-1, then big-endian uint32 payload length, SHA-256 digest, UTF-8 JSON snapshot of logical tables/rows/index declarations. No SQLite dependency in persistence. Every commit appends a complete bounded logical snapshot then flushes and fsyncs before success. Reopen validates every full frame and rebuilds indexes; incomplete final header/payload is truncated, complete digest mismatch fails closed without truncation. No automatic replay of ambiguous commit failure; poisoned handle must close and reopen to determine final state. A sidecar exclusive lock prevents cooperating sessions; stale lock requires manual recovery only after verifying no writer remains. Never use untrusted directories, network filesystems or concurrent threads. No checkpoint/compaction, crash-process test, multiprocess isolation, authenticated WAL, encryption or power-loss certification. 16 MiB per frame, 64 MiB total WAL; full-state snapshot amplification is intentional for the prototype. Directory fsync on POSIX creation only; Windows durability not independently certified.

## Tests and roadmap
12 added test methods (35 total): six relational tests, six storage tests including rollback/reopen, torn tail, corrupted checksum, exclusive lock and fsync failure. New tests NOT_RUN at authoring; CI exact-head verification required. Phase 049 is now PARTIAL; 74 FOUNDATION, 3 PARTIAL (019,049,050), 23 OPEN. No automatic merges, releases or external paid services.

## DE
Die persistente Engine speichert vollständige Transaktionszustände in einem begrenzten, mit Prüfsummen versehenen WAL. Der bestätigte Zustand wird beim erneuten Öffnen wiederhergestellt. Eine beschädigte vollständige Aufzeichnung führt zum Abbruch; unvollständige Enddaten werden abgeschnitten. Mehrbenutzerbetrieb, Checkpoints, echte Prozessabsturz- und Stromausfalltests fehlen. Die SQL-Erweiterung umfasst COUNT, SUM, AVG, MIN, MAX, GROUP BY, ORDER BY und LIMIT in einem eingeschränkten Dialekt. Alle neuen Testfälle müssen durch CI bestätigt werden.
