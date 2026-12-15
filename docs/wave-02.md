# SQL-OM Wave 02 — CI compatibility repair

Same repository ID 1496930541, renamed from CryoPGSQL to SQL-OM. Baseline `16b7a088aa81aface1685d187226021b47e8d0d1`.

## Verified historical CI
- PR run [49398999853](https://github.com/Pierreg99/SQL-OM/actions/runs/49398999853): Python 3.10 Ubuntu, Windows, macOS failed; Python 3.12 Ubuntu and Windows passed; macOS 3.12 cancelled.
- Push run [49398971242](https://github.com/Pierreg99/SQL-OM/actions/runs/49398971242): all three Python 3.10 jobs failed; all three Python 3.12 jobs passed.
- Logs show `sqlite3.DatabaseError: not authorized` at core.py line 39, `PRAGMA query_only=ON`, following `set_authorizer(None)`. Python 3.10 authorizer reset is incompatible with this approach. Twelve error reports (including subtests) occur in a ten-test suite.
- A narrowly scoped setup callback now accepts only fixed internal PRAGMAs. Strict authorization is restored in a finally block, including setup failure. No SQL supplied by a caller runs under the setup policy.
- Four regression tests cover callable-only reset, policy scope, repeat query and setup exception. New results NOT_RUN at authoring.
- Avoid duplicate push+PR matrices on feature branches; retain main push and PR matrices. Print interpreter and SQLite versions for diagnosis.

## Gates
Preserve ten existing tests; verify all fourteen on Python 3.10 and 3.12 across all three operating systems. No automatic merge. The 29 open roadmap phases remain open until further implementation and evidence. No external service tests, production certification, native installers or paid providers in this wave.
