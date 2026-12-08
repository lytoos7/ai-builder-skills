# Using and Customizing AI Builder Skills

AI Builder Skills is a paid package published by Lytoos. It is not an
open-source project and does not accept public contributions or pull
requests. This guide is for buyers who want to use, customize, and check
their own copy.

## Make the skills yours

One license covers one buyer (an individual or a single company) using the Software on that buyer's own projects, personal or commercial; redistribution or resale is not allowed. Within that scope, you may adapt the skills in your copy for your own projects:

1. Copy the skill folder you want to change, for example
   `skills/<skill-name>/`, into your agent's skills directory.
2. Edit its `SKILL.md`, `references/`, or `scripts/` in your copy. Keep
   the folder name and the frontmatter `name` identical, and keep the
   `description` specific about what the skill does and when it should
   trigger.
3. Run the validator from the package root after every edit:

```bash
python3 scripts/validate_skills.py
```

All 10 skills must report OK before you rely on an edited copy.

## Adding a skill of your own

1. Create a folder at `skills/<your-skill-name>/` in your copy.
2. Add a `SKILL.md` with valid YAML frontmatter (`name`, `description`,
   `license`).
3. Optionally add `references/` for templates and checklists, and
   `scripts/` for deterministic helpers (Python standard library
   preferred).
4. Run the validator above.

## What the license does not allow

Your customized copy is still covered by [LICENSE](LICENSE): you may
use it in your own work, but you may not redistribute, resell, or
publish the package — modified or not — including to a public
repository. If you keep a version-controlled backup, keep it private.

## Problems or questions

Contact Lytoos through the seller page where you purchased this
product, or via GitHub: https://github.com/lytoos7 — include the
package version (see [CHANGELOG.md](CHANGELOG.md)) and the validator
output for the skill involved.
