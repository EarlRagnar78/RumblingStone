"""R-292 lotto 20 per PF1e (R-325): le regole di combattimento e di magia scritte in prosa, come nomi e numeri.

Stesso schema del lotto 20 del 3.5: il file generato, l'estrattore con --scrivi e --check, i casi che l'estrattore
deve fermare. I testi d'esempio sono inventati (ADR-0126): hanno la forma delle frasi del PRD, non le sue parole.
La fonte è il Core Rulebook PF1e nella cache del PRD (book-cr.db).
"""
from __future__ import annotations

import importlib.util
import os
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CARTELLA = ROOT / "plans" / "esperimenti" / "r292-regole-prosa"
PRD_DEFAULT = Path("/root/.cache/rumblingstone/srd/PSRD-Data-76ea47846041")
ATTACCHI_ATTESI = ("Aid Another", "Bull Rush", "Charge", "Disarm", "Feint", "Grapple", "Overrun", "Sunder", "Trip",
                   "Throw Splash Weapon", "Mounted Combat", "Two-Weapon Fighting")


def _dati() -> dict:
    with open(ROOT / "sistemi" / "pf1e" / "dati" / "regole_prosa.toml", "rb") as f:
        return tomllib.load(f)


def _estrattore():
    spec = importlib.util.spec_from_file_location("estrai_regole_prosa_pf1e", CARTELLA / "estrai_regole_prosa_pf1e.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _prd_dir() -> Path | None:
    p = Path(os.environ.get("RS_PRD_CACHE", PRD_DEFAULT))
    # os.path.exists, non Path.exists: in CI /root non è leggibile e Path.exists solleva invece di dire no
    return p if os.path.exists(p / "book-cr.db") else None


class Regole(unittest.TestCase):
    def test_dodici_attacchi_speciali_con_i_tre_del_core(self):
        nomi = [a["nome"] for a in _dati()["attacchi_speciali"]]
        self.assertEqual(len(nomi), 12)
        for atteso in ATTACCHI_ATTESI:
            self.assertIn(atteso, nomi)

    def test_valori_attesi_nel_toml(self):
        per_nome = {a["nome"]: a for a in _dati()["attacchi_speciali"]}
        self.assertEqual(per_nome["Aid Another"]["azione"], "standard")
        self.assertEqual(per_nome["Aid Another"]["modificatori"], ["+2", "+2"])
        self.assertEqual(per_nome["Charge"]["azione"], "full-round")
        # il +1 di Charge è il requisito di BAB per estrarre l'arma: non è un modificatore
        self.assertEqual(per_nome["Charge"]["modificatori"], ["+2", "-2"])
        self.assertEqual(per_nome["Feint"]["azione"], "standard")
        self.assertEqual(per_nome["Feint"]["modificatori"], [])
        self.assertEqual(per_nome["Two-Weapon Fighting"]["modificatori"], ["-6", "-10"])
        self.assertTrue(per_nome["Bull Rush"]["testo_cita_aoo"])
        self.assertTrue(per_nome["Trip"]["testo_cita_aoo"])

    def test_modificatori_condizionati_non_sono_nel_dato(self):
        # Bull Rush -4 vale solo per ogni creatura oltre la prima; Grapple -10 (Tie Up) e +4 (Move) valgono solo lì
        per_nome = {a["nome"]: a for a in _dati()["attacchi_speciali"]}
        self.assertEqual(per_nome["Bull Rush"]["modificatori"], [])
        self.assertEqual(per_nome["Grapple"]["modificatori"], [])
        self.assertNotIn("-10", per_nome["Grapple"]["modificatori"])
        self.assertNotIn("+4", per_nome["Grapple"]["modificatori"])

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
        with open(ROOT / "sistemi" / "pf1e" / "sistema.toml", "rb") as f:
            cap = tomllib.load(f)["capacita"]["regole.tabelle_gioco"]
        self.assertIn("sistemi/pf1e/dati/regole_prosa.toml", cap["dati"])

    def test_estrattore_ferma_un_conto_sbagliato(self):
        e = _estrattore()
        d = {"attacchi": [{"nome": "x"}], "magia": {"portate": {"close": {}}, "durate": []}}
        self.assertEqual(len(e.riscontro(d)), 3)

    def test_azione_solo_da_un_capoverso_introduttivo(self):
        e = _estrattore()
        corpi = [("Trip", "<p><b>Zorbex Note:</b> you can make this as a standard action.</p><p>x</p>"),
                 ("Charge", "<p>Glimmer is a special full-round action.</p>")]
        per_nome = {a["nome"]: a for a in e.attacchi_da(corpi)}
        self.assertEqual(per_nome["Trip"]["azione"], "")
        self.assertEqual(per_nome["Charge"]["azione"], "full-round")

    def test_un_modificatore_negato_non_si_conta(self):
        e = _estrattore()
        corpi = [("Disarm", "<p>Fenwick-unarmed attack imposes a &ndash;4 penalty on the attack.</p>"),
                 ("Trip", "<p>You do not take the &ndash;4 penalty here, but you get a +4 bonus.</p>")]
        per_nome = {a["nome"]: a for a in e.attacchi_da(corpi)}
        self.assertEqual(per_nome["Trip"]["modificatori"], ["+4"])  # il -4 negato non conta, il +4 sì
        self.assertEqual(per_nome["Disarm"]["modificatori"], [])

    def test_bab_richiesto_non_e_un_modificatore(self):
        e = _estrattore()
        corpi = [("Charge", "<p>Glimmer is a special full-round action. You get a +2 bonus on the attack roll. "
                            "Draw a tool during a glimmer if your base attack bonus is at least +1.</p>")]
        per_nome = {a["nome"]: a for a in e.attacchi_da(corpi)}
        self.assertEqual(per_nome["Charge"]["modificatori"], ["+2"])

    def test_non_provoca_non_e_provoca(self):
        e = _estrattore()
        corpi = [("Trip", "<p>Zorbex does not provoke an attack of opportunity from the target.</p>"),
                 ("Bull Rush", "<p>Initiating this provokes an attack of opportunity from the target.</p>")]
        per_nome = {a["nome"]: a for a in e.attacchi_da(corpi)}
        self.assertFalse(per_nome["Trip"]["testo_cita_aoo"])
        self.assertTrue(per_nome["Bull Rush"]["testo_cita_aoo"])

    def test_tempi_di_lancio_dalla_sola_sezione_casting_time(self):
        # «1 round» e «1 minute» compaiono anche nelle durate: non devono contare come tempi di lancio
        e = _estrattore()
        corpi = {"Casting Time": "<p>Most gleams have a casting time of 1 standard action.</p>",
                 "Close": "<p>The gleam reaches as far as 25 feet away from you. The maximum range increases by 5 feet for every two full caster levels.</p>",
                 "Medium": "<p>The gleam reaches as far as 100 feet + 10 feet per caster level.</p>",
                 "Long": "<p>The gleam reaches as far as 400 feet + 40 feet per caster level.</p>",
                 "Duration": "<p>1 round/level or 1 minute/level.</p>"}
        self.assertEqual(e.magia_da(corpi)["tempi_di_lancio"], ["standard"])

    def test_portata_illeggibile_da_errore_chiaro(self):
        e = _estrattore()
        with self.assertRaises(ValueError):
            e.magia_da({"Close": "<p>altro</p>", "Medium": "<p>x</p>", "Long": "<p>y</p>", "Casting Time": "", "Duration": ""})

    def test_riscontro_con_la_cache_prd(self):
        prd = _prd_dir()
        if prd is None:
            self.skipTest("cache PRD non trovata (RS_PRD_CACHE)")
        self.assertEqual(_estrattore().main([str(prd), "--check"]), 0)


if __name__ == "__main__":
    unittest.main()
