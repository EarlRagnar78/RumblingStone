"""R-254: la capacità di carico PF1e (`carico.toml`, `dmcore/carico.py`), dal PRD (Core Rulebook)."""
from __future__ import annotations

import subprocess
import sys
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from dmcore import carico as C  # noqa: E402

CACHE = Path.home() / ".cache" / "rumblingstone" / "srd" / "PSRD-Data-76ea47846041" / "book-cr.db"
ESTRATTORE = ROOT / "plans" / "esperimenti" / "regole-pf1e-aonprd-2026-12-09" / "estrai_carico_pf1e.py"


class TestLimiti(unittest.TestCase):
    def test_righe_della_tabella_del_prd(self):
        # «Table: Carrying Capacity»: Forza 10 = 33 / 34-66 / 67-100; 18 = 100 / 101-200 / 201-300; 29 = 466 / 467-933 / 934-1.400
        self.assertEqual(C.limiti(10), {"leggero": 33, "medio": 66, "pesante": 100})
        self.assertEqual(C.limiti(18), {"leggero": 100, "medio": 200, "pesante": 300})
        self.assertEqual(C.limiti(29), {"leggero": 466, "medio": 933, "pesante": 1400})
        self.assertEqual(C.limiti(1), {"leggero": 3, "medio": 6, "pesante": 10})

    def test_oltre_29_si_moltiplica_per_4_ogni_10(self):
        # Forza 34 = riga 24 ×4; Forza 44 = riga 24 ×16
        self.assertEqual(C.limiti(34), {"leggero": 932, "medio": 1864, "pesante": 2800})
        self.assertEqual(C.limiti(44)["pesante"], 700 * 16)

    def test_taglia_e_quadrupedi(self):
        self.assertEqual(C.limiti(10, "Large")["pesante"], 200)
        self.assertEqual(C.limiti(10, "Small")["pesante"], 75)
        self.assertEqual(C.limiti(10, "Fine")["pesante"], Fraction(100, 8))
        self.assertEqual(C.limiti(10, "Medium", True)["pesante"], 150)       # quadrupede Medio ×1-1/2
        self.assertEqual(C.limiti(10, "Large", True)["pesante"], 300)
        self.assertEqual(C.limiti(10, "Colossal", True)["pesante"], 2400)

    def test_forza_o_taglia_impossibili(self):
        with self.assertRaises(ValueError):
            C.limiti(0)
        with self.assertRaises(ValueError):
            C.limiti(10, "Enorme")

    def test_il_3_5_non_cambia(self):
        self.assertIsNone(C.limiti(10, sistema="dnd35"))
        self.assertIsNone(C.categoria(50, 10, sistema="dnd35"))


class TestCategoriaEdEffetti(unittest.TestCase):
    def test_categoria_sulle_soglie(self):
        self.assertEqual([C.categoria(p, 10) for p in (33, 34, 66, 67, 100, 101)],
                         ["leggero", "medio", "medio", "pesante", "pesante", "sovraccarico"])

    def test_effetti_del_carico(self):
        # «Table: Encumbrance Effects»; velocità dalla tabella «Base Speed» (30 → 20, 20 → 15)
        self.assertEqual(C.effetti("medio", 30), {"des_max": 3, "prova": -3, "corsa": 4, "velocita": 20})
        self.assertEqual(C.effetti("pesante", 20), {"des_max": 1, "prova": -6, "corsa": 3, "velocita": 15})
        self.assertIsNone(C.effetti("leggero", 30))

    def test_sollevare_e_trascinare(self):
        self.assertEqual(C.sollevare(10), {"sopra_la_testa": 100, "da_terra": 200, "trascinare": 500})


@unittest.skipUnless(CACHE.is_file(), "serve la cache del PRD (book-cr.db)")
class TestContoIlPRD(unittest.TestCase):
    def test_il_file_e_quello_che_scrive_l_estrattore(self):
        r = subprocess.run([sys.executable, "-I", str(ESTRATTORE), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
