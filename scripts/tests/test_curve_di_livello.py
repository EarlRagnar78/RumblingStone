"""«@curva»: la curva di livello col suo cartellino, il segno unico delle quote sul pendio."""
import re
import unittest

from scripts import render_map_svg as R

GRIGLIA = """```
PROVA
DIMENSIONI: 12 colonne × 8 righe · 3 m/quadretto
01 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩
02 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩
03 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩
04 🔴 🔴 🔴 🟩 🟩 🟩 🟩 🟩 🟩 🔵 🔵 🔵
05 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩
06 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩
07 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩
08 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩 🟩
{note}
```
"""


def rende(note=""):
    return R.render_svg(R.extract_maps("# P\n\n" + GRIGLIA.replace("{note}", note))[0], "prova.md")


class TestCurveDiLivello(unittest.TestCase):
    def test_la_direttiva_si_legge(self):
        ann = R.parse_annotations(["@curva +70 m ; A3 L3", "@curva +60 m ; A6 F7 L6 ; N", "@curva alta ; A1 L1"])
        self.assertEqual([(c["quota"], c["valle"]) for c in ann["curve"]], [("+70 m", "S"), ("+60 m", "N")])
        self.assertEqual(ann["curve"][0]["punti"], [(0, 3), (11, 3)])

    def test_la_curva_e_il_cartellino_si_disegnano(self):
        svg = rende("@curva +70 m ; A2 L2")
        self.assertIn('class="curva-livello" data-quota="+70 m"', svg)
        self.assertIn('class="cartellino-quota" data-quota="+70 m"', svg)

    def test_il_cartellino_non_copre_segni(self):
        svg = rende("@curva +70 m ; A4 L4")          # la curva passa sulle pedine
        lato = R.CELL
        gx, gy = map(float, re.search(r'data-griglia="([\d.]+) ([\d.]+)', svg).groups()) if "data-griglia" in svg else (
            map(float, re.search(r'<clipPath id="clipgrid"[^>]*>\s*<rect x="([\d.]+)" y="([\d.]+)"', svg).groups()))
        pedine = [(gx + c * lato, gy + 3 * lato) for c in (0, 1, 2, 9, 10, 11)]
        cartellini = re.findall(r'class="cartellino-quota"[^>]*><rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"', svg)
        self.assertTrue(cartellini)
        for x, y, w, h in (map(float, c) for c in cartellini):
            for px, py in pedine:
                self.assertFalse(x < px + lato and px < x + w and y < py + lato and py < y + h, (x, y, px, py))

    def test_vale_anche_con_lo_stile_nuovo(self):
        svg = rende("@stile simboli\n@curva +70 m ; A2 L2")
        self.assertIn('class="curva-livello" data-quota="+70 m"', svg)
        self.assertIn('class="cartellino-quota" data-quota="+70 m"', svg)

    def test_una_casella_sola_da_il_solo_cartellino(self):
        svg = rende("@curva +80 m ; F2")
        self.assertIn('class="cartellino-quota" data-quota="+80 m"', svg)
        self.assertNotIn('class="curva-livello"', svg)

    def test_senza_direttiva_non_cambia_niente(self):
        self.assertNotIn("curva-livello", rende())


if __name__ == "__main__":
    unittest.main()
