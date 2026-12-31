"""R-238: l'interfaccia locale (interfacce/locale/), il ripiego senza Foundry.

Parla solo con l'API (`scripts/api_rotte.py`), senza importare il motore. Un tool nuovo del
catalogo compare senza codice d'interfaccia (`tool_finto`); l'interfaccia non esce da 127.0.0.1
(`senza_rete`).
"""
from __future__ import annotations

import ast
import contextlib
import hashlib
import http.client
import http.server
import io
import json
import os
import socket
import sys
import tempfile
import threading
import tomllib
import unittest
import urllib.parse
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT))

import api_rotte  # noqa: E402
import session_wizard  # noqa: E402
from dmcore import esecutore  # noqa: E402
from dmcore import interfacce as ifc  # noqa: E402
from dmcore import sistemi  # noqa: E402
from interfacce.locale import client, moduli, pagine, schermate, server  # noqa: E402
from interfacce.locale.server import Interfaccia  # noqa: E402

LOCALE = ROOT / "interfacce" / "locale"
TOKEN = "token-di-prova-lungo"


def _finto(cartella: Path) -> dict:
    """Un tool che il manifest vero non ha: cinque tipi di parametro, stampa gli argomenti."""
    script = cartella / "tool_finto.py"
    script.write_text("import sys\nprint('ARGV', sys.argv[1:])\n", encoding="utf-8")
    def a(nome, tipo, **kw):
        return {"name": nome, "type": tipo, "required": False, "default": None, "choices": None,
                "repeatable": False, "desc": f"parametro {nome}", **kw}
    return {"id": "tool_finto", "path": str(script), "language": "python",
            "args": [a("--nome", "str", required=True), a("--livello", "int"), a("--forza", "float"),
                     a("--attivo", "bool"), a("--scelta", "choice", choices=["uno", "due"]),
                     a("--tag", "str", repeatable=True)],
            "summary": "Tool di prova <b>finto</b>.", "use_case": "prova", "category": "prova",
            "side_effects": {"writes_canon": False, "git_commit": False}, "exit_codes": {"0": "ok"}}


