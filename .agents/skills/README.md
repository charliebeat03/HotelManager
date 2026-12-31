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

## Third-party skills gratuitas recomendadas

Las siguientes skills públicas se pueden instalar en el entorno de cada compañero. Se verificaron las licencias publicadas en sus repositorios/catálogos:

| Paquete | Skills recomendadas | Licencia |
|---|---|---|
| [obra/superpowers](https://github.com/obra/superpowers) | brainstorming, writing-plans, executing-plans, test-driven-development, systematic-debugging, verification-before-completion, requesting-code-review, subagent-driven-development | MIT |
| [anthropics/skills](https://github.com/anthropics/skills) | frontend-design, webapp-testing | Apache-2.0 por skill (cada carpeta contiene su LICENSE.txt; el repositorio completo no debe tratarse como una licencia única) |
| [mattpocock/skills](https://github.com/mattpocock/skills) | tdd, diagnosing-bugs, code-review, grill-with-docs, domain-modeling | MIT |

Comandos de instalación desde la raíz del repositorio:

~~~bash
npx skills@latest add obra/superpowers --skill brainstorming
npx skills@latest add obra/superpowers --skill writing-plans
npx skills@latest add obra/superpowers --skill executing-plans
npx skills@latest add obra/superpowers --skill test-driven-development
npx skills@latest add obra/superpowers --skill systematic-debugging
npx skills@latest add obra/superpowers --skill verification-before-completion
npx skills@latest add obra/superpowers --skill requesting-code-review
npx skills@latest add obra/superpowers --skill subagent-driven-development

npx skills@latest add anthropics/skills --skill frontend-design
npx skills@latest add anthropics/skills --skill webapp-testing

npx skills@latest add mattpocock/skills --skill tdd
npx skills@latest add mattpocock/skills --skill diagnosing-bugs
npx skills@latest add mattpocock/skills --skill code-review
npx skills@latest add mattpocock/skills --skill grill-with-docs
npx skills@latest add mattpocock/skills --skill domain-modeling
~~~

No es necesario instalar todas en cada entorno. Como mínimo: Superpowers TDD, debugging, planning y verification para backend; frontend-design y webapp-testing para frontend. Si una IA no tiene soporte de subagentes, debe ejecutar los roles uno a uno usando las skills locales.

Las skills externas son complementos y no sustituyen las ocho skills locales. No se copian sus textos al repositorio; cada compañero las instala directamente desde el proyecto fuente y conserva sus avisos/licencias. El plugin UI/UX Designer disponible en este ChatGPT puede ayudar a esta sesión, pero no se considera dependencia portátil del equipo.

## Status

Core pack expanded on 2026-12-31 from 8 to 11 portable skills. The three new skills were created for the foundation stage: domain rules, cross-layer validation, and local runtime/bootstrap. They are wired into AGENTS.md, agent profiles and the CI validator. The pack is version 0.2; independent multi-agent pressure testing remains pending.
