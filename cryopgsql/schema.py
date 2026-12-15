"""Fixed, read-only SQLite catalog introspection."""
from .core import query

def inspect_schema(conn):
    result = query(conn, "SELECT name, sql FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name", limit=100)
    return {"tables": [{"name": name, "definition": sql} for name, sql in result.rows],
            "truncated": result.truncated}
