"""Immutable AST for the experimental SELECT dialect."""
from dataclasses import dataclass
import re

IDENT = r"[A-Za-z_][A-Za-z_0-9]*"
REF = rf"{IDENT}(?:\.{IDENT})?"
AGG = rf"(?:COUNT|SUM|AVG|MIN|MAX)\s*\(\s*(?:\*|{REF})\s*\)"
EXPR = rf"(?:{AGG}|{REF})"
ORDER = rf"(?:{EXPR}|[0-9]+)(?:\s+(?:ASC|DESC))?"
GRAMMAR = re.compile(
    rf"SELECT\s+(\*|{EXPR}(?:\s*,\s*{EXPR})*)\s+FROM\s+({IDENT})"
    rf"(?:\s+(?:INNER\s+)?JOIN\s+({IDENT})\s+ON\s+({REF})\s*=\s*({REF}))?"
    rf"(?:\s+WHERE\s+({REF})\s*=\s*\?)?"
    rf"(?:\s+GROUP\s+BY\s+({REF}(?:\s*,\s*{REF})*))?"
    rf"(?:\s+ORDER\s+BY\s+({ORDER}(?:\s*,\s*{ORDER})*))?"
    rf"(?:\s+LIMIT\s+([0-9]+))?\s*;?", re.I)

@dataclass(frozen=True)
class Column:
    table: str | None
    name: str

    @classmethod
    def parse(cls, text):
        parts = text.lower().split(".")
        return cls(None, parts[0]) if len(parts) == 1 else cls(*parts)

@dataclass(frozen=True)
class Aggregate:
    name: str
    column: Column | None

@dataclass(frozen=True)
class Join:
    table: str
    left: Column
    right: Column

@dataclass(frozen=True)
class Order:
    expression: Column | Aggregate | int
    descending: bool = False

@dataclass(frozen=True)
class Select:
    table: str
    columns: tuple[Column | Aggregate, ...] | None
    join: Join | None
    where: Column | None
    group: tuple[Column, ...] = ()
    order: tuple[Order, ...] = ()
    limit: int | None = None

def expression(text):
    match = re.fullmatch(rf"(COUNT|SUM|AVG|MIN|MAX)\s*\(\s*(\*|{REF})\s*\)", text, re.I)
    if not match:
        return Column.parse(text)
    name, arg = match.groups()
    if arg == "*" and name.upper() != "COUNT":
        raise ValueError("Only COUNT accepts *")
    return Aggregate(name.upper(), None if arg == "*" else Column.parse(arg))

def parse(sql):
    if not isinstance(sql, str) or len(sql) > 16000:
        raise ValueError("Invalid SQL length")
    match = GRAMMAR.fullmatch(sql.strip())
    if not match:
        raise ValueError("Unsupported SELECT syntax")
    columns, table, joined, left, right, where, group, order, limit = match.groups()
    orders = []
    for item in order.split(",") if order else ():
        token = re.fullmatch(r"(.+?)(?:\s+(ASC|DESC))?", item.strip(), re.I)
        expr, direction = token.groups()
        orders.append(Order(int(expr) if expr.isdigit() else expression(expr), (direction or "").upper() == "DESC"))
    return Select(table.lower(), None if columns == "*" else tuple(expression(c.strip()) for c in columns.split(",")),
                  Join(joined.lower(), Column.parse(left), Column.parse(right)) if joined else None,
                  Column.parse(where) if where else None,
                  tuple(Column.parse(c.strip()) for c in group.split(",")) if group else (),
                  tuple(orders), int(limit) if limit else None)
