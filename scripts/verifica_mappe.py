#!/usr/bin/env python3
"""
verifica_mappe.py — la verifica standard delle mappe, un comando solo.

Non misura niente di suo: chiama ``collaudo_mappe`` (ADR-0082),
``qualita_mappe`` (ADR-0098) e ``sovrapposizione_372_1372`` (R-266) e decide
che cosa blocca e che cosa avvisa.

BLOCCA (exit 1), salvo ``@deroga <codice> ; <motivo>`` sulla mappa:
  - i rilievi di classe E del collaudo;
  - i quattro avvisi ``percorso/*`` del collaudo;
  - gli errori (classe E) di qualita_mappe.

AVVISA soltanto (exit 0): tutti gli altri rilievi (fra cui M1, M2 e M4, con
soglie non calibrate), i rilievi della sovrapposizione 372-1372 e le mappe la
cui ``ridondanza_vie`` e' null (una sola via fino al nemico: informativo).

Il corpus predefinito e' quello di collaudo_mappe senza ``plans/``, che tiene
copie di esperimenti. Con dei file come argomenti si verificano solo quelli, e
la sovrapposizione, che guarda master fissi, non si misura. Se i suoi dati
non si leggono (un titolo rinominato, un contratto rotto) e' un avviso
«NON MISURATA», non un errore.

Un verde deve aver guardato: esce con 2 un file passato a mano senza nessuna
mappa letta, e ogni file (anche del corpus) con una riga di griglia a emoji che
nessuna mappa raccoglie (fence non chiuso, spaiato o ``~~~``, BOM, meno di tre
righe).

Uso:
    python3 scripts/verifica_mappe.py                  # tutto il corpus
    python3 scripts/verifica_mappe.py FILE.md [...]    # solo questi master
    python3 scripts/verifica_mappe.py --json OUT.json  # rapporto per macchine

Exit: 0 nessun rilievo bloccante · 1 almeno un rilievo bloccante · 2 errore
d'uso, file illeggibile o mappa persa, dipendenze mancanti. In sola lettura.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

RADICE = Path(__file__).resolve().parent
sys.path.insert(0, str(RADICE))
import collaudo_mappe as C  # noqa: E402
import qualita_mappe as Q  # noqa: E402
import sovrapposizione_372_1372 as S  # noqa: E402

SCHEMA = "map_check/1"
FUORI_CORPUS = ("plans",)


class ErroreUso(Exception):
    """Non si puo' verificare: exit 2."""


def corpus() -> list[Path]:
    return [f for f in C.bersagli([]) if f.relative_to(C.REPO).parts[0] not in FUORI_CORPUS]


def blocca_collaudo(classe: str, codice: str) -> bool:
    return classe == "E" or codice.startswith("percorso/")


def _riga_persa(testo: str, mappe: list[dict]) -> int | None:
    """La prima riga di griglia a emoji che nessuna mappa ha raccolto, o None.
    Riga e celle si leggono con il parser del renderer."""
    # si contano, non basta l'insieme: la copia persa di una griglia letta resta persa
    raccolte = Counter(tuple(r) for m in mappe for r in m["rows"].values())
    for numero, riga in enumerate(testo.splitlines(), 1):
        m = C.R.ROW_RE.match(riga)
        if not m:
            continue
        celle = C.R.parse_row_cells(riga[m.end():])
        # cinque celle: sotto, parse_block la scarta come annotazione numerata
        if sum(C.R.is_emoji_char(c[0]) for c in celle if c) < 5:
            continue
        if not raccolte[tuple(celle)]:
            return numero
        raccolte[tuple(celle)] -= 1
    return None


def _misura(file: list[Path], a_mano: bool) -> list:
    letti: dict = {}
    esiti = []
    for f in file:
        try:
            misure = Q.misura(f, letti)
            testo_md = f.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError) as e:
            # un file saltato in silenzio darebbe un verde che non ha guardato
            raise ErroreUso(f"file illeggibile: {f} ({type(e).__name__})") from e
        persa = _riga_persa(testo_md, letti[f.resolve()])
        if persa:
            raise ErroreUso(f"griglia non letta: {f}, riga {persa}: nessuna mappa la raccoglie "
                            "(fence ``` non chiuso, spaiato o ~~~, BOM, o meno di tre righe)")
        if a_mano and not misure:
            raise ErroreUso(f"nessuna mappa letta in {f}: non c'e' niente da verificare")
        esiti += misure
    Q.confronta_luoghi(esiti)
    return esiti


