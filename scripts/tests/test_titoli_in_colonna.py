"""Un titolo non resta in fondo alla colonna, e il suo segnalibro punta dov'è."""
import re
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
PREAMBOLO = ('#import "/scripts/typst/tema-rumblingstone.typ": *\n'
             '#show: libro.with(titolo: "Prova", capitolo: "x")\n')
SEZIONI = 80
# sezioni di lunghezza diversa: i titoli capitano a ogni altezza della colonna
CORPO = "".join(f"== Sezione numero {i}\n\n" + "parola lunga di prova " * (7 + i * 13 % 41) + "\n\n"
                for i in range(SEZIONI))


@unittest.skipIf(pymupdf is None or not typst_motore.disponibile(), "PyMuPDF o typst assenti")
class TestTitoliInColonna(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory(dir=REPO) as d:
            typ = Path(d) / "t.typ"
            typ.write_text(PREAMBOLO + CORPO, encoding="utf-8")
            pdf = Path(d) / "t.pdf"
            e = typst_motore.compila(typ, pdf, root=REPO, font=REPO / "scripts" / "fonts",
                                     pacchetti=REPO / "scripts" / "typst" / "packages")
            assert e.ok, e.errore
            cls.doc = pymupdf.open(stream=pdf.read_bytes(), filetype="pdf")

    def test_sotto_ogni_titolo_c_e_il_suo_testo_nella_stessa_colonna(self):
        soli, visti = [], 0
        for p in self.doc:
            righe = [ln for b in p.get_text("dict")["blocks"] for ln in b.get("lines", [])
                     if ln["dir"] == (1.0, 0.0) and ln["bbox"][3] < p.rect.height - 68]  # senza il piè
            for t in righe:
                testo = "".join(s["text"] for s in t["spans"])
                if "Cinzel" not in t["spans"][0]["font"] or not testo.lower().startswith("sezione numero"):
                    continue
                visti += 1
                x0, _, _, y1 = t["bbox"]
                if not any("parola" in "".join(s["text"] for s in r["spans"])
                           and abs(r["bbox"][0] - x0) < p.rect.width / 4 and r["bbox"][1] >= y1 - 2
                           for r in righe):
                    soli.append((p.number + 1, testo))
        self.assertEqual(soli, [])
        self.assertEqual(visti, SEZIONI)

    def test_il_segnalibro_punta_alla_pagina_del_titolo(self):
        norma = lambda s: re.sub(r"\W+", "", s).lower()
        pagine = [norma(p.get_text()) for p in self.doc]
        voci = [(t, n) for _, t, n in self.doc.get_toc() if t.startswith("Sezione numero")]
        self.assertEqual(len(voci), SEZIONI)
        self.assertEqual([(t, n) for t, n in voci if norma(t) not in pagine[n - 1]], [])


if __name__ == "__main__":
    unittest.main()
