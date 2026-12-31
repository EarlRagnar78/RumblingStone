#!/usr/bin/env python3
"""copertura_ci.py: ogni script e ogni test del repo gira davvero in CI?

«Dichiarato» non basta: un file nominato in un workflow solo con ``--help``,
o solo grep-ato da un test, non è eseguito. Lo strumento classifica ogni file
con una prova per livello e segnala quelli senza prova:

  A  un workflow lo lancia (riga con il suo percorso, diversa da ``--help``);
  B  i test lo esercitano: la copertura misurata con coverage (anche nei
     sottoprocessi) è almeno la soglia, in ``plans/copertura-ci-misura.json``;
  T  uno ``.sh`` che la prova bats ``scripts/tests/bats/sh_con_finti.bats`` lancia davvero,
     con ``distrobox``, ``docker``, ``sudo``, ``curl`` e simili sostituiti da finti
     (elenco in ``plans/copertura-ci-sh-provati.json``); in più shellcheck su tutti;
  E  esente, con la ragione misurata in ``plans/copertura-ci-esenzioni.json``;
  X  fuori da CI: nessuna prova. Un file nuovo che non entra in A, B, T o E
     finisce qui e il controllo lo dice (per un .sh nuovo: lo si aggiunge al JSON
     dei provati, o gli si dà un'esenzione con la ragione misurata).

Uso:
    python3 scripts/copertura_ci.py                 # rapporto
    python3 scripts/copertura_ci.py --check         # exit 1 se c'è un X
    python3 scripts/copertura_ci.py --json
    python3 scripts/copertura_ci.py --sintassi-sh   # bash -n su ogni .sh tracciato
    python3 scripts/copertura_ci.py --misura-da cov.json   # aggiorna la misura
Fuori dall'inventario, per scelta (misurata in ADR-0171): ``scripts/Old/`` e i
.py che stanno fuori da ``scripts/``. Un passo di workflow conta (A) solo con le
righe dei suoi ``run:``. Il livello B si fida dell'ultima ``--misura-da``: se lo
script cambia dopo, la percentuale salvata non si invalida.
Il controllo è non bloccante in CI finché non passa il piano di promozione in
``plans/copertura-ci-esenzioni.json`` («promozione»).
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

RADICE = Path(__file__).resolve().parent.parent
ESENZIONI = RADICE / "plans" / "copertura-ci-esenzioni.json"
MISURA = RADICE / "plans" / "copertura-ci-misura.json"
SH_PROVATI = RADICE / "plans" / "copertura-ci-sh-provati.json"
PROVA_SH = RADICE / "scripts" / "tests" / "bats" / "sh_con_finti.bats"
SOGLIA_DEFAULT = 40.0


def tracciati() -> list[str]:
    out = subprocess.run(["git", "ls-files"], cwd=RADICE, capture_output=True,
                         text=True, check=True).stdout
    return out.splitlines()


def inventario(files: list[str]) -> dict[str, list[str]]:
    """script .py di scripts/ (ricorsivi), .sh ovunque, test fuori da scripts/tests (anche converters/)."""
    py, sh, test = [], [], []
    for f in files:
        nome = Path(f).name
        if f.endswith(".sh"):
            if not f.startswith("scripts/Old/"):
                sh.append(f)
            if re.match(r"test_.*\.sh$", nome) and f in sh:
                sh.remove(f)
                test.append(f)
        elif f.endswith(".py"):
            e_test = re.match(r"(test_.*|.*_test)\.py$", nome) is not None
            if e_test and not f.startswith("scripts/tests/"):
                test.append(f)
            elif f.startswith("scripts/") and not f.startswith(("scripts/tests/", "scripts/Old/")) \
                    and nome != "__init__.py":
                py.append(f)
    return {"py": sorted(py), "sh": sorted(sh), "test": sorted(test)}


def righe_di_comando(testo: str) -> list[str]:
    """Le righe dei soli ``run:`` di un workflow, non i suoi metadati.

    Un percorso nel ``name:`` di un passo, in un ``paths:`` di trigger o in un
    ``with:`` non lancia niente: leggendo il YAML si tengono solo i comandi.
    """
    try:
        doc = yaml.safe_load(testo) or {}
    except yaml.YAMLError:
        return testo.splitlines()  # un file illeggibile non deve nascondere le righe: meglio contarle
    righe: list[str] = []
    for job in (doc.get("jobs") or {}).values():
        for passo in (job or {}).get("steps") or []:
            run = passo.get("run") if isinstance(passo, dict) else None
            if isinstance(run, str):
                righe += run.splitlines()
    return righe


def testo_workflow() -> list[str]:
    righe: list[str] = []
    for p in sorted((RADICE / ".github" / "workflows").glob("*.yml")):
        righe += righe_di_comando(p.read_text(encoding="utf-8"))
    return righe


def menzioni(percorso: str, righe: list[str]) -> tuple[int, int]:
    """(menzioni che lanciano, menzioni solo --help). Una riga di commento non conta."""
    forme = {percorso, percorso.removeprefix("scripts/")} if percorso.startswith("scripts/") else {percorso}
    reali = solo_help = 0
    for r in righe:
        if r.lstrip().startswith("#"):
            continue
        if any(re.search(r"(?<![\w./-])(?:\./)?" + re.escape(f) + r"(?![\w.-])", r) for f in forme):
            if "--help" in r:
                solo_help += 1
            else:
                reali += 1
    return reali, solo_help


def carica(p: Path, default):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def esente(percorso: str, esenzioni: dict) -> str | None:
    for voce in esenzioni.get("esenzioni", []):
        if any(fnmatch.fnmatch(percorso, g) for g in voce["file"]):
            return voce["ragione"]
    return None


def delegato(percorso: str, esenzioni: dict, esito: dict, righe: list[str],
             visti: frozenset[str] = frozenset()) -> str | None:
    """Uno script lanciato da un altro che un workflow esegue davvero (livello A).

    ``delegati`` in plans/copertura-ci-esenzioni.json: {glob: script chiamante}.
    Vale solo se il chiamante è già A e ne cita il nome nel sorgente: il rimando
    non si inventa, si legge. Un chiamante a sua volta delegato e non ancora
    classificato si risolve seguendo la catena.
    """
    for glob, chiamante in esenzioni.get("delegati", {}).items():
        if fnmatch.fnmatch(percorso, glob):
            if chiamante in esito:
                if esito[chiamante].get("livello") != "A":
                    continue
            elif chiamante in visti or not delegato(chiamante, esenzioni, esito, righe, visti | {percorso}):
                continue
            testo = (RADICE / chiamante).read_text(encoding="utf-8")
            nome = Path(percorso).name
            # il nome compare in una riga di codice (non commento) o è importato
            codice = "\n".join(r for r in testo.splitlines() if not r.lstrip().startswith("#"))
            if nome in codice or Path(percorso).stem in re.findall(r"(?m)^\s*(?:import|from)\s+(\w+)", codice):
                return chiamante
    return None


def classifica() -> dict:
    inv = inventario(tracciati())
    righe = testo_workflow()
    esenzioni = carica(ESENZIONI, {})
    misura = carica(MISURA, {"soglia": SOGLIA_DEFAULT, "script": {}})
    soglia = float(misura.get("soglia", SOGLIA_DEFAULT))
    provati = carica(SH_PROVATI, {}).get("script", {})
    pct = misura.get("script", {})
    esito: dict[str, dict] = {}
    delegati = list(esenzioni.get("delegati", {}))
    for genere, lista in inv.items():
        # i file delegati dopo gli altri: il chiamante deve essere già classificato
        def ordine(x: str) -> tuple[bool, bool]:
            d = any(fnmatch.fnmatch(x, g) for g in delegati)
            return d, d and x.endswith("comune.py")

        for f in sorted(lista, key=ordine):
            reali, solo_help = menzioni(f, righe)
            if reali:
                livello, nota = "A", f"{reali} passo/i di workflow"
            elif genere == "py" and pct.get(f, -1) >= soglia:
                livello, nota = "B", f"coperto {pct[f]:.0f}% dai test"
            elif (via := delegato(f, esenzioni, esito, righe)):
                livello, nota = "A", f"lanciato da {via}, che un workflow esegue"
            elif f in provati and PROVA_SH.exists():
                livello, nota = "T", "lanciato da sh_con_finti.bats con i comandi di sistema finti"
            elif (r := esente(f, esenzioni)):
                livello, nota = "E", r
            elif genere == "sh":
                livello, nota = "X", ("nessuna esecuzione: aggiungilo a plans/copertura-ci-sh-provati.json "
                                      "o dagli un'esenzione con ragione misurata")
            else:
                extra = f"; {solo_help} menzione/i solo --help" if solo_help else ""
                if genere == "py" and f in pct:
                    extra += f"; coperto {pct[f]:.0f}% (soglia {soglia:.0f}%)"
                livello, nota = "X", "nessuna prova di esecuzione" + extra
            esito[f] = {"genere": genere, "livello": livello, "nota": nota}
    return {"soglia": soglia, "file": esito}


def sintassi_sh() -> int:
    rotti = 0
    for f in inventario(tracciati())["sh"]:
        r = subprocess.run(["bash", "-n", f], cwd=RADICE, capture_output=True, text=True)
        if r.returncode:
            rotti += 1
            print(f"✗ {f}: {r.stderr.strip()}")
    print(f"bash -n: {'tutti ok' if not rotti else str(rotti) + ' rotti'}")
    return 1 if rotti else 0


def aggiorna_misura(cov_json: Path) -> None:
    dati = json.loads(cov_json.read_text(encoding="utf-8"))["files"]
    script = {str(Path(k).resolve().relative_to(RADICE)): round(v["summary"]["percent_covered"], 1)
              for k, v in dati.items() if "/tests/" not in k}
    vecchia = carica(MISURA, {})
    # Vale la misura nuova, anche se più bassa: con il massimo una copertura
    # scesa restava alta nel file e il livello B diceva il falso. Va lanciata
    # sull'intera suite (la riga ``come`` del file dice con quale comando).
    MISURA.write_text(json.dumps({
        "soglia": vecchia.get("soglia", SOGLIA_DEFAULT),
        "come": "coverage run in parallelo con sottoprocessi (COVERAGE_PROCESS_START) su "
                "`pytest scripts/tests -n auto -m 'not scrive_nel_repo'`; percentuale di righe dello script",
        "script": dict(sorted(script.items())),
    }, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(script)} script in {MISURA.relative_to(RADICE)}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="exit 1 se un file è fuori da CI")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--sintassi-sh", action="store_true")
    ap.add_argument("--misura-da", type=Path, metavar="COV.JSON",
                    help="riscrive plans/copertura-ci-misura.json con questa misura (intera suite)")
    a = ap.parse_args(argv)
    if a.sintassi_sh:
        return sintassi_sh()
    if a.misura_da:
        aggiorna_misura(a.misura_da)
        return 0
    r = classifica()
    if a.json:
        print(json.dumps(r, indent=1, ensure_ascii=False))
    conti: dict[str, dict[str, int]] = {}
    for f, v in r["file"].items():
        conti.setdefault(v["genere"], {}).setdefault(v["livello"], 0)
        conti[v["genere"]][v["livello"]] += 1
    if not a.json:
        for g, c in sorted(conti.items()):
            print(f"{g:5} " + "  ".join(f"{k}={n}" for k, n in sorted(c.items())))
    fuori = sorted(f for f, v in r["file"].items() if v["livello"] == "X")
    for f in fuori:
        print(f"✗ fuori da CI: {f}: {r['file'][f]['nota']}", file=sys.stderr if a.json else sys.stdout)
    if fuori:
        print(f"{len(fuori)} file fuori da CI. Aggiungi un passo di workflow che lo esegue, "
              "o un'esenzione con la ragione misurata in plans/copertura-ci-esenzioni.json.",
              file=sys.stderr)
    return 1 if (a.check and fuori) else 0


if __name__ == "__main__":
    raise SystemExit(main())
