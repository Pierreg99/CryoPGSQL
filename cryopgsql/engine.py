"""Independent bounded in-memory engine; single session, no persistence."""
from contextlib import contextmanager
from copy import deepcopy
import re
import math
from .sqlast import IDENT, parse, parse_write, Update
from .relational import execute

MAX_ROWS = 10000
MAX_WORK = 1000000
MAX_RESULTS = 10000
MAX_TABLES = 64
MAX_COLUMNS = 64
MAX_INDEXES = 8

def valid_value(value):
    return (value is None or type(value) is bool or
            (type(value) is int and -(2**63) <= value < 2**63) or
            (type(value) is float and math.isfinite(value)) or
            (type(value) is str and len(value) <= 4096))

class Engine:
    def __init__(self):
        self.tables = {}
        self._indexes = {}
        self._snapshot = None

    def create(self, name, columns):
        columns = tuple(columns)
        if not re.fullmatch(IDENT, name) or not 1 <= len(columns) <= MAX_COLUMNS or any(not re.fullmatch(IDENT, c) for c in columns):
            raise ValueError("Invalid schema")
        name, columns = name.lower(), tuple(c.lower() for c in columns)
        if len(set(columns)) != len(columns) or name in self.tables or len(self.tables) >= MAX_TABLES:
            raise ValueError("Duplicate or excessive schema")
        self.tables[name] = (columns, [])

    def insert(self, name, values):
        name = name.lower()
        columns, rows = self.tables[name]
        values = tuple(values)
        if len(values) != len(columns) or not all(map(valid_value, values)) or len(rows) >= MAX_ROWS:
            raise ValueError("Invalid row or row budget exceeded")
        offset = len(rows)
        rows.append(values)
        for (table, col), index in self._indexes.items():
            if table == name:
                value = values[columns.index(col)]
                if value is not None:
                    index.setdefault(value, []).append(offset)

    def create_index(self, table, column):
        table, column = table.lower(), column.lower()
        columns, rows = self.tables[table]
        pos = columns.index(column)
        key = (table, column)
        if key in self._indexes or len(self._indexes) >= MAX_INDEXES:
            raise ValueError("Duplicate or excessive index")
        index = {}
        for offset, row in enumerate(rows):
            if row[pos] is not None:
                index.setdefault(row[pos], []).append(offset)
        self._indexes[key] = index

    def execute_write(self, sql, params=()):
        """Trusted SDK only. Stage rows and indexes before publishing either."""
        ast = parse_write(sql)
        params = tuple(params)
        assignments = ast.columns if isinstance(ast, Update) else ()
        if len(params) != len(assignments)+1 or not all(map(valid_value,params)):
            raise ValueError("Invalid write parameters")
        columns, rows = self.tables[ast.table]
        where = columns.index(ast.where)
        positions = [columns.index(c) for c in assignments]
        replacement, affected = [], 0
        for row in rows:
            if row[where] is not None and params[-1] is not None and row[where] == params[-1]:
                affected += 1
                if isinstance(ast, Update):
                    new = list(row)
                    for i,value in zip(positions,params[:-1]):
                        new[i] = value
                    replacement.append(tuple(new))
            else:
                replacement.append(row)
        staged = self._indexes.copy()
        for key in self._indexes:
            if key[0] == ast.table:
                pos = columns.index(key[1])
                index = {}
                for offset,row in enumerate(replacement):
                    if row[pos] is not None:
                        index.setdefault(row[pos],[]).append(offset)
                staged[key] = index
        self.tables[ast.table] = (columns,replacement)
        self._indexes = staged
        return affected

    def schema(self):
        return {name: {"columns": list(columns), "rows": len(rows),
                       "indexes": sorted(col for table, col in self._indexes if table == name)}
                for name, (columns, rows) in self.tables.items()}

    def begin(self):
        if self._snapshot is not None:
            raise RuntimeError("Nested transactions unsupported")
        self._snapshot = deepcopy((self.tables, self._indexes))

    def commit(self):
        if self._snapshot is None:
            raise RuntimeError("No active transaction")
        self._snapshot = None

    def rollback(self):
        if self._snapshot is None:
            raise RuntimeError("No active transaction")
        self.tables, self._indexes = self._snapshot
        self._snapshot = None

    @contextmanager
    def transaction(self):
        self.begin()
        try:
            yield self
        except BaseException:
            self.rollback()
            raise
        else:
            self.commit()

    def select(self, sql, params=()):
        ast = parse(sql)
        params = tuple(params)
        if len(params) != int(ast.where is not None) + int(ast.having is not None) or not all(map(valid_value, params)):
            raise ValueError("Invalid parameters")
        names = [ast.table] + ([ast.join.table] if ast.join else [])
        if len(set(names)) != len(names):
            raise ValueError("Self joins require aliases, not supported")
        schemas = {name: self.tables[name][0] for name in names}
        fields = [(name, col) for name in names for col in schemas[name]]

        def resolve(column):
            matches = [i for i, (name, col) in enumerate(fields)
                       if col == column.name and (column.table is None or name == column.table)]
            if len(matches) != 1:
                raise ValueError("Unknown or ambiguous column")
            return matches[0]

        condition = resolve(ast.where) if ast.where else None
        left_rows = self.tables[ast.table][1]
        if not ast.join:
            key = fields[condition] if condition is not None else None
            if key in self._indexes:
                candidates = (left_rows[i] for i in self._indexes[key].get(params[0], ()))
            else:
                candidates = iter(left_rows)
        else:
            left, right = resolve(ast.join.left), resolve(ast.join.right)
            split = len(schemas[ast.table])
            if left >= split and right < split:
                left, right = right, left
            if not (left < split <= right):
                raise ValueError("JOIN must compare one column from each table")
            right_rows = self.tables[ast.join.table][1]
            right_pos = right - split
            right_key = fields[right]
            index = self._indexes.get(right_key)
            if index is None and len(left_rows) * len(right_rows) > MAX_WORK:
                raise ValueError("Join work budget exceeded; create index")
            def joined_rows():
                work = 0
                for a in left_rows:
                    value = a[left]
                    if value is None:
                        continue
                    offsets = index.get(value, ()) if index is not None else range(len(right_rows))
                    for offset in offsets:
                        work += 1
                        if work > MAX_WORK:
                            raise ValueError("Join work budget exceeded")
                        b = right_rows[offset]
                        if b[right_pos] is not None and value == b[right_pos]:
                            yield a + b
            candidates = joined_rows()
        return execute(ast, fields, resolve, candidates, params, condition, MAX_RESULTS)
