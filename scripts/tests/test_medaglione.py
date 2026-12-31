"""Il numero nel medaglione di un titolo resta su una riga, anche «0-bis»."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import typst_motore  # noqa: E402

try:
    import pymupdf
except ImportError:  # pragma: no cover
    pymupdf = None

REPO = Path(__file__).resolve().parents[2]
NUMERI = ["3", "12", "0-bis", "0-ter"]
SORGENTE = ('#import "/scripts/typst/tema-rumblingstone.typ": *\n'
            '#show: libro.with(titolo: "Prova", capitolo: "x")\n'
            + "".join(f"== § {n} · Voce {i}\n\ntesto\n\n" for i, n in enumerate(NUMERI)))


@unittest.skipIf(pymupdf is None or not typst_motore.disponibile(), "PyMuPDF o typst assenti")
class TestMedaglione(unittest.TestCase):
    def test_il_numero_sta_su_una_riga(self):
        with tempfile.TemporaryDirectory(dir=REPO) as d:
            typ = Path(d) / "t.typ"
            typ.write_text(SORGENTE, encoding="utf-8")
            pdf = Path(d) / "t.pdf"
            e = typst_motore.compila(typ, pdf, root=REPO, font=REPO / "scripts" / "fonts",
                                     pacchetti=REPO / "scripts" / "typst" / "packages")
            self.assertTrue(e.ok, e.errore)
            doc = pymupdf.open(stream=pdf.read_bytes(), filetype="pdf")
        righe = ["".join(s["text"] for s in ln["spans"]).strip().lower()
                 for p in doc for b in p.get_text("dict")["blocks"] for ln in b.get("lines", [])]
        for n in NUMERI:
            self.assertTrue(any(n == r or r.startswith(n) for r in righe), (n, righe))


if __name__ == "__main__":
    unittest.main()
