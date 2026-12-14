# Connectors / Datenbankadapter

The registry maps 15 targets to optional native clients. SQLite is the only bundled connector. The experimental CryoPGSQL engine is the 16th target and is exposed separately.

| Target | Python package | Status |
|---|---|---|
| PostgreSQL | psycopg | Factory defined; live integration NOT_RUN |
| MySQL | mysql-connector-python | Factory defined; live integration NOT_RUN |
| MariaDB | mariadb | Factory defined; live integration NOT_RUN |
| SQLite | stdlib | Bundled; test provided |
| SQL Server | pyodbc | Factory defined; live integration NOT_RUN |
| Oracle | oracledb | Factory defined; live integration NOT_RUN |
| DuckDB | duckdb | Factory defined; live integration NOT_RUN |
| ClickHouse | clickhouse-connect | Factory defined; live integration NOT_RUN |
| CockroachDB | psycopg | Factory defined; live integration NOT_RUN |
| Firebird | firebird-driver | Factory defined; live integration NOT_RUN |
| IBM Db2 | ibm-db | Factory defined; live integration NOT_RUN |
| Snowflake | snowflake-connector-python | Factory defined; live integration NOT_RUN |
| BigQuery | google-cloud-bigquery | Factory defined; live integration NOT_RUN |
| Redshift | redshift-connector | Factory defined; live integration NOT_RUN |
| SAP HANA | hdbcli | Factory defined; live integration NOT_RUN |
| CryoPGSQL | internal | Experimental SELECT subset; test provided |

Example: `from cryopgsql.adapters import connect`; `connect("sqlite", database=":memory:")`. For external providers install the appropriate dependency and use its documented native connection options; the returned API differs across drivers. Authentication, TLS, client lifecycle, costs and least privilege remain caller responsibilities. No credentials in CLI arguments, source or CI.
