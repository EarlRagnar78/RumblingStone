"""R-235: la porta del motore. Banco prima/dopo, difese S-1..S-6, busta, --json di dm.py."""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "tests"))

import api_rotte  # noqa: E402
import mcp_server  # noqa: E402
from dmcore import esecutore as e  # noqa: E402
import cattura_uscite_tool as cattura  # noqa: E402

CATALOGO = e.carica()
CAMPIONE = ["build_legend", "claudeignore_deny", "componenti", "indice_prompt",
            "regole_claude", "validate_norme_editoriali"]
COMANDI_JSON = [["sistemi", "--json"], ["doctor", "--json", "--ci"], ["bestiario", "--json"]]
SCRIVONO_FILE = ["build_emoji_noto", "dm_dossier", "hype_homebrew", "next_session",
                 "session_recap", "update_xp"]


class TestBancoPrimaDopo(unittest.TestCase):
    def test_invarianza_descrittori_e_righe_di_comando_come_nella_foto(self):
        """I descrittori MCP e le righe di comando sono quelli della foto di prima."""
        self.assertEqual(cattura.main([]), 0)

    def test_invarianza_l_esecutore_riproduce_il_lancio_nudo(self):
        """La busta ha l'uscita e il codice che si avrebbero lanciando la riga a mano.

        La foto di prima (`uscite-tool-prima.json`) e' la prova una tantum che il
        refactoring non ha cambiato le uscite; qui si tiene viva la proprieta' che
        conta, senza congelare testi che cambiano col contenuto del repo.
        """
        for nome in CAMPIONE:
            with self.subTest(nome):
                t = CATALOGO[nome]
                argv = e.costruisci(t, {})
                nudo = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True,
                                      env={**os.environ, "PYTHONIOENCODING": "utf-8"})
                b = e.esegui(t, argv)
                self.assertEqual(b["codice"], nudo.returncode)
                self.assertEqual(b["stdout"], nudo.stdout)
                self.assertEqual(b["stderr"], nudo.stderr)

    def test_invarianza_il_server_non_ha_una_copia(self):
        testo = (ROOT / "scripts" / "mcp_server.py").read_text(encoding="utf-8")
        self.assertNotIn("\ndef esegui", testo)
        self.assertNotIn("\ndef costruisci", testo)
        self.assertIn("dmcore.esecutore", testo)


class TestBusta(unittest.TestCase):
    def test_un_argv_che_il_sistema_non_lancia_e_una_busta_d_errore(self):
        for argomento in ("x" * 3_000_000, "a\x00b"):
            with self.subTest(lunghezza=len(argomento)):
                b = e.esegui({"id": "finto"}, [sys.executable, "-c", "pass", argomento])
                self.assertEqual((b["ok"], b["codice"], b["errore"]), (False, None, "rifiuto"))
                self.assertTrue(b["messaggio"])

    def test_versione_e_campi(self):
        b = e.chiama(CATALOGO, "sistemi", {})
        self.assertEqual(b["versione"], e.VERSIONE_BUSTA)
        self.assertEqual(e.VERSIONE_BUSTA, 1)
        self.assertLessEqual({"tool", "ok", "codice", "stdout", "stderr", "durata_s", "troncato",
                              "senso_codice", "errore", "messaggio"}, set(b))
        self.assertTrue(b["ok"])
        self.assertEqual(b["codice"], 0)
        self.assertIsNone(b["errore"])
        json.dumps(b)  # e' JSON puro

    def test_un_codice_diverso_da_zero_e_un_risultato(self):
        t = {"id": "falso", "exit_codes": {"3": "nessuna proposta"}}
        b = e.esegui(t, [sys.executable, "-c", "import sys; print('x'); sys.exit(3)"])
        self.assertFalse(b["ok"])
        self.assertEqual(b["codice"], 3)
        self.assertEqual(b["senso_codice"], "nessuna proposta")
        self.assertTrue(e.a_mcp(b)["content"][0]["text"].startswith("[falso: uscita 3 — nessuna proposta]"))


