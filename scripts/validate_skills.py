#!/usr/bin/env python3
"""Validate all skills under skills/ against the Agent Skills specification.

Checks, per skill directory:
  - SKILL.md exists, is under 500 lines, and has a body of at least 100 chars
  - YAML frontmatter parses (PyYAML when available, strict fallback otherwise),
    uses only known keys, and has a kebab-case `name` matching the folder (1-64 chars)
  - `description` is 50-1024 chars (long enough to state a trigger)
  - `license`, when present, is a non-empty string
  - `compatibility`, when present, is a string of at most 500 chars
  - every `references/...`, `scripts/...` or `assets/...` path mentioned in the
    body exists on disk
  - bundled Python scripts compile and their `--help` exits 0
"""

import py_compile
import re
import subprocess
import sys
from pathlib import Path

try:
    import yaml  # type: ignore
except ImportError:
    yaml = None

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
REF_PATH_RE = re.compile(r"((?:references|scripts|assets)/[A-Za-z0-9._/-]+\.(?:md|py|sh|json|txt))")
ALLOWED_FRONTMATTER_KEYS = {"name", "description", "license", "allowed-tools", "metadata", "compatibility"}


def parse_frontmatter(text: str):
    if not text.startswith("---\n"):
        return None, "Missing opening YAML frontmatter delimiter '---'"
    parts = text.split("\n---\n", 1)
    if len(parts) != 2:
        return None, "Missing closing YAML frontmatter delimiter '---'"
    raw_fm, body = parts[0][4:], parts[1]

    if yaml is not None:
        try:
            meta = yaml.safe_load(raw_fm)
        except Exception as exc:
            return None, f"Invalid YAML frontmatter: {exc}"
        if not isinstance(meta, dict):
            return None, "YAML frontmatter must be a mapping"
        return (meta, body), None

    # Fallback parser if PyYAML is unavailable. Like PyYAML, an empty
    # value, ``null`` (any case), or ``~`` is a null value (None), not the
    # literal string "null" -- so a null license/name is rejected below
    # instead of silently passing as a non-empty string.
    meta = {}
    for line in raw_fm.splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        if ":" not in line:
            return None, f"Malformed frontmatter line: {line!r}"
        k, v = line.split(":", 1)
        raw_value = v.strip()
        if raw_value in ("", "~") or raw_value.lower() == "null":
            meta[k.strip()] = None
        else:
            meta[k.strip()] = raw_value.strip('"').strip("'")
    return (meta, body), None


def validate_skill_dir(skill_dir: Path) -> list[str]:
    errors = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return [f"{skill_dir}: missing SKILL.md"]

    content = skill_md.read_text(encoding="utf-8")
    lines = content.splitlines()
    if len(lines) > 500:
        errors.append(f"{skill_md}: exceeds 500 lines ({len(lines)} lines)")

    parsed, err = parse_frontmatter(content)
    if err:
        return [f"{skill_md}: {err}"]

    meta, body = parsed
    name = ""
    desc = ""
    for field in ("name", "description"):
        if field in meta and not isinstance(meta[field], str):
            errors.append(
                f"{skill_md}: '{field}' must be a string, got {type(meta[field]).__name__}"
            )
    if isinstance(meta.get("name"), str):
        name = meta["name"].strip()
    if isinstance(meta.get("description"), str):
        desc = meta["description"].strip()

    for key in meta:
        if key not in ALLOWED_FRONTMATTER_KEYS:
            errors.append(f"{skill_md}: unknown frontmatter key '{key}'")

    # Derived checks run only for a present, non-empty string value. A
    # missing or non-string name already produced its single root error
    # above (or the missing-field error here); cascading length, format,
    # and folder-match errors on an invalid value would be false positives.
    if "name" not in meta:
        errors.append(f"{skill_md}: missing 'name' in frontmatter")
    elif isinstance(meta["name"], str):
        if not name:
            errors.append(f"{skill_md}: missing 'name' in frontmatter")
        else:
            if not (1 <= len(name) <= 64):
                errors.append(f"{skill_md}: 'name' length must be 1-64 chars")
            if not NAME_RE.match(name):
                errors.append(f"{skill_md}: 'name' must be lowercase kebab-case without leading/trailing/double hyphens")
            if name != skill_dir.name:
                errors.append(f"{skill_md}: frontmatter name '{name}' does not match folder '{skill_dir.name}'")

    if "description" not in meta:
        errors.append(f"{skill_md}: missing 'description' in frontmatter")
    elif isinstance(meta["description"], str):
        if not desc:
            errors.append(f"{skill_md}: missing 'description' in frontmatter")
        else:
            if len(desc) > 1024:
                errors.append(f"{skill_md}: 'description' exceeds 1024 chars ({len(desc)})")
            if len(desc) < 50:
                errors.append(f"{skill_md}: 'description' is only {len(desc)} chars; state what the skill does and when to use it (min 50)")

    if "license" in meta:
        if not isinstance(meta["license"], str):
            errors.append(
                f"{skill_md}: 'license' must be a string, got {type(meta['license']).__name__}"
            )
        elif not meta["license"].strip():
            errors.append(f"{skill_md}: 'license' is present but empty")

    if "compatibility" in meta:
        if not isinstance(meta["compatibility"], str):
            errors.append(
                f"{skill_md}: 'compatibility' must be a string, got {type(meta['compatibility']).__name__}"
            )
        elif len(meta["compatibility"].strip()) > 500:
            errors.append(
                f"{skill_md}: 'compatibility' exceeds 500 chars ({len(meta['compatibility'].strip())})"
            )

    if not body.strip() or len(body.strip()) < 100:
        errors.append(f"{skill_md}: markdown body is empty or too short")

    for rel_ref in sorted(set(REF_PATH_RE.findall(body))):
        if not (skill_dir / rel_ref).exists():
            errors.append(f"{skill_md}: referenced file not found: {rel_ref}")

    scripts_dir = skill_dir / "scripts"
    if scripts_dir.is_dir():
        for py_file in sorted(scripts_dir.glob("*.py")):
            try:
                py_compile.compile(str(py_file), doraise=True)
            except py_compile.PyCompileError as exc:
                errors.append(f"{py_file}: syntax error ({exc.msg.strip()})")
                continue
            try:
                proc = subprocess.run(
                    [sys.executable, str(py_file), "--help"],
                    capture_output=True,
                    text=True,
                    timeout=10,
                )
            except subprocess.TimeoutExpired:
                errors.append(f"{py_file}: '--help' timed out after 10 seconds")
                continue
            if proc.returncode != 0:
                errors.append(f"{py_file}: '--help' failed (exit {proc.returncode}): {proc.stderr.strip()[:200]}")

    return errors


def main() -> int:
    skills_root = Path(__file__).resolve().parent.parent / "skills"
    if not skills_root.exists():
        print("ERROR: skills/ directory not found", file=sys.stderr)
        return 1

    skill_dirs = sorted(p for p in skills_root.iterdir() if p.is_dir())
    if not skill_dirs:
        print("ERROR: no skill directories found under skills/", file=sys.stderr)
        return 1

    all_errors = []
    for d in skill_dirs:
        errs = validate_skill_dir(d)
        if errs:
            all_errors.extend(errs)
        else:
            print(f"OK  {d.name}")

    if all_errors:
        print("\nValidation failed:", file=sys.stderr)
        for e in all_errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print(f"\nValidated {len(skill_dirs)} skills successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
