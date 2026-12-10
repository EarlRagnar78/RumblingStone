"""misura_documentazione.py (R-081): un solo comando misura la documentazione.

I casi puri girano in un repo git temporaneo; uno gira sul repo vero, perché i
link rotti li cerca il rilevatore di validate_docs, che legge il suo ROOT.
"""
from __future__ import annotations

import contextlib
import datetime as dt
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import misura_documentazione as md  # noqa: E402

OGGI = dt.date(2026, 12, 9)
LUNGA = "Questa è una frase di prova abbastanza breve. " * 40


def _git(r: Path, *a: str) -> None:
    subprocess.run(["git", "-C", str(r), *a], check=True, capture_output=True)


class Repo(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.r = Path(self._t.name)
        _git(self.r, "init", "-q")
        _git(self.r, "config", "user.email", "t@example.org")
        _git(self.r, "config", "user.name", "t")
        self.addCleanup(self._t.cleanup)

    def scrivi(self, rel: str, testo: str) -> None:
        f = self.r / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(testo, encoding="utf-8")

    def commit(self, data: str = "2026-12-01") -> None:
        _git(self.r, "add", "-A")
        subprocess.run(["git", "-C", str(self.r), "commit", "-q", "-m", "x"], check=True,
                       capture_output=True,
                       env={"GIT_AUTHOR_DATE": f"{data}T10:00:00", "GIT_COMMITTER_DATE": f"{data}T10:00:00",
                            "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.org",
                            "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.org",
                            "PATH": "/usr/bin:/bin"})


class TestPagine(Repo):
    def test_pagina_non_nominata_e_nominata(self):
        self.scrivi("docs/INDEX.md", "[a](how-to/A.md)\n")
        self.scrivi("docs/how-to/A.md", "a\n")
        self.scrivi("docs/how-to/B.md", "b\n")
        self.scrivi("README.md", "# r\n")
        self.commit()
        pagine = md.pagine_docs(self.r)
        self.assertEqual(md.non_raggiunte(self.r, pagine), ["docs/how-to/B.md"])

    def test_il_readme_di_cartella_non_conta(self):
        self.scrivi("docs/INDEX.md", "x\n")
        self.scrivi("docs/guides/README.md", "g\n")
        self.commit()
        self.assertEqual(md.non_raggiunte(self.r, md.pagine_docs(self.r)), [])

    def test_eta_dalla_data_dell_ultimo_commit(self):
        self.scrivi("docs/vecchia.md", "v\n")
        self.commit("2026-06-01")
        self.scrivi("docs/nuova.md", "n\n")
        self.commit("2026-12-08")
        e = md.eta_pagine(self.r, md.pagine_docs(self.r), OGGI)
        self.assertEqual(e["pagine"], 2)
        self.assertEqual([v["pagina"] for v in e["vecchie"]], ["docs/vecchia.md"])
        self.assertEqual(e["massima"], (OGGI - dt.date(2026, 6, 1)).days)

    def test_gulpease_salta_le_pagine_corte(self):
        self.scrivi("docs/breve.md", "poche parole\n")
        self.scrivi("docs/lunga.md", LUNGA)
        self.commit()
        g = md.leggibilita(self.r, md.pagine_docs(self.r))
        self.assertEqual(g["pagine"], 1)
        self.assertEqual(g["minime"][0]["pagina"], "docs/lunga.md")


class TestDiagrammiEReadme(Repo):
    def test_diagrammi_per_cartella_e_solo_recinti_esterni(self):
        self.scrivi("docs/a.md", "```mermaid\ngraph LR\n```\n\n````md\n```mermaid\nx\n```\n````\n")
        self.scrivi("plans/p.md", "```mermaid\ngraph LR\n```\n")
        self.scrivi("README.md", "# r\n```mermaid\ngraph LR\n```\n")
        self.commit()
        d = md.diagrammi(self.r)
        self.assertEqual((d["docs"], d["plans"], d["README.md"], d["totale"]), (1, 1, 1, 3))

    def test_readme_righe_badge_e_rimandi(self):
        self.scrivi("README.md", "[![a](x)](y)\n[![b](x)](y)\n[Piani](plans/INDEX.md)\nle milestone\n")
        self.commit()
        r = md.readme(self.r)
        self.assertEqual((r["righe"], r["badge"]), (4, 2))
        self.assertTrue(r["rimanda_a_roadmap"])
        self.assertTrue(r["rimanda_a_milestone"])

    def test_readme_senza_rimandi(self):
        self.scrivi("README.md", "# solo titolo\n")
        self.commit()
        r = md.readme(self.r)
        self.assertFalse(r["rimanda_a_roadmap"])
        self.assertFalse(r["rimanda_a_milestone"])


class TestProblemi(unittest.TestCase):
    def base(self, **k):
        m = {"link_rotti": [], "readme": {"righe": 100, "rimanda_a_roadmap": True,
                                          "rimanda_a_milestone": True},
             "readme_adr_sbagliato": [], "debito_struttura": {"totale": 1, "tetto": 2}}
        m.update(k)
        return m

    def test_verde(self):
        self.assertEqual(md.problemi(self.base(), 150), [])

    def test_ogni_controllo_bloccante_si_vede(self):
        m = self.base(link_rotti=[1], readme_adr_sbagliato=[1],
                      debito_struttura={"totale": 3, "tetto": 2})
        m["readme"] = {"righe": 200, "rimanda_a_roadmap": False, "rimanda_a_milestone": False}
        self.assertEqual(len(md.problemi(m, 150)), 6)

    def test_il_tetto_e_inclusivo(self):
        self.assertEqual(md.problemi(self.base(), 100), [])


class TestSulRepoVero(unittest.TestCase):
    def test_check_esce_0_e_json_valido(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = md.main(["--check", "--json"])
        d = json.loads(out.getvalue())
        self.assertEqual(rc, 0, d["problemi"])
        for k in ("readme", "diagrammi", "docs", "debito_struttura", "link_rotti"):
            self.assertIn(k, d)

    def test_tetti_illeggibili_danno_errore(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(md.ErroreUso):
                md.tetti(Path(t))


if __name__ == "__main__":
    unittest.main()
