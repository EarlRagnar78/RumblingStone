"""R-292 lotto 10: abilita' (3.5: 36, PF1e: 26) e tabelle di CD e modificatori (40 e 33)."""
from __future__ import annotations

import importlib.util
import os
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _dati(sistema):
    with open(ROOT / "sistemi" / sistema / "dati" / "abilita_usi.toml", "rb") as f:
        return tomllib.load(f)


def _estrattore():
    p = ROOT / "plans" / "esperimenti" / "r292-abilita-usi" / "estrai_abilita_usi.py"
    spec = importlib.util.spec_from_file_location("estrai_abilita_usi", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Abilita(unittest.TestCase):
    def test_conti(self):
        for sistema, na, nt in (("dnd35", 36, 40), ("pf1e", 26, 33)):
            d = _dati(sistema)
            self.assertEqual((len(d["abilita"]), len(d["tabelle"])), (na, nt), sistema)

    def test_ogni_abilita_ha_caratteristica_e_due_flag(self):
        for sistema in ("dnd35", "pf1e"):
            for a in _dati(sistema)["abilita"]:
                self.assertIn(a["caratteristica"], ("Str", "Dex", "Con", "Int", "Wis", "Cha", "None"), a["nome"])
                self.assertIsInstance(a["solo_addestrate"], bool)
                self.assertIsInstance(a["penalita_armatura"], bool)

    def test_valori_noti(self):
        a35 = {a["nome"]: a for a in _dati("dnd35")["abilita"]}
        self.assertEqual((a35["Tumble"]["caratteristica"], a35["Tumble"]["solo_addestrate"], a35["Tumble"]["penalita_armatura"]),
                         ("Dex", True, True))
        self.assertEqual(a35["Spellcraft"]["caratteristica"], "Int")
        self.assertEqual(a35["Speak Language"]["caratteristica"], "None")
        a1e = {a["nome"]: a for a in _dati("pf1e")["abilita"]}
        self.assertTrue(a1e["Acrobatics"]["penalita_armatura"])
        self.assertFalse(a1e["Appraise"]["solo_addestrate"])

    def test_ogni_riga_ha_tante_celle_quante_colonne(self):
        for sistema in ("dnd35", "pf1e"):
            for t in _dati(sistema)["tabelle"]:
                self.assertTrue(t["righe"], t["nome"])
                for r in t["righe"]:
                    self.assertEqual(len(r), len(t["colonne"]), f"{sistema} {t['nome']}: {r}")

    def test_le_tabelle_legate_a_un_abilita_nominano_un_abilita_che_esiste(self):
        for sistema in ("dnd35", "pf1e"):
            d = _dati(sistema)
            nomi = {a["nome"] for a in d["abilita"]}
            for t in d["tabelle"]:
                self.assertTrue(t["abilita"] == "" or t["abilita"] in nomi, f"{sistema}: {t['abilita']}")

    def test_cd_note(self):
        t = {x["nome"]: x for x in _dati("dnd35")["tabelle"]}["Difficulty Class Examples"]
        self.assertIn(["Very easy (0)", "Notice something large in plain sight (Spot)"], t["righe"])


class Estrattore(unittest.TestCase):
    def test_il_toml_e_quello_che_l_estrattore_produce(self):
        srd, prd = os.environ.get("RS_SRD_CACHE"), os.environ.get("RS_PRD_CACHE")
        if not (srd and prd):
            self.skipTest("cache SRD e PRD non impostate (RS_SRD_CACHE, RS_PRD_CACHE)")
        self.assertEqual(_estrattore().main([srd, prd, "--check"]), 0)


if __name__ == "__main__":
    unittest.main()
