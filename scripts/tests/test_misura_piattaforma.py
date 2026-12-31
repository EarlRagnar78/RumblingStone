"""Test di `misura_piattaforma.py` (P2 di PIANO-PIATTAFORMA, R-011). Nessuno tocca la rete."""
import json
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
SCRIPT = RADICE / "scripts" / "misura_piattaforma.py"
sys.path.insert(0, str(RADICE / "scripts"))

import misura_piattaforma as mp  # noqa: E402

CI = textwrap.dedent('''\
    name: CI
    on: [push, pull_request]
    jobs:
      validate:
        steps:
          - uses: actions/setup-python@v7
            with: {python-version: "3.13"}
          - name: Unit tests
            run: |
              python -m pytest scripts/tests -q -n auto -m "not scrive_nel_repo"
              python -m pytest scripts/tests -q -m scrive_nel_repo
          - name: Prova
            continue-on-error: true
            run: |
              pip install pytest
              python -m pytest -q -o addopts="" \\
                converters/test_a.py
      py314:
        continue-on-error: true
        steps:
          - uses: actions/setup-python@v7
            with: {python-version: "3.14"}
          - name: Unit tests 3.14
            run: python -m pytest scripts/tests -q -W error::UserWarning
''')

LOG = textwrap.dedent('''\
    2026-11-08T09:10:00.0Z  + ruff==0.17.0
    2026-11-08T09:10:00.0Z  + pyyaml==6.0.3
    2026-11-08T09:10:12.0Z ##[group]Run ruff check --output-format github
    2026-11-08T09:10:13.0Z ##[error]Ruff (F841): x.py:1
    2026-11-08T09:13:48.0Z ##[group]Run python -m pytest scripts/tests -q -n auto
    2026-11-08T09:23:58.0Z \x1b[32m100 passed\x1b[0m, 4 skipped, 7 subtests passed in 60.50s (0:01:00)
    2026-11-08T09:24:20.0Z 1 failed, 19 passed, 500 deselected in 2.00s
    2026-11-08T09:24:21.0Z ##[error]Process completed with exit code 1.
''')


def grezzo(log=LOG, inizio_passo="09:13:00", fine_passo="09:23:00", run=1):
    return {
        "run": {"id": run, "head_sha": "0" * 40, "created_at": "2026-11-08T09:00:00Z"},
        "jobs": [{
            "name": "Validate skills & scripts", "conclusion": "success",
            "started_at": "2026-11-08T09:09:00Z", "completed_at": "2026-11-08T09:25:00Z",
            "steps": [
                {"name": "ruff — sintassi", "conclusion": "success",
                 "started_at": "2026-11-08T09:10:00Z", "completed_at": "2026-11-08T09:10:05Z"},
                {"name": "Unit tests — pytest", "conclusion": "success",
                 "started_at": f"2026-11-08T{inizio_passo}Z", "completed_at": f"2026-11-08T{fine_passo}Z"},
            ],
        }],
        "log": log,
        "requisiti": {"ruff": "0.17.7", "pyyaml": "6.0.3"},
    }


