#!/usr/bin/env python3
"""
leggi_stato.py — stampa una sezione di campaign/state.md (R-238, ADR-0181 §6).

Le schermate passano solo dall'API, che espone i tool del manifest: questo è il
tool che fa leggere loro lo stato. Sola lettura.

Uso:
    python3 scripts/leggi_stato.py              # §0, il cruscotto
    python3 scripts/leggi_stato.py --sezione 3
    python3 scripts/leggi_stato.py --elenco     # i titoli delle sezioni
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dmcore import REPO  # noqa: E402

STATO_REL = Path("campaign") / "state.md"


def titoli(testo: str) -> "list[str]":
    return [r[3:].strip() for r in testo.splitlines() if r.startswith("## ")]


def sezione(testo: str, numero: int) -> "str | None":
    """Dal titolo `## §N` o `## N.` al prossimo `## `, sottosezioni comprese."""
    fuori: "list[str]" = []
    for riga in testo.splitlines():
        if riga.startswith("## "):
            if fuori:
                break
            if re.match(rf"## (?:§{numero}(?!\d)|{numero}\.)", riga):
                fuori.append(riga)
        elif fuori:
            fuori.append(riga)
    return "\n".join(fuori).rstrip() if fuori else None


def main(argv: "list[str] | None" = None) -> int:
    ap = argparse.ArgumentParser(description="Stampa una sezione di campaign/state.md.")
    ap.add_argument("--sezione", type=int, default=0, help="numero della sezione (§N)")
    ap.add_argument("--elenco", action="store_true", help="stampa i titoli delle sezioni")
    ap.add_argument("--repo-root", type=Path, default=REPO, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    path = args.repo_root / STATO_REL
    if not path.is_file():
        print(f"✗ {STATO_REL.as_posix()} non c'è", file=sys.stderr)
        return 1
    testo = path.read_text(encoding="utf-8")
    if args.elenco:
        print("\n".join(titoli(testo)))
        return 0
    corpo = sezione(testo, args.sezione)
    if corpo is None:
        print(f"✗ la sezione §{args.sezione} non c'è (--elenco le mostra)", file=sys.stderr)
        return 1
    print(corpo)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
