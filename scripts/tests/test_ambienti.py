"""R-292 lotto 6: ambienti e pericoli dell'SRD 3.5 (16 tabelle, 62 pericoli) e del PRD PF1e (16 tabelle, 50 pericoli)."""
from __future__ import annotations

import importlib.util
import os
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHIAVI_AMMESSE = {
    "nome", "effetto", "cr", "zona", "per", "tipo_danno", "danno", "danno_max", "danno_cos", "danno_cos_secondo",
    "danno_immersione", "danno_non_letale", "danno_oltre", "danno_rocce", "danno_legno_metallo", "danno_incosciente",
    "ts", "ts_riduce", "cd", "cd_per_prova", "cd_base", "cd_per_livello_incantesimo", "cd_per_50_piedi", "cd_calma",
    "cd_mossa", "cd_tempesta", "cd_avvistare", "cd_udire", "cd_nuoto_mosso", "cd_nuoto_rapide", "prova", "sotto_f",
    "sopra_f", "ogni_minuti", "ogni_round", "dopo_minuti", "dopo_round", "frazione_danno", "mod_ts", "mod_ca",
    "mod_prove", "mod_cd_prove", "manca_pct", "costo_movimento", "round_di_fila", "round_per_cos", "senza_giorni",
    "piu_ore_per_cos", "ore_aria", "camera_piedi", "per_piedi", "per_libbre", "caduta_min_piedi", "acqua_min_piedi",
    "acqua_min_piedi_ogni_30", "nessun_danno_piedi", "non_letali_piedi", "primi_piedi_nessun_danno",
    "successivi_piedi_non_letali", "primo_d6_non_letale", "libbre_sotto_nessun_danno", "raggio_piedi",
    "raggio_freddo_piedi", "larghezza_piedi", "avvistamento_piedi", "udito_piedi", "piedi_round", "piedi_round_neve",
    "piedi_round_roccia", "piedi_round_min", "piedi_round_max", "rapide_piedi_round_min", "rapide_piedi_round_max",
    "da_piedi_round", "prove_per_uscire", "dura_minuti", "visibilita_piedi", "sale_piedi", "larghezza_pct",
    "categorie_nuoto_in_piu", "velocita_pct",
}


def _dati(sistema):
    with open(ROOT / "sistemi" / sistema / "dati" / "ambienti.toml", "rb") as f:
        return tomllib.load(f)


def _pericolo(sistema, nome, effetto):
    r = [p for p in _dati(sistema)["pericoli"] if p["nome"] == nome and p["effetto"] == effetto]
    assert len(r) == 1, (sistema, nome, effetto, len(r))
    return r[0]


