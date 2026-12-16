# SQL-OM Wave 05 — acceptance and SDK

Repository ID 1496930541; renamed from CryoPGSQL. PR #1 was merged 2026-12-15; PRs #2–#4 also merged. Baseline main 5179fdb7d1ddfab87fd7232dab914de6fd57d00c. No open PR existed on inspection.

## Observed evidence before changes
Historical PR #1 CI failures are documented in wave-02.md. Wave 04 PR #4 head e611bdddfe0bee144ce2f303025373910a61b054, run [49457534611](https://github.com/Pierreg99/SQL-OM/actions/runs/49457534611): six job logs individually inspected, each Ran 35 tests and OK; no error markers. 210 successful test executions across macOS, Windows, Ubuntu × Python 3.10/3.12. Package installation and CLI smoke steps also successful. Main run [49716421826](https://github.com/Pierreg99/SQL-OM/actions/runs/49716421826) queued at inspection; no claim for its completion. Local git ls-remote failed DNS resolution; no new local suite execution.

## Bounded changes (10 phases)
009 contributor workflow; 039 demo-only visual query builder; 060 synthetic torn-tail recovery drill; 066 deterministic benchmark fixture; 067 timing harness (no new measurements claimed); 069 single-process, expiring, single-use read-only query approval; 077 bounded atomic CSV ingestion; 078 trusted local plugin registry lifecycle; 090 bilingual advanced exercises; 098 unsigned DEB build/extract smoke CI step. Added 11 test methods (46 total by source count), including all 15 mocked connector factory contracts and a relational differential check. Mock tests do not establish live driver compatibility.

## Limits
CSV importer accepts trusted existing table/columns, text input and dedicated writable connection only; does not validate domain-specific types. Plugins are trusted in-process code, not sandboxed. Approval is not authentication, and all execution still uses the SQLite authorizer. No model provider or paid API called. No native desktop/Android app, MSI/PKG/RPM build, signed package, remote auth/TLS/vault, marketplace, live external database integration or production acceptance. The DEB step builds and extracts, not system-installs. No formal license chosen without owner approval.

Roadmap: 78 FOUNDATION, 9 PARTIAL, 13 OPEN. Foundation denotes source authored, not complete acceptance. All new tests, browser interaction and package steps NOT_RUN at authoring; inspect exact-head CI before merge.