def verifica(argomenti: list[str]) -> dict:
    file = C.bersagli(argomenti) if argomenti else corpus()
    mancanti = [f for f in file if not f.exists()]
    if mancanti:
        raise ErroreUso(f"file non trovato: {mancanti[0]}")
    esiti = _misura(file, bool(argomenti))
    if not argomenti and not esiti:
        raise ErroreUso("il corpus non contiene nessuna mappa: non c'e' niente da verificare")

    bloccanti, avvisi, una_via = [], [], []
    for q in esiti:
        dove = {"file": q.c.come_dato()["file"], "mappa": q.c.indice}
        for fonte, rilievi in (("collaudo", q.c.rilievi), ("qualita", q.rilievi)):
            for r in rilievi:
                if r["deroga"]:
                    continue
                blocca = (blocca_collaudo(r["classe"], r["codice"]) if fonte == "collaudo"
                          else r["classe"] == "E")
                (bloccanti if blocca else avvisi).append(
                    {"fonte": fonte, **dove, "codice": r["codice"], "cella": r["cella"],
                     "messaggio": r["messaggio"]})
        # solo le vie: il resto delle metriche profonde costa decine di secondi
        if q.tattica:
            vie = q._vie_e_controllo()
            if "ridondanza_vie" in vie and vie["ridondanza_vie"] is None:
                una_via.append(dove)

    sovrapposizione = None
    if not argomenti:
        try:
            rilievi = S.misura(S.carica_dati(S.DATI))["rilievi"]
            sovrapposizione = len(rilievi)
        except S.ErroreDati as e:
            # avvisa soltanto, anche quando non riesce a misurare
            rilievi = [{"mappa": None, "codice": "sovrapposizione/non-misurata", "messaggio": str(e)}]
        avvisi += [{"fonte": "sovrapposizione", "file": None, "mappa": r["mappa"], "codice": r["codice"],
                    "cella": None, "messaggio": r["messaggio"]} for r in rilievi]

    return {"schema": SCHEMA,
            "riepilogo": {"file": len(file), "mappe": len(esiti), "bloccanti": len(bloccanti),
                          "avvisi": len(avvisi), "sovrapposizione": sovrapposizione,
                          "una_via_sola": len(una_via)},
            "bloccanti": bloccanti, "avvisi": avvisi, "una_via_sola": una_via}


def testo(rap: dict) -> str:
    righe = []
    for r in rap["bloccanti"]:
        cella = f" {r['cella']}" if r["cella"] else ""
        righe.append(f"✗ {r['file']} · mappa {r['mappa']} · {r['codice']}{cella}: {r['messaggio']}")
    for fonte, nome in (("collaudo", "collaudo"), ("qualita", "qualita'"),
                        ("sovrapposizione", "sovrapposizione 372-1372")):
        conta = Counter(a["codice"] for a in rap["avvisi"] if a["fonte"] == fonte)
        if conta:
            voci = ", ".join(f"{c} {n}" for c, n in sorted(conta.items()))
            righe.append(f"avvisi {nome} ({sum(conta.values())}): {voci}")
    if rap["una_via_sola"]:
        righe.append(f"informativo, una sola via fino al nemico (ridondanza_vie null): {len(rap['una_via_sola'])}")
        righe += [f"  {v['file']} · mappa {v['mappa']}" for v in rap["una_via_sola"]]
    r = rap["riepilogo"]
    guasti = [a["messaggio"] for a in rap["avvisi"] if a["codice"] == "sovrapposizione/non-misurata"]
    righe += [f"⚠ AVVISO: sovrapposizione 372-1372 NON MISURATA: {g}" for g in guasti]
    if r["sovrapposizione"] is None and not guasti:
        righe.append("sovrapposizione 372-1372: non misurata (solo con il corpus predefinito)")
    righe.append(f"verifica_mappe: {r['mappe']} mappe in {r['file']} file · {r['bloccanti']} bloccanti · "
                 f"{r['avvisi']} avvisi")
    return "\n".join(righe)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1],
                                 formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog="Exit: 0 passa · 1 rilievi bloccanti · 2 errore d'uso o dipendenze")
    ap.add_argument("files", nargs="*", help="master markdown da verificare (default: il corpus senza plans/)")
    ap.add_argument("--json", metavar="OUT", help="scrive il rapporto in JSON")
    args = ap.parse_args(argv)

    try:
        C._dipendenze()
    except ImportError:
        print("✗ verifica_mappe ha bisogno di tcod, scipy e numpy (ADR-0084): "
              "pip install -r requirements-dev.txt", file=sys.stderr)
        return 2
    try:
        rap = verifica(args.files)
        if args.json:
            Path(args.json).write_text(json.dumps(rap, ensure_ascii=False, indent=1) + "\n",
                                       encoding="utf-8")
    except ErroreUso as e:
        print(f"✗ {e}", file=sys.stderr)
        return 2
    except OSError as e:
        print(f"✗ rapporto JSON non scritto: {args.json} ({e.strerror})", file=sys.stderr)
        return 2
    print(testo(rap))
    return 1 if rap["bloccanti"] else 0


if __name__ == "__main__":
    sys.exit(main())
