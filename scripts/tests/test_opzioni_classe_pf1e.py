"""R-292 lotto 7: archetipi (323), tratti (298) e domini (112) del PRD PF1e come nomi e numeri."""
from __future__ import annotations

import importlib.util
import os
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _dati(nome, chiave):
    with open(ROOT / "sistemi" / "pf1e" / "dati" / f"{nome}.toml", "rb") as f:
        return tomllib.load(f)[chiave]


def _estrattore():
    p = ROOT / "plans" / "esperimenti" / "r292-archetipi-tratti-domini" / "estrai_opzioni_classe.py"
    spec = importlib.util.spec_from_file_location("estrai_opzioni_classe", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Archetipi(unittest.TestCase):
    def test_conti_e_chiavi(self):
        a = _dati("archetipi", "archetipi")
        self.assertEqual(len(a), 323)
        self.assertEqual(len({(x["classe"], x["nome"].lower(), x["libro"]) for x in a}), 323)
        for x in a:
            self.assertFalse(set(x) - {"nome", "classe", "libro", "capacita"}, x["nome"])
            for c in x.get("capacita", []):
                self.assertFalse(set(c) - {"nome", "livello", "sostituisce", "modifica"}, (x["nome"], c))
                for f in c.get("sostituisce", []) + c.get("modifica", []):
                    self.assertLessEqual(len(f), 60)
        self.assertEqual(sum(len(x.get("capacita", [])) for x in a), 1800)

    def test_un_archetipo_noto(self):
        b = next(x for x in _dati("archetipi", "archetipi") if x["nome"] == "Breaker")
        self.assertEqual((b["classe"], b["libro"]), ("barbarian", "apg"))
        self.assertEqual(b["capacita"][0], {"nome": "Destructive", "sostituisce": ["fast movement"]})
        self.assertEqual(b["capacita"][1]["livello"], 3)

    def test_sostituisce_non_porta_valori_ne_connettivi(self):
        for x in _dati("archetipi", "archetipi"):
            for c in x.get("capacita", []):
                for f in c.get("sostituisce", []):
                    self.assertNotRegex(f, r"^[+-]\d", (x["nome"], c["nome"]))
                    self.assertNotRegex(f, r"^as well as\b", (x["nome"], c["nome"]))
                    self.assertNotRegex(f, r"\s[+-]\d+$", (x["nome"], c["nome"]))
        g = next(c for x in _dati("archetipi", "archetipi") for c in x.get("capacita", []) if c["nome"] == "Greater Beastform Mutagen")
        self.assertEqual(g["sostituisce"], ["poison resistance", "poison immunity"])

    def test_le_capacita_in_sezione_entrano_e_gli_elenchi_di_opzioni_no(self):
        b = next(x for x in _dati("archetipi", "archetipi") if x["nome"] == "Beastmorph")    # capacità come «section»
        self.assertEqual([c["nome"] for c in b["capacita"]][:2], ["Beastform Mutagen", "Improved Beastform Mutagen"])
        self.assertNotIn("Discoveries", [c["nome"] for c in b["capacita"]])


class Tratti(unittest.TestCase):
    def test_conti_e_chiavi(self):
        t = _dati("tratti", "tratti")
        self.assertEqual(len(t), 298)
        self.assertEqual(sum(1 for x in t if "bonus" in x), 216)
        for x in t:
            self.assertFalse(set(x) - {"nome", "categoria", "libro", "bonus"}, x["nome"])

    def test_un_tratto_noto(self):
        x = next(x for x in _dati("tratti", "tratti") if x["nome"] == "Anatomist")
        self.assertEqual((x["categoria"], x["bonus"]), ("combat", 1))


class Domini(unittest.TestCase):
    def test_conti(self):
        d = _dati("domini", "domini")
        self.assertEqual(len(d), 112)
        self.assertEqual({t: sum(1 for x in d if x["tipo"] == t) for t in ("dominio", "sottodominio", "dominio del druido")},
                         {"dominio": 33, "sottodominio": 66, "dominio del druido": 13})
        for x in d:
            self.assertTrue(x["incantesimi"], x["nome"])
            self.assertTrue(set(x["incantesimi"]) <= set("123456789"), x["nome"])

    def test_dominio_e_sottodominio_noti(self):
        d = {(x["nome"], x["tipo"]): x for x in _dati("domini", "domini")}
        aria = d[("Air", "dominio")]
        self.assertEqual(aria["incantesimi"]["3"], "gaseous form")
        self.assertEqual(len(aria["incantesimi"]), 9)
        self.assertEqual(aria["poteri"][1], {"nome": "Electricity Resistance", "livello": 6})
        ag = d[("Agathion", "sottodominio")]
        self.assertEqual((ag["dominio_associato"], ag["sostituisce_potere"]), ("Good", "holy lance"))
        self.assertEqual(ag["incantesimi"], {"1": "shield of faith", "3": "tongues", "6": "planar ally"})


class Estrattore(unittest.TestCase):
    def test_il_toml_e_quello_che_l_estrattore_produce(self):
        prd = os.environ.get("RS_PRD_CACHE")
        if not prd:
            self.skipTest("cache del PRD non impostata (RS_PRD_CACHE)")
        e = _estrattore()
        a, t, d, _ = e.costruisci(Path(prd))
        self.assertEqual((len(a), len(t), len(d)), (323, 298, 112))
        self.assertEqual(e.main([prd, "--check"]), 0)


if __name__ == "__main__":
    unittest.main()
