"""R-358: il banco d'invarianza di ADR-0111 (`impronte.py`) gira in CI, e quando
è rosso dice quanto è cambiata ogni riga e che cosa fare."""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import gate_locale as G  # noqa: E402

PERCORSO = ROOT / "plans" / "esperimenti" / "sistemi-plugin-2026-11-07" / "impronte.py"
_spec = importlib.util.spec_from_file_location("impronte_sistemi", PERCORSO)
I = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(I)


def voce(byte: int, sha: str, uscita: int = 0) -> dict:
    return {"byte": byte, "sha256": sha * 64, "uscita": uscita}


class TestIlRossoSiSpiega(unittest.TestCase):
    COMANDI = {"ferma": ["scripts/ferma.py"], "mossa": ["scripts/mossa.py", "--seed", "42"]}

    def _confronta(self, prima: dict, ora: dict) -> "tuple[int, str]":
        with tempfile.TemporaryDirectory() as d:
            foto = Path(d) / "IMPRONTE.json"
            foto.write_text(json.dumps(prima), encoding="utf-8")
            per_argv = {tuple(self.COMANDI[k]): v for k, v in ora.items()}
            out = io.StringIO()
            with mock.patch.object(I, "FILE", foto), mock.patch.object(I, "COMANDI", self.COMANDI), \
                    mock.patch.object(I, "impronta", lambda a: per_argv[tuple(a)]), \
                    contextlib.redirect_stdout(out):
                rc = I.main(["--confronta"])
            self.assertEqual(json.loads(foto.read_text(encoding="utf-8")), prima, "--confronta non scrive")
            return rc, out.getvalue()

    def test_la_riga_rossa_dice_prima_e_dopo_e_il_comando(self):
        rc, testo = self._confronta({"ferma": voce(10, "a"), "mossa": voce(959, "b")},
                                    {"ferma": voce(10, "a"), "mossa": voce(1204, "c", uscita=1)})
        self.assertEqual(rc, 1)
        self.assertIn("959 → 1204 byte", testo)
        self.assertIn("uscita 0 → 1", testo)
        self.assertIn("bbbbbbbbbbbb → cccccccccccc", testo)
        self.assertIn("python3 scripts/mossa.py --seed 42", testo)
        self.assertNotIn("scripts/ferma.py", testo)

    def test_il_rosso_dice_che_cosa_fare(self):
        _, testo = self._confronta({"ferma": voce(10, "a"), "mossa": voce(1, "b")},
                                   {"ferma": voce(10, "a"), "mossa": voce(2, "c")})
        for pezzo in ("diff", "MS-0185", "MS-0594", "--scrivi"):
            self.assertIn(pezzo, testo)

    def test_una_riga_senza_fotografia_non_rompe(self):
        rc, testo = self._confronta({"ferma": voce(10, "a")},
                                    {"ferma": voce(10, "a"), "mossa": voce(2, "c")})
        self.assertEqual(rc, 1)
        self.assertIn("non è nella fotografia", testo)

    def test_il_verde_non_aggiunge_istruzioni(self):
        uguali = {"ferma": voce(10, "a"), "mossa": voce(2, "c")}
        rc, testo = self._confronta(uguali, uguali)
        self.assertEqual(rc, 0)
        self.assertNotIn("--scrivi", testo)


class TestIlBancoGiraInCi(unittest.TestCase):
    def test_un_passo_bloccante_del_job_validate_e_del_pre_push(self):
        elenco = G.passi()
        G.filtra(elenco, pre_push=True)
        passi = [v for v in elenco if "sistemi-plugin-2026-11-07/impronte.py --confronta" in v["run"]]
        self.assertEqual(len(passi), 1)
        self.assertFalse(passi[0]["avviso"])
        self.assertIsNone(passi[0]["salta"])


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
