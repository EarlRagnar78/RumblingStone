"""R-297: lo strumento di consultazione è nel manifest con `sistema.capacita` per tutte le capacità che legge."""
from __future__ import annotations

import json
import sys
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from dmcore import consulta_regole as c  # noqa: E402
from dmcore import esecutore, sistemi  # noqa: E402
import tools_manifest  # noqa: E402


def _tool() -> dict:
    m = json.loads((ROOT / "scripts" / "tools.manifest.json").read_text(encoding="utf-8"))
    return next(t for t in m["tools"] if t["id"] == "regola_consulta")


class Manifest(unittest.TestCase):
    def test_il_manifest_dichiara_tutte_le_capacita_che_lo_strumento_legge(self):
        self.assertEqual(sorted(_tool()["sistema"]["capacita"]), sorted(c.CAPACITA.values()))

    def test_le_capacita_dichiarate_stanno_nel_catalogo(self):
        cat = tomllib.loads((ROOT / "sistemi" / "catalogo.toml").read_text(encoding="utf-8"))["capacita"]
        for x in _tool()["sistema"]["capacita"]:
            self.assertIn(x, cat)

    def test_e_in_sola_lettura_e_parte_dall_esecutore(self):
        t = _tool()
        se = t["side_effects"]
        self.assertFalse(se["writes_canon"] or se["git_commit"] or se["network"])
        self.assertTrue(tools_manifest.mcp_eseguibile(t))
        self.assertFalse(esecutore.scrive(t))
        self.assertIn("regola_consulta", esecutore.carica())

    def test_i_codici_di_uscita_del_manifest_sono_quelli_del_comando(self):
        self.assertEqual(set(_tool()["exit_codes"]), {"0", "1", "2", "3"})
        self.assertIn("supportata", _tool()["exit_codes"]["3"])

    def test_gli_argomenti_sono_quelli_del_comando_e_le_scelte_sono_vere(self):
        a = {x["name"]: x for x in _tool()["args"]}
        self.assertEqual(list(a), ["capacita", "chiave", "--sistema", "--json"])
        self.assertEqual(a["capacita"]["choices"], list(c.CAPACITA))
        self.assertEqual(sorted(a["--sistema"]["choices"]),
                         sorted(s for s in sistemi.carica()[2] if s != "d20"))
        self.assertFalse(a["capacita"]["required"])

    def test_la_riga_di_comando_dell_esecutore_e_quella_di_regola_consulta(self):
        t = esecutore.carica()["regola_consulta"]
        argv = esecutore.costruisci(t, {"capacita": "trappole", "chiave": "basic arrow", "sistema": "pf1e"})
        self.assertEqual(argv[1:], [str(ROOT / "scripts" / "regola_consulta.py"),
                                    "--sistema=pf1e", "--", "trappole", "basic arrow"])

    def test_il_cancello_dei_sistemi_e_il_manifest_tornano(self):
        self.assertEqual(sistemi.problemi(), [])
        self.assertEqual(tools_manifest.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()
