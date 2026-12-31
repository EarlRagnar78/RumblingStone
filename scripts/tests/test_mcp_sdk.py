"""Il server MCP con l'SDK ufficiale contro quello a mano (R-305, canale testing).

Senza il pacchetto `mcp` (non e' in requirements-dev.txt: lo porta il job `mcp-sdk`
della CI) i test che lo richiedono si saltano; quelli della misura girano sempre.
"""
from __future__ import annotations

import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))

import misura_mcp_sdk as M  # noqa: E402

HA_SDK = importlib.util.find_spec("mcp") is not None


class TestVerdetto(unittest.TestCase):
    ok = ({"parita": 1.0}, {"sdk": 0.6, "rapporto": 16.0}, {"compilate": 4, "peso_mb": 10.1})

    def test_le_misure_di_oggi_passano(self):
        self.assertTrue(M.verdetto(*self.ok)["passa"])

    def test_il_rapporto_con_il_server_a_mano_si_riporta_e_non_decide(self):
        self.assertNotIn("avvio_rapporto", M.verdetto(*self.ok)["controlli"])

    def test_ogni_soglia_boccia(self):
        peggiori = [
            ({"parita": 0.9}, self.ok[1], self.ok[2]),
            (self.ok[0], {"sdk": 1.6, "rapporto": 2.0}, self.ok[2]),
            (self.ok[0], self.ok[1], {"compilate": 5, "peso_mb": 10.0}),
            (self.ok[0], self.ok[1], {"compilate": 4, "peso_mb": 15.5}),
        ]
        for p in peggiori:
            self.assertFalse(M.verdetto(*p)["passa"], p)


@unittest.skipUnless(HA_SDK, "pacchetto mcp non installato (canale testing)")
class TestServerConSdk(unittest.TestCase):
    def test_self_check(self):
        r = subprocess.run([sys.executable, str(M.CON_SDK), "--self-check"],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("tool", r.stdout)

    def test_parita_con_il_server_a_mano(self):
        r = M.parita()
        self.assertEqual(r["parita"], 1.0, r)


class TestServerCheMuore(unittest.TestCase):
    def test_un_server_che_esce_subito_non_da_un_traceback(self):
        r = M._sessione([sys.executable, "-c", "import sys; sys.exit(2)"], M.CHIAMATE, timeout=10)
        self.assertEqual(r["risposte"].get(1), {})
        self.assertNotIn(10, r["risposte"])

    def test_una_risposta_mancante_non_e_mai_uguale(self):
        """Se uno dei due server muore, la parità lo dice: nessuna chiamata risulta «uguale»."""
        from unittest import mock
        morto = {"risposte": {}, "stderr": "", "init_s": 0.0}
        with mock.patch.object(M, "_sessione", return_value=morto):
            r = M.parita()
        self.assertFalse(any(v["uguale"] for v in r["chiamate"]))
        self.assertFalse(r["nomi_uguali"])
        self.assertLess(r["parita"], M.SOGLIE["parita_min"])

    def test_i_rifiuti_sono_tre_e_si_confrontano_con_codice_e_messaggio(self):
        self.assertEqual(M._forma({"error": {"code": -32602, "message": "x"}}),
                         {"errore": True, "codice": -32602, "messaggio": "x"})
        self.assertNotEqual(M._forma({"error": {"code": -32603, "message": "x"}}),
                            M._forma({"error": {"code": -32602, "message": "x"}}))
        self.assertEqual(len(M.CHIAMATE), 8)


@unittest.skipUnless(HA_SDK, "serve il pacchetto `mcp`")
class TestStdinChiusoSubito(unittest.TestCase):
    """python-sdk #2678: se il client scrive tutto e chiude stdin, l'SDK perde le risposte in volo.
    `con_drain` le aspetta: tutte le 9 risposte devono arrivare, giro dopo giro."""

    def test_tutte_le_risposte_arrivano_con_stdin_chiuso_subito(self):
        banco = REPO / "plans" / "esperimenti" / "standard-vs-custom-2026-12-21" / "banco_stdin.py"
        r = subprocess.run([sys.executable, str(banco), "--giri", "3"], capture_output=True, text=True, timeout=240)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class TestSenzaSdk(unittest.TestCase):
    @unittest.skipIf(HA_SDK, "l'SDK c'e'")
    def test_esce_con_2_senza_sdk(self):
        r = subprocess.run([sys.executable, str(M.CON_SDK), "--self-check"],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
