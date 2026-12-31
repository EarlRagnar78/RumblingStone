"""R-292 lotto 3: le trappole dell'SRD 3.5 (105) e del PRD PF1e (47) come nomi e numeri."""
from __future__ import annotations

import importlib.util
import os
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHIAVI = {"nome", "cr", "tipo", "libro", "innesco", "ripristino", "attacco", "cd_ts", "ts", "cerca_cd",
          "disattiva_cd", "prezzo_mo", "anche_in"}


def _dati(sistema):
    with open(ROOT / "sistemi" / sistema / "dati" / "trappole.toml", "rb") as f:
        return tomllib.load(f)["trappole"]


def _estrattore():
    p = ROOT / "plans" / "esperimenti" / "r292-trappole" / "estrai_trappole.py"
    spec = importlib.util.spec_from_file_location("estrai_trappole", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Trappole(unittest.TestCase):
    def test_conti(self):
        self.assertEqual(len(_dati("dnd35")), 105)
        self.assertEqual(len(_dati("pf1e")), 47)

    def test_chiavi_e_nessuna_descrizione(self):
        for s in ("dnd35", "pf1e"):
            nomi = set()
            for t in _dati(s):
                self.assertFalse(set(t) - CHIAVI, f"{s}/{t['nome']}")
                self.assertIn("cr", t)
                nomi.add((t["nome"].lower(), str(t["cr"])))
            self.assertEqual(len(nomi), len(_dati(s)), "stesso nome e stesso CR due volte")

    def test_numeri_noti_dell_srd(self):
        t = {x["nome"]: x for x in _dati("dnd35")}
        a = t["Basic Arrow Trap"]
        self.assertEqual((a["cr"], a["attacco"], a["cerca_cd"], a["disattiva_cd"], a["prezzo_mo"]), (1, 10, 20, 20, 2000))
        self.assertEqual(t["Camouflaged Pit Trap"]["cd_ts"], 20)
        self.assertEqual(t["Camouflaged Pit Trap"]["ts"], "reflex")

    def test_le_trappole_a_incantesimo_sono_magiche(self):
        t = {(x["nome"], x["cr"]): x for x in _dati("dnd35")}
        for chiave in (("Glyph of Warding (Blast)", 4), ("Sepia Snake Sigil Trap", 4), ("Fire Trap", 3), ("Fire Trap", 5)):
            self.assertEqual(t[chiave]["tipo"], "magic", chiave)

    def test_innesco_dopo_il_tipo_e_cd_di_cercare_della_trappola(self):
        t = {(x["nome"], x["cr"]): x for x in _dati("dnd35")}
        self.assertEqual(t[("Deeper Pit Trap", 1)]["innesco"], "location")
        self.assertEqual(t[("Deeper Pit Trap", 1)]["cerca_cd"], 20)  # 25 e' la CD del congegno nascosto
        self.assertNotIn("mechanical", {x.get("innesco") for x in _dati("dnd35")})

    def test_ogni_trappola_ha_cd_di_cercare_e_innesco_pulito(self):
        t = {(x["nome"], x["cr"]): x for x in _dati("dnd35")}
        self.assertEqual(t[("Summon Monster VI Trap", 7)]["cerca_cd"], 31)
        self.assertEqual(t[("Power Word Stun Trap", 8)]["cerca_cd"], 32)
        self.assertEqual([k for k, x in t.items() if "cerca_cd" not in x], [])
        self.assertLessEqual({x.get("innesco") for x in t.values()},
                             {None, "location", "proximity", "spell", "timed", "touch", "visual"})

    def test_il_toml_e_quello_che_l_estrattore_produce(self):
        srd, prd = os.environ.get("RS_SRD_CACHE"), os.environ.get("RS_PRD_CACHE")
        if not (srd and prd):
            self.skipTest("cache SRD e PRD non impostate (RS_SRD_CACHE, RS_PRD_CACHE)")
        e = _estrattore()
        self.assertEqual(len(e.trappole_35(Path(srd))), 105)
        self.assertEqual(len(e.trappole_pf1e(Path(prd))), 47)


if __name__ == "__main__":
    unittest.main()
