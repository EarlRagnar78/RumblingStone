"""R-292 lotto 2: i modelli dell'SRD 3.5 come numeri, con i conti degli esempi dell'SRD."""
from __future__ import annotations

import sys
import tomllib
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from dmcore import modelli_35 as M  # noqa: E402

DATI = ROOT / "sistemi" / "dnd35" / "dati" / "modelli.toml"
NOMI = {"celestial", "fiendish", "half_celestial", "half_fiend", "half_dragon", "ghost", "lich",
        "lycanthrope", "skeleton", "vampire", "zombie"}


class Dati(unittest.TestCase):
    def test_undici_modelli_con_fonte_e_senza_descrizioni(self):
        d = tomllib.loads(DATI.read_text(encoding="utf-8"))["modelli"]
        self.assertEqual(set(d), NOMI)
        for nome, m in d.items():
            self.assertTrue(m["fonte"].startswith("SRD 3.5"), nome)
            self.assertNotIn("desc", m)

    def test_capacita_dichiarata(self):
        from dmcore import sistemi as S
        self.assertNotEqual(S.capacita("dnd35", "regole.modelli").modo, "mancante")


class Conti(unittest.TestCase):
    # Esempi dell'SRD 3.5 (voci dei modelli, tabelle dei campioni): Human Warrior Skeleton 1 DV GS 1/3,
    # Troll Skeleton 6 DV GS 3, Human Commoner Zombie 2 DV GS 1/2, Ogre Zombie 8 DV GS 3.
    def test_gs_scheletro_e_zombi_dai_dv(self):
        self.assertEqual(M.gs_con_modello("skeleton", 1, 1), Fraction(1, 3))
        self.assertEqual(M.gs_con_modello("skeleton", 5, 6), Fraction(3))
        self.assertEqual(M.gs_con_modello("zombie", 1, 2), Fraction(1, 2))
        self.assertEqual(M.gs_con_modello("zombie", 6, 8), Fraction(3))

    def test_gs_dei_modelli_a_somma(self):
        self.assertEqual(M.gs_con_modello("ghost", 3, 5), Fraction(5))
        self.assertEqual(M.gs_con_modello("vampire", "4", 8), Fraction(6))
        self.assertEqual(M.gs_con_modello("lich", 10, 10), Fraction(12))
        self.assertEqual(M.gs_con_modello("half_dragon", 1, 2), Fraction(3))   # minimo 3
        self.assertEqual(M.gs_con_modello("half_dragon", 4, 5), Fraction(6))

    def test_gs_per_fasce_di_dv(self):
        self.assertEqual(M.gs_con_modello("celestial", 2, 3), Fraction(2))
        self.assertEqual(M.gs_con_modello("celestial", 2, 4), Fraction(3))
        self.assertEqual(M.gs_con_modello("fiendish", 6, 8), Fraction(8))
        self.assertEqual(M.gs_con_modello("half_celestial", 2, 6), Fraction(4))
        self.assertEqual(M.gs_con_modello("half_fiend", 2, 4), Fraction(3))
        self.assertEqual(M.gs_con_modello("half_fiend", 2, 5), Fraction(4))

    def test_licantropo_dai_dv_dell_animale(self):
        self.assertEqual(M.gs_licantropo(1, 2), Fraction(3))
        self.assertEqual(M.gs_licantropo(1, 4), Fraction(4))
        self.assertEqual(M.gs_licantropo(5, 21), Fraction(11))

    def test_armatura_naturale(self):
        self.assertEqual(M.naturale_con_modello("skeleton", 0, "Medium"), 2)
        self.assertEqual(M.naturale_con_modello("skeleton", 5, "Large"), 2)  # sostituisce, non somma
        self.assertEqual(M.naturale_con_modello("zombie", 0, "Large"), 3)
        self.assertEqual(M.naturale_con_modello("zombie", 2, "Huge"), 6)
        self.assertEqual(M.naturale_con_modello("vampire", 2), 8)
        self.assertEqual(M.naturale_con_modello("lich", 3), 5)
        self.assertEqual(M.naturale_con_modello("lich", 8), 8)
        self.assertEqual(M.naturale_con_modello("half_dragon", 1), 5)

    def test_caratteristiche(self):
        base = {"For": 10, "Des": 10, "Cos": 10, "Int": 10, "Sag": 10, "Car": 10}
        v = M.caratteristiche_con_modello("vampire", base)
        self.assertEqual((v["For"], v["Des"], v["Int"], v["Sag"], v["Car"], v["Cos"]), (16, 14, 12, 12, 14, None))
        z = M.caratteristiche_con_modello("zombie", {**base, "Sag": 14, "Car": 12})
        self.assertEqual((z["For"], z["Des"], z["Sag"], z["Car"], z["Int"], z["Cos"]), (12, 8, 10, 1, None, None))

    def test_oltre_i_dv_ammessi(self):
        with self.assertRaises(ValueError):
            M.gs_con_modello("skeleton", 12, 21)


if __name__ == "__main__":
    unittest.main()
