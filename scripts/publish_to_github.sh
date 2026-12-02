#!/usr/bin/env bash
set -euo pipefail

GITHUB_USER="${1:-}"
REPO_NAME="${2:-ai-builder-skills}"
VISIBILITY="${3:-public}"

if [[ -z "$GITHUB_USER" ]]; then
  echo "Usage: bash scripts/publish_to_github.sh <github-username> [repo-name] [public|private]"
  exit 1
fi

if [[ "$VISIBILITY" != "public" && "$VISIBILITY" != "private" ]]; then
  echo "Error: visibility must be 'public' or 'private'"
  exit 1
fi

cd "$(dirname "$0")/.."

echo "1/4 Checking for leftover placeholders in README.md and LICENSE..."
# Only the two documented placeholders are substituted, and only in README.md.
# The previous version rewrote every occurrence of the repo name everywhere,
# which silently corrupted links and prose when the repo was renamed.
python3 - "$GITHUB_USER" <<'PYEOF'
import sys
from pathlib import Path

user = sys.argv[1]
readme = Path("README.md")
if readme.exists():
    txt = readme.read_text(encoding="utf-8")
    txt = txt.replace("<your-github-username>", user)
    readme.write_text(txt, encoding="utf-8")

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
gh repo create "${GITHUB_USER}/${REPO_NAME}" --"${VISIBILITY}" --source=. --remote=origin --push

echo ""
echo "Published: https://github.com/${GITHUB_USER}/${REPO_NAME}"
echo "Test discovery: npx skills add ${GITHUB_USER}/${REPO_NAME} --list"
