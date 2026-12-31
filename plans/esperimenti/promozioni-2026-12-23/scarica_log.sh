#!/usr/bin/env bash
# Scarica i log delle corse di ci.yml su main dal 2026-12-09. Uso: scarica_log.sh DIR (vuole gh e rete).
set -u
R=repos/gsamuele78/RumblingStone
cd "${1:?cartella di lavoro}" || exit; mkdir -p logs
: > runs.tsv
for p in 1 2 3 4; do gh api "$R/actions/workflows/ci.yml/runs?branch=main&event=push&per_page=100&page=$p&created=>=2026-12-09" --jq '.workflow_runs[]|[.id,.created_at,.conclusion,.head_sha]|@tsv' >> runs.tsv; done
cut -f1 runs.tsv | xargs -P8 -I{} gh api "repos/gsamuele78/RumblingStone/actions/runs/{}/jobs?per_page=50" --jq '.jobs[]|[.id,.run_id,.name,.conclusion]|@tsv' > jobs.tsv
awk -F'\t' '$4!="skipped"{print $1}' jobs.tsv | xargs -P8 -I{} sh -c 'gh api repos/gsamuele78/RumblingStone/actions/jobs/{}/logs > logs/{}.txt 2>/dev/null || true'
attesi=$(awk -F'\t' '$4!="skipped"' jobs.tsv | wc -l)
pieni=$(find logs -name '*.txt' -size +0 | wc -l)
[ "$pieni" -eq "$attesi" ] || { echo "log mancanti: $pieni su $attesi" >&2; exit 1; }
