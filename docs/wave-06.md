# SQL-OM Wave 06 — verification and bounded integration

## Observed baseline
PR #5 head eafbc2a636a4885c8eb4d7b334afe6ea157953e7. Run [49716753444](https://github.com/Pierreg99/SQL-OM/actions/runs/49716753444), all six individual job logs inspected: 46 tests OK per job (276 successful executions); no failures reported. Ubuntu Python 3.12 job 153150235525 built cryopgsql_0.1.0-1_all.deb, inspected and extracted it, then queried count=3 through extracted package code. No system install/signature claim. Benchmark same job: 1,000 rows, 2 repetitions, scan median 24,650.5 ns, covering index median 3,906 ns. Specific microbenchmark only.

## Changes and reproducible gates
- Phase 020: formatter for existing SELECT AST, SQLite/PostgreSQL/MySQL/DuckDB quoting and driver placeholders. Input syntax remains the restricted unquoted experimental grammar; not a full SQL dialect parser or general round-trip formatter.
- 030: live embedded DuckDB script and CI step (pinned dependency). Other external servers remain untested. No cloud account used.
- 038: schema graph nodes and foreign-key edges from trusted dedicated SQLite catalog, demo studio read-only view, not an editable ER designer.
- 049/060: WAL checkpoint using same-directory fsynced temp file, atomic replacement and POSIX directory fsync, explicit idle state, poisoned handle on I/O failure. No multiprocess or power-loss certification.
- 068/070: opt-in localhost Ollama HTTP adapter, bounded response, no redirects, proposals enter existing approval queue; mocked provider test only. No live model invocation or paid API.
- 079: standalone localhost bearer-token demo REST endpoint, no CORS, fixed host, parameter/budget controls, read-only authorizer. Run python -m cryopgsql.localapi; token generated per process and printed locally. Do not expose remotely. No RBAC/TLS/vault claim.
- Six new unittest methods (52 defined total), actual HTTP loopback and checkpoint cases. New revision results NOT_RUN at authoring.
- Existing unsigned DEB build verified on previous exact revision; new head requires replay. MSI/PKG/RPM/APK, signed releases, real browser interaction, remaining live engines, concurrency and license decision remain open.

## Status
78 FOUNDATION, 15 PARTIAL, 7 OPEN. No automatic merge or production release. The roadmap is evidence-gated; foundation is not full acceptance.
