"""Bounded CSV ingestion for a dedicated trusted SQLite connection."""
import csv
import io
import re

IDENT = re.compile(r"[A-Za-z_][A-Za-z_0-9]{0,62}")

def import_csv(conn, table, columns, stream, *, max_rows=1000):
    """Append text values to an existing table atomically; no schema creation."""
    columns = tuple(columns)
    if not IDENT.fullmatch(table) or not columns or len(columns)>64 or len(set(c.lower() for c in columns))!=len(columns) or any(not IDENT.fullmatch(c) for c in columns):
        raise ValueError("Invalid import identifiers")
    if not 1<=max_rows<=10000 or conn.in_transaction:
        raise ValueError("Invalid budget or connection already in transaction")
    raw=stream.read(1_000_001)
    if len(raw.encode("utf-8"))>1_000_000:
        raise ValueError("CSV byte budget exceeded")
    reader=csv.reader(io.StringIO(raw,newline=""),strict=True)
    if next(reader,None)!=list(columns):
        raise ValueError("CSV header must match columns")
    rows=[]
    for row in reader:
        if len(row)!=len(columns) or len(rows)>=max_rows or any(len(v.encode("utf-8"))>16384 for v in row):
            raise ValueError("CSV shape or row budget exceeded")
        rows.append(row)
    names=", ".join('"'+c+'"' for c in columns)
    placeholders=", ".join("?" for _ in columns)
    conn.execute("BEGIN IMMEDIATE")
    try:
        conn.executemany(f'INSERT INTO "{table}" ({names}) VALUES ({placeholders})',rows)
        conn.commit()
    except BaseException:
        conn.rollback()
        raise
    return len(rows)
