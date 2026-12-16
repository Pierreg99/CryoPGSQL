# SQL-OM Wave 09 — emulator and package acceptance gates

## Observed exact-head baseline
PR #7 head c51e0a0652f6233e089cd673d04ab56e4b4e5c9e, [run 49718106300](https://github.com/Pierreg99/SQL-OM/actions/runs/49718106300). All six Python job logs individually inspected: 59 tests OK per job, 354 successful executions. Ubuntu 3.12 job 153154709305 contains LIVE_DUCKDB_OK, LIVE_POSTGRESQL_OK, LIVE_TLS_OK, NATIVE_TK_SMOKE_OK and LIVE_MYSQL_OK, successful RPM build/extract/CLI, DEB build/install/remove. Android job 153154709401 failed before compilation at sdkmanager: command not found, exit 127. Neither APK nor instrumentation ran. Wave 07 macOS 3.10 job 153152985604 remained queued at inspection; later Wave 08 macOS 3.10 passed but is not evidence for the older SHA.

PR #7 externally merged; main e7306495e78b9f1e91e6aa955328bc3054504d8f has tree 0994ee7d8be7dfdd1c91f6cf5b8c2e5461b0d36d matching Wave 08. No merge performed by this wave.

## Bounded changes
- 040/099: add explicit Android SDK setup before sdkmanager, preflight executable paths, API 35 x86_64 emulator instrumentation job step on existing Android runner, KVM check, artifact retention, UI control IDs and ActivityScenario test exercising filters, explain and recreation. SDK repair is authored, not yet verified. No physical device or signed production build.
- 098: WiX 4.0.5 unsigned x64 MSI generator with administrative extraction + CLI gate; native macOS pkgbuild unsigned PKG with expand-full + CLI gate. Existing Python required; no bundled interpreter. No Windows/macOS production installation or notarization.
- 030: native MariaDB connector disposable server integration with bound parameters and server read-only write denial. No external service credentials.
- 058/079: reject duplicate authentication/framing headers, non-scalar parameters, bool, out-of-range integers, and nonfinite numbers in local REST endpoint. New regression test; not remote production hardening.
- CI matrix max-parallel 2, existing Android job, no additional cloud services. Android timeout 35 minutes. New dependency versions pinned where specified; action tags and Docker tags not immutable.
- 60 defined Python tests, two Android instrumentation methods, additional live and package gates. New revision results NOT_RUN at authoring.
- Roadmap remains 78 FOUNDATION / 20 PARTIAL / 2 OPEN: implementation additions do not close acceptance gates. License and release signing decisions remain open.

## Reproduction
Use existing CI YAML for exact commands. Android emulator requires KVM and SDK system image; a missing capability must be reported, not bypassed. Native package scripts require their target toolchains. Use only disposable test fixtures. No paid API, release or automatic merge.
