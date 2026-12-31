"""API REST locale del motore del DM (R-237, ADR-0181 §3, ADR-0193).

Un server a libreria standard (`http.server`) sopra l'esecutore di `dmcore`: le stesse sei difese
del server MCP, la stessa busta JSON versionata. Si lega solo a 127.0.0.1, chiede un token
(`Authorization: Bearer`), è in sola lettura per difetto e rifiuta un Host che non sia il suo
(difesa contro il DNS rebinding). Il contratto OpenAPI 3.1 è `docs/tools/openapi.json`, generato
dal registro (`dmcore/interfacce.py`): questo file lo realizza, non lo definisce.

Rotte (tutte con token):
  GET  /v1/salute          versione, sola lettura sì o no, quanti tool
  GET  /v1/tool            l'elenco dei tool esposti (come `tools/list` di MCP)
  GET  /v1/motori          i sistemi attivi e i motori di regole (R-239)
  POST /v1/tool/{nome}     esegue il tool; `Prefer: respond-async` (RFC 7240) risponde 202
  GET  /v1/lavori/{id}     lo stato di un lavoro, con la busta quando ha finito

Limiti dichiarati: niente HTTPS, niente WebSocket, niente flusso di eventi (un lavoro si
interroga); il token sta in memoria e nella riga di avvio; un lavoro che sopravvive al processo
non esiste; il numero dei lavori conservati è limitato (TETTO_LAVORI).
"""
from __future__ import annotations

import hmac
import json
import re
import secrets
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dmcore import esecutore as e  # noqa: E402
from dmcore import interfacce as ifc  # noqa: E402
from dmcore import sistemi  # noqa: E402

HOST = "127.0.0.1"
TETTO_CORPO = 1024 * 1024     # un corpo oltre 1 MiB è rifiutato (413)
TETTO_LAVORI = 200            # i lavori finiti più vecchi si scartano oltre questo numero
TETTO_IN_CORSO = 32           # oltre questo numero di lavori in corso o in coda: 429
TIMEOUT_SOCKET = 15           # un client che tace più di tanto perde la connessione
TOKEN_MINIMO = 16             # un token da DM_API_TOKEN più corto è rifiutato
LAVORATORI = 4
VERSIONE = 1

#: (metodo, schema del percorso) di ogni rotta. `dm.py api --check` le confronta col contratto.
ROTTE: tuple[tuple[str, re.Pattern], ...] = (
    ("GET", re.compile(r"^/v1/salute$")),
    ("GET", re.compile(r"^/v1/tool$")),
    ("GET", re.compile(r"^/v1/motori$")),
    ("POST", re.compile(r"^/v1/tool/(?P<nome>[A-Za-z0-9_.-]+)$")),
    ("GET", re.compile(r"^/v1/lavori/(?P<id>[0-9a-f]{16})$")),
)
#: Le rotte in forma di contratto: (metodo minuscolo, percorso OpenAPI).
ROTTE_DI_CONTRATTO = (("get", "/v1/salute"), ("get", "/v1/tool"), ("get", "/v1/motori"),
                      ("post", "/v1/tool/{nome}"), ("get", "/v1/lavori/{id}"))


class TroppiLavori(Exception):
    """La coda dei lavori è piena: il server risponde 429."""


class Lavori:
    """I lavori lunghi: un esecutore a quattro fili e una tabella limitata."""

    def __init__(self) -> None:
        self._p = ThreadPoolExecutor(max_workers=LAVORATORI, thread_name_prefix="api-lavoro")
        self._lavori: dict[str, dict[str, Any]] = {}
        self._lucchetto = threading.Lock()

    def avvia(self, t: dict, argv: list[str], timeout: int) -> str:
        id_ = secrets.token_hex(8)
        voce: dict[str, Any] = {"id": id_, "tool": t["id"], "stato": "in_corso", "busta": None,
                                "avviato": time.time()}
        with self._lucchetto:
            if sum(1 for v in self._lavori.values() if v["stato"] == "in_corso") >= TETTO_IN_CORSO:
                raise TroppiLavori(f"ci sono già {TETTO_IN_CORSO} lavori in corso")
            self._lavori[id_] = voce
            self._scarta()
        self._p.submit(self._esegui, voce, t, argv, timeout)
        return id_

    def _esegui(self, voce: dict, t: dict, argv: list[str], timeout: int) -> None:
        try:
            busta = e.esegui(t, argv, timeout)
        except Exception as ex:  # un guasto del lavoro è un esito, non un crollo del server
            busta = {"versione": e.VERSIONE_BUSTA, "tool": t["id"], "ok": False, "codice": None,
                     "errore": "guasto", "messaggio": f"{type(ex).__name__}: {ex}"}
        with self._lucchetto:       # busta e stato cambiano insieme: un lettore non vede metà
            voce["busta"] = busta
            voce["stato"] = "finito"

    def _scarta(self) -> None:
        eccesso = len(self._lavori) - TETTO_LAVORI
        if eccesso <= 0:
            return
        finiti = sorted((v for v in self._lavori.values() if v["stato"] == "finito"),
                        key=lambda v: v["avviato"])
        for v in finiti[:eccesso]:
            self._lavori.pop(v["id"], None)

    def leggi(self, id_: str) -> dict | None:
        with self._lucchetto:
            v = self._lavori.get(id_)
            return dict(v) if v else None

    def chiudi(self) -> None:
        self._p.shutdown(wait=False, cancel_futures=True)
        e.ferma_tutti()   # i lavori in corso stanno in un thread: il Ctrl+C non li raggiunge


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, catalogo: dict[str, dict], scrittura: bool, token: str, porta: int = 0,
                 timeout: int = e.TIMEOUT, verboso: bool = False) -> None:
        super().__init__((HOST, porta), Richiesta)
        self.catalogo = catalogo
        self.scrittura = scrittura
        self.token = token
        self.timeout = timeout
        self.verboso = verboso
        self.lavori = Lavori()

    @property
    def indirizzo(self) -> str:
        return f"http://{HOST}:{self.server_address[1]}"

    def server_close(self) -> None:
        super().server_close()
        self.lavori.chiudi()


