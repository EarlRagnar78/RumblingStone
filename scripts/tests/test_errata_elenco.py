"""L'elenco delle errata raggiungibili è nel repo (ADR-0206, R-434)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import errata_srd as E  # noqa: E402


class Elenco(unittest.TestCase):
    def test_ogni_documento_ha_edizione_data_e_stato(self):
        documenti = E.elenco(ROOT)["documenti"]
        self.assertEqual(len(documenti), 53)
        for d in documenti:
            self.assertIn(d["edizione"], {"3.0", "3.5", "d20 modern"}, d["file"])
            self.assertIn(d["stato"], {"confrontato", "da confrontare", "contesto"}, d["file"])
            self.assertTrue(d["data"], d["file"])

    def test_ogni_correzione_cita_un_documento_confrontato(self):
        elenco = E.elenco(ROOT)
        confrontati = {d["file"] for d in elenco["documenti"] if d["stato"] == "confrontato"}
        for c in elenco["correzioni"]:
            self.assertIn(c["documento"], confrontati, c["pagina"])


if __name__ == "__main__":
    unittest.main()
