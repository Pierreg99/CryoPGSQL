# Architecture / Architektur

Browser (loopback only) → HTTP handler → SQLite authorizer + execution budgets → ephemeral demo database.

CLI → query/plan → demo or explicitly selected read-only SQLite file.
Python SDK → native connector factory → caller-owned external client.
Trusted maintenance SDK → separate writable SQLite connection → migration / backup.
Experimental Engine → independent in-memory table storage + constrained SELECT parser, joins, hash indexes, aggregates, DISTINCT, HAVING, sorting, OFFSET, parameterized trusted SDK updates/deletes and snapshot transactions.
PersistentEngine SDK → exclusive lock + bounded checksummed full-state WAL frames + fsync on commit + recovery.

Do not expose studio to a network, proxy or untrusted local users. External adapters are not subject to SQLite policy. They intentionally return native driver clients, not a unified remote query executor. The experimental persistent SDK is single-writer, local-filesystem only; idle checkpoint/compaction supported; no multi-session isolation, full SQL compatibility or certified power-loss resilience. Python is the initial runtime; Rust/Tauri/Kotlin are later architecture candidates, not dependencies of this implementation.
