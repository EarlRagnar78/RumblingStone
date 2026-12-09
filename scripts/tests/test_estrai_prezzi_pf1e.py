"""R-177: i prezzi PF1e del PRD (sistemi/pf1e/dati/prezzi.toml), le armi oltre il Core e i loro estrattori."""
from __future__ import annotations

import importlib.util
import tomllib
import unittest
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
CARTELLA = RADICE / "plans/esperimenti/regole-pf1e-aonprd-2026-12-09"
DATI = RADICE / "sistemi/pf1e/dati/prezzi.toml"
ARMI = RADICE / "sistemi/pf1e/dati/armi_manuali.toml"


def _carica(nome: str):
    spec = importlib.util.spec_from_file_location(nome, CARTELLA / f"{nome}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


E = _carica("estrai_prezzi_pf1e")
A = _carica("estrai_armi_pf1e")


class TestPrezzoLetto(unittest.TestCase):
    def test_prezzi_semplici_e_a_scala(self):
        casi = [
            ("2,000 gp", ("uno", 2000)), ("5 sp", ("uno", 0.5)), ("10 cp", ("uno", 0.1)),
            ("1 gp/20", ("uno", 1)), ("1 gp (20)", ("uno", 1)), ("50,000 gp (for a pair)", ("uno", 50000)),
            ("2,000 gp (+1), 8,000 gp (+2)", ("scala", {1: 2000, 2: 8000})),
            ("3,000 gp (lesser), 11,000 gp (normal), 24,500 gp (greater)",
             ("gradi", {"lesser": 3000, "normal": 11000, "greater": 24500})),
        ]
        for testo, atteso in casi:
            with self.subTest(testo):
                self.assertEqual(E.prezzo(testo), atteso)

    def test_un_prezzo_che_non_e_fisso_non_si_inventa(self):
        for testo in (None, "", "Varies", "&mdash;", "special", "3 GP-30 gp", "7 GP/20 gp"):
            with self.subTest(testo):
                self.assertEqual(E.prezzo(testo)[0], "nessuno")

    def test_dettaglio_di_lotto_unita_e_coppia(self):
        casi = [
            ("1 gp/20", {"quantita": 20}), ("1 gp (20)", {"quantita_tra_parentesi": 20}),
            ("5 sp/per lb.", {"unita": "per lb."}), ("1 gp/50 ft.", {"unita": "50 ft."}),
            ("50,000 gp (for a pair)", {"coppia": True}), ("2,000 gp", {}),
        ]
        for testo, atteso in casi:
            with self.subTest(testo):
                self.assertEqual(E.dettaglio(testo), atteso)


class TestDatiNelPlugin(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = tomllib.loads(DATI.read_text(encoding="utf-8"))["prezzi_prd"]

    def test_prezzi_del_core(self):
        d = self.d
        self.assertEqual(d["prezzi"]["belt of physical might +2"]["mo"], 10000)
        self.assertEqual(d["prezzi"]["ring of protection +3"]["mo"], 18000)
        self.assertEqual(d["comuni"]["armi"]["longsword"], 15)
        self.assertEqual(d["comuni"]["armature"]["full plate"], 1500)
        self.assertEqual(d["potenziamento"]["arma +1"], 2000)
        self.assertEqual(d["capacita"]["arma"]["flaming"], {"bonus": 1})
        self.assertEqual(d["capacita"]["armatura"]["glamered"], {"mo": 2700})

    def test_conflitti_fra_libri_dichiarati(self):
        d = self.d
        self.assertEqual(d["conflitti"]["periapt of health"], {"cr": 7500, "cr-tabella": 7400})
        self.assertEqual(d["prezzi"]["periapt of health"]["mo"], 7500)

    def test_lotti_unita_e_nomi(self):
        d = self.d
        self.assertEqual(d["prezzi"]["arrows"], {"mo": 0.05, "libro": "cr", "lotto": [1, 20]})  # non 1 gp a freccia
        self.assertEqual(d["prezzi"]["bolts"]["mo"], 0.2)
        self.assertTrue(d["prezzi"]["ring of friend shield"]["coppia"])
        self.assertEqual(d["prezzi"]["rope, hemp"]["unita"], "50 ft.")
        self.assertEqual([k for k in d["prezzi"] if "&" in k or "\t" in k], [])
        self.assertIn("heavy shield", d["senza_prezzo"])

    @unittest.skipUnless(E.CACHE.is_dir(), "PRD PF1e non in cache (riscontro_srd.py scarica)")
    def test_file_aggiornato(self):
        self.assertEqual(E.main(["--check"]), 0)


class TestArmiOltreIlCore(unittest.TestCase):
    def test_critico_letto(self):
        for testo, atteso in [("19-20/x2", (19, 2)), ("x3", (20, 3)), ("18-20/x2", (18, 2)), ("—", None)]:
            with self.subTest(testo):
                self.assertEqual(A.critico(testo), atteso)

    def test_armi_nel_plugin(self):
        d = tomllib.loads(ARMI.read_text(encoding="utf-8"))["armi_manuali"]
        per_nome = {a["nome"]: a for a in d}
        self.assertEqual((per_nome["katana"]["minaccia"], per_nome["katana"]["dado"]), (18, "1d8"))
        self.assertEqual(per_nome["chain spear"]["dado"], "1d6/1d6")        # arma doppia
        self.assertEqual(per_nome["autograpnel"]["dado"], "1d8+6")          # il «+6» delle armi tecnologiche
        self.assertTrue(per_nome["stun baton"].get("speciale"))             # «Special» non si inventa
        self.assertNotIn("dado", per_nome["stun baton"])
        self.assertFalse({"longsword", "shuriken"} & set(per_nome))         # il Core resta dov'era
        self.assertEqual(len(per_nome), len(d))                             # un nome una volta

    @unittest.skipUnless(A.CACHE.is_dir(), "PRD PF1e non in cache (riscontro_srd.py scarica)")
    def test_file_aggiornato(self):
        self.assertEqual(A.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()
