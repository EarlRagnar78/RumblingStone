"""R-218: creature base di dndtools a una fonte sola, e la razza scritta dove il repo la dice."""
from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from dmcore import creature_base as CB  # noqa: E402


class TestCreatureDiDndtools(unittest.TestCase):
    def test_il_mind_flayer_ha_i_numeri_della_pagina(self):
        m = CB.creatura("mind flayer")
        self.assertEqual((m["taglia"], m["tipo"], m["dv"], m["dado"], m["naturale"], m["mdl"], m["gs"]),
                         ("Medium", "aberration", 8, 8, 3, 7, 8))
        self.assertEqual(m["attacchi"]["tentacle"], {"dado": "1d4", "n": 4})
        self.assertIn("srd.dndtools.org", m["fonte"])

    def test_illithid_e_un_mind_flayer(self):
        self.assertIn(("illithid", "mind flayer"), CB._nomi("dnd35"))

    def test_una_voce_dell_srd_del_repo_vince(self):
        self.assertEqual(CB.creatura("ogre")["fonte"], "monsters-o-r.md")

    def test_ogni_voce_di_dndtools_dichiara_la_sua_pagina(self):
        for nome, v in CB.tabella("dnd35").items():
            if v["fonte"].split(" ")[0] == "srd.dndtools.org":
                self.assertRegex(v["fonte"], r"\.html$", nome)


class TestZarim(unittest.TestCase):
    def test_zarim_non_ha_piu_il_grado_di_sfida_non_verificabile(self):
        p = next((ROOT / "Bestiario").rglob("zarim-illithid-luogotenente-cr12.md"))
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "verifica_scheda.py"), str(p), "--json"],
                           capture_output=True, text=True, check=False)
        import json
        d = json.loads(r.stdout)
        self.assertEqual(d["violazioni"], [])
        self.assertEqual([n for n in d["non_verificabili"] if n["regola"] == "numero.gs"], [])


if __name__ == "__main__":
    unittest.main()
