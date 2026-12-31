"""R-292 lotto 16: i 22 domini dell'SRD 3.5 come nomi e numeri."""
from __future__ import annotations

import importlib.util
import os
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NOMI = {"Air", "Animal", "Chaos", "Death", "Destruction", "Earth", "Evil", "Fire", "Good", "Healing", "Knowledge",
        "Law", "Luck", "Magic", "Plant", "Protection", "Strength", "Sun", "Travel", "Trickery", "War", "Water"}


def _domini():
    with open(ROOT / "sistemi" / "dnd35" / "dati" / "domini.toml", "rb") as f:
        return tomllib.load(f)["domini"]


def _estrattore():
    p = ROOT / "plans" / "esperimenti" / "r292-domini-35" / "estrai_domini_35.py"
    spec = importlib.util.spec_from_file_location("estrai_domini_35", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class TestDomini35(unittest.TestCase):
    def test_i_ventidue_domini_dell_srd(self):
        self.assertEqual({d["nome"] for d in _domini()}, NOMI)

    def test_nove_incantesimi_per_dominio(self):
        for d in _domini():
            self.assertEqual(sorted(d["incantesimi"]), [str(i) for i in range(1, 10)], d["nome"])
            self.assertTrue(all(d["incantesimi"].values()), d["nome"])

    def test_il_3_5_dichiara_i_dati(self):
        with open(ROOT / "sistemi" / "dnd35" / "sistema.toml", "rb") as f:
            c = tomllib.load(f)["capacita"]["regole.domini"]
        self.assertEqual(c["dati"], ["sistemi/dnd35/dati/domini.toml"])

    def test_nessuna_descrizione(self):
        for d in _domini():
            self.assertEqual(set(d), {"nome", "tipo", "libro", "incantesimi"}, d["nome"])

    @unittest.skipUnless(os.environ.get("RS_SRD_CACHE"), "serve RS_SRD_CACHE (olimot/srd-v3.5-md)")
    def test_il_file_coincide_con_la_cache(self):
        m = _estrattore()
        dom = m.leggi(Path(os.environ["RS_SRD_CACHE"]))
        self.assertEqual(m.riscontro(dom), [])
        self.assertEqual((ROOT / "sistemi" / "dnd35" / "dati" / "domini.toml").read_text(encoding="utf-8"), m.testo(dom))


if __name__ == "__main__":
    unittest.main()
