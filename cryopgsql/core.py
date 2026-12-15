"""Bounded read-only SQLite execution. SQL text is never a security boundary."""
import sqlite3
import time
from pathlib import Path
from dataclasses import dataclass

SAFE_FUNCTIONS = frozenset("abs avg count coalesce glob hex ifnull instr length like lower ltrim max min nullif printf replace round rtrim substr sum total trim typeof upper unicode date datetime strftime julianday json json_extract".split())

@dataclass(frozen=True)
class Result:
    columns: list[str]
    rows: list[tuple]
    truncated: bool

def readonly_authorizer(action, a, b, db, trigger):
    if action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_RECURSIVE):
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_FUNCTION and (b or "").lower() in SAFE_FUNCTIONS:
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY

def setup_authorizer(action, a, b, db, trigger):
    # Python 3.10 does not reliably disable the callback with None.
    # Authorize only the two fixed internal settings during setup.
    if action == sqlite3.SQLITE_PRAGMA and (
        (a or "").lower(), (b or "").lower()
    ) in {("query_only", "on"), ("trusted_schema", "off")}:
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY

def demo():
    conn = sqlite3.connect(":memory:")
    conn.executescript("CREATE TABLE projects(id INTEGER PRIMARY KEY, name TEXT NOT NULL, status TEXT NOT NULL); INSERT INTO projects VALUES(1,'CryoPGSQL','active'),(2,'CryoPG-Katalog','active'),(3,'CryoPG-Routines','planned');")
    return conn

def open_readonly(path):
    uri = Path(path).resolve().as_uri() + "?mode=ro"
    return sqlite3.connect(uri, uri=True, timeout=1)

def query(conn, sql, params=(), *, limit=100, seconds=2.0):
    if not 1 <= limit <= 1000 or not 0 < seconds <= 10:
        raise ValueError("Invalid execution budget")
    if not isinstance(sql, str) or not sql.strip() or len(sql.encode()) > 16000:
        raise ValueError("SQL must be nonempty and <=16KB")
    deadline = time.monotonic() + seconds
    conn.set_authorizer(setup_authorizer)
    try:
        conn.execute("PRAGMA query_only=ON")
        conn.execute("PRAGMA trusted_schema=OFF")
        if hasattr(conn, "setlimit"):
            conn.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 65536)
    finally:
        # Even a setup failure must not leave the setup policy active.
        conn.set_authorizer(readonly_authorizer)
    conn.set_progress_handler(lambda: int(time.monotonic() >= deadline), 500)
    try:
        try:
            cur = conn.execute(sql, params)
        except sqlite3.Warning as exc:
            # Python 3.10 reports multiple statements as Warning, not Error.
            raise sqlite3.ProgrammingError(str(exc)) from exc
        if cur.description is None:
            raise ValueError("Expected a query")
        rows = cur.fetchmany(limit+1)
        return Result([c[0] for c in cur.description], rows[:limit], len(rows)>limit)
    finally:
        conn.set_progress_handler(None, 0)
        # Keep authorizer installed and query_only enabled; caller owns connection.
