"""R-292 lotto 8: il livello epico del 3.5 (46 incantesimi, 24 semi, 15 classi) e le versioni mitiche di PF1e (276)."""
from __future__ import annotations

import importlib.util
import os
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _epico():
    with open(ROOT / "sistemi" / "dnd35" / "dati" / "epico.toml", "rb") as f:
        return tomllib.load(f)


def _mitici():
    with open(ROOT / "sistemi" / "pf1e" / "dati" / "incantesimi_mitici.toml", "rb") as f:
        return tomllib.load(f)["incantesimi_mitici"]


def _estrattore():
    p = ROOT / "plans" / "esperimenti" / "r292-mitico-epico" / "estrai_mitico_epico.py"
    spec = importlib.util.spec_from_file_location("estrai_mitico_epico", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Epico(unittest.TestCase):
    def test_conti(self):
        d = _epico()
        self.assertEqual((len(d["incantesimi"]), len(d["semi"]), len(d["classi"])), (46, 24, 15))
        self.assertEqual(sum(1 for x in d["incantesimi"] if x["rituale"]), 8)   # 4 nei titoli SRD, 4 dalle errata ELH

    def test_ogni_incantesimo_ha_cd_e_costo_di_sviluppo(self):
        for x in _epico()["incantesimi"]:
            for k in ("cd_spellcraft", "sviluppo_mo", "sviluppo_giorni", "sviluppo_xp", "semi", "fattori_cd"):
                self.assertIn(k, x, x["nome"])
            self.assertTrue(x["semi"], x["nome"])
        for s in _epico()["semi"]:
            self.assertIn("cd_spellcraft", s, s["nome"])

    def test_numeri_noti_dell_srd(self):
        i = {x["nome"]: x for x in _epico()["incantesimi"]}
        a = i["Animus Blast"]
        self.assertEqual((a["cd_spellcraft"], a["sviluppo_mo"], a["sviluppo_giorni"], a["sviluppo_xp"]), (50, 450000, 9, 18000))
        self.assertEqual(a["semi"], [{"nome": "energy", "cd": 19}, {"nome": "animate dead", "cd": 23}])
        self.assertEqual(a["fattori_cd"], [-12, 20])
        raise_island = i["Raise Island"]
        self.assertEqual(raise_island["moltiplicatori_cd"], [5])               # «permanent (x5 DC)»
        self.assertEqual(i["Dire Winter"]["semi"], [{"nome": "energy", "cd": 19}])    # il commento tra parentesi non e' il nome
        self.assertEqual({s["nome"]: s["cd_spellcraft"] for s in _epico()["semi"]}["Afflict"], 14)

    def test_le_classi_epiche(self):
        c = {x["nome"]: x for x in _epico()["classi"]}
        b = c["Epic Barbarian"]
        self.assertEqual((b["dado_vita"], b["punti_abilita"], b["talento_bonus_ogni"], b["talento_bonus_primo"]), (12, 4, 4, 24))
        self.assertEqual(c["Epic Fighter"]["talento_bonus_ogni"], 2)
        self.assertEqual(c["Epic Psychic Warrior"]["talento_bonus_primo"], 21)
        self.assertEqual(len(b["righe"]), 10)                                # dal 21 al 30
        self.assertEqual(c["Epic Monk"]["colonne"], ["Monk Level", "AC Bonus", "Unarmored Speed Bonus", "Special"])
        self.assertIn("Epic Prowess", c["Epic Monk"]["talenti_bonus"])


class ClausoleScuola(unittest.TestCase):
    def test_parentesi_e_quadre_non_si_mescolano(self):
        m = _estrattore()
        self.assertEqual(m._clausole_scuola("Enchantment (Compulsion) [Teleportation] [Mind-Affecting]"),
                         [("Enchantment", "Compulsion", ["Teleportation", "Mind-Affecting"])])
        self.assertEqual(m._clausole_scuola("Necromancy (Death, Evil), Illusion (Figment)"),
                         [("Necromancy", "Death, Evil", []), ("Illusion", "Figment", [])])

    def test_nel_toml_nessun_residuo_di_parentesi(self):
        e = _epico()
        for v in e["incantesimi"]:
            for campo in ("sottoscuola", "scuola"):
                self.assertNotRegex(v.get(campo, ""), r"[()\[\]]", v["nome"])
            for d in v.get("descrittori", []):
                self.assertNotRegex(d, r"[\[\]]", v["nome"])

    def test_i_talenti_bonus_non_portano_prosa(self):
        for c in _epico()["classi"]:
            for t in c.get("talenti_bonus", []):
                self.assertNotIn(". ", t)

    def test_nessun_talento_e_la_fusione_di_due_altri(self):
        # la fonte del Mago scrive «Spell Penetration Spell Stowaway» senza virgola: sono due talenti
        tutti = {t for c in _epico()["classi"] for t in c.get("talenti_bonus", [])}
        for t in tutti:
            for altro in tutti - {t}:
                if t.startswith(altro + " ") and t[len(altro) + 1:] in tutti:
                    self.fail(f"{t!r} e' {altro!r} + {t[len(altro) + 1:]!r}")
        mago = next(c for c in _epico()["classi"] if c["nome"] == "Epic Wizard")["talenti_bonus"]
        self.assertEqual(mago[mago.index("Spell Penetration") + 1], "Spell Stowaway")


class Mitico(unittest.TestCase):
    def test_conti_e_chiavi(self):
        m = _mitici()
        self.assertEqual(len(m), 276)
        self.assertEqual(sum(1 for x in m if "moltiplicatori_tier" in x), 71)
        self.assertEqual(sum(1 for x in m if "usi_di_potere_mitico_max" in x), 4)
        for x in m:
            self.assertFalse(set(x) - {"nome", "moltiplicatori_tier", "usi_di_potere_mitico_max", "aumentato"}, x["nome"])
            self.assertFalse(x["nome"].lower().endswith("mythic"), x["nome"])

    def test_voci_note(self):
        m = {x["nome"]: x for x in _mitici()}
        self.assertEqual(m["Ablative Barrier"]["moltiplicatori_tier"], [0.5, 1])
        self.assertEqual(m["Animate Dead"]["usi_di_potere_mitico_max"], 2)


class Estrattore(unittest.TestCase):
    def test_il_toml_e_quello_che_l_estrattore_produce(self):
        srd, prd = os.environ.get("RS_SRD_CACHE"), os.environ.get("RS_PRD_CACHE")
        if not (srd and prd):
            self.skipTest("cache SRD e PRD non impostate (RS_SRD_CACHE, RS_PRD_CACHE)")
        e = _estrattore()
        inc, semi, cl, mit, _ = e.costruisci(Path(srd), Path(prd))
        self.assertEqual((len(inc), len(semi), len(cl), len(mit)), (46, 24, 15, 276))
        self.assertEqual(e.main([srd, prd, "--check"]), 0)


if __name__ == "__main__":
    unittest.main()
