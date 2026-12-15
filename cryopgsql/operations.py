"""Local SQLite migration, backup and integrity primitives."""
import sqlite3
from pathlib import Path

def migrate(conn, version, statements):
    if type(version) is not int or version < 1:
        raise ValueError("Positive migration version required")
    if conn.in_transaction:
        raise ValueError("Migration requires idle dedicated connection")
    conn.execute("BEGIN IMMEDIATE")
    try:
        conn.execute("CREATE TABLE IF NOT EXISTS cryo_migrations(version INTEGER PRIMARY KEY)")
        current = conn.execute("SELECT COALESCE(MAX(version),0) FROM cryo_migrations").fetchone()[0]
        if version != current + 1:
            raise ValueError("Migration version must be next in sequence")
        # Trusted developer-authored statements only. Never accept user/AI SQL here.
        for statement in statements:
            if statement.lstrip().split(None, 1)[0].upper() not in {"CREATE","ALTER","INSERT","UPDATE","DELETE","DROP"}:
                raise ValueError("Unsupported migration statement")
            conn.execute(statement)
        conn.execute("INSERT INTO cryo_migrations VALUES (?)", (version,))
        conn.commit()
    except BaseException:
        conn.rollback()
        raise

def backup(conn, destination):
    if conn.in_transaction:
        raise ValueError("Backup requires idle source connection")
    path = Path(destination)
    with path.open("xb"):
        pass
    try:
        target = sqlite3.connect(path)
        try:
            conn.backup(target)
            if target.execute("PRAGMA integrity_check").fetchone() != ("ok",):
                raise ValueError("Backup integrity failed")
        finally:
            target.close()
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    return path
