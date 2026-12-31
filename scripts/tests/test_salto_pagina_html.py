"""Il salto di pagina scritto in HTML non si stampa come testo (ARC-08, 2026-12-24)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import export_booklet_typst as typ  # noqa: E402


class SaltoDiPaginaHtml(unittest.TestCase):
    def test_il_div_diventa_un_salto_e_non_testo(self):
        for stile in ("page-break-before:always", "page-break-after: always;"):
            out = typ.md_to_typ(f'prima\n\n<div style="{stile}"></div>\n\ndopo\n')
            self.assertNotIn("div", out)
            self.assertIn("#pagebreak(weak: true)", out)


if __name__ == "__main__":
    unittest.main()
