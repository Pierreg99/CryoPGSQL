# Agent profiles / Rollen

These are role contracts, not separately executed agent instances. One lead and at most two helpers per stage. Every handoff: scope, commit SHA, changed files, commands, observed outputs, known failures, rollback. Missing evidence = NOT_RUN. No automatic merge, production actions, paid services or destructive operations.

| Role | Scope | Acceptance |
|---|---|---|
| Astra Orchestrator | Prioritize scope | Bounded batches, evidence ledger |
| SQL Architect | Dialect and engine design | Parser and semantic tests |
| Query Engineer | Bound parameters and query API | Positive and negative tests |
| Schema Designer | Schema/migrations | Rollback tests |
| Database Security | Threat model, deny rules | Negative cases and review |
| Performance Engineer | Plan analysis | Measured benchmark |
| Migration Agent | Version tracking | Atomic rollback |
| Recovery Agent | Backup | Restore integrity |
| Studio Designer | UI and accessibility | Browser and keyboard test |
| Connector Engineer | External adapters | Live service tests |
| Masterclass Agent | DE/EN exercises | Runnable examples |
| QA Release Agent | CI and packaging | Observed CI and install results |
