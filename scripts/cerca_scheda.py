#!/usr/bin/env python3
"""
cerca_scheda.py — cerca e stampa le schede di Bestiario/ (R-238, ADR-0181 §6).

Le schermate passano solo dall'API, che espone i tool del manifest: questo è il
tool che fa trovare loro una scheda. Sola lettura, e niente fuori da Bestiario/.

Uso:
    python3 scripts/cerca_scheda.py --cerca "azarr kul"
    python3 scripts/cerca_scheda.py --file Bestiario/villain/Azarr_Kul/<file>.md
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dmcore import REPO  # noqa: E402
from dmcore.testo import piega_ascii  # noqa: E402

CARTELLE = ("mostri", "png", "villain")


def _piatto(testo: str) -> str:
    return piega_ascii(testo).lower().replace("_", " ").replace("-", " ")


def _dentro(path: Path, base: Path) -> bool:
    """Il percorso, seguiti i link, è ancora sotto `base`."""
    return path.resolve().is_relative_to(base.resolve())


def cerca(repo: Path, parole: str) -> "list[str]":
    """Le schede il cui percorso dentro la categoria contiene tutte le parole."""
    volute = _piatto(parole).split()
    base = repo / "Bestiario"
    trovate = []
    for cartella in CARTELLE:
        for path in (base / cartella).rglob("*.md"):
            nome = _piatto(path.relative_to(base / cartella).with_suffix("").as_posix())
            if all(p in nome for p in volute) and path.is_file() and _dentro(path, base):
                trovate.append(path.relative_to(repo).as_posix())
    return sorted(trovate)


def scheda(repo: Path, percorso: str) -> "Path | None":
    """Il file da stampare, o None se il percorso non è una scheda di Bestiario/."""
    voluto = Path(percorso)
    if ".." in voluto.parts or voluto.suffix != ".md":
        return None
    path = repo / voluto
    return path if _dentro(path, repo / "Bestiario") else None


def main(argv: "list[str] | None" = None) -> int:
    ap = argparse.ArgumentParser(description="Cerca e stampa le schede di Bestiario/.")
    modo = ap.add_mutually_exclusive_group(required=True)
    modo.add_argument("--cerca", metavar="PAROLE", help="parole che il nome deve contenere")
    modo.add_argument("--file", metavar="PERCORSO", help="stampa questa scheda")
    ap.add_argument("--repo-root", type=Path, default=REPO, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    repo = args.repo_root.resolve()

    if args.file is not None:
        path = scheda(repo, args.file)
        if path is None:
            print("✗ si stampano solo le schede .md dentro Bestiario/", file=sys.stderr)
            return 2
        if not path.is_file():
            print(f"✗ {args.file}: non c'è", file=sys.stderr)
            return 1
        sys.stdout.write(path.read_text(encoding="utf-8", errors="replace"))
        return 0

    if not args.cerca.strip():
        print("✗ --cerca vuole almeno una parola", file=sys.stderr)
        return 2
    trovate = cerca(repo, args.cerca)
    for riga in trovate:
        print(riga)
    if not trovate:
        print(f"nessuna scheda per «{args.cerca}»", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
