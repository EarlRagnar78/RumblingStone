#!/usr/bin/env python3
"""Registro della scala dei modelli per gli agenti di `.claude/agents/`.

L'idea, chiesta da Jfs il 27/11: un agente parte dal modello più basso che
basta, sale di un gradino quando la sua ultima esecuzione è andata male, e
torna giù quando il problema è risolto. La scala è haiku → sonnet → opus →
fable, e al più un salto oltre la partenza.

Canale unstable (ADR-0099), SOLO registro: l'hook non cambia mai il modello
(nessun `updatedInput`, niente su stdout) ed esce sempre 0. Scrive una riga in
`.claude/.scala-modelli.jsonl` con agente, modello chiesto, gradino di
partenza, gradino che la scala avrebbe scelto e motivo. Con quelle righe si
misura se la scala servirebbe, prima di farla scegliere davvero.

La partenza è il `model:` del frontmatter dell'agente; se manca, il `model`
chiesto nella chiamata; se manca anche quello, il gradino più basso.
L'esito dell'ultima esecuzione dello stesso agente si legge dalla trascrizione
(`transcript_path`): conta come fallita se il tool_result è un errore o se il
resoconto contiene «🔴».

Uso:
  python3 scripts/scala_modelli.py --hook        # stdin: il JSON dell'hook PreToolUse
  python3 scripts/scala_modelli.py --riepilogo   # conti per agente

Blocco in `.claude/settings.json`, sotto `hooks.PreToolUse`:
  {"matcher": "Agent",
   "hooks": [{"type": "command",
              "command": "python3 \"$CLAUDE_PROJECT_DIR/scripts/scala_modelli.py\" --hook",
              "timeout": 5}]}
Solo stdlib.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRO = ROOT / ".claude" / ".scala-modelli.jsonl"
AGENTI = ROOT / ".claude" / "agents"
GRADINI = ["haiku", "sonnet", "opus", "fable"]
CODA_MAX = 4_000_000  # della trascrizione si legge solo la coda: l'hook deve essere rapido


def gradino(modello: str | None) -> str | None:
    if not modello:
        return None
    m = modello.lower()
    return next((g for g in GRADINI if g in m), None)


def modello_dichiarato(agenti: Path, agente: str) -> str | None:
    if not re.fullmatch(r"[\w.:-]+", agente or ""):
        return None
    f = agenti / f"{agente}.md"
    try:
        testo = f.read_text(encoding="utf-8")
    except OSError:
        return None
    fm = re.match(r"---\n(.*?)\n---", testo, re.S)
    if not fm:
        return None
    m = re.search(r"^model:\s*['\"]?([^'\"\n#]+?)['\"]?\s*$", fm.group(1), re.M)
    return m.group(1) if m else None


def scala(partenza: str, fallita: bool) -> str:
    i = GRADINI.index(partenza)
    return GRADINI[min(i + 1, len(GRADINI) - 1)] if fallita else partenza


def _testo(contenuto) -> str:
    if isinstance(contenuto, str):
        return contenuto
    if isinstance(contenuto, list):
        return "\n".join(_testo(c.get("text", c.get("content", ""))) if isinstance(c, dict) else str(c)
                         for c in contenuto)
    return ""


def ultima_esecuzione(trascrizione: Path | None, agente: str) -> tuple[bool, str] | None:
    """(fallita, motivo) dell'ultima esecuzione conclusa dello stesso agente, o None."""
    if not trascrizione:
        return None
    try:
        with trascrizione.open("rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - CODA_MAX))
            righe = f.read().decode("utf-8", errors="replace").splitlines()
    except OSError:
        return None
    usi: dict[str, str] = {}
    ultima: tuple[bool, str] | None = None
    for riga in righe:
        try:
            d = json.loads(riga)
        except json.JSONDecodeError:
            continue
        msg = d.get("message")
        if not isinstance(msg, dict) or not isinstance(msg.get("content"), list):
            continue
        extra = d.get("toolUseResult") if isinstance(d.get("toolUseResult"), dict) else {}
        for c in msg["content"]:
            if not isinstance(c, dict):
                continue
            if c.get("type") == "tool_use" and c.get("name") == "Agent":
                usi[c.get("id")] = (c.get("input") or {}).get("subagent_type")
            elif c.get("type") == "tool_result" and usi.get(c.get("tool_use_id")) == agente:
                testo = _testo(c.get("content")) + "\n" + str(extra.get("handbackReport") or "")
                if c.get("is_error") or str(extra.get("status", "")).lower() in ("error", "failed"):
                    ultima = (True, "ultima esecuzione in errore")
                elif "🔴" in testo:
                    ultima = (True, "ultima esecuzione con 🔴 nel resoconto")
                else:
                    ultima = (False, "ultima esecuzione riuscita")
    return ultima


def decidi(dato: dict, agenti: Path) -> dict:
    ingresso = dato.get("tool_input") or {}
    agente = ingresso.get("subagent_type") or "general-purpose"
    chiesto = ingresso.get("model")
    dichiarato = modello_dichiarato(agenti, agente)
    partenza = gradino(dichiarato) or gradino(chiesto) or GRADINI[0]
    origine = ("frontmatter" if gradino(dichiarato) else "chiamata" if gradino(chiesto)
               else "il più basso")
    tp = dato.get("transcript_path")
    esito = ultima_esecuzione(Path(tp) if tp else None, agente)
    fallita, motivo = esito if esito else (False, "nessuna esecuzione precedente")
    return {
        "ora": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "agente": agente,
        "chiesto": chiesto,
        "dichiarato": dichiarato,
        "partenza": partenza,
        "origine_partenza": origine,
        "scelto": scala(partenza, fallita),
        "motivo": motivo,
    }


def riepilogo(registro: Path) -> dict[str, dict[str, int]]:
    conti: dict[str, dict[str, int]] = {}
    try:
        righe = registro.read_text(encoding="utf-8").splitlines()
    except OSError:
        return conti
    for riga in righe:
        try:
            r = json.loads(riga)
        except json.JSONDecodeError:
            continue
        c = conti.setdefault(r.get("agente", "?"), {"chiamate": 0, "salite": 0})
        c["chiamate"] += 1
        c["salite"] += r.get("scelto") != r.get("partenza")
    return conti


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    modo = ap.add_mutually_exclusive_group(required=True)
    modo.add_argument("--hook", action="store_true", help="legge il JSON dell'hook da stdin")
    modo.add_argument("--riepilogo", action="store_true", help="conti per agente")
    ap.add_argument("--registro", type=Path, default=REGISTRO, help=argparse.SUPPRESS)
    ap.add_argument("--agenti", type=Path, default=AGENTI, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)

    if a.riepilogo:
        conti = riepilogo(a.registro)
        if not conti:
            print("scala_modelli: registro vuoto")
        for agente, c in sorted(conti.items()):
            print(f"{agente:<28} {c['chiamate']:>4} chiamate, {c['salite']:>3} salite")
        return 0

    # Hook: qualunque cosa succeda, esce 0 e non scrive su stdout.
    try:
        dato = json.loads(sys.stdin.read() or "{}")
        if isinstance(dato, dict):
            riga = decidi(dato, a.agenti)
            a.registro.parent.mkdir(parents=True, exist_ok=True)
            with a.registro.open("a", encoding="utf-8") as f:
                f.write(json.dumps(riga, ensure_ascii=False) + "\n")
    except Exception as e:  # noqa: BLE001 — un registro non deve mai fermare un agente
        print(f"scala_modelli: {e}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
