"""R-292 lotto 7: archetipi (323), tratti (298) e domini (115) del PRD PF1e come nomi e numeri."""
from __future__ import annotations

import importlib.util
import os
import re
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
                self.assertFalse(set(c) - {"nome", "livello", "sostituisce", "modifica", "lista_nuova"}, (x["nome"], c))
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
        self.assertEqual(sum(1 for x in t if "bonus" in x), 232)
        for x in t:
            self.assertFalse(set(x) - {"nome", "categoria", "libro", "bonus", "tipo_bonus", "motivo", "valore", "opzioni"}, x["nome"])

    def test_un_tratto_noto(self):
        x = next(x for x in _dati("tratti", "tratti") if x["nome"] == "Anatomist")
        self.assertEqual((x["categoria"], x["bonus"]), ("combat", 1))


class Residui(unittest.TestCase):
    """R-397: ogni tratto ha un numero di bonus o un motivo; nessun pezzo di elenco di livelli in `sostituisce`."""

    def test_tratti_senza_bonus_hanno_un_motivo(self):
        t = _dati("tratti", "tratti")
        muti = [(x["libro"], x["nome"]) for x in t if "bonus" not in x and not x.get("motivo")]
        self.assertEqual(muti, [])
        self.assertEqual([x["nome"] for x in t if "bonus" in x and "motivo" in x], [])

    def test_tratti_senza_bonus_portano_il_numero_del_prd(self):
        t = {(x["nome"], x["libro"]): x for x in _dati("tratti", "tratti")}
        self.assertEqual(t[("Dirty Fighter", "apg")]["bonus"], 1)
        self.assertEqual(t[("Kin Guardian", "ucampaign")]["bonus"], 2)
        self.assertEqual((t[("Evasive Sting", "ucampaign")]["bonus"], t[("Evasive Sting", "ucampaign")]["tipo_bonus"]), (1, "dodge"))
        self.assertEqual(t[("Ease of Faith", "apg")]["bonus"], 1)
        self.assertEqual(t[("Rich Parents", "apg")]["valore"], 900)
        self.assertEqual(t[("Air-Touched", "ucampaign")]["valore"], 1)
        self.assertNotIn("valore", t[("Killer", "apg")])                      # il PRD non scrive un numero
        self.assertEqual({o["nome"]: o["bonus"] for o in t[("Outlander", "apg")]["opzioni"]},
                         {"Lore Seeker": 1, "Exile": 2, "Missionary": 1})

    def test_outlander_porta_anche_l_effetto_sugli_incantesimi(self):
        t = next(x for x in _dati("tratti", "tratti") if x["nome"] == "Outlander")
        o = {v["nome"]: v for v in t["opzioni"]}
        for nome in ("Lore Seeker", "Missionary"):
            self.assertEqual(o[nome], {"nome": nome, "bonus": 1, "incantesimi_scelti": 3,
                                       "livello_incantatore": 1, "cd": 1})
        self.assertEqual(o["Exile"], {"nome": "Exile", "bonus": 2})

    def test_la_lista_nuova_non_va_persa(self):
        a = _dati("archetipi", "archetipi")
        def lista(arc, cap):
            return next(c for x in a if x["nome"] == arc for c in x["capacita"] if c["nome"] == cap)["lista_nuova"]
        g = lista("Gravewalker", "Spells")
        self.assertEqual([(v["livello"], v["nome"]) for v in g],
                         [(4, "command undead"), (6, "animate dead"), (12, "create undead"),
                          (14, "control undead"), (16, "create greater undead")])
        s = lista("Sea Witch", "Spells")
        self.assertEqual([v["livello"] for v in s], [2, 4, 6, 8, 10, 12, 14, 16, 18])
        self.assertEqual((s[0]["nome"], s[-1]["nome"]), ("touch of sea", "tsunami"))
        f = lista("Flowing Monk", "Bonus Feat")
        self.assertEqual([v["nome"] for v in f if "livello" not in v],
                         ["Agile Maneuvers", "Combat Reflexes", "Deflect Arrows", "Dodge", "Improved Reposition",
                          "Improved Trip", "Nimble Moves", "Weapon Finesse"])
        self.assertEqual([sum(v.get("livello") == n for v in f) for n in (6, 10)], [8, 5])
        self.assertIn({"nome": "In Harm's Way", "livello": 10}, f)
        self.assertEqual(sum("lista_nuova" in c for x in a for c in x.get("capacita", [])), 3)

    def test_frammenti_di_livello_non_stanno_in_sostituisce(self):
        solo_livello = r"^(\d+(st|nd|rd|th)-?([\s-]levels?)?$|\d+(st|nd|rd|th)- |every \w+ levels)"
        troncato = r"(\b\d+(st|nd|rd|th)-?|'s \d+(st|nd|rd|th)-level|lv [\d/]+s\b.*)$"
        rotti = [(x["nome"], c["nome"], f) for x in _dati("archetipi", "archetipi") for c in x.get("capacita", [])
                 for k in ("sostituisce", "modifica") for f in c.get(k, [])
                 if re.search(solo_livello, f) or re.search(troncato, f)]
        self.assertEqual(rotti, [])

    def test_frammenti_di_livello_i_livelli_restano_nella_voce(self):
        a = _dati("archetipi", "archetipi")
        def voce(arc, cap):
            return next(c for x in a if x["nome"] == arc for c in x["capacita"] if c["nome"] == cap)["sostituisce"]
        self.assertEqual(voce("Blade Adept", "Sword Bond"), ["arcanist exploits gained at lv 1/9"])
        self.assertEqual(voce("Blood Arcanist", "Bloodline"), ["arcanist exploits gained at lv 1/3/9/15", "magical supremacy"])
        self.assertEqual(voce("Gun Tank", "Armor Training"), ["bonus feats the gunslinger gains at 4th level (+every four)"])
        self.assertEqual(voce("Sea Witch", "Spells"), ["some of her patron spells"])


class Domini(unittest.TestCase):
    def test_conti(self):
        d = _dati("domini", "domini")
        self.assertEqual(len(d), 115)
        self.assertEqual({t: sum(1 for x in d if x["tipo"] == t) for t in ("dominio", "sottodominio", "dominio del druido")},
                         {"dominio": 34, "sottodominio": 68, "dominio del druido": 13})
        for x in d:
            self.assertTrue(x["incantesimi"], x["nome"])
            self.assertTrue(set(x["incantesimi"]) <= set("123456789"), x["nome"])

    def test_un_nome_d_incantesimo_non_si_spezza_al_corsivo(self):
        d = {(x["nome"], x["tipo"]): x for x in _dati("domini", "domini")}
        self.assertEqual(d[("Void", "dominio")]["incantesimi"]["9"], "interplanetary teleport")

    def test_un_nome_d_incantesimo_non_porta_il_livello_ne_la_nota(self):
        rotti = [(x["nome"], n) for x in _dati("domini", "domini") for n in x["incantesimi"].values()
                 if re.search(r"^level\b|\*", n)]
        self.assertEqual(rotti, [])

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
        self.assertEqual((len(a), len(t), len(d)), (323, 298, 115))
        self.assertEqual(e.main([prd, "--check"]), 0)


if __name__ == "__main__":
    unittest.main()
