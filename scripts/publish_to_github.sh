#!/usr/bin/env bash
set -euo pipefail

GITHUB_USER="${1:-}"
REPO_NAME="${2:-ai-builder-skills}"
VISIBILITY="${3:-private}"

if [[ -z "$GITHUB_USER" ]]; then
  echo "Usage: bash scripts/publish_to_github.sh <github-username> [repo-name] [private]"
  echo "Only private backups are allowed: this paid package must never be published publicly."
  echo "Creates a PRIVATE backup repository by default. Publishing this paid package publicly is not permitted by its license."
  exit 1
fi

if [[ "$VISIBILITY" == "public" ]]; then
  echo "Error: 'public' is not allowed. Publishing this paid package publicly is prohibited by its license; use a private repository."
  exit 1
fi

if [[ "$VISIBILITY" != "private" ]]; then
  echo "Error: visibility must be 'private' (the only allowed value)"
  exit 1
fi

cd "$(dirname "$0")/.."

echo "1/4 Checking for leftover placeholders in README.md and LICENSE..."
# Substitute the documented username placeholder wherever it appears in the
# top-level docs, then fail loudly if any placeholder is left unfilled.
python3 - "$GITHUB_USER" <<'PYEOF'
import sys
from pathlib import Path

user = sys.argv[1]
for fname in ("README.md", "CHANGELOG.md", "CONTRIBUTING.md"):
    p = Path(fname)
    if p.exists():
        txt = p.read_text(encoding="utf-8")
        txt = txt.replace("<your-github-username>", user)
        p.write_text(txt, encoding="utf-8")

for fname in ("README.md", "LICENSE"):
    p = Path(fname)
    if p.exists() and ("<your-github-username>" in p.read_text(encoding="utf-8")
                       or "[Your Name]" in p.read_text(encoding="utf-8")):
        print(f"Error: {fname} still contains an unfilled placeholder. Fill it in before publishing.")
        sys.exit(1)
print("Placeholders OK.")
PYEOF

echo "2/4 Validating all skills..."
python3 scripts/validate_skills.py

echo "3/4 Initializing Git repository..."
if [[ ! -d .git ]]; then
  git init -b main
fi
git add .
if git diff --cached --quiet; then
  echo "Nothing new to commit."
else
  git commit -m "Initial commit: add AI builder agent skills"
fi

echo "4/4 Creating GitHub repo and pushing..."
if git remote get-url origin >/dev/null 2>&1; then
  echo "Remote 'origin' already exists; pushing to it instead of creating a new repository."
  git push -u origin HEAD
else
  gh repo create "${GITHUB_USER}/${REPO_NAME}" --private --source=. --remote=origin --push
fi

echo ""
echo "Backed up to: https://github.com/${GITHUB_USER}/${REPO_NAME} (private)"
echo "Verify the copy locally with: python3 scripts/validate_skills.py"
