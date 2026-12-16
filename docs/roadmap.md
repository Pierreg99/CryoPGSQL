# 100-phase roadmap / 100-Phasen-Roadmap

FOUNDATION = source authored, not an acceptance claim; PARTIAL = limited implementation, acceptance unmet; OPEN = untouched. Connector factories are not live integrations. Tests must be recorded for the exact revision. Work in dependency order, batches of at most 10, with no automatic merge.

## Repository and architecture

- 001 · FOUNDATION · Pin initial commit
- 002 · FOUNDATION · Feature branch
- 003 · FOUNDATION · Python package metadata
- 004 · FOUNDATION · Module boundaries
- 005 · FOUNDATION · Architecture guide
- 006 · FOUNDATION · Dependency policy
- 007 · FOUNDATION · Git ignore
- 008 · FOUNDATION · Evidence ledger
- 009 · FOUNDATION · Contributor workflow
- 010 · OPEN · Formal license decision

## SQL core

- 011 · FOUNDATION · SQLite demo schema
- 012 · FOUNDATION · Read-only file opening
- 013 · FOUNDATION · Bound parameters
- 014 · FOUNDATION · Row cap
- 015 · FOUNDATION · Execution deadline
- 016 · FOUNDATION · Authorizer
- 017 · FOUNDATION · Function allowlist
- 018 · FOUNDATION · SQL parser subset
- 019 · PARTIAL · General SQL AST
- 020 · PARTIAL · Multi-dialect formatter

## Connectors

- 021 · FOUNDATION · SQLite factory
- 022 · FOUNDATION · PostgreSQL factory
- 023 · FOUNDATION · MySQL and MariaDB factories
- 024 · FOUNDATION · SQL Server and Oracle factories
- 025 · FOUNDATION · DuckDB and ClickHouse factories
- 026 · FOUNDATION · CockroachDB and Firebird factories
- 027 · FOUNDATION · Db2 and Snowflake factories
- 028 · FOUNDATION · BigQuery and Redshift factories
- 029 · FOUNDATION · HANA factory
- 030 · PARTIAL · Live connector matrix and normalized remote execution

## Studio

- 031 · FOUNDATION · Loopback server
- 032 · FOUNDATION · SQL editor
- 033 · FOUNDATION · Result display
- 034 · FOUNDATION · Plan display
- 035 · FOUNDATION · Responsive CSS
- 036 · FOUNDATION · Keyboard focus
- 037 · FOUNDATION · Interactive schema introspection
- 038 · PARTIAL · ER diagram editor
- 039 · PARTIAL · Visual query builder
- 040 · PARTIAL · Desktop/Android applications

## Experimental engine

- 041 · FOUNDATION · Independent table store
- 042 · FOUNDATION · Schema validation
- 043 · FOUNDATION · Row insertion
- 044 · FOUNDATION · Projection parser
- 045 · FOUNDATION · Parameterized equality
- 046 · FOUNDATION · NULL comparison behavior
- 047 · FOUNDATION · Joins
- 048 · FOUNDATION · Indexes
- 049 · PARTIAL · Durability/WAL
- 050 · PARTIAL · Transactions/concurrency

## Security and operations

- 051 · FOUNDATION · Host and origin guard
- 052 · FOUNDATION · Content security policy
- 053 · FOUNDATION · Request bounds
- 054 · FOUNDATION · Migration ledger
- 055 · FOUNDATION · Migration rollback
- 056 · FOUNDATION · Backup no overwrite
- 057 · FOUNDATION · Backup integrity check
- 058 · PARTIAL · Role-based remote authorization
- 059 · PARTIAL · Remote TLS and secret vault
- 060 · PARTIAL · Disaster recovery drills

## Agents and performance

- 061 · FOUNDATION · EXPLAIN QUERY PLAN
- 062 · FOUNDATION · Scan hints
- 063 · FOUNDATION · Sort hints
- 064 · FOUNDATION · Deterministic advisor
- 065 · FOUNDATION · Approval-required metadata
- 066 · FOUNDATION · Benchmark dataset
- 067 · PARTIAL · Measured benchmark
- 068 · PARTIAL · AI provider adapter
- 069 · PARTIAL · Agent approval workflow
- 070 · PARTIAL · Provider integration tests

## SDK and pipelines

- 071 · FOUNDATION · Python imports
- 072 · FOUNDATION · CLI query
- 073 · FOUNDATION · CLI explain
- 074 · FOUNDATION · CLI drivers
- 075 · FOUNDATION · CSV export
- 076 · FOUNDATION · CSV formula-prefix defense
- 077 · FOUNDATION · ETL import
- 078 · FOUNDATION · Plugin SDK lifecycle
- 079 · PARTIAL · REST API with authentication
- 080 · PARTIAL · Plugin marketplace

## Documentation and design

- 081 · FOUNDATION · README cockpit
- 082 · FOUNDATION · SVG banner
- 083 · FOUNDATION · SVG database icon
- 084 · FOUNDATION · German quickstart
- 085 · FOUNDATION · English masterclass
- 086 · FOUNDATION · German masterclass
- 087 · FOUNDATION · Connector guide
- 088 · FOUNDATION · Security guide
- 089 · FOUNDATION · Agent role contracts
- 090 · PARTIAL · Advanced bilingual curricula

## Verification and releases

- 091 · FOUNDATION · Unit tests
- 092 · FOUNDATION · Negative SQL tests
- 093 · FOUNDATION · Pipeline tests
- 094 · FOUNDATION · CI OS/Python matrix
- 095 · FOUNDATION · CLI smoke checks
- 096 · FOUNDATION · Linux/macOS install script
- 097 · FOUNDATION · Windows install script
- 098 · PARTIAL · Verified native MSI/PKG/DEB/RPM
- 099 · PARTIAL · Android/Web production builds
- 100 · PARTIAL · Signed releases and final acceptance
