"""`titolo-visibile` in una cella (carte, schede) non prende le spaziature dei titoli di `libro`."""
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
SORGENTE = ('#import "/scripts/typst/tema-rumblingstone.typ": *\n'
            '#show: libro.with(titolo: "Prova", capitolo: "x")\n'
            '#grid(columns: 1fr, [\n'
            '  #block(above: 0pt, below: 0pt)[sopra]\n'
            '  #titolo-visibile(2, block(above: 0pt, below: 0pt)[nome])\n'
            '  #block(above: 0pt, below: 0pt)[sotto]\n'
            '])\n')


@unittest.skipIf(pymupdf is None or not typst_motore.disponibile(), "PyMuPDF o typst assenti")
class TestTitoloNellaCarta(unittest.TestCase):
    def test_il_titolo_resta_attaccato_alle_righe_vicine(self):
        with tempfile.TemporaryDirectory(dir=REPO) as d:
            typ = Path(d) / "t.typ"
            typ.write_text(SORGENTE, encoding="utf-8")
            pdf = Path(d) / "t.pdf"
            e = typst_motore.compila(typ, pdf, root=REPO, font=REPO / "scripts" / "fonts",
                                     pacchetti=REPO / "scripts" / "typst" / "packages")
            self.assertTrue(e.ok, e.errore)
            doc = pymupdf.open(stream=pdf.read_bytes(), filetype="pdf")
        # pagina 1 è la copertina
        y = {w[4].lower(): (w[1], w[3]) for p in doc for w in p.get_text("words")}
        self.assertIn("nome", y, sorted(y))
        # spazio bianco fra una riga e la successiva, in punti
        self.assertLess(y["nome"][0] - y["sopra"][1], 4)
        self.assertLess(y["sotto"][0] - y["nome"][1], 4)


if __name__ == "__main__":
    unittest.main()
