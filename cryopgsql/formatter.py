"""Canonical formatting for the bounded SELECT AST, not a general SQL parser."""
from .sqlast import parse, Column, Aggregate

DIALECTS = {"sqlite": ("?", '"'), "postgresql": ("%s", '"'), "mysql": ("%s", "`"), "duckdb": ("?", '"'), "mariadb": ("%s", "`")}

def format_sql(sql, dialect="sqlite"):
    placeholder, quote = DIALECTS[dialect]
    ast = parse(sql)
    def ident(name):
        return quote+name+quote
    def expr(e):
        if isinstance(e,int):
            return str(e)
        if isinstance(e,Aggregate):
            return e.name+"("+("*" if e.column is None else expr(e.column))+")"
        if isinstance(e,Column):
            return (ident(e.table)+"." if e.table else "")+ident(e.name)
        raise TypeError("Unsupported expression")
    lines=["SELECT "+("DISTINCT " if ast.distinct else "")+("*" if ast.columns is None else ", ".join(map(expr,ast.columns))),
           "FROM "+ident(ast.table)]
    if ast.join:
        lines.append("INNER JOIN "+ident(ast.join.table)+" ON "+expr(ast.join.left)+" = "+expr(ast.join.right))
    if ast.where:
        lines.append("WHERE "+expr(ast.where)+" = "+placeholder)
    if ast.group:
        lines.append("GROUP BY "+", ".join(map(expr,ast.group)))
    if ast.having:
        lines.append("HAVING "+expr(ast.having.expression)+" "+ast.having.operator+" "+placeholder)
    if ast.order:
        lines.append("ORDER BY "+", ".join(expr(o.expression)+(" DESC" if o.descending else " ASC") for o in ast.order))
    if ast.limit is not None:
        lines.append("LIMIT "+str(ast.limit)+(" OFFSET "+str(ast.offset) if ast.offset else ""))
    return "\n".join(lines)+";"
