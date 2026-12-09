# Repository Guide for Coding Agents

This repository hosts open-standard Agent Skills under `skills/<skill-name>/SKILL.md`.

## Validation Command

Run before committing any change:

```bash
python3 scripts/validate_skills.py
python3 -m unittest discover -s tests -v
```

## Skill Authoring Rules

- Place each skill in `skills/<kebab-case-name>/SKILL.md`.
- Keep `name` in YAML frontmatter identical to the parent folder name (lowercase `a-z`, `0-9`, single hyphens only, 1-64 chars).
- Write a `description` (1-1024 chars) that states both what the skill does and the exact scenarios that should trigger it.
- Keep `SKILL.md` concise and under 500 lines. Move long checklists or schemas into `references/` and deterministic calculations into `scripts/`.
- Never commit API keys, secrets, or proprietary datasets.
