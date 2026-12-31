"""R-322 lotto 1: scudo senza specie, (For N) nel nome dell'arma, dado naturale su tutta la scala."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dmcore import creature_base as CB  # noqa: E402
from dmcore import danno as D  # noqa: E402


class TestLeggiConForzaNelNome(unittest.TestCase):
    def test_for_tra_parentesi_resta_nel_nome(self):
        a = D.leggi("Distanza arco corto composito (For +1) +9/+4 (1d6+1/×3)")
        self.assertEqual([(x.nome.strip(), x.dado, x.bonus) for x in a],
                         [("Distanza arco corto composito (For +1)", "1d6", 1)])

    def test_for_dopo_il_potenziamento(self):
        a = D.leggi("Distanza arco lungo composito +1 (For 12) +14/+9 (1d8+2/×3)")
        self.assertEqual([(x.dado, x.bonus) for x in a], [("1d8", 2)])
        self.assertIn("arco lungo composito", a[0].nome)


class TestScudoSenzaSpecie(unittest.TestCase):
    def test_la_voce_della_ca_dice_quale_scudo(self):
        self.assertEqual(D.scudo_generico("scudo", "(+3 scudo pesante +1)")["nome"], "Shield, heavy")
        self.assertEqual(D.scudo_generico("scudo", "(+1 scudo leggero)")["nome"], "Shield, light")
        self.assertEqual(D.scudo_generico("spuntone dello scudo", "(+2 scudo pesante chiodato)")["nome"],
                         "Spiked shield, heavy")

    def test_le_punte_dette_solo_dalla_ca(self):
        self.assertEqual(D.scudo_generico("scudo", "(+2 scudo pesante chiodato)")["nome"], "Spiked shield, heavy")

    def test_senza_voce_o_senza_peso_resta_non_verificabile(self):
        self.assertIsNone(D.scudo_generico("scudo", "(+7 mezza piastra)"))
        self.assertIsNone(D.scudo_generico("scudo", "(+2 scudo)"))
        self.assertIsNone(D.scudo_generico("morning star", "(+2 scudo pesante)"))


class TestDadoNaturale(unittest.TestCase):
    def test_passi_tra_le_taglie(self):
        self.assertEqual(CB.passi_tra("Large", "Medium"), -1)
        self.assertEqual(CB.passi_tra("Medium", "Huge"), 2)
        self.assertIsNone(CB.passi_tra("Large", "Enorme"))

    def test_catena_in_su_e_in_giu(self):
        self.assertEqual(D.dado_naturale_per_taglia("2d6", -1), "1d8")
        self.assertEqual(D.dado_naturale_per_taglia("1d6", 2), "2d6")
        self.assertIsNone(D.dado_naturale_per_taglia("1d10", 1))      # fuori catena
        self.assertIsNone(D.dado_naturale_per_taglia("1d2", -2))      # oltre il bordo


class TestFonteConVolumeRomano(unittest.TestCase):
    def test_monster_manual_ii_dichiara_la_base(self):
        trovata = CB.dichiarata("Monster Manual II, Myconid Guard (OGL, non SRD)")
        self.assertEqual(trovata[0], "myconid guard")


if __name__ == "__main__":
    unittest.main()
