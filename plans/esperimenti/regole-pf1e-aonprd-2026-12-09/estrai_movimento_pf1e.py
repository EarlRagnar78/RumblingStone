#!/usr/bin/env python3
"""Scrive `sistemi/pf1e/dati/movimento.toml`: la velocità a terra PF1e (R-223).

Uso: python3 -I estrai_movimento_pf1e.py [<cartella di PSRD-Data>]            # scrive il file
     python3 -I estrai_movimento_pf1e.py --check [<cartella di PSRD-Data>]    # 1 se il file non è aggiornato

Dal PRD PF1e (PSRD-Data@76ea4784, book-cr.db, OGL; stesso testo di aonprd.com):
- le razze dell'Advanced Race Guide oltre al Core (R-230), con la stessa frase «base speed of N feet»;
- le razze del Core: «Normal Speed» / «Slow Speed» / «Slow and Steady» sotto «<Razza> Racial Traits»
  («base speed of N feet»); il nano non rallenta in armatura (Slow and Steady);
- le armature: «Table: Armor and Shields», categoria (Light/Medium/Heavy), bonus e Des massima;
- la velocità ridotta: la tabella «Base Speed» di «Encumbrance» (da N a M piedi);
- il barbaro: «Fast Movement» +10 piedi, non in armatura pesante;
- il monaco: colonna «Fast Movement» di «Table: Monk»; la perde con armatura o scudo («Weapon and Armor Proficiency»).
Solo nomi e numeri. Deterministico: stesso ingresso, stessi byte.
"""
from __future__ import annotations

import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEST = ROOT / "sistemi" / "pf1e" / "dati" / "movimento.toml"
CACHE = Path.home() / ".cache" / "rumblingstone" / "srd" / "PSRD-Data-76ea47846041"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import estrai_prezzi_pf1e as P  # noqa: E402
import razze_arg_pf1e as A  # noqa: E402

CATEGORIE = {"Light armor": "leggera", "Medium armor": "media", "Heavy armor": "pesante"}
RAZZE = {"Dwarf": "dwarf", "Elf": "elf", "Gnome": "gnome", "Half-Elf": "half-elf", "Half-Orc": "half-orc",
         "Halfling": "halfling", "Human": "human"}


def _testo(corpo: "str | None") -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", corpo or "")).strip()


def razze(db: sqlite3.Connection) -> "tuple[dict[str, int], list[str]]":
    """({razza: piedi}, razze che non rallentano in armatura)."""
    out, non_rallenta = {}, []
    for sid, nome in db.execute("SELECT section_id, name FROM sections WHERE name LIKE '% Racial Traits' "
                                "AND type = 'section' ORDER BY section_id"):
        razza = RAZZE.get(nome.removesuffix(" Racial Traits"))
        if not razza:
            continue
        for fn, fc in db.execute("SELECT name, body FROM sections WHERE parent_id = ? "
                                 "AND name IN ('Normal Speed', 'Slow Speed', 'Slow and Steady')", (sid,)):
            m = re.search(r"base speed of (\d+) feet", _testo(fc))
            if m:
                out[razza] = int(m.group(1))
            if fn == "Slow and Steady":
                non_rallenta.append(razza)
    return out, sorted(non_rallenta)


def armature(db: sqlite3.Connection) -> "dict[str, dict]":
    out: dict[str, dict] = {}
    for tabella in P._tabelle_con_testa(db, "Armor and Shields"):
        testa = next((r for r in tabella if "Maximum Dex Bonus" in r), None)
        if not testa:
            continue
        ca_ix, des_ix = testa.index("Armor/Shield Bonus"), testa.index("Maximum Dex Bonus")
        categoria = None
        for r in tabella:
            if len(r) == 1:
                categoria = CATEGORIE.get(r[0])
                continue
            if categoria is None or len(r) < len(testa) or r == testa:
                continue
            ca, des = re.match(r"\+(\d+)", r[ca_ix]), re.match(r"\+(\d+)", r[des_ix])
            if ca and des:
                out[P.nome_di_tabella(r[0])] = {"ca": int(ca.group(1)), "des_max": int(des.group(1)),
                                                 "categoria": categoria}
    return out


def ridotta(db: sqlite3.Connection) -> "dict[int, int]":
    """Tabella «Base Speed»: ogni velocità base (anche in un intervallo «10 ft.–15 ft.») → quella ridotta."""
    (corpo,) = db.execute("SELECT body FROM sections WHERE name = 'Base Speed' AND type = 'table'").fetchone()
    out: dict[int, int] = {}
    for riga in re.findall(r"<tr[^>]*>(.*?)</tr>", corpo, re.S):
        c = P.celle(riga)
        if len(c) != 2 or not c[0].endswith("ft."):
            continue
        n = [int(x) for x in re.findall(r"(\d+) ft", c[0])]
        r = int(re.match(r"(\d+)", c[1]).group(1))
        for v in range(n[0], n[-1] + 1, 5):
            out[v] = r
    return out


