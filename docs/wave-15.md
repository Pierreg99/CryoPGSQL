# SQL-OM Wave 15 — requested Wave 05 delta on current Wave 14 main

## Pinned baseline and evidence
Requested historical PR #4 e611bdddfe0bee144ce2f303025373910a61b054 already merged. Run [49457534611](https://github.com/Pierreg99/SQL-OM/actions/runs/49457534611): six individual job logs, 35 tests OK each, 210 successful executions.
Current main `2e856934cf0943ceb5034f2aea994570773ca919`, tree 37e1d7702a403d0dcd35c43dcd6a7716399bc5bb. No open PR on inspection. Contains Waves 05–14; existing checkpoint, compaction, crash tests (Wave 07), SDK, integrations and release tooling preserved. Current main [49723472453](https://github.com/Pierreg99/SQL-OM/actions/runs/49723472453): six individual Python job logs show 71 tests OK each (426 executions); all eight job conclusions success including Android and attest. Ubuntu hash lock replay marker observed. No confirmed failure to repair. Historical evidence is not a new-head result.

## Delta: phases 019, 020, 049, 050, 060
- SELECT DISTINCT over projected values (before sort/limit); HAVING one grouped expression compared with a bound parameter (=, !=, <>, <, >, <=, >=); OFFSET only with bounded LIMIT. NULL comparisons do not pass HAVING; WHERE parameter precedes HAVING parameter. ORDER BY projected expressions or ordinals, unchanged. Formatter retains all new clauses across supported placeholder dialects. Not a general SQL parser, no alias/nested expression/HAVING conjunction support.
- Trusted independent engine SDK: execute_write supports parameterized UPDATE table SET col=?, ... WHERE col=? and DELETE FROM table WHERE col=?. Mandatory equality predicate, no unbounded write or SQL text interpolation. Returns matched row count. Validate entire statement and parameters, stage row replacement and all table indexes before assigning. PersistentEngine requires explicit transaction; rollback and WAL recovery preserve updated indexes. No changes to read-only SQLite or HTTP authorization; write API is not exposed over Studio, REST or remote adapters. No concurrency claim.
- Existing same-directory checkpoint and compaction retained. Correct stale architecture documentation; add real child-process exit tests after actual os.replace, during an intentionally partial fsynced frame, and after actual commit fsync before acknowledgment. Tests use disposable files only; recover stale lock only after child exit confirmed. This is process failure injection, not physical power-cut or filesystem certification. No automatic stale lock removal.
- 8 new unittest methods (79 total) including SQLite differential SELECT/write comparisons, formatter replay, negative queries, rollback, compaction and three child exits. New revision NOT_RUN at authoring. Local git ls-remote blocked by DNS. Preserve existing 71 methods and all existing CI gates. No extra CI runs explicitly triggered.

## Usage
```python
from cryopgsql.storage import PersistentEngine
with PersistentEngine("trusted-local.wal") as db:
    with db.transaction():
        db.create("sales", ["id", "category", "amount"])
        db.insert("sales", (1, "tools", 12))
        db.execute_write("UPDATE sales SET amount=? WHERE id=?", (15, 1))
    print(db.select("SELECT DISTINCT category,SUM(amount) FROM sales GROUP BY category HAVING SUM(amount)>? ORDER BY 1 LIMIT 10 OFFSET 0", (0,)))
    db.checkpoint()
```

## Remaining gates
Roadmap from current main: 78 FOUNDATION, 21 PARTIAL, 1 OPEN. Preserve this status: limited SQL and recovery extensions do not certify general AST, concurrency, durability or disaster recovery. Formal license still requires owner decision. No provider spending, deployment, release or merge. Further phases: inspect exact-head CI and outstanding acceptance from Wave 14, continue live database matrix, multi-target locks, full SBOM, independent security audit, production signing under separate approval.

## DE
Der frühere Wave-05-Auftrag wird als Delta auf dem aktuellen Wave-14-Stand umgesetzt. UPDATE/DELETE sind ausschließlich über das vertrauenswürdige lokale SDK mit Pflichtprädikat möglich. SELECT erhält DISTINCT, HAVING und OFFSET. Bestehende Kompaktierung wird nicht doppelt implementiert. Drei neue Kindprozess-Tests erweitern die Recovery-Abdeckung, ohne einen Stromausfallnachweis zu behaupten. Kein automatischer Merge.
