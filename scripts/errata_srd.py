#!/usr/bin/env python3
"""Le errata ufficiali sopra i dati estratti dall'SRD (ADR-0206).

L'elenco sta in `sistemi/dnd35/errata.toml`: per ogni correzione la riga com'è
nella copia SRD, la riga dopo l'errata, il documento e la pagina. Gli estrattori
chiamano `applica()` sul testo che generano, così una rigenerazione non perde le
correzioni.

    python3 scripts/errata_srd.py            # controlla: esce 1 se ne manca una
    python3 scripts/errata_srd.py --scrivi   # le applica ai file dei dati
"""
from __future__ import annotations

import json
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ELENCO = "sistemi/dnd35/errata.toml"


class ErrataNonApplicabile(ValueError):
    """La riga da correggere non c'è (più): la copia o il dato sono cambiati."""


def elenco(radice: Path = ROOT) -> dict:
    return tomllib.loads((radice / ELENCO).read_text(encoding="utf-8"))


def _voci(testo: str, c: dict) -> tuple[int, int, list[str]]:
    """Inizio, fine e voci della lista `chiave = [...]` della tabella `[tabella]`."""
    testa = testo.find(f"\n[{c['tabella']}]\n")
    inizio = testo.find(f'\n"{c["chiave"]}" = [', testa) + 1
    if testa < 0 or inizio <= 0 or "\n\n" in testo[testa + 1:inizio]:
        raise ErrataNonApplicabile(f"{c['dati']}: non trovo [{c['tabella']}] \"{c['chiave']}\"")
    fine = testo.index("\n", inizio)
    return inizio, fine, tomllib.loads(testo[inizio:fine])[c["chiave"]]


def _applicata(testo: str, c: dict) -> bool:
    if "tabella" not in c:
        return testo.count(c["dopo"]) == 1
    voci = _voci(testo, c)[2]
    return set(c.get("aggiungi", [])) <= set(voci) and not set(c.get("togli", [])) & set(voci)


def _lista(testo: str, c: dict) -> str:
    inizio, fine, voci = _voci(testo, c)
    voci = sorted((set(voci) - set(c.get("togli", []))) | set(c.get("aggiungi", [])))
    riga = f'"{c["chiave"]}" = {json.dumps(voci, ensure_ascii=False)}'
    return testo[:inizio] + riga + testo[fine:]


def _descrizione(c: dict) -> str:
    if "tabella" not in c:
        return c["dopo"]
    return f"[{c['tabella']}] {c['chiave']}: +{c.get('aggiungi', [])} -{c.get('togli', [])}"


def applica(testo: str, rel: str, radice: Path = ROOT) -> str:
    for c in elenco(radice)["correzioni"]:
        if c["dati"] != rel or _applicata(testo, c):
            continue
        if "tabella" in c:
            testo = _lista(testo, c)
            continue
        if testo.count(c["prima"]) != 1:
            raise ErrataNonApplicabile(f"{rel}: non trovo una sola volta «{c['prima']}»")
        testo = testo.replace(c["prima"], c["dopo"])
    return testo


def mancanti(radice: Path = ROOT) -> list[str]:
    return [f"{c['dati']}: {c['documento']} p. {c['pagina']}: {_descrizione(c)}"
            for c in elenco(radice)["correzioni"]
            if not _applicata((radice / c["dati"]).read_text(encoding="utf-8"), c)]


def main(argv: list[str]) -> int:
    if "--scrivi" in argv:
        for rel in sorted({c["dati"] for c in elenco()["correzioni"]}):
            percorso = ROOT / rel
            percorso.write_text(applica(percorso.read_text(encoding="utf-8"), rel), encoding="utf-8")
    manca = mancanti()
    for riga in manca:
        print(f"manca: {riga}", file=sys.stderr)
    print(f"errata_srd: {len(elenco()['correzioni']) - len(manca)}/{len(elenco()['correzioni'])} correzioni nei dati")
    return 1 if manca else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