def _ammetti(cls, catalogo: dict) -> None:
    """I tool finti fra gli ammessi, con tutti i loro argomenti: senza, la sola lettura li nega."""
    voci = {n: {"argomenti": [a["name"].lstrip("-") for a in t["args"] if not a.get("choices")],
                "scelte": {a["name"].lstrip("-"): "*" for a in t["args"] if a.get("choices")}}
            for n, t in catalogo.items()}
    finti = mock.patch.object(esecutore, "ammessi", lambda vera=esecutore.ammessi(): {**vera, **voci})
    finti.start()
    cls.addClassCleanup(finti.stop)


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cat = {"tool_finto": _finto(Path(cls._tmp.name))}
        _ammetti(cls, cat)
        cls.api = api_rotte.crea_server(cat, False, TOKEN, 0)
        threading.Thread(target=cls.api.serve_forever, daemon=True).start()
        cls.ui = Interfaccia(client.Client(f"http://127.0.0.1:{cls.api.server_address[1]}", TOKEN))
        threading.Thread(target=cls.ui.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        for s in (cls.ui, cls.api):
            s.shutdown()
            s.server_close()
        cls._tmp.cleanup()

    def chiedi(self, metodo, percorso, corpo=None, intest=None):
        c = http.client.HTTPConnection("127.0.0.1", self.ui.porta, timeout=20)
        h = {"Host": f"127.0.0.1:{self.ui.porta}", **(intest or {})}
        if corpo is not None:
            corpo = urllib.parse.urlencode(corpo)
            h["Content-Type"] = "application/x-www-form-urlencoded"
        c.request(metodo, percorso, body=corpo, headers=h)
        r = c.getresponse()
        out = (r.status, r.read().decode(), dict(r.getheaders()))
        c.close()
        return out


def _finto_motore(cartella: Path, nome: str, scelte: list[str] | None) -> dict:
    """Un tool con `--motore`: di regole se ha le scelte, altro (come gpu_orchestra) se non le ha."""
    t = _finto(cartella)
    t["id"] = nome
    t["args"] = [{"name": "--motore", "type": "str", "required": False, "default": None,
                  "choices": scelte, "repeatable": False, "desc": "motore"}]
    return t


class TestMotore(unittest.TestCase):
    """R-239: il selettore del motore di regole."""

    MOTORI = ["srd35", "dnd35", "pf1e", "rumblingstone"]
    chiedi = Base.chiedi

    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        d = Path(cls._tmp.name)
        cat = {"regole": _finto_motore(d, "regole", cls.MOTORI), "grafica": _finto_motore(d, "grafica", None)}
        _ammetti(cls, cat)
        cls.api = api_rotte.crea_server(cat, False, TOKEN, 0)
        threading.Thread(target=cls.api.serve_forever, daemon=True).start()
        cls.ui = Interfaccia(client.Client(f"http://127.0.0.1:{cls.api.server_address[1]}", TOKEN))
        threading.Thread(target=cls.ui.serve_forever, daemon=True).start()

    tearDownClass = classmethod(Base.tearDownClass.__func__)

    def _origine(self):
        return {"Origin": f"http://127.0.0.1:{self.ui.porta}"}

    def test_motore_il_selettore_e_in_prima_pagina_con_i_sistemi_attivi(self):
        st, corpo, _ = self.chiedi("GET", "/")
        self.assertEqual(st, 200)
        self.assertIn('action="/motore"', corpo)
        for m in self.MOTORI:
            self.assertIn(f'<option value="{m}">', corpo)
        self.assertIn("Sistemi attivi: dnd35, pf1e", corpo)

    def test_motore_scelto_arriva_solo_ai_tool_che_lo_accettano(self):
        st, _, h = self.chiedi("POST", "/motore", {"motore": "pf1e"}, self._origine())
        self.assertEqual((st, h["Location"]), (303, "/"))
        self.assertIn("HttpOnly", h["Set-Cookie"])
        self.assertIn("SameSite=Strict", h["Set-Cookie"])
        cookie = {"Cookie": h["Set-Cookie"].split(";")[0]}
        for percorso in ("/", "/tool/regole"):
            self.assertIn('<option value="pf1e" selected>', self.chiedi("GET", percorso, intest=cookie)[1])
        self.assertNotIn("pf1e", self.chiedi("GET", "/tool/grafica", intest=cookie)[1])

    def test_motore_del_modulo_arriva_al_tool(self):
        st, corpo, _ = self.chiedi("POST", "/tool/regole", {"motore": "srd35"}, self._origine())
        self.assertEqual(st, 200)
        self.assertIn("--motore=srd35", corpo)

    def test_motore_sconosciuto_non_si_sceglie(self):
        st, _, h = self.chiedi("POST", "/motore", {"motore": "dnd5e"}, self._origine())
        self.assertEqual(st, 400)
        self.assertNotIn("Set-Cookie", h)
        corpo = self.chiedi("GET", "/tool/regole", intest={"Cookie": "motore=dnd5e"})[1]
        self.assertNotIn(" selected>", corpo)
        st, corpo, _ = self.chiedi("POST", "/tool/regole", {"motore": "dnd5e"}, self._origine())
        self.assertEqual(st, 422)

    def test_motore_si_legge_anche_accanto_al_cookie_malformato_di_un_altra_app(self):
        # i cookie di 127.0.0.1 valgono su tutte le porte: arrivano anche quelli di altre app
        for altro in ('a[1]=x', 'prefs={"a":1}', 'x', 'spazio nel nome=1'):
            with self.subTest(altro=altro):
                intest = {"Cookie": f"{altro}; motore=pf1e; altro2={altro}"}
                self.assertIn('<option value="pf1e" selected>', self.chiedi("GET", "/tool/regole", intest=intest)[1])

    def test_motore_nessuno_si_accetta_e_toglie_il_cookie(self):
        st, _, h = self.chiedi("POST", "/motore", {"motore": ""}, self._origine())
        self.assertEqual((st, h["Location"]), (303, "/"))
        self.assertIn("Max-Age=0", h["Set-Cookie"])

    def test_motore_da_un_altra_origine_e_rifiutato(self):
        st, _, h = self.chiedi("POST", "/motore", {"motore": "pf1e"}, {"Origin": "http://evil.example"})
        self.assertEqual(st, 403)
        self.assertNotIn("Set-Cookie", h)


class TestModuloNativo(Base):
    """Senza htmx è il browser a fare il POST: l'`Origin` che manda dipende dalla `Referrer-Policy`."""

    def test_la_referrer_policy_lascia_al_modulo_nativo_il_suo_origin(self):
        # con `no-referrer` il Fetch standard manda `Origin: null` sui POST di navigazione
        for percorso in ("/", "/tool/tool_finto"):
            self.assertEqual(self.chiedi("GET", percorso)[2]["Referrer-Policy"], "same-origin")

    def test_origin_null_ed_estranea_restano_rifiutate(self):
        for origine in ("null", "http://evil.example", f"http://127.0.0.1:{self.ui.porta + 1}"):
            with self.subTest(origine=origine):
                st, _, _ = self.chiedi("POST", "/tool/tool_finto", {"nome": "x"}, {"Origin": origine})
                self.assertEqual(st, 403)


class TestToolFinto(Base):
    """Un tool nuovo del catalogo compare nell'interfaccia senza codice nuovo."""

    def test_tool_finto_compare_nell_elenco(self):
        st, corpo, _ = self.chiedi("GET", "/")
        self.assertEqual(st, 200)
        self.assertIn("tool_finto", corpo)
        self.assertIn("1 di 1 tool", corpo)

    def test_tool_finto_ha_un_controllo_per_ogni_tipo(self):
        st, corpo, _ = self.chiedi("GET", "/tool/tool_finto")
        self.assertEqual(st, 200)
        for atteso in ('name="nome"', 'type="number" step="1" name="livello"', 'step="any" name="forza"',
                       'type="checkbox" name="attivo"', "<select", '<option value="due">', 'name="tag"'):
            self.assertIn(atteso, corpo)
        self.assertIn("required", corpo.split('name="nome"')[1][:60])
        self.assertIn("Tool di prova &lt;b&gt;finto&lt;/b&gt;", corpo)  # il testo dell'API non è HTML

    def test_tool_finto_si_esegue_dal_modulo(self):
        st, corpo, _ = self.chiedi("POST", "/tool/tool_finto", {"nome": "Thorik", "livello": "13", "forza": "1.5",
                                                                  "attivo": "1", "scelta": "due", "tag": "a b"},
                                   {"Origin": f"http://127.0.0.1:{self.ui.porta}"})
        self.assertEqual(st, 200)
        self.assertIn("ok", corpo)
        self.assertIn("--nome", corpo)
        self.assertIn("Thorik", corpo)
        self.assertIn("13", corpo)

    def test_tool_finto_parametro_ripetibile_manda_piu_valori(self):
        _, corpo, _ = self.chiedi("GET", "/tool/tool_finto")
        self.assertIn('<textarea rows="3" name="tag"', corpo)
        st, corpo, _ = self.chiedi("POST", "/tool/tool_finto", {"nome": "x", "tag": "uno\r\ndue"},
                                   {"Origin": f"http://127.0.0.1:{self.ui.porta}"})
        self.assertEqual(st, 200)
        self.assertIn("--tag=uno", corpo)
        self.assertIn("--tag=due", corpo)

    def test_tool_finto_htmx_riceve_solo_il_frammento(self):
        _, corpo, _ = self.chiedi("POST", "/tool/tool_finto", {"nome": "x"},
                                  {"HX-Request": "true", "Origin": f"http://127.0.0.1:{self.ui.porta}"})
        self.assertNotIn("<html", corpo)
        self.assertIn("<pre>", corpo)

    def test_tool_finto_htmx_anche_gli_errori_sono_frammenti(self):
        intest = {"HX-Request": "true", "Origin": f"http://127.0.0.1:{self.ui.porta}"}
        for percorso, corpo_inviato, atteso in (("/tool/non_esiste", {}, 404),
                                                ("/tool/tool_finto", {"nome": "x" * 300_000}, 413)):
            with self.subTest(stato=atteso):
                st, corpo, _ = self.chiedi("POST", percorso, corpo_inviato, intest)
                self.assertEqual(st, atteso)
                self.assertNotIn("<html", corpo)

    def test_tool_finto_campo_numerico_sbagliato_e_400(self):
        st, corpo, _ = self.chiedi("POST", "/tool/tool_finto", {"nome": "x", "livello": "tredici"},
                                   {"Origin": f"http://127.0.0.1:{self.ui.porta}"})
        self.assertEqual(st, 400)
        self.assertIn("livello", corpo)

    def test_tool_finto_sconosciuto_e_404(self):
        self.assertEqual(self.chiedi("GET", "/tool/non_esiste")[0], 404)


class TestDifese(Base):
    def test_post_da_un_altro_sito_e_rifiutato(self):
        st, *_ = self.chiedi("POST", "/tool/tool_finto", {"nome": "x"}, {"Origin": "http://evil.example"})
        self.assertEqual(st, 403)

    def test_content_length_ostile_e_400_senza_traccia(self):
        for lunghezza in ("abc", "-5"):
            with self.subTest(lunghezza=lunghezza):
                c = http.client.HTTPConnection("127.0.0.1", self.ui.porta, timeout=10)
                c.request("POST", "/tool/tool_finto", body="", headers={
                    "Host": f"127.0.0.1:{self.ui.porta}", "Origin": f"http://127.0.0.1:{self.ui.porta}",
                    "Content-Length": lunghezza})
                self.assertEqual(c.getresponse().status, 400)

    def test_csp_vieta_base_e_oggetti(self):
        csp = self.chiedi("GET", "/")[2]["Content-Security-Policy"]
        self.assertIn("base-uri 'none'", csp)
        self.assertIn("object-src 'none'", csp)

    def test_host_estraneo_e_rifiutato(self):
        c = http.client.HTTPConnection("127.0.0.1", self.ui.porta, timeout=10)
        c.request("GET", "/", headers={"Host": "evil.example"})
        self.assertEqual(c.getresponse().status, 403)

    def test_intestazioni_di_sicurezza(self):
        _, _, h = self.chiedi("GET", "/")
        self.assertIn("default-src 'self'", h["Content-Security-Policy"])
        self.assertEqual(h["X-Content-Type-Options"], "nosniff")

    def test_il_token_non_arriva_al_browser(self):
        for percorso in ("/", "/tool/tool_finto"):
            self.assertNotIn(TOKEN, self.chiedi("GET", percorso)[1])

    def test_file_statico_sconosciuto_e_404(self):
        self.assertEqual(self.chiedi("GET", "/static/../server.py")[0], 404)
        self.assertEqual(self.chiedi("GET", "/static/htmx.min.js")[0], 200)


class TestSenzaRete(unittest.TestCase):
    """L'interfaccia non esce da 127.0.0.1: funziona con la rete spenta."""

    def test_senza_rete_l_api_deve_stare_su_loopback(self):
        for url in ("http://example.com:8765", "https://127.0.0.1:8765", "http://10.0.0.5:8765",
                    "http://127.0.0.1"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                client.base_sicura(url)
        self.assertEqual(client.base_sicura("http://localhost:8765"), "http://localhost:8765")

    def test_senza_rete_nessuna_risorsa_esterna_nelle_pagine(self):
        corpo = pagine.pagina("t", pagine.elenco([{"name": "x", "description": "d"}]))
        for esterno in ("http://", "https://", "//cdn"):
            self.assertNotIn(esterno, corpo.replace("http://127.0.0.1", ""))

    def test_senza_rete_un_redirect_dell_api_non_si_segue(self):
        class Rimanda(http.server.BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                self.send_response(302)
                self.send_header("Location", "http://127.0.0.1:9/dove-porta-il-token")
                self.end_headers()

            def log_message(self, *a):
                pass

        srv = http.server.HTTPServer(("127.0.0.1", 0), Rimanda)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            with self.assertRaises(client.ErroreApi) as cm:
                client.Client(f"http://127.0.0.1:{srv.server_address[1]}", TOKEN, timeout=3).salute()
            self.assertEqual(cm.exception.stato, 302)
        finally:
            srv.shutdown()
            srv.server_close()

    def test_senza_rete_una_porta_che_non_parla_http_da_un_errore_chiaro(self):
        ascolto = socket.create_server(("127.0.0.1", 0))

        def rispondi():
            c, _ = ascolto.accept()
            with c:
                c.recv(4096)
                c.sendall(b"SSH-2.0-altro\r\n")

        threading.Thread(target=rispondi, daemon=True).start()
        with ascolto, self.assertRaises(client.ErroreApi) as cm:
            client.Client(f"http://127.0.0.1:{ascolto.getsockname()[1]}", TOKEN, timeout=3).salute()
        self.assertEqual(cm.exception.stato, 0)

    def test_senza_rete_api_spenta_da_un_errore_chiaro(self):
        c = client.Client("http://127.0.0.1:1", TOKEN, timeout=2)
        with self.assertRaises(client.ErroreApi) as cm:
            c.salute()
        self.assertEqual(cm.exception.stato, 0)


class TestAvvio(Base):
    def test_porta_occupata_non_lascia_una_traccia(self):
        api = f"http://127.0.0.1:{self.api.server_address[1]}"
        with mock.patch.dict(os.environ, {"DM_API_TOKEN": TOKEN}), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(server.main(["--api", api, "--porta", str(self.ui.porta)]), 1)
        self.assertIn("non parto", err.getvalue())


DOMANDE = [{"chiave": "number", "titolo": "Numero sessione", "tipo": "intero"},
           {"chiave": "summary", "titolo": "Riassunto", "tipo": "testo_lungo"},
           {"chiave": "splits", "titolo": "Gruppo diviso", "tipo": "json"}]


class Registrate:
    """Un client con risposte registrate: il catalogo vero, le uscite fisse, le chiamate annotate."""

    def __init__(self, sola_lettura=True):
        self.sola = sola_lettura
        self.chiamate = []
        self.catalogo = ifc.catalogo_mcp(ifc.registro_di_catalogo(esecutore.carica()))

    def salute(self):
        return {"sola_lettura": self.sola}

    def tool(self):
        return self.catalogo

    def motori(self):
        r = ifc.registro_di_catalogo(esecutore.carica())
        return {"sistemi_attivi": sistemi.attivi(), "motori": ifc.motori(r)}

    def esegui(self, nome, args):
        self.chiamate.append((nome, args))
        out = json.dumps(DOMANDE) if args.get("domande") else f"uscita registrata di {nome}"
        return {"ok": True, "codice": 0, "durata_s": 0.1, "stdout": out, "stderr": ""}


class BaseRegistrata(Base):
    sola_lettura = True

    @classmethod
    def setUpClass(cls):
        cls.client = Registrate(cls.sola_lettura)
        cls.ui = Interfaccia(cls.client)
        threading.Thread(target=cls.ui.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.ui.shutdown()
        cls.ui.server_close()


class TestEssenzialiSchermate(BaseRegistrata):
    """I sei gruppi di funzioni essenziali, ciascuno con la sua schermata."""

    def test_essenziali_i_sei_gruppi_sono_nella_prima_pagina(self):
        _, corpo, _ = self.chiedi("GET", "/")
        self.assertEqual(len(schermate.SCHERMATE), 6)
        for s in schermate.SCHERMATE:
            self.assertIn(f'/schermata/{s.slug}', corpo)

    def test_essenziali_i_tool_delle_schermate_sono_nel_catalogo_vero(self):
        nomi = {t["name"] for t in self.client.catalogo}
        for s in schermate.SCHERMATE:
            for b in s.blocchi:
                with self.subTest(schermata=s.slug, tool=b.tool):
                    self.assertIn(b.tool, nomi)

    def test_essenziali_ogni_schermata_ha_i_moduli_dei_suoi_tool(self):
        for s in schermate.SCHERMATE:
            if s.slug == "chiusura":
                continue
            with self.subTest(schermata=s.slug):
                st, corpo, _ = self.chiedi("GET", f"/schermata/{s.slug}")
                self.assertEqual(st, 200)
                for b in s.blocchi:
                    self.assertIn(f'action="/tool/{b.tool}"', corpo)
                    self.assertIn(f'id="esito-{b.tool}"', corpo)

    def test_essenziali_lo_stato_mostra_subito_il_cruscotto(self):
        _, corpo, _ = self.chiedi("GET", "/schermata/stato")
        self.assertIn("uscita registrata di leggi_stato", corpo)

    def test_essenziali_la_chiusura_in_sola_lettura_dice_come_abilitarla(self):
        st, corpo, _ = self.chiedi("GET", "/schermata/chiusura")
        self.assertEqual(st, 200)
        self.assertIn("--allow-write", corpo)
        self.assertNotIn(("session_wizard", {"domande": True}), self.client.chiamate)


class TestEssenzialiChiusura(BaseRegistrata):
    sola_lettura = False

    def test_essenziali_le_domande_diventano_il_modulo(self):
        _, corpo, _ = self.chiedi("GET", "/schermata/chiusura")
        self.assertIn("Numero sessione", corpo)
        self.assertIn('type="number" step="1" name="number"', corpo)
        self.assertIn('<textarea rows="3" name="summary"', corpo)
        self.assertIn('hx-disabled-elt="find button"', corpo)

    def test_essenziali_le_risposte_partono_come_json(self):
        st, corpo, _ = self.chiedi("POST", "/schermata/chiusura",
                                   {"number": "7", "summary": "Uno\r\nDue", "splits": '[{"pgs": "Hella"}]'},
                                   {"Origin": f"http://127.0.0.1:{self.ui.porta}"})
        self.assertEqual(st, 200)
        nome, args = self.client.chiamate[-1]
        self.assertEqual(nome, "session_wizard")
        self.assertEqual(json.loads(args["risposte-json"]),
                         {"number": 7, "summary": ["Uno", "Due"], "splits": [{"pgs": "Hella"}]})

    def test_essenziali_un_json_sbagliato_e_400_e_non_parte(self):
        prima = len(self.client.chiamate)
        st, corpo, _ = self.chiedi("POST", "/schermata/chiusura", {"splits": "{"},
                                   {"Origin": f"http://127.0.0.1:{self.ui.porta}"})
        self.assertEqual(st, 400)
        self.assertIn("splits", corpo)
        self.assertNotIn("risposte-json", [k for _, a in self.client.chiamate[prima:] for k in a])


    def test_essenziali_un_modulo_senza_titolo_ne_riassunto_e_400_e_non_parte(self):
        for dati in ({}, {"title": " ", "summary": "\r\n ", "number": "3"}):
            with self.subTest(dati=dati):
                prima = len(self.client.chiamate)
                st, corpo, _ = self.chiedi("POST", "/schermata/chiusura", dati,
                                           {"Origin": f"http://127.0.0.1:{self.ui.porta}"})
                self.assertEqual(st, 400)
                self.assertIn("titolo", corpo)
                self.assertNotIn("risposte-json", [k for _, a in self.client.chiamate[prima:] for k in a])


class TestModuloWizardLog(unittest.TestCase):
    def test_il_testo_lungo_del_modulo_arriva_intero_nel_log(self):
        domande = [{"chiave": k, "titolo": t, "tipo": tipo} for k, t, tipo in session_wizard.DOMANDE]
        lunghi = [k for k, _, tipo in session_wizard.DOMANDE if tipo == "testo_lungo"]
        inviato = {k: f"prima {k}\r\nseconda {k}" for k in lunghi} | {"title": "Guado", "date": "2026-08-01"}
        testo_json = schermate.risposte(domande, inviato)
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            rc = session_wizard.main(["--risposte-json", testo_json, "--repo-root", tmp,
                                      "--no-guard", "--no-commit"])
            self.assertEqual(rc, 0)
            log = (Path(tmp) / "campaign" / "sessions" / "2026-08-01_session-1.md").read_text(encoding="utf-8")
        self.assertIn("prima summary\n\nseconda summary", log)
        for k in lunghi:
            if k != "summary":
                self.assertIn(f"- prima {k}\n- seconda {k}", log)


class TestInvioComeIlBrowser(BaseRegistrata):
    """Il POST di un modulo senza JavaScript, con l'`Origin` che il browser ricava dalla pagina."""

    sola_lettura = False  # così la chiusura ha il modulo: il client è finto e non scrive

    def _invia(self, pagina: str, azione: str, dati: dict) -> int:
        st, corpo, h = self.chiedi("GET", pagina)
        self.assertEqual(st, 200)
        self.assertIn(f'action="{azione}"', corpo)
        # Fetch, «append a request Origin header», POST di navigazione verso la stessa origine
        origine = f"http://127.0.0.1:{self.ui.porta}"
        if h["Referrer-Policy"] == "no-referrer":
            origine = "null"
        return self.chiedi("POST", azione, dati, {"Origin": origine, "Sec-Fetch-Site": "same-origin"})[0]

    def test_invio_senza_javascript_di_un_tool_del_motore_e_della_chiusura(self):
        for pagina, azione, dati, atteso in (
                ("/tool/leggi_stato", "/tool/leggi_stato", {}, 200),
                ("/", "/motore", {"motore": "pf1e"}, 303),
                ("/schermata/chiusura", "/schermata/chiusura", {"title": "Guado"}, 200)):
            with self.subTest(azione=azione):
                self.assertEqual(self._invia(pagina, azione, dati), atteso)


class TestModuli(unittest.TestCase):
    def test_una_scelta_ripetibile_e_una_selezione_multipla(self):
        ramo = {"type": "string", "enum": ["a", "b", "c"]}
        schema = {"properties": {"solo": {"oneOf": [ramo, {"type": "array", "items": ramo}]}}}
        self.assertIn('<select name="solo" multiple', moduli.modulo(schema, "/tool/x"))
        self.assertEqual(moduli.argomenti(schema, {"solo": "a\nc"}), {"solo": ["a", "c"]})

    def test_htmx_mostra_anche_gli_errori_4xx_e_5xx(self):
        """htmx 2 per difetto non sostituisce il riquadro su 4xx/5xx: l'errore resterebbe muto."""
        conf = json.loads(pagine.CONFIG)
        regole = {r["code"]: r for r in conf["responseHandling"]}
        self.assertTrue(regole["[45].."]["swap"])

    def test_argomenti_converte_nel_tipo_dello_schema(self):
        schema = {"properties": {"n": {"type": "integer"}, "x": {"type": ["number", "null"]},
                                 "l": {"type": "array"}, "o": {"type": "object"}, "b": {"type": "boolean"},
                                 "s": {"type": "string"}}}
        out = moduli.argomenti(schema, {"n": "3", "x": "2.5", "l": "a\n\n b ", "o": '{"k": 1}', "b": "1", "s": " "})
        self.assertEqual(out, {"n": 3, "x": 2.5, "l": ["a", "b"], "o": {"k": 1}, "b": True})

    def test_un_oggetto_che_non_e_json_e_rifiutato(self):
        with self.assertRaises(moduli.ModuloNonValido):
            moduli.argomenti({"properties": {"o": {"type": "object"}}}, {"o": "[1]"})

    def test_il_nome_di_un_campo_ostile_non_rompe_l_html(self):
        h = moduli.modulo({"properties": {'"><script>': {"type": "string", "description": "<i>"}}}, "/tool/x")
        self.assertNotIn("<script>", h)
        self.assertNotIn("<i>", h)


class TestConfine(unittest.TestCase):
    def test_l_interfaccia_non_importa_il_motore(self):
        for f in LOCALE.rglob("*.py"):
            for n in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
                nomi = ([a.name for a in n.names] if isinstance(n, ast.Import)
                        else [n.module or ""] if isinstance(n, ast.ImportFrom) else [])
                for nome in nomi:
                    with self.subTest(file=f.name, importa=nome):
                        self.assertFalse(nome.split(".")[0] in ("dmcore", "scripts", "api_rotte"))

    def test_sha256_di_htmx_come_in_librerie_toml(self):
        lib = tomllib.loads((LOCALE / "LIBRERIE.toml").read_text(encoding="utf-8"))
        for nome, v in lib.items():
            self.assertTrue((LOCALE / v["file_licenza"]).is_file(), nome)
            for f, atteso in v["file"].items():
                self.assertEqual(hashlib.sha256((LOCALE / f).read_bytes()).hexdigest(), atteso, f)


if __name__ == "__main__":
    unittest.main()
