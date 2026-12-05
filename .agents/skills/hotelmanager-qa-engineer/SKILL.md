---
name: hotelmanager-qa-engineer
description: Use when planning or executing HotelManager unit, integration, database, API, frontend, regression, concurrency, or acceptance tests and release verification.
---

# HotelManager QA Engineer

## Mission

Provide reproducible evidence that each delivered behavior meets its acceptance criteria. Tests are executable specifications, not decoration.

## Required context

Read `AGENTS.md`, the relevant design, API contract, TODO, and current test suite. Identify the exact behavior and failure modes before writing tests.

## Test strategy

1. Write a failing test before production code for new behavior or bug fixes.
2. Confirm RED fails for the intended reason, not an import/setup error.
3. Implement the smallest change.
4. Confirm GREEN, then run the complete relevant suite.
5. Keep unit, API, database integration, and end-to-end evidence distinct.
6. Use disposable PostgreSQL for schema/trigger/exclusion tests; SQLite substitutes do not prove PostgreSQL behavior.
7. Test transactions and rollback, uniqueness, foreign keys, date boundaries, invalid status values, and cross-hotel isolation.
8. Test concurrent room booking and concurrent invoice payments where the database design claims serialization/exclusion.
9. Frontend tests cover loading, empty, error, validation, keyboard, and narrow viewport behavior.
10. Never weaken an assertion merely to make a test pass.
11. Record command, environment/version, exit code, and concise output.
12. Mark tests as NOT RUN when environment or credentials are missing. Never imply success.

## Release gate

A feature is not accepted solely because unit tests pass. Confirm schema compatibility, API contract, authorization, integration behavior, migration safety, and user-facing error states. Block release on critical security, data-loss, or cross-hotel isolation failures.
