#!/usr/bin/env python3
"""Carico dell'API locale (R-237, ADR-0181 §3): 20 richieste al secondo per 10 secondi.

Avvia il server vero (catalogo vero, sola lettura) su 127.0.0.1 e manda richieste a ritmo fisso,
ciascuna da un filo suo (carico aperto: una risposta lenta non rallenta le richieste dopo). Due
scenari: `GET /v1/salute` (il solo costo del server) e `POST /v1/tool/regole_claude` (un tool
vero di sola lettura: il costo del processo figlio). La soglia di ADR-0181 è la mediana sotto
200 ms e nessun errore; se fallisce, il nodo propone Starlette con uvicorn con una card.

    python3 scripts/tests/carico_api.py            # stampa la misura
    python3 scripts/tests/carico_api.py --check    # esce 1 se una soglia fallisce
"""
from __future__ import annotations

import argparse
import http.client
import json
import statistics
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import api_rotte  # noqa: E402

TOKEN = "token-di-carico"
SOGLIA_MEDIANA_MS = 200
TOOL_DI_PROVA = "regole_claude"


def richiesta(porta: int, metodo: str, percorso: str, corpo: dict | None) -> tuple[int, float]:
    inizio = time.perf_counter()
    c = http.client.HTTPConnection("127.0.0.1", porta, timeout=30)
    dati = json.dumps(corpo).encode() if corpo is not None else None
    c.request(metodo, percorso, body=dati, headers={
        "Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"})
    r = c.getresponse()
    r.read()
    c.close()
    return r.status, (time.perf_counter() - inizio) * 1000


def scenario(porta: int, nome: str, metodo: str, percorso: str, corpo: dict | None, rps: int, secondi: int) -> dict:
    esiti: list[tuple[int, float]] = []
    lucchetto = threading.Lock()

    def uno() -> None:
        try:
            esito = richiesta(porta, metodo, percorso, corpo)
        except OSError:
            esito = (0, 0.0)
        with lucchetto:
            esiti.append(esito)

    fili = []
    inizio = time.perf_counter()
    for i in range(rps * secondi):
        attesa = inizio + i / rps - time.perf_counter()
        if attesa > 0:
            time.sleep(attesa)
        f = threading.Thread(target=uno, daemon=True)
        f.start()
        fili.append(f)
    for f in fili:
        f.join(timeout=60)
    tempi = sorted(t for s, t in esiti if s == 200)
    return {"scenario": nome, "richieste": len(esiti), "errori": sum(1 for s, _ in esiti if s != 200),
            "mediana_ms": round(statistics.median(tempi), 1) if tempi else None,
            "p95_ms": round(tempi[int(len(tempi) * 0.95) - 1], 1) if tempi else None,
            "massimo_ms": round(tempi[-1], 1) if tempi else None,
            "durata_s": round(time.perf_counter() - inizio, 1)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="esce 1 se una soglia fallisce")
    ap.add_argument("--rps", type=int, default=20)
    ap.add_argument("--secondi", type=int, default=10)
    a = ap.parse_args(argv)
    server = api_rotte.crea_server(None, False, TOKEN, 0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    porta = server.server_address[1]
    try:
        risultati = [
            scenario(porta, "GET /v1/salute", "GET", "/v1/salute", None, a.rps, a.secondi),
            scenario(porta, f"POST /v1/tool/{TOOL_DI_PROVA}", "POST", f"/v1/tool/{TOOL_DI_PROVA}", {"check": True}, a.rps, a.secondi),
        ]
    finally:
        server.shutdown()
        server.server_close()
    fallite = []
    for r in risultati:
        print(f"{r['scenario']:<34} {r['richieste']} richieste, {r['errori']} errori, "
              f"mediana {r['mediana_ms']} ms, p95 {r['p95_ms']} ms, massimo {r['massimo_ms']} ms")
        if r["errori"] or r["mediana_ms"] is None or r["mediana_ms"] >= SOGLIA_MEDIANA_MS:
            fallite.append(r["scenario"])
    if fallite:
        print(f"✗ soglia fallita (mediana sotto {SOGLIA_MEDIANA_MS} ms e nessun errore): {', '.join(fallite)}")
    else:
        print(f"✓ il carico regge: {a.rps} richieste al secondo per {a.secondi} s, mediana sotto {SOGLIA_MEDIANA_MS} ms")
    return 1 if (fallite and a.check) else 0


if __name__ == "__main__":
    raise SystemExit(main())
