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
- Create: `database/source/design-sql.tar.gz.b64` (base64 transport of exact compressed source SQL and validation notes)
- Create: `database/restore_reference.py`
- Create: `database/README.md`

**Interfaces:**
- Restore script extracts only the expected source filenames into a chosen output directory.
- Source SQL is reference-only; approved migrations live separately.

- [x] Add the exact source package without modifying SQL bytes.
- [x] Add a restore script with path-traversal-safe extraction.
- [x] Test that extracted file hashes match the uploaded source via SHA-256 during restore.
- [x] Document provenance and validation state.

### Task 2: PostgreSQL CI

**Files:**
- Create: `.github/workflows/backend-postgres.yml`
- Modify: `backend/requirements-dev.txt`
- Test: CI workflow using PostgreSQL service.

**Interfaces:**
- CI creates an empty database with a PostgreSQL service.
- Schema, seed, demonstration queries and negative tests run with `ON_ERROR_STOP`.
- Python suite runs against the same disposable database.

- [x] Add workflow with PostgreSQL service and health checks.
- [x] Restore exact source archive in the workflow.
- [x] Execute schema and seed.
- [x] Execute demonstration queries.
- [x] Execute negative test script.
- [x] Run pytest.
- [ ] Upload additional test artifacts/logs on failure (GitHub Actions retains job logs).
- [x] Confirm GitHub Actions run [47570973447](https://github.com/charliebeat03/HotelManager/actions/runs/47570973447), success.

### Task 3: Audit and test current hotel endpoints

**Files:**
- Inspect: `backend/app/api/v1/endpoints/hotels.py`
- Create/modify: `backend/tests/test_hotels_api.py`
- Modify only if test proves defect.

**Interfaces:**
- Existing routes remain: `GET /hotels`, `GET /hotels/{hotel_id}`, `GET /hotels/{hotel_id}/rooms`, `GET /hotels/{hotel_id}/currencies`.

- [x] Test list/detail mappings against schema names in PostgreSQL.
- [x] Test missing hotel behavior for room/currency subresources.
- [ ] Test state filter validation.
- [x] Correct 404 semantics and untyped NULL optional filters.
- [x] Run full Python suite: 35 passed.

### Task 4: Audit reservation API

**Files:**
- Inspect: `backend/app/api/v1/endpoints/reservations.py`
- Create/modify: `backend/tests/test_reservations_api.py`
- Update: `docs/CONTRATO_API_FRONTEND.md`

**Interfaces:**
- Existing routes remain: list, detail and create under `/reservations`.
- Creation is one transaction; DB integrity failures map to 409.

- [x] Add tests for valid payload, invalid dates, duplicate rooms/guests, foreign IDs, cross-hotel room, and rollback.
- [x] Add PostgreSQL integration tests for EXCLUDE overlap behavior and transaction rollback.
- [ ] Add explicit integration tests for reservation state/cancellation triggers.
- [x] Verify assignment composite FKs through successful API creation and PostgreSQL constraints.
- [ ] Add response models only where verified against actual output.
- [x] Run full suite and update contract.

### Task 5: Architecture and handoff

**Files:**
- Update: `docs/TODO_GENERAL.md`
- Update: `docs/HISTORIAL_TRABAJO.md`
- Update: `docs/ESTADO_IMPLEMENTACION.md`
- Update: `docs/CONTEXTO_CONTINUACION.md`

- [x] Record actual CI result and PostgreSQL 16 major version.
- [x] Separate verified, unverified, and blocked work.
- [x] Name next backend task and teammate dependencies.
- [x] Confirmed all changes went to main; no teammate branch/PR was modified.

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

- [x] Write schema tests for person/company discriminator, required fields, document types, email and positive FK IDs.
- [x] Write PostgreSQL integration tests for create/list/detail/search of person clients and company clients.
- [x] Test unique document/fiscal identifiers and FK failure rollback.
- [x] Implement Pydantic schemas, repository, service and routes.
- [x] Register router and publish typed response models in OpenAPI.
- [x] Run full PostgreSQL CI: 35 passed.
- [x] Update API contract, TODO, history, implementation status and continuity guide.
