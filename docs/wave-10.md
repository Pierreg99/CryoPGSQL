# SQL-OM Wave 10 — security and provenance

## Observed baseline
PR #8 head 427089897fc2457d727988c3adbe2a67a14dbfb8; [run 49718492143](https://github.com/Pierreg99/SQL-OM/actions/runs/49718492143). Four individual successful Python job logs inspected (Windows 3.10/3.12 and Ubuntu 3.10/3.12): 60 tests OK each, 240 executions. macOS 3.10 in progress, 3.12 queued at inspection; PKG not yet verified. Ubuntu 3.12 job 153156029633 confirms LIVE_DUCKDB_OK, LIVE_POSTGRESQL_OK, LIVE_MYSQL_OK, LIVE_MARIADB_OK, LIVE_TLS_OK, NATIVE_TK_SMOKE_OK and DEB install/remove plus RPM build/extracted CLI. Windows 3.12 job 153156029530 confirms MSI build/administrative extraction/CLI, SHA256 C0DDB512EA1DCCD8183D03FC37CC3ED0047D1D4DDB1537A1AB449691E7C1A33F. Android job 153156029093 failed in setup action: sdkmanager now available, action requested obsolete package 'tools', warning Failed to find package 'tools', exit 1. APK and instrumentation skipped. PR #8 externally merged; main 94a8c216b8d8e8f363f0d0c8ab3d188e2e29d6dd matches Wave 09 tree. No merge performed by this wave.

## Implementation and gates
- 040/099: replace implicit setup-android package defaults with explicit platform-tools, Android 35 platform and build-tools 35.0.0. Existing emulator, KVM and artifact steps retained. Actual APK/instrumentation remains NOT_RUN until CI passes.
- 030/020: MariaDB formatter target with qmark parameters, exercised by existing live driver test.
- 058/079: reject duplicate JSON object keys, nonfinite constants, incomplete body, recursion failures; regression tests. Local demo remains loopback-only, not production authentication.
- 098/100: retain generated native package files and SHA-256 inventory, unsigned CI metadata and scoped CycloneDX Python SBOM. Android retains separate digest record. No release signature, OIDC grant, vulnerability audit, full SBOM or publishing.
- Four new unittest methods (64 defined total). All new-head tests NOT_RUN at authoring.
- Roadmap 78 FOUNDATION / 21 PARTIAL / 1 OPEN (010 formal license); phase 100 partial only because evidence scaffolding exists, signed releases still unmet. No phase accepted solely from authored code.
- No paid API or automatic merge. Existing matrix max-parallel 2 maintained.

## Final baseline inspection
Both remaining macOS jobs completed successfully. Job 153156029742 (3.10) ran 60 tests in 37.192 s; job 153156029616 (3.12) ran 60 tests in 36.890 s, both OK. All six individual logs verified: 360 successful Python test executions. macOS 3.12 pkgbuild, full extraction and CLI succeeded; PKG SHA256 b5977032f0b5bc0647a75a2b2e6c3527b1da024f28ad27a98a4b294c63156068. MSI/PKG extraction is not full system installation. Android remains the only confirmed failed job at the inspected baseline. New-head evidence still pending.
