# SQL-OM package preview index

Verified Wave 10 CI run [49718957599](https://github.com/Pierreg99/SQL-OM/actions/runs/49718957599), head 15c589c75ed34296a02fabb586bf51bab666ddd8. All six Python jobs and Android job succeeded, 384 Python executions and two Android emulator instrumentation tests. These are unsigned desktop/test debug APK packages, not production releases.

| Package archive | Link | SHA-256 (archive) |
|---|---|---|
| sqlom-packages-ubuntu-latest | [Download](https://github.com/Pierreg99/SQL-OM/actions/runs/49718957599/artifacts/16962348693) | `43eb4c0daff55d0b9cae6881ce2fd1fad2a8e8f742a60b58088710b10374fcb4` |
| sqlom-packages-windows-latest | [Download](https://github.com/Pierreg99/SQL-OM/actions/runs/49718957599/artifacts/16963520607) | `588fed2466e99fea1023410fd11e006f81620ca3eb77e61f5e68e12062b2abb9` |
| sqlom-packages-macos-latest | [Download](https://github.com/Pierreg99/SQL-OM/actions/runs/49718957599/artifacts/16962574401) | `6425b272bc54cc233c7cb3fe6c13a2fb819402566c31fca243b3d5a4b44cd065` |
| sqlom-android-debug | [Download](https://github.com/Pierreg99/SQL-OM/actions/runs/49718957599/artifacts/16963151798) | `286124bc43560feb23c8d71dc400c889a56bd91daa37eeb55201e1d637d22a79` |

The archive links are subject to GitHub permissions and seven-day expiration. The new manual Stage reviewed package preview workflow can create an unpublished draft prerelease, after verifying the successful exact run, archive hashes, and each enclosed package's build record and file hash. It cannot publish a production release and refuses an existing release. The workflow must be available on the default branch and manually dispatched; it has not been executed. No tag or release was created by this wave. Owner license and security approval remain mandatory before publication.

Wave 11 package archives are not promoted as a complete set because its security audit step failed and some jobs were still running at inspection.

## Security hold (Wave 12 continuation)
Wave 12 CI audit reported PYSEC-2026-217 / CVE-2026-44172 against optional mariadb 1.1.12. Historical archives remain test-only, not production-approved. Do not publish the older draft or promote any current package set until a clean audit and explicit approval. Native MariaDB binding is quarantined in the continuation branch; compatibility route pending live verification.
