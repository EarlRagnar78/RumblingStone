#!/usr/bin/env python3
"""banco_stdin.py: quante risposte dà `mcp_server_sdk.py` se il client scrive tutto e chiude stdin (R-305).

    python3 plans/esperimenti/standard-vs-custom-2026-12-21/banco_stdin.py [--giri 10] [--senza-drain]

Il carico: initialize, initialized, 6 `tools/list` e 2 chiamate di un tool veloce: 9 richieste con
risposta. `--senza-drain` sostituisce `con_drain` con un passa-tutto, cioè l'SDK come esce dal pacchetto."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CARICO = ([{"jsonrpc": "2.0", "id": 0, "method": "initialize",
            "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                       "clientInfo": {"name": "banco", "version": "0"}}},
           {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}}]
          + [{"jsonrpc": "2.0", "id": i, "method": "tools/list", "params": {}} for i in range(1, 7)]
          + [{"jsonrpc": "2.0", "id": i, "method": "tools/call",
              "params": {"name": "sistemi", "arguments": {"check": True}}} for i in (7, 8)])
ATTESE = 9


def giro(senza_drain: bool, python: str) -> int:
    codice = "import sys; sys.argv=['x']; sys.path.insert(0, %r); import mcp_server_sdk as S;" % str(ROOT / "scripts")
    if senza_drain:
        codice += ("import contextlib\n"
                   "@contextlib.asynccontextmanager\nasync def passa(l, s, attesa=0):\n    yield l, s\n"
                   "S.con_drain = passa\n")
    codice += "S.main([])"
    dati = ("\n".join(json.dumps(m) for m in CARICO) + "\n").encode()
    r = subprocess.run([python, "-c", codice], input=dati, capture_output=True, timeout=120)
    return sum(1 for riga in r.stdout.decode().splitlines() if '"id"' in riga)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--giri", type=int, default=10)
    ap.add_argument("--senza-drain", action="store_true")
    ap.add_argument("--python", default=sys.executable, help="l interprete con l SDK da provare")
    a = ap.parse_args()
    ris = [giro(a.senza_drain, a.python) for _ in range(a.giri)]
    print(f"{'senza' if a.senza_drain else 'con'} drain: risposte su {ATTESE}: {ris} (minimo {min(ris)})")
    sys.exit(0 if min(ris) == ATTESE else 1)
