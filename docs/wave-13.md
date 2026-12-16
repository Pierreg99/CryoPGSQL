# SQL-OM Wave 13 — lock replay, SBOM graph and provenance gates

PR #12 externally merged; main 4e01d9f85ea98acd12b8716bd02c6a1c7bcada88 matches inspected Wave 12 continuation. Exact head c106bd8dcf2eaf6b67837c95de78f73e21aa4058, CI [49720479420](https://github.com/Pierreg99/SQL-OM/actions/runs/49720479420). Three completed Python job logs inspected: 68 tests each, 204 successful executions. Ubuntu 3.12 job 153162572617 confirms LIVE_MARIADB_COMPAT_OK, DuckDB, PostgreSQL, MySQL, TLS, RPM install/remove, artifact inventory verification and **No known vulnerabilities found** in scoped Python advisory audit. Native MariaDB binding remains quarantined. No claim of independent security audit or native library remediation. Other matrix jobs and emulator still pending at initial inspection.

## Changes
- 030/020: preserve tested MariaDB compatibility route and previous native installers.
- 100: generate and replay target-specific transitive Python wheel hash lock on Ubuntu 3.12 using audited version list; offline installation from wheelhouse, pip check and connector imports. No pre-verified source-controlled hash lock claimed.
- 099/100: convert resolved Android runtime dependency graphs into scoped CycloneDX inventories with Maven purl and references; original hashes retained. Full platform/embedded library SBOM remains open.
- 100: separate main-only, all-gates-passed same-run provenance attestation job. No PR signing permissions, no historical artifact signing, no production release. GitHub public repository visibility verified. Attestation support/configuration and actual signature still require evidence. Existing historical preview hold remains.
- Two new unit-test methods: 70 defined. New-head CI NOT_RUN at authoring.
- Roadmap 78 FOUNDATION / 21 PARTIAL / 1 OPEN unchanged. Formal license, complete SBOM, immutable source-controlled locks, package signing and independent security acceptance remain unmet. No automatic merge or paid API.

## Final baseline observation
Windows 3.12 job 153162572485 completed with 68 tests OK, MSI native system install/remove, artifact inventory verified, archive upload 16964235670. Four Python logs verified, 272 successful executions. Ubuntu archive 16964450022 and security audit archive 16963961116 confirmed via artifact API. Android debug archive 16963727965 listed, but Android job still in progress at last job-status observation; no emulator result claimed for this revision. Both macOS jobs still running. No confirmed failure in completed baseline jobs. Historical Wave 12 before remediation had all four native install gates and two Android tests verified; that is not evidence for the new revision. New-head results remain pending.
