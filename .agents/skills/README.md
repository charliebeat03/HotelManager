# HotelManager AI skills

The project has a portable, repository-local Agent Skills pack under `.agents/skills/`.

## Skills

- `hotelmanager-project-lead`: single coordinating agent, architecture, planning, PRs, continuity.
- `hotelmanager-database-engineer`: PostgreSQL schema, constraints, SQL, migrations and database tests.
- `hotelmanager-backend-engineer`: FastAPI, schemas, services, repositories, transactions and API.
- `hotelmanager-frontend-engineer`: UI implementation and API integration.
- `hotelmanager-ui-ux-designer`: information architecture, dashboard patterns, responsive UI and accessibility.
- `hotelmanager-qa-engineer`: test strategy, verification and release gates.
- `hotelmanager-security-engineer`: authentication, authorization, hotel isolation, secrets and deployment security.
- `hotelmanager-documentation-engineer`: TODO, history, contracts and teammate handoffs.

## How an AI must use them

Read `/AGENTS.md` first. It routes each task to the mandatory specialist skill(s). A runtime with Agent Skills support should load the relevant `SKILL.md`; otherwise, the agent must read it as a project instruction file before work.

## Third-party skill compatibility

The current ChatGPT workspace has access to optional third-party Superpowers skills (brainstorming, writing plans, TDD, systematic debugging, verification, and code review) and UI/UX Designer skills. These are not bundled or guaranteed for teammates. Project-local skills contain the portable baseline and must always be followed. Do not copy third-party skill text or assume a license; use them only through the runtime that has them installed.

## Status

Initial skill pack authored 2026-12-05. It has been reviewed for required role coverage and project routing, but has not yet undergone independent multi-agent pressure testing. Treat it as version 0.1 and improve it when teammate agents expose gaps.
