"""R-348: la prima pagina senza piè né numero, il frontespizio intero, niente fiorellino."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import misura_stampa as ms  # noqa: E402
import typst_motore  # noqa: E402

try:
    import pymupdf
except ImportError:  # pragma: no cover
    pymupdf = None

TEMA = '#import "/scripts/typst/tema-rumblingstone.typ": *\n'


@unittest.skipIf(pymupdf is None or not typst_motore.disponibile(), "PyMuPDF o typst assenti")
class TestPrimaPagina(unittest.TestCase):
    def pdf(self, argomenti="", fregio="piede", verticale=False):
        with tempfile.TemporaryDirectory(dir=ROOT) as d:
            if verticale:  # una copertina molto più alta che larga
                pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 200, 420), False)
                pix.set_rect(pix.irect, (80, 60, 40))
                pix.save(str(Path(d) / "c.png"))
                argomenti += f', copertina: "/{Path(d).name}/c.png"'
            typ = Path(d) / "t.typ"
            typ.write_text(TEMA + f'#show: libro.with(titolo: "Prova", sottotitolo: "Sotto", banner: "STRISCIONE"'
                           f'{argomenti})\n= I · Uno\n\nTesto.\n#pagebreak()\nDue.\n', encoding="utf-8")
            pdf = Path(d) / "t.pdf"
            e = typst_motore.compila(typ, pdf, root=ROOT, font=ROOT / "scripts" / "fonts",
                                     pacchetti=ROOT / "scripts" / "typst" / "packages",
                                     ingressi={"fregio": fregio})
            self.assertTrue(e.ok, e.errore)
            return pymupdf.open(stream=pdf.read_bytes(), filetype="pdf")

    def test_la_prima_pagina_non_ha_il_pie(self):
        for argomenti, fregio in (("", "piede"), ("", "nessuno"), (', formato: "a5"', "piede"),
                                  (", apparato: false", "piede"), (", apparato: false", "lunga")):
            doc = self.pdf(argomenti, fregio)
            self.assertEqual(ms.pie_in_prima_pagina(doc), [], (argomenti, fregio))

    def test_le_altre_pagine_il_pie_lo_tengono(self):
        ultima = self.pdf()[-1]
        basso = ultima.get_text("text", clip=pymupdf.Rect(0, ultima.rect.height - 60,
                                                          ultima.rect.width, ultima.rect.height))
        self.assertTrue(basso.strip())

    def test_nessun_fiorellino_nel_frontespizio(self):
        self.assertEqual(ms.fiorellini_nel_testo(self.pdf()[0].get_text()), 0)

    def test_il_frontespizio_con_copertina_alta_sta_in_una_pagina(self):
        doc = self.pdf(verticale=True)
        self.assertIn("STRISCIONE", doc[0].get_text().replace(" ", ""))
        self.assertNotIn("STRISCIONE", doc[1].get_text().replace(" ", ""))


class TestControlli(unittest.TestCase):
    def test_i_due_hanno_tetto_zero(self):
        for m in ("pie_in_prima_pagina", "fiorellini"):
            self.assertIn(m, ms.CON_TETTO)

    def test_conta_i_fiorellini(self):
        self.assertEqual(ms.fiorellini_nel_testo("a ❦ b ❧ ⬦"), 2)

    @unittest.skipIf(pymupdf is None, "PyMuPDF assente")
    def test_vede_il_numero_in_prima_pagina(self):
        doc = pymupdf.open()
        p = doc.new_page(width=595, height=842)
        p.insert_text((280, 805), "- 1 -", fontsize=9)
        p.insert_text((60, 100), "Il capitolo 1", fontsize=10)
        self.assertEqual(ms.pie_in_prima_pagina(doc), ["- 1 -"])


if __name__ == "__main__":
    unittest.main()