class Richiesta(BaseHTTPRequestHandler):
    server: Server
    protocol_version = "HTTP/1.1"
    timeout = TIMEOUT_SOCKET        # anche per la lettura delle intestazioni (slowloris)

    def log_message(self, fmt: str, *args: Any) -> None:
        if self.server.verboso:
            sys.stderr.write(f"[api] {self.address_string()} {fmt % args}\n")

    # ---- risposte
    def _json(self, stato: int, dati: Any, intestazioni: dict[str, str] | None = None) -> None:
        corpo = (json.dumps(dati, ensure_ascii=False) + "\n").encode("utf-8")
        self.send_response(stato)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (intestazioni or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(corpo)

    def _errore(self, stato: int, messaggio: str, intestazioni: dict[str, str] | None = None) -> None:
        # un rifiuto può arrivare prima di aver letto il corpo: la connessione si chiude, perché i byte
        # rimasti non si scambino per la richiesta seguente
        self.close_connection = True
        self._json(stato, {"errore": messaggio}, {"Connection": "close", **(intestazioni or {})})

    # ---- difese comuni
    def _ammessa(self) -> bool:
        host = (self.headers.get("Host") or "").lower()
        porta = self.server.server_address[1]
        if host not in (f"{HOST}:{porta}", f"localhost:{porta}"):
            self._errore(403, "Host non ammesso: l'API risponde solo su 127.0.0.1")
            return False
        chiesto = self.headers.get("Authorization") or ""
        atteso = f"Bearer {self.server.token}"
        if not hmac.compare_digest(chiesto.encode("utf-8"), atteso.encode("utf-8")):
            self._errore(401, "serve un token valido (Authorization: Bearer ...)",
                         {"WWW-Authenticate": "Bearer"})
            return False
        return True

    def _corpo(self) -> dict | None:
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            self._errore(400, "Content-Length non valido")
            return None
        if n < 0:
            self._errore(400, "Content-Length non valido")
            return None
        if n > TETTO_CORPO:
            self._errore(413, f"il corpo supera {TETTO_CORPO} byte")
            return None
        grezzo = self.rfile.read(n) if n else b"{}"
        try:
            dati = json.loads(grezzo.decode("utf-8") or "{}")
        except (ValueError, UnicodeDecodeError):
            self._errore(400, "il corpo non è JSON")
            return None
        if not isinstance(dati, dict):
            self._errore(400, "il corpo deve essere un oggetto JSON con gli argomenti del tool")
            return None
        return dati

    def _instrada(self, metodo: str) -> None:
        percorso = self.path.split("?", 1)[0]
        if self.headers.get("Transfer-Encoding"):
            return self._errore(501, "Transfer-Encoding non supportato: serve Content-Length")
        if metodo != "POST" and int(self.headers.get("Content-Length") or 0) > 0:
            self.close_connection = True      # un corpo che non leggiamo non deve sporcare la richiesta dopo
        corrisponde = [(m, p.match(percorso)) for m, p in ROTTE]
        trovata = [(m, g) for m, g in corrisponde if g]
        if not trovata:
            return self._errore(404, "rotta sconosciuta")
        if metodo not in {m for m, _ in trovata}:
            return self._errore(405, "metodo non ammesso per questa rotta",
                                {"Allow": ", ".join(sorted({m for m, _ in trovata}))})
        if not self._ammessa():
            return None
        g = next(g for m, g in trovata if m == metodo)
        if percorso == "/v1/salute":
            return self._json(200, {"versione": VERSIONE, "sola_lettura": not self.server.scrittura,
                                    "tool": len(self.server.catalogo)})
        if percorso == "/v1/tool" and metodo == "GET":
            r = ifc.registro_di_catalogo(e.visibile(self.server.catalogo, self.server.scrittura))
            return self._json(200, {"versione": VERSIONE, "tool": ifc.catalogo_mcp(r)})
        if percorso == "/v1/motori":
            r = ifc.registro_di_catalogo(self.server.catalogo)
            return self._json(200, {"versione": VERSIONE, "sistemi_attivi": sistemi.attivi(),
                                    "motori": ifc.motori(r)})
        if metodo == "GET":
            v = self.server.lavori.leggi(g.group("id"))
            if v is None:
                return self._errore(404, "lavoro sconosciuto (o già scartato)")
            return self._json(200, {k: v[k] for k in ("id", "tool", "stato", "busta")})
        return self._tool(g.group("nome"))

    def _tool(self, nome: str) -> None:
        args = self._corpo()
        if args is None:
            return
        try:
            t = e.controlla(self.server.catalogo, nome, args, self.server.scrittura)
        except e.Rifiuto as rifiuto:
            return self._errore(404 if nome not in self.server.catalogo else 403, str(rifiuto))
        try:
            argv = e.costruisci(t, args)
        except e.Rifiuto as rifiuto:
            return self._errore(422, str(rifiuto))
        prefer = ",".join(self.headers.get_all("Prefer") or []).lower()
        if "respond-async" in [x.split(";")[0].strip() for x in prefer.split(",")]:
            try:
                id_ = self.server.lavori.avvia(t, argv, self.server.timeout)
            except TroppiLavori as pieno:
                return self._errore(429, str(pieno), {"Retry-After": "5"})
            return self._json(202, {"id": id_, "tool": nome, "stato": "in_corso"},
                              {"Location": f"/v1/lavori/{id_}", "Preference-Applied": "respond-async"})
        self._json(200, e.esegui(t, argv, self.server.timeout))

    def _protetta(self, metodo: str) -> None:
        """Un guasto interno è un 500 in JSON, mai una connessione che cade: il dettaglio resta su stderr."""
        try:
            self._instrada(metodo)
        except Exception as ex:  # noqa: BLE001
            sys.stderr.write(f"[api] guasto interno su {metodo} {self.path!r}: {type(ex).__name__}: {ex}\n")
            try:
                self._errore(500, "errore interno del server")
            except OSError:
                pass

    def do_GET(self) -> None:  # noqa: N802 (nome fisso di http.server)
        self._protetta("GET")

    def do_POST(self) -> None:  # noqa: N802
        self._protetta("POST")

    def do_PUT(self) -> None:  # noqa: N802
        self._protetta("PUT")

    do_DELETE = do_PATCH = do_PUT


def nuovo_token() -> str:
    return secrets.token_urlsafe(24)


def crea_server(catalogo: dict[str, dict] | None = None, scrittura: bool = False, token: str | None = None,
                porta: int = 0, timeout: int = e.TIMEOUT, verboso: bool = False) -> Server:
    """Il server, già legato a 127.0.0.1 (porta 0: la sceglie il sistema). Non parte: `serve_forever()`."""
    return Server(e.carica() if catalogo is None else catalogo, scrittura, token or nuovo_token(),
                  porta, timeout, verboso)


def controlla_rotte() -> list[str]:
    """Le rotte del server e quelle del contratto coincidono? Restituisce i difetti."""
    contratto = {(m, p) for p, voce in ifc.PERCORSI_FISSI.items() for m in voce}
    contratto.add(("post", "/v1/tool/{nome}"))
    fatte = set(ROTTE_DI_CONTRATTO)
    out = [f"nel contratto ma senza rotta: {m.upper()} {p}" for m, p in sorted(contratto - fatte)]
    out += [f"rotta senza contratto: {m.upper()} {p}" for m, p in sorted(fatte - contratto)]
    return out


def serve(porta: int, scrittura: bool, token: str | None, timeout: int, verboso: bool) -> int:
    if not token:
        print("[api] manca DM_API_TOKEN: il token non si genera e non si stampa, così non finisce nei log. "
              "Generalo e passalo:\n  export DM_API_TOKEN=$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')",
              file=sys.stderr)
        return 2
    if len(token) < TOKEN_MINIMO:
        print(f"[api] DM_API_TOKEN è troppo corto: servono almeno {TOKEN_MINIMO} caratteri", file=sys.stderr)
        return 2
    s = crea_server(None, scrittura, token, porta, timeout, verboso)
    e.ferma_ai_segnali()
    print(f"[api] in ascolto su {s.indirizzo} ({'scrittura abilitata' if scrittura else 'sola lettura'}, "
          f"{len(s.catalogo)} tool)", file=sys.stderr)
    try:
        s.serve_forever()
    except KeyboardInterrupt:
        print("[api] fermato", file=sys.stderr)
    finally:
        s.server_close()
    return 0
