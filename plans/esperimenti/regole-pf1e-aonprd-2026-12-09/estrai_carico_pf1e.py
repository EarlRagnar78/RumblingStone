#!/usr/bin/env python3
"""Scrive `sistemi/pf1e/dati/carico.toml`: la capacità di carico PF1e (R-254).

Uso: python3 -I estrai_carico_pf1e.py [<cartella di PSRD-Data>]            # scrive il file
     python3 -I estrai_carico_pf1e.py --check [<cartella di PSRD-Data>]    # 1 se il file non è aggiornato

Dal PRD PF1e (PSRD-Data@76ea4784, book-cr.db, OGL; stesso testo di aonprd.com): «Table: Carrying Capacity»
(carico leggero, medio e pesante per Forza da 1 a 29, e «+10 ×4»), «Table: Encumbrance Effects» (Des massima,
penalità di prova e corsa del carico medio e pesante) e il testo «Lifting and Dragging» / «Bigger and Smaller
Creatures» / «Tremendous Strength» (moltiplicatori per taglia di bipedi e quadrupedi, sollevare, trascinare).
La velocità ridotta dal carico è quella dell'armatura (`[movimento.ridotta]`, PRD «Armor and Encumbrance for
Other Base Speeds»). Deterministico: stesso ingresso, stessi byte.
"""
from __future__ import annotations

import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEST = ROOT / "sistemi" / "pf1e" / "dati" / "carico.toml"
CACHE = Path.home() / ".cache" / "rumblingstone" / "srd" / "PSRD-Data-76ea47846041"
TAGLIE = ["Fine", "Diminutive", "Tiny", "Small", "Medium", "Large", "Huge", "Gargantuan", "Colossal"]


def _testo(corpo: "str | None") -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", (corpo or "").replace("&ndash;", "-").replace("&times;", "×"))).strip()


def _lbs(t: str) -> int:
    return int(re.search(r"[\d,]+", t.split("-")[-1] if "-" in t else t).group(0).replace(",", ""))


def tabella(db: sqlite3.Connection) -> "dict[int, tuple[int, int, int]]":
    (b,) = db.execute("SELECT body FROM sections WHERE name = 'Table: Carrying Capacity'").fetchone()
    out = {}
    for f, l, m, h in re.findall(r"<tr[^>]*><td>(\d+)</td><td>([^<]*)</td><td>([^<]*)</td><td>([^<]*)</td>", b):
        out[int(f)] = (_lbs(_testo(l).replace(" or less", "")), _lbs(_testo(m)), _lbs(_testo(h)))
    assert sorted(out) == list(range(1, 30)), sorted(out)
    assert re.search(r"<td>\+10</td><td>&times;4</td><td>&times;4</td><td>&times;4</td>", b)
    return out


def effetti(db: sqlite3.Connection) -> "dict[str, dict]":
    (b,) = db.execute("SELECT body FROM sections WHERE name = 'Table: Encumbrance Effects'").fetchone()
    out = {}
    for nome, des, prova, corsa in re.findall(
            r"<td>(Medium|Heavy)</td><td>\+(\d+)</td><td>-(\d+)</td><td>[^<]*</td><td>[^<]*</td><td>(?:&times;|×)(\d)</td>", b):
        out["medio" if nome == "Medium" else "pesante"] = {"des_max": int(des), "prova": -int(prova), "corsa": int(corsa)}
    assert sorted(out) == ["medio", "pesante"], out
    return out


def _frazione(t: str) -> str:
    m = re.fullmatch(r"(?:(\d+)-)?(\d+)(?:/(\d+))?", t)
    assert m, t
    if m.group(1):                                     # «1-1/2»
        return f"{int(m.group(1)) * int(m.group(3)) + int(m.group(2))}/{m.group(3)}"
    return f"{m.group(2)}/{m.group(3) or 1}"


def _moltiplicatori(testo: str) -> "dict[str, str]":
    out = {}
    for t, v in re.findall(r"(Fine|Diminutive|Tiny|Small|Medium|Large|Huge|Gargantuan|Colossal) ×([\d/-]+)", testo):
        out[t] = _frazione(v)
    return out


