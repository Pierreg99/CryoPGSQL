"""Explicit, opt-in connector registry. External drivers must be installed separately."""
from dataclasses import dataclass
from importlib import import_module

@dataclass(frozen=True)
class Connector:
    module: str
    package: str
    factory: str = "connect"

REGISTRY = {
    "postgresql": Connector("psycopg", "psycopg"),
    "mysql": Connector("mysql.connector", "mysql-connector-python"),
    "mariadb": Connector("mysql.connector", "mysql-connector-python"),  # compatibility route; native binding quarantined
    "sqlite": Connector("sqlite3", "stdlib"),
    "sqlserver": Connector("pyodbc", "pyodbc"),
    "oracle": Connector("oracledb", "oracledb"),
    "duckdb": Connector("duckdb", "duckdb"),
    "clickhouse": Connector("clickhouse_connect", "clickhouse-connect", "get_client"),
    "cockroachdb": Connector("psycopg", "psycopg"),
    "firebird": Connector("firebird.driver", "firebird-driver"),
    "db2": Connector("ibm_db_dbi", "ibm-db"),
    "snowflake": Connector("snowflake.connector", "snowflake-connector-python"),
    "bigquery": Connector("google.cloud.bigquery", "google-cloud-bigquery", "Client"),
    "redshift": Connector("redshift_connector", "redshift-connector"),
    "hana": Connector("hdbcli.dbapi", "hdbcli"),
}
def connect(name, **options):
    """Return a native driver client; caller owns credentials, TLS, permissions and lifecycle.
    No generic SQL execution or read-only guarantee for external clients.
    """
    spec = REGISTRY[name]
    try:
        module = import_module(spec.module)
    except ImportError as exc:
        raise RuntimeError(f"Install optional driver: {spec.package}") from exc
    return getattr(module, spec.factory)(**options)
