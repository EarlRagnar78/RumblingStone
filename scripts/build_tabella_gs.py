#!/usr/bin/env python3
"""
build_tabella_gs.py — la tabella dei gradi di sfida di `monsters.md`, dai dati (R-421).

La tabella scritta a mano dava GS sbagliati (balor 15 invece di 20). Ora le due
sezioni fra i marcatori si generano da `sistemi/dnd35/dati/creature_base*.toml`,
gli stessi dati che `verifica_scheda` e `misura_plugin_regole` controllano.

Uso:
    python3 scripts/build_tabella_gs.py              # riscrive le sezioni
    python3 scripts/build_tabella_gs.py --check      # esce 1 se non sono allineate
    python3 scripts/build_tabella_gs.py --srd CACHE  # con --check, riscontra i valori
                                                     # dichiarati qui sui file dell'SRD
"""
from __future__ import annotations

import argparse
import re
import sys
import tomllib
from fractions import Fraction
from pathlib import Path

RADICE = Path(__file__).resolve().parents[1]
BERSAGLIO = RADICE / "skills/dnd-35-srd/references/monsters.md"
DATI = RADICE / "sistemi/dnd35/dati"

#: (nome in tabella, chiave nei dati)
MOSTRI = [(n, n) for n in (
    "gnoll", "ghoul", "bugbear", "ghast", "shadow", "ogre", "doppelganger", "gargoyle",
    "minotaur", "troll", "manticore", "wraith", "wyvern", "ettin", "lamia", "hill giant",
    "stone giant", "frost giant", "fire giant", "cloud giant", "storm giant", "balor",
    "pit fiend", "tarrasque")] + [
    ("human warrior skeleton", "human warrior skeleton"),
    ("human commoner zombie", "human commoner zombie"),
    ("dire rat", "dire rat"),
    ("Medium monstrous spider", "monstrous spider, medium"),
    ("Large monstrous spider", "monstrous spider, large"),
    ("werewolf", "werewolf, hybrid form"),
    ("wereboar", "wereboar, hybrid form"),
    ("weretiger", "weretiger, hybrid form"),
]
#: fuori dall'SRD: il valore viene da creature_base_dndtools.toml
FUORI_SRD = [("mind flayer (not in the SRD)", "mind flayer")]
#: umanoidi a livelli di classe: nei dati non c'è la riga, il GS è quello del blocco
#: del guerriero di 1° nell'SRD. `--srd` li riscontra: (nome, GS, file).
DICHIARATI = [("kobold", "1/4", "monsters-k-l.md"), ("goblin", "1/3", "monsters-g.md"),
              ("hobgoblin", "1/2", "monsters-h-i.md"), ("orc", "1/2", "monsters-o-r.md")]
ETA = ["wyrmling", "very young", "young", "juvenile", "young adult", "adult",
       "mature adult", "old", "very old", "ancient", "wyrm", "great wyrm"]


def _dati(nome: str) -> dict:
    return tomllib.loads((DATI / nome).read_text(encoding="utf-8"))


def tabella_mostri() -> str:
    base = _dati("creature_base.toml")["creature_base"]
    altri = _dati("creature_base_dndtools.toml")["creature_base_dndtools"]
    voci = [(str(base[k]["gs"]), n) for n, k in MOSTRI]
    voci += [(str(altri[k]["gs"]), n) for n, k in FUORI_SRD]
    voci += [(gs, n) for n, gs, _ in DICHIARATI]
    per_gs: dict[str, list[str]] = {}
    for gs, nome in voci:
        per_gs.setdefault(gs, []).append(nome)
    righe = ["| CR | Monster Examples |", "|---|---|"]
    righe += [f"| {gs} | {', '.join(sorted(per_gs[gs]))} |" for gs in sorted(per_gs, key=Fraction)]
    return "\n".join(righe)


def tabella_draghi() -> str:
    draghi = _dati("creature_base.toml")["draghi_eta"]
    righe = ["| Color | " + " | ".join(e.title() for e in ETA) + " |",
             "|---" * (len(ETA) + 1) + "|"]
    righe += [f"| {colore.title()} | " + " | ".join(str(draghi[colore][e]["gs"]) for e in ETA) + " |"
              for colore in sorted(draghi)]
    return "\n".join(righe)


SEZIONI = {"gs-mostri": tabella_mostri, "gs-draghi": tabella_draghi}


def riscrivi(testo: str) -> str:
    for nome, genera in SEZIONI.items():
        rx = re.compile(rf"(<!-- {nome}: generata da scripts/build_tabella_gs\.py -->\n).*?"
                        rf"(\n<!-- /{nome} -->)", re.S)
        testo, n = rx.subn(lambda m, g=genera: m.group(1) + g() + m.group(2), testo)
        if n != 1:
            raise SystemExit(f"build_tabella_gs: marcatori «{nome}» trovati {n} volte in {BERSAGLIO}")
    return testo


def controlla_srd(cache: Path) -> list[str]:
    """I valori di DICHIARATI contro la riga «Challenge Rating» dell'SRD."""
    errori = []
    for nome, gs, file in DICHIARATI:
        testo = (cache / "monsters" / file).read_text(encoding="utf-8")
        inizio = re.search(rf"^## {nome}\b", testo, re.M | re.I)
        trovato = inizio and re.search(
            r"Challenge Rating:?(?:</th><td>|\*\*)?\s*([0-9/]+)", testo[inizio.end():])
        if not trovato or trovato.group(1) != gs:
            errori.append(f"{nome}: dichiarato {gs}, nell'SRD {trovato.group(1) if trovato else 'niente'}")
    return errori


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    p.add_argument("--check", action="store_true")
    p.add_argument("--srd", type=Path, help="cartella srd-v3.5-md-* della cache")
    a = p.parse_args(argv)
    testo = BERSAGLIO.read_text(encoding="utf-8")
    nuovo = riscrivi(testo)
    errori = controlla_srd(a.srd) if a.srd else []
    if a.check and nuovo != testo:
        errori.append("monsters.md non è allineato: python3 scripts/build_tabella_gs.py")
    for e in errori:
        print(f"✗ {e}", file=sys.stderr)
    if not a.check:
        BERSAGLIO.write_text(nuovo, encoding="utf-8")
    if not errori:
        print("✓ build_tabella_gs: tabella dei GS allineata")
    return 1 if errori else 0


if __name__ == "__main__":
    sys.exit(main())
