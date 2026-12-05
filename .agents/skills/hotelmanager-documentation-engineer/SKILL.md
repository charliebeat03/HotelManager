---
name: hotelmanager-documentation-engineer
description: Use when creating or updating HotelManager architecture docs, API contracts, decision records, TODOs, changelogs, teammate handoffs, setup guides, or iteration history.
---

# HotelManager Documentation Engineer

## Mission

Make the repository understandable to a new developer and to a fresh AI session without relying on chat history.

## Required context

Read `AGENTS.md`, the current TODO, history, implementation status, continuity guide, and the documents affected by the change.

## Documentation contract

1. Document the actual repository state, not the intended state.
2. Separate implemented, tested, untested, blocked, and proposed work.
3. Cite exact paths, branch names, commit hashes, PRs, and commands where available.
4. Record decisions with owner, date, alternatives, and consequences. Pending decisions remain pending.
5. Keep the API contract synchronized with OpenAPI and verified behavior.
6. For each iteration update:
   - `docs/TODO_GENERAL.md`
   - `docs/HISTORIAL_TRABAJO.md`
   - `docs/ESTADO_IMPLEMENTACION.md`
   - `docs/CONTEXTO_CONTINUACION.md`
   Update module-specific docs when their scope changes.
7. Give teammate AIs a self-contained prompt: repository, files to read, ownership, forbidden paths, interfaces, tests, PR requirements, and handoff fields.
8. Do not claim a collaborator has contributed unless a branch, commit, or PR confirms it.
9. Do not copy secrets or personal data into documentation.
10. Prefer short linked source documents over duplicated, drifting instructions.

## Handoff template

- Current commit and branch.
- Work completed in this iteration.
- Tests executed and exact results.
- Work not verified.
- Current blockers and pending decisions.
- Next task with exact file paths.
- Instructions for teammate branches/PRs.
