# SQL-OM Master Wave 03

## Baseline and CI evidence

PR #2 merged before Wave 03. Main `3bf35a1c25311b2d531166df8099f9c1cf330aad` has tree c5d149630392745d2c3d7e4f50e49b092886bae7 (same as prior repair head fd995b4555b87287db8205cf8450c50e0f34be8b).

[Run 49456824992](https://github.com/Pierreg99/SQL-OM/actions/runs/49456824992): inspected four completed job logs. Ubuntu 3.12 and Windows 3.12: 14 tests passed each. Ubuntu 3.10 and Windows 3.10: 14 run, one error in multiple-statement denial subtest (sqlite3.Warning instead of sqlite3.Error). macOS 3.10 in progress; macOS 3.12 queued at inspection. No assertion weakened; convert legacy Warning from execute to ProgrammingError. New regression simulates legacy exception.

## Implementation and boundaries

- Independent immutable SELECT AST: projection, single-table source, one inner equijoin, optional parameter equality. Case-normalized ASCII identifiers, rejects unsupported syntax. General SQL AST, aliases, aggregation, outer joins, optimizer and additional dialects remain open.
- In-memory nonunique hash indexes for equality and joins; incremental insert update; null keys excluded. No persistent index, statistics or concurrency guarantees. Python scalar equality, not full SQL type coercion/collation. Qualified join projection labels.
- Single-session snapshot transactions with begin/commit/rollback and context manager, no nesting, durability, concurrent isolation or crash recovery. Trusted SDK only. Table, row, column, index, scalar, join-work and result limits; not a hard memory sandbox.
- SQLite catalog introspection through fixed read-only query and loopback Studio refresh endpoint. Only table names/DDL, not full columns, foreign keys or remote schema. DOM uses textContent. Existing host/origin policy retained.
- Nine new tests: AST, rejection, SQLite differential join, ambiguity/null, index update, rollback, commit, schema and legacy exception normalization. Total 23 defined. New tests NOT_RUN at authoring; CI must confirm exact new head.

## Roadmap

74 foundation, 2 partial (019 general AST, 050 transaction/concurrency), 24 untouched. None of the new phases are certified until tests and review. Prioritize Python 3.10/3.12 OS matrix, actual browser interaction, persistent storage, parser expansion and external service integration. No merge, paid providers or release.

## DE

Die Engine unterstützt nun einen begrenzten SELECT-Baum, einen inneren Gleichheits-Join, Hash-Indizes und lokale Snapshot-Transaktionen. Das Studio lädt die SQLite-Tabellendefinitionen dynamisch. Keine vollständige SQL-Kompatibilität, keine Paralleltransaktionen und keine dauerhafte Speicherung. Die neun zusätzlichen Tests sind definiert, aber erst nach beobachtetem Lauf abgenommen.
