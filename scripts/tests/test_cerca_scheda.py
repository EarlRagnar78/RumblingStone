"""cerca_scheda.py: cerca e stampa schede di Bestiario/, sola lettura."""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
import cerca_scheda  # noqa: E402


class TestCercaScheda(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name) / "repo"
        for rel in ("mostri/orco-cr3.md", "png/Città_Vecchia/scheda.md",
                    "villain/Azarr_Kul/statblock-cr15.md", "pregen-pcgen/orco.md",
                    "mostri/orco.txt"):
            p = self.repo / "Bestiario" / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(f"# {rel}\n", encoding="utf-8")
        self.fuori = Path(tmp.name) / "segreto.md"
        self.fuori.write_text("segreto\n", encoding="utf-8")
        (self.repo / "Bestiario" / "mostri" / "orco-link.md").symlink_to(self.fuori)

    def lancia(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = cerca_scheda.main([*argv, "--repo-root", str(self.repo)])
        return rc, out.getvalue(), err.getvalue()

    def test_cerca_senza_accenti_ne_maiuscole_in_tutte_le_parole(self):
        rc, out, _ = self.lancia("--cerca", "CITTA vecchia")
        self.assertEqual((rc, out), (0, "Bestiario/png/Città_Vecchia/scheda.md\n"))

    def test_cerca_solo_nelle_tre_cartelle_e_salta_i_link_fuori(self):
        rc, out, _ = self.lancia("--cerca", "orco")
        self.assertEqual((rc, out), (0, "Bestiario/mostri/orco-cr3.md\n"))

    def test_cerca_senza_esiti(self):
        rc, out, err = self.lancia("--cerca", "drago")
        self.assertEqual((rc, out), (0, ""))
        self.assertIn("nessuna scheda", err)

    def test_cerca_vuota(self):
        self.assertEqual(self.lancia("--cerca", "  ")[0], 2)

    def test_file(self):
        rc, out, _ = self.lancia("--file", "Bestiario/mostri/orco-cr3.md")
        self.assertEqual((rc, out), (0, "# mostri/orco-cr3.md\n"))

    def test_file_rifiuta_cio_che_esce_da_bestiario(self):
        for percorso in ("../segreto.md", "Bestiario/../../segreto.md", str(self.fuori),
                         "Bestiario/mostri/orco-link.md", "Bestiario/mostri/orco.txt"):
            with self.subTest(percorso=percorso):
                rc, out, _ = self.lancia("--file", percorso)
                self.assertEqual((rc, out), (2, ""))

    def test_file_assente(self):
        self.assertEqual(self.lancia("--file", "Bestiario/mostri/no.md")[0], 1)


if __name__ == "__main__":
    unittest.main()
