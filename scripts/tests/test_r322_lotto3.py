"""R-322, lotto 3: il grado di sfida di un druido in forma selvatica (SRD: la forma
alternativa conserva livelli e privilegi di classe, e il grado di un personaggio viene dai livelli), e le razze che restano non verificabili col loro motivo."""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from dmcore import gs as G  # noqa: E402


def _verifica(percorso: str) -> dict:
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "verifica_scheda.py"),
                       str(ROOT / percorso), "--json"], capture_output=True, text=True, check=False)
    return json.loads(r.stdout)


class TestForma_selvatica(unittest.TestCase):
    def test_il_druido_in_forma_d_orso_ha_il_grado_dei_suoi_livelli(self):
        d = _verifica("Bestiario/png/druid-bear-ally-cr12.md")
        self.assertEqual(d["violazioni"], [])
        self.assertEqual([n for n in d["non_verificabili"] if n["regola"] == "numero.gs"], [])

    def test_la_forma_non_cambia_il_grado_di_sfida(self):
        livelli = {"druid": 10, "barbarian": 2}
        import tomllib
        tab = tomllib.loads((ROOT / "sistemi/dnd35/dati/gs.toml").read_text(encoding="utf-8"))["gs"]
        r = G.atteso(livelli, 0, None, "Large animal (forma selvatica: orso bruno), Druido 10 / Barbaro 2", tab)
        self.assertNotIn("perche", r)
        self.assertEqual(r["min"], r["max"])
        self.assertEqual(r["min"], 12)

    def test_senza_livelli_da_druido_o_con_razza_fuori_fonte_non_vale(self):
        import tomllib
        tab = tomllib.loads((ROOT / "sistemi/dnd35/dati/gs.toml").read_text(encoding="utf-8"))["gs"]
        for livelli, dove in (({"fighter": 5}, "Large animal (forma selvatica: lupo), Guerriero 5"),
                              ({"druid": 6}, "Medium orog (forma selvatica: lupo), Druido 6")):
            r = G.atteso(livelli, 0, None, dove, tab)
            self.assertIn("perche", r, dove)

    def test_nel_pf1e_vale_lo_scarto_dei_livelli_da_pg(self):
        """PF1e: chi ha livelli da PG ha grado «livelli − 1», anche in forma selvatica."""
        import tomllib
        tab = tomllib.loads((ROOT / "sistemi/pf1e/dati/gs.toml").read_text(encoding="utf-8"))["gs"]
        r = G.atteso({"druid": 12}, 0, None, "Large animal (forma selvatica: orso bruno), Druido 12", tab)
        self.assertEqual(r.get("min"), 11, r)

    def test_le_razze_senza_regola_restano_non_verificabili(self):
        for p in ("Bestiario/mostri/githyanki-warrior3-cr4.md", "Bestiario/mostri/orog-guardia-nera-guerriero6-cr7.md"):
            d = _verifica(p)
            self.assertEqual(d["violazioni"], [], p)
            self.assertTrue(any(n["regola"] == "numero.gs" for n in d["non_verificabili"]), p)


if __name__ == "__main__":
    unittest.main()
