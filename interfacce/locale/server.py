"""Il server dell'interfaccia locale (R-238): pagine HTML sopra l'API REST, solo loopback.

Il token dell'API resta qui, sul server: il browser non lo vede mai. Le richieste che cambiano
qualcosa (POST) sono accettate solo dalla stessa origine, contro le richieste fra siti.
Senza JavaScript il modulo si invia come un form normale; con htmx si sostituisce il solo riquadro.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from . import moduli, pagine, schermate
from .client import Client, ErroreApi

HOST = "127.0.0.1"
AQUI = Path(__file__).resolve().parent
#: I soli file statici serviti: il percorso viene da qui, mai dalla richiesta (CodeQL path-injection).
STATICI = {
    "htmx.min.js": (AQUI / "static" / "htmx.min.js", "text/javascript; charset=utf-8"),
    "locale.css": (AQUI / "static" / "locale.css", "text/css; charset=utf-8"),
}
TETTO_CORPO = 256 * 1024
NOME = re.compile(r"^/tool/(?P<nome>[A-Za-z0-9_.-]+)$")
SCHERMATA = re.compile(r"^/schermata/(?P<slug>[a-z]+)$")
# `same-origin`, non `no-referrer`: quello fa mandare `Origin: null` ai form senza JavaScript (403)
INTESTAZIONI = {
    "Content-Security-Policy": "default-src 'self'; style-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'; object-src 'none'",
    "X-Content-Type-Options": "nosniff", "Referrer-Policy": "same-origin", "Cache-Control": "no-store",
}


class Interfaccia(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, client: Client, porta: int = 0):
        super().__init__((HOST, porta), Gestore)
        self.client = client
        self.porta = self.server_address[1]
        self.sola_lettura = bool(client.salute().get("sola_lettura", True))


class Gestore(BaseHTTPRequestHandler):
    server: Interfaccia
    protocol_version = "HTTP/1.1"
    timeout = 15

    def log_message(self, *a):  # silenzio: niente query nei log
        pass

    def _risposta(self, stato: int, corpo: str | bytes, tipo: str = "text/html; charset=utf-8",
                  altre: dict[str, str] | None = None) -> None:
        b = corpo.encode() if isinstance(corpo, str) else corpo
        self.send_response(stato)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(b)))
        for k, v in {**INTESTAZIONI, **(altre or {})}.items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(b)

    def _pagina(self, stato: int, titolo: str, corpo: str) -> None:
        self._risposta(stato, pagine.pagina(titolo, corpo, self.server.sola_lettura))

    def _errore_post(self, stato: int, messaggio: str) -> None:
        """Con htmx torna il solo frammento: una pagina intera finirebbe dentro il riquadro dell'esito."""
        if self.headers.get("HX-Request") == "true":
            return self._risposta(stato, pagine.errore(messaggio))
        self._pagina(stato, "Errore", pagine.errore(messaggio))

    def _host_ammesso(self) -> bool:
        host = (self.headers.get("Host") or "").lower()
        return host in (f"{HOST}:{self.server.porta}", f"localhost:{self.server.porta}")

    def _stessa_origine(self) -> bool:
        o = self.headers.get("Origin")
        if o is None:
            return self.headers.get("Sec-Fetch-Site", "same-origin") in ("same-origin", "none")
        return o.lower() in (f"http://{HOST}:{self.server.porta}", f"http://localhost:{self.server.porta}")

    def _motore(self) -> str:
        """Il motore scelto, dal cookie. Il valore non si fida: chi lo usa lo confronta con l'`enum`."""
        # non `SimpleCookie`: un cookie malformato di un'altra app su 127.0.0.1 gli fa scartare tutto
        for voce in (self.headers.get("Cookie") or "").split(";"):
            nome, _, valore = voce.partition("=")
            if nome.strip() == "motore":
                return valore.strip()
        return ""

    def _scegli_motore(self, scelto: str) -> None:
        """Ricorda il motore nel browser e torna alla prima pagina; vuoto lo toglie."""
        if scelto and scelto not in self.server.client.motori()["motori"]:
            return self._errore_post(400, f"Motore sconosciuto: {scelto}")
        eta = "" if scelto else "; Max-Age=0"
        self._risposta(303, "", altre={"Location": "/",
                                       "Set-Cookie": f"motore={scelto}; Path=/; HttpOnly; SameSite=Strict{eta}"})

    def _tool(self, nome: str) -> dict | None:
        return next((t for t in self.server.client.tool() if t["name"] == nome), None)

    def _domande(self) -> list[dict]:
        """Le domande di chiusura, lette dall'API (in sola lettura l'API le rifiuta, 403)."""
        busta = self.server.client.esegui("session_wizard", {"domande": True})
        try:
            return json.loads(busta.get("stdout", ""))
        except ValueError:
            raise ErroreApi(500, f"le domande non si leggono: {busta.get('stderr', '')[:200]}") from None

    def _schermata(self, sc: schermate.Schermata) -> None:
        if sc.slug == "chiusura":
            if self.server.sola_lettura:
                return self._pagina(200, sc.titolo, pagine.errore(
                    "La chiusura scrive canone. Riavvia l'API con «python3 scripts/dm.py api --allow-write» "
                    "e poi l'interfaccia con «python3 -m interfacce.locale». Il permesso vale per tutta "
                    "la sessione dell'API e per tutti i tool."))
            return self._pagina(200, sc.titolo, schermate.chiusura(self._domande()))
        catalogo = {t["name"]: t for t in self.server.client.tool()}
        testa = ""
        if sc.slug == "stato" and "leggi_stato" in catalogo:  # il cruscotto §0 si vede subito
            testa = pagine.esito(self.server.client.esegui("leggi_stato", {}))
        scelti = {"motore": self._motore()}
        corpo = "".join(schermate.blocco(b, catalogo.get(b.tool), scelti) for b in sc.blocchi)
        self._pagina(200, sc.titolo, f"<p>{pagine.esc(sc.intro)}</p>{testa}{corpo}")

    def do_GET(self) -> None:  # noqa: N802
        if not self._host_ammesso():
            return self._risposta(403, "Host non ammesso", "text/plain; charset=utf-8")
        u = urlsplit(self.path)
        try:
            if u.path.startswith("/static/"):
                voce = STATICI.get(u.path[len("/static/"):])
                if voce is None:
                    return self._pagina(404, "Non trovato", pagine.errore("File sconosciuto."))
                percorso, tipo = voce
                return self._risposta(200, percorso.read_bytes(), tipo)
            if u.path == "/":
                q = parse_qs(u.query).get("q", [""])[0]
                corpo = pagine.elenco(self.server.client.tool(), q)
                if not q:
                    m = self.server.client.motori()
                    corpo = (pagine.selettore(m["motori"], m["sistemi_attivi"], self._motore())
                             + schermate.indice() + corpo)
                return self._pagina(200, "I tool del DM", corpo)
            s = SCHERMATA.match(u.path)
            if s and s["slug"] in schermate.PER_SLUG:
                return self._schermata(schermate.PER_SLUG[s["slug"]])
            m = NOME.match(u.path)
            if m:
                t = self._tool(m["nome"])
                if t is None:
                    return self._pagina(404, "Non trovato", pagine.errore("Tool sconosciuto."))
                return self._pagina(200, t["name"], pagine.scheda_tool(t, {"motore": self._motore()}))
        except ErroreApi as exc:
            return self._pagina(502, "L'API non risponde", pagine.errore(str(exc)))
        self._pagina(404, "Non trovato", pagine.errore("Pagina sconosciuta."))

    def do_POST(self) -> None:  # noqa: N802
        if not self._host_ammesso() or not self._stessa_origine():
            self.close_connection = True
            return self._risposta(403, "Richiesta non ammessa", "text/plain; charset=utf-8")
        percorso = urlsplit(self.path).path
        chiude = percorso == "/schermata/chiusura"
        sceglie = percorso == "/motore"
        m = NOME.match("/tool/session_wizard" if chiude else "/tool/motore" if sceglie else percorso)
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = -1
        if not m or n < 0 or n > TETTO_CORPO or "Transfer-Encoding" in self.headers:
            self.close_connection = True  # i byte rimasti non devono passare per una richiesta
            stato = 404 if not m else 413 if n > TETTO_CORPO else 400
            return self._errore_post(stato, "Richiesta non valida.")
        dati = {k: "\n".join(v) for k, v in parse_qs(self.rfile.read(n).decode("utf-8", "replace"),
                                             keep_blank_values=True).items()}
        frammento = self.headers.get("HX-Request") == "true"
        try:
            if sceglie:
                return self._scegli_motore(dati.get("motore", ""))
            t = self._tool(m["nome"])
            if t is None:
                return self._errore_post(404, "Tool sconosciuto.")
            if chiude:
                testo = schermate.risposte(self._domande(), dati)  # prima: nomina il campo sbagliato
                if not (dati.get("title", "").strip() or dati.get("summary", "").strip()):
                    raise moduli.ModuloNonValido("servono almeno il titolo o il riassunto della sessione")
                args = {"risposte-json": testo}
            else:
                args = moduli.argomenti(t.get("inputSchema", {}), dati)
            corpo = pagine.esito(self.server.client.esegui(t["name"], args))
            stato = 200
        except moduli.ModuloNonValido as exc:
            corpo, stato = pagine.errore(str(exc)), 400
        except ErroreApi as exc:
            corpo, stato = pagine.errore(f"{exc} (HTTP {exc.stato})"), 502 if exc.stato in (0, 500) else exc.stato
        if frammento:
            return self._risposta(stato, corpo)
        self._pagina(stato, m["nome"], corpo)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python3 -m interfacce.locale", description=__doc__.split("\n")[0])
    ap.add_argument("--api", default="http://127.0.0.1:8765", help="indirizzo dell'API (solo loopback)")
    ap.add_argument("--porta", type=int, default=8766, help="porta su 127.0.0.1 (0: la sceglie il sistema)")
    a = ap.parse_args(argv)
    token = os.environ.get("DM_API_TOKEN", "")
    if len(token) < 16:
        print("manca DM_API_TOKEN (almeno 16 caratteri): è lo stesso dell'API, vedi "
              "docs/reference/RIFERIMENTO-API-LOCALE.md", file=sys.stderr)
        return 2
    try:
        s = Interfaccia(Client(a.api, token), a.porta)
    except (ValueError, OSError, ErroreApi) as exc:  # OSError: porta già occupata
        print(f"non parto: {exc}", file=sys.stderr)
        return 1
    print(f"interfaccia su http://{HOST}:{s.porta}/ (API {a.api})", file=sys.stderr)
    try:
        s.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
