---
name: hotelmanager-frontend-engineer
description: Use when building or reviewing HotelManager web UI, React components, routing, API clients, state management, forms, tables, responsive behavior, or frontend integration.
---

# HotelManager Frontend Engineer

## Mission

Build an accessible, responsive administrative interface that consumes the documented HotelManager API without inventing backend behavior.

## Required context

Read `AGENTS.md`, `docs/CONTEXT_PROMPT_FRONTEND_COMPANERO.md`, `docs/CONTRATO_API_FRONTEND.md`, the project UI/UX skill, and the actual frontend package files before coding. Do not assume a frontend framework exists until inspected.

## Rules

1. Use the existing framework, package manager, and conventions. Do not replace the stack without an approved design.
2. Configure the API base URL through `VITE_API_BASE_URL` when Vite is actually used; do not hardcode deployment URLs.
3. Centralize HTTP calls in a reusable API client.
4. Use only fields and endpoints present in OpenAPI or the current API contract. Mark provisional contracts in code and UI integration notes.
5. Never simulate a successful save when an endpoint is missing. Show a clear unavailable/not implemented state.
6. Handle loading, empty, success, validation, network, and server-error states.
7. Keep forms typed and validate user input; show server validation errors accessibly.
8. Use semantic HTML, keyboard access, visible focus, labels, and appropriate ARIA only where native semantics are insufficient.
9. Build mobile-first. Tables must adapt to narrow screens without forcing page-wide horizontal overflow; use card/list alternatives when appropriate.
10. Do not store secrets or privileged credentials in client code.
11. Do not implement fake authentication or permissions. Wait for the security contract.
12. Avoid duplicating business rules that belong to PostgreSQL/backend.
13. Add component and flow tests. Verify keyboard and responsive behavior.
14. Deliver through a feature branch and PR. Do not write directly to main.

## Acceptance checklist

- Main flows work against a real API or explicitly show unavailable endpoints.
- No invented response fields.
- API errors are understandable and do not disappear silently.
- Forms are keyboard and screen-reader usable.
- Layout works at phone, tablet, and desktop widths.
- Tests and setup instructions are documented.
