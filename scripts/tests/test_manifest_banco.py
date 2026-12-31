"""R-302: il manifest dei tool si valida con jsonschema e il banco con difetti iniettati non perde nulla."""
from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BANCO = REPO / "plans" / "esperimenti" / "standard-vs-custom-2026-12-21" / "banco_manifest.py"


class TestBancoManifest(unittest.TestCase):
    def test_il_banco_prende_tutti_i_difetti_iniettati(self):
        spec = importlib.util.spec_from_file_location("banco_manifest", BANCO)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        r = mod.conta()
        self.assertTrue(r["base_pulita"])
        self.assertEqual(r["persi"], [], "difetti che validate non vede")
        self.assertEqual(r["presi"], r["difetti"])
        self.assertGreaterEqual(r["difetti"], 22)   # prima di R-302 se ne prendevano 19 su 22


if __name__ == "__main__":
    unittest.main()
