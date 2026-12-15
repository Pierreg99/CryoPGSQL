<p align="center"><img src="assets/banner.svg" alt="CryoPGSQL — Universal Database Engineering Lab" width="900"></p>

<p align="center">
<a href="docs/README.de.md"><img alt="Deutsch" src="https://img.shields.io/badge/Sprache-DE-0891b2"></a>
<a href="docs/masterclass.en.md"><img alt="Masterclass" src="https://img.shields.io/badge/Explore-Masterclass-6366f1"></a>
<a href="docs/roadmap.md"><img alt="Roadmap" src="https://img.shields.io/badge/Roadmap-100_phases-0d9488"></a>
<a href="docs/security.md"><img alt="Security" src="https://img.shields.io/badge/Security-Read_first-d97706"></a>
<a href="https://github.com/Pierreg99/SQL-OM/actions"><img alt="CI runs" src="https://img.shields.io/badge/CI-View_runs-334155"></a>
</p>

# SQL-OM (CryoPGSQL)
**Local-first SQL engineering lab · Experimental · Not production ready**

[Quickstart](#quickstart) · [Deutsch](docs/README.de.md) · [English masterclass](docs/masterclass.en.md) · [Architecture](docs/architecture.md) · [Connectors](docs/connectors.md) · [Agent profiles](agents/README.md) · [Roadmap](docs/roadmap.md)

## Quickstart

Python 3.10+ and pip required. From the repository root:

```sh
python -m pip install .
cryopgsql query "SELECT * FROM projects"
cryopgsql explain "SELECT * FROM projects WHERE id=1"
cryopgsql drivers
cryopgsql studio
```

Open http://127.0.0.1:8765 for the local demo studio. The browser only queries an ephemeral seeded database. For your own SQLite file use the CLI with `--db path/to/file.db`; use trusted local files only. The CLI query path is read-only. The Python SDK has separate trusted migration/backup functions.

## Engineering cockpit

| Area | Foundation |
|---|---|
| SQL Core | SQLite execution, bound parameters, limits |
| Engine | Independent SELECT subset, joins, aggregates, indexes, experimental WAL SDK |
| Studio | Local browser editor, result and plan |
| Connectors | 15 driver registry entries, SQLite built in |
| Data pipeline | CSV export foundation |
| Optimizer | SQLite EXPLAIN QUERY PLAN |
| Security | Authorizer, deadline, loopback and origin checks |
| Agents | Deterministic query advisor; role profiles |
| Migrations | Versioned transactional SQLite migrations |
| Recovery | Non-overwriting backup with integrity check |
| SDK | Python package, connector factory, CLI |
| Masterclass | Bilingual starter exercises |

[Experimental storage and SQL reference](docs/wave-04.md)

## Installation
[Platform scripts](install/) provision a Python virtual environment. They are not signed MSI, PKG, DEB, RPM or APK packages. See [release gates](docs/roadmap.md).

## Verification
```sh
python -m unittest discover -s tests -v
```
See GitHub Actions for actual outcomes. External drivers, native applications, signed installers and production security are not certified. Never put credentials in the repository. No automatic production deployment.

[Report a bug](https://github.com/Pierreg99/SQL-OM/issues/new) · [Review changes](https://github.com/Pierreg99/SQL-OM/pulls)
