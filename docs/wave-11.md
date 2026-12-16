# SQL-OM Wave 11 — supply-chain and installation gates

## Baseline
PR #9 head 15c589c75ed34296a02fabb586bf51bab666ddd8, [run 49718957599](https://github.com/Pierreg99/SQL-OM/actions/runs/49718957599). Five completed Python job logs inspected: 64 tests OK per job (320 executions); macOS 3.12 pending at inspection. Ubuntu 3.12 job 153157556904 confirms DuckDB, PostgreSQL, MySQL, MariaDB, TLS, Tk, DEB install/remove, RPM build/extraction, evidence generation and artifact upload ID 16962348693. Windows 3.12 job 153157557171 confirms MSI build/extraction and upload ID 16963520607. Both artifact metadata records returned by API. Archive contents not independently downloaded/rehashed. Android SDK install, debug app and test APK build, signature inspection, digest and KVM steps success; emulator instrumentation still running at inspection, no runtime acceptance yet. PR #9 externally merged, main 89d3b77acace45c7679439b9f7047fa41b6d0a94 used for new branch. No merge performed in this wave.

## Implementation scope
- Pin build-system setuptools and constrain direct integration/audit versions; not a full transitive hash lock.
- Retain Python pip inspect, pip check, public advisory audit report; scan installed dependencies in an isolated tool environment, no paid API or automatic suppression. Not a complete code audit.
- Resolve Android debug/release/instrumentation runtime components, dependency edges, and file hashes; retain separate scoped inventory. No full Android/OS SBOM or provenance signature claim.
- Verify artifact inventory against package bytes (tamper/extra-file negative test); still unsigned.
- Add native MSI install/uninstall and PKG install/cleanup CI gates with existing path guards, only on disposable runners. PKG cleanup removes known payload and forgets receipt, not a vendor uninstall mechanism. RPM system install remains open.
- Bound approval-queue iterable consumption, scalar parameter size, total bytes, integer range and nonfinite numbers.
- Two new unittest methods (66 defined). All new-head tests NOT_RUN at authoring. Existing matrix max-parallel 2, separate Android job retained.
- Roadmap 78 FOUNDATION / 21 PARTIAL / 1 OPEN, unchanged pending new evidence. License, production signing, full SBOM, independent audit, remaining live adapters, multiwriter durability and Android production release remain incomplete.

## Final baseline observation
macOS 3.12 job 153157557228 completed successfully: 64 tests OK, PKG build/extract/CLI, scoped evidence generation, artifact upload ID 16962574401. All six Python job logs now verified, 384 successful executions. Android job 153157557235 still executing emulator instrumentation at the final baseline check; APK build and signature inspection passed, but no runtime pass is claimed. No confirmed failure in completed baseline jobs. New revision results remain pending.
