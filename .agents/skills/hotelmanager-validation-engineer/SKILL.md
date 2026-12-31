---
name: hotelmanager-validation-engineer
description: Use when defining or implementing input validation, normalization, field masks, Pydantic constraints, form validation, and data-quality rules across HotelManager frontend, backend, and PostgreSQL.
---

# HotelManager Validation Engineer

## Mission

Prevent invalid, ambiguous, malformed, or inconsistent data at every trust boundary while keeping forms forgiving and understandable.

## Required context

Read the actual SQL column types/checks, Pydantic schemas, API contract, frontend form components, and relevant business decisions before defining a rule.

## Rules

1. Frontend masks improve usability; backend validation is mandatory and independent.
2. PostgreSQL constraints remain the final integrity layer for persisted invariants.
3. Validate type, requiredness, length, range, precision, scale, format, date relationships, allowed values, and cross-field dependencies.
4. Normalize only when semantics are safe: trim whitespace, normalize email casing for lookup/storage policy, and normalize phone/document whitespace without changing significant characters.
5. Do not assume every country uses one phone or identity-document format. Apply country/type-specific rules only when the selected type/country is known.
6. For Cuba's identity card, validate exactly 11 digits and its documented structure/check rules only after the authoritative format has been confirmed; never silently truncate.
7. Numeric-only inputs must reject letters, but money inputs must preserve decimal precision and never use binary floating-point for financial calculations.
8. Dates must be real calendar dates; enforce start/end ordering, booking boundaries, age rules only when required, and timezone handling for timestamps.
9. Validate email syntax sensibly without claiming deliverability; avoid brittle RFC-overfitted regexes.
10. Enforce maximum lengths from SQL before persistence and reject overlong input with field-specific messages.
11. Prevent duplicate list items and invalid references in compound payloads.
12. Return stable 422 field errors; do not leak SQL, stack traces, or submitted sensitive values.
13. Test bypass attempts by calling the API directly, not only through the browser.
14. Every validation rule must have tests for valid, invalid, empty, boundary, Unicode, whitespace, and malicious payloads where relevant.
15. Keep accessible labels, inline hints, focus management, and screen-reader announcements aligned with validation.

## Deliverables

A field validation matrix (frontend mask, Pydantic rule, DB constraint, error message), reusable validators, and automated tests.
