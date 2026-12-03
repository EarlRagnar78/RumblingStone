"""La prova a secco della distribuzione (R-138): verifiche pure e gestione del token."""
import contextlib
import io
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import distribuzione_dry_run as d

IMPOSTAZIONI_OK = '{"allow_auto_merge": true, "allow_squash_merge": true}'
REGOLE_OK = '[{"type":"pull_request"},{"type":"non_fast_forward"}]'


def _esegui():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = d.main([])
    return rc, buf.getvalue()


class TestVerifichePure(unittest.TestCase):
    def test_impostazioni_ok_e_mancanti(self):
        self.assertEqual(d.impostazioni({"allow_auto_merge": True, "allow_squash_merge": True}), [])
        self.assertEqual(
            d.impostazioni({"allow_auto_merge": False, "allow_squash_merge": True}),
            ["auto-merge spento"],
        )
        self.assertEqual(len(d.impostazioni({})), 2)

    def test_regole_main(self):
        self.assertEqual(d.regole_main([{"type": "pull_request"}, {"type": "non_fast_forward"}]), [])
        self.assertEqual(d.regole_main([{"type": "pull_request"}]), ["force push non bloccato su main"])
        self.assertEqual(len(d.regole_main([])), 2)


class TestToken(unittest.TestCase):
    def test_token_da_ambiente_e_non_su_argv(self):
        """Il token si legge da DISTRIB_TOKEN: su argv finirebbe nella lista dei processi."""
        visti = []

        def finto(cmd, **kw):
            visti.append((cmd, kw.get("env", {}).get("GH_TOKEN")))
            out = IMPOSTAZIONI_OK if cmd[2].endswith("Rumblingstone") else REGOLE_OK
            return subprocess.CompletedProcess(cmd, 0, out, "")

        with mock.patch.object(d.subprocess, "run", finto), \
                mock.patch.object(d, "divergenza", lambda *a, **k: {"commit_nostri": 0}), \
                mock.patch.dict(os.environ, {"DISTRIB_TOKEN": "sekret"}):
            rc, out = _esegui()
        self.assertEqual(rc, 0)
        self.assertTrue(all("sekret" not in " ".join(c) for c, _ in visti))
        self.assertTrue(all(t == "sekret" for _, t in visti))
        self.assertNotIn("sekret", out)

    def test_senza_token_esce_2(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DISTRIB_TOKEN", None)
            self.assertEqual(d.main([]), 2)

    def test_errore_di_gh_non_fa_trapelare_il_token(self):
        def finto(cmd, **kw):
            return subprocess.CompletedProcess(cmd, 1, "", "HTTP 403 con sekret nel messaggio")

        with mock.patch.object(d.subprocess, "run", finto), \
                mock.patch.dict(os.environ, {"DISTRIB_TOKEN": "sekret"}):
            rc, out = _esegui()
        self.assertEqual(rc, 1)
        self.assertNotIn("sekret", out)
        self.assertIn("HTTP 403", out)

    def test_regole_main_chiamate_una_volta(self):
        chiamate = []

        def finto(cmd, **kw):
            chiamate.append(cmd[2])
            out = "[]" if cmd[2].endswith("main") else IMPOSTAZIONI_OK
            return subprocess.CompletedProcess(cmd, 0, out, "")

        with mock.patch.object(d.subprocess, "run", finto), \
                mock.patch.object(d, "divergenza", lambda *a, **k: {}), \
                mock.patch.dict(os.environ, {"DISTRIB_TOKEN": "t"}):
            rc, _ = _esegui()
        self.assertEqual(rc, 1)
        self.assertEqual(sum(c.endswith("rules/branches/main") for c in chiamate), 1)


if __name__ == "__main__":
    unittest.main()
