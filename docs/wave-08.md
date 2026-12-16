# SQL-OM Wave 08 — mobile, package and catalog foundations

## Observed Wave 07 evidence
PR #6 head 731ce8c2a006aa1e88853b10f3f2eb4fd10822d4, [run 49717581938](https://github.com/Pierreg99/SQL-OM/actions/runs/49717581938). Five completed job logs inspected: 57 tests OK each (285 successful executions), including both child-process WAL exit cases. Windows 3.10/3.12, Ubuntu 3.10/3.12, macOS 3.12 passed. macOS 3.10 job 153152985604 queued at inspection; not accepted. Ubuntu 3.12 job 153152986058 contains LIVE_DUCKDB_OK, LIVE_POSTGRESQL_OK, LIVE_TLS_OK, NATIVE_TK_SMOKE_OK, DEB build, Setting up cryopgsql and Removing cryopgsql. No confirmed failure observed. No new-head acceptance inferred.

PR #6 was externally merged while inspecting. Main 2bc82056bcc9762acbbaf73fb396d5c9c0719410 tree e43fcbc8a89be11c3e371efb77df2fc0587f6e6f equals inspected Wave 07 tree. New branch continues from main; no merge performed by this wave.

## Implementation scope
- 040/099: native Java Android application using Android SQLite, no WebView, INTERNET permission or external credentials. Fixed parameterized demo filters and explain view. AGP 8.6.1, Gradle 8.7, JDK 17, compile/target 35, min 23. Debug app and instrumentation APK build/signature inspection gate. No emulator/device execution yet; instrumentation code authored but NOT_RUN. Debug signing only; no Play publication. No arbitrary SQL input or shared Python engine on Android.
- 030: local MySQL 8.4 CI service, bound parameters and server-side read-only transaction denial test. Pinned Python driver; Docker tag not digest-pinned. No cloud account.
- 080: bounded offline marketplace metadata search, explicit human review, hash verification and removal. No download, installation, sandbox or signature authority. Two new unit-test methods.
- 098: unsigned noarch RPM build and extract smoke on Ubuntu. Not a real RPM-distribution system install. License metadata is explicitly undeclared, not a license grant. Existing DEB tests preserved.
- 090: DE/EN exercises and mobile build guidance.

## Reproduction
Android: install JDK 17, Gradle 8.7, Android SDK 35/build-tools 35.0.0; cd android; gradle --no-daemon assembleDebug assembleDebugAndroidTest. For device testing on a separately provisioned emulator: gradle connectedDebugAndroidTest. No such device result is claimed here.
RPM: sh install/build-rpm.sh (requires rpmbuild). Inspect with rpm -qip; extract with rpm2cpio and cpio before trying installation on a disposable compatible system.
Python: python -m unittest discover -s tests -v (59 defined test methods total). All new-head tests and builds NOT_RUN at authoring.

## Remaining
78 FOUNDATION, 20 PARTIAL, 2 OPEN (010 formal license and 100 signed releases/end acceptance). Foundation is not full acceptance; phase 099 remains partial because debug build is not production build. Android runtime, Windows MSI, macOS PKG, RPM system install, remote RBAC/vault, real model inference, other external engines, power-loss certification and full marketplace remain unmet. No paid API, release or automatic merge.

## Final baseline and Android test configuration
macOS 3.10 job remained queued at final baseline inspection.
Android test build uses AndroidX runner 1.6.2 and AndroidX JUnit 1.2.1 with android.useAndroidX enabled. Instrumentation runtime remains NOT_RUN.
