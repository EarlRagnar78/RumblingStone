"""R-346: «@stile simboli» nel blocco basta da solo, senza variabile d'ambiente,
e la targhetta di una schiera conta anche chi ha un richiamo con lo stesso nome."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import render_map_svg as R  # noqa: E402


def setUpModule():        # la variabile d'ambiente qui è spenta: conta solo la direttiva
    global _STILE_PRIMA
    _STILE_PRIMA, R.STILE = R.STILE, "classico"


def tearDownModule():
    R.STILE = _STILE_PRIMA


def _griglia(note, celle=()):
    righe = [["⬜"] * 12 for _ in range(8)]
    for c, r, e in celle:
        righe[r][c] = e
    return {"rows": {i + 1: r for i, r in enumerate(righe)}, "filled": set(), "title": "prova",
            "annotations": ["@stile simboli", *note], "local_legend": {}}


class DirettivaDaSolaTest(unittest.TestCase):
    def test_dirupo(self):
        svg = R.render_svg(_griglia(["@dirupo A1-D4 ; E ; 40 m"]), "p.md")
        self.assertIn('class="dirupo"', svg)

    def test_crepe(self):
        svg = R.render_svg(_griglia(["@crepe A1-D1"], [(c, 0, "🏰") for c in range(4)]), "p.md")
        self.assertIn('class="crepe"', svg)

    def test_ponte_di_pietra(self):
        celle = [(c, r, "🌉") for c in (5, 6) for r in range(2, 6)]
        svg = R.render_svg(_griglia(["@zone F3-G6 ; Ponte di pietra"], celle), "p.md")
        self.assertIn('class="ponte-pietra"', svg)


class TarghettaTest(unittest.TestCase):
    def test_i_richiami_con_lo_stesso_nome_si_contano(self):
        celle = [(c, r, "🔴") for c, r in ((2, 1), (3, 1), (2, 2), (3, 2), (4, 2), (4, 3))]
        note = [f"@mark {n} ; {p} ; Hobgoblin di diversione, tunnel ovest" for n, p in ((1, "D3"), (2, "E4"), (3, "E3"))]
        self.assertIn(">Hobgoblin di diversione ×6<", R.render_svg(_griglia(note, celle), "p.md"))

    def test_un_richiamo_con_un_altro_nome_resta_per_conto_suo(self):
        celle = [(c, r, "🔴") for c, r in ((2, 1), (3, 1), (2, 2), (3, 2), (4, 2))]
        note = ["@mark 1 ; D3 ; Hobgoblin di diversione", "@mark 2 ; E3 ; Portastendardo"]
        self.assertIn(">Hobgoblin di diversione ×4<", R.render_svg(_griglia(note, celle), "p.md"))


if __name__ == "__main__":
    unittest.main()
