"""R-407: capacità dei cammini, universali e di base, e oggetti mitici di PF1e, per nome e numeri."""
from __future__ import annotations

import contextlib
import importlib.util
import io
import os
import sys
import tomllib
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import regola_consulta as cli  # noqa: E402

DATI = ROOT / "sistemi" / "pf1e" / "dati" / "mitico_cammini.toml"
CAMMINI = {"Archmage", "Champion", "Guardian", "Hierophant", "Marshal", "Trickster"}


def _dati():
    return tomllib.loads(DATI.read_text(encoding="utf-8"))


def _corre(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        rc = cli.main(list(argv))
    return rc, out.getvalue()


class Capacita(unittest.TestCase):
    def test_conti_per_cammino(self):
        conti = Counter(x["cammino"] for x in _dati()["capacita_mitiche"])
        self.assertEqual(set(conti), CAMMINI | {"universale", "base"})
        self.assertEqual(dict(conti), {"Archmage": 47, "Champion": 51, "Guardian": 49, "Hierophant": 46,
                                       "Marshal": 54, "Trickster": 53, "universale": 29, "base": 10})

    def test_ogni_voce_ha_solo_nome_cammino_tier_e_tipo(self):
        for x in _dati()["capacita_mitiche"]:
            self.assertEqual(set(x) - {"tipo", "scelta"}, {"nome", "cammino", "tier"}, x["nome"])
            self.assertIn(x["tier"], range(1, 11), x["nome"])

    def test_voci_note(self):
        v = {(x["cammino"], x["nome"]): x for x in _dati()["capacita_mitiche"]}
        self.assertEqual(v["Archmage", "Abundant Casting"]["tier"], 1)
        self.assertEqual(v["Archmage", "Arcane Surge"]["scelta"], "Archmage Arcana")
        self.assertEqual(v["universale", "Pure Body"]["tier"], 3)
        self.assertEqual(v["base", "Amazing Initiative"]["tier"], 2)
        self.assertEqual(v["base", "Legendary Hero"]["tier"], 10)
        self.assertEqual(v["Archmage", "True Archmage"]["tier"], 10)


class Oggetti(unittest.TestCase):
    def test_104_oggetti_con_categoria(self):
        o = _dati()["oggetti_mitici"]
        self.assertEqual(len(o), 104)
        conti = Counter(x["categoria"] for x in o)
        self.assertEqual((conti["artefatto minore"], conti["artefatto maggiore"]), (16, 13))
        self.assertEqual(conti["capacità speciale di arma"], 5)

    def test_numeri_scritti(self):
        o = {x["nome"]: x for x in _dati()["oggetti_mitici"]}
        a = o["Bastion of the Inheritor"]
        self.assertEqual((a["livello_incantatore"], a["prezzo_mo"], a["costo_mo"], a["slot"]),
                         (5, 22170, 11170, "shield"))
        self.assertEqual(o["Deflecting"]["bonus_equivalente"], 3)
        self.assertEqual(o["Sacrosanct"]["sovrapprezzo_mo"], 5000)
        self.assertNotIn("prezzo_mo", o["Aegis"])


class Lettore(unittest.TestCase):
    def test_regola_mitico_mostra_capacita_e_oggetti(self):
        rc, out = _corre("mitico", "Abundant Casting", "--sistema", "pf1e")
        self.assertEqual(rc, 0)
        self.assertIn("cammino: Archmage", out)
        rc, out = _corre("mitico", "Ambrosia", "--sistema", "pf1e")
        self.assertEqual(rc, 0)
        self.assertIn("prezzo_mo: 10000", out)
        rc, out = _corre("mitico", "--sistema", "pf1e")
        self.assertIn("capacita_mitiche", out)
        self.assertIn("incantesimi_mitici", out)


class Estrattore(unittest.TestCase):
    def test_il_toml_e_quello_che_l_estrattore_produce(self):
        prd = os.environ.get("RS_PRD_CACHE")
        if not prd:
            self.skipTest("cache PRD non impostata (RS_PRD_CACHE)")
        p = ROOT / "plans" / "esperimenti" / "r407-mitico-cammini" / "estrai_mitico_cammini.py"
        spec = importlib.util.spec_from_file_location("estrai_mitico_cammini", p)
        e = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(e)
        self.assertEqual(e.main([prd, "--check"]), 0)


if __name__ == "__main__":
    unittest.main()