class TestDifese(unittest.TestCase):
    def test_s1_tool_sconosciuto_e_rifiutato_in_busta(self):
        b = e.chiama(CATALOGO, "rm_rf", {})
        self.assertEqual(b["errore"], "rifiuto")
        self.assertIn("sconosciuto", b["messaggio"])
        self.assertIsNone(b["codice"])

    def test_s2_niente_shell(self):
        b = e.esegui({"id": "t"}, [sys.executable, "-c", "import sys; print(sys.argv[1:])", "a; echo $HOME"])
        self.assertIn("a; echo $HOME", b["stdout"])
        self.assertNotIn("/root", b["stdout"])

    def test_s3_chiave_sconosciuta_e_rifiutata(self):
        b = e.chiama(CATALOGO, "sistemi", {"inventata": 1})
        self.assertEqual(b["errore"], "rifiuto")
        self.assertIn("non previsti", b["messaggio"])

    def test_s4_percorso_fuori_dal_repo_e_rifiutato(self):
        con_path = next(n for n, t in CATALOGO.items()
                        if any(a["type"] == "path" for a in t.get("args", [])) and not e._scrive(t))
        t = CATALOGO[con_path]
        chiave = next(e.mcp_key(a["name"]) for a in t["args"] if a["type"] == "path")
        with self.assertRaises(e.Rifiuto):
            e.costruisci(t, {**{e.mcp_key(a["name"]): "x" for a in t["args"] if a.get("required")},
                             chiave: "/etc/passwd"})

    def test_s5_chi_scrive_non_parte_in_sola_lettura(self):
        scrivente = next(n for n, t in sorted(CATALOGO.items()) if e._scrive(t))
        b = e.chiama(CATALOGO, scrivente, {}, scrittura=False)
        self.assertEqual(b["errore"], "rifiuto")
        self.assertIn("sola lettura", b["messaggio"])

    def test_s6_timeout_e_taglia(self):
        b = e.esegui({"id": "lento"}, [sys.executable, "-c", "import time; time.sleep(5)"], timeout=1)
        self.assertEqual(b["errore"], "timeout")
        self.assertIsNone(b["codice"])
        b = e.esegui({"id": "lungo"}, [sys.executable, "-c", "print('x' * 5000)"], tetto=100)
        self.assertTrue(b["troncato"])
        self.assertLess(len(b["stdout"]), 400)


class TestJsonDm(unittest.TestCase):
    def test_json_dm_stdout_di_soli_dati(self):
        for comando in COMANDI_JSON:
            with self.subTest(comando=comando):
                r = subprocess.run([sys.executable, str(ROOT / "scripts" / "dm.py"), *comando],
                                   capture_output=True, text=True, cwd=ROOT, timeout=120)
                dati = json.loads(r.stdout)  # se c'e' una riga di troppo, qui cade
                self.assertIsInstance(dati, dict)
                self.assertIn(r.returncode, (0, 1))
                if comando[0] == "doctor":
                    self.assertEqual(dati["versione"], 1)
                    self.assertTrue(dati["controlli"])
                if comando[0] == "bestiario":
                    self.assertIn("estrai", dati["azioni"])


class TestAnnotazioniDiScrittura(unittest.TestCase):
    def test_scrittura_di_file_misurata_e_dichiarata(self):
        """Sei tool che lanciati senza argomenti scrivevano file erano marcati di sola lettura."""
        for nome in SCRIVONO_FILE:
            with self.subTest(nome):
                self.assertTrue(e._scrive(CATALOGO[nome]))
                self.assertEqual(e.chiama(CATALOGO, nome, {})["errore"], "rifiuto")
                self.assertIs(e.descrittore(nome, CATALOGO[nome])["annotations"]["readOnlyHint"], False)


class TestCosaNonEsceDalServer(unittest.TestCase):
    """Un processo che non finisce, o che installa, non parte da un client: nemmeno in scrittura."""

    MAI = ("avvia_languagetool", "mcp_server", "mcp_server_sdk")

    def test_server_e_scarichi_non_sono_nel_catalogo(self):
        for nome in self.MAI:
            with self.subTest(nome):
                self.assertNotIn(nome, CATALOGO)

    def test_rifiutati_da_mcp_anche_con_la_scrittura_abilitata(self):
        server = mcp_server.Server(CATALOGO, scrittura=True)
        for nome in self.MAI:
            with self.subTest(nome), self.assertRaises(e.Rifiuto):
                server.tools_call({"name": nome, "arguments": {}})

    def test_installare_il_bundle_non_parte_da_un_client(self):
        with self.assertRaises(e.Rifiuto) as ctx:
            e.controlla(CATALOGO, "bundle_offline", {"azione": "installa"}, scrittura=True)
        self.assertIn("dalla shell", str(ctx.exception))
        e.controlla(CATALOGO, "bundle_offline", {"azione": "elenco"}, scrittura=True)


def _vivo(pid: int) -> bool:
    """Vivo davvero: uno zombie ha finito, aspetta solo chi lo raccolga."""
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    stato = Path(f"/proc/{pid}/stat")
    try:
        return stato.read_text().rsplit(")", 1)[1].split()[0] != "Z"
    except OSError:
        return not Path("/proc").is_dir()


def _aspetta(condizione, secondi: float = 10) -> bool:
    fine = time.monotonic() + secondi
    while not condizione():
        if time.monotonic() > fine:
            return False
        time.sleep(0.02)
    return True


