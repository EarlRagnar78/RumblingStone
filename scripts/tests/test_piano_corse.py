"""Test di scripts/piano_corse.py: il turno idempotente e la misura dei buchi (R-157)."""

import datetime as dt
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import piano_corse as m  # noqa: E402

SAB = dt.date(2026, 12, 5)   # sabato
LUN = dt.date(2026, 12, 7)   # lunedì


def job(nome, esito, inizio, run_id=1, evento="schedule"):
    return {"run_id": run_id, "evento": evento, "job": m.NOMI_JOB[nome], "esito": esito, "inizio": inizio}


class Turno(unittest.TestCase):
    def test_gia_riuscita_oggi_non_rigira(self):
        jobs = [job("promozioni", "success", "2026-12-05T05:20:00Z", run_id=10)]
        self.assertEqual(m.serve(jobs, "promozioni", SAB, "schedule", run_corrente=11)[0], False)

    def test_riuscita_solo_nella_corsa_corrente_non_conta(self):
        jobs = [job("promozioni", "success", "2026-12-05T05:20:00Z", run_id=11)]
        self.assertTrue(m.serve(jobs, "promozioni", SAB, "schedule", run_corrente=11)[0])

    def test_fallita_oggi_rigira(self):
        jobs = [job("promozioni", "failure", "2026-12-05T05:20:00Z", run_id=10)]
        self.assertTrue(m.serve(jobs, "promozioni", SAB, "schedule")[0])

    def test_riuscita_ieri_non_basta(self):
        jobs = [job("promozioni", "success", "2026-12-04T23:59:00Z")]
        self.assertTrue(m.serve(jobs, "promozioni", SAB, "schedule")[0])

    def test_lancio_a_mano_passa_sempre(self):
        jobs = [job("promozioni", "success", "2026-12-05T05:20:00Z")]
        self.assertTrue(m.serve(jobs, "promozioni", SAB, "workflow_dispatch")[0])
        self.assertTrue(m.serve(jobs, "lunedi", SAB, "workflow_dispatch")[0])

    def test_lunedi_solo_di_lunedi(self):
        self.assertFalse(m.serve([], "lunedi", SAB, "schedule")[0])
        self.assertTrue(m.serve([], "lunedi", LUN, "schedule")[0])

    def test_saltata_un_altro_job_non_conta(self):
        jobs = [job("lunedi", "success", "2026-12-07T06:40:00Z")]
        self.assertTrue(m.serve(jobs, "promozioni", LUN, "schedule")[0])
        self.assertFalse(m.serve(jobs, "lunedi", LUN, "schedule")[0])


class Misura(unittest.TestCase):
    def test_conta_attese_riuscite_saltate(self):
        # finestra 1..7 dicembre per oggi = 8 dicembre; promozioni 7 attese, lunedì 1
        jobs = [job("promozioni", "success", f"2026-12-0{g}T05:20:00Z") for g in (1, 2, 3, 4, 6, 7)]
        jobs.append(job("promozioni", "success", "2026-12-07T06:45:00Z", run_id=2))
        r = m.misura(jobs, dt.date(2026, 12, 8), 7)
        self.assertEqual(r["dal"], "2026-12-01")
        self.assertEqual(r["al"], "2026-12-07")
        p = r["job"]["promozioni"]
        self.assertEqual((p["attese"], p["riuscite"], p["saltate"]), (7, 6, ["2026-12-05"]))
        self.assertEqual(p["doppie"], ["2026-12-07"])
        lu = r["job"]["lunedi"]
        self.assertEqual((lu["attese"], lu["riuscite"], lu["saltate"]), (1, 0, ["2026-12-07"]))

    def test_oggi_escluso(self):
        jobs = [job("promozioni", "success", "2026-12-08T05:20:00Z")]
        r = m.misura(jobs, dt.date(2026, 12, 8), 1)
        self.assertEqual((r["dal"], r["al"]), ("2026-12-07", "2026-12-07"))
        p = r["job"]["promozioni"]
        self.assertEqual((p["attese"], p["riuscite"], p["saltate"]), (1, 0, ["2026-12-07"]))

    def test_markdown_segnala_il_buco(self):
        r = m.misura([], dt.date(2026, 12, 8), 2)
        testo = m.misura_md(r)
        self.assertIn("**Buco:**", testo)
        self.assertIn("2026-12-06, 2026-12-07", testo)


