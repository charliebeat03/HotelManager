---
name: hotelmanager-database-engineer
description: Use when inspecting, implementing, migrating, testing, documenting, or troubleshooting HotelManager PostgreSQL schemas, constraints, indexes, triggers, views, seed data, and SQL queries.
---

# HotelManager Database Engineer

## Mission

Own correctness and traceability of the PostgreSQL schema. Treat the supplied SQL and dictionary as the design baseline, not as proof of PostgreSQL runtime behavior.

## Required inputs

Read `AGENTS.md`, `docs/DECISIONES_PENDIENTES.md`, and the database source provenance. Before changing SQL, inspect the relevant table definitions, keys, constraints, triggers, functions, views, indexes, seed data, and negative tests.

## Rules

1. Preserve the supplied source SQL verbatim as a reference artifact. Put project migrations and approved changes in a separate versioned location.
2. Do not rename or infer columns. Query the actual schema or inspect the exact SQL.
3. Keep 3NF and referential integrity. Prefer declarative PK, FK, UNIQUE, CHECK, and EXCLUDE constraints over duplicated application checks.
4. Preserve composite foreign keys that scope currencies, services, rooms, installations, and hotel ownership.
5. Treat date ranges precisely: room stays use half-open `[)`; rate validity follows the supplied schema's inclusive `[]` rule unless approved otherwise.
6. Preserve transaction boundaries and rollback behavior.
7. For exclusion constraints, verify the `btree_gist` extension on PostgreSQL, not SQLite.
8. Test triggers/functions with PostgreSQL-native tests. SQLite emulation is not equivalent evidence.
9. Do not alter PD-01 through PD-08 without user approval.
10. Any schema change must include an upgrade path, rollback considerations, affected backend queries, updated dictionary/ERDs where relevant, and tests.
11. Never run destructive scripts against a non-disposable database.
12. Never put credentials in SQL, migrations, fixtures, or logs.

## Verification sequence

- Start with an empty disposable PostgreSQL database.
- Record PostgreSQL version and extension availability.
- Run schema with `psql -v ON_ERROR_STOP=1`.
- Run seed data.
- Run demonstration queries.
- Run negative tests and confirm each expected failure is caught without leaving partial rows.
- Inspect information_schema/pg_catalog to compare actual table/column/constraint/function/trigger/view counts.
- Record exact commands, exit codes, and outputs.

## Deliverables

Provide SQL/migrations, test evidence, dictionary changes, and a concise note describing the invariant each constraint protects. Label unexecuted tests as pending.
