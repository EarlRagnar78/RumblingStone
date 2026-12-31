"""leggi_stato.py: una sezione di campaign/state.md, sola lettura."""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
import leggi_stato  # noqa: E402

STATO = """# Stato
## §0 Cruscotto
riga zero
### sotto
dentro zero
## 1. Party
riga uno
## 10. Dieci
riga dieci
"""


class TestSulFileVero(unittest.TestCase):
    def test_le_sezioni_da_zero_a_otto_si_leggono(self):
        testo = (SCRIPTS.parent / leggi_stato.STATO_REL).read_text(encoding="utf-8")
        for n in range(9):
            with self.subTest(sezione=n):
                corpo = leggi_stato.sezione(testo, n)
                self.assertIsNotNone(corpo)
                self.assertRegex(corpo.splitlines()[0], rf"^## (§{n} |{n}\. )")


class TestLeggiStato(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        (self.repo / "campaign").mkdir()
        (self.repo / "campaign" / "state.md").write_text(STATO, encoding="utf-8")

    def lancia(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = leggi_stato.main([*argv, "--repo-root", str(self.repo)])
        return rc, out.getvalue(), err.getvalue()

    def test_default_e_la_sezione_zero_con_le_sottosezioni(self):
        rc, out, _ = self.lancia()
        self.assertEqual(rc, 0)
        self.assertEqual(out, "## §0 Cruscotto\nriga zero\n### sotto\ndentro zero\n")

    def test_sezione_uno_non_prende_la_dieci(self):
        rc, out, _ = self.lancia("--sezione", "1")
        self.assertEqual((rc, out), (0, "## 1. Party\nriga uno\n"))

    def test_elenco(self):
        rc, out, _ = self.lancia("--elenco")
        self.assertEqual(rc, 0)
        self.assertEqual(out.splitlines(), ["§0 Cruscotto", "1. Party", "10. Dieci"])

    def test_sezione_inesistente(self):
        rc, out, err = self.lancia("--sezione", "7")
        self.assertEqual((rc, out), (1, ""))
        self.assertIn("§7", err)

    def test_file_assente(self):
        (self.repo / "campaign" / "state.md").unlink()
        rc, _, err = self.lancia()
        self.assertEqual(rc, 1)
        self.assertIn("state.md", err)


if __name__ == "__main__":
    unittest.main()
