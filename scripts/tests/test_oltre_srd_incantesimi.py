"""R-402: gli incantesimi 3.5 oltre l'SRD, per nome, letti da `verifica_scheda`."""
from __future__ import annotations

import importlib.util
import os
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

ESTRATTORE = ROOT / "plans" / "esperimenti" / "incantesimi-35-2026-11-12" / "estrai_liste_nomi.py"
CONTA = ROOT / "plans" / "esperimenti" / "r292-oltre-srd-nomi" / "conta_per_nome.py"
DATI = ROOT / "sistemi" / "dnd35" / "dati" / "liste_incantesimi_nomi.toml"


def _modulo(nome: str, file: Path):
    spec = importlib.util.spec_from_file_location(nome, file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


PAGINA = """<h2>D&amp;D tools</h2><h2>Voce Finta</h2>
(<a href="../../../rulebooks/eberron-35--3/x--1/index.html">Manuale Finto</a>,  p. 9)
<a href="../../schools/abjuration/index.html">Abjuration</a>
<strong>Level:</strong>
 <a href="../../../classes/cleric/spells-level-8/index.html">Cleric 8</a>,
 <a href="../../domains/fury/index.html">Fury (FC1)</a> 7,
 <a href="../../domains/initiate-of-bane/index.html">Initiate of Bane (Feat)</a> 2,
 <a href="../../domains/sanctified/index.html">Sanctified</a> 4,
 <br/>
<strong>Components:</strong> V
<strong>Range:</strong> Close
"""


class Estrattore(unittest.TestCase):
    def test_pagina_dell_incantesimo_classi_domini_e_talenti_iniziatici(self):
        scuola, classi, domini = _modulo("estrai_nomi", ESTRATTORE).leggi_dettaglio(PAGINA)
        self.assertEqual(scuola, "abjuration")
        self.assertEqual(classi, {"cleric": 8, "sanctified": 4})
        self.assertEqual(domini, {"fury": 7})       # il talento «Initiate of» è una condizione: fuori

    def test_pagina_senza_livello(self):
        scuola, classi, domini = _modulo("estrai_nomi", ESTRATTORE).leggi_dettaglio(
            '<a href="../../schools/evocation/index.html">Evocation</a><br/><strong>Components:</strong>')
        self.assertEqual((scuola, classi, domini), ("evocation", {}, {}))

    def test_una_classe_senza_lista_non_ne_riceve_una_di_pochi_nomi(self):
        e = _modulo("estrai_nomi", ESTRATTORE)
        voce = {"nome": "Voce", "manuali": {"M"}, "scuola": "evocation",
                "fonti": [{"da": "arkalseif", "manuale": "M", "pagina": 1}],
                "classi": {"cleric": 2, "urban druid": 5}, "domini": {}}
        d = tomllib.loads(e.scrivi({"voce": voce}, classi_note={"cleric"}))
        self.assertEqual(sorted(d["liste_nomi"]), ["cleric"])
        self.assertIn("Voce", d["voci_nomi"])

    def test_pagina_mancante_ferma_l_estrazione(self):
        e = _modulo("estrai_nomi", ESTRATTORE)
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(SystemExit):
                e.pagina(Path(t), "non-esiste--1")

    def test_il_file_e_quello_che_l_estrattore_produce(self):
        cache, clone = os.environ.get("RS_ARK_LISTE"), os.environ.get("RS_PCGEN")
        if not (cache and clone):
            self.skipTest("cache non impostate (RS_ARK_LISTE, RS_PCGEN)")
        self.assertEqual(_modulo("estrai_nomi", ESTRATTORE).main([clone, cache, "--check"]), 0)


class Fonti(unittest.TestCase):
    def test_la_pagina_del_manuale_o_la_sua_assenza(self):
        e = _modulo("estrai_nomi", ESTRATTORE)
        self.assertEqual(e.pagina_stampata(PAGINA), 9)
        self.assertIsNone(e.pagina_stampata('(<a href="../rulebooks/x/y/index.html">M</a>)<br/>'))

    def test_una_fonte_sola_e_da_confermare_due_confermano(self):
        r = _modulo("riscontri", ESTRATTORE.parent / "riscontri.py")
        a, b = r.fonte("arkalseif", "M", None), r.fonte("indice-crystal-keep", "DR317", 35)
        self.assertEqual(a, {"da": "arkalseif", "manuale": "M", "pagina_assente": True})
        self.assertEqual(r.stato([a]), "fonte secondaria, da confermare")
        self.assertEqual(r.stato([a, r.fonte("arkalseif", "N", 3)]), "fonte secondaria, da confermare")
        self.assertEqual(r.stato([a, b]), "confermata")

    def test_l_indice_conferma_solo_la_citazione_col_nome_intero(self):
        r = _modulo("riscontri", ESTRATTORE.parent / "riscontri.py")
        testo = "Citygate(DR317 p35) - x\nGreater Alibi(PH p1) - y\nPage 158: Venomfire Spell\n"
        self.assertEqual(r.cerca_incantesimo("Citygate", testo), [("DR317", 35)])
        self.assertEqual(r.cerca_incantesimo("Alibi", testo), [])
        self.assertEqual(r.cerca_errata("Venomfire", testo), [158])

    def test_ogni_riga_dichiara_fonte_manuale_pagina_e_stato(self):
        with open(DATI, "rb") as f:
            voci = tomllib.load(f)["voci_nomi"]
        for nome, v in voci.items():
            for x in v["fonti"]:
                self.assertTrue(x["da"] and x["manuale"], nome)
                self.assertNotEqual("pagina" in x, x.get("pagina_assente", False), nome)
            due = len({x["da"] for x in v["fonti"]}) > 1
            self.assertEqual(v["stato"], "confermata" if due else "fonte secondaria, da confermare", nome)
        self.assertEqual(voci["Venomfire"]["stato"], "confermata")
        self.assertIn({"da": "indice-crystal-keep", "manuale": "DR317", "pagina": 35}, voci["Citygate"]["fonti"])

    def test_la_misura_non_conta_fra_i_confermati_quelli_da_confermare(self):
        c = _modulo("conta", CONTA)
        confermati, dubbi = c.nomi_repo()["incantesimi"], c.da_confermare()["incantesimi"]
        self.assertIn("citygate", confermati)
        self.assertIn("abatedracorage", dubbi)
        self.assertFalse(confermati & dubbi)


class Lettore(unittest.TestCase):
    def test_il_divario_per_nome_e_chiuso_nei_dati(self):
        with open(DATI, "rb") as f:
            d = tomllib.load(f)
        self.assertEqual(len(d["voci_nomi"]), 318)
        self.assertTrue(all(v["manuali"] for v in d["voci_nomi"].values()))
        c = _modulo("conta", CONTA)
        noti = c.nomi_repo()["incantesimi"] | c.da_confermare()["incantesimi"]
        for n in ("abatedracorage", "ablativearmor", "dragonbloodbeast"):
            self.assertIn(n, noti)

    def test_verifica_scheda_trova_classe_e_dominio(self):
        import lessico_regole as LR
        import verifica_scheda as V
        liste, domini, nomi, dai_manuali = V._liste("dnd35")
        k = LR.norma("Abate Dracorage")
        self.assertEqual(liste["cleric"][k], 4)
        self.assertIn(k, dai_manuali["cleric"])
        self.assertEqual(domini["manuali:fury"][LR.norma("Abyssal Frenzy")], 7)
        self.assertNotIn("urban druid", liste)
        self.assertNotIn(LR.norma("Dragonblood Beast"), nomi)     # senza livello: resta non verificabile

    def test_motore_riconosce_il_nome_nel_35(self):
        import motore_scheda as M
        self.assertIn("dnd35", M.sistemi_dell_incantesimo("Abate Dracorage"))

    def test_un_livello_troppo_basso_dal_solo_sito_si_dice(self):
        import verifica_scheda as V
        with tempfile.TemporaryDirectory(dir=ROOT / "scripts" / "tests") as t:
            p = Path(t) / "prova.md"
            p.write_text("Chierico 12\n\n**Incantesimi preparati** (Chierico)\n"
                         "- 2°: *Abate Dracorage*\n", encoding="utf-8")
            viol, nv = V.incantesimi(p)
        # il livello viene dal solo sito: si dice, non accusa
        self.assertEqual((viol, [v["regola"] for v in nv]), ([], ["incantesimo.livello"]))


if __name__ == "__main__":
    unittest.main()
