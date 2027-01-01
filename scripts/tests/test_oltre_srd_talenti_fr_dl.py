"""R-404: i talenti 3.5 dei Forgotten Realms e di Dragonlance, per nome, con fonte e stato riga per riga."""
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
ESTRATTORE = ESP / "talenti-manuali-35-2026-11-12" / "estrai_talenti_nomi.py"
RISCONTRI = ESP / "incantesimi-35-2026-11-12" / "riscontri.py"
CONTA = ESP / "r292-oltre-srd-nomi" / "conta_per_nome.py"
DATI = ROOT / "sistemi" / "dnd35" / "dati" / "talenti_nomi.toml"
DA_CONFERMARE = "fonte secondaria, da confermare"


def _modulo(nome: str, file: Path):
    spec = importlib.util.spec_from_file_location(nome, file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _pagina(pre: str) -> str:
    return ('<h2>Voce Finta</h2>\n(\n<a href="../../../rulebooks/x--1/y--2/index.html">Manuale Finto</a>,  p. 83)'
            f"<h4>Prerequisite</h4>\n <p>\n {pre}\n </p>")


NOTI = {"power attack": "Power Attack", "evil brand": "Evil Brand"}


class Estrattore(unittest.TestCase):
    def test_i_numeri_e_i_nomi_che_la_pagina_scrive(self):
        pre = ('<a href="../evil-brand--963/index.html">Evil Brand</a> (<abbr title="Manuale">FC1</abbr>)\n ,\n'
               '<a href="../../../skills/ride/index.html">Ride</a> 5 ranks,\n CON 15, character level 12th,\n'
               ' base attack bonus +4, Power Attack,')
        v = _modulo("estrai_tn", ESTRATTORE).leggi_pagina(_pagina(pre), NOTI)
        self.assertEqual(v, {"pagina": 83, "car": {"Cos": 15}, "classe": {"character": 12}, "bab": 4,
                             "gradi": {"ride": 5}, "talenti": ["Evil Brand", "Power Attack"]})

    def test_il_testo_libero_si_conta_e_non_si_copia(self):
        v = _modulo("estrai_tn", ESTRATTORE).leggi_pagina(
            _pagina("Shifter with the razorclaw trait, region of origin Xen&#39;drik,"), NOTI)
        self.assertEqual(v, {"pagina": 83, "altri": 2})

    def test_quello_che_la_pagina_non_scrive_resta_assente(self):
        v = _modulo("estrai_tn", ESTRATTORE).leggi_pagina(_pagina(""), NOTI)
        self.assertEqual(v, {"pagina": 83, "non_scritti": True})

    def test_l_indice_da_sigla_e_pagina_anche_col_nome_su_due_righe(self):
        r = _modulo("riscontri", RISCONTRI)
        testo = (" Keen-Eared Scout                      Listen:\n  [General]\n\n                          (PH2 p80)\n"
                 " Extraordinary Spell                   Spellcraft:\n  Aim\n  [General]             (CAdv p109)\n"
                 " Senza Fonte                           —\n  [General]\n")
        self.assertEqual(r.indice_talenti(testo), {"keenearedscout": [("PH2", 80)],
                                                   "extraordinaryspellaim": [("CAdv", 109)]})

    def test_il_file_e_quello_che_l_estrattore_produce(self):
        liste, pagine = os.environ.get("RS_ARK_LISTE"), os.environ.get("RS_ARK_TALENTI")
        if not (liste and pagine):
            self.skipTest("cache non impostate (RS_ARK_LISTE, RS_ARK_TALENTI)")
        clone = os.environ.get("RS_PCGEN")
        args = [liste, pagine] + (["--pcgen", clone] if clone else []) + ["--check"]
        self.assertEqual(_modulo("estrai_tn", ESTRATTORE).main(args), 0)


class Dati(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(DATI, "rb") as f:
            cls.voci = tomllib.load(f)["talenti_nomi"]

    def test_ogni_riga_dichiara_fonte_manuale_pagina_e_stato(self):
        for nome, v in self.voci.items():
            for x in v["fonti"]:
                self.assertTrue(x["da"] and x["manuale"], nome)
                self.assertNotEqual("pagina" in x, x.get("pagina_assente", False), nome)
            due = len({x["da"] for x in v["fonti"]}) > 1
            self.assertEqual(v["stato"], "confermata" if due else DA_CONFERMARE, nome)
            self.assertNotIn("altro", v, nome)      # mai il testo dei requisiti

    def test_il_divario_dei_due_gruppi_e_chiuso(self):
        with open(CONTA.parent / "misura.toml", "rb") as f:
            m = tomllib.load(f)
        for ed in ("forgotten-realms-35--4", "dragonlance--9"):
            v = m[f"talenti.{ed}"]
            self.assertEqual(v["nel_repo"] + v.get("da_confermare", 0), v["voci"], ed)

    def test_il_conto_tiene_a_parte_i_da_confermare(self):
        c = _modulo("conta", CONTA)
        confermati, dubbi = c.nomi_repo()["talenti"], c.da_confermare()["talenti"]
        for nome, v in self.voci.items():
            dove = dubbi if v["stato"] == DA_CONFERMARE else confermati
            self.assertIn(c.norm(nome), dove, nome)
        self.assertFalse(confermati & dubbi)


class Lettore(unittest.TestCase):
    def test_il_lettore_trova_ogni_nome_nuovo(self):
        from dmcore import talenti as T
        with open(DATI, "rb") as f:
            voci = tomllib.load(f)["talenti_nomi"]
        for nome in voci:
            self.assertEqual(T.nome_inglese("dnd35", nome), nome)

    def test_requisiti_non_letti_non_passano_per_soddisfatti(self):
        from dmcore import talenti as T
        d = T.dati("dnd35")["talenti"]
        s = T.Stato(car={}, bab=99, lic=99, dv=40)
        self.assertEqual(len(T._aperti({"libro": "x", "non_scritti": True})["altro"]), 1)
        parziale = next(n for n, v in sorted(d.items()) if v.get("altri"))
        self.assertIn("altro", [x["regola"] for x in T.violazioni("dnd35", parziale, s)])

    def test_un_requisito_da_una_fonte_sola_non_e_una_violazione(self):
        import verifica_talenti as V
        from dmcore import talenti as T
        d = T.dati("dnd35")["talenti"]
        nome = next(n for n, v in sorted(d.items()) if v.get("stato") == DA_CONFERMARE and v.get("talenti"))
        f = {"file": "x.md", "riga": 1, "sistema": "dnd35", "car": {}, "bab": 0, "livelli": {"fighter": 1},
             "dv": 1, "lic": 0, "senza_regole": [],
             "talenti": [{"en": nome, "sistema": "dnd35", "fonte": d[nome]["libro"], "verificabile": True}]}
        viol, nv = V.verifica(f)
        self.assertEqual(viol, [])
        self.assertTrue(any(x["talento"] == nome for x in nv))


if __name__ == "__main__":
    unittest.main()
