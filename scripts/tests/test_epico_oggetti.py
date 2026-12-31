"""R-398: gli oggetti magici epici dell'SRD 3.5 in `epico.toml`, come nomi e numeri.

I numeri attesi sono letti a mano da `epic/epic-magic-items-1.md` e `-2.md` di olimot/srd-v3.5-md@c7f30a0c.
Le prove sulla fonte girano dove la cache c'è (`RS_SRD_CACHE`, o `~/.cache/rumblingstone/srd`).
"""
from __future__ import annotations

import os
import re
import sys
import tomllib
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def epico() -> dict:
    with open(ROOT / "sistemi" / "dnd35" / "dati" / "epico.toml", "rb") as f:
        return tomllib.load(f)


def cache_srd() -> "Path | None":
    if os.environ.get("RS_SRD_CACHE"):
        return Path(os.environ["RS_SRD_CACHE"])
    trovate = sorted(Path.home().glob(".cache/rumblingstone/srd/srd-v3.5-md-c7f30a0c*"))
    return trovate[0] if trovate else None


def oggetti() -> dict:
    return {(x["categoria"], x["nome"]): x for x in epico().get("oggetti", [])}


class Oggetti(unittest.TestCase):
    def test_conti_per_categoria(self):
        self.assertEqual(
            Counter(x["categoria"] for x in epico().get("oggetti", [])),
            {"abilita_armatura": 11, "armatura": 7, "abilita_arma": 15, "arma": 12, "anello": 15,
             "verga": 16, "bastone": 13, "meraviglioso": 16, "artefatto_minore": 7, "artefatto_maggiore": 8})

    def test_armatura_con_costo_di_creazione(self):
        a = oggetti()[("armatura", "Antimagic Armor")]
        self.assertEqual((a["li"], a["prezzo_mo"], a["creare_mo"], a["creare_pe"]), (21, 871500, 436500, 18700))

    def test_piu_varianti_di_un_oggetto(self):
        o = oggetti()
        self.assertEqual(o[("meraviglioso", "Amulet of Epic Natural Armor")]["prezzi"],
                         [{"variante": f"+{b}", "mo": m} for b, m in
                          ((6, 720000), (7, 980000), (8, 1280000), (9, 1620000), (10, 2000000))])
        sr = o[("abilita_armatura", "Great Spell Resistance")]
        self.assertEqual([(x["variante"], x["bonus"]) for x in sr["bonus_prezzo"]],
                         [("SR 21", 6), ("SR 23", 7), ("SR 25", 8), ("SR 27", 9)])
        self.assertEqual([(x["variante"], x["li"]) for x in sr["li_varianti"]],
                         [("SR 21", 21), ("SR 23", 22), ("SR 25", 23), ("SR 27", 24)])
        self.assertEqual(len(o[("verga", "Wyrm")]["li_varianti"]), 5)
        self.assertEqual(o[("abilita_arma", "Dread")]["bonus_prezzo"], [{"variante": "", "bonus": 7}])

    def test_le_varianti_non_diventano_un_numero_solo(self):
        o = oggetti()
        w = o[("verga", "Wyrm")]
        self.assertNotIn("creare_mo", w)
        self.assertEqual((w["creare"][0]["mo"], w["creare"][-1]["pe"], len(w["creare"])), (729400, 28968, 5))
        self.assertNotIn("discorde", w)
        p = o[("anello", "Epic Psionics")]
        self.assertEqual(p["li_tipo"], "manifestatore")
        self.assertEqual([x["li"] for x in p["li_varianti"]], [23, 26, 29, 32, 35])
        self.assertEqual([x["mo"] for x in p["prezzi"]], [250000, 360000, 490000, 640000, 810000])

    def test_il_refuso_della_fonte_si_dichiara_e_non_si_sceglie(self):
        o = oggetti()
        b = o[("armatura", "Bulwark of the Great Dragon")]
        self.assertEqual((b["prezzo_mo"], b["prezzo_tabella_mo"]), (1612970, 1612980))
        c = o[("bastone", "Cosmos")]
        self.assertEqual((c["prezzo_mo"], c["prezzo_tabella_mo"]), (683437, 683487))
        for x in (b, c):
            self.assertIn("tabella", x["discorde"])

    def test_i_pe_che_non_tornano_con_la_formula_della_fonte_si_dichiarano(self):
        """PE = prezzo/100 + 10.000; uno scarto fino a 50 PE è il costo del materiale, escluso dal conto."""
        o = oggetti()
        dichiarati = sorted(n for (_, n), x in o.items() if "PE di creazione" in x.get("discorde", ""))
        self.assertEqual(dichiarati, ["Elven Greatbow", "Epic Might", "Epic Rulership", "Epic Splendor",
                                      "Everwhirling Chain", "Excellent Magic", "Gripsoul", "Necromancy"])
        self.assertEqual(o[("bastone", "Necromancy")]["creare_pe"], 14303)
        self.assertIn("tabella casuale", o[("verga", "Epic Splendor")]["discorde"])

    def test_l_anello_non_epico_e_marcato_e_gli_artefatti_maggiori_non_hanno_numeri(self):
        o = oggetti()
        r = o[("anello", "Universal Energy Resistance, Minor")]
        self.assertEqual((r["epico"], r["li"], r["prezzo_mo"]), (False, 15, 84000))
        ascia = o[("artefatto_maggiore", "Axe of the Dwarvish Lords")]
        self.assertEqual(set(ascia), {"nome", "categoria"})

    def test_ogni_oggetto_con_prezzo_o_livello_salvo_gli_artefatti(self):
        for (cat, nome), x in oggetti().items():
            if cat.startswith("artefatto"):
                continue
            self.assertTrue("li" in x or "li_varianti" in x, nome)
            self.assertTrue({"prezzo_mo", "prezzi", "bonus_prezzo"} & set(x), nome)

    def test_nessun_testo_dei_manuali(self):
        for x in epico().get("oggetti", []):
            for k, v in x.items():
                if isinstance(v, str) and k != "discorde":
                    self.assertLess(len(v), 45, (x["nome"], k))

    def test_le_tabelle_dei_prezzi_base(self):
        t = {x["nome"]: x for x in epico().get("tabelle_oggetti", [])}
        self.assertEqual(t["Epic Weapons"]["righe"][0], ["+11", "+2,420,000 gp"])
        self.assertEqual(t["Epic Armor and Shields"]["righe"][-1], ["+20", "+4,000,000 gp"])
        self.assertEqual(len(t["Epic Weapons"]["righe"]), 10)
        self.assertEqual(t["Epic Scroll Spell Levels"]["righe"][0], ["10th", "21st", "5,250 gp", "1,210 XP"])


