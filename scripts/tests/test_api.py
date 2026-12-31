"""R-237: l'API REST locale (scripts/api_rotte.py) e il suo contratto."""
from __future__ import annotations

import http.client
import json
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import api_rotte  # noqa: E402
import dm  # noqa: E402
import motore_scheda  # noqa: E402
from dmcore import esecutore as e  # noqa: E402
from dmcore import interfacce as ifc  # noqa: E402
from dmcore import sistemi  # noqa: E402

TOKEN = "token-di-prova"


def _tool_finto(cartella: Path, nome: str, secondi: float) -> dict:
    """Un tool del manifest che dorme, stampa e finisce: per provare il lavoro lungo."""
    script = cartella / f"{nome}.py"
    script.write_text(f"import time\ntime.sleep({secondi})\nprint('ciao da {nome}')\n", encoding="utf-8")
    return {"id": nome, "path": str(script), "language": "python", "args": [],
            "summary": f"Tool di prova «{nome}».", "use_case": "prova", "category": "prova",
            "side_effects": {"writes_canon": False, "git_commit": False}, "exit_codes": {"0": "ok"}}


class Base(unittest.TestCase):
    scrittura = False

    @classmethod
    def crea_catalogo(cls, cartella: Path) -> dict:
        return {"lento": _tool_finto(cartella, "lento", 0.6),
                "svelto": _tool_finto(cartella, "svelto", 0.0),
                "scrive_canone": {**_tool_finto(cartella, "scrive_canone", 0.0),
                                  "side_effects": {"writes_canon": True, "git_commit": False}}}

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.catalogo = cls.crea_catalogo(Path(cls._tmp.name))
        # i tool finti sono fra gli ammessi come quelli veri: senza, la sola lettura li nega tutti
        finti = mock.patch.object(e, "ammessi",
                                  lambda vera=e.ammessi(): {**vera, "lento": {}, "svelto": {}})
        finti.start()
        cls.addClassCleanup(finti.stop)
        cls.server = api_rotte.crea_server(cls.catalogo, cls.scrittura, TOKEN, 0)
        cls.porta = cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls._tmp.cleanup()

    def chiedi(self, metodo: str, percorso: str, corpo=None, token: str | None = TOKEN, intestazioni=None,
               host: str | None = None, grezzo: bytes | None = None):
        c = http.client.HTTPConnection("127.0.0.1", self.porta, timeout=10)
        h = dict(intestazioni or {})
        if token is not None:
            h["Authorization"] = f"Bearer {token}"
        dati = grezzo if grezzo is not None else (json.dumps(corpo).encode() if corpo is not None else None)
        if dati is not None:
            h["Content-Type"] = "application/json"
        c.putrequest(metodo, percorso, skip_host=True)
        c.putheader("Host", host or f"127.0.0.1:{self.porta}")
        for k, v in h.items():
            c.putheader(k, v)
        c.putheader("Content-Length", str(len(dati or b"")))
        c.endheaders()
        try:
            if dati:
                c.send(dati)
        except (BrokenPipeError, ConnectionResetError):
            pass  # il server ha già risposto e chiuso: un corpo troppo grande si rifiuta senza leggerlo
        r = c.getresponse()
        testo = r.read().decode("utf-8")
        c.close()
        return r.status, (json.loads(testo) if testo else None), dict(r.getheaders())


