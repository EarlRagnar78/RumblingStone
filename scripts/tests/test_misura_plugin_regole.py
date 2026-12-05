"""Prove del cancello `--check` di misura_plugin_regole.py (R-032, ADR-0152).

Senza rete e senza cache: la misura si costruisce a mano.
"""
import importlib.util
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RADICE = Path(__file__).resolve().parents[2]
PERCORSO = RADICE / "plans/esperimenti/plugin-regole-2026-11-09/misura_plugin_regole.py"
sys.path.insert(0, str(RADICE / "scripts"))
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


class DichiarateParCampo(unittest.TestCase):
    def test_un_altro_campo_sulla_stessa_riga_resta_sbagliato(self):
        dich = {"riga": "humanoid", "campo": "ts_buoni", "plugin": ["temp"], "fonte": []}
        altro = {"riga": "humanoid", "campo": "dv", "plugin": 8, "fonte": 6}
        m = {"sistemi": {"dnd35": [tabella("tipi (Creature Improvement by Type)", 5, 5, 4, [dich, altro])]}}
        M.separa_dichiarate(m)
        t = m["sistemi"]["dnd35"][0]
        self.assertEqual([r["campo"] for r in t["sbagliate"]], ["dv"])
        self.assertEqual([r["campo"] for r in t["dichiarate"]], ["ts_buoni"])
        self.assertTrue(M.sotto_soglia(m, 100))

    def test_ogni_scelta_ha_il_campo(self):
        for chiave in M.SCELTE_DICHIARATE:
            self.assertEqual(len(chiave), 3, chiave)


class SogliaValida(unittest.TestCase):
    def test_soglia_fuori_da_0_100_e_rifiutata(self):
        for v in ("101", "-1", "abc"):
            with self.assertRaises(SystemExit) as cm:
                M.main(["--check", "--soglia", v])
            self.assertEqual(cm.exception.code, 2, v)


class FontiAttese(unittest.TestCase):
    def test_cache_vuota_elenca_i_mancanti(self):
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / M.PRD).mkdir()
            (Path(t) / M.SRD).mkdir()
            mancanti = M.fonti_mancanti(Path(t))
            self.assertTrue(any(x.endswith("book-cr.db") for x in mancanti))
            self.assertTrue(any(x.endswith("equipment.md") for x in mancanti))

    def test_check_con_fonte_mancante_esce_1_senza_misurare(self):
        with tempfile.TemporaryDirectory() as t:
            with mock.patch.object(M, "cache", return_value=Path(t)), \
                    mock.patch.object(M, "misura", side_effect=AssertionError("non deve misurare")):
                self.assertEqual(M.main(["--check"]), 1)

    def test_db_assente_non_si_crea(self):
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / M.PRD).mkdir()
            with self.assertRaises(Exception):
                M._db(Path(t), "cr")
            self.assertFalse((Path(t) / M.PRD / "book-cr.db").exists())

    def test_db_si_apre_in_sola_lettura(self):
        import sqlite3
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / M.PRD).mkdir()
            c = sqlite3.connect(Path(t) / M.PRD / "book-cr.db")
            c.execute("create table x(a)")
            c.commit()
            c.close()
            r = M._db(Path(t), "cr")
            with self.assertRaises(sqlite3.OperationalError):
                r.execute("insert into x values (1)")


class TabellaNonMisurata(unittest.TestCase):
    def test_nessuna_riga_confrontata_con_campi_assenti_non_passa_a_soglia_bassa(self):
        tab = tabella("armature", 12, 0, 0)
        tab["campi_assenti"] = ["il plugin PF1e non ha la tabella"]
        m = {"sistemi": {"pf1e": [tab, tabella("altre", 988, 988, 988)]}}
        self.assertTrue(any("non misurata" in g for g in M.sotto_soglia(m, 50)))

    def test_campo_assente_su_tabella_misurata_resta_un_limite_dichiarato(self):
        tab = tabella("tipi", 15, 15, 15)
        tab["campi_assenti"] = ["gradi (punti abilità per DV)"]
        self.assertEqual(M.sotto_soglia({"sistemi": {"x": [tab]}}, 100), [])


class ConteggioErrori(unittest.TestCase):
    def test_piu_campi_sbagliati_sulla_stessa_riga_contano_una_riga(self):
        sb = [{"riga": "a", "campo": "dv", "plugin": 1, "fonte": 2},
              {"riga": "a", "campo": "bab", "plugin": 1, "fonte": 2}]
        m = {"sistemi": {"x": [tabella("t", 100, 100, 99, sb)]}}
        self.assertEqual(M.sotto_soglia(m, 99), [])


def scarica_prima_di_misurare(wf: str) -> bool:
    """Una vera invocazione `riscontro_srd.py scarica` (riga non commentata) prima di `milestone_pronte.py --json`."""
    scarica = re.search(r"^[ \t]*[^#\s][^\n]*riscontro_srd\.py\s+scarica", wf, re.M)
    misura = re.search(r"^[ \t]*[^#\s][^\n]*milestone_pronte\.py\s+--json", wf, re.M)
    return bool(scarica and misura and scarica.start() < misura.start())


