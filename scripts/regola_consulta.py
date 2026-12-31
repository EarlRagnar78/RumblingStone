#!/usr/bin/env python3
"""regola_consulta.py — consulta in sola lettura le regole che i plugin di sistema hanno nei dati (R-297).

    regola_consulta.py                       le capacità consultabili e i sistemi che le hanno
    regola_consulta.py CAPACITA              le chiavi (i nomi) di quella capacità
    regola_consulta.py CAPACITA CHIAVE       la voce: nome senza maiuscole, anche parziale se univoco
    ... [--sistema dnd35|pf1e|dnd5e|pf2e] [--json]

Legge i dati con `dmcore.sistemi.dati`, come gli altri lettori; non scrive niente. Dal DM si
lancia con `python3 scripts/dm.py regola ...`, che passa dall'esecutore di R-235.

Uscite: 0 ok · 1 chiave non trovata o ambigua · 2 uso (capacità o sistema sconosciuti) ·
3 la capacità non è supportata (o non ha dati) in quel sistema.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from dmcore import consulta_regole as c  # noqa: E402
from dmcore import sistemi  # noqa: E402


def _quadro(plug: "list[str]") -> str:
    righe = ["Capacità consultabili (`dm.py regola <capacità> [chiave] [--sistema S]`):", ""]
    for breve, completo in c.CAPACITA.items():
        quali = [s for s in plug if sistemi.capacita(s, completo).modo == "dati"]
        righe.append(f"  {breve:16} {completo:24} dati in: {', '.join(quali) or 'nessun sistema'}")
    return "\n".join(righe)


def main(argv: "list[str] | None" = None) -> int:
    ap = argparse.ArgumentParser(prog="regola_consulta", description=__doc__.split("\n\n")[0])
    ap.add_argument("capacita", nargs="?", help="nome breve della capacità (senza argomenti: l'elenco)")
    ap.add_argument("chiave", nargs="?", help="il nome da cercare, senza maiuscole; parziale se univoco")
    ap.add_argument("--sistema", help="il sistema di gioco (predefinito: quello di sistemi.toml)")
    ap.add_argument("--json", action="store_true", help="uscita JSON")
    a = ap.parse_args(argv)

    plug = [s for s in sistemi.carica()[2] if s != "d20"]
    if a.capacita is None:
        if a.json:
            elenco = {breve: [x for x in plug if sistemi.capacita(x, completo).modo == "dati"]
                      for breve, completo in c.CAPACITA.items()}
            print(json.dumps({"capacita": elenco, "sistemi": plug}, ensure_ascii=False, indent=1))
        else:
            print(_quadro(plug))
        return 0
    completo = c.risolvi(a.capacita)
    if completo is None:
        print(f"capacità sconosciuta: «{a.capacita}». Valide: {', '.join(c.CAPACITA)}", file=sys.stderr)
        return 2
    sis = a.sistema or sistemi.predefinito()
    if sis not in plug:
        print(f"sistema sconosciuto: «{sis}». Validi: {', '.join(plug)}", file=sys.stderr)
        return 2
    cop = sistemi.capacita(sis, completo)
    if cop.modo != "dati":
        motivo = cop.nota or "nessun dato dichiarato"
        altri = [s for s in plug if sistemi.capacita(s, completo).modo == "dati"]
        print(f"«{c.breve(completo)}» non supportata in {sis} ({cop.modo}): {motivo}"
              + (f"\nHa i dati: {', '.join(altri)} (--sistema)." if altri else ""), file=sys.stderr)
        return 3

    v = c.voci(sistemi.dati(sis, completo))
    base = {"capacita": completo, "sistema": sis}
    if a.chiave is None:
        if a.json:
            nomi: dict[str, list[str]] = {}
            for x in v:
                nomi.setdefault(x.collezione, []).append(x.nome)
            print(json.dumps({**base, "elenco": nomi}, ensure_ascii=False, indent=1))
        else:
            per: dict[str, int] = {}
            for x in v:
                per[x.collezione] = per.get(x.collezione, 0) + 1
            dettaglio = (" in " + ", ".join(f"{k} {n}" for k, n in per.items())) if len(per) > 1 else ""
            print(f"{c.breve(completo)} · {sis} · {len(v)} voci{dettaglio}\n")
            print(c.elenco(v))
        return 0

    trovate = c.cerca(v, a.chiave)
    if not trovate:
        print(f"nessuna voce «{a.chiave}» in {c.breve(completo)} ({sis}). "
              f"Senza chiave si elencano le {len(v)} voci.", file=sys.stderr)
        return 1
    if a.json:
        print(json.dumps({**base, "voci": [{"collezione": x.collezione, "nome": x.nome,
                                            "valore": x.valore} for x in trovate]},
                         ensure_ascii=False, indent=1))
        return 0 if len(trovate) == 1 or _tutte_esatte(trovate, a.chiave) else 1
    if len(trovate) > 1 and not _tutte_esatte(trovate, a.chiave):
        print(f"più voci per «{a.chiave}» in {c.breve(completo)} ({sis}); scegline una:")
        for x in trovate:
            print(f"  [{x.collezione}] {x.nome}")
        return 1
    print("\n\n".join(c.formatta(x) for x in trovate))
    return 0


def _tutte_esatte(trovate: "list[c.Voce]", chiave: str) -> bool:
    """Più voci con lo stesso nome in collezioni diverse non sono ambigue: si stampano tutte."""
    k = chiave.strip().casefold()
    return all(x.nome.casefold() == k for x in trovate)


if __name__ == "__main__":
    sys.exit(main())
