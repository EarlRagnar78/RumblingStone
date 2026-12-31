"""R-292 lotto 5: le creature base PF1e vengono da tutti i libri del PRD con `creature_details`."""
from __future__ import annotations

import importlib.util
import os
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATI = ROOT / "sistemi" / "pf1e" / "dati" / "creature_base.toml"
ESTRATTORE = ROOT / "plans" / "esperimenti" / "regole-senza-omissioni-2026-11-12" / "estrai_creature_base.py"


def _creature():
    with open(DATI, "rb") as f:
        return tomllib.load(f)["creature_base"]


class CreatureBasePf1e(unittest.TestCase):
    def test_conti(self):
        c = _creature()
        self.assertEqual(len(c), 1220)
        fonti = {v["fonte"] for v in c.values()}
        self.assertTrue({"book-b1.db", "book-ma.db", "book-mc.db", "book-um.db"} <= fonti)

    def test_le_varianti_mitiche_hanno_i_numeri(self):
        c = _creature()
        mitiche = [k for k in c if k.endswith(", mythic")]
        self.assertGreaterEqual(len(mitiche), 40)
        a = c["aboleth, mythic"]
        self.assertEqual((a["tipo"], a["fonte"]), ("aberration", "book-ma.db"))
        self.assertIn("dv", a)

    def test_i_punteggi_scritti_in_un_solo_campo(self):
        c = _creature()
        self.assertEqual((c["red dragon, young, mythic"]["car"]["sag"], c["red dragon, young, mythic"]["car"]["car"]), (13, 14))
        self.assertEqual((c["owl, giant"]["car"]["sag"], c["owl, giant"]["car"]["car"]), (17, 9))

    def test_le_creature_dei_bestiary_non_cambiano(self):
        c = _creature()
        self.assertEqual((c["aboleth"]["dv"], c["aboleth"]["gs"], c["aboleth"]["naturale"]), (8, 7, 11))

    def test_il_toml_e_quello_che_l_estrattore_produce(self):
        prd = os.environ.get("RS_PRD_CACHE")
        if not prd:
            self.skipTest("cache del PRD non impostata (RS_PRD_CACHE)")
        spec = importlib.util.spec_from_file_location("estrai_creature_base", ESTRATTORE)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        prodotto = m.creature_prd(Path(prd))
        self.assertEqual(len(prodotto), 1220)
        self.assertEqual(prodotto, _creature(), "il toml su disco non è quello che l'estrattore produce")


if __name__ == "__main__":
    unittest.main()
