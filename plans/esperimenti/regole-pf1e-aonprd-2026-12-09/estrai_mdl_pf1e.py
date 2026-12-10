#!/usr/bin/env python3
"""Scrive `sistemi/pf1e/dati/mdl.toml`: le razze PF1e senza dadi vita razziali (R-230).

Uso: python3 -I estrai_mdl_pf1e.py [<cartella di PSRD-Data>]            # scrive il file
     python3 -I estrai_mdl_pf1e.py --check [<cartella di PSRD-Data>]    # 1 se il file non è aggiornato

Il PRD PF1e non ha il modificatore di livello: l'unico «level adjustment» di tutti i libri letti è quello di un
incantesimo con metamagia (verificato su book-cr, arg, b1…b2, gmg, um). Le razze giocabili dell'Advanced Race
Guide (book-arg.db, OGL) sono pensate per un personaggio di 1° livello senza dadi vita razziali: il loro
modificatore di livello è 0. Qui entrano le 29 razze dell'ARG oltre al Core, ognuna col tipo di creatura che il
testo dichiara («are humanoids with the … subtype», «Native Outsider»). Stessa forma di
sistemi/dnd35/dati/mdl.toml, che `verifica_scheda` legge per riconoscere la razza.
I nomi con cui una scheda scrive la razza non vengono dal PRD: per le nove razze che il 3.5 ha già si
prendono i suoi, per le altre il nome inglese, singolare e plurale. Deterministico: stesso ingresso, stessi byte.
"""
from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEST = ROOT / "sistemi" / "pf1e" / "dati" / "mdl.toml"
CACHE = Path.home() / ".cache" / "rumblingstone" / "srd" / "PSRD-Data-76ea47846041"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import razze_arg_pf1e as A  # noqa: E402

_PLURALI = {"suli": "suli(?:s)?", "gillman": "gillm[ae]n", "dhampir": "dhampir[is]?", "ifrit": "ifrit[is]?",
            "tengu": "tengu", "ratfolk": "ratfolk", "catfolk": "catfolk", "merfolk": "merfolk"}


def nome(slug: str, tre_cinque: dict) -> str:
    if slug in tre_cinque:
        return tre_cinque[slug]
    return _PLURALI.get(slug) or f"{re.escape(slug)}(?:s|es)?"


def testo(cartella: Path) -> str:
    razze = A.razze_arg(cartella)
    assert len(razze) == 29, len(razze)
    t35 = tomllib.loads((ROOT / "sistemi" / "dnd35" / "dati" / "mdl.toml").read_text(encoding="utf-8"))["mdl"]["nomi"]
    out = ["# sistemi/pf1e/dati/mdl.toml — le razze PF1e senza dadi vita razziali (R-230)",
           "#",
           "# GENERATO da plans/esperimenti/regole-pf1e-aonprd-2026-12-09/estrai_mdl_pf1e.py",
           "# dal PRD PF1e (PSRD-Data@76ea4784, book-arg.db, OGL; stesso testo di aonprd.com). Non si corregge a mano.",
           "# Il PRD non ha il modificatore di livello: le razze giocabili dell'Advanced Race Guide sono per un",
           "# personaggio di 1° livello senza dadi vita razziali, quindi `mdl = 0` (il capitolo «Challenging Advanced and Monstrous Races»",
           "# dà un'altra cosa: un aggiustamento dell'APL per i punti razza spesi). Stessa forma di",
           "# sistemi/dnd35/dati/mdl.toml.",
           "",
           "[mdl.razze]",
           "# PRD, Advanced Race Guide, «<Razza> Racial Traits»: tipo di creatura"]
    for x in razze:
        out.append(f'"{x["slug"]}" = {{ mdl = 0, tipo = "{x["tipo"]}", fonte = "book-arg.db" }}')
    out += ["", "[mdl.nomi]",
            "# come una scheda scrive la razza (espressioni regolari; non vengono dal PRD: quelle delle razze che il 3.5",
            "# ha già sono le sue, le altre sono il nome inglese col plurale)"]
    for x in razze:
        out.append(f'"{x["slug"]}" = \'\'\'{nome(x["slug"], t35)}\'\'\'')
    return "\n".join(out) + "\n"


def main(argv: "list[str]") -> int:
    check = "--check" in argv
    resto = [a for a in argv if a != "--check"]
    cartella = Path(resto[0]) if resto else CACHE
    if not (cartella / "book-arg.db").is_file():
        print(f"estrai_mdl_pf1e: manca {cartella}/book-arg.db", file=sys.stderr)
        return 2
    nuovo = testo(cartella)
    if check:
        if not DEST.is_file() or DEST.read_text(encoding="utf-8") != nuovo:
            print(f"estrai_mdl_pf1e: {DEST.relative_to(ROOT)} non è aggiornato", file=sys.stderr)
            return 1
        return 0
    DEST.write_text(nuovo, encoding="utf-8")
    print(f"estrai_mdl_pf1e: scritto {DEST.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
