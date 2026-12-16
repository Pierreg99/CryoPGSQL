# SQL-OM Wave 14 — fixed reviewed lock and verified package index

## Baseline acceptance
PR #13 exact head 5233e5a44ac8a052a61ca180d6dbdbc1f4fb0890, [run 49720933709](https://github.com/Pierreg99/SQL-OM/actions/runs/49720933709), conclusion success. Individually inspected six Python job logs: 70 tests OK each (420 executions), Ubuntu job 153164050258: MariaDB compatibility, PostgreSQL, DuckDB, MySQL, TLS, RPM native installation/removal, clean scoped Python audit and HASH_LOCK_REPLAY_OK. DEB and native Tk steps succeeded. Windows job 153164050338 MSI install/remove; macOS 153164050388 PKG install/cleanup. Android 153164050119 started and finished two tests on API 35 x86_64 emulator; APK signature/build, resolved CycloneDX conversion and upload succeeded. Main-only attestation job skipped by design. No confirmed failure to repair in this baseline.

## Independent artifact verification
Downloaded audit ZIP 16964111702, independently computed archive SHA-256 80256a7e619fcdc64164dcf21ba56c7a901019a1394649718d63428ff5513e09 (matches API), inspected actual lock and advisory JSON: six distributions, zero findings, no mariadb native binding. Downloaded all four platform ZIPs, matched archive SHA-256 to API and compared each of six enclosed package byte lengths and digests against build-evidence.json. All matched; checkout SHA 6a8eebe02b3f353988346256ff2cf5402142c6a0, run 49720933709. See release/preview-wave13.json and docs/packages.md.

## Bounded changes
- Phase 100: source-controlled Linux x86_64 Python 3.12 wheel lock, copied from audited CI artifact. CI downloads only matching hashed binary wheels, installs offline into a dedicated venv before test execution, and compares regenerated lock with the source lock. Retain prior audit and offline replay. No unapproved hash updates.
- Phase 098/100: new verified artifact manifest and package index; regression rejects unrecorded archive members. Historical preview staging remains blocked. No signing or release publication in this wave.
- 71 defined Python tests; new-head CI NOT_RUN at authoring. Full SBOM (native components, OS and build tooling), multi-target immutable locks, independent security audit, production signing, license and 21 partial phases remain open. No automatic merge or paid API. Roadmap unchanged.
