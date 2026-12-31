"""R-292 lotto 17: i PNG tipo con livelli di classe del PRD PF1e (655 voci)."""
from __future__ import annotations

import importlib.util
import os
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _png():
    with open(ROOT / "sistemi" / "pf1e" / "dati" / "png_livelli.toml", "rb") as f:
        return tomllib.load(f)["png_livelli"]


def _estrattore():
    p = ROOT / "plans" / "esperimenti" / "r292-png-livelli" / "estrai_png_livelli.py"
    spec = importlib.util.spec_from_file_location("estrai_png_livelli", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class TestPngConLivelli(unittest.TestCase):
    def test_l_archetipo_tra_parentesi_non_fa_perdere_le_classi(self):
        spec = importlib.util.spec_from_file_location("estrai_png_livelli", ROOT / "plans" / "esperimenti" / "r292-png-livelli" / "estrai_png_livelli.py")
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        self.assertEqual(m.classi("bugbear ranger (trapper) 8"), ("bugbear", {"ranger": 8}))
        self.assertEqual(m.classi("human fighter (polearm master) 4/wizard 2"), ("human", {"fighter": 4, "wizard": 2}))

    def test_conti(self):
        d = _png()
        self.assertEqual(len(d), 655)
        self.assertEqual(sum("classi" in v for v in d.values()), 596)

    def test_un_png_noto(self):
        v = _png()["iron duelist"]
        self.assertEqual(v["classi"], {"fighter": 10, "duelist": 7})
        self.assertEqual((v["razza"], v["pf"], v["bab"], v["gs"]), ("dwarf", 159, 17, "16"))

    def test_le_classi_sommano_a_un_livello_plausibile(self):
        for k, v in _png().items():
            if "classi" in v:
                self.assertTrue(1 <= sum(v["classi"].values()) <= 40, k)

    def test_nessuna_descrizione(self):
        ammessi = {"libro", "taglia", "profilo", "tipo", "classi", "razza", "pf", "ca", "ca_contatto", "ca_impreparato",
                   "bab", "tempra", "riflessi", "volonta", "car", "gs"}
        for k, v in _png().items():
            self.assertLessEqual(set(v), ammessi, k)

    def test_capacita_dichiarata(self):
        with open(ROOT / "sistemi" / "pf1e" / "sistema.toml", "rb") as f:
            c = tomllib.load(f)["capacita"]["creature.png_livelli"]
        self.assertEqual(c["dati"], ["sistemi/pf1e/dati/png_livelli.toml"])
        with open(ROOT / "sistemi" / "dnd35" / "sistema.toml", "rb") as f:
            self.assertIn("non_supportato", tomllib.load(f)["capacita"]["creature.png_livelli"])

    def test_classi_del_profilo(self):
        m = _estrattore()
        self.assertEqual(m.classi("human fighter 9"), ("human", {"fighter": 9}))
        self.assertEqual(m.classi("gnome paladin 2/eldritch knight 4"), ("gnome", {"paladin": 2, "eldritch knight": 4}))
        self.assertEqual(m.classi("half-black dragon basilisk"), ("", {}))

    @unittest.skipUnless(os.environ.get("RS_PRD_CACHE"), "serve RS_PRD_CACHE (devonjones/PSRD-Data)")
    def test_il_file_coincide_con_la_cache(self):
        m = _estrattore()
        voci = m.leggi(Path(os.environ["RS_PRD_CACHE"]))
        self.assertEqual(m.riscontro(voci), [])
        self.assertEqual((ROOT / "sistemi" / "pf1e" / "dati" / "png_livelli.toml").read_text(encoding="utf-8"), m.testo(voci))


if __name__ == "__main__":
    unittest.main()
