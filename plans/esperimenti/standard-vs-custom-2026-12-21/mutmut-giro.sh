#!/usr/bin/env bash
# R-304: un giro di mutmut su formule e parser, su una copia del repo fuori dal repo.
# Uso:  mutmut-giro.sh [CARTELLA_DI_LAVORO]   (mutmut==3.10.0 nel venv attivo)
# BERSAGLIO=config muta solo dmcore/config.py: è il giro piccolo che la CI esegue
# per sapere che lo script parte ancora; i conti di R-304 sono quelli del giro intero.
# Nella copia `scripts/` diventa `src/` (mutmut chiama i moduli dal percorso e toglie
# solo il prefisso `src.`; i test li importano come `dmcore.formule`), con il link
# `scripts -> src`, e si tolgono i `@cache` di formule.py, perché mutmut non muta le
# funzioni decorate. Il repo non viene toccato.
set -euo pipefail
REPO=$(cd "$(dirname "$0")/../../.." && pwd)
W=${1:-$(mktemp -d /tmp/mutmut-r304.XXXXXX)}
[ -e "$W" ] && [ -n "$(ls -A "$W")" ] && { echo "$W non è vuota" >&2; exit 2; }
mkdir -p "$W"
(cd "$REPO" && git ls-files -co --exclude-standard -z | xargs -0 -I{} sh -c '[ -e "$1" ] && printf "%s\0" "$1"' _ {} \
  | tar --null -T - -cf -) | tar -xf - -C "$W"
mv "$W/scripts" "$W/src"
ln -s src "$W/scripts"
sed -i '/^@cache$/d' "$W/src/dmcore/formule.py"
mkdir "$W/mutants"
ln -s src "$W/mutants/scripts"
SORGENTI=(src/dmcore/formule.py src/dmcore/config.py src/suggest_map.py src/tools_manifest.py)
MUTANTI=('dmcore.formule.*' 'dmcore.config.*' 'suggest_map.x_leggi_template*' 'suggest_map.x_load_templates*'
         'tools_manifest.x_validate*' 'tools_manifest.x__percorso*')
case ${BERSAGLIO:-tutti} in
  tutti) ;;
  config) SORGENTI=(src/dmcore/config.py); MUTANTI=('dmcore.config.*') ;;
  *) echo "BERSAGLIO sconosciuto: $BERSAGLIO (tutti o config)" >&2; exit 2 ;;
esac
{
  cat <<'CFG'
[mutmut]
source_paths=src
only_mutate=
CFG
  printf '    %s\n' "${SORGENTI[@]}"
  cat <<'CFG'
pytest_add_cli_args=
    -p
    no:cacheprovider
pytest_add_cli_args_test_selection=
CFG
  # SENZA_NUOVI=1 toglie le prove nate da R-304 (è il conto «prima»); ALTRE aggiunge file di prova.
  for t in formule censimento_formule prova_non_d20 yaml_standard campaign_branch gruppo_nuovo \
           new_group tools_manifest manifest_banco regola_manifest ${ALTRE:-} \
           ${SENZA_NUOVI:-mutazioni_r304}; do
    [ "$t" != 1 ] && [ -f "$W/src/tests/test_$t.py" ] && echo "    src/tests/test_$t.py"
  done
  echo "also_copy="
  (cd "$W" && for e in * .[!.]*; do case "$e" in src|scripts|mutants|setup.cfg|.git) ;; *) [ -e "$e" ] && echo "    $e";; esac; done)
} > "$W/setup.cfg"
cd "$W"
time mutmut run --max-children 4 "${MUTANTI[@]}"
mutmut results --all true | grep -E '^ +(dmcore\.(formule|config)\.|suggest_map\.x_(leggi_template|load_templates)|tools_manifest\.x_(validate|_percorso))' > esiti.txt
echo "cartella: $W"
python3 - <<'PY'
import collections, re
c = collections.defaultdict(collections.Counter)
for r in open("esiti.txt"):
    nome, stato = r.strip().rsplit(": ", 1)
    c[nome.split(".x")[0]][stato] += 1
for k, v in sorted(c.items()):
    print(k, sum(v.values()), dict(v))
PY
