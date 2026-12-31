"""R-346: in stampa nessuna scritta sotto i 7 pt, anche con decine di indicazioni e con le fasce."""
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import render_map_svg as R  # noqa: E402
from test_tema_stampa import ALTEZZA_MAX_PT, _corpi_pt, _misure  # noqa: E402

COL = " ".join(R.col_label(i) for i in range(40))
RIGHE = "\n".join(f"{n:02d}  " + "🟩" * 40 for n in range(1, 31))
NOTE = [f"@mark {n} ; {R.col_label(n % 40)}{1 + n % 30} ; Voce numero {n}: un posto con una frase lunga "
        "che dice chi c'è, che cosa fa e a quale round si muove verso il cancello" for n in range(1, 72)]


def griglia(extra=()):
    md = "## Prova\n\n```\nCOL →  " + COL + "\n" + RIGHE + "\n" + "\n".join([*NOTE, *extra]) + "\n```\n"
    return R.extract_maps(md)[0]


class LegendaLungaTest(unittest.TestCase):
    def controlla(self, g):
        fogli = R.pagine_legenda(g, "p.md")
        self.assertGreater(len(fogli), 1)
        for svg in fogli:
            w, h, _ = _misure(svg)
            self.assertLessEqual(h * R.LARGHEZZA_STAMPA_PT / w, ALTEZZA_MAX_PT)
            self.assertGreaterEqual(min(_corpi_pt(svg)), 7.0)
        tutto = " ".join(" ".join(re.findall(r">([^<]*)<", s)) for s in fogli)
        for n in range(1, 72):
            self.assertIn(f"Voce numero {n}:", tutto)
        self.assertEqual(fogli[0], R.render_svg(g, "p.md", "pianta", "legenda", True))

    def test_stile_di_prima(self):
        self.controlla(griglia())

    def test_stile_nuovo(self):
        self.controlla(griglia(("@stile simboli",)))

    def test_la_mappa_con_le_fasce_non_scende_sotto_i_7_pt(self):
        g = griglia(("@stile simboli", "@fascia 1-15 ; 100 m ; cortile interno", "@fascia 16-30 ; 80 m ; piana"))
        self.assertGreaterEqual(min(_corpi_pt(R.render_svg(g, "p.md", "pianta", "mappa", True))), 7.0)


class FogliNeiBookletTest(unittest.TestCase):
    """Il booklet deve impaginare tutti i fogli di legenda, non solo il primo (R-346)."""

    def test_un_foglio_mancante_e_un_errore(self):
        import tempfile

        import validate_booklets as B
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "rendered-stampa-pianta"
            d.mkdir()
            for nome in ("a_map01_x", "a_map01_x_legenda", "a_map01_x_legenda2"):
                (d / f"{nome}.svg").write_text("<svg/>", encoding="utf-8")
            master = Path(tmp) / "m.md"
            src = "rendered-stampa-pianta/a_map01_x.svg"
            master.write_text("rendered-stampa-pianta/a_map01_x_legenda.svg", encoding="utf-8")
            errori = B._mappa_di_stampa(src, "m", master)
            self.assertEqual(len(errori), 1)
            self.assertIn("legenda2", errori[0])
            master.write_text("rendered-stampa-pianta/a_map01_x_legenda.svg rendered-stampa-pianta/a_map01_x_legenda2.svg", encoding="utf-8")
            self.assertEqual(B._mappa_di_stampa(src, "m", master), [])


if __name__ == "__main__":
    unittest.main()