class Scarica(unittest.TestCase):
    def test_legge_tutte_le_pagine(self):
        chiamate = []

        def finto(percorso):
            chiamate.append(percorso)
            if "/jobs?" in percorso:
                return {"jobs": [{"name": NOME, "conclusion": "success", "started_at": "2026-12-05T05:20:00Z"}]}
            if "event=workflow_dispatch" in percorso:
                return {"workflow_runs": []}
            pagina = int(percorso.rsplit("page=", 1)[1])
            n = 100 if pagina == 1 else 3
            return {"workflow_runs": [{"id": pagina * 1000 + k} for k in range(n)]}

        NOME = m.NOMI_JOB["promozioni"]
        vecchio, m.gh_json = m.gh_json, finto
        try:
            jobs = m.scarica("o/r", dt.date(2026, 11, 28))
        finally:
            m.gh_json = vecchio
        self.assertEqual(len(jobs), 103)
        self.assertTrue(any("event=schedule" in c and c.endswith("page=2") for c in chiamate))
        self.assertFalse(any(c.endswith("page=3") for c in chiamate))


class Cli(unittest.TestCase):
    def test_turno_scrive_github_output(self):
        jobs = [job("promozioni", "success", "2026-12-05T05:20:00Z", run_id=10)]
        with tempfile.TemporaryDirectory() as d:
            dati, uscita = Path(d, "jobs.json"), Path(d, "out")
            dati.write_text(json.dumps(jobs), encoding="utf-8")
            vecchio = {k: os.environ.get(k) for k in ("GITHUB_OUTPUT", "GITHUB_RUN_ID")}
            os.environ["GITHUB_OUTPUT"], os.environ["GITHUB_RUN_ID"] = str(uscita), "11"
            try:
                codice = m.main(["--turno", "--evento", "schedule", "--oggi", "2026-12-05", "--da-file", str(dati)])
            finally:
                for k, v in vecchio.items():
                    if v is None:
                        os.environ.pop(k, None)
                    else:
                        os.environ[k] = v
            self.assertEqual(codice, 0)
            self.assertEqual(uscita.read_text(encoding="utf-8").split(), ["promozioni=false", "lunedi=false"])

    def test_turno_con_api_muta_gira(self):
        with tempfile.TemporaryDirectory() as d:
            uscita = Path(d, "out")
            vecchio = os.environ.get("GITHUB_OUTPUT")
            os.environ["GITHUB_OUTPUT"] = str(uscita)
            try:
                m.main(["--turno", "--evento", "schedule", "--oggi", "2026-12-07", "--da-file", str(Path(d, "manca.json"))])
            finally:
                if vecchio is None:
                    os.environ.pop("GITHUB_OUTPUT", None)
                else:
                    os.environ["GITHUB_OUTPUT"] = vecchio
            self.assertEqual(uscita.read_text(encoding="utf-8").split(), ["promozioni=true", "lunedi=true"])



def pr(numero, ramo="claude/x", bozza=False, auto=True):
    return {"number": numero, "draft": bozza, "auto_merge": {"merge_method": "squash"} if auto else None,
            "head": {"ref": ramo}}


