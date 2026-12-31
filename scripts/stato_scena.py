#!/usr/bin/env python3
"""
stato_scena.py — controlla uno «stato di scena» (R-274) contro il contratto
JSON della sua mappa.

Uno stato di scena (`scripts/schemas/stato_scena.schema.json`) dice dove sono i
token in un momento di una scena. Il verificatore boccia:

  - una forma che non rispetta lo schema, o un `id` ripetuto;
  - un token fuori dalla mappa, dentro un ostacolo o sovrapposto a un altro;
  - un token che nessuno degli `ingressi` raggiunge;
  - un `quota_m` lontano più di 0,5 m dalla `quota` della mappa (se la quota
    della mappa non è un numero in metri, è un avviso);
  - con `--immagine`, una cella non quadrata oltre il 2%.

Le coordinate sono [colonna, riga], 0-based, origine in alto a sinistra: in
unità UVTT il centro di [c, r] è (c + 0.5, r + 0.5), come le `lights` di
`export_uvtt.py`. La griglia si ricava con `compile_map_json.paint`, i passi
con il collaudo delle mappe (porte aperte, diagonale fermata da un muro) e i
muri che fermano la vista con `dmcore.legenda.muri`, gli stessi dell'export
UVTT, più le porte che fermano la vista (chiuse, come i `portals` esportati; la
grata 🥅 lascia vedere). La descrizione del formato pubblicata da Arkenforge
(https://arkenforge.com/universal-vtt-files/, letta il 22/12/2026) conferma che
posizioni e misure sono in quadretti. Il formato scritto qui
è quello di `export_uvtt.py` (`format` 0.3, unità di griglia).

`quota_m` è sullo stesso riferimento della `quota` della mappa: un token in volo
o su una torre, oltre la tolleranza, è un errore.

Limiti dichiarati:
  - ogni token occupa una cella (le creature Grandi non sono controllate);
  - per il passo tutte le porte sono aperte, anche 🔒, ❔ (segreta) e 🥅;
  - fra due sbarre (⛓, 🪟) poste in diagonale si passa, come nel collaudo;
  - 🌲 e 🌳 non fermano la vista (deroga `deroga_uvtt` della legenda);
  - la vista ignora la quota; i `simboli_locali` non bloccano;
  - `--immagine` vuole l'immagine della sola griglia, senza titolo né legenda.

Uso:
    python3 scripts/stato_scena.py STATO.json [...]
    python3 scripts/stato_scena.py --check              # gli esempi del repo
    python3 scripts/stato_scena.py STATO.json --immagine mappa.png
    python3 scripts/stato_scena.py STATO.json --vista ID_A ID_B

Esce 0 se non ci sono errori, 1 se ce ne sono, 2 se un file non si legge.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parent
REPO = RADICE.parent
sys.path.insert(0, str(RADICE))
import collaudo_mappe  # noqa: E402
import compile_map_json as cmj  # noqa: E402
from dmcore import legenda  # noqa: E402

SCHEMA = RADICE / "schemas" / "stato_scena.schema.json"
ESEMPI = RADICE / "schemas" / "esempi"
TOLLERANZA_QUOTA_M = 0.5
TOLLERANZA_CELLA = 0.02
_QUOTA_METRI = re.compile(r"^\s*([+\-−]?\d+(?:[.,]\d+)?)\s*(?:m|metri)\b", re.I)


class Illeggibile(Exception):
    """Un file che serve non si legge o non è quello che dovrebbe essere."""


def _non_finito(nome: str):
    raise ValueError(f"{nome} non è un numero")


def _json(percorso: Path):
    try:
        return json.loads(percorso.read_text(encoding="utf-8"), parse_constant=_non_finito)
    except (OSError, ValueError, RecursionError) as errore:
        raise Illeggibile(f"{percorso}: {errore}") from errore


class Mappa:
    """La griglia di un contratto, senza le sue unità: i token li porta lo stato."""

    def __init__(self, spec: dict):
        try:
            spec = cmj.normalize_units(spec)
            colonne, righe = cmj.validate(spec)
            griglia = cmj.paint({**spec, "units": []}, colonne, righe)
        # `validate` presume forme che un file ostile non ha: ogni suo inciampo è
        # un contratto non valido, non un traceback.
        except Exception as errore:
            raise Illeggibile(f"contratto di mappa non valido: {errore}") from errore
        dati = {"rows": {r + 1: griglia[r] for r in range(righe)},
                "annotations": [], "local_legend": {}}
        self.colonne, self.righe = colonne, righe
        self.quota = spec.get("quota")
        self.collaudo = collaudo_mappe.Collaudo(Path("contratto"), 0, dati, {})
        porte_opache = {s for s in legenda.porte()
                        if collaudo_mappe.F.get(s, {}).get("blocks_sight")}
        muri = {collaudo_mappe.n(s) for s in legenda.muri() | porte_opache}
        self.opache = {(x, y) for x, y, c in self.collaudo.G.tutte() if c in muri}

    def dentro(self, x: int, y: int) -> bool:
        return 0 <= x < self.colonne and 0 <= y < self.righe

    def ostacolo(self, x: int, y: int) -> str | None:
        """Il simbolo che impedisce di stare nella cella, o None."""
        c = self.collaudo.G.at(x, y)
        return c if collaudo_mappe.blocca(c) else None

    def componenti(self) -> dict:
        return self.collaudo.componenti(self.collaudo.percorribili())

    def vista(self, a, b) -> bool:
        """Vero se il segmento fra i due centri non attraversa una cella opaca."""
        for passo in _attraversate(tuple(a), tuple(b)):
            # Un passo per lo spigolo è chiuso solo se è muro da tutti e due i lati.
            if all(c in self.opache for c in passo):
                return False
        return True


def _attraversate(a: tuple[int, int], b: tuple[int, int]):
    """Le celle attraversate dal segmento centro-centro, estremi esclusi.

    Ogni elemento è un gruppo: una cella sola, oppure le due celle ai lati dello
    spigolo quando il segmento ci passa esattamente. Aritmetica intera:
    `tcod.los.bresenham` salta celle che il segmento tocca, e la vista passerebbe
    fra i muri.
    """
    (x, y), (bx, by) = a, b
    dx, dy = abs(bx - x), abs(by - y)
    sx, sy = (1 if bx > x else -1), (1 if by > y else -1)
    ix = iy = 0
    while ix < dx or iy < dy:
        # confronta (0.5 + ix) / dx con (0.5 + iy) / dy senza dividere
        verso = (1 + 2 * ix) * dy - (1 + 2 * iy) * dx
        if verso == 0:
            yield [(x + sx, y), (x, y + sy)]
            x, y, ix, iy = x + sx, y + sy, ix + 1, iy + 1
        elif verso < 0:
            x, ix = x + sx, ix + 1
        else:
            y, iy = y + sy, iy + 1
        if (x, y) != b:
            yield [(x, y)]


def centro_uvtt(cella) -> dict:
    return {"x": cella[0] + 0.5, "y": cella[1] + 0.5}


def quota_in_metri(testo) -> float | None:
    """«12 m ; s.l.m.» -> 12.0; None se non è un numero in metri."""
    m = _QUOTA_METRI.match(testo) if isinstance(testo, str) else None
    return float(m.group(1).replace("−", "-").replace(",", ".")) if m else None


def errori_schema(stato) -> list[str]:
    import jsonschema

    # Per Draft 7 «16.0» è un intero; come indice di cella no.
    tipi = jsonschema.Draft7Validator.TYPE_CHECKER.redefine(
        "integer", lambda _, v: isinstance(v, int) and not isinstance(v, bool))
    classe = jsonschema.validators.extend(jsonschema.Draft7Validator, type_checker=tipi)
    validatore = classe(_json(SCHEMA))
    return [f"schema: {'/'.join(map(str, e.absolute_path)) or '(radice)'}: {e.message}"
            for e in sorted(validatore.iter_errors(stato), key=lambda e: list(map(str, e.absolute_path)))]


def carica_mappa(riferimento: str, radice: Path = REPO) -> Mappa:
    try:
        percorso = (radice / riferimento).resolve()
    except (OSError, ValueError) as errore:
        raise Illeggibile(f"mappa {riferimento!r}: {errore}") from errore
    if not percorso.is_relative_to(radice.resolve()):
        raise Illeggibile(f"mappa «{riferimento}»: esce dalla radice {radice}")
    return Mappa(_json(percorso))


def verifica(stato: dict, mappa: Mappa) -> tuple[list[str], list[str]]:
    """(errori, avvisi) di uno stato già conforme allo schema."""
    errori: list[str] = []
    avvisi: list[str] = []
    componenti = mappa.componenti()

    raggiunte = set()
    for cella in stato["ingressi"]:
        dove = f"ingresso {cella}"
        if not mappa.dentro(*cella):
            errori.append(f"{dove}: fuori dalla mappa ({mappa.colonne}×{mappa.righe})")
        elif mappa.ostacolo(*cella):
            errori.append(f"{dove}: dentro un ostacolo ({mappa.ostacolo(*cella)})")
        else:
            raggiunte.add(componenti[tuple(cella)])

    visti: set[str] = set()
    occupate: dict[tuple, str] = {}
    quota = quota_in_metri(mappa.quota)
    quota_non_letta = []
    for token in stato["token"]:
        chi = f"token «{token['id']}»"
        if token["id"] in visti:
            errori.append(f"{chi}: id ripetuto")
        visti.add(token["id"])
        cella = tuple(token["cella"])
        if not mappa.dentro(*cella):
            errori.append(f"{chi}: fuori dalla mappa, cella {list(cella)} "
                          f"({mappa.colonne}×{mappa.righe})")
            continue
        if cella in occupate:
            errori.append(f"{chi}: sovrapposto a «{occupate[cella]}» nella cella {list(cella)}")
        occupate.setdefault(cella, token["id"])
        if mappa.ostacolo(*cella):
            errori.append(f"{chi}: dentro un ostacolo ({mappa.ostacolo(*cella)}), cella {list(cella)}")
        elif raggiunte and componenti[cella] not in raggiunte:
            errori.append(f"{chi}: nessun ingresso raggiunge la cella {list(cella)}")
        if "quota_m" in token:
            if quota is None:
                quota_non_letta.append(token["id"])
            elif abs(token["quota_m"] - quota) > TOLLERANZA_QUOTA_M + 1e-9:
                errori.append(f"{chi}: quota {token['quota_m']} m, la mappa è a {quota} m "
                              f"(tolleranza {TOLLERANZA_QUOTA_M} m)")
    if quota_non_letta:
        avvisi.append(f"quota della mappa non leggibile in metri ({mappa.quota!r}): "
                      f"non confrontata per {', '.join(quota_non_letta)}")
    return errori, avvisi


def errore_cella(larghezza: int, altezza: int, mappa: Mappa) -> str | None:
    """Il messaggio se un'immagine larghezza×altezza dà celle non quadrate."""
    lato_x, lato_y = larghezza / mappa.colonne, altezza / mappa.righe
    scarto = abs(lato_x / lato_y - 1)
    if scarto > TOLLERANZA_CELLA and not math.isclose(scarto, TOLLERANZA_CELLA):
        return (f"immagine {larghezza}×{altezza} su {mappa.colonne}×{mappa.righe} celle: cella "
                f"{lato_x:.1f}×{lato_y:.1f} px, non quadrata del {scarto:.1%} "
                f"(massimo {TOLLERANZA_CELLA:.0%})")
    return None


