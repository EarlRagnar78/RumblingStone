"""consulta_regole.py — la forma comune dei dati `regole.*` e la ricerca per nome (R-297).

Le tredici capacità di R-292 e R-408 hanno dati di forme diverse: un dizionario
nome → valore (condizioni, PNG con livelli), una lista di dizionari con `nome`
(trappole, archetipi…), una lista di sole stringhe (le condizioni dei sistemi minimi),
un dizionario di liste (le regole di magia in prosa). Qui si riportano tutte a una
lista di `Voce` (collezione, nome, valore) e si cerca per nome senza maiuscole.

Funzioni pure, solo stdlib: il comando `scripts/regola_consulta.py` legge i dati con
`dmcore.sistemi.dati` e passa qui i dizionari; le prove non toccano il disco.
"""
from __future__ import annotations

import textwrap
from dataclasses import dataclass
from typing import Any

#: nome breve → capacità del catalogo. L'ordine è quello dell'elenco a video.
CAPACITA: dict[str, str] = {
    "condizioni": "regole.condizioni",
    "trappole": "regole.trappole",
    "veleni-malattie": "regole.veleni_malattie",
    "ambienti": "regole.ambienti",
    "archetipi": "regole.archetipi",
    "tratti": "regole.tratti",
    "domini": "regole.domini",
    "epico": "regole.epico",
    "mitico": "regole.mitico",
    "varianti-classe": "regole.varianti_classe",
    "tabelle-gioco": "regole.tabelle_gioco",
    "abilita-usi": "regole.abilita_usi",
    "png-livelli": "creature.png_livelli",
}


def risolvi(nome: str) -> "str | None":
    """Il nome breve («veleni-malattie»), il trattino basso o l'id completo → l'id del catalogo."""
    n = nome.strip().lower().replace("_", "-")
    if n in CAPACITA:
        return CAPACITA[n]
    for completo in CAPACITA.values():
        if n == completo.lower().replace("_", "-"):
            return completo
    return None


def breve(completo: str) -> str:
    return next(b for b, c in CAPACITA.items() if c == completo)


@dataclass(frozen=True)
class Voce:
    collezione: str
    nome: str
    valore: Any = None


def voci(dati: dict) -> "list[Voce]":
    """Tutte le voci di una capacità, nell'ordine dei dati."""
    fuori: list[Voce] = []
    for coll, corpo in dati.items():
        if isinstance(corpo, dict):
            fuori += [Voce(coll, str(k), v) for k, v in corpo.items()]
        elif isinstance(corpo, list):
            for x in corpo:
                if isinstance(x, dict) and "nome" in x:
                    fuori.append(Voce(coll, str(x["nome"]), x))
                elif isinstance(x, str):
                    fuori.append(Voce(coll, x))
    return fuori


def cerca(v: "list[Voce]", chiave: str) -> "list[Voce]":
    """Le voci chiamate `chiave` (senza maiuscole); se nessuna, quelle che la contengono.

    Una corrispondenza esatta batte la parziale. Più di una voce restituita vuol dire
    ambiguo: chi chiama elenca i candidati invece di sceglierne uno.
    """
    k = chiave.strip().casefold()
    esatte = [x for x in v if x.nome.casefold() == k]
    return esatte or [x for x in v if k in x.nome.casefold()]


# --------------------------------------------------------------------------
# A video
# --------------------------------------------------------------------------
def _scalare(x: Any) -> str:
    if isinstance(x, bool):
        return "sì" if x else "no"
    return str(x)


def _compatto(x: Any) -> str:
    if isinstance(x, dict):
        return ", ".join(f"{k}: {_compatto(v)}" for k, v in x.items())
    if isinstance(x, list):
        return ", ".join(_compatto(y) for y in x)
    return _scalare(x)


def _righe_valore(chiave: str, x: Any, rientro: str = "") -> "list[str]":
    if isinstance(x, list) and x and all(isinstance(y, dict) for y in x):
        return [f"{rientro}{chiave}:"] + [f"{rientro}  - {_compatto(y)}" for y in x]
    if isinstance(x, dict) and any(isinstance(y, (dict, list)) for y in x.values()):
        s = [f"{rientro}{chiave}:"]
        for k, y in x.items():
            s += _righe_valore(str(k), y, rientro + "  ")
        return s
    return [f"{rientro}{chiave}: {_compatto(x)}"]


def formatta(voce: Voce) -> str:
    """Una voce come testo: titolo, poi `chiave: valore`; le tabelle a righe con «|»."""
    testa = f"[{voce.collezione}] {voce.nome}"
    v = voce.valore
    if v is None:
        return testa
    if not isinstance(v, dict):
        return testa + "\n" + _compatto(v)
    righe = [testa]
    colonne, tabella = v.get("colonne"), v.get("righe")
    for k, x in v.items():
        if k == "nome" or (k in ("colonne", "righe") and colonne is not None):
            continue
        if x in ("", None, [], {}):
            continue
        righe += _righe_valore(str(k), x)
    if isinstance(colonne, list) and isinstance(tabella, list):
        righe.append(" | ".join(map(str, colonne)))
        righe += [" | ".join(map(str, r)) for r in tabella]
    return "\n".join(righe)


def elenco(v: "list[Voce]", larghezza: int = 100) -> str:
    """Le chiavi, una collezione per volta, a righe di `larghezza` colonne."""
    ordine: dict[str, list[str]] = {}
    for x in v:
        ordine.setdefault(x.collezione, []).append(x.nome)
    blocchi = []
    for coll, nomi in ordine.items():
        corpo = textwrap.fill("; ".join(nomi), width=larghezza, initial_indent="  ",
                              subsequent_indent="  ", break_long_words=False)
        blocchi.append(f"{coll} ({len(nomi)})\n{corpo}")
    return "\n\n".join(blocchi)