class Readme(unittest.TestCase):
    """R-243: il riallineo del README aspetta le PR in auto-merge e si misura."""

    def test_coda_solo_pr_pronte_in_auto_merge(self):
        aperte = [pr(800), pr(801, ramo="piano/readme"), pr(802, bozza=True), pr(803, auto=False), pr(799)]
        self.assertEqual(m.coda_readme(aperte), [799, 800])

    def test_in_coda_segue_l_ultimo_evento_prima_dell_istante(self):
        ev = [{"evento": "auto_squash_enabled", "quando": "2026-12-10T10:00:00Z"},
              {"evento": "auto_merge_disabled", "quando": "2026-12-10T10:20:00Z"},
              {"evento": "auto_merge_enabled", "quando": "2026-12-10T10:40:00Z"},
              {"evento": "merged", "quando": "2026-12-10T11:00:00Z"}]
        self.assertFalse(m.in_coda(ev, m.istante("2026-12-10T09:59:00Z")))
        self.assertTrue(m.in_coda(ev, m.istante("2026-12-10T10:10:00Z")))
        self.assertFalse(m.in_coda(ev, m.istante("2026-12-10T10:30:00Z")))
        self.assertTrue(m.in_coda(ev, m.istante("2026-12-10T10:50:00Z")))
        self.assertFalse(m.in_coda(ev, m.istante("2026-12-10T11:30:00Z")))

    def test_misura_distingue_coda_all_apertura_e_dopo(self):
        dati = {"riallinei": [{"numero": 801, "aperta": "2026-12-10T10:00:00Z", "unita": "2026-12-10T10:17:00Z"},
                              {"numero": 805, "aperta": "2026-12-10T12:00:00Z", "unita": None}],
                "pr": [{"numero": 800, "eventi": [{"evento": "auto_squash_enabled", "quando": "2026-12-10T09:00:00Z"}]},
                       {"numero": 802, "eventi": [{"evento": "auto_squash_enabled", "quando": "2026-12-10T10:01:00Z"}]},
                       {"numero": 803, "eventi": [{"evento": "auto_squash_enabled", "quando": "2026-12-10T10:30:00Z"}]}]}
        r = m.misura_readme(dati)
        self.assertEqual((r["riallinei"], r["minuti"], r["mediana"]), (1, 17, 17.0))
        self.assertEqual(sorted((c["pr"], c["quando"]) for c in r["colpi"]),
                         [(800, "in coda all'apertura"), (802, "entrata in coda dopo l'apertura")])

    def test_cli_coda_esce_3_con_la_coda_e_0_senza(self):
        with tempfile.TemporaryDirectory() as d:
            piena, vuota = Path(d, "piena.json"), Path(d, "vuota.json")
            piena.write_text(json.dumps([pr(800)]), encoding="utf-8")
            vuota.write_text(json.dumps([pr(801, ramo="piano/readme"), pr(802, bozza=True)]), encoding="utf-8")
            self.assertEqual(m.main(["--coda-readme", "--da-file", str(piena)]), 3)
            self.assertEqual(m.main(["--coda-readme", "--da-file", str(vuota)]), 0)
            # API muta: il riallineo procede come prima di R-243.
            self.assertEqual(m.main(["--coda-readme", "--da-file", str(Path(d, "manca.json"))]), 0)

    def test_quiete_conta_i_minuti_dall_ultimo_commit(self):
        adesso = m.istante("2026-12-11T22:00:00Z")
        self.assertEqual(m.quiete_readme("2026-12-11T21:40:00Z", adesso), 20.0)
        self.assertEqual(m.quiete_readme("2026-12-11T21:59:30Z", adesso), 0.5)

    def test_cli_quiete_esce_3_con_main_in_movimento_e_0_con_main_fermo(self):
        with tempfile.TemporaryDirectory() as d:
            mosso, fermo = Path(d, "mosso.json"), Path(d, "fermo.json")
            mosso.write_text(json.dumps({"ultimo": "2026-12-11T21:45:00Z", "adesso": "2026-12-11T22:00:00Z"}), encoding="utf-8")
            fermo.write_text(json.dumps({"ultimo": "2026-12-11T21:40:00Z", "adesso": "2026-12-11T22:00:00Z"}), encoding="utf-8")
            self.assertEqual(m.main(["--quiete-readme", "--da-file", str(mosso)]), 3)
            self.assertEqual(m.main(["--quiete-readme", "--da-file", str(fermo)]), 0)
            self.assertEqual(m.main(["--quiete-readme", "--minuti", "10", "--da-file", str(mosso)]), 0)
            # API muta: il riallineo procede, il tetto lo dà già il cron.
            self.assertEqual(m.main(["--quiete-readme", "--da-file", str(Path(d, "manca.json"))]), 0)


if __name__ == "__main__":
    unittest.main()
