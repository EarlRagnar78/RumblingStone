#!/usr/bin/env bats
# Gli .sh che il repo non può lanciare davvero in CI (distrobox, GPU, installazioni)
# partono qui con dei finti al posto dei comandi di sistema.
#
# L'elenco è plans/copertura-ci-sh-provati.json: lo stesso che legge
# scripts/copertura_ci.py per dare a questi file il livello T. Ogni script gira in
# una copia del repo, con HOME in una cartella vuota e distrobox, podman, docker,
# nvidia-smi, sudo, apt, curl e simili sostituiti da finti che falliscono. Non
# prova ciò che lo script fa con una GPU o un contenitore veri: prova che parte,
# che i suoi `source` e i suoi percorsi si risolvono, e che arriva al suo messaggio
# d'errore invece di morire per una variabile non definita o per un comando che non
# esiste. Ogni script deve anche aver chiamato almeno un finto (il registro
# STUB_LOG), salvo quelli in "senza_finti" nell'elenco, con la misura che li
# giustifica: senza questo controllo uno script che esce al primo `if` passerebbe
# senza provare niente. Sostituisce scripts/tests/test_sh_con_finti.py (R-183).

bats_require_minimum_version 1.8.0
load aiuto

setup_file() {
    BASE="$(mktemp -d)"
    prepara_ambiente "$BASE"
    export HOME="$BASE/home" STUB_LOG="$BASE/finti.log" CI=true
    export PATH="$BASE/bin:$PATH"
    unset COMFYUI_DIR PROVE_DIR LLM_ATTESA STUB_RC
    export BASE
}

teardown_file() { rm -rf "$BASE"; }

@test "ogni script elencato esiste ed e' tracciato" {
    local mancanti
    mancanti="$(comm -23 <(elenco_script | sort) <(git -C "$RADICE" ls-files | sort))"
    [ -z "$mancanti" ] || fallisci "non tracciati: $mancanti"
}

@test "la lista senza finti riguarda script provati" {
    local estranei
    estranei="$(comm -23 <(jq -r '.senza_finti[]' "$ELENCO" | sort) <(elenco_script | sort))"
    [ -z "$estranei" ] || fallisci "senza_finti non in elenco: $estranei"
}

prova_script() {
    local script=$1 qui="$BASE/repo/$1" limite vietato chiamati args
    [ -e "$qui" ] || fallisci "$script non e' nella copia: aggiungi la sua cartella a COPIA"
    limite="$(jq -r '.timeout_s' "$ELENCO")"
    mapfile -t args < <(jq -r --arg s "$script" '.script[$s].args // [] | .[]' "$ELENCO")
    : > "$STUB_LOG"
    cd "$(dirname "$qui")"
    run timeout --kill-after=2 "$limite" bash "$(basename "$qui")" "${args[@]}" < /dev/null
    [ "$status" -ne 124 ] || fallisci "$script non esce in $limite s anche con i comandi finti"
    while IFS= read -r vietato; do
        [[ "$output" != *"$vietato"* ]] \
            || fallisci "$script (rc $status): '$vietato'"$'\n'"${output: -800}"
    done < <(jq -r '.vietati[]' "$ELENCO")
    [ "$status" -ne 126 ] && [ "$status" -ne 127 ] \
        || fallisci "$script: rc $status"$'\n'"${output: -800}"
    chiamati="$(cat "$STUB_LOG")"
    if jq -e --arg s "$script" '.senza_finti | index($s)' "$ELENCO" > /dev/null; then
        [ -z "$chiamati" ] || fallisci "$script ora chiama dei finti ($(head -n2 <<< "$chiamati")): toglilo da senza_finti"
    else
        [ -n "$chiamati" ] || fallisci "$script non ha chiamato nessun comando finto: la prova non ha toccato distrobox, docker, curl o simili (se e' una libreria da \`source\`, va in senza_finti)"
    fi
}

while IFS= read -r _script; do
    bats_test_function --description "lo script parte e arriva al suo errore: $_script" \
        -- prova_script "$_script"
done < <(elenco_script)
