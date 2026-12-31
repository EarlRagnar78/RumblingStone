"""R-346: rosa dei venti e NORD/SUD nel margine, orientati da @north; tavole con legenda a parte."""
import math
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import render_map_svg as R  # noqa: E402
import rosa_venti as V  # noqa: E402

RIGHE = "\n".join(f"{n:02d}  " + "🟩" * 30 for n in range(1, 21))
COL = " ".join(R.col_label(i) for i in range(30))


def griglia(extra="", titolo="Prova"):
    md = f"## {titolo}\n\n```\nCOL →  {COL}\n{RIGHE}\n@stile simboli\n{extra}\n```\n"
    return R.extract_maps(md)[0]


def parti(svg):
    ox, oy, gw, gh = map(float, re.search(r'data-griglia="([^"]+)"', svg)[1].split())
    rosa = re.search(r'<g class="rosa-venti" data-centro="([^"]+)" data-raggio="([\d.]+)" data-corpo="([\d.]+)"', svg)
    cx, cy = map(float, rosa[1].split())
    lati = {p: (l, float(x), float(y)) for l, p, x, y in re.findall(
        r'<text class="punto-cardinale" data-lato="(\w+)" data-punto="(\w+)" x="(-?[\d.]+)" y="(-?[\d.]+)"', svg)}
    return (ox, oy, gw, gh), (cx, cy, float(rosa[2]), float(rosa[3])), lati


class LatiTest(unittest.TestCase):
    def test_i_lati_vengono_dal_dato(self):
        for gradi, attesi in ((0, ("alto", "basso")), (90, ("destra", "sinistra")),
                              (180, ("basso", "alto")), (270, ("sinistra", "destra"))):
            self.assertEqual(V.lati(gradi), attesi, gradi)


class RosaNellaMappaTest(unittest.TestCase):
    def controlla(self, extra, nord, sud, tema="pergamena", stampa=False):
        svg = R.render_svg(griglia(extra), "p.md", tema, stampa=stampa)
        (ox, oy, gw, gh), (cx, cy, r, corpo), lati = parti(svg)
        larghezza = float(re.search(r'<svg[^>]*? width="([\d.]+)"', svg)[1])
        for lettera in "NSEO":
            self.assertRegex(svg, rf'class="lettera-rosa"[^>]*>{lettera}</text>')
        # nel margine: la rosa, lettere comprese, sta sopra la griglia
        self.assertLessEqual(cy + r + 1.2 * corpo, oy - 8)
        # leggibile a occhio nudo, a schermo e su A4 (190 mm utili)
        self.assertGreaterEqual(corpo / larghezza, 0.015)
        self.assertEqual({p: v[0] for p, v in lati.items()}, {"NORD": nord, "SUD": sud})
        for _, x, y in lati.values():
            self.assertFalse(ox <= x <= ox + gw and oy <= y <= oy + gh, (x, y))
        return svg

    def test_nord_in_alto_nei_tre_temi_e_in_stampa(self):
        for tema in ("pergamena", "texture", "pianta"):
            for stampa in (False, True):
                with self.subTest(tema=tema, stampa=stampa):
                    self.controlla("", "alto", "basso", tema, stampa)

    def test_nord_ruotato(self):
        for tema in ("pergamena", "pianta"):
            with self.subTest(tema=tema):
                self.controlla("@north S", "basso", "alto", tema)
                self.controlla("@north E", "destra", "sinistra", tema)

    def test_la_mappa_classica_non_cambia(self):
        g = griglia()
        g["annotations"] = []
        self.assertNotIn("rosa-venti", R.render_svg(g, "p.md"))


class TavoleTest(unittest.TestCase):
    EXTRA = "@tavola Nord ; 1-12 ; le mura\n@tavola Sud ; 9-20 ; il campo"

    def test_una_tavola_per_direttiva_con_scala_rosa_e_legenda_a_parte(self):
        tavole = R.render_tavole(griglia(self.EXTRA), "p.md")
        self.assertEqual(list(tavole), ["nord", "sud", "legenda"])
        for nome, righe in (("nord", (1, 12)), ("sud", (9, 20))):
            svg = tavole[nome]
            self.assertIn("rosa-venti", svg)
            self.assertIn(">NORD</text>", svg)
            self.assertIn(">SUD</text>", svg)
            self.assertIn("7,5 m (5 caselle da 1,5 m)", svg)
            vb = re.search(r'<svg class="ritaglio"[^>]*viewBox="([^"]+)"', svg)[1].split()
            self.assertEqual(float(vb[3]), (righe[1] - righe[0] + 1) * R.CELL)
            self.assertNotIn(">LEGENDA<", svg.split('class="ritaglio"')[0])

    def test_senza_direttive_non_ci_sono_tavole(self):
        self.assertEqual(R.render_tavole(griglia(), "p.md"), {})


class MappaStrettaTest(unittest.TestCase):
    def test_il_nord_non_finisce_sotto_la_rosa(self):
        for larga in (280, 420, 900):
            c = V.corpo(larga + 80, 1400)
            svg = V.disegna(0, c, (40, 80, larga, 1400), 0, (0, larga + 80), "#000", "#fff")
            cx = float(re.search(r'data-centro="([\d.]+) ', svg).group(1))
            x, t = map(float, re.search(r'data-punto="NORD" x="([\d.]+)" y="[\d.]+" font-size="([\d.]+)"', svg).groups())
            destra = x + t * 1.85       # quattro maiuscole con la spaziatura, mezza per parte
            self.assertLessEqual(destra, cx - V.raggio(c) - c - 0.4 * t, larga)      # e un po' d'aria


if __name__ == "__main__":
    unittest.main()
