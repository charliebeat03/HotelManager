from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILLS = {
    "hotelmanager-project-lead": "project-lead.md",
    "hotelmanager-database-engineer": "database-engineer.md",
    "hotelmanager-backend-engineer": "backend-engineer.md",
    "hotelmanager-frontend-engineer": "frontend-engineer.md",
    "hotelmanager-ui-ux-designer": "uiux-designer.md",
    "hotelmanager-qa-engineer": "qa-engineer.md",
    "hotelmanager-security-engineer": "security-engineer.md",
    "hotelmanager-documentation-engineer": "documentation-engineer.md",
    "hotelmanager-domain-rules": "project-lead.md",
    "hotelmanager-validation-engineer": "backend-engineer.md",
    "hotelmanager-local-runtime-engineer": "database-engineer.md",
}


def fail(message: str) -> None:
    print(f"ERROR: {message}")
    raise SystemExit(1)


def main() -> None:
    agents_md = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    profile_index = (ROOT / "docs/agent-profiles/README.md").read_text(encoding="utf-8")

    for skill_name, profile_name in SKILLS.items():
        skill_path = ROOT / ".agents/skills" / skill_name / "SKILL.md"
        if not skill_path.is_file():
            fail(f"Falta skill: {skill_path.relative_to(ROOT)}")

        content = skill_path.read_text(encoding="utf-8")
        match = re.match(r"^---\s*\n(.*?)\n---\s*\n", content, re.S)
        if not match:
            fail(f"Frontmatter YAML inválido o ausente: {skill_path.relative_to(ROOT)}")

        frontmatter = match.group(1)
        name_match = re.search(r"(?m)^name:\s*([a-z0-9-]+)\s*$", frontmatter)
        description_match = re.search(r"(?m)^description:\s*(.+)$", frontmatter)
        if not name_match or name_match.group(1) != skill_name:
            fail(f"Nombre de skill no coincide con carpeta: {skill_name}")
        if not description_match or not description_match.group(1).strip():
            fail(f"Descripción vacía: {skill_name}")
        if "## Mission" not in content:
            fail(f"Falta sección Mission: {skill_name}")
        if skill_name not in agents_md:
            fail(f"AGENTS.md no enruta a {skill_name}")

        profile_path = ROOT / "docs/agent-profiles" / profile_name
        if not profile_path.is_file():
            fail(f"Falta perfil de agente: {profile_path.relative_to(ROOT)}")
        profile = profile_path.read_text(encoding="utf-8")
        if skill_name not in profile:
            fail(f"El perfil {profile_name} no referencia su skill {skill_name}")
        if profile_name not in profile_index:
            fail(f"El índice de perfiles no enlaza {profile_name}")

    backend_prompt = (ROOT / "docs/CONTEXT_PROMPT_BACKEND_COMPANERO.md").read_text(encoding="utf-8")
    frontend_prompt = (ROOT / "docs/CONTEXT_PROMPT_FRONTEND_COMPANERO.md").read_text(encoding="utf-8")
    for skill in (
        "hotelmanager-project-lead",
        "hotelmanager-database-engineer",
        "hotelmanager-backend-engineer",
        "hotelmanager-qa-engineer",
        "hotelmanager-documentation-engineer",
        "hotelmanager-domain-rules",
        "hotelmanager-validation-engineer",
        "hotelmanager-local-runtime-engineer",
    ):
        if skill not in backend_prompt:
            fail(f"Prompt backend no exige skill {skill}")
    for skill in (
        "hotelmanager-project-lead",
        "hotelmanager-frontend-engineer",
        "hotelmanager-ui-ux-designer",
        "hotelmanager-qa-engineer",
        "hotelmanager-documentation-engineer",
        "hotelmanager-validation-engineer",
    ):
        if skill not in frontend_prompt:
            fail(f"Prompt frontend no exige skill {skill}")

    print(f"OK: {len(SKILLS)} skills enlazadas a sus perfiles; ambos prompts verificados.")


if __name__ == "__main__":
    main()