def _estrattore():
    p = ROOT / "plans" / "esperimenti" / "r292-ambienti" / "estrai_ambienti.py"
    spec = importlib.util.spec_from_file_location("estrai_ambienti", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Ambienti(unittest.TestCase):
    def test_conti(self):
        self.assertEqual(len(_dati("dnd35")["tabelle"]), 16)
        self.assertEqual(len(_dati("dnd35")["pericoli"]), 62)
        self.assertEqual(len(_dati("pf1e")["pericoli"]), 53)
        self.assertEqual(len(_dati("pf1e")["tabelle"]), 16)

    def test_chiavi_e_nessuna_descrizione(self):
        for s in ("dnd35", "pf1e"):
            visti = set()
            for p in _dati(s)["pericoli"]:
                self.assertFalse(set(p) - CHIAVI_AMMESSE, f"{s}/{p['nome']}/{p['effetto']}")
                visti.add((p["nome"], p["effetto"]))
            self.assertEqual(len(visti), len(_dati(s)["pericoli"]), "stesso pericolo e stesso effetto due volte")
            for p in _dati(s)["pericoli"]:
                for v in p.values():
                    if isinstance(v, str):
                        self.assertLess(len(v), 60, f"{s}/{p['nome']}: un testo lungo non e' un dato")

    def test_tabelle_dell_srd(self):
        t = {x["nome"]: x for x in _dati("dnd35")["tabelle"]}
        muri = {r[0]: r for r in t["Walls"]["righe"]}
        self.assertEqual(muri["Masonry"][2:], ["35", "8", "90 hp", "20"])   # errata DMG p. 60 (ADR-0206)
        self.assertEqual(muri["Iron"][2:], ["30", "10", "90 hp", "25"])
        porte = {r[0]: r for r in t["Doors"]["righe"]}
        self.assertEqual(porte["Strong wooden"][2:], ["5", "20 hp", "23", "25"])
        self.assertEqual(porte["Portcullis, iron"][4:], ["25", "25"])      # il rimando di nota non entra nel numero
        vento = [r for r in t["Wind Effects"]["righe"] if r[0] == "Hurricane"][0]
        self.assertEqual((vento[1], vento[-1]), ("75-174 mph", "20"))
        persi = {r[0]: r[1] for r in t["Getting Lost"]["righe"]} | {r[2]: r[3] for r in t["Getting Lost"]["righe"]}
        self.assertEqual(persi["Forest"], "15")
        self.assertEqual(len(t["Damage from Falling Objects"]["righe"]), 6)
        self.assertEqual(t["Mountain Terrain Features"]["colonne"][1:], ["Alpine Meadow", "Rugged", "Forbidding"])

    def test_le_tabelle_del_pf1e_non_sono_quelle_del_3_5(self):
        t5 = {x["nome"]: x for x in _dati("dnd35")["tabelle"]}
        t1 = {x["nome"]: x for x in _dati("pf1e")["tabelle"]}
        self.assertEqual({r[0]: r[-1] for r in t5["Walls"]["righe"]}["Masonry"], "20")   # errata DMG p. 60
        self.assertEqual({r[0]: r[-1] for r in t1["Walls"]["righe"]}["Masonry"], "20")     # CD di Scalare, PRD
        self.assertEqual({r[0]: r[1] for r in t1["Getting Lost"]["righe"]}["Forest"], "16")  # 3.5: 15
        self.assertEqual(t1["Doors"]["colonne"][-2:], ["break DC Stuck", "break DC Locked"])
        self.assertEqual(t1["Wind Effects"]["righe"][-2][0], "Hurricane")
        self.assertEqual(t1["Wind Effects"]["colonne"][-1], "Fly Penalty")

    def test_numeri_noti(self):
        c = _pericolo("dnd35", "Cold Dangers", "freddo")
        self.assertEqual((c["sotto_f"], c["ts"], c["cd"], c["danno"], c["tipo_danno"]), (40, "fortitude", 15, "1d6", "nonlethal"))
        f = _pericolo("pf1e", "Falling", "caduta")
        self.assertEqual((f["danno"], f["per_piedi"], f["danno_max"]), ("1d6", 10, "20d6"))
        a = _pericolo("dnd35", "Avalanches", "valanga, zona di seppellimento")
        self.assertEqual((a["danno"], a["cd"], a["ts_riduce"]), ("8d6", 15, "meta"))
        self.assertEqual(_pericolo("pf1e", "Cave-Ins and Collapses", "liberarsi")["cd"], 25)
        self.assertEqual(_pericolo("dnd35", "Slimes, Molds, and Fungi", "yellow mold")["cr"], 6)
        self.assertEqual(_pericolo("dnd35", "Heat Dangers", "caldo estremo")["sopra_f"], 140)

    def test_dove_i_due_sistemi_scrivono_diverso_le_voci_sono_due(self):
        self.assertEqual(_pericolo("dnd35", "Acid Effects", "vapori")["danno_cos"], "1")
        self.assertNotIn("per", _pericolo("dnd35", "Acid Effects", "vapori"))
        self.assertEqual(_pericolo("pf1e", "Acid Effects", "vapori a ogni round")["per"], "round")
        self.assertEqual(_pericolo("pf1e", "Falling", "incantare in caduta")["cd_base"], 20)    # solo nel PRD
        pf = {(p["nome"], p["effetto"]) for p in _dati("pf1e")["pericoli"]}
        self.assertIn(("Slimes, Molds, and Fungi", "green slime"), pf)                     # il PRD le ha, senza GS nel testo
        y = _pericolo("pf1e", "Slimes, Molds, and Fungi", "yellow mold")
        self.assertEqual((y["danno_cos"], y["round_di_fila"], y["cd"], "cr" in y), ("1d3", 5, 15, False))  # 3.5: 1d6, GS 6
        self.assertEqual(_pericolo("dnd35", "Slimes, Molds, and Fungi", "yellow mold")["danno_cos"], "1d6")
        self.assertEqual(_pericolo("pf1e", "Slimes, Molds, and Fungi", "brown mold")["raggio_freddo_piedi"], 30)

    def test_il_toml_e_quello_che_l_estrattore_produce(self):
        srd, prd = os.environ.get("RS_SRD_CACHE"), os.environ.get("RS_PRD_CACHE")
        if not (srd and prd):
            self.skipTest("cache SRD e PRD non impostate (RS_SRD_CACHE, RS_PRD_CACHE)")
        e = _estrattore()
        tab, tab1e, d35, d1e, avvisi = e.costruisci(Path(srd), Path(prd))
        self.assertEqual((len(tab), len(tab1e), len(d35), len(d1e), avvisi), (16, 16, 62, 53, []))
        self.assertEqual(e.main([srd, prd, "--check"]), 0)


if __name__ == "__main__":
    unittest.main()
