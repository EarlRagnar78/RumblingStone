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


class TestArmiDeiManuali(unittest.TestCase):
    """R-217: le armi di `armi_manuali.toml` col nome inglese del PRD: dado e critico si giudicano."""

    def giudica(self, riga, mod_for=3):
        return D.giudica(riga, mod_for, "Umano guerriero 10", "", False, "", "pf1e")

    def test_katana_giusta_e_sbagliata(self):
        # PRD, Ultimate Combat: katana 1d8 (Media), 18-20/x2, a una mano: For +3 più +1
        self.assertEqual(self.giudica("Katana +1 +10/+5 (1d8+4/18-20)"), ([], []))
        self.assertEqual([s["campo"] for s in self.giudica("Katana +1 +10/+5 (1d10+4/19-20)")[0]],
                         ["danno.dado", "danno.critico"])

    def test_il_dado_special_non_si_giudica(self):
        scarti, nv = self.giudica("Stun baton +10 (1d6+3)")
        self.assertEqual(scarti, [])
        self.assertIn("arma che la tabella non ha", nv[0]["nota"])

    def test_un_arma_a_distanza_senza_regola_non_giudica_la_forza(self):
        # pistola laser (Technology Guide): il PRD non dice come vale la Forza, e non si giudica
        scarti, nv = self.giudica("Laser pistol +5 (1d8+9/x2)")
        self.assertEqual(scarti, [])
        self.assertIn("la Forza nel danno non si giudica", nv[0]["nota"])

    def test_forza_a_distanza_dei_libri(self):
        """R-250: da lancio la Forza vale per intero; balestre e armi da fuoco non ne hanno (`forza_distanza.toml`)."""
        # amentum (Ultimate Combat), 1d6 Media, x2: da lancio, For +3
        self.assertEqual(self.giudica("Amentum +5 (1d6+3)")[0], [])
        self.assertEqual([s["campo"] for s in self.giudica("Amentum +5 (1d6)")[0]], ["danno.bonus"])
        # moschetto (Early Firearms), 1d12, x4: nessuna Forza
        self.assertEqual(self.giudica("Musket +5 (1d12/x4)")[0], [])
        self.assertEqual([s["campo"] for s in self.giudica("Musket +5 (1d12+3/x4)")[0]], ["danno.bonus"])
        # balestra doppia (Advanced Player's Guide): nessuna Forza
        self.assertEqual([s["campo"] for s in self.giudica("Double crossbow +5 (1d8+3/19-20)")[0]], ["danno.bonus"])

    def test_il_core_vince(self):
        # «light hammer» sta nei libri e nel Core: stesso dado, stesso critico
        self.assertEqual(self.giudica("Light hammer +5 (1d4+3)")[0], [])


if __name__ == "__main__":
    unittest.main()
