"""verifica_talenti: i gradi di abilità e i prerequisiti PCGen si leggono dal .pcg del repo (R-322, lotto 4).

Tre cose:
- i gradi in Ride del goblin worg raider (Mounted Archery, Mounted Combat) si leggono dall'export PCGen
  citato in testa alla scheda, e chiudono il prerequisito solo se positivi;
- PRECLASS e PREDEITY dell'Iniziato della Natura di Avarthel si giudicano con i livelli di classe e la
  divinità del .pcg; PREMULT annidati restano non verificabili (la regola regionale non è letta);
- il gnoll, senza export PCGen nel repo, resta non verificabile: nessun numero inventato.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))

import verifica_talenti as V  # noqa: E402

GOBLIN = REPO / "Bestiario/mostri/goblin-worg-raider-ftr5-cr5.md"
AVARTHEL = REPO / "Bestiario/png/avarthel-druido-cr9.md"
GNOLL = REPO / "Bestiario/mostri/gnoll-hyenodon-rider-cr4.md"


class GradiEPrerequisitiPcgen(unittest.TestCase):
    def test_goblin_ride_si_legge_dal_pcg(self):
        f = V.leggi(GOBLIN)
        self.assertIsNotNone(f["pcgen"])
        self.assertGreaterEqual(f["pcgen"]["gradi"]["ride"], 1)

    def test_testo_senza_citazione_pcgen_non_ha_fatti(self):
        self.assertIsNone(V.leggi_pcgen("# Scheda senza fonte PCGen\nTalenti: Tiro Ravvicinato"))

    def test_preclass_giudica_il_livello_di_classe(self):
        pc = {"gradi": {}, "divinita": "Silvanus"}
        self.assertTrue(V.giudica_pcgen("PRECLASS:1,Cleric=5,Druid=5", pc, {"druid": 9})[0])
        self.assertFalse(V.giudica_pcgen("PRECLASS:1,Cleric=5,Druid=5", pc, {"druid": 4})[0])

    def test_predeity_giudica_la_divinita(self):
        pc = {"gradi": {}, "divinita": "Silvanus"}
        self.assertTrue(V.giudica_pcgen("PREDEITY:1,Eldath,Mielikki,Silvanus", pc, {})[0])
        self.assertFalse(V.giudica_pcgen("PREDEITY:1,Tyr", pc, {})[0])

    def test_premult_annidato_non_si_giudica(self):
        pc = {"gradi": {}, "divinita": "Silvanus"}
        self.assertIsNone(V.giudica_pcgen("PREMULT:1,[!PREABILITY:1,CATEGORY=FEAT,TYPE=Regional]", pc, {}))

    def test_premult_razza_e_regione_si_giudicano_dal_pcg(self):
        # R-322 lotto 6: PREMULT annidato con PRERACE e PREREGION (Strong Soul, PGF): Mezzelfo di Dalelands
        pc = {"gradi": {}, "divinita": None, "razza": "Half-Elf", "regione": "Dalelands"}
        riga = ("PREMULT:1,[PREMULT:2,[PRERACE:1,Dwarf],[PREREGION:Oldonnar]],"
                "[PREMULT:2,[PRERACE:1,Half-Elf],[PREREGION:Dambrath],[PREREGION:Dalelands],[PREREGION:Silverymoon]]")
        esito = V.giudica_pcgen(riga, pc, {})
        self.assertIsNotNone(esito)
        self.assertTrue(esito[0])

    def test_premult_razza_e_regione_violati_si_dicono(self):
        pc = {"gradi": {}, "divinita": None, "razza": "Human", "regione": "Shadowdale"}
        riga = "PREMULT:1,[PREMULT:2,[PRERACE:1,Human],[PREREGION:Moonshae Isles]]"
        esito = V.giudica_pcgen(riga, pc, {})
        self.assertIsNotNone(esito)
        self.assertFalse(esito[0])

    def test_premult_con_preabiltiy_resta_non_giudicato(self):
        pc = {"gradi": {}, "divinita": None, "razza": "Half-Elf", "regione": "Dalelands"}
        self.assertIsNone(V.giudica_pcgen("PREMULT:1,[!PREABILITY:1,CATEGORY=FEAT,TYPE=Regional]", pc, {}))

    def test_avarthel_pcg_dice_razza_e_regione(self):
        f = V.leggi(AVARTHEL)
        self.assertEqual(f["pcgen"]["razza"], "Half-Elf")
        self.assertEqual(f["pcgen"]["regione"], "Dalelands")

    def test_goblin_ride_chiude_i_due_talenti_senza_violazioni(self):
        f = V.leggi(GOBLIN)
        viol, nv = V.verifica(f)
        self.assertEqual([v for v in viol if v["regola"] == "gradi"], [])
        self.assertEqual([n for n in nv if n["regola"] == "gradi"], [])

    def test_avarthel_iniziato_della_natura_chiuso_strong_soul_resta(self):
        f = V.leggi(AVARTHEL)
        viol, nv = V.verifica(f)
        ini = [n for n in nv if n["talento"] == "Initiate of Nature"]
        self.assertEqual(ini, [])
        strong = [n for n in nv if n["talento"] == "Strong Soul"]
        # la riga con la regione (Dalelands) si chiude; resta quella con PREABILITY (talento regionale)
        self.assertEqual(len(strong), 1)
        self.assertIn("PREABILITY", strong[0]["atteso"])

    def test_pcg_con_livelli_diversi_dalla_scheda_non_vale(self):
        f = V.leggi(GOBLIN)
        f["pcgen"] = dict(f["pcgen"], classi={"fighter": 3})
        _, nv = V.verifica(f)
        self.assertTrue(any(n["regola"] == "gradi" and n["talento"] == "Mounted Combat" for n in nv))

    def test_gradi_righe_doppie_si_sommano_e_preranks_non_conta(self):
        g = V.gradi_pcgen(["SKILL:Ride|CLASSBOUGHT:[CLASS:Fighter|RANKS:2.0]",
                           "SKILL:Ride|CLASSBOUGHT:[CLASS:Rogue|RANKS:1.5]",
                           "SKILL:Climb|PRERANKS:1,Climb"])
        self.assertEqual(g, {"ride": 3.5})

    def test_gnoll_senza_pcg_resta_non_verificabile(self):
        f = V.leggi(GNOLL)
        self.assertIsNone(f["pcgen"])
        viol, nv = V.verifica(f)
        self.assertTrue(any(n["regola"] == "gradi" and n["talento"] == "Mounted Combat" for n in nv))


if __name__ == "__main__":
    unittest.main()
