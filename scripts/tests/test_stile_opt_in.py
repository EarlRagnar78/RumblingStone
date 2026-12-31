"""R-346 (ADR-0201): lo stile nuovo si accende per mappa; senza «@stile simboli» nulla cambia."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import render_map_classico as classico  # noqa: E402
import render_map_svg as R  # noqa: E402

MASTER = """## Prova

```
COL →  A B C D E F
01  🟩🟩🔴🟩🟩🟩
02  🟩🔵🟩🟩🟩🟩
03  🟩🟩🟩🟩🟩🟩
@mark 1 ; B2 ; Borin Giuraferro (Ftr)
{extra}
```
"""


def griglia(extra=""):
    return R.extract_maps(MASTER.format(extra=extra))[0]


class StileOptInTest(unittest.TestCase):
    def setUp(self):
        self.prima, R.STILE = R.STILE, "classico"
        self.addCleanup(lambda: setattr(R, "STILE", self.prima))

    def test_senza_la_direttiva_il_disegno_e_quello_di_prima(self):
        for tema in ("texture", "pergamena", "pianta"):
            with self.subTest(tema=tema):
                self.assertEqual(R.render_svg(griglia(), "p.md", tema),
                                 classico.render_svg(classico.extract_maps(MASTER.format(extra=""))[0], "p.md", tema))

    def test_con_la_direttiva_la_mappa_ha_i_segni_nuovi(self):
        for tema in ("pergamena", "pianta"):
            with self.subTest(tema=tema):
                g = griglia("@stile simboli")
                self.assertTrue(R.stile_nuovo(g))
                self.assertIn(">BG</text>", R.render_svg(g, "p.md", tema))
                self.assertNotIn(">BG</text>", R.render_svg(griglia(), "p.md", tema))

    def test_ogni_simbolo_della_legenda_si_disegna_anche_senza_direttiva(self):
        # La legenda è una sola: un simbolo nuovo non deve rompere la copia congelata.
        for simbolo in R.SYMBOLS:
            righe = "\n".join(f"{n:02d}  " + "🟩" * 6 for n in (2, 3))
            g = R.extract_maps(f"```\nCOL →  A B C D E F\n01  🟩{simbolo}🟩🟩🟩🟩\n{righe}\n```\n")
            self.assertEqual(len(g), 1, simbolo)
            for tema in ("texture", "pergamena", "pianta"):
                with self.subTest(simbolo=simbolo, tema=tema):
                    R.render_svg(g[0], "p.md", tema)


if __name__ == "__main__":
    unittest.main()
