"""R-292 lotto 20: le regole di combattimento e di magia scritte in prosa, come nomi e numeri (3.5)."""
from __future__ import annotations

import importlib.util
import os
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CARTELLA = ROOT / "plans" / "esperimenti" / "r292-regole-prosa"


def _dati() -> dict:
    with open(ROOT / "sistemi" / "dnd35" / "dati" / "regole_prosa.toml", "rb") as f:
        return tomllib.load(f)


def _estrattore():
    spec = importlib.util.spec_from_file_location("estrai_regole_prosa_35", CARTELLA / "estrai_regole_prosa_35.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Regole(unittest.TestCase):
    def test_tredici_attacchi_speciali(self):
        nomi = [a["nome"] for a in _dati()["attacchi_speciali"]]
        self.assertEqual(len(nomi), 13)
        for atteso in ("Aid Another", "Bull Rush", "Charge", "Disarm", "Feint", "Grapple", "Overrun", "Sunder", "Trip"):
            self.assertIn(atteso, nomi)

    def test_valori_attesi_nel_toml_letti_a_mano_sul_testo(self):
        per_nome = {a["nome"]: a for a in _dati()["attacchi_speciali"]}
        self.assertEqual(per_nome["Aid Another"]["azione"], "standard")
        self.assertEqual(per_nome["Aid Another"]["modificatori"], ["+2", "+2"])
        self.assertEqual(per_nome["Charge"]["azione"], "full-round")
        self.assertEqual(per_nome["Charge"]["modificatori"][:2], ["+2", "-2"])
        self.assertEqual(per_nome["Bull Rush"]["modificatori"][:3], ["+4", "-4", "+2"])
        self.assertEqual(per_nome["Feint"]["azione"], "standard")
        self.assertTrue(per_nome["Bull Rush"]["testo_cita_aoo"])

    def test_portate_attese_nel_toml(self):
        p = _dati()["portate"]
        self.assertEqual((p["close"]["base_piedi"], p["close"]["piedi_per_incremento"], p["close"]["livelli_per_incremento"]), (25, 5, 2))
        self.assertEqual((p["medium"]["base_piedi"], p["medium"]["piedi_per_incremento"]), (100, 10))
        self.assertEqual((p["long"]["base_piedi"], p["long"]["piedi_per_incremento"]), (400, 40))

    def test_durate_bersagli_e_tempi(self):
        m = _dati()["magia"]
        for d in ("Instantaneous", "Permanent", "Concentration"):
            self.assertIn(d, m["durate"])
        self.assertEqual(m["bersagli"], ["Target or Targets", "Effect", "Area", "Line of Effect"])
        self.assertIn("standard", m["tempi_di_lancio"])

    def test_la_capacita_dichiara_il_file(self):
        with open(ROOT / "sistemi" / "dnd35" / "sistema.toml", "rb") as f:
            cap = tomllib.load(f)["capacita"]["regole.tabelle_gioco"]
        self.assertIn("sistemi/dnd35/dati/regole_prosa.toml", cap["dati"])

    def test_estrattore_ferma_un_conto_sbagliato(self):
        e = _estrattore()
        d = {"attacchi": [{"nome": "x"}], "magia": {"portate": {"close": {}}, "durate": []}}
        self.assertEqual(len(e.riscontro(d)), 3)

    def test_azione_solo_da_un_capoverso_introduttivo(self):
        # Mounted Combat comincia con una regola etichettata («Horses in Combat»), non con una frase sull'attacco:
        # il «move action» che cita è quello della prova di Ride, non l'azione dell'attacco.
        e = _estrattore()
        testo = ("x\n## Special Attacks\n\n### Mounted Combat\n\n**Horses in Combat:** you must make a Ride check as a move action.\n\n"
                 "### Charge\n\nCharging is a special full-round action.\n\n## Altro\n")
        per_nome = {a["nome"]: a for a in e.attacchi(testo)}
        self.assertEqual(per_nome["Mounted Combat"]["azione"], "")
        self.assertEqual(per_nome["Charge"]["azione"], "full-round")

    def test_un_modificatore_negato_non_si_conta(self):
        e = _estrattore()
        testo = ("x\n## Special Attacks\n\n### Throw Splash Weapon\n\nThrown weapons require no proficiency, so you don\u2019t take the \u20134 "
                 "nonproficiency penalty. Aim at AC 5, splash within 5 feet.\n\n### Trip\n\nYou get a +4 bonus, a \u20134 penalty.\n\n## Altro\n")
        per_nome = {a["nome"]: a for a in e.attacchi(testo)}
        self.assertEqual(per_nome["Throw Splash Weapon"]["modificatori"], [])
        self.assertEqual(per_nome["Trip"]["modificatori"], ["+4", "-4"])

    def test_tempi_di_lancio_dalla_sola_sezione_casting_time(self):
        # «1 round» e «1 minute» compaiono anche in Duration: non devono contare come tempi di lancio
        e = _estrattore()
        testo = ("### Casting Time\n\nMost spells have a casting time of 1 standard action.\n\n### Range\n\n"
                 "**Close:** The spell reaches as far as 25 feet away from you. The maximum range increases by 5 feet for every two full caster levels.\n"
                 "**Medium:** The spell reaches as far as 100 feet + 10 feet per caster level.\n"
                 "**Long:** The spell reaches as far as 400 feet + 40 feet per caster level.\n\n### Aiming a Spell\n\n**Effect:** x\n\n"
                 "### Duration\n\n**Timed Durations:** 1 round/level or 1 minute/level, 1 free action.\n\n### Saving Throw\n")
        self.assertEqual(e.magia(testo)["tempi_di_lancio"], ["standard"])

    def test_portata_illeggibile_da_errore_chiaro(self):
        e = _estrattore()
        with self.assertRaises(ValueError):
            e.magia("### Range\n\n**Close:** altro\n### Aiming a Spell\n### Duration\n### Saving Throw\n")

    def test_riscontro_con_la_cache_srd(self):
        srd = os.environ.get("RS_SRD_CACHE")
        if not srd:
            self.skipTest("cache SRD non impostata (RS_SRD_CACHE)")
        self.assertEqual(_estrattore().main([srd, "--check"]), 0)


if __name__ == "__main__":
    unittest.main()
