#!/usr/bin/env python3
"""R-407: capacità mitiche e oggetti mitici di PF1e come nomi e numeri.

Uso: estrai_mitico_cammini.py PRD_DIR [--scrivi] [--check]
  PRD_DIR  la cache di devonjones/PSRD-Data (book-ma.db, Mythic Adventures)
Senza --scrivi stampa i conti per cammino; con --scrivi riscrive il toml; con --check esce 1 se il
toml su disco non è quello che l'estrattore produce.

Le capacità sono le voci «ability» sotto le regole degli eroi mitici: per cammino e tier, universali
e di base, più i tratti di cammino (scelta iniziale e capacità di 10º). Restano fuori le voci
«ability» di mostri, talenti e regole dei mostri. Nessuna descrizione (ADR-0126): i bonus scritti
dentro la prosa non si estraggono.
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
USCITA = ROOT / "sistemi" / "pf1e" / "dati" / "mitico_cammini.toml"
PRD = "devonjones/PSRD-Data@76ea4784"
CATEGORIE = {
    "Weapon Special Abilities": "capacità speciale di arma",
    "Armor and Shield Special Abilities": "capacità speciale di armatura e scudo",
    "Specific Weapons": "arma specifica",
    "Specific Armors and Shields": "armatura o scudo specifico",
    "Other Magic Items": "oggetto meraviglioso",
    "Minor Artifacts": "artefatto minore",
    "Major Artifacts": "artefatto maggiore",
}


def _leggi(prd_dir: Path):
    db = sqlite3.connect(f"file:{prd_dir / 'book-ma.db'}?mode=ro", uri=True)
    sez = {r[0]: r for r in db.execute(
        "select section_id, type, parent_id, name, body, description from sections order by lft")}
    return db, sez


def _catena(sez: dict, i: int) -> list[str]:
    """I nomi degli antenati di `i`, dal più vicino."""
    nomi = []
    while (i := sez[i][2]) in sez:
        nomi.append(sez[i][3])
    return nomi


def capacita(prd_dir: Path) -> list[dict]:
    db, sez = _leggi(prd_dir)
    tipi = dict(db.execute("select section_id, ability_type from ability_types"))
    out = []
    for i, (_, tipo, _, nome, corpo, descr) in sez.items():
        if tipo != "ability":
            continue
        su = _catena(sez, i)
        if "Mythic Heroes" not in su:
            continue
        padre = su[0]
        v = {"nome": nome.strip()}
        if m := re.match(r"(\d+)(?:st|nd|rd|th)-Tier (\w+) Path Abilities$", padre):
            v["cammino"] = "universale" if m.group(2) == "Universal" else m.group(2)
            v["tier"] = int(m.group(1))
        else:
            if padre == "Base Mythic Abilities":
                v["cammino"] = "base"
            else:
                # tratti del cammino: «Archmage Features» e, sotto, la scelta («Archmage Arcana»)
                sezione = next(n for n in su if n.endswith(" Features"))
                v["cammino"] = sezione.removesuffix(" Features")
                if padre != sezione:
                    v["scelta"] = padre
            testo = re.sub(r"<[^>]+>", " ", corpo or descr or "")
            m = re.search(r"\bAt (\d+)(?:st|nd|rd|th) tier\b", testo)
            v["tier"] = int(m.group(1)) if m else 1
        if t := tipi.get(i):
            v["tipo"] = t
        out.append(v)
    return out


def _mo(s: str) -> "int | None":
    m = re.fullmatch(r"(?:Cost )?([\d,]+) gp", s.strip())
    return int(m.group(1).replace(",", "")) if m else None


def oggetti(prd_dir: Path) -> list[dict]:
    db, sez = _leggi(prd_dir)
    out = []
    for i, (_, tipo, padre, nome, _, _) in sez.items():
        if tipo != "item":
            continue
        v = {"nome": nome.strip(), "categoria": CATEGORIE[sez[padre][3]]}
        for slot, cl, prezzo, peso in db.execute(
                "select slot, cl, price, weight from item_details where section_id=?", (i,)):
            if slot and slot != "none":
                v["slot"] = slot
            if m := re.match(r"(\d+)(?:st|nd|rd|th)", cl or ""):
                v["livello_incantatore"] = int(m.group(1))
            prezzo = (prezzo or "").strip()
            if m := re.fullmatch(r"\+(\d+) bonus", prezzo):
                v["bonus_equivalente"] = int(m.group(1))
            elif prezzo.startswith("+") and _mo(prezzo[1:]) is not None:
                v["sovrapprezzo_mo"] = _mo(prezzo[1:])
            elif _mo(prezzo) is not None:
                v["prezzo_mo"] = _mo(prezzo)
            if peso and re.match(r"[\d/]", peso):
                v["peso"] = peso
        for (valore,) in db.execute(
                "select value from item_misc where section_id=? and subsection='Construction Requirements'", (i,)):
            if (valore or "").startswith("Cost ") and _mo(valore) is not None:
                v["costo_mo"] = _mo(valore)
        out.append(v)
    return out


def _toml(prd_dir: Path) -> str:
    testa = (
        "# sistemi/pf1e/dati/mitico_cammini.toml — capacità mitiche e oggetti mitici\n#\n"
        "# GENERATO da plans/esperimenti/r407-mitico-cammini/estrai_mitico_cammini.py da PRD PF1e, Mythic Adventures,\n"
        f"# book-ma.db ({PRD}, Open Game Content, OGL 1.0a). Non si corregge a mano.\n"
        "# Solo nome e numeri (R-407); i bonus scritti dentro la prosa non si estraggono.\n"
    )
    blocchi = []
    for chiave, voci in (("capacita_mitiche", capacita(prd_dir)), ("oggetti_mitici", oggetti(prd_dir))):
        for v in voci:
            righe = [f"{k} = {json.dumps(x, ensure_ascii=False)}" for k, x in v.items()]
            blocchi.append("\n".join([f"[[{chiave}]]", *righe]))
    return testa + "\n" + "\n\n".join(blocchi) + "\n"


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    prd = Path(args[0])
    testo = _toml(prd)
    conti = Counter(v["cammino"] for v in capacita(prd))
    print(f"{sum(conti.values())} capacità ({', '.join(f'{k} {n}' for k, n in conti.items())}) · "
          f"{len(oggetti(prd))} oggetti mitici")
    if "--scrivi" in argv:
        USCITA.write_text(testo, encoding="utf-8")
        print("scritto:", USCITA.relative_to(ROOT))
    if "--check" in argv:
        if not USCITA.exists() or USCITA.read_text(encoding="utf-8") != testo:
            print("ERRORE: diverso da quello dell'estrattore:", USCITA.relative_to(ROOT))
            return 1
        print("ok: il toml è quello che l'estrattore produce")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
