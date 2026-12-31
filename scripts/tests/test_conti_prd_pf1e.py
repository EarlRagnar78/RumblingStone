"""R-397: i conti di trappole, haunt e domini del PF1e tornano col PRD, libro per libro.

L'audit del 20/12 ne attendeva 47 trappole più 1 haunt («infestazione»), e 99 fra domini e sottodomini del
chierico. La differenza si dichiara qui sotto: le trappole del ranger sono capacità di classe e non
trappole (ULTIMATE MAGIC, 10), la Bear Trap sta in due libri (un record con `anche_in`), i domini
del druido sono 13 e il Bestiary 4 ha un dominio e due sottodomini che il PRD non etichetta.
"""
from __future__ import annotations

import collections
import glob
import os
import sqlite3
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TRAPPOLE = {"apg": 1, "b1": 3, "cr": 33, "mc": 7, "tech": 2, "ue": 2}   # 48 righe, 47 nomi
HAUNT = {"gmg": 1}
DOMINI = {("cr", "dominio"): 33, ("apg", "sottodominio"): 66, ("um", "dominio del druido"): 13,
          ("b4", "dominio"): 1, ("b4", "sottodominio"): 2}


def _toml(nome):
    with open(ROOT / "sistemi" / "pf1e" / "dati" / f"{nome}.toml", "rb") as f:
        return tomllib.load(f)


def _per_libro(voci):
    c = collections.Counter()
    for v in voci:
        c.update([v["libro"], *v.get("anche_in", [])])
    return dict(c)


def _prd():
    p = os.environ.get("RS_PRD_CACHE")
    if not p:
        trovate = sorted(glob.glob(str(Path.home() / ".cache/rumblingstone/srd/PSRD-Data-*")))
        p = trovate[-1] if trovate else None
    return p


class Conti(unittest.TestCase):
    def test_trappole_libro_per_libro(self):
        t = _toml("trappole")["trappole"]
        self.assertEqual(len(t), 47)
        self.assertEqual(_per_libro(t), TRAPPOLE)

    def test_haunt(self):
        d = _toml("trappole")
        self.assertNotIn("infestazioni", d)
        i = d["haunt"]
        self.assertEqual(_per_libro(i), HAUNT)
        self.assertEqual(i[0]["tipo"], "haunt")
        self.assertEqual((i[0]["nome"], i[0]["cr"], i[0]["pf"]), ("Bleeding Walls", "5", 10))

    def test_le_trappole_del_ranger_non_sono_trappole_e_non_si_perdono(self):
        d = _toml("trappole")
        self.assertEqual(len(d["trappole_del_ranger"]), 10)
        self.assertFalse({x["nome"] for x in d["trappole_del_ranger"]} & {x["nome"] for x in d["trappole"]})

    def test_domini_libro_per_libro(self):
        d = _toml("domini")["domini"]
        self.assertEqual(dict(collections.Counter((x["libro"], x["tipo"]) for x in d)), DOMINI)
        v = next(x for x in d if x["nome"] == "Stars")
        self.assertEqual((v["dominio_associato"], v["sostituisce_potere"]), ("Void", "part the veil"))
        self.assertEqual(sorted(v["incantesimi"]), ["2", "7", "9"])

    def test_gli_attesi_sono_quelli_del_prd(self):
        """Ricontati sul PRD con interrogazioni proprie, non con l'estrattore."""
        prd = _prd()
        if not prd:
            self.skipTest("cache del PRD assente (RS_PRD_CACHE o ~/.cache/rumblingstone/srd)")
        trappole, haunt, domini = {}, {}, collections.Counter()
        for f in sorted(glob.glob(f"{prd}/book-*.db")):
            libro = Path(f).stem.removeprefix("book-")
            c = sqlite3.connect(f)
            n = c.execute("select count(*) from trap_details join sections using(section_id) "
                          "where coalesce(subtype,'') != 'ranger_trap'").fetchone()[0]
            if n:
                trappole[libro] = n
            if n := c.execute("select count(*) from sections where type='haunt'").fetchone()[0]:
                haunt[libro] = n
            # ogni sezione che dà incantesimi di dominio, più i domini etichettati
            for nome, sub in c.execute(
                    "select name, subtype from sections where subtype in ('cleric_domain','cleric_subdomain','druid_domain') "
                    "union select p.name, p.subtype from sections s join sections p on p.section_id=s.parent_id "
                    "where s.name in ('Domain Spells','Replacement Domain Spells')"):
                tipo = ("dominio del druido" if sub == "druid_domain" else
                        "sottodominio" if sub == "cleric_subdomain" or "Subdomain" in nome else "dominio")
                domini[(libro, tipo)] += 1
            c.close()
        self.assertEqual((trappole, haunt, dict(domini)), (TRAPPOLE, HAUNT, DOMINI))


if __name__ == "__main__":
    unittest.main()