class TestSicurezza(Base):
    def test_solo_loopback_il_server_si_lega_a_127_0_0_1(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")
        self.assertFalse(hasattr(api_rotte.Server.__init__, "host"))
        import inspect
        self.assertNotIn("host", inspect.signature(api_rotte.Server.__init__).parameters)

    def test_solo_loopback_un_host_diverso_e_rifiutato(self):
        stato, dati, _ = self.chiedi("GET", "/v1/salute", host="evil.example:80")
        self.assertEqual(stato, 403)
        self.assertIn("127.0.0.1", dati["errore"])

    def test_senza_token_la_richiesta_e_rifiutata(self):
        stato, _, h = self.chiedi("GET", "/v1/salute", token=None)
        self.assertEqual(stato, 401)
        self.assertEqual(h.get("WWW-Authenticate"), "Bearer")

    def test_senza_token_valido_un_token_sbagliato_e_rifiutato(self):
        self.assertEqual(self.chiedi("GET", "/v1/tool", token="sbagliato")[0], 401)
        self.assertEqual(self.chiedi("POST", "/v1/tool/svelto", {}, token="sbagliato")[0], 401)

    def test_canone_un_tool_che_scrive_e_rifiutato_in_sola_lettura(self):
        stato, dati, _ = self.chiedi("POST", "/v1/tool/scrive_canone", {})
        self.assertEqual(stato, 403)
        self.assertIn("sola lettura", dati["errore"])

    def test_canone_un_tool_sconosciuto_e_404_e_una_rotta_sconosciuta_pure(self):
        self.assertEqual(self.chiedi("POST", "/v1/tool/non_esiste", {})[0], 404)
        self.assertEqual(self.chiedi("GET", "/v1/altro")[0], 404)

    def test_corpo_non_valido_e_rifiutato(self):
        self.assertEqual(self.chiedi("POST", "/v1/tool/svelto", grezzo=b"{non json")[0], 400)
        self.assertEqual(self.chiedi("POST", "/v1/tool/svelto", grezzo=b"[1, 2]")[0], 400)
        self.assertEqual(self.chiedi("POST", "/v1/tool/svelto", {"x": "y" * (api_rotte.TETTO_CORPO + 1)})[0], 413)
        self.assertEqual(self.chiedi("POST", "/v1/tool/svelto", {"sconosciuto": 1})[0], 422)

    def test_metodo_non_ammesso_dice_quali_lo_sono(self):
        stato, _, h = self.chiedi("PUT", "/v1/tool/svelto", {})
        self.assertEqual(stato, 405)
        self.assertEqual(h.get("Allow"), "POST")


class TestRobustezza(Base):
    def test_corpo_con_content_length_negativo_e_rifiutato(self):
        c = http.client.HTTPConnection("127.0.0.1", self.porta, timeout=10)
        c.putrequest("POST", "/v1/tool/svelto", skip_host=True)
        c.putheader("Host", f"127.0.0.1:{self.porta}")
        c.putheader("Authorization", f"Bearer {TOKEN}")
        c.putheader("Content-Length", "-1")
        c.endheaders()
        self.assertEqual(c.getresponse().status, 400)
        c.close()

    def test_transfer_encoding_e_rifiutato(self):
        stato, _, _ = self.chiedi("POST", "/v1/tool/svelto", {}, intestazioni={"Transfer-Encoding": "chunked"})
        self.assertEqual(stato, 501)

    def test_prefer_con_parametri_vale_ancora(self):
        stato, _, _ = self.chiedi("POST", "/v1/tool/svelto", {}, intestazioni={"Prefer": "respond-async; wait=5"})
        self.assertEqual(stato, 202)

    def test_lavoro_oltre_il_tetto_dei_lavori_in_corso_risponde_429(self):
        anteriore = api_rotte.TETTO_IN_CORSO
        api_rotte.TETTO_IN_CORSO = 2
        try:
            stati = [self.chiedi("POST", "/v1/tool/lento", {}, intestazioni={"Prefer": "respond-async"})
                     for _ in range(4)]
            self.assertEqual([s[0] for s in stati][:2], [202, 202])
            self.assertIn(429, [s[0] for s in stati])
            self.assertEqual([s for s in stati if s[0] == 429][0][2].get("Retry-After"), "5")
        finally:
            api_rotte.TETTO_IN_CORSO = anteriore
            time.sleep(1.0)

    def test_un_token_troppo_corto_non_parte(self):
        self.assertEqual(api_rotte.serve(0, False, "corto", 5, False), 2)
        self.assertEqual(api_rotte.serve(0, False, None, 5, False), 2)


class TestRotte(Base):
    def test_salute_e_elenco(self):
        stato, dati, _ = self.chiedi("GET", "/v1/salute")
        self.assertEqual((stato, dati["sola_lettura"], dati["tool"]), (200, True, 3))
        stato, dati, _ = self.chiedi("GET", "/v1/tool")
        self.assertEqual(stato, 200)
        self.assertEqual({t["name"] for t in dati["tool"]}, set(self.catalogo))

    def test_tool_sincrono_restituisce_la_busta(self):
        stato, busta, _ = self.chiedi("POST", "/v1/tool/svelto", {})
        self.assertEqual(stato, 200)
        self.assertTrue(busta["ok"])
        self.assertIn("ciao da svelto", busta["stdout"])
        self.assertEqual(busta["versione"], e.VERSIONE_BUSTA)

    def test_lavoro_lungo_risponde_202_e_si_interroga(self):
        stato, dati, h = self.chiedi("POST", "/v1/tool/lento", {}, intestazioni={"Prefer": "respond-async"})
        self.assertEqual(stato, 202)
        self.assertEqual(h.get("Preference-Applied"), "respond-async")
        self.assertEqual(h["Location"], f"/v1/lavori/{dati['id']}")
        stato, primo, _ = self.chiedi("GET", h["Location"])
        self.assertEqual((stato, primo["stato"], primo["busta"]), (200, "in_corso", None))
        for _ in range(60):
            stato, v, _ = self.chiedi("GET", h["Location"])
            if v["stato"] == "finito":
                break
            time.sleep(0.1)
        self.assertEqual(v["stato"], "finito")
        self.assertTrue(v["busta"]["ok"])
        self.assertIn("ciao da lento", v["busta"]["stdout"])

    def test_lavoro_sconosciuto_e_404_e_il_rifiuto_arriva_prima_del_lavoro(self):
        self.assertEqual(self.chiedi("GET", "/v1/lavori/0123456789abcdef")[0], 404)
        # un tool che scrive non diventa un lavoro: il rifiuto è immediato, senza 202
        stato, _, _ = self.chiedi("POST", "/v1/tool/scrive_canone", {}, intestazioni={"Prefer": "respond-async"})
        self.assertEqual(stato, 403)

    def test_lavoro_la_tabella_scarta_i_finiti_piu_vecchi(self):
        anteriore = api_rotte.TETTO_LAVORI
        api_rotte.TETTO_LAVORI = 3
        try:
            ids = []
            for _ in range(6):
                _, d, _ = self.chiedi("POST", "/v1/tool/svelto", {}, intestazioni={"Prefer": "respond-async"})
                ids.append(d["id"])
                time.sleep(0.3)
            esistenti = [i for i in ids if self.chiedi("GET", f"/v1/lavori/{i}")[0] == 200]
            self.assertLessEqual(len(esistenti), 4)
            self.assertNotIn(ids[0], esistenti)
        finally:
            api_rotte.TETTO_LAVORI = anteriore


class TestScrittura(Base):
    scrittura = True

    def test_canone_con_allow_write_il_tool_che_scrive_parte(self):
        stato, busta, _ = self.chiedi("POST", "/v1/tool/scrive_canone", {})
        self.assertEqual((stato, busta["ok"]), (200, True))
        self.assertEqual(self.chiedi("GET", "/v1/salute")[1]["sola_lettura"], False)


class TestSistema(Base):
    """Un tool che cambia la macchina (`side_effects.system`) non parte dall'API, nemmeno con --allow-write."""

    scrittura = True

    @classmethod
    def crea_catalogo(cls, cartella: Path) -> dict:
        return api_rotte.e.carica()                 # il catalogo vero, quello di `dm.py api`

    def test_sistema_homebrewery_e_404_e_non_lancia_niente(self):
        with mock.patch.object(api_rotte.e.subprocess, "run") as run:
            for nome in ("homebrewery_setup", "homebrewery_start", "homebrewery_docker",
                         "homebrewery_docker_stop"):
                stato, _, corpo = self.chiedi("POST", f"/v1/tool/{nome}", {})
                self.assertEqual(stato, 404, (nome, corpo))
        run.assert_not_called()


class TestMotore(Base):
    """R-239: il motore di regole nel contratto e nell'API (ADR-0181 §7)."""

    @classmethod
    def crea_catalogo(cls, cartella: Path) -> dict:
        return {"verifica_scheda": e.carica()["verifica_scheda"]}   # il tool vero, col suo manifest

    def test_motore_elenco_dei_sistemi_attivi_e_dei_motori(self):
        stato, dati, _ = self.chiedi("GET", "/v1/motori")
        self.assertEqual(stato, 200)
        self.assertEqual(dati["sistemi_attivi"], sistemi.attivi())
        self.assertEqual(dati["motori"], list(motore_scheda.MOTORI))

    def test_motore_i_sistemi_attivi_si_leggono_da_sistemi_toml_a_ogni_richiesta(self):
        with mock.patch.object(sistemi, "attivi", return_value=["pf2e"]):
            self.assertEqual(self.chiedi("GET", "/v1/motori")[1]["sistemi_attivi"], ["pf2e"])

    def test_motore_e_una_enumerazione_del_contratto(self):
        contratto = json.loads(ifc.OPENAPI_FILE.read_text(encoding="utf-8"))
        self.assertEqual(contratto["components"]["schemas"]["Motore"]["enum"], list(motore_scheda.MOTORI))
        self.assertIn("/v1/motori", contratto["paths"])

    def test_motore_sconosciuto_e_rifiutato_con_un_errore_del_contratto(self):
        stato, dati, _ = self.chiedi("POST", "/v1/tool/verifica_scheda",
                                     {"percorsi": "Bestiario", "motore": "dnd5e"})
        self.assertEqual(stato, 422)
        self.assertIn("srd35, dnd35, pf1e, rumblingstone", dati["errore"])
        contratto = json.loads(ifc.OPENAPI_FILE.read_text(encoding="utf-8"))
        self.assertIn("422", contratto["paths"]["/v1/tool/verifica_scheda"]["post"]["responses"])


class TestCarico(unittest.TestCase):
    def test_carico_lo_script_gira_e_misura_una_corsa_breve(self):
        sys.path.insert(0, str(ROOT / "scripts" / "tests"))
        import carico_api
        self.assertEqual(carico_api.main(["--check", "--rps", "4", "--secondi", "1"]), 0)


class TestContratto(unittest.TestCase):
    def test_contratto_le_rotte_del_server_e_del_contratto_coincidono(self):
        self.assertEqual(api_rotte.controlla_rotte(), [])

    def test_contratto_api_check_esce_0_sul_repo(self):
        self.assertEqual(dm.main(["api", "--check"]), 0)

    def test_contratto_non_si_abilita_la_scrittura_in_sola_lettura(self):
        self.assertEqual(dm.main(["--sola-lettura", "api", "--allow-write"]), 2)


class TestCosaNonEsceDallApi(Base):
    """Con la scrittura abilitata e il catalogo vero: i server e gli scarichi non ci sono."""

    scrittura = True

    @classmethod
    def crea_catalogo(cls, cartella: Path) -> dict:
        return e.carica()

    def test_server_e_scarichi_non_partono_dall_api(self):
        for nome in ("avvia_languagetool", "mcp_server", "mcp_server_sdk"):
            with self.subTest(nome):
                stato, corpo = self.chiedi("POST", f"/v1/tool/{nome}", corpo={})[:2]
                self.assertEqual(stato, 404, corpo)

if __name__ == "__main__":
    unittest.main()
