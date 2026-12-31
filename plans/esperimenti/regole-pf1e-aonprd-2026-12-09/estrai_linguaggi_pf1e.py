#!/usr/bin/env python3
"""Scrive `sistemi/pf1e/dati/linguaggi.toml`: i linguaggi che razza e classe danno da soli nel PF1e (R-224).

Uso: python3 -I estrai_linguaggi_pf1e.py [<cartella di PSRD-Data>]            # scrive il file
     python3 -I estrai_linguaggi_pf1e.py --check [<cartella di PSRD-Data>]    # 1 se il file non è aggiornato

Dal PRD PF1e (PSRD-Data@76ea4784, book-cr.db, OGL; stesso testo di aonprd.com): la voce «Languages» sotto
«<Razza> Racial Traits» («begin play speaking X, Y, and Z») per le sette razze del Core, e «Bonus Languages»
del druido («A druid also knows Druidic»). I linguaggi a scelta per l'Intelligenza alta non sono automatici e
restano fuori. I nomi con cui una scheda scrive ogni linguaggio non vengono dal PRD (sono i regex del plugin 3.5,
più Silvano, che il PF1e dà ai gnomi). Deterministico: stesso ingresso, stessi byte.
"""
from __future__ import annotations

import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEST = ROOT / "sistemi" / "pf1e" / "dati" / "linguaggi.toml"
CACHE = Path.home() / ".cache" / "rumblingstone" / "srd" / "PSRD-Data-76ea47846041"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import razze_arg_pf1e as A  # noqa: E402
RAZZE = {"Dwarf": "dwarf", "Elf": "elf", "Gnome": "gnome", "Half-Elf": "half-elf", "Half-Orc": "half-orc",
         "Halfling": "halfling", "Human": "human"}
# come una scheda scrive ogni linguaggio (espressioni regolari; non vengono dal PRD)
NOMI = {"Common": "comune|common", "Dwarven": "nanico|dwarven", "Elven": "elfico|elven", "Gnome": "gnomesco|gnome",
        "Orc": "orchesco|orc", "Halfling": "halfling", "Druidic": "druidico|druidic", "Sylvan": "silvano|sylvan",
        "Goblin": "goblin", "Draconic": "draconico|draconic", "Undercommon": "sottocomune|undercommon",
        "Celestial": "celestiale|celestial"}


def _testo(corpo: "str | None") -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", corpo or "")).strip()


def razze(db: sqlite3.Connection) -> "dict[str, list[str]]":
    out = {}
    for sid, nome in db.execute("SELECT section_id, name FROM sections WHERE name LIKE '% Racial Traits' "
                                "AND type = 'section' ORDER BY section_id"):
        razza = RAZZE.get(nome.removesuffix(" Racial Traits"))
        if not razza:
            continue
        (corpo,) = db.execute("SELECT body FROM sections WHERE parent_id = ? AND name = 'Languages'", (sid,)).fetchone()
        m = re.search(r"begin play speaking ([^.]+)\.", _testo(corpo))
        out[razza] = [x.strip() for x in re.split(r",\s*(?:and\s+)?|\s+and\s+", m.group(1)) if x.strip()]
    return out


def druido(db: sqlite3.Connection) -> "list[str]":
    (corpo,) = db.execute("SELECT body FROM sections WHERE name = 'Bonus Languages' AND body LIKE '%A druid also knows%'"
                          ).fetchone()
    return [re.search(r"A druid also knows (\w+)", _testo(corpo)).group(1)]


def testo(cartella: Path) -> str:
    db = sqlite3.connect(f"file:{cartella / 'book-cr.db'}?mode=ro", uri=True)
    r, d = razze(db), druido(db)
    assert len(r) == 7 and d == ["Druidic"], (r, d)
    senza = []
    for x in A.razze_arg(cartella):                       # R-230: le razze dell'ARG coi soli linguaggi dai nomi noti
        if x["linguaggi"] and set(x["linguaggi"]) <= set(NOMI):
            r[x["slug"]] = x["linguaggi"]
        else:
            senza.append(x["nome"])
    usati = {x for v in r.values() for x in v} | set(d)
    assert usati <= set(NOMI), usati - set(NOMI)
    q = lambda xs: "[" + ", ".join(f'"{x}"' for x in xs) + "]"  # noqa: E731
    out = ["# sistemi/pf1e/dati/linguaggi.toml — i linguaggi che razza e classe danno da soli nel PF1e (R-224)",
           "#",
           "# GENERATO da plans/esperimenti/regole-pf1e-aonprd-2026-12-09/estrai_linguaggi_pf1e.py",
           "# dal PRD PF1e (PSRD-Data@76ea4784, book-cr.db, OGL; stesso testo di aonprd.com). Non si corregge a mano.",
           "# Stessa forma di sistemi/dnd35/dati/linguaggi.toml. Differenza dal 3.5: il gnomo parla anche Silvano.",
           "",
           "# Razze dell'Advanced Race Guide (R-230) solo se tutti i loro linguaggi hanno un nome di scheda noto;",
           f"# senza linguaggi nel file: {', '.join(senza)}.",
           "",
           "[linguaggi.razze]",
           "# PRD, «<Razza> Racial Traits», Languages: «begin play speaking…»"]
    out += [f'"{k}" = {q(v)}' for k, v in r.items()]
    out += ["", "[linguaggi.classi]", "# PRD, druido, «Bonus Languages»: «A druid also knows Druidic»", f"druid = {q(d)}",
            "", "[linguaggi.nomi]",
            "# come una scheda scrive ogni linguaggio (espressioni regolari; non vengono dal PRD)"]
    out += [f'"{k}" = "{v}"' for k, v in NOMI.items()]
    return "\n".join(out) + "\n"


def main(argv: "list[str]") -> int:
    check = "--check" in argv
    resto = [a for a in argv if a != "--check"]
    cartella = Path(resto[0]) if resto else CACHE
    if not (cartella / "book-cr.db").is_file():
        print(f"estrai_linguaggi_pf1e: manca {cartella}/book-cr.db", file=sys.stderr)
        return 2
    nuovo = testo(cartella)
    if check:
        if not DEST.is_file() or DEST.read_text(encoding="utf-8") != nuovo:
            print(f"estrai_linguaggi_pf1e: {DEST.relative_to(ROOT)} non è aggiornato", file=sys.stderr)
            return 1
        return 0
    DEST.write_text(nuovo, encoding="utf-8")
    print(f"estrai_linguaggi_pf1e: scritto {DEST.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
