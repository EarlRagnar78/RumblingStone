"""R-403: le classi 3.5 oltre l'SRD, per nome, con fonte e stato riga per riga."""
from __future__ import annotations

import importlib.util
import os
import sys
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

ESP = ROOT / "plans" / "esperimenti"
ESTRATTORE = ESP / "classi-manuali-35-2026-11-12" / "estrai_classi_nomi.py"
CONTA = ESP / "r292-oltre-srd-nomi" / "conta_per_nome.py"
DATI = ROOT / "sistemi" / "dnd35" / "dati" / "classi_nomi.toml"


def _modulo(nome: str, file: Path):
    spec = importlib.util.spec_from_file_location(nome, file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _riga(n: str, *celle) -> str:
    return "<tr>" + "".join(f"<td> {c} </td>" for c in (n, *celle)) + "</tr>"


PAGINA = ('<h2>Voce Finta</h2>\n<p>(<a href="../rulebook/x--1/index.html">Manuale Finto</a> variant, p. 117)</p>'
          '<h4>Hit die</h4>\n <p>d10</p> <h4>Skill points</h4>\n <p>2 + Int</p>'
          '<table><tr><th>Level </th><th><span class="caps">BAB</span> </th><th>Fort </th><th>Ref </th>'
          '<th>Will </th><th>Special </th></tr>'
          + _riga("1st", "+0", "+2", "+0", "+0", "x") + _riga("2nd", "+1", "+3", "+0", "+0", "x")
          + _riga("3rd", "+2", "+3", "+1", "+1", "x") + _riga("4th", "+3", "+4", "+1", "+1", "x")
          + '</table><h3>Class skills</h3><table class="common"><tr><th>Skill name</th></tr>'
          '<tr><td><a href="../../skills/ride/index.html">Ride</a></td><td>DEX</td></tr>'
          '<tr><td><a href="../../skills/craft/index.html">Craft</a></td><td>INT</td></tr></table>')


class Estrattore(unittest.TestCase):
    def test_i_numeri_che_la_pagina_scrive(self):
        v = _modulo("estrai_cn", ESTRATTORE).leggi_pagina(PAGINA)
        self.assertEqual(v, {"pagina": 117, "dv": 10, "punti": 2, "livelli": 4, "bab": 0.75,
                             "ts_buoni": ["temp"], "abilita": ["craft", "ride"]})

    def test_quello_che_la_pagina_non_scrive_resta_assente(self):
        v = _modulo("estrai_cn", ESTRATTORE).leggi_pagina("<h2>Voce</h2><p>niente</p>")
        self.assertEqual(v, {})

    def test_un_dado_zero_non_e_un_numero_scritto(self):
        v = _modulo("estrai_cn", ESTRATTORE).leggi_pagina("<h4>Hit die</h4> <p>d0</p>")
        self.assertEqual(v, {})

    def test_una_citazione_di_un_altro_manuale_non_conferma(self):
        r = _modulo("riscontri", ESP / "incantesimi-35-2026-11-12" / "riscontri.py")
        self.assertTrue(r.stesso_manuale("PGF", "Player's Guide to Faerûn"))
        self.assertTrue(r.stesso_manuale("DR319", "Complete Psionic"))      # ristampa dalla rivista
        self.assertFalse(r.stesso_manuale("CWar", "Player's Guide to Faerûn"))

    def test_la_citazione_dell_indice_vuole_il_nome_a_capo_riga(self):
        r = _modulo("riscontri", ESP / "incantesimi-35-2026-11-12" / "riscontri.py")
        testo = "Chameleon\n  (a human or\n  doppelganger)\n  (RoD p111)\nEpic Thug (DMG p1)\n"
        self.assertEqual(r.cerca_classe("Chameleon", testo), [("RoD", 111)])
        self.assertEqual(r.cerca_classe("Thug", testo), [])

    def test_il_file_e_quello_che_l_estrattore_produce(self):
        cache = os.environ.get("RS_ARK_LISTE")
        pagine = os.environ.get("RS_ARK_CLASSI")
        if not (cache and pagine):
            self.skipTest("cache non impostate (RS_ARK_LISTE, RS_ARK_CLASSI)")
        self.assertEqual(_modulo("estrai_cn", ESTRATTORE).main([cache, pagine, "--check"]), 0)


class Dati(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(DATI, "rb") as f:
            cls.voci = tomllib.load(f)["classi_nomi"]

    def test_ogni_riga_dichiara_fonte_manuale_pagina_e_stato(self):
        self.assertGreater(len(self.voci), 200)
        for nome, v in self.voci.items():
            for x in v["fonti"]:
                self.assertTrue(x["da"] and x["manuale"], nome)
                self.assertNotEqual("pagina" in x, x.get("pagina_assente", False), nome)
            due = len({x["da"] for x in v["fonti"]}) > 1
            self.assertEqual(v["stato"], "confermata" if due else "fonte secondaria, da confermare", nome)

    def test_il_divario_per_nome_e_chiuso_e_contato_a_parte(self):
        c = _modulo("conta", CONTA)
        confermati, dubbi = c.nomi_repo()["classi"], c.da_confermare()["classi"]
        for nome in self.voci:
            self.assertIn(c.norm(nome), confermati | dubbi, nome)
        self.assertFalse(confermati & dubbi)


class Lettore(unittest.TestCase):
    def test_un_nome_dei_manuali_vince_sul_file_nuovo(self):
        from dmcore import progressione as P
        d = {"classi_manuali": {"a": {"dv": 8}}, "classi_nomi": {"a": {"dv": 4}, "b": {"dv": 6}}}
        self.assertEqual(P.classi_fuori_srd(d), {"a": {"dv": 8}, "b": {"dv": 6}})

    def test_i_numeri_del_solo_sito_non_entrano_nei_conti(self):
        from dmcore import progressione as P
        import verifica_scheda as V
        from dmcore import sistemi as S
        with open(DATI, "rb") as f:
            voci = tomllib.load(f)["classi_nomi"]
        for nome, v in voci.items():
            self.assertFalse(P.manuale_affidabile(v), nome)
        self.assertNotIn("bone knight", P.DADO_DI_CLASSE)
        self.assertIsNone(V._punti_di_classe(S.dati("dnd35", "creature.costruzione"), "bone knight"))


if __name__ == "__main__":
    unittest.main()
