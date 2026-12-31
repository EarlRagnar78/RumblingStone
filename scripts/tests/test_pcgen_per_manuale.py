"""R-292: i conti per manuale di PCGen (sola lettura) contro le voci del repo."""
import importlib.util
import os
import sys
import tomllib
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
CART = ROOT / "plans" / "esperimenti" / "r292-pcgen-conti"
spec = importlib.util.spec_from_file_location("misura_pcgen", CART / "misura_pcgen_per_manuale.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class TestPcgenPerManuale(unittest.TestCase):
    def test_misura_toml_ha_solo_numeri(self):
        d = tomllib.loads((CART / "misura.toml").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(d), 60)
        for man, r in d.items():
            self.assertEqual(set(r), {"pcgen_talenti", "repo_talenti", "pcgen_classi", "repo_classi"}, man)
            self.assertTrue(all(isinstance(v, int) and v >= 0 for v in r.values()), man)

    def test_repo_conta_per_libro(self):
        rp = mod.conta_repo()
        self.assertGreater(rp["complete mage"]["talenti"], 50)
        self.assertGreater(rp["complete mage"]["classi"], 10)

    def test_alias_dello_stesso_manuale_hanno_una_chiave(self):
        self.assertEqual(mod.chiave("Player's Handbook II"), mod.chiave("players_handbook_2"))
        self.assertEqual(mod.chiave("3.5 Complete Mage"), mod.chiave("complete mage"))
        self.assertEqual(mod.chiave("Players\u2019 Handbook"), "players handbook")
        self.assertNotEqual(mod.chiave("Player's Handbook"), mod.chiave("Player's Handbook II"))

    def test_senza_clone_esce_con_2(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("RS_PCGEN_CACHE", None)
            with mock.patch.object(sys, "argv", ["x"]):
                self.assertEqual(mod.main(), 2)

    @unittest.skipUnless(os.environ.get("RS_PCGEN_CACHE"), "serve RS_PCGEN_CACHE (clone PCGen)")
    def test_misura_coincide_con_il_clone(self):
        with mock.patch.object(sys, "argv", ["x", "--check"]):
            self.assertEqual(mod.main(), 0)


if __name__ == "__main__":
    unittest.main()
