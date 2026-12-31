"""R-303: dmcore/gh.py, l'unico punto da cui gli script chiamano `gh api`. Con un `gh` finto sul PATH."""
from __future__ import annotations

import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))

from dmcore import gh  # noqa: E402


def gh_finto(corpo: str) -> Path:
    """Una cartella con un eseguibile `gh` che esegue `corpo` (sh); restituisce la cartella."""
    d = Path(tempfile.mkdtemp())
    f = d / "gh"
    f.write_text("#!/bin/sh\n" + corpo + "\n", encoding="utf-8")
    f.chmod(f.stat().st_mode | stat.S_IEXEC)
    return d


class TestGh(unittest.TestCase):
    def con(self, corpo: str):
        d = gh_finto(corpo)
        vecchio = os.environ["PATH"]
        os.environ["PATH"] = f"{d}:{vecchio}"
        self.addCleanup(os.environ.__setitem__, "PATH", vecchio)

    def test_json(self):
        self.con('echo \'{"a": 1}\'')
        self.assertEqual(gh.api("repos/x/y"), {"a": 1})

    def test_le_pagine_si_uniscono_in_una_lista(self):
        self.con('echo \'[[1,2],[3],[]]\'')
        self.assertEqual(gh.api("repos/x/y/pulls", paginate=True), [1, 2, 3])

    def test_paginate_passa_i_flag_a_gh(self):
        self.con('echo "[[\\"$*\\"]]"')
        self.assertEqual(gh.api("p", paginate=True), ["api --paginate --slurp p"])

    def test_errore_di_gh_diventa_gherror_col_messaggio(self):
        self.con('echo "HTTP 404 Not Found" >&2; exit 1')
        with self.assertRaises(gh.GhError) as c:
            gh.api("repos/x/y")
        self.assertIn("404", str(c.exception))

    def test_gherror_e_un_runtimeerror(self):
        # gli script che prendevano RuntimeError continuano a prenderlo
        self.assertTrue(issubclass(gh.GhError, RuntimeError))

    def test_risposta_non_json(self):
        self.con('echo "non json"')
        with self.assertRaises(gh.GhError):
            gh.api("repos/x/y")

    def test_gh_assente(self):
        vecchio = os.environ["PATH"]
        os.environ["PATH"] = tempfile.mkdtemp()
        self.addCleanup(os.environ.__setitem__, "PATH", vecchio)
        with self.assertRaises(gh.GhError) as c:
            gh.api("repos/x/y")
        self.assertIn("non è installato", str(c.exception))

    def test_il_timeout_e_un_errore_ordinato(self):
        self.con("sleep 5")
        with self.assertRaises(gh.GhError) as c:
            gh.api("repos/x/y", timeout=1)
        self.assertIn("nessuna risposta", str(c.exception))

    def test_il_token_va_solo_in_quella_chiamata(self):
        self.con('echo "{\\"t\\": \\"$GH_TOKEN\\"}"')
        self.assertEqual(gh.api("p", token="segreto"), {"t": "segreto"})
        self.assertNotEqual(os.environ.get("GH_TOKEN"), "segreto")

    def test_scrittura_con_corpo_su_stdin(self):
        self.con('cat')
        self.assertEqual(gh.api_args(["-X", "POST", "repos/x/y"], corpo={"k": "v"}), {"k": "v"})

    def test_risposta_vuota_nelle_scritture_e_un_dizionario_vuoto(self):
        self.con("true")
        self.assertEqual(gh.api_args(["repos/x/y"]), {})


if __name__ == "__main__":
    unittest.main()
