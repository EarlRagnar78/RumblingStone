"""Le razze giocabili dell'Advanced Race Guide PF1e oltre al Core, dal PRD (PSRD-Data book-arg.db) (R-230).

Usato da estrai_mdl_pf1e.py, estrai_movimento_pf1e.py e estrai_linguaggi_pf1e.py. Per razza: nome, tipo di
creatura e velocità a terra («base speed of N feet»), e i linguaggi con cui comincia («begin play speaking»).
Le sette razze del Core (anche presenti nell'ARG) e le razze senza tipo nel testo sono escluse. Un linguaggio
«either A or B» o «one elemental language» non è automatico: resta fuori dall'elenco.
"""
from __future__ import annotations

import re
import sqlite3
from pathlib import Path

CORE = {"Dwarf", "Elf", "Gnome", "Half-Elf", "Half-Orc", "Halfling", "Human"}
_TIPI = r"(monstrous humanoid|humanoid|outsider|aberration|fey|undead|magical beast|plant|construct|dragon|giant|animal|ooze|vermin)"


def _testo(corpo: "str | None") -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", corpo or "")).strip()


def _linguaggi(testo: str) -> "list[str] | None":
    """Quelli automatici di «begin play speaking X, Y, and Z», o None se la frase non c'è o ha una scelta."""
    m = re.search(r"begin play speaking (?:only )?([^.]+)\.", testo)
    if not m or re.search(r"either|one elemental|primary language|\bor\b", m.group(1)):
        return None
    return [x.strip() for x in re.split(r",\s*(?:and\s+)?|\s+and\s+", m.group(1)) if x.strip()]


def razze_arg(cartella: Path) -> "list[dict]":
    db = sqlite3.connect(f"file:{cartella / 'book-arg.db'}?mode=ro", uri=True)
    out = []
    for sid, nome in db.execute("SELECT section_id, name FROM sections WHERE name LIKE '% Racial Traits' AND "
                                "parent_id IN (SELECT section_id FROM sections WHERE type = 'race') "
                                "AND name NOT LIKE 'Alternate%' ORDER BY section_id"):
        razza = nome.removesuffix(" Racial Traits")
        if razza in CORE:
            continue
        figli = db.execute("SELECT name, body FROM sections WHERE parent_id = ?", (sid,)).fetchall()
        tipo = None
        for k, b in figli:
            x = _testo(b)
            m = re.search(rf"\b(?:are|is) (?:a |an )?{_TIPI}s?(?: with the [\w ]+? subtype)?", x)
            if m and ("subtype" in x or k == "Native Outsider" or re.match(_TIPI, k.lower())):
                tipo = m.group(1)
                break
        vel, ferma = None, False
        for k, b in figli:                 # «Normal Speed», «Slow Speed», «Fast», «Slow and Steady»
            x = _testo(b)
            m = re.search(r"base speed of (\d+) feet", x)
            if m:
                vel, ferma = int(m.group(1)), "never modified by armor" in x
                # «Slow Speed» (ARG, «Base Speed Quality»): se la razza è Media, armatura e carico non la toccano
                if k == "Slow Speed" and any(kk == "Medium" for kk, _ in figli):
                    ferma = True
                break
        lingue = next((_linguaggi(_testo(b)) for k, b in figli if k == "Languages"), None)
        if tipo is None:
            continue
        out.append({"nome": razza, "slug": razza.lower(), "tipo": tipo, "vel": vel, "non_rallenta": ferma,
                    "linguaggi": lingue})
    return out
