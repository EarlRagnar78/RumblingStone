"""Il client dell'API REST locale (R-238): l'unico punto in cui l'interfaccia parla col motore.

Solo libreria standard, solo loopback: un indirizzo che non sia 127.0.0.1 o localhost è rifiutato,
così l'interfaccia non esce mai dalla macchina (funziona senza rete).
"""
from __future__ import annotations

import http.client
import json
import urllib.error
import urllib.request
from urllib.parse import urlsplit

LOOPBACK = {"127.0.0.1", "localhost"}


class ErroreApi(Exception):
    """L'API non risponde o risponde con un errore: `stato` è il codice HTTP, 0 se manca la rete."""

    def __init__(self, stato: int, messaggio: str):
        super().__init__(messaggio)
        self.stato = stato


def base_sicura(url: str) -> str:
    p = urlsplit(url)
    if p.scheme != "http" or p.hostname not in LOOPBACK or p.port is None:
        raise ValueError(f"l'API deve stare su http://127.0.0.1:PORTA, non su {url!r}")
    return f"http://{p.hostname}:{p.port}"


class _SenzaRedirect(urllib.request.HTTPRedirectHandler):
    """Un redirect rimanderebbe il token altrove: l'API locale non ne fa, quindi è un errore."""

    def redirect_request(self, *a, **k):
        return None


_APRI = urllib.request.build_opener(_SenzaRedirect).open


class Client:
    def __init__(self, base: str, token: str, timeout: float = 130.0):
        self.base = base_sicura(base)
        self.token = token
        self.timeout = timeout

    def _chiedi(self, metodo: str, percorso: str, corpo: dict | None = None) -> dict:
        dati = None if corpo is None else json.dumps(corpo).encode()
        r = urllib.request.Request(self.base + percorso, data=dati, method=metodo)
        r.add_header("Authorization", f"Bearer {self.token}")
        if dati is not None:
            r.add_header("Content-Type", "application/json")
        try:
            with _APRI(r, timeout=self.timeout) as ris:  # noqa: S310 (solo loopback)
                return json.loads(ris.read())
        except urllib.error.HTTPError as exc:
            try:
                msg = json.loads(exc.read()).get("errore") or exc.reason
            except (ValueError, AttributeError):
                msg = exc.reason
            raise ErroreApi(exc.code, str(msg)) from None
        except (urllib.error.URLError, http.client.HTTPException, OSError, ValueError) as exc:
            raise ErroreApi(0, f"l'API non risponde: {exc}") from None

    def salute(self) -> dict:
        return self._chiedi("GET", "/v1/salute")

    def tool(self) -> list[dict]:
        return self._chiedi("GET", "/v1/tool")["tool"]

    def motori(self) -> dict:
        return self._chiedi("GET", "/v1/motori")

    def esegui(self, nome: str, argomenti: dict) -> dict:
        return self._chiedi("POST", f"/v1/tool/{nome}", argomenti)
