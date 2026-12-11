"""R-230: le razze dell'Advanced Race Guide entrano nei dati del PF1e senza modificatore di livello."""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from dmcore import sistemi as S  # noqa: E402


class TestMdlPf1e(unittest.TestCase):
    def setUp(self):
        self.d = S.dati("pf1e", "creature.costruzione")["mdl"]

    def test_29_razze_tutte_a_zero(self):
        r = self.d["razze"]
        self.assertEqual(len(r), 29)
        self.assertTrue(all(x["mdl"] == 0 for x in r.values()))
        self.assertEqual((r["aasimar"]["tipo"], r["drow"]["tipo"]), ("outsider", "humanoid"))

    def test_ogni_razza_ha_il_nome_e_i_dati_di_velocita_e_linguaggi(self):
        r = self.d["razze"]
        self.assertEqual(set(r), set(self.d["nomi"]))
        mv = S.dati("pf1e", "creature.costruzione")["movimento"]["razze"]
        self.assertEqual(sorted(set(r) - set(mv)), [])  # R-252: lo svirfneblin ha 20 dalla scheda di razza

    def test_nomi(self):
        n = self.d["nomi"]
        self.assertTrue(re.fullmatch(n["orc"], "orc"))
        self.assertFalse(re.search(n["orc"], "half-orc"))
        self.assertTrue(re.fullmatch(n["gillman"], "gillmen"))

    def test_il_3_5_non_cambia(self):
        self.assertEqual(len(S.dati("dnd35", "creature.costruzione")["mdl"]["razze"]), 10)


if __name__ == "__main__":
    unittest.main()
