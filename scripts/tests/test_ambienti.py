"""R-292 lotto 6: ambienti e pericoli dell'SRD 3.5 (16 tabelle, 62 pericoli) e del PRD PF1e (Core Rulebook: 16 tabelle, 53 pericoli; GameMastery Guide, R-399)."""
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
    # R-399, GameMastery Guide
    "libro", "sezione", "cd_notare", "cd_disincanto", "profondita_piedi",
    "profondita_apparente_piedi", "livello_incantatore", "cd_base_dissolvi", "mod_lancio_per_gs", "mod_cd_per_gs",
    "danno_per_livello_incantesimo", "uova", "schiusa_ore", "frequenza", "insorgenza", "danno_des", "danno_des_iniziale",
    "danno_cos_iniziale", "danno_sag", "larve", "danno_fuoco", "danno_per_round", "danno_cos_per_larva",
    "peso_min_libbre_piccola", "peso_min_libbre_media", "peso_min_libbre_grande", "bmc", "dmc", "mod_dmc_media",
    "mod_dmc_pesante", "trascina_piedi", "durezza", "pf", "piedi_round_max_caldo", "piedi_round_canale",
    "bonus_copertura", "altezza_piedi", "distanza_piedi", "danno_sepolto", "distrutti_pct", "vittime_pct",
    "sepolto_pct", "danno_edificio_piccolo", "mod_prove_e_attacchi", "mod_attacchi_e_prove", "moltiplica_peso",
    "moltiplica_gittata", "piedi_primo_round", "bonus_tentativi_successivi", "piedi_turno_scavo", "moltiplica_danno",
    "cecita_round", "guarigione_rapida", "pf_temporanei", "svaniscono_round", "cd_esplosione", "mod_prove_carisma",
    "mod_prove_int_sag_car", "mod_doppio", "bonus_livello_incantatore", "velocita",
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


GMG_PERICOLI = 49
GMG_SEZIONI = {
    "Accursed Pool", "Bad Air", "Dweomersink", "Ear Seekers", "Magnetized Ore", "Mnemonic Crystals", "Poison Oak",
    "Rot Grubs", "Volcanoes", "Tsunamis", "Gravity", "Morphic Traits", "Elemental and Energy Traits",
    "Alignment Traits", "Magic Traits",
}


def _gmg(chiave):
    return [x for x in _dati("pf1e")[chiave] if x["libro"] == "gmg"]


def _cache_prd():
    if os.environ.get("RS_PRD_CACHE"):
        return Path(os.environ["RS_PRD_CACHE"])
    trovate = sorted((Path.home() / ".cache" / "rumblingstone" / "srd").glob("PSRD-Data-*"))
    return trovate[-1] if trovate else None


class AmbientiGmg(unittest.TestCase):
    def test_gmg_conti_e_fonte_per_voce(self):
        self.assertEqual((len(_gmg("pericoli")), len(_gmg("tabelle"))), (GMG_PERICOLI, 1))
        self.assertEqual({p["nome"] for p in _gmg("pericoli")}, GMG_SEZIONI)
        for p in _gmg("pericoli"):
            self.assertTrue(p["sezione"], p["nome"])

    def test_gmg_numeri_noti(self):
        def g(nome, effetto):
            return _pericolo("pf1e", nome, effetto)

        self.assertEqual((g("Bad Air", "gas infiammabile, esplosione")["cr"], g("Bad Air", "gas infiammabile, esplosione")["danno"]), (4, "6d6"))
        self.assertEqual(g("Gravity", "gravità pesante, caduta")["danno_max"], "20d10")
        self.assertEqual(g("Elemental and Energy Traits", "fuoco dominante")["danno"], "3d10")
        self.assertEqual((g("Volcanoes", "bombe di lava, grandi")["danno"], g("Volcanoes", "bombe di lava, grandi")["cr"]), ("12d6", 5))
        self.assertEqual(g("Tsunamis", "edificio che crolla")["sepolto_pct"], 50)
        self.assertEqual(g("Ear Seekers", "infestazione")["cd"], 15)
        t = _gmg("tabelle")[0]
        self.assertEqual((t["nome"], t["righe"][0], t["righe"][-1]),
                         ("Erratic Time", ["01-10", "1 day", "1 round"], ["91-100", "1 round", "1 day"]))

    def test_gmg_il_gs_che_il_database_non_ha_non_e_inventato(self):
        for nome in ("Accursed Pool", "Dweomersink", "Magnetized Ore", "Mnemonic Crystals", "Ear Seekers", "Rot Grubs"):
            self.assertFalse([p for p in _gmg("pericoli") if p["nome"] == nome and "cr" in p], nome)

    def test_gmg_ogni_numero_e_nel_testo_della_sezione(self):
        prd = _cache_prd()
        if prd is None:
            self.skipTest("cache PRD assente")
        e = _estrattore()
        voci, tabelle, avvisi = e.gmg(prd)
        self.assertEqual(avvisi, [])
        su_disco = [{k: v for k, v in p.items()} for p in _gmg("pericoli")]
        self.assertEqual(voci, su_disco)
        self.assertEqual(tabelle, _gmg("tabelle"))

    def test_gmg_il_riscontro_vede_un_numero_sbagliato_e_le_migliaia(self):
        e = _estrattore()
        self.assertEqual(e.numeri_assenti({"danno": "6d6", "cd": 16}, "Reflex save DC 15 for 6d6"), ["16"])
        self.assertEqual(e.numeri_assenti({"distanza_piedi": 1000, "mod_prove": -2}, "1,000 feet and a –2 penalty"), [])
        self.assertEqual(e.numeri_assenti({"cd": 1}, "1,000 feet"), ["1"])


class Ambienti(unittest.TestCase):
    def test_conti(self):
        self.assertEqual(len(_dati("dnd35")["tabelle"]), 16)
        self.assertEqual(len(_dati("dnd35")["pericoli"]), 62)
        for chiave, n in (("pericoli", 53), ("tabelle", 16)):
            self.assertEqual(len([x for x in _dati("pf1e")[chiave] if x["libro"] == "cr"]), n, chiave)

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
        self.assertEqual((len(tab), len(d35), avvisi), (16, 62, []))
        self.assertEqual((len(tab1e), len(d1e)), (16 + 1, 53 + GMG_PERICOLI))
        self.assertEqual(e.main([srd, prd, "--check"]), 0)


if __name__ == "__main__":
    unittest.main()
