"""Independent experimental in-memory relational engine; not SQL-standard compliant."""
import re

IDENT = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")
SELECT = re.compile(r"SELECT\s+(\*|[A-Za-z_][A-Za-z_0-9]*(?:\s*,\s*[A-Za-z_][A-Za-z_0-9]*)*)\s+FROM\s+([A-Za-z_][A-Za-z_0-9]*)(?:\s+WHERE\s+([A-Za-z_][A-Za-z_0-9]*)\s*=\s*\?)?\s*;?", re.I)

class Engine:
    def __init__(self):
        self.tables = {}
    def create(self, name, columns):
        columns = tuple(columns)
        if not IDENT.fullmatch(name) or not columns or any(not IDENT.fullmatch(c) for c in columns) or len(set(columns)) != len(columns):
            raise ValueError("Invalid schema")
        if name in self.tables:
            raise ValueError("Table exists")
        self.tables[name] = (columns, [])
    def insert(self, name, values):
        columns, rows = self.tables[name]
        values = tuple(values)
        if len(values) != len(columns) or any(type(v) not in (int, float, str, bool, type(None)) for v in values):
            raise ValueError("Invalid row")
        rows.append(values)
    def select(self, sql, params=()):
        match = SELECT.fullmatch(sql.strip())
        if not match:
            raise ValueError("Only SELECT projection and optional WHERE column = ? supported")
        projection, name, where = match.groups()
        columns, rows = self.tables[name]
        selected = columns if projection == "*" else tuple(c.strip() for c in projection.split(","))
        indices = [columns.index(c) for c in selected]
        if len(params) != int(where is not None):
            raise ValueError("Invalid parameter count")
        condition = columns.index(where) if where else None
        return selected, [tuple(row[i] for i in indices) for row in rows if condition is None or (row[condition] is not None and params[0] is not None and row[condition] == params[0])]
