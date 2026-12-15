# Security / Sicherheit

- Studio binds only to 127.0.0.1, exact Host and POST Origin, JSON content type, request size, socket timeout and CSP. Demo only.
- SQLite query path uses engine-level authorizer, explicit safe functions, query_only, progress deadline and bounded rows. Do not treat SQL string filtering as authorization.
- Bound parameters for untrusted values; table/column identifiers require separate validation.
- Caller must supply a dedicated trusted SQLite connection with no untrusted functions or extensions. The SDK is not a sandbox for malicious database files.
- Migrations intentionally write; only vetted developer-authored statements on separate writable connections. Backup destination must not exist.
- External driver credentials and TLS are caller responsibilities. Do not use production credentials in examples. Provider permissions, RBAC, TLS, resource isolation, fuzzing and third-party audit remain open.
- No network LLM, autonomous DDL or paid API calls. Advisory output is not approval.
- No production release without verified CI, integration testing and explicit approval.
