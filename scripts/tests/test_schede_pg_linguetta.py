"""Nelle schede PG la linguetta del margine esterno non copre il testo (R-354)."""
import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
import typst_motore  # noqa: E402

try:
    import pymupdf
except ImportError:  # pragma: no cover
    pymupdf = None

MANIFEST = REPO / "10-stand-alone/Il-Drappo-di-Tarsilia/homebrew/DRAPPO-SCHEDE-PG.manifest.json"


@unittest.skipIf(pymupdf is None or not typst_motore.disponibile(), "PyMuPDF o typst assenti")
class TestSchedeLinguetta(unittest.TestCase):
    def test_la_linguetta_non_copre_il_testo(self):
        from misura_fregio import _linguette
        pdf = MANIFEST.parent / "DRAPPO-SCHEDE-PG-STAMPA.pdf"
        cera = pdf.is_file()
        try:
            subprocess.run([sys.executable, str(REPO / "scripts/export_booklet_typst.py"),
                            str(MANIFEST), "--all"], check=True, capture_output=True, cwd=REPO)
            doc = pymupdf.open(stream=pdf.read_bytes(), filetype="pdf")
        finally:
            if not cera:
                pdf.unlink(missing_ok=True)
        coperti, viste = [], 0
        for p in doc:
            linguette = _linguette(p, "nostro")
            if not linguette:
                continue
            viste += 1
            r = linguette[0]["rect"]
            for b in p.get_text("dict")["blocks"]:
                for ln in b.get("lines", []):
                    x0, y0, x1, y1 = ln["bbox"]
                    # solo le righe che cominciano fuori: dentro ci stanno il medaglione e il titolo
                    if ln["dir"] == (1.0, 0.0) and x0 < r.x0 < x1 - 1 and y1 > r.y0 + 1 and y0 < r.y1 - 1:
                        coperti.append((p.number + 1, "".join(s["text"] for s in ln["spans"])[:40]))
        self.assertGreater(viste, 0)
        self.assertEqual(coperti, [])
        self.assertEqual(len(doc), 6)  # una pagina a testa


if __name__ == "__main__":
    unittest.main()
