"""R-233: le armi PF1e dei libri hanno anche il nome italiano di Golarion Insider, dove l'abbinamento per firma è univoco."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from dmcore import danno as D  # noqa: E402
from dmcore import sistemi as S  # noqa: E402


class TestNomiItaliani(unittest.TestCase):
    def setUp(self):
        self.d = S.dati("pf1e", "creature.armi")
        self.nomi = self.d["nome_it"]

    def test_ogni_nome_italiano_ha_la_sua_arma_e_la_fonte(self):
        inglesi = {a["nome"] for a in self.d["armi_manuali"]}
        self.assertEqual(len(self.nomi), 80)
        self.assertTrue(all(x["en"] in inglesi and x["it"] and x["fonte"].startswith("Golarion Insider") for x in self.nomi))
        self.assertEqual(len({x["en"] for x in self.nomi}), len(self.nomi))
        self.assertEqual(len({x["it"].lower() for x in self.nomi}), len(self.nomi))

    def test_nessun_nome_italiano_urta_un_altro_nome(self):
        core = {n.lower() for a in S.dati("dnd35", "creature.armi")["armi"] for n in a["nomi"]}
        inglesi = {a["nome"].lower() for a in self.d["armi_manuali"]}
        self.assertFalse({x["it"].lower() for x in self.nomi} & core)
        # un nome italiano uguale a un nome inglese è lo stesso nome della stessa arma (katana, shotel…)
        self.assertEqual([x for x in self.nomi if x["it"].lower() in inglesi and x["it"].lower() != x["en"]], [])

    def test_il_nome_italiano_trova_la_stessa_arma_dell_inglese(self):
        for it, en in (("Gladio", "gladius"), ("Tirapugni", "brass knuckles"), ("Propulsore", "atlatl")):
            a = D.arma_di(it, "pf1e")
            self.assertIsNotNone(a, it)
            self.assertIs(a, D.arma_di(en, "pf1e"))

    def test_il_3_5_non_cambia(self):
        self.assertIsNone(D.arma_di("Nodachi", "dnd35"))


if __name__ == "__main__":
    unittest.main()
