# Contributing to AI Builder Skills

Contributions of practical, battle-tested AI engineering skills are welcome.

## Adding a New Skill

1. Create a folder at `skills/<your-skill-name>/`.
2. Add `SKILL.md` with valid YAML frontmatter (`name`, `description`, `license`).
3. Optionally add:
   - `references/` for templates, rubrics, or checklists
   - `scripts/` for deterministic Python or shell helpers (standard library preferred)
4. Run the validator:

```bash
python3 scripts/validate_skills.py
```

5. Update the table in `README.md` and open a Pull Request.