class Fonte(unittest.TestCase):
    def test_ogni_voce_in_grassetto_delle_sezioni_oggetti_e_nei_dati(self):
        srd = cache_srd()
        if not srd:
            self.skipTest("cache SRD assente (RS_SRD_CACHE)")
        attesi = Counter()
        for f in ("epic-magic-items-1.md", "epic-magic-items-2.md"):
            testo = (srd / "epic" / f).read_text(encoding="utf-8")
            attesi.update(re.findall(r"^\*\*([^*\n]+?):\*\*", testo, re.M))
        self.assertEqual(Counter(x["nome"] for x in epico().get("oggetti", [])), attesi)

    def test_il_toml_e_quello_che_l_estrattore_produce(self):
        srd = cache_srd()
        prd = os.environ.get("RS_PRD_CACHE") or next(
            iter(sorted(Path.home().glob(".cache/rumblingstone/srd/PSRD-Data-76ea4784*"))), None)
        if not (srd and prd):
            self.skipTest("cache SRD e PRD assenti (RS_SRD_CACHE, RS_PRD_CACHE)")
        sys.path.insert(0, str(ROOT / "plans" / "esperimenti" / "r292-mitico-epico"))
        import estrai_mitico_epico as e
        self.assertEqual(e.main([str(srd), str(prd), "--check"]), 0)


if __name__ == "__main__":
    unittest.main()
