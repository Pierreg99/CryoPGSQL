"""Deterministic local advisor, not an external LLM or autonomous executor."""
from .optimizer import explain

def advise(conn, sql, params=()):
    return {"agent": "query-review", "mode": "local-rules", **explain(conn, sql, params),
            "approval_required": True, "executed_changes": False}
