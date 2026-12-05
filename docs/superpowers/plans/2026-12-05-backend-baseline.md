# Backend Baseline and PostgreSQL Validation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans or implement task-by-task with the project lead. Steps use checkbox syntax.

**Goal:** Preserve the original database design, validate the existing FastAPI backend against it, and establish repeatable PostgreSQL-backed CI before expanding business modules.

**Architecture:** Keep FastAPI + synchronous psycopg pool + synchronous routes. Store the original schema and SQL verification scripts as immutable reference inputs. Add focused tests and PostgreSQL CI, then fix only demonstrated backend contract defects.

**Tech Stack:** Python 3.11+, FastAPI, Pydantic v2, psycopg 3, pytest, PostgreSQL 16 in CI (the SQL declares PostgreSQL 12+).

**Spec:** `docs/architecture/BACKEND_BASELINE_DESIGN.md`

## Global Constraints

- PostgreSQL is the database engine.
- API prefix is `/api/v1`.
- SQL design is the source of truth for names and constraints.
- Preserve pending decisions PD-01 through PD-08.
- Do not expose public admin APIs without authentication and authorization.
- Do not claim PostgreSQL validation until CI or a real PostgreSQL instance runs the SQL and scripts.

## Review Focus

- Empty/invalid hotel IDs must not be confused with valid hotels that have no rooms/currencies.
- Date ranges must preserve the SQL's half-open room-stay semantics.
- Cross-hotel room assignment must be rejected.
- Concurrent active stays must be blocked by PostgreSQL EXCLUDE constraints.
- Partial reservation writes must roll back on any FK/unique/EXCLUDE failure.

---

### Task 1: Preserve the original SQL source

**Files:**
- Create: `database/source/design-sql.tar.gz` (archive of exact source SQL and source validation notes)
- Create: `database/restore_reference.py`
- Create: `database/README.md`

**Interfaces:**
- Restore script extracts only the expected source filenames into a chosen output directory.
- Source SQL is reference-only; approved migrations live separately.

- [ ] Add the exact source package without modifying SQL bytes.
- [ ] Add a restore script with path-traversal-safe extraction.
- [ ] Test that extracted file hashes match the uploaded source.
- [ ] Document provenance and that PostgreSQL execution remains pending.

### Task 2: PostgreSQL CI

**Files:**
- Create: `.github/workflows/backend-postgres.yml`
- Modify: `backend/requirements-dev.txt`
- Test: CI workflow using PostgreSQL service.

**Interfaces:**
- CI creates an empty database with a PostgreSQL service.
- Schema, seed, demonstration queries and negative tests run with `ON_ERROR_STOP`.
- Python suite runs against the same disposable database.

- [ ] Add workflow with PostgreSQL service and health checks.
- [ ] Restore exact source archive in the workflow.
- [ ] Execute schema and seed.
- [ ] Execute demonstration queries.
- [ ] Execute negative test script.
- [ ] Run pytest and upload logs on failure.
- [ ] Confirm GitHub Actions result before marking database validation complete.

### Task 3: Audit and test current hotel endpoints

**Files:**
- Inspect: `backend/app/api/v1/endpoints/hotels.py`
- Create/modify: `backend/tests/test_hotels_api.py`
- Modify only if test proves defect.

**Interfaces:**
- Existing routes remain: `GET /hotels`, `GET /hotels/{hotel_id}`, `GET /hotels/{hotel_id}/rooms`, `GET /hotels/{hotel_id}/currencies`.

- [ ] Test list/detail mappings against schema names.
- [ ] Test missing hotel behavior for room/currency subresources.
- [ ] Test state filter validation.
- [ ] Implement the smallest correction if tests expose a defect.
- [ ] Run full Python suite.

### Task 4: Audit reservation API

**Files:**
- Inspect: `backend/app/api/v1/endpoints/reservations.py`
- Create/modify: `backend/tests/test_reservations_api.py`
- Update: `docs/CONTRATO_API_FRONTEND.md`

**Interfaces:**
- Existing routes remain: list, detail and create under `/reservations`.
- Creation is one transaction; DB integrity failures map to 409.

- [ ] Add tests for valid payload, invalid dates, duplicate rooms/guests, foreign IDs, cross-hotel room, and rollback.
- [ ] Add PostgreSQL integration tests for EXCLUDE and trigger behavior.
- [ ] Verify assignment composite FKs.
- [ ] Add response models only where verified against actual output.
- [ ] Run full suite and update contract.

### Task 5: Architecture and handoff

**Files:**
- Update: `docs/TODO_GENERAL.md`
- Update: `docs/HISTORIAL_TRABAJO.md`
- Update: `docs/ESTADO_IMPLEMENTACION.md`
- Update: `docs/CONTEXTO_CONTINUACION.md`

- [ ] Record actual CI result and PostgreSQL version.
- [ ] Separate verified, unverified, and blocked work.
- [ ] Name next backend task and teammate dependencies.
- [ ] Confirm no teammate branch/PR was overwritten.

## Execution note

The current execution environment has Python/pytest but no local `psql`, `postgres`, or Docker executable. PostgreSQL-specific verification must therefore run in GitHub Actions or another real PostgreSQL environment. Do not substitute SQLite for the PostgreSQL release gate.

---

### Task 6: Implement persons and clients API

**Design:** `docs/architecture/CLIENTS_API_DESIGN.md`

**Files:**
- Create: `backend/app/schemas/clients.py`
- Create: `backend/app/repositories/clients.py`
- Create: `backend/app/services/clients.py`
- Create: `backend/app/api/v1/endpoints/clients.py`
- Modify: `backend/app/api/v1/router.py`
- Create: `backend/tests/test_clients_schemas.py`
- Create: `backend/tests/test_clients_api_integration.py`
- Update: `docs/CONTRATO_API_FRONTEND.md`

- [ ] Write schema tests for person/company discriminator, required fields, document types, email and positive FK IDs.
- [ ] Write PostgreSQL integration tests for create/list/detail/search of person clients and company clients.
- [ ] Test unique document/fiscal identifiers and FK failure rollback.
- [ ] Implement Pydantic schemas, repository, service and routes.
- [ ] Register router and verify OpenAPI.
- [ ] Run full PostgreSQL CI; all tests must pass.
- [ ] Update API contract, TODO, history, implementation status and continuity guide.