def _dimensioni(immagine: Path) -> tuple[int, int]:
    from PIL import Image

    try:
        with Image.open(immagine, formats=("PNG", "JPEG", "WEBP")) as img:
            return img.size
    except (OSError, ValueError, Image.DecompressionBombError) as errore:
        raise Illeggibile(f"{immagine}: {errore}") from errore


def controlla(percorso: Path, immagine: Path | None = None,
              radice: Path = REPO) -> tuple[list[str], list[str]]:
    stato = _json(percorso)
    errori = errori_schema(stato)
    if errori:
        return errori, []
    mappa = carica_mappa(stato["mappa"], radice)
    errori, avvisi = verifica(stato, mappa)
    if immagine:
        messaggio = errore_cella(*_dimensioni(immagine), mappa)
        if messaggio:
            errori.append(messaggio)
    return errori, avvisi


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stati", nargs="*", type=Path, help="file di stato di scena (JSON)")
    ap.add_argument("--check", action="store_true", help="controlla gli esempi in scripts/schemas/esempi/")
    ap.add_argument("--immagine", type=Path, help="celle quadrate (immagine della sola griglia)")
    ap.add_argument("--vista", nargs=2, metavar=("ID_A", "ID_B"), help="linea di vista fra due token")
    args = ap.parse_args(argv)

    stati = list(args.stati)
    if args.check:
        esempi = sorted(ESEMPI.glob("stato_scena*.json"))
        if not esempi:
            print(f"ERRORE: nessun esempio in {ESEMPI}", file=sys.stderr)
            return 1
        stati += esempi
    if not stati:
        ap.error("serve almeno un file di stato, o --check")
    if (args.immagine or args.vista) and len(stati) != 1:
        ap.error("--immagine e --vista vogliono un solo file di stato")

    esito = 0
    for percorso in stati:
        try:
            errori, avvisi = controlla(percorso, args.immagine)
            for avviso in avvisi:
                print(f"AVVISO {percorso}: {avviso}")
            for errore in errori:
                print(f"ERRORE {percorso}: {errore}")
            if errori:
                esito = max(esito, 1)
            else:
                print(f"✓ {percorso}")
            if args.vista and not errori:
                stato = _json(percorso)
                celle = {t["id"]: t["cella"] for t in stato["token"]}
                ignoti = [i for i in args.vista if i not in celle]
                if ignoti:
                    print(f"ERRORE {percorso}: nessun token «{ignoti[0]}»", file=sys.stderr)
                    return 2
                libera = carica_mappa(stato["mappa"]).vista(*(celle[i] for i in args.vista))
                print(f"vista {args.vista[0]} → {args.vista[1]}: {'libera' if libera else 'bloccata'}")
        # un file che non si legge non nasconde gli esiti degli altri
        except Illeggibile as errore:
            print(f"ERRORE: {errore}", file=sys.stderr)
            esito = 2
    return esito


if __name__ == "__main__":
    raise SystemExit(main())