class Workflow(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def scrivi(self, testo, nome="ci.yml"):
        (self.dir / nome).write_text(testo, encoding="utf-8")
        return mp.analizza_workflow(self.dir)

    def test_conta_le_invocazioni_con_canale_e_python(self):
        a = self.scrivi(CI)
        inv = a["invocazioni"]
        self.assertEqual(len(inv), 4)
        self.assertEqual([i["suite_intera"] for i in inv], [True, True, False, True])
        self.assertEqual([i["canale"] for i in inv], ["stable", "stable", "testing", "testing"])
        self.assertEqual(inv[3]["python"], "3.14")

    def test_le_due_meta_complementari_sono_una_esecuzione(self):
        a = self.scrivi(CI)
        self.assertEqual(a["esecuzioni_della_suite"], 2)
        self.assertEqual(a["doppioni"], [])

    def test_la_stessa_suite_due_volte_e_un_doppione(self):
        a = self.scrivi(CI + "  bis:\n    steps:\n      - uses: actions/setup-python@v7\n"
                             "        with: {python-version: \"3.13\"}\n"
                             "      - run: python -m pytest scripts/tests -q\n")
        self.assertEqual(len(a["doppioni"]), 1)
        self.assertIn("bis", a["doppioni"][0])

    def passi(self, *comandi):
        return "name: X\non: [push]\njobs:\n  v:\n    steps:\n" + "".join(
            f"      - run: {json.dumps(c)}\n" for c in comandi)

    def test_unittest_e_pytest_sulla_stessa_suite_sono_un_doppione(self):
        a = self.scrivi(self.passi("python -m unittest discover -s scripts/tests", "python -m pytest scripts/tests -q"))
        self.assertEqual(len(a["doppioni"]), 1)

    def test_i_lanciatori_davanti_a_pytest_contano(self):
        for davanti in ("timeout 600 python -m", "PYTHONPATH=. python -m", "uv run", "coverage run -m", "python3.14 -m"):
            a = self.scrivi(self.passi("python -m pytest scripts/tests", f"{davanti} pytest ./scripts/tests"))
            self.assertEqual(len(a["doppioni"]), 1, davanti)

    def test_due_selezioni_diverse_non_sono_un_doppione(self):
        a = self.scrivi(self.passi("python -m pytest scripts/tests -k a", "python -m pytest scripts/tests -k b"))
        self.assertEqual(a["doppioni"], [])

    def test_un_commento_con_un_apostrofo_non_fa_cadere(self):
        a = self.scrivi(self.passi("python -m pytest scripts/tests -q # it's ok"))
        self.assertEqual(a["esecuzioni_della_suite"], 1)

    def test_i_motivi_dicono_perche(self):
        testo = "\n".join(mp.motivi(self.scrivi(CI)))
        self.assertIn("due metà", testo)
        self.assertIn("Python 3.14", testo)

    def test_il_workflow_vero_non_ha_doppioni(self):
        a = mp.analizza_workflow(RADICE / ".github" / "workflows")
        self.assertEqual(a["doppioni"], [])
        self.assertGreaterEqual(a["esecuzioni_della_suite"], 1)


class Run(unittest.TestCase):
    def test_secondi_prove_rilievi_e_versioni(self):
        m = mp.misura(grezzo())
        self.assertEqual(m["job"]["Validate skills & scripts"], 960)
        self.assertEqual(m["passi"]["Unit tests — pytest"], 600)
        self.assertEqual(m["prove"], {"passed": 119, "failed": 1, "skipped": 4, "totale": 124})
        self.assertEqual(m["secondi_dichiarati_da_pytest"], 62.5)
        self.assertEqual(m["rilievi_ruff"], 1)
        self.assertEqual(m["fuori_versione"], {"ruff": {"attesa": "0.17.7", "installata": "0.17.0"}})

    def test_log_assente_e_null_non_zero(self):
        m = mp.misura(grezzo(log=None))
        self.assertIsNone(m["prove"])
        self.assertIsNone(m["rilievi_ruff"])
        self.assertIsNone(m["fuori_versione"])

    def test_senza_righe_di_installazione_le_versioni_sono_null(self):
        m = mp.misura(grezzo(log=LOG.replace(" + ", " - ")))
        self.assertIsNone(m["fuori_versione"])

    def test_un_run_rosso_e_dichiarato_nel_confronto(self):
        g = grezzo()
        g["jobs"][0]["conclusion"] = "failure"
        rosso = mp.misura(g)
        self.assertEqual(rosso["conclusione"], "failure")
        self.assertIn("rosso", mp.confronta(mp.misura(grezzo()), rosso)["avviso"])

    def test_il_confronto_separa_prove_e_tempo_per_prova(self):
        prima = {"prove": {"totale": 100}, "passi": {"Unit tests — pytest": 100}, "parallelo": False}
        dopo = {"prove": {"totale": 138}, "passi": {"Unit tests — pytest": 440}, "parallelo": False}
        c = mp.confronta(prima, dopo)
        self.assertEqual(c["rapporto_tempo"], 4.4)
        self.assertEqual(c["rapporto_prove"], 1.38)
        self.assertEqual(c["rapporto_secondi_per_prova"], 3.19)
        self.assertNotIn("avviso", c)

    def test_il_confronto_avvisa_se_cambia_il_modo(self):
        prima = {"prove": {"totale": 1}, "passi": {"Unit tests — pytest": 10}, "parallelo": False}
        dopo = {"prove": {"totale": 1}, "passi": {"Unit tests — pytest": 5}, "parallelo": True}
        self.assertIn("parallelo", mp.confronta(prima, dopo)["avviso"])


class Comando(unittest.TestCase):
    def lancia(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)

    def test_check_sul_repo_esce_zero(self):
        r = self.lancia("--check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_due_esecuzioni_sullo_stesso_run_danno_lo_stesso_json(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "run.json"
            f.write_text(json.dumps(grezzo()), encoding="utf-8")
            a, b = self.lancia("--da-file", str(f)), self.lancia("--da-file", str(f))
        self.assertEqual(a.returncode, 0, a.stderr)
        self.assertEqual(a.stdout, b.stdout)
        self.assertEqual(json.loads(a.stdout)["run"], 1)

    def test_un_file_illeggibile_e_errore_d_uso(self):
        with tempfile.TemporaryDirectory() as d:
            for testo in ("{", "{}"):
                f = Path(d) / "x.json"
                f.write_text(testo, encoding="utf-8")
                self.assertEqual(self.lancia("--da-file", str(f)).returncode, 2, testo)
            self.assertEqual(self.lancia("--da-file", str(Path(d) / "non-c-e")).returncode, 2)

    def test_senza_argomenti_e_errore_d_uso(self):
        self.assertEqual(self.lancia().returncode, 2)


if __name__ == "__main__":
    unittest.main()
