# HotelManager agent operating rules

This file is the mandatory entry point for every AI coding agent and human contributor using an AI assistant in this repository.

## Non-negotiable startup

Before planning, coding, reviewing, or answering project questions, the agent MUST:

1. Read this file.
2. Read `docs/CONTEXTO_CONTINUACION.md`.
3. Read `docs/HISTORIAL_TRABAJO.md`, `docs/TODO_GENERAL.md`, and `docs/ESTADO_IMPLEMENTACION.md`.
4. Read `docs/DECISIONES_PENDIENTES.md`.
5. Load `.agents/skills/hotelmanager-project-lead/SKILL.md` for coordination tasks.
6. Load the relevant specialist skills from `.agents/skills/` before touching a subsystem.
7. Inspect current branches, PRs, recent commits, and target files before changing them.

If a platform supports Agent Skills, load the matching `SKILL.md` as a skill. Otherwise, read the file as mandatory project instructions. Never assume the platform loaded it automatically.

## Agent profiles

When the runtime supports subagents, use the matching task profiles in `docs/agent-profiles/` and load their required project-local skills. The main agent remains Project Lead. Do not pretend subagents ran when the runtime lacks delegation support.

## Required specialist routing

| Work | Required project skill |
|---|---|
| Project coordination, task assignment, integration, PR review | `hotelmanager-project-lead` + `hotelmanager-domain-rules` |
| Business rules, lifecycle transitions, decision records | `hotelmanager-domain-rules` |
| Cross-layer field validation, masks, normalization and data quality | `hotelmanager-validation-engineer` |
| Local PostgreSQL creation, first-run initialization, pool lifecycle | `hotelmanager-local-runtime-engineer` |
| PostgreSQL schema, SQL, migrations, constraints, triggers, views | `hotelmanager-database-engineer` |
| FastAPI, Python, API, services, repositories, transactions | `hotelmanager-backend-engineer` |
| React/web UI, API client, frontend implementation | `hotelmanager-frontend-engineer` |
| Navigation, dashboards, responsive design, accessibility, usability | `hotelmanager-ui-ux-designer` |
| Unit/integration/E2E/regression testing and release gates | `hotelmanager-qa-engineer` |
| Authentication, roles, hotel isolation, secrets, deployment security | `hotelmanager-security-engineer` |
| TODO, history, API contract, decisions, handoffs, technical docs | `hotelmanager-documentation-engineer` |

For a task spanning multiple domains, load every relevant skill. The project lead remains accountable for the final result.

## Third-party skills

When installed in the active runtime, use applicable Superpowers skills for brainstorming, planning, TDD, systematic debugging, code review, and verification. For UI work, optional UI/UX Designer skills may supplement the project UI/UX skill (dashboard design, component design, responsive/mobile UI, design systems, accessibility, and design-to-code).

Third-party skills are optional runtime dependencies, not repository guarantees. Do not copy their full text into this repository or claim teammates have them installed. The project-local skills above are the portable source of truth. If a required third-party skill is unavailable, follow the equivalent project-local workflow and record that limitation.

## Mandatory engineering workflow

- Read before writing. Do not guess schema, API fields, framework, or commands.
- Write tests before implementation for behavior changes. Verify the test fails for the intended reason.
- Keep database, backend, and frontend contracts aligned.
- Use PostgreSQL-native tests for PostgreSQL-specific behavior.
- Do not call SQLite validation proof of PostgreSQL correctness.
- Do not claim tests, builds, deployments, or integrations passed unless the command was run and its output inspected.
- Do not add fake UI success states for missing endpoints.
- Do not expose administrative endpoints publicly before authentication and authorization exist.
- Never modify a teammate's branch or merge an unreviewed PR.
- Never make a destructive database change without explicit approval.

## Collaboration rules

- Work on a feature branch for teammate-owned modules.
- Use Pull Requests for all teammate contributions.
- Use `.github/pull_request_template.md`.
- Do not change shared backend infrastructure or central schema from teammate branches without coordination.
- Report exact files, commits, tests, limitations, and next actions.

## Required end-of-iteration updates

Update, as applicable:

- `docs/TODO_GENERAL.md`
- `docs/HISTORIAL_TRABAJO.md`
- `docs/ESTADO_IMPLEMENTACION.md`
- `docs/CONTEXTO_CONTINUACION.md`
- `docs/CONTRATO_API_FRONTEND.md`
- module-specific documentation and test notes

## Enforcement limitation

These repository instructions are enforceable only to the extent that the human or AI runtime reads and follows repository instructions. GitHub cannot force an arbitrary external AI service to load a skill. Use teammate prompts and PR review to make compliance operational.
