"""`@nome`: un simbolo universale può avere un nome suo nella legenda di una mappa."""
import sys
import unittest
from pathlib import Path
from xml.dom import minidom

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import compile_map_json as cmj
import import_ultraclear as iu
import render_map_svg as rms

MASTER = """```
   A B C D E
01 🔳 🔳 🔳 🔳 🔳
02 ⬜ ⬜ ⬜ ⬜ ⬜
03 ⬜ ⬜ ⬜ ⬜ ⬜
LEGENDA · 🔳 ballatoio
@nome 🔳 ; Camminamento sulle mura, +10,5 m
```
"""


def _svg(testo, **argomenti):
    return rms.render_svg(rms.extract_maps(testo)[0], "x.md", **argomenti)


BASE = "🔳"


class TestNomeInLegenda(unittest.TestCase):

    def test_il_nome_della_mappa_batte_quello_universale(self):
        svg = _svg(MASTER)
        self.assertIn("Camminamento sulle mura, +10,5 m", svg)
        self.assertNotIn("Dais / pedana", svg)

    def test_senza_direttiva_resta_il_nome_universale(self):
        self.assertIn("Dais / pedana", _svg(MASTER.replace("@nome", "@altro")))

    def test_il_contratto_emette_la_direttiva(self):
        righe = cmj._annotation_lines({"nomi_in_legenda": {BASE: "Camminamento"}})
        self.assertIn("@nome 🔳 ; Camminamento", righe)

    def test_il_nome_vale_in_ogni_tema(self):
        for tema in rms.TEMI:
            for stampa in (False, True):
                with self.subTest(tema=tema, stampa=stampa):
                    argomenti = {"tema": tema}
                    if stampa:
                        argomenti.update(stampa=True, parte="legenda")
                    svg = _svg(MASTER, **argomenti)
                    self.assertIn("Camminamento", svg)
                    self.assertNotIn("Dais / pedana", svg)

    def test_un_nome_con_e_commerciale_lascia_l_svg_leggibile(self):
        testo = MASTER.replace("Camminamento sulle mura, +10,5 m", "Torre & quota <3 m")
        for tema in rms.TEMI:
            with self.subTest(tema=tema):
                minidom.parseString(_svg(testo, tema=tema))

    def test_il_selettore_di_variante_non_fa_perdere_il_nome(self):
        testo = MASTER.replace("🔳", "⛰").replace("@nome ⛰", "@nome ⛰\ufe0f")
        self.assertIn("Camminamento sulle mura", _svg(testo))

    def test_il_contratto_rifiuta_i_nomi_che_spezzano_la_direttiva(self):
        for nome in ("a;b", "a·b", "riga\ndue", " "):
            with self.subTest(nome=nome):
                with self.assertRaisesRegex(cmj.SpecError, "nomi_in_legenda"):
                    cmj.validate({"nomi_in_legenda": {BASE: nome}})

    def test_il_round_trip_tiene_il_nome(self):
        bozza, _ = iu._emit_from_grid(iu.parse_maps(MASTER)[0])
        self.assertEqual(bozza["nomi_in_legenda"],
                         {BASE: "Camminamento sulle mura, +10,5 m"})


if __name__ == "__main__":
    unittest.main()
