"""misura_fregio e misura_carattere: la formula del contrasto, gli intervalli e una linguetta disegnata a mano."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

try:
    import pymupdf
except ImportError:  # pragma: no cover
    pymupdf = None

import misura_carattere  # noqa: E402
import misura_fregio  # noqa: E402


def _pdf(tmp_path: Path, nome: str, con_linguetta: bool, testo: str = "corpo uguale") -> Path:
    doc = pymupdf.open()
    for _ in range(2):
        p = doc.new_page(width=595, height=842)
        p.insert_text((60, 100), testo, fontsize=10)
        if con_linguetta:
            p.draw_rect(pymupdf.Rect(561, 0, 580, 300), color=None, fill=(0.49, 0.17, 0.12))
    out = tmp_path / nome
    doc.save(out)
    return out


def _pdf_con_testo(tmp_path: Path) -> Path:
    """Due pagine di testo corrente in EB Garamond, per misurare il carattere."""
    font = Path(__file__).resolve().parents[1] / "fonts" / "EBGaramond[wght].ttf"
    doc = pymupdf.open()
    riga = "il vecchio nano batteva il ferro nella forgia mentre la brace saliva piano nel buio"
    for _ in range(2):
        p = doc.new_page(width=595, height=842)
        p.insert_font(fontname="eb", fontfile=str(font))
        for k in range(30):
            p.insert_text((60, 80 + k * 13), riga, fontname="eb", fontsize=10)
    out = tmp_path / "t.pdf"
    doc.save(out)
    return out


class TestContrastoEIntervalli(unittest.TestCase):
    def test_contrasto_nero_su_bianco_e_21(self):
        self.assertEqual(round(misura_fregio.contrasto((0, 0, 0), (1, 1, 1)), 1), 21.0)

    def test_contrasto_e_simmetrico(self):
        a, b = (0.5, 0.3, 0.1), (0.96, 0.94, 0.88)
        self.assertEqual(misura_fregio.contrasto(a, b), misura_fregio.contrasto(b, a))

    def test_intervalli(self):
        self.assertEqual(list(misura_fregio._intervallo("21-23")), [21, 22, 23])
        self.assertIsNone(misura_fregio._intervallo(None))
        self.assertEqual(misura_carattere._intervallo("21-22,30"), [21, 22, 30])


@unittest.skipIf(pymupdf is None, "PyMuPDF assente")
class TestLinguetta(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.tmp = Path(self._t.name)

    def test_linguetta_a_destra_misurata(self):
        r = misura_fregio.misura(_pdf(self.tmp, "n.pdf", True), "nostro", None, None)
        self.assertEqual(r["pagine_destre_con_fregio"], 2)
        self.assertEqual(r["pagine_sinistre_con_fregio"], 0)
        self.assertAlmostEqual(r["distanza_bordo_mm"], 15 / (72 / 25.4), delta=0.2)
        self.assertTrue(r["posizione_costante"])

    def test_corpo_uguale_a_main_e_corpo_cambiato(self):
        base = _pdf(self.tmp, "b.pdf", False)
        r = misura_fregio.misura(_pdf(self.tmp, "n.pdf", True), "nostro", base, None)
        self.assertTrue(r["testo_orizzontale_uguale"])
        r = misura_fregio.misura(_pdf(self.tmp, "m.pdf", True, testo="un altro corpo"), "nostro", base, None)
        self.assertFalse(r["testo_orizzontale_uguale"])
        self.assertEqual(r["pagine_con_testo_orizzontale_diverso"], 2)

    def test_check_esce_1_se_il_corpo_cambia(self):
        base = _pdf(self.tmp, "b.pdf", False)
        mod = _pdf(self.tmp, "m.pdf", True, testo="altro")
        self.assertEqual(misura_fregio.main([str(mod), "--base", str(base), "--check"]), 1)
        ok = _pdf(self.tmp, "ok.pdf", True)
        self.assertEqual(misura_fregio.main([str(ok), "--base", str(base), "--check"]), 0)

    def test_carattere_misura_corpo_interlinea_e_x(self):
        try:
            import numpy  # noqa: F401
        except ImportError:
            self.skipTest("numpy assente")
        pdf = _pdf_con_testo(self.tmp)
        r = misura_carattere.misura(pdf, [1, 2], campione=10)
        self.assertEqual(r["corpo_pt"], 10.0)
        self.assertAlmostEqual(r["interlinea"], 1.3, delta=0.01)
        self.assertTrue(0.3 < r["x_height_em"] < 0.5)
        self.assertGreater(r["contrasto_wcag"], 7)
        self.assertGreater(r["angolo_gradi_a_40cm"], 0)
        self.assertEqual(misura_carattere.main([str(pdf), "--pagine", "1-2", "--json"]), 0)


if __name__ == "__main__":
    unittest.main()
