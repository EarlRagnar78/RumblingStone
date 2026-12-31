"""copertura_ci.py: la classificazione dei file per prova di esecuzione (R-161)."""
import datetime
import json
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import copertura_ci as C  # noqa: E402

#: canale testing (ADR-0171): il cancello sul repo scatta dal 2026-12-19
PROMOZIONE = datetime.date(2026, 12, 19)


class TestCoperturaCi(unittest.TestCase):
    def test_menzione_che_lancia_e_menzione_solo_help(self):
        righe = [
            "        run: python scripts/uno.py --check",
            "        run: python scripts/due.py --help > /dev/null",
            "        run: ./scripts/tre.sh --no-deploy",
            "  # python scripts/quattro.py",
        ]
        assert C.menzioni("scripts/uno.py", righe) == (1, 0)
        assert C.menzioni("scripts/due.py", righe) == (0, 1)
        assert C.menzioni("scripts/tre.sh", righe) == (1, 0)
        assert C.menzioni("scripts/quattro.py", righe) == (0, 0)


    def test_un_nome_che_ne_contiene_un_altro_non_conta(self):
        assert C.menzioni("scripts/uno.py", ["python scripts/uno.py.bak"]) == (0, 0)
        assert C.menzioni("scripts/uno.py", ["python scripts/pre_uno.py"]) == (0, 0)


    def test_inventario_separa_script_sh_e_test_fuori_da_scripts_tests(self):
        inv = C.inventario([
            "scripts/a.py", "scripts/tests/test_a.py", "scripts/Old/b.py", "scripts/x.sh",
            "converters/m/test_m.py", "converters/m/run.sh", "docs/x.md",
        ])
        assert inv["py"] == ["scripts/a.py"]
        assert inv["sh"] == ["converters/m/run.sh", "scripts/x.sh"]
        assert inv["test"] == ["converters/m/test_m.py"]


    def test_esenzione_per_glob_con_ragione(self):
        es = {"esenzioni": [{"file": ["scripts/blender/*.py"], "ragione": "gira in Blender"}]}
        assert C.esente("scripts/blender/x.py", es) == "gira in Blender"
        assert C.esente("scripts/altro.py", es) is None


    def test_il_delegato_vale_solo_se_il_chiamante_e_A_e_lo_nomina(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            with mock.patch.object(C, "RADICE", tmp):
                (tmp / "scripts").mkdir()
                chiama = tmp / "scripts" / "chiama.py"
                chiama.write_text("lancia('figlio.py')", encoding="utf-8")
                es = {"delegati": {"scripts/figlio.py": "scripts/chiama.py"}}
                self.assertEqual(
                    C.delegato("scripts/figlio.py", es, {"scripts/chiama.py": {"livello": "A"}}, []),
                    "scripts/chiama.py")
                self.assertIsNone(
                    C.delegato("scripts/figlio.py", es, {"scripts/chiama.py": {"livello": "X"}}, []))
                chiama.write_text("niente", encoding="utf-8")
                self.assertIsNone(
                    C.delegato("scripts/figlio.py", es, {"scripts/chiama.py": {"livello": "A"}}, []))

    def test_il_delegato_segue_la_catena_dei_delegati(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            with mock.patch.object(C, "RADICE", tmp):
                (tmp / "scripts").mkdir()
                (tmp / "scripts" / "radice.py").write_text("import mezzo", encoding="utf-8")
                (tmp / "scripts" / "mezzo.py").write_text("import foglia", encoding="utf-8")
                es = {"delegati": {"scripts/foglia.py": "scripts/mezzo.py",
                                   "scripts/mezzo.py": "scripts/radice.py"}}
                noti = {"scripts/radice.py": {"livello": "A"}}       # mezzo non è ancora classificato
                self.assertEqual(C.delegato("scripts/foglia.py", es, noti, []), "scripts/mezzo.py")
                self.assertIsNone(C.delegato("scripts/foglia.py", es,
                                             {"scripts/radice.py": {"livello": "X"}}, []))
                es["delegati"]["scripts/radice.py"] = "scripts/foglia.py"   # un giro chiuso non si impianta
                self.assertIsNone(C.delegato("scripts/foglia.py", es, {}, []))

    @unittest.skipIf(datetime.date.today() < PROMOZIONE,
                     reason="testing fino al 2026-12-19: nel frattempo lo dice il job copertura-script")
    def test_il_repo_non_ha_file_fuori_da_ci(self):
        """Un file nuovo senza passo di CI né esenzione fa fallire questo test, con il suo nome."""
        esito = C.classifica()["file"]
        fuori = sorted(f for f, v in esito.items() if v["livello"] == "X")
        assert not fuori, f"file senza prova di esecuzione: {fuori}"


    def test_il_livello_T_vale_solo_con_la_prova_bats_tracciata(self):
        """Gli .sh in elenco sono T perché la prova bats li lancia: senza il file, X."""
        provati = json.loads(C.SH_PROVATI.read_text(encoding="utf-8"))
        assert C.PROVA_SH.exists() and "sh_con_finti.bats" in C.PROVA_SH.name
        assert provati["script"], "l'elenco non è vuoto"
        assert set(provati["senza_finti"]) <= set(provati["script"])
        esito = C.classifica()["file"]
        ts = {f for f, v in esito.items() if v["livello"] == "T"}
        assert ts and ts <= set(provati["script"])
        with mock.patch.object(C, "PROVA_SH", C.PROVA_SH.with_name("non_esiste.bats")):
            senza = C.classifica()["file"]
        assert not [f for f, v in senza.items() if v["livello"] == "T"]

    def test_le_esenzioni_hanno_ragione_e_nessuna_e_inutile(self):
        es = json.loads(C.ESENZIONI.read_text(encoding="utf-8"))
        tracciati = C.tracciati()
        for voce in es["esenzioni"]:
            assert voce["ragione"].strip()
            assert any(C.esente(f, {"esenzioni": [voce]}) for f in tracciati), f"esenzione senza file: {voce['file']}"


    def test_misura_per_percorso_non_per_nome(self):
        """scripts/gruppo_nuovo.py e scripts/dmcore/gruppo_nuovo.py hanno misure diverse."""
        m = json.loads(C.MISURA.read_text(encoding="utf-8"))["script"]
        assert all("/" in k for k in m), "chiavi della misura: percorsi, non nomi"


    def test_del_workflow_contano_solo_le_righe_di_run(self):
        wf = """
name: prova scripts/uno.py
on:
  push:
    paths: ["scripts/uno.py"]
jobs:
  j:
    steps:
      - name: passo che cita scripts/uno.py nel nome
        uses: x/y@v1
        with:
          file: scripts/uno.py
      - name: lancia
        run: |
          python scripts/due.py --check
"""
        righe = C.righe_di_comando(wf)
        assert C.menzioni("scripts/uno.py", righe) == (0, 0)
        assert C.menzioni("scripts/due.py", righe) == (1, 0)


    def test_la_misura_nuova_sostituisce_la_vecchia_anche_se_piu_bassa(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            (tmp / "scripts").mkdir()
            misura = tmp / "misura.json"
            misura.write_text(json.dumps({"soglia": 40.0, "script": {"scripts/a.py": 90.0,
                                                                     "scripts/b.py": 80.0}}),
                              encoding="utf-8")
            cov = tmp / "cov.json"
            cov.write_text(json.dumps({"files": {str(tmp / "scripts" / "a.py"):
                                                 {"summary": {"percent_covered": 55.5}}}}),
                           encoding="utf-8")
            with mock.patch.object(C, "RADICE", tmp), mock.patch.object(C, "MISURA", misura):
                C.aggiorna_misura(cov)
            dopo = json.loads(misura.read_text(encoding="utf-8"))
            assert dopo["script"] == {"scripts/a.py": 55.5}
            assert dopo["soglia"] == 40.0


if __name__ == "__main__":
    unittest.main()
