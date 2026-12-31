"""Due difetti di tabella nei booklet (R-345): barre nel riquadro, testata sola."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from export_booklet_typst import md_to_typ  # noqa: E402

TEMA = Path(__file__).resolve().parents[1] / "typst" / "tema-rumblingstone.typ"


class TestTabellaNellaCitazione(unittest.TestCase):
    def test_diventa_una_tabella_dentro_il_riquadro(self):
        out = md_to_typ("> | A | B |\n> |---|---|\n> | uno | due |\n")
        self.assertIn("#nota[", out)
        self.assertIn("#tabella(2, larga: false", out)
        self.assertNotIn("| A |", out)

    def test_il_testo_attorno_resta_nel_riquadro(self):
        out = md_to_typ("> Prima.\n>\n> | A |\n> |---|\n> | uno |\n>\n> Dopo.\n")
        # «Prima.» presenta la tabella: viaggia con lei, sempre dentro il riquadro
        self.assertIn("presenta: [Prima.]", out)
        self.assertLess(out.index("#nota["), out.index("Prima"))
        self.assertLess(out.index("Prima"), out.index("[uno]"))
        self.assertLess(out.index("[uno]"), out.index("Dopo"))

    def test_una_citazione_senza_tabella_non_cambia(self):
        self.assertEqual(md_to_typ("> Una riga\n> e un'altra."),
                         "#nota[Una riga e un'altra.]")


class TestTestataDellaTabella(unittest.TestCase):
    def test_la_prima_riga_e_una_testata_ripetuta(self):
        self.assertIn("table.header(repeat: true, ..celle.pos().slice(0, n))",
                      TEMA.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
