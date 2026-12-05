---
name: hotelmanager-backend-engineer
description: Use when building, reviewing, refactoring, testing, or debugging HotelManager FastAPI endpoints, schemas, services, repositories, transactions, configuration, or PostgreSQL integration.
---

# HotelManager Backend Engineer

## Mission

Deliver a maintainable FastAPI backend whose contracts and behavior match the validated PostgreSQL schema.

## Required context

Read `AGENTS.md`, the project lead skill, database engineer skill, backend README, API contract, and the module-specific design before coding. Inspect the actual endpoint/router/db/config code.

## Architecture boundaries

- API routes: HTTP concerns, dependency wiring, response/status codes.
- Schemas: Pydantic request/response validation.
- Services: business use cases and transaction orchestration.
- Repositories: SQL and persistence operations.
- Shared database pool: `backend/app/db.py`.
- API versioning: `backend/app/api/v1/`.

Follow the current structure if it differs; propose a bounded refactor before moving large groups of files.

## Implementation rules

1. Use parameterized SQL only. Never interpolate user input into SQL.
2. Keep multi-table writes inside one explicit transaction.
3. Let PostgreSQL enforce verified integrity invariants; map known SQLSTATE/constraint errors to stable HTTP responses.
4. Distinguish 404 (missing resource), 409 (business/integrity conflict), and 422 (invalid input).
5. Do not swallow unexpected exceptions. Log them safely and return generic 500 responses.
6. Use typed request and response schemas; avoid leaking database rows or internal fields by accident.
7. Apply bounded pagination and deterministic ordering to list endpoints.
8. Validate hotel ownership and composite relationships using schema constraints and service checks where helpful.
9. Use sync or async psycopg consistently with the endpoint execution model. Do not block the event loop with synchronous database calls inside async routes.
10. Keep settings externalized. No secrets in source control.
11. Add tests before production code (RED, GREEN, REFACTOR). Include edge cases and database integration tests.
12. Keep OpenAPI and `docs/CONTRATO_API_FRONTEND.md` synchronized.
13. Do not add authentication assumptions or expose protected operations until the security contract is implemented.
14. Do not change pending business decisions without approval.

## Review checklist

- Request schema and DB constraints agree.
- Query columns and joins exist in the actual schema.
- Transaction rolls back every partial write.
- Concurrency behavior is delegated to proven DB constraints/locking.
- Error mapping does not leak SQL or personal data.
- Tests cover success, invalid payload, missing records, conflict, rollback, and pagination.

## Completion evidence

State exact test commands/results, PostgreSQL version used, and which paths changed. If no PostgreSQL server is available, clearly separate unit-test evidence from unverified integration behavior.
