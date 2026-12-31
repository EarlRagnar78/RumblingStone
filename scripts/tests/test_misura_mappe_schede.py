"""`misura_mappe_schede --check` è stable dal 2026-12-23: un peggioramento deve farlo uscire 1."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import misura_mappe_schede as M  # noqa: E402


class TestCheck(unittest.TestCase):
    """Sul repo vero; indice delle schede e mappe si leggono una volta per tutte le prove."""

    @classmethod
    def setUpClass(cls):
        cls.indice, cls.tutte = M.indice_schede(), M.mappe()
        misure = [M.misura(m, cls.indice) for m in cls.tutte]
        cls.oggi = {k: sum(v[k] for v in misure) for k in M.MISURE}

    def _check(self, **variazione) -> int:
        prima = {k: self.oggi[k] + variazione.get(k, 0) for k in self.oggi}
        with tempfile.TemporaryDirectory() as d:
            registro = Path(d) / "mappe-schede.json"
            registro.write_text(json.dumps({"totale": prima}), encoding="utf-8")
            return self._main(registro)

    def _main(self, registro: Path) -> int:
        with mock.patch.object(M, "REGISTRO", registro), \
                mock.patch.object(M, "indice_schede", return_value=self.indice), \
                mock.patch.object(M, "mappe", return_value=self.tutte), \
                redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            return M.main(["--check"])

    def test_senza_peggioramenti_esce_0(self):
        self.assertEqual(self._check(), 0)

    def test_ogni_misura_al_peggio_esce_1(self):
        for chiave in M.MISURE:
            if chiave == "nominate":     # conta le unità, non è un difetto
                continue
            with self.subTest(chiave):
                self.assertEqual(self._check(**{chiave: 1 if chiave == "collegate" else -1}), 1)

    def test_senza_registro_esce_1(self):
        # un cancello stable senza il suo tetto non deve passare
        self.assertEqual(self._main(Path("registro-che-non-esiste.json")), 1)
