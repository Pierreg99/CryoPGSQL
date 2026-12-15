"""Immutable AST for a deliberately bounded SELECT dialect, not general SQL."""
from dataclasses import dataclass
import re

IDENT = r"[A-Za-z_][A-Za-z_0-9]*"
REF = rf"{IDENT}(?:\.{IDENT})?"
GRAMMAR = re.compile(
    rf"SELECT\s+(\*|{REF}(?:\s*,\s*{REF})*)\s+FROM\s+({IDENT})"
    rf"(?:\s+(?:INNER\s+)?JOIN\s+({IDENT})\s+ON\s+({REF})\s*=\s*({REF}))?"
    rf"(?:\s+WHERE\s+({REF})\s*=\s*\?)?\s*;?", re.I)

@dataclass(frozen=True)
class Column:
    table: str | None
    name: str

    @classmethod
    def parse(cls, text):
        parts = text.lower().split(".")
        return cls(None, parts[0]) if len(parts) == 1 else cls(*parts)

@dataclass(frozen=True)
class Join:
    table: str
    left: Column
    right: Column

@dataclass(frozen=True)
class Select:
    table: str
    columns: tuple[Column, ...] | None
    join: Join | None
    where: Column | None

def parse(sql):
    if not isinstance(sql, str) or len(sql) > 16000:
        raise ValueError("Invalid SQL length")
    match = GRAMMAR.fullmatch(sql.strip())
    if not match:
        raise ValueError("Supported grammar: SELECT projection FROM table [INNER JOIN table ON column = column] [WHERE column = ?]")
    columns, table, joined, left, right, where = match.groups()
    return Select(table.lower(), None if columns == "*" else tuple(Column.parse(c.strip()) for c in columns.split(",")),
                  Join(joined.lower(), Column.parse(left), Column.parse(right)) if joined else None,
                  Column.parse(where) if where else None)
