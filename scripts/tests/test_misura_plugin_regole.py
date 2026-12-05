"""Prove del cancello `--check` di misura_plugin_regole.py (R-032, ADR-0152).

Senza rete e senza cache: la misura si costruisce a mano.
"""
import importlib.util
import unittest
from pathlib import Path
from unittest import mock

RADICE = Path(__file__).resolve().parents[2]
PERCORSO = RADICE / "plans/esperimenti/plugin-regole-2026-11-09/misura_plugin_regole.py"
_spec = importlib.util.spec_from_file_location("misura_plugin_regole", PERCORSO)
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)


def tabella(nome, fonte, coperte, giuste, sbagliate=()):
    return {"tabella": nome, "fonte": fonte, "coperte": coperte, "giuste": giuste,
            "mancanti": [], "sbagliate": list(sbagliate), "campi_assenti": []}


class Soglia(unittest.TestCase):
    def test_pulito_passa_a_100(self):
        m = {"sistemi": {"x": [tabella("t", 10, 10, 10)]}}
        self.assertEqual(M.sotto_soglia(m, 100), [])

    def test_una_riga_sbagliata_non_si_arrotonda_a_100(self):
        # 790/791 si stampava «100%» con l'arrotondamento
        m = {"sistemi": {"x": [tabella("t", 791, 791, 790, [{"riga": "a", "campo": "c", "plugin": 1, "fonte": 2}])]}}
        self.assertTrue(M.sotto_soglia(m, 100))
        self.assertIn("99%", "\n".join(M.riepilogo(m)))

    def test_copertura_sotto_soglia(self):
        m = {"sistemi": {"x": [tabella("t", 10, 9, 9)]}}
        self.assertTrue(any("coperte" in g for g in M.sotto_soglia(m, 100)))

    def test_soglia_piu_bassa_ammette_un_errore(self):
        m = {"sistemi": {"x": [tabella("t", 200, 200, 199, [{"riga": "a", "campo": "c", "plugin": 1, "fonte": 2}])]}}
        self.assertEqual(M.sotto_soglia(m, 99), [])

    def test_voci_sbagliate_senza_calo_delle_giuste_contano(self):
        # nelle abilità `giuste` = coperte anche con nomi del plugin fuori dalla fonte
        m = {"sistemi": {"x": [tabella("t", 10, 10, 10, [{"riga": "a", "campo": "c", "plugin": 1, "fonte": 2}])]}}
        self.assertTrue(M.sotto_soglia(m, 100))


class NonMisurato(unittest.TestCase):
    def test_tabella_che_non_si_importa_non_passa(self):
        tab = tabella("t", 0, 0, 0)
        tab["campi_assenti"] = ["non si importa: boom"]
        self.assertTrue(M.sotto_soglia({"sistemi": {"x": [tab]}}, 100))

    def test_sistema_senza_tabelle_non_passa(self):
        self.assertTrue(M.sotto_soglia({"sistemi": {"x": []}}, 100))


class Dichiarate(unittest.TestCase):
    def test_scelta_dichiarata_esce_dalle_sbagliate(self):
        riga = {"riga": "humanoid", "campo": "ts_buoni", "plugin": ["temp"], "fonte": []}
        m = {"sistemi": {"dnd35": [tabella("tipi (Creature Improvement by Type)", 5, 5, 4, [riga])]}}
        M.separa_dichiarate(m)
        t = m["sistemi"]["dnd35"][0]
        self.assertEqual((t["sbagliate"], t["giuste"], len(t["dichiarate"])), ([], 5, 1))
        self.assertEqual(M.sotto_soglia(m, 100), [])

    def test_una_voce_non_dichiarata_resta_sbagliata(self):
        riga = {"riga": "elemental", "campo": "ts_buoni", "plugin": [], "fonte": []}
        m = {"sistemi": {"dnd35": [tabella("tipi (Creature Improvement by Type)", 5, 5, 4, [riga])]}}
        M.separa_dichiarate(m)
        self.assertEqual(len(m["sistemi"]["dnd35"][0]["sbagliate"]), 1)


class SenzaFonti(unittest.TestCase):
    def test_check_senza_cache_esce_1(self):
        with mock.patch.object(M, "cache", side_effect=SystemExit("mancano le fonti")):
            self.assertEqual(M.main(["--check"]), 1)

    def test_senza_check_senza_cache_resta_l_uscita_di_prima(self):
        with mock.patch.object(M, "cache", side_effect=SystemExit("mancano le fonti")):
            with self.assertRaises(SystemExit):
                M.main([])


if __name__ == "__main__":
    unittest.main()
