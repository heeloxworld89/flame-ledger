#!/usr/bin/env bash
# Public copy of Flame Ledger: the committed tree (HEAD) minus private working notes, as a fresh one-commit repo.
#   scripts/export_public.sh [out-dir]        (default: ../flame-ledger-public)
# Leaves out: working instructions, status and planning notes, the author's raw drafts, legacy folders, every .env*.
# Adds the Apache-2.0 LICENSE, makes one commit, then runs a secret scan (non-zero exit on any finding).
# It never pushes; publishing is a separate, explicit step.
set -euo pipefail
SRC="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${1:-$SRC/../flame-ledger-public}"
AUTHOR_NAME="Rokib Al Dhin Raadh"
AUTHOR_EMAIL="raadh@oxiedo.com"

if [ -e "$OUT" ]; then
  if [ -d "$OUT/.git" ] && [ -f "$OUT/.flame-ledger-export" ]; then rm -rf "$OUT"; else echo "refusing to overwrite $OUT (not a previous export)"; exit 1; fi
fi
mkdir -p "$OUT"
git -C "$SRC" archive HEAD | tar -x -C "$OUT"
cd "$OUT"

EXCLUDE=(CLAUDE.md START_HERE.md PLAN.md .claude docs/CONTEXT_DIGEST.md docs/OPERATING_PROTOCOL.md
  docs/DISCOVERY.md docs/STATUS.md docs/recommendations docs/raw docs/plan
  "legacy codebase" "legacy research")
for p in "${EXCLUDE[@]}"; do rm -rf -- "$p"; done
rm -f docs/*PROMPT*.md
find . -name '.env*' ! -name '.env.example' -not -path './.git/*' -exec rm -rf {} +

YEAR="$(date +%Y)"
{ echo "Copyright $YEAR Rokib Al Dhin Raadh / Oxiedo"; echo; cat "$SRC/LICENSES/Apache-2.0.txt"; } > LICENSE
touch .flame-ledger-export

git init -q -b main
git add -A
git -c user.name="$AUTHOR_NAME" -c user.email="$AUTHOR_EMAIL" commit -q -m "Flame Ledger: NASA Space Apps 2026, Flame in Freefall (Team OXIEDO)" \
  --author="$AUTHOR_NAME <$AUTHOR_EMAIL>"

# secret scan: names only, never contents
echo "files: $(git ls-files | wc -l | tr -d ' ')"
FOUND=0
if git ls-files | grep -E '(^|/)\.env' | grep -v '\.env\.example$'; then echo "SECRET SCAN: .env file present"; FOUND=1; fi
if git ls-files -z | xargs -0 grep -lIE 'sk-ant-api[0-9A-Za-z_-]{10,}|sk_[0-9a-f]{40,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY|(ANTHROPIC|ELEVENLABS)_API_KEY\s*=\s*[A-Za-z0-9_-]{16,}' 2>/dev/null; then
  echo "SECRET SCAN: key-like strings in the files above"; FOUND=1
fi
if [ "$FOUND" = 0 ]; then echo "secret scan: clean"; fi
exit "$FOUND"
