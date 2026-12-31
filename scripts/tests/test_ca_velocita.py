"""R-220: la velocità con più righe della CA e l'allineamento fra due virgole (ADR-0126, residui)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import verifica_talenti as VT  # noqa: E402
from test_velocita import giudica  # noqa: E402


class TestPiuRigheDellaCA(unittest.TestCase):
    def test_la_stessa_armatura_ripetuta_vale_una(self):
        ripetuta = "\n**CA** 21 (+8 full plate, +1 Des)\n"
        self.assertEqual(giudica("6 m", ca="+8 full plate, +1 Des", coda=ripetuta), ([], []))
        self.assertEqual(giudica("9 m", ca="+8 full plate, +1 Des", coda=ripetuta)[0], [("numero.velocita", 20, 30)])

    def test_armature_diverse_restano_un_dubbio(self):
        altra = "\n**CA** 17 (+4 giaco di maglia, +1 Des)\n"
        v, n = giudica("6 m", ca="+8 full plate, +1 Des", coda=altra)
        self.assertEqual(v, [])
        self.assertIn("armatura diversa", n[0])


class TestStivaliDelBalzo(unittest.TestCase):
    """SRD 3.5, Boots of Striding and Springing: +10 piedi alla velocità base; l'armatura riduce la nuova."""

    def test_con_la_corazza_completa_si_arriva_a_30_piedi(self):
        coda = "\nEquipaggiamento: stivali della falcata e del balzo\n"
        self.assertEqual(giudica("9 m", ca="+8 full plate, +1 Des", coda=coda), ([], []))
        self.assertEqual(giudica("12 m", ca="+8 full plate, +1 Des", coda=coda)[0], [("numero.velocita", 30, 40)])

    def test_senza_armatura_sale_di_dieci(self):
        coda = "\nEquipaggiamento: boots of striding and springing\n"
        self.assertEqual(giudica("12 m", coda=coda), ([], []))
        self.assertEqual(giudica("9 m", coda=coda)[0], [("numero.velocita", 40, 30)])


class TestAllineamento(unittest.TestCase):
    def test_in_coda_e_fra_due_virgole(self):
        self.assertEqual(VT.sigla_allineamento("Medium humanoid, NE"), "NE")
        self.assertEqual(VT.sigla_allineamento("Medium humanoid (elf), NE, Ladro 5 / Assassino 4"), "NE")
        self.assertEqual(VT.sigla_allineamento("Medium humanoid, CB"), "CG")

    def test_un_numero_dopo_la_virgola_non_e_un_allineamento(self):
        self.assertIsNone(VT.sigla_allineamento("Medium humanoid, N, 3"))
        self.assertIsNone(VT.sigla_allineamento(None))


if __name__ == "__main__":
    unittest.main()
