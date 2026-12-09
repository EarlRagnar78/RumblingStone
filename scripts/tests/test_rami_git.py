"""rami_git.py: la CI di una PR si legge dall'ultimo run di ogni check."""
import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import rami_git  # noqa: E402


def run(id_, nome, conclusione, inizio, status="completed", app=15368):
    return {"id": id_, "name": nome, "status": status, "conclusion": conclusione,
            "started_at": inizio, "app": {"id": app}}


# I tre run di «Registro, README e nodo della PR» sulla testa 4a5d1be3 della #687
# (6/12): due rossi rimasti dai workflow run precedenti, l'ultimo verde.
RUN_687 = [
    run(145885709458, "Registro, README e nodo della PR", "failure", "2026-12-06T00:24:57Z"),
    run(145886616314, "Registro, README e nodo della PR", "success", "2026-12-06T00:26:36Z"),
    run(145885738047, "Registro, README e nodo della PR", "failure", "2026-12-06T00:25:29Z"),
    run(1, "pytest", "success", "2026-12-06T00:24:57Z"),
]


class TestUltimoRun(unittest.TestCase):
    def ci(self, runs, sha="4a5d1be3"):
        with mock.patch.object(rami_git, "gh_pagine", lambda p: [{"check_runs": runs}]):
            return rami_git.ci("o/r", sha)

    def test_tiene_solo_l_ultimo_run_per_nome(self):
        ultimi = rami_git.ultimi_per_nome(RUN_687)
        self.assertEqual(len(ultimi), 2)
        registro = [x for x in ultimi if x["name"].startswith("Registro")][0]
        self.assertEqual(registro["conclusion"], "success")

    def test_ci_verde_se_l_ultimo_run_e_verde(self):
        self.assertEqual(self.ci(RUN_687), "SUCCESS")

    def test_ci_rossa_se_l_ultimo_run_e_rosso(self):
        runs = RUN_687 + [run(145886616399, "Registro, README e nodo della PR", "failure",
                              "2026-12-06T00:30:00Z")]
        self.assertEqual(self.ci(runs), "FAILURE")

    def test_ci_in_corso_se_l_ultimo_run_non_e_finito(self):
        runs = RUN_687 + [run(145886616400, "pytest", None, "2026-12-06T00:31:00Z", status="queued")]
        self.assertEqual(self.ci(runs), "PENDING")

    def test_stesso_nome_di_app_diverse_restano_due_check(self):
        runs = [run(1, "build", "failure", "2026-12-06T00:00:00Z", app=1),
                run(2, "build", "success", "2026-12-06T00:01:00Z", app=2)]
        self.assertEqual(len(rami_git.ultimi_per_nome(runs)), 2)

    def test_nessun_run_e_in_corso(self):
        self.assertEqual(self.ci([], "abc"), "PENDING")

    def test_solo_check_saltati_non_e_verde(self):
        # Una PR dirty non fa partire la CI: restano solo check skipped, che non provano niente.
        runs = [run(1, "pytest", "skipped", "2026-12-06T00:00:00Z"),
                run(2, "lint", "neutral", "2026-12-06T00:00:00Z")]
        self.assertEqual(self.ci(runs, "521624d6"), "SALTATI")

    def test_saltati_accanto_a_verdi_resta_verde(self):
        runs = [run(1, "pytest", "success", "2026-12-06T00:00:00Z"),
                run(2, "distribuzione", "skipped", "2026-12-06T00:00:00Z")]
        self.assertEqual(self.ci(runs, "abc"), "SUCCESS")


class TestMain(unittest.TestCase):
    def test_main_scrive_mergeable_state(self):
        risposte = {
            "repos/o/r/pulls?state=open&per_page=100": [{"number": 559, "draft": True, "title": "ARC-08",
                                                         "html_url": "u", "head": {"sha": "s", "ref": "r"},
                                                         "base": {"ref": "main"}}],
            "repos/o/r/compare/main...s": {"status": "diverged", "ahead_by": 3, "behind_by": 40},
            "repos/o/r/commits/s": {"commit": {"committer": {"date": "2026-12-01T00:00:00Z"}}},
            "repos/o/r/pulls/559": {"mergeable_state": "dirty"},
            "repos/o/r/commits/s/check-runs?per_page=100": {"check_runs": [run(1, "pytest", "skipped", "x")]},
        }
        out = io.StringIO()
        with mock.patch.object(rami_git, "gh", lambda percorso: risposte[percorso]), \
                mock.patch.object(rami_git, "gh_pagine", lambda percorso: [risposte[percorso]]), \
                mock.patch.object(sys, "argv", ["rami_git.py", "--repo", "o/r"]), redirect_stdout(out):
            rami_git.main()
        r = json.loads(out.getvalue())["rami"][0]
        self.assertEqual((r["mergeable_state"], r["ci"]), ("dirty", "SALTATI"))


