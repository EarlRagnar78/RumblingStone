#!/usr/bin/env python3
"""mcp_server.py — i tool del repo, esposti a un client MCP. Stdio, stdlib, allowlist.

Chiude la promessa di ADR-0012: `scripts/tools.manifest.json` e' la fonte di
verita' dei tool, ne veniva generato un descrittore MCP completo di 48 voci con
`inputSchema`... e **nessuno lo consumava**. Una fonte di verita' senza lettori
non resta vera a lungo: uno schema sbagliato non rompe niente finche' nessuno
prova a usarlo.

Il progetto per esteso — obiettivi, non obiettivi, modello di sicurezza,
tassonomia degli errori — sta in `plans/SPEC-SERVER-MCP.md`. Qui la sostanza:

    Questo processo esegue i programmi del manifest per conto di un agente.
    E' una superficie d'esecuzione, e va trattata come tale.

Le sei difese, che nel codice qui sotto si chiamano per nome:

    S-1  solo allowlist   — gli unici eseguibili sono quelli del manifest;
                            non esiste un tool «lancia questo comando»
    S-2  niente shell     — argv come lista, shell=False, mai interpolazione
    S-3  schema           — tipo, enum, nessuna chiave sconosciuta; prima di partire
    S-4  percorsi         — ogni `path` risolto e confinato sotto la radice del repo
    S-5  sola lettura     — senza --allow-write e' NEGATO tutto cio' che
                            `scripts/sola_lettura.toml` non elenca, tool per tool e
                            argomento per argomento (ADR-0200); il resto e' ELENCATO
                            ma non parte, e il rifiuto dice come accendere il permesso
                            (ADR-0007: il canone si scrive su un branch di gruppo,
                            con l'occhio del DM sopra)
    S-6  tempo e taglia   — timeout 120 s, output al massimo 256 KiB

Uso:

    python3 scripts/mcp_server.py                 # read-only (difetto)
    python3 scripts/mcp_server.py --allow-write   # lascia partire tutto, per la sessione
    python3 scripts/mcp_server.py --verbose       # diagnostica su stderr
    python3 scripts/mcp_server.py --self-check    # non parla il protocollo: verifica e basta

⚠️ **stdout e' il canale del protocollo.** Una `print()` di troppo li' dentro
rompe il trasporto: la diagnostica va su stderr, sempre.

Solo stdlib.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT / "scripts"))
from tools_manifest import mcp_key  # noqa: E402  (le regole, condivise)
from dmcore import __version__ as VERSIONE_PROGETTO  # noqa: E402  (una sola fonte, ADR-0100)

PROTOCOLLO = "2025-06-18"
NOME, VERSIONE = "rumblingstone-tools", VERSIONE_PROGETTO

# Errori JSON-RPC
PARSE, RICHIESTA, METODO, PARAMETRI, INTERNO = -32700, -32600, -32601, -32602, -32603


# --------------------------------------------------------------------------
# Il catalogo e l'esecuzione stanno in `dmcore/esecutore.py` (R-235, ADR-0181)
# --------------------------------------------------------------------------
from dmcore.esecutore import (  # noqa: E402,F401  (ri-esportati: chi importava da qui non cambia)
    MANIFEST, ROOT, TETTO_OUTPUT, TIMEOUT, Rifiuto, _path_sicuro, _scrive, _tronca,
    _valida, a_mcp, carica, controlla, costruisci, descrittore, esegui, ferma_ai_segnali, istruzioni, visibile,
)
from dmcore.interfacce import catalogo_mcp, registro_di_catalogo  # noqa: E402


# --------------------------------------------------------------------------
# Il protocollo
# --------------------------------------------------------------------------
class Server:
    def __init__(self, catalogo: dict[str, dict], scrittura: bool = False,
                 verbose: bool = False, timeout: int = TIMEOUT) -> None:
        self.catalogo, self.scrittura, self.verbose = catalogo, scrittura, verbose
        self.timeout = timeout

    def _log(self, msg: str) -> None:
        if self.verbose:
            print(f"[mcp] {msg}", file=sys.stderr, flush=True)

    # -- metodi -----------------------------------------------------------
    def initialize(self, _p: dict) -> dict:
        return {"protocolVersion": PROTOCOLLO,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": NOME, "version": VERSIONE},
                "instructions": istruzioni(self.scrittura)}

    def tools_list(self, _p: dict) -> dict:
        # il catalogo nasce dal registro (R-315): nessun descrittore scritto a mano qui
        return {"tools": catalogo_mcp(registro_di_catalogo(visibile(self.catalogo, self.scrittura)))}

    def tools_call(self, p: dict) -> dict:
        nome = p.get("name")
        argomenti = p.get("arguments") or {}
        t = controlla(self.catalogo, nome, argomenti, self.scrittura)   # S-1, S-5, S-7
        argv = costruisci(t, argomenti)
        self._log(f"{nome} → {' '.join(argv)}")
        r = a_mcp(esegui(t, argv, self.timeout))
        self._log(f"{nome} ← codice {r.pop('_codice', '?')} in {r.pop('_durata', '?')} s")
        return r

    # -- ciclo ------------------------------------------------------------
    def gestisci(self, req: dict) -> dict | None:
        mid, metodo = req.get("id"), req.get("method")
        if metodo is None:
            return self._err(mid, RICHIESTA, "richiesta senza «method»")
        if metodo.startswith("notifications/"):
            return None                                     # le notifiche non si rispondono
        tabella = {"initialize": self.initialize, "tools/list": self.tools_list,
                   "tools/call": self.tools_call, "ping": lambda _p: {}}
        fn = tabella.get(metodo)
        if fn is None:
            return self._err(mid, METODO, f"metodo non gestito: {metodo}")
        try:
            return {"jsonrpc": "2.0", "id": mid, "result": fn(req.get("params") or {})}
        except Rifiuto as e:
            return self._err(mid, PARAMETRI, str(e))
        except Exception as e:                              # mai far cadere il server
            self._log(f"eccezione in {metodo}: {type(e).__name__}: {e}")
            return self._err(mid, INTERNO, f"{type(e).__name__}: {e}")

    @staticmethod
    def _err(mid: Any, codice: int, msg: str) -> dict:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": codice, "message": msg}}

    def gira(self, entrata=None, uscita=None) -> int:
        entrata, uscita = entrata or sys.stdin, uscita or sys.stdout
        self._log(f"{len(self.catalogo)} tool · "
                  f"{'scrittura abilitata' if self.scrittura else 'sola lettura'}")
        for riga in entrata:
            riga = riga.strip()
            if not riga:
                continue
            try:
                req = json.loads(riga)
            except json.JSONDecodeError as e:
                self._scrivi(uscita, self._err(None, PARSE, f"JSON non valido: {e}"))
                continue
            for r in ([self.gestisci(x) for x in req] if isinstance(req, list)
                      else [self.gestisci(req)]):
                if r is not None:
                    self._scrivi(uscita, r)
        return 0

    @staticmethod
    def _scrivi(uscita, oggetto: dict) -> None:
        uscita.write(json.dumps(oggetto, ensure_ascii=False) + "\n")
        uscita.flush()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--allow-write", action="store_true",
                    help="abilita i tool che scrivono contenuto o fanno commit")
    ap.add_argument("--verbose", action="store_true", help="diagnostica su stderr")
    ap.add_argument("--timeout", type=int, default=TIMEOUT,
                    help=f"secondi per chiamata (default {TIMEOUT})")
    ap.add_argument("--self-check", action="store_true",
                    help="verifica catalogo e schemi, non parla il protocollo")
    a = ap.parse_args(argv)

    catalogo = carica()
    if a.self_check:
        scrivono = sorted(n for n, t in catalogo.items() if _scrive(t))
        print(f"✓ mcp_server: {len(catalogo)} tool nel catalogo")
        print(f"  {len(scrivono)} scrivono contenuto (bloccati senza --allow-write): "
              f"{', '.join(scrivono)}")
        # Ogni tool si deve poter costruire con i soli obbligatori riempiti, e
        # la riga risultante non deve contenere metacaratteri di shell: se ce ne
        # fosse uno, vorrebbe dire che sta passando per una stringa invece che
        # per la lista argv, ed e' l'unico modo in cui S-2 puo' rompersi.
        finti = {"int": 1, "float": 1.0, "bool": True, "path": "README.md"}
        guasti = 0
        for n, t in catalogo.items():
            d = descrittore(n, t)
            assert d["inputSchema"]["type"] == "object", n
            assert not (d["annotations"]["readOnlyHint"] and (
                _scrive(t) or t["side_effects"].get("mcp_scrittura") or t["side_effects"].get("mcp_a_secco"))), n
            arg = {}
            for a in t.get("args", []):
                if not a.get("required"):
                    continue
                arg[mcp_key(a["name"])] = (a["choices"][0] if a.get("choices")
                                           else finti.get(a["type"], "x"))
            try:
                argv = costruisci(t, arg)
            except Rifiuto as e:
                print(f"  ✗ {n}: {e}"); guasti += 1; continue
            if any(c in pezzo for pezzo in argv for c in ";|&`$><\n"):
                print(f"  ✗ {n}: metacarattere di shell in argv: {argv}"); guasti += 1
        print(f"  {len(catalogo) - guasti}/{len(catalogo)} costruiscono una riga "
              f"di comando valida e senza metacaratteri")
        return 1 if guasti else 0
    ferma_ai_segnali()
    return Server(catalogo, a.allow_write, a.verbose, a.timeout).gira()


if __name__ == "__main__":
    raise SystemExit(main())