@unittest.skipIf(os.name != "posix", "i gruppi di processi sono POSIX; su Windows si usa taskkill /T")
class TestNipoti(unittest.TestCase):
    """S-6: «è stato fermato» vale anche per i processi che il tool ha lanciato."""

    #: il figlio lancia un nipote che dorme, ne scrive il pid e poi (forse) lo aspetta
    FIGLIO = ("import subprocess, sys, pathlib\n"
              "n = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])\n"
              "pathlib.Path(sys.argv[1]).write_text(str(n.pid))\n")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name) / "pid"
        self.addCleanup(self._pulisci)

    def _pulisci(self):
        if self.file.is_file() and self.file.read_text() and _vivo(int(self.file.read_text())):
            os.kill(int(self.file.read_text()), signal.SIGKILL)

    def _argv(self, coda: str) -> list[str]:
        return [sys.executable, "-c", self.FIGLIO + coda, str(self.file)]

    def _nipote_morto(self) -> None:
        pid = int(self.file.read_text())
        self.assertTrue(_aspetta(lambda: not _vivo(pid)), f"il nipote {pid} è ancora vivo")

    def test_il_timeout_ferma_anche_il_nipote(self):
        b = e.esegui({"id": "finto"}, self._argv("n.wait()"), timeout=2)
        self.assertEqual((b["errore"], b["codice"], b["timeout_s"]), ("timeout", None, 2))
        self.assertIn("è stato fermato", b["messaggio"])
        self._nipote_morto()

    def test_il_timeout_ferma_il_nipote_anche_se_il_figlio_e_gia_uscito(self):
        # il nipote tiene aperta la pipe: l'esecutore aspetta, e scade
        b = e.esegui({"id": "finto"}, self._argv(""), timeout=2)
        self.assertEqual(b["errore"], "timeout")
        self._nipote_morto()

    def test_ctrl_c_ferma_figlio_e_nipote_e_risale(self):
        chiamante = ("import sys; sys.path.insert(0, sys.argv[1])\n"
                     "from dmcore import esecutore as e\n"
                     "try:\n    e.esegui({'id': 'finto'}, sys.argv[2:], timeout=60)\n"
                     "except KeyboardInterrupt:\n    sys.exit(42)\n")
        p = subprocess.Popen([sys.executable, "-c", chiamante, str(ROOT / "scripts"),
                              *self._argv("n.wait()")], start_new_session=True)
        self.addCleanup(p.kill)
        self.assertTrue(_aspetta(lambda: self.file.is_file() and self.file.read_text()))
        os.killpg(p.pid, signal.SIGINT)          # quello che fa il terminale al Ctrl+C
        self.assertEqual(p.wait(timeout=20), 42)
        self._nipote_morto()

    def test_chiudere_l_api_ferma_i_lavori_in_corso(self):
        # i lavori girano in un thread: il Ctrl+C lì non arriva
        server = api_rotte.crea_server({}, False, "token-di-prova-lungo", 0)
        server.lavori.avvia({"id": "finto"}, self._argv("n.wait()"), 60)
        self.assertTrue(_aspetta(lambda: self.file.is_file() and self.file.read_text()))
        server.server_close()
        self._nipote_morto()

    def test_il_ctrl_c_ferma_i_tool_dei_thread_e_passa_al_gestore_di_prima(self):
        visti: list[int] = []
        prima = signal.signal(signal.SIGINT, lambda n, _f: visti.append(n))
        self.addCleanup(signal.signal, signal.SIGINT, prima)
        e.ferma_ai_segnali(signal.SIGINT)
        esito: list[dict] = []
        filo = threading.Thread(target=lambda: esito.append(
            e.esegui({"id": "finto"}, self._argv("n.wait()"), timeout=60)))
        filo.start()
        self.assertTrue(_aspetta(lambda: self.file.is_file() and self.file.read_text()))
        signal.raise_signal(signal.SIGINT)
        filo.join(20)
        self.assertEqual(visti, [signal.SIGINT])
        self.assertFalse(filo.is_alive())
        self._nipote_morto()


class TestSenzaKillpg(unittest.TestCase):
    def test_su_windows_l_albero_si_ferma_con_taskkill(self):
        p = mock.Mock(pid=4321)
        with mock.patch.object(e, "_GRUPPI", False), mock.patch.object(e.subprocess, "run") as run:
            e._segnala_albero(p)
        self.assertEqual(run.call_args.args[0], ["taskkill", "/T", "/F", "/PID", "4321"])
        p.kill.assert_called_once_with()

if __name__ == "__main__":
    unittest.main()