def testo(cartella: Path) -> str:
    db = sqlite3.connect(f"file:{cartella / 'book-cr.db'}?mode=ro", uri=True)
    t = tabella(db)
    e = effetti(db)
    (b,) = db.execute("SELECT body FROM sections WHERE body LIKE '%Lifting and Dragging%' AND body LIKE '%Bigger and Smaller%'"
                      ).fetchone()
    x = _testo(b)
    biped = x[x.index("Bigger and Smaller Creatures"):x.index("Quadrupeds")]
    quad = x[x.index("Quadrupeds"):x.index("Tremendous Strength")]
    mb, mq = _moltiplicatori(biped), _moltiplicatori(quad)
    mb["Medium"] = "1/1"
    assert sorted(mb) == sorted(TAGLIE) and sorted(mq) == sorted(TAGLIE), (mb, mq)
    da_terra = int(re.search(r"lift as much as (double) his maximum load off the ground", x) and 2)
    trascina = int(re.search(r"push or drag along the ground as much as five times", x) and 5)
    assert da_terra == 2 and trascina == 5
    assert "multiply the numbers in that row by 4 for every 10 points" in x
    out = ["# sistemi/pf1e/dati/carico.toml — la capacità di carico PF1e (R-254)",
           "#",
           "# GENERATO da plans/esperimenti/regole-pf1e-aonprd-2026-12-09/estrai_carico_pf1e.py",
           "# dal PRD PF1e (PSRD-Data@76ea4784, book-cr.db, OGL; stesso testo di aonprd.com). Non si corregge a mano.",
           "# Pesi in libbre (lb.), per un bipede Medio. La velocità ridotta dal carico è `[movimento.ridotta]`.",
           "",
           "[carico]",
           "# PRD, «Tremendous Strength»: oltre 29 si prende la riga 20-29 con la stessa cifra delle unità e si moltiplica per 4 ogni 10 punti",
           "ogni_10_per = 4",
           "# PRD, «Lifting and Dragging»: il carico massimo (colonna pesante) si alza sopra la testa; da terra il doppio; si trascina il quintuplo",
           f"da_terra_per = {da_terra}",
           f"trascinare_per = {trascina}",
           "",
           "[carico.forza]",
           "# Forza = [fino a carico leggero, fino a carico medio, fino a carico pesante]"]
    out += [f'"{k}" = [{a}, {b2}, {c}]' for k, (a, b2, c) in sorted(t.items())]
    out += ["", "[carico.effetti]",
            "# PRD, «Table: Encumbrance Effects»: Des massima alla CA, penalità di prova, moltiplicatore di corsa; il carico leggero non pesa"]
    out += [f'{k} = {{ des_max = {v["des_max"]}, prova = {v["prova"]}, corsa = {v["corsa"]} }}' for k, v in e.items()]
    out += ["", "[carico.bipede]", "# PRD, «Bigger and Smaller Creatures»: moltiplicatore per taglia (frazione)"]
    out += [f'"{k}" = "{mb[k]}"' for k in TAGLIE]
    out += ["", "[carico.quadrupede]"]
    out += [f'"{k}" = "{mq[k]}"' for k in TAGLIE]
    return "\n".join(out) + "\n"


def main(argv: "list[str]") -> int:
    check = "--check" in argv
    resto = [a for a in argv if a != "--check"]
    cartella = Path(resto[0]) if resto else CACHE
    if not (cartella / "book-cr.db").is_file():
        print(f"estrai_carico_pf1e: manca {cartella}/book-cr.db", file=sys.stderr)
        return 2
    nuovo = testo(cartella)
    if check:
        if not DEST.is_file() or DEST.read_text(encoding="utf-8") != nuovo:
            print(f"estrai_carico_pf1e: {DEST.relative_to(ROOT)} non è aggiornato", file=sys.stderr)
            return 1
        return 0
    DEST.write_text(nuovo, encoding="utf-8")
    print(f"estrai_carico_pf1e: scritto {DEST.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