class MilestoneScaricaLeFonti(unittest.TestCase):
    def test_il_workflow_delle_milestone_scarica_la_cache_prima_di_misurare(self):
        reg = json.loads((RADICE / "plans/milestone.json").read_text(encoding="utf-8"))
        usa = "misura_plugin_regole" in json.dumps(reg)
        wf = (RADICE / ".github/workflows/milestone.yml").read_text(encoding="utf-8")
        if usa:
            self.assertTrue(scarica_prima_di_misurare(wf))

    def test_un_commento_che_nomina_lo_script_non_basta(self):
        wf = (RADICE / ".github/workflows/milestone.yml").read_text(encoding="utf-8")
        senza = re.sub(r"^[ \t]*[^#\n]*riscontro_srd\.py\s+scarica[^\n]*$", "", wf, flags=re.M)
        self.assertNotEqual(senza, wf)  # il passo c'era
        commento = "# python3 scripts/riscontro_srd.py scarica\n" + senza
        self.assertFalse(scarica_prima_di_misurare(senza))
        self.assertFalse(scarica_prima_di_misurare(commento))

    def test_scarica_dopo_la_misura_non_basta(self):
        self.assertFalse(scarica_prima_di_misurare(
            "run: python3 scripts/milestone_pronte.py --json\nrun: python3 scripts/riscontro_srd.py scarica\n"))
        self.assertTrue(scarica_prima_di_misurare(
            "run: python3 scripts/riscontro_srd.py scarica\nrun: python3 scripts/milestone_pronte.py --json\n"))


class DichiarateEGiuste(unittest.TestCase):
    def _m(self, sbagliate, giuste=0):
        return {"sistemi": {"x": [tabella("t", 10, 10, giuste, sbagliate)]}}

    def test_riga_con_un_campo_dichiarato_e_uno_no_non_entra_nelle_giuste(self):
        sb = [{"riga": "a", "campo": "dv", "plugin": 1, "fonte": 2},
              {"riga": "a", "campo": "bab", "plugin": 1, "fonte": 2}]
        m = self._m(sb)
        with mock.patch.dict(M.SCELTE_DICHIARATE, {("t", "a", "dv"): "scelta"}):
            M.separa_dichiarate(m)
        t = m["sistemi"]["x"][0]
        self.assertEqual(t["giuste"], 0)
        self.assertEqual(len(t["sbagliate"]), 1)
        self.assertEqual(len(t["dichiarate"]), 1)

    def test_riga_con_tutti_i_campi_dichiarati_rientra_nelle_giuste_una_volta(self):
        sb = [{"riga": "a", "campo": "dv", "plugin": 1, "fonte": 2},
              {"riga": "a", "campo": "bab", "plugin": 1, "fonte": 2}]
        m = self._m(sb)
        with mock.patch.dict(M.SCELTE_DICHIARATE, {("t", "a", "dv"): "s", ("t", "a", "bab"): "s"}):
            M.separa_dichiarate(m)
        self.assertEqual(m["sistemi"]["x"][0]["giuste"], 1)


class CacheAlterata(unittest.TestCase):
    def _cache_finta(self, t):
        from riscontro_srd import SRD35, PF1
        for f in (SRD35, PF1):
            rel = sorted(f.file)[0]
            p = f.cartella(Path(t)) / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("alterato", encoding="utf-8")
        return SRD35, PF1

    def test_le_cartelle_di_riscontro_srd_sono_quelle_della_misura(self):
        M.file_alterati(Path("/nonexistent"))
        from riscontro_srd import SRD35, PF1
        self.assertEqual(SRD35.cartella(Path("x")).name, M.SRD)
        self.assertEqual(PF1.cartella(Path("x")).name, M.PRD)

    def test_un_file_alterato_e_elencato(self):
        with tempfile.TemporaryDirectory() as t:
            self._cache_finta(t)
            al = M.file_alterati(Path(t))
            self.assertEqual(len(al), 2)

    def test_check_con_file_alterato_esce_1_e_dice_come_rimediare(self):
        import contextlib
        import io
        err = io.StringIO()
        with mock.patch.object(M, "cache", return_value=Path("/x")), \
                mock.patch.object(M, "fonti_mancanti", return_value=[]), \
                mock.patch.object(M, "file_alterati", return_value=["a/b.md"]), \
                mock.patch.object(M, "misura", side_effect=AssertionError("non deve misurare")), \
                contextlib.redirect_stderr(err):
            self.assertEqual(M.main(["--check"]), 1)
        self.assertIn("rimuovili e rilancia scarica", err.getvalue())
        self.assertIn("a/b.md", err.getvalue())


if __name__ == "__main__":
    unittest.main()
