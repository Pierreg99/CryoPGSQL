"""Bounded grouping, aggregation and ordering over resolved row tuples."""
from .sqlast import Aggregate, Column
import operator

COMPARISONS = {'=':operator.eq, '!=':operator.ne, '<>':operator.ne, '<':operator.lt, '>':operator.gt, '<=':operator.le, '>=':operator.ge}

def sort_key(value):
    if value is None:
        return (0, 0)
    if isinstance(value, (int, float)):
        return (1, value)
    return (2, value)

def aggregate(name, values, count):
    if name == "COUNT":
        return count if values is None else len(values)
    if not values:
        return None
    if name in ("MIN", "MAX"):
        return (min if name == "MIN" else max)(values, key=sort_key)
    if any(not isinstance(v, (int, float)) for v in values):
        raise ValueError("SUM/AVG require numeric values in this dialect")
    if name == "AVG":
        return sum(float(v) for v in values) / len(values)
    total = 0
    for v in values:
        total += v
        if type(total) is int and not -(2**63) <= total < 2**63:
            raise OverflowError("Integer SUM overflow")
    return total

def execute(ast, fields, resolve, candidates, params, condition, max_results):
    if ast.limit is not None and not 0 <= ast.limit <= max_results:
        raise ValueError("LIMIT outside result budget")
    if not 0 <= ast.offset <= max_results:
        raise ValueError("OFFSET outside result budget")
    exprs = ast.columns
    if exprs is None:
        exprs = tuple(Column(t,c) for t,c in fields)
    if len(exprs) > 128 or len(ast.order) > 128:
        raise ValueError("Projection or ordering budget exceeded")
    def signature(e):
        if isinstance(e, Aggregate):
            return ("agg", e.name, None if e.column is None else resolve(e.column))
        return ("col", resolve(e))
    signatures = tuple(signature(e) for e in exprs)
    grouping = tuple(resolve(c) for c in ast.group)
    having = signature(ast.having.expression) if ast.having else None
    grouped = bool(grouping) or any(s[0]=="agg" for s in signatures) or (having is not None and having[0]=="agg")
    if having is not None and (not grouped or (having[0]=="col" and having[1] not in grouping)):
        raise ValueError("HAVING requires grouped expression")
    if grouped and any(s[0]=="col" and s[1] not in grouping for s in signatures):
        raise ValueError("Nonaggregate columns must appear in GROUP BY")
    orders = []
    for order in ast.order:
        if isinstance(order.expression,int):
            pos = order.expression-1
            if not 0 <= pos < len(exprs):
                raise ValueError("ORDER BY ordinal out of range")
        else:
            sig = signature(order.expression)
            if sig not in signatures:
                raise ValueError("ORDER BY must reference projected expression")
            pos = signatures.index(sig)
        orders.append((pos,order.descending))
    labels = []
    for s in signatures:
        if s[0]=="col":
            t,c = fields[s[1]]
            labels.append(f"{t}.{c}" if ast.join else c)
        else:
            labels.append(s[1]+"("+("*" if s[2] is None else fields[s[2]][1])+")")
    result, groups = [], {}
    if grouped and not grouping:
        groups[()] = []
    seen = 0
    for row in candidates:
        if condition is not None and (row[condition] is None or params[0] is None or row[condition] != params[0]):
            continue
        seen += 1
        if seen > max_results:
            raise ValueError("Intermediate row budget exceeded")
        if grouped:
            groups.setdefault(tuple(row[i] for i in grouping),[]).append(row)
        else:
            result.append(tuple(row[s[1]] for s in signatures))
    for key, rows in groups.items():
        def evaluate(s):
            if s[0]=="col":
                return key[grouping.index(s[1])]
            values = None if s[2] is None else [row[s[2]] for row in rows if row[s[2]] is not None]
            return aggregate(s[1],values,len(rows))
        if having is not None:
            value, bound = evaluate(having), params[-1]
            if value is None or bound is None or not COMPARISONS[ast.having.operator](sort_key(value),sort_key(bound)):
                continue
        result.append(tuple(evaluate(s) for s in signatures))
    if ast.distinct:
        result = list(dict.fromkeys(result))
    for pos, descending in reversed(orders):
        result.sort(key=lambda row:sort_key(row[pos]),reverse=descending)
    if ast.limit is not None:
        result = result[ast.offset:ast.offset+ast.limit]
    return tuple(labels),result
