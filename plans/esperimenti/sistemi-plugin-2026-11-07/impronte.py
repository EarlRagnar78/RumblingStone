#!/usr/bin/env python3
"""impronte.py — l'impronta SHA-256 delle uscite degli strumenti di fascia A, B e C.

Il banco d'invarianza di ADR-0111: spostare una tabella dal codice al plugin
`dnd35` non deve cambiare un byte di quello che gli strumenti stampano su un
modulo 3.5. Si lancia prima di un lotto (`--scrivi`) e dopo (`--confronta`);
una riga diversa è una regressione finché il DM non dice il contrario. La CI lancia
`--confronta` a ogni PR (R-358).

    python3 plans/esperimenti/sistemi-plugin-2026-11-07/impronte.py --scrivi
    python3 plans/esperimenti/sistemi-plugin-2026-11-07/impronte.py --confronta

Ogni comando gira con il seme fisso dove ne ha uno, e in sola lettura.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILE = Path(__file__).with_name("IMPRONTE.json")
COMANDI = {
    "genera_creatura_gs7": ["scripts/genera_creatura.py", "--gs", "7", "--seed", "42"],
    "genera_creatura_gs14": ["scripts/genera_creatura.py", "--gs", "14", "--seed", "7"],
    "suggest_encounter": ["scripts/suggest_encounter.py", "--seed", "42"],
    "suggest_loot_el13": ["scripts/suggest_loot.py", "--el", "13", "--pcs", "4", "--seed", "42"],
    "suggest_loot_wild": ["scripts/suggest_loot.py", "--el", "11", "--wild", "--seed", "1"],
    "update_xp_check": ["scripts/update_xp.py", "--check"],
    "validate_bestiario": ["scripts/validate_bestiario.py"],
    "conformita_statblocchi": ["scripts/conformita_statblocchi.py"],
    "derive_statblocks": ["scripts/derive_statblocks.py"],
    "validate_modules": ["scripts/validate_modules.py"],
    "validate_standalone": ["scripts/validate_standalone.py"],
    "domande_developer": ["scripts/domande_developer.py", "--json"],
}


#: Le righe che cambiano con l'orologio e non con il codice. Senza questa
#: pulizia `update_xp --check` cambiava impronta a ogni minuto (trovato al
#: primo confronto di L1, 2026-11-07).
OROLOGIO = [re.compile(rb"^_Last update: .*$", re.M)]


#: Si stampa quando una riga è rossa: è il messaggio che legge chi apre il log della CI.
CHE_FARE = """
Che cosa fare (la fotografia non si rigenera alla cieca):
 1. Vedi il diff dell'uscita: lancia il comando qui sopra in questo ramo e in un
    worktree del commit della fotografia, e confronta le due uscite
    (commit: git log -1 --format=%h -- plans/esperimenti/sistemi-plugin-2026-11-07/IMPRONTE.json).
 2. Prova che la differenza viene dai dati e non dal codice, con la prova incrociata
    di MS-0185 e MS-0594 (plans/MEMORIA-STORICA.md): dati di quel commit con scripts/
    e sistemi/ di oggi devono ridare le impronte vecchie; dati di oggi con scripts/
    e sistemi/ di allora, le nuove. I YAML e i TSV di scripts/ contano come dati.
    Se la differenza viene dal codice è una regressione: si corregge il codice.
 3. Solo allora: python3 plans/esperimenti/sistemi-plugin-2026-11-07/impronte.py --scrivi
    e il commit di IMPRONTE.json dice quale scelta ha cambiato l'uscita."""


def spiega(nome: str, prima: "dict | None", ora: dict) -> str:
    """Una riga rossa: dimensioni, uscita e hash prima e dopo, e il comando che la produce."""
    if prima is None:
        conto = f"non è nella fotografia; ora {ora['byte']} byte, uscita {ora['uscita']}"
    else:
        conto = (f"{prima['byte']} → {ora['byte']} byte, uscita {prima['uscita']} → {ora['uscita']}, "
                 f"sha {prima['sha256'][:12]} → {ora['sha256'][:12]}")
    return f"   {conto}\n   comando: python3 {' '.join(COMANDI[nome])}"


def impronta(argv: "list[str]") -> dict:
    r = subprocess.run([sys.executable, *argv], cwd=ROOT, capture_output=True, timeout=600)
    uscita = r.stdout
    for rx in OROLOGIO:
        uscita = rx.sub(b"<orologio>", uscita)
    return {"uscita": r.returncode, "sha256": hashlib.sha256(uscita).hexdigest(),
            "byte": len(uscita)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--scrivi", action="store_true")
    g.add_argument("--confronta", action="store_true")
    a = ap.parse_args(argv)
    ora = {k: impronta(v) for k, v in COMANDI.items()}
    if a.scrivi:
        FILE.write_text(json.dumps(ora, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        for k, v in ora.items():
            print(f"{k:24s} uscita {v['uscita']}  {v['byte']:>7d} byte  {v['sha256'][:12]}")
        return 0
    prima = json.loads(FILE.read_text(encoding="utf-8"))
    diversi = [k for k in COMANDI if prima.get(k) != ora[k]]
    for k in COMANDI:
        print(("🔴 " if k in diversi else "✅ ") + k)
        if k in diversi:
            print(spiega(k, prima.get(k), ora[k]))
    if diversi:
        print(CHE_FARE)
    return 1 if diversi else 0


if __name__ == "__main__":
    sys.exit(main())
