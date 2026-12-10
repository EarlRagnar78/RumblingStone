"""R-215: il danno delle armi del Core lo giudica anche per il PF1e (Addestramento nelle armi del Guerriero)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dmcore import danno as D  # noqa: E402

TALENTI_GIARDINO = "Arma Specializzata (tridente) · addestramento nelle armi (lance) +1"


class TestDannoPF1e(unittest.TestCase):
    def giudica(self, riga, mod_for, talenti="", scudo=False):
        return D.giudica(riga, mod_for, "Umano guerriero 10", talenti, scudo, "", "pf1e")

    def test_tridente_con_addestramento(self):
        # For +5, +1 potenziamento, +2 Arma Specializzata, +1 addestramento = +9
        scarti, _ = self.giudica("Tridente +1 +19/+14 (1d8+9)", 5, TALENTI_GIARDINO)
        self.assertEqual(scarti, [])

    def test_senza_addestramento_nove_e_troppo(self):
        scarti, _ = self.giudica("Tridente +1 +19/+14 (1d8+9)", 5, "Arma Specializzata (tridente)")
        self.assertEqual([s["campo"] for s in scarti], ["danno.bonus"])

    def test_pugno_senza_forza(self):
        scarti, _ = self.giudica("Mischia pugno +1 (1d3 non letale)", 1)
        self.assertEqual([s["campo"] for s in scarti], ["danno.bonus"])
        self.assertEqual(self.giudica("Mischia pugno +1 (1d3+1 non letale)", 1)[0], [])

    def test_lancia_lunga_critico_x3(self):
        scarti, _ = self.giudica("Mischia lancia lunga +5 (1d8+3)", 2, "Arma Focalizzata (lancia lunga)", scudo=True)
        self.assertEqual([s["campo"] for s in scarti], ["danno.critico"])
        self.assertEqual(self.giudica("Mischia lancia lunga +5 (1d8+3/×3)", 2, "", scudo=True)[0], [])

    def test_il_3_5_non_cambia(self):
        scarti, _ = D.giudica("Tridente +1 +19/+14 (1d8+9)", 5, "", "Arma Specializzata (tridente) · addestramento nelle armi (lance) +1",
                              False, "", "dnd35")
        self.assertEqual([s["campo"] for s in scarti], ["danno.bonus"])


if __name__ == "__main__":
    unittest.main()
