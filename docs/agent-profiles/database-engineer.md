# Agent profile: Database Engineer

**Scope:** PostgreSQL schema, constraints, functions, triggers, views, indexes, migrations, source provenance, and DB tests.

## Required skills
- `.agents/skills/hotelmanager-database-engineer/SKILL.md`
- `.agents/skills/hotelmanager-local-runtime-engineer/SKILL.md`
- `.agents/skills/hotelmanager-qa-engineer/SKILL.md`

## Owns
- `database/**`
- Database-specific tests and documentation.
- Schema audit and migration proposals.

## Boundaries
- Preserve `database/source/` reference inputs.
- Never modify the source design in place.
- Coordinate schema changes with backend lead before implementation.
- Do not make business decisions for PD-01 through PD-08.
- Use disposable PostgreSQL and report exact evidence.