def monaco(db: sqlite3.Connection) -> "list[int]":
    (corpo,) = db.execute("SELECT body FROM sections WHERE name = 'Table: Monk' AND type = 'table' "
                          "ORDER BY section_id LIMIT 1").fetchone()
    righe = [P.celle(r) for r in re.findall(r"<tr[^>]*>(.*?)</tr>", corpo, re.S)]
    testa = next(r for r in righe if "Fast Movement" in r)
    ix = testa.index("Fast Movement")
    return [int(re.match(r"\+(\d+)", r[ix]).group(1)) for r in righe if r != testa and len(r) == len(testa)]


def barbaro(db: sqlite3.Connection) -> int:
    (corpo,) = db.execute("SELECT body FROM sections WHERE name = 'Fast Movement' AND body LIKE '%barbarian%'").fetchone()
    return int(re.search(r"\+(\d+) feet", _testo(corpo)).group(1))


def testo(cartella: Path) -> str:
    db = sqlite3.connect(f"file:{cartella / 'book-cr.db'}?mode=ro", uri=True)
    r, non = razze(db)
    assert len(r) == 7, len(r)
    for x in A.razze_arg(cartella):                       # R-230: le razze dell'ARG con una velocità scritta
        if x["vel"] is not None:
            r[x["slug"]] = x["vel"]
            if x["non_rallenta"]:
                non.append(x["slug"])
    non = sorted(non)
    a = armature(db)
    rid = ridotta(db)
    mon = monaco(db)
    barb = barbaro(db)
    assert len(a) == 12 and len(mon) == 20, (len(a), len(mon))
    out = ["# sistemi/pf1e/dati/movimento.toml — la velocità a terra PF1e (R-223)",
           "#",
           "# GENERATO da plans/esperimenti/regole-pf1e-aonprd-2026-12-09/estrai_movimento_pf1e.py",
           "# dal PRD PF1e (PSRD-Data@76ea4784, book-cr.db, OGL; stesso testo di aonprd.com). Non si corregge a mano.",
           "# Velocità in piedi. Stessa forma di sistemi/dnd35/dati/movimento.toml.",
           "",
           "[movimento]",
           "# PRD, «Armor and Shields»: l'armatura media o pesante riduce la velocità (tabella «Base Speed»);",
           "# `non_rallenta`: «Slow and Steady» del nano e del duergar, e «Slow Speed» di una razza Media (merfolk, oread: «never modified by armor or encumbrance»). Le razze dopo le sette del Core sono quelle",
           "# dell'Advanced Race Guide (R-230).",
           f"non_rallenta = [{', '.join(chr(34) + x + chr(34) for x in non)}]",
           'rallentano = ["media", "pesante"]',
           "piedi_per_metro_e_mezzo = 5",
           "",
           "[movimento.razze]"]
    out += [f'"{k}" = {v}' for k, v in r.items()]
    out += ["", "[movimento.armature]"]
    out += [f'"{k}" = {{ ca = {v["ca"]}, des_max = {v["des_max"]}, categoria = "{v["categoria"]}" }}' for k, v in a.items()]
    out += ["", "[movimento.ridotta]"]
    out += [f'"{k}" = {v}' for k, v in sorted(rid.items())]
    out += ["", "[movimento.classi]",
            "# barbaro: «Fast Movement», non in armatura pesante; monaco: «Fast Movement» di «Table: Monk»,",
            "# solo senza armatura e senza scudo (PRD, «Weapon and Armor Proficiency»)",
            f'barbarian = {{ piu = {barb}, non_in = ["pesante"] }}',
            f"monk = {{ per_livello = [{', '.join(str(x) for x in mon)}], scudo_toglie = true }}"]
    return "\n".join(out) + "\n"


def main(argv: "list[str]") -> int:
    check = "--check" in argv
    resto = [a for a in argv if a != "--check"]
    cartella = Path(resto[0]) if resto else CACHE
    if not (cartella / "book-cr.db").is_file():
        print(f"estrai_movimento_pf1e: manca {cartella}/book-cr.db", file=sys.stderr)
        return 2
    nuovo = testo(cartella)
    if check:
        if not DEST.is_file() or DEST.read_text(encoding="utf-8") != nuovo:
            print(f"estrai_movimento_pf1e: {DEST.relative_to(ROOT)} non è aggiornato", file=sys.stderr)
            return 1
        return 0
    DEST.write_text(nuovo, encoding="utf-8")
    print(f"estrai_movimento_pf1e: scritto {DEST.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
