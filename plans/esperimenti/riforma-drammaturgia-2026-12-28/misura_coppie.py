#!/usr/bin/env python3
"""Misura prima/dopo delle cinque coppie della prova su ARC-07 (sola lettura sul repo).

Il «prima» si legge dal master com'era al commit BASE, alla riga dichiarata in coppie.json; il «dopo» sta in coppie.json.
Uso:  python3 misura_coppie.py [--testi]
Con --testi scrive prima.md e dopo.md, due copie con i soli cinque passi, per ciclo_prosa.py e validate_prosa.py.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[2]
sys.path.insert(0, str(RADICE / "scripts"))
import misura_craft as mc  # noqa: E402

MASTER = "07_il Portale Della Forgia Eterna/ARC07-DEF-1-PIANO-TERRA-TERROS.md"
BASE = "45dde3c0"  # prima dei testi approvati: le righe dichiarate nei JSON valgono qui


def righe_master() -> "list[str]":
    return subprocess.run(["git", "-C", str(RADICE), "show", f"{BASE}:{MASTER}"], check=True,
                          capture_output=True, encoding="utf-8").stdout.splitlines()


def prima(riga: int, righe: "list[str]") -> str:
    blocco = []
    for r in righe[riga - 1:]:
        if not r.startswith(">"):
            break
        blocco.append(r.lstrip("> ").rstrip())
    testo = " ".join(blocco)
    testo = re.sub(r"^\*\*.*?\*\*\s*", "", testo)
    return testo.replace("*", "").strip()


def frasi(t: str) -> "list[str]":
    return [f for f in re.split(r"(?<=[.!?…])»?\s+", t.strip("«»")) if f.strip()]


def misura(t: str) -> dict:
    fr = frasi(t)
    lung = [len(re.findall(r"[\wàèéìòù']+", f)) for f in fr]
    box = "> **Read-aloud.** *" + t + "*\n"
    return {
        "parole": sum(lung), "frasi": len(fr), "min": min(lung), "max": max(lung),
        "sensi": mc.dettagli_sensoriali(t), "nomi": len(mc.nomi_propri(t)),
        "gulpease": round(mc.gulpease(t)),
        "senza_costrutto": len(mc.box_senza_costrutto_italiano(box)),
        "p1": len(mc.box_con_p1(box)),
    }


def coppie() -> "list[dict]":
    righe = righe_master()
    dati = json.loads((QUI / "coppie.json").read_text(encoding="utf-8"))
    for c in dati:
        c["prima"] = prima(c["riga"], righe)
    return dati


def main() -> int:
    dati = coppie()
    if "--testi" in sys.argv:
        for lato in ("prima", "dopo"):
            pezzi = [f"## {c['nome']}\n\n> **Read-aloud ({c['pilastro']} lead).** *{c[lato]}*\n" for c in dati]
            (QUI / f"{lato}.md").write_text(f"# Prova ARC-07: {lato}\n\n" + "\n".join(pezzi), encoding="utf-8")
    voci = list(misura("Prova. Una frase."))
    print("| # | lato | " + " | ".join(voci) + " |")
    print("|---|---|" + "---|" * len(voci))
    for c in dati:
        for lato in ("prima", "dopo"):
            m = misura(c[lato])
            print(f"| {c['id']} | {lato} | " + " | ".join(str(m[v]) for v in voci) + " |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
