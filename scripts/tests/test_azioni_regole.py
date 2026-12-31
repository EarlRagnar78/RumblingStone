"""R-292 lotto 9: tabelle di combattimento, magia ed esplorazione (3.5: 25, PF1e: 24)."""
from __future__ import annotations

import importlib.util
import os
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _dati(sistema):
    with open(ROOT / "sistemi" / sistema / "dati" / "regole_gioco.toml", "rb") as f:
        return {(t["categoria"], t["nome"]): t for t in tomllib.load(f)["tabelle"]}


def _estrattore():
    p = ROOT / "plans" / "esperimenti" / "r292-regole-gioco" / "estrai_regole_gioco.py"
    spec = importlib.util.spec_from_file_location("estrai_regole_gioco", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Tabelle(unittest.TestCase):
    def test_conti(self):
        for sistema, n in (("dnd35", 25), ("pf1e", 24)):
            self.assertEqual(len(_dati(sistema)), n, sistema)

    def test_ogni_riga_ha_tante_celle_quante_colonne(self):
        for sistema in ("dnd35", "pf1e"):
            for (cat, nome), t in _dati(sistema).items():
                self.assertIn(cat, ("combattimento", "magia", "esplorazione"))
                self.assertTrue(t["righe"], nome)
                for r in t["righe"]:
                    self.assertEqual(len(r), len(t["colonne"]), f"{sistema} {nome}: {r}")

    def test_le_tabelle_che_servono_ci_sono_in_tutti_e_due(self):
        for sistema in ("dnd35", "pf1e"):
            nomi = {n for _, n in _dati(sistema)}
            for n in ("Actions in Combat", "Attack Roll Modifiers", "Armor Class Modifiers", "Carrying Capacity",
                      "Movement and Distance", "Light Sources and Illumination", "Tactical Speed",
                      "Two-Weapon Fighting Penalties", "Size Modifiers"):
                self.assertIn(n, nomi, f"{sistema}: {n}")

    def test_valori_noti(self):
        for sistema in ("dnd35", "pf1e"):
            d = _dati(sistema)
            tab = d[("esplorazione", "Movement and Distance")]["righe"]
            self.assertIn(["One Minute (Local)", "Walk", "150 ft.", "200 ft.", "300 ft.", "400 ft."], tab)
            self.assertIn("Two-Weapon Fighting Penalties", {n for _, n in d})

    def test_i_gruppi_delle_righe_di_sezione_sono_una_colonna(self):
        t = _dati("pf1e")[("esplorazione", "Mounts and Vehicles")]
        self.assertEqual(t["colonne"][0], "Gruppo")
        self.assertIn(["Ship", "Keelboat (rowed)", "1 mile", "10 miles"], t["righe"])


class Estrattore(unittest.TestCase):
    def test_il_toml_e_quello_che_l_estrattore_produce(self):
        srd, prd = os.environ.get("RS_SRD_CACHE"), os.environ.get("RS_PRD_CACHE")
        if not (srd and prd):
            self.skipTest("cache SRD e PRD non impostate (RS_SRD_CACHE, RS_PRD_CACHE)")
        self.assertEqual(_estrattore().main([srd, prd, "--check"]), 0)


if __name__ == "__main__":
    unittest.main()
