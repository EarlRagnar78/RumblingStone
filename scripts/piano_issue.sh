#!/usr/bin/env bash
# Scrive un riepilogo del piano nella issue fissa «Stato del piano» (R-143).
# Uso: MARCA=piano:lunedi GH_TOKEN=... bash scripts/piano_issue.sh FILE.md
# Una issue sola, creata alla prima corsa; ogni riepilogo è un commento con una marca
# invisibile, che le corse seguenti riscrivono invece di aggiungerne altri.
# Solo il GITHUB_TOKEN del workflow (permesso issues: write), mai l'App.
set -euo pipefail
file="${1:?manca il file del riepilogo}"
marca="${MARCA:?manca MARCA}"
repo="${GITHUB_REPOSITORY:?manca GITHUB_REPOSITORY}"
titolo="Stato del piano"

num=$(gh api -X GET "repos/$repo/issues" -f state=open -F per_page=100 \
  --jq "[.[] | select(.pull_request == null and .title == \"$titolo\")] | sort_by(.number) | .[0].number // empty")
if [ -z "$num" ]; then
  num=$(gh api -X POST "repos/$repo/issues" -f title="$titolo" --jq .number \
    -f body="Riepiloghi automatici di \`piano.yml\` (ADR-0161): un commento per tipo, riscritto a ogni corsa. Non si chiude e non si commenta a mano.")
fi

corpo=$(printf '<!-- %s -->\n_Corsa del %s · [log](%s/%s/actions/runs/%s)_\n\n%s\n' \
  "$marca" "$(date -u +%Y-%m-%d)" "${GITHUB_SERVER_URL:-https://github.com}" "$repo" "${GITHUB_RUN_ID:-0}" "$(cat "$file")")
# limite dei commenti: 65536 caratteri
corpo="${corpo:0:60000}"

cid=$(gh api -X GET "repos/$repo/issues/$num/comments" -F per_page=100 \
  --jq "[.[] | select(.body | startswith(\"<!-- $marca -->\"))] | .[0].id // empty")
if [ -n "$cid" ]; then
  gh api -X PATCH "repos/$repo/issues/comments/$cid" -f body="$corpo" >/dev/null
else
  gh api -X POST "repos/$repo/issues/$num/comments" -f body="$corpo" >/dev/null
fi
echo "Riepilogo «$marca» scritto nella issue #$num." | tee -a "${GITHUB_STEP_SUMMARY:-/dev/null}"