class TestRilieviSourcery(unittest.TestCase):
    """Seguito dei rilievi di Sourcery sulla #692 (6/12)."""

    def test_un_rilancio_in_coda_senza_started_at_conta_come_ultimo(self):
        runs = [run(10, "pytest", "success", "2026-12-06T00:24:57Z"),
                run(11, "pytest", None, None, status="queued")]
        with mock.patch.object(rami_git, "gh_pagine", lambda p: [{"check_runs": runs}]):
            self.assertEqual(rami_git.ci("o/r", "abc"), "PENDING")

    def test_i_check_della_seconda_pagina_contano(self):
        pagine = [{"check_runs": [run(1, "pytest", "success", "2026-12-06T00:24:57Z")]},
                  {"check_runs": [run(2, "lint", "failure", "2026-12-06T00:25:00Z")]}]
        with mock.patch.object(rami_git, "gh_pagine", lambda p: pagine):
            self.assertEqual(rami_git.ci("o/r", "abc"), "FAILURE")

    def test_la_distanza_si_misura_da_main_anche_se_la_base_e_un_altro_ramo(self):
        chiamate = []
        pr_ = {"number": 7, "head": {"sha": "abc", "ref": "x"}, "base": {"ref": "altro"},
               "draft": False, "title": "t", "html_url": "u"}

        def finto(percorso):
            chiamate.append(percorso)
            if "/compare/" in percorso:
                return {"status": "ahead", "ahead_by": 1, "behind_by": 0}
            if "/commits/" in percorso:
                return {"commit": {"committer": {"date": "2026-12-06T00:00:00Z"}}}
            return {"mergeable_state": "clean"}

        pagine = {"pulls?": [[pr_]], "check-runs": [{"check_runs": []}]}
        with mock.patch.object(rami_git, "gh", finto), \
             mock.patch.object(rami_git, "gh_pagine",
                               lambda p: next(v for k, v in pagine.items() if k in p)), \
             mock.patch.object(sys, "argv", ["rami_git.py"]), redirect_stdout(io.StringIO()):
            rami_git.main()
        self.assertTrue(any(c.endswith("/compare/main...abc") for c in chiamate), chiamate)


class TestNodiDelCorpo(unittest.TestCase):
    def test_solo_la_riga_nodo_da_sola(self):
        corpo = "Cosa fa\n\nNodo: R-186\nChiude: —\nvedi Nodo: R-001 nel testo\nNodo: R-187 e altro\n"
        self.assertEqual(rami_git.RE_NODO.findall(corpo), ["R-186"])

    def test_corpo_vuoto(self):
        self.assertEqual(rami_git.RE_NODO.findall(""), [])

    def test_riga_indentata_e_crlf_come_l_hook(self):
        # stessa forma di piano_ripresa.py (^[ \t]*Nodo:): l'indentazione vale, l'a capo dopo «Nodo:» no
        self.assertEqual(rami_git.RE_NODO.findall("  Nodo: R-230\r\nChiude: —\r\n"), ["R-230"])
        self.assertEqual(rami_git.RE_NODO.findall("Nodo:\n\nR-186\n"), [])

class TestCopia(unittest.TestCase):
    def test_copia_i_due_file_della_sveglia(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            radice, dest = Path(d) / "repo", Path(d) / "consumi" / "repo"
            (radice / "plans").mkdir(parents=True)
            for f in rami_git.COPIE:
                (radice / f).write_text(f"- [ ] **R-184** {f}\n")
            rami_git.copia(dest, radice)
            self.assertEqual(sorted(x.name for x in dest.iterdir()),
                             ["MEMORIA-STORICA.md", "PIANO-RIPRESA-ORCHESTRATA.md"])
            self.assertIn("R-184", (dest / "PIANO-RIPRESA-ORCHESTRATA.md").read_text())

    def test_senza_il_piano_esce(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(SystemExit):
                rami_git.copia(Path(d) / "dest", Path(d))


if __name__ == "__main__":
    unittest.main()
