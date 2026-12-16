# SQL-OM Wave 07 — native and integration gates

## Observed baseline
PR #6 at 7bb06054285403944666267ba41081ffdf39a0ce, CI [49717114673](https://github.com/Pierreg99/SQL-OM/actions/runs/49717114673). Six actual job logs individually inspected: 52 tests OK each, 312 successful executions across Ubuntu/macOS/Windows and Python 3.10/3.12. Ubuntu 3.12 job 153151448623 reports LIVE_DUCKDB_OK and successful DEB build/extract/CLI smoke. No confirmed failure at that revision. No new-head acceptance inferred.

## Bounded wave (phases 030, 038, 040, 050, 058, 059, 060, 078, 080, 098)
- PostgreSQL 16 disposable local Docker service in existing Ubuntu 3.12 job; pinned psycopg client, parameterized SELECT, server-enforced read-only transaction denial. Not a hosted or production integration. Docker base image tag is not digest-pinned.
- Native Tk desktop demo, entry point cryopgsql-desktop, local read-only query and explain; Ubuntu virtual display smoke gate. No Android app, native Windows/macOS GUI acceptance, or mobile release yet.
- ER demo: keyboard-accessible move up/down for table cards, local layout only, no schema editing, no persistence.
- Role-token capability checks: reader query, analyst query/explain, existing make_handler compatibility. No remote identity service, no tenant isolation. TLS helper uses operator-provided files, TLS >=1.2; verified-client loopback TLS test planned using disposable certificate. No vault or remote exposure.
- Local trusted manifest checksum catalog: does not download, install, sign or sandbox plugins. Hash integrity is not authenticity.
- Real child-process exit tests for committed/uncommitted state and before atomic checkpoint replacement. Test removes stale lock only after child exit. Not sudden power loss or multiprocess isolation.
- Disposable Ubuntu DEB system install/remove gate. Windows MSI, macOS PKG, RPM and signed releases remain open.
- Five added unittest methods (57 defined total), plus explicit live PostgreSQL, TLS and Tk scripts. All new-head tests NOT_RUN at authoring. No LLM call or cloud credential used.

## Reproduction
```sh
python -m unittest discover -s tests -v
python -m cryopgsql.desktop
```
Tk requires a display and OS Tk support. For integration commands see CI YAML; do not reuse the disposable database password or generated certificate in production. API remains local-only; roles are supplied programmatically and the TLS helper is not the default server configuration.

## Remaining
78 FOUNDATION, 19 PARTIAL, 3 OPEN (010,099,100); Android remains unmet within 040/099. All 19 partial phases need further acceptance. No formal license decision without owner approval. No automatic merge or release.
