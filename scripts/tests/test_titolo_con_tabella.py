"""R-348: il titolo di una tabella che chiude il capitolo viaggia con lei.

Una tabella che scavalca le colonne sale in cima alla pagina; il titolo, lasciato
nel flusso, finiva sotto la sua stessa tabella (Notte e Alba, serata, p. 150).
"""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import export_booklet_typst as ex  # noqa: E402
import typst_motore  # noqa: E402

try:
    import pymupdf
except ImportError:
    pymupdf = None

LARGA = ("| Nome | Peso | Uso | Nota |\n|-|-|-|-|\n"
         "| primo | uno | a | b |\n| secondo | due | c | d |")


class TestConversione(unittest.TestCase):
    def assertTitoloNellaTabella(self, md):
        self.assertRegex(ex.md_to_typ(md), r"(?m)^#tabella\([^\n]*titolo: \[\n(=+ [^\n]*\n)+\],", md)

    def test_titolo_e_tabella_che_chiude_il_capitolo(self):
        for md in (f"## Sei secondi\n\n{LARGA}", f"## Sei secondi\n\nEcco.\n\n{LARGA}\n",
                   f"testo\n\n## A\n\n### B\n\n{LARGA}\n\n---\n\n<!-- nuova-pagina -->",
                   f"## Sei secondi\n\n<!-- tabella: larga -->\n{LARGA}"):
            self.assertTitoloNellaTabella(md)

    def test_il_titolo_resta_dove_e_se_dopo_c_e_altro(self):
        for md in (f"## T\n\n{LARGA}\n\nAltro testo.", f"## T\n\n{LARGA}\n\n## Poi\n\ntesto",
                   "## T\n\nUn capoverso lungo " + "che non presenta " * 10 + f"niente.\n\n{LARGA}",
                   f"# Capitolo\n\n{LARGA}", f"testo\n\n{LARGA}"):
            self.assertNotIn("titolo:", ex.md_to_typ(md), md)


@unittest.skipIf(pymupdf is None or not typst_motore.disponibile(), "servono typst e PyMuPDF")
class TestImpaginazione(unittest.TestCase):
    TESTA = ('#import "/scripts/typst/tema-rumblingstone.typ": *\n'
             '#set page(width: 21cm, height: 14cm, columns: 2, margin: 2cm)\n'
             '#set text(size: 10pt)\n')

    def test_il_titolo_sta_sopra_la_sua_tabella(self):
        for n in range(1, 30, 3):
            corpo = ex.md_to_typ("riempi\n\n" * n + f"## Sei secondi\n\n{LARGA}")
            with tempfile.TemporaryDirectory(dir=ROOT) as d:
                typ, pdf = Path(d) / "t.typ", Path(d) / "t.pdf"
                typ.write_text(self.TESTA + corpo, encoding="utf-8")
                e = typst_motore.compila(typ, pdf, root=ROOT, font=ROOT / "scripts" / "fonts",
                                         pacchetti=ROOT / "scripts" / "typst" / "packages")
                self.assertTrue(e.ok, e.errore)
                with pymupdf.open(pdf) as doc:
                    parole = [(w[4].lower(), i, w[1]) for i, pagina in enumerate(doc)
                              for w in pagina.get_text("words")]
            titoli = [(i, y) for w, i, y in parole if w == "secondi"]
            testata = next((i, y) for w, i, y in parole if w == "nome")
            # una volta sola: il titolo vero, al posto della riga che diceva la sezione
            self.assertEqual(len(titoli), 1, f"{n} righe: {titoli}")
            self.assertEqual(titoli[0][0], testata[0], f"{n} righe: {titoli} {testata}")
            self.assertLess(titoli[0][1], testata[1], f"{n} righe di riempimento")


if __name__ == "__main__":
    unittest.main()
