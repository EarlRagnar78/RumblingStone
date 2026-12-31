"""dmcore/carico.py — quanto porta una creatura, e che cosa le costa (R-254).

Dati dalla capacità `creature.costruzione` del plugin (`carico` in
`sistemi/pf1e/dati/carico.toml`, scritto da `estrai_carico_pf1e.py` dal PRD PF1e, Core Rulebook
«Carrying Capacity»). Solo il PF1e ha i dati: per un sistema senza `carico` le funzioni tornano None,
così il 3.5 non cambia.

- `limiti(forza, taglia, quadrupede)`: carico leggero, medio e pesante in libbre, già moltiplicati per la
  taglia e, oltre Forza 29, per 4 ogni 10 punti («Tremendous Strength»).
- `categoria(peso, ...)`: «leggero», «medio», «pesante» o «sovraccarico» (oltre il pesante).
- `effetti(categoria, velocita)`: Des massima, penalità di prova, corsa e velocità ridotta
  (la tabella «Base Speed» di `movimento.ridotta`); il carico leggero non pesa.
- `sollevare(...)`: sopra la testa (il carico pesante), da terra (il doppio) e trascinare (il quintuplo).

Un bipede Medio ha il moltiplicatore 1; non si arrotonda, la soglia è il numero esatto.
"""
from __future__ import annotations

from fractions import Fraction

from dmcore import sistemi as S

TAGLIE = ("Fine", "Diminutive", "Tiny", "Small", "Medium", "Large", "Huge", "Gargantuan", "Colossal")


def _dati(sistema: str) -> "dict | None":
    try:
        return S.dati(sistema, "creature.costruzione").get("carico")
    except Exception:       # il sistema non ha la capacità
        return None


def _riga(d: dict, forza: int) -> "tuple[int, int, int, int]":
    """(leggero, medio, pesante) di una Forza e il fattore oltre 29."""
    if forza < 1:
        raise ValueError("la Forza è almeno 1")
    mult = 1
    while forza > 29:
        forza -= 10
        mult *= int(d["ogni_10_per"])
    a, b, c = d["forza"][str(forza)]
    return a, b, c, mult


def limiti(forza: int, taglia: str = "Medium", quadrupede: bool = False, sistema: str = "pf1e") -> "dict | None":
    d = _dati(sistema)
    if d is None:
        return None
    if taglia not in TAGLIE:
        raise ValueError(f"taglia sconosciuta: {taglia}")
    a, b, c, mult = _riga(d, forza)
    n, den = (d["quadrupede"] if quadrupede else d["bipede"])[taglia].split("/")
    k = Fraction(int(n), int(den)) * mult
    return {"leggero": a * k, "medio": b * k, "pesante": c * k}


def categoria(peso, forza: int, taglia: str = "Medium", quadrupede: bool = False, sistema: str = "pf1e") -> "str | None":
    lim = limiti(forza, taglia, quadrupede, sistema)
    if lim is None:
        return None
    for nome in ("leggero", "medio", "pesante"):
        if peso <= lim[nome]:
            return nome
    return "sovraccarico"


def effetti(cat: str, velocita: int, sistema: str = "pf1e") -> "dict | None":
    """Des massima, prova, corsa e velocità del carico; None se non pesa o non c'è il dato."""
    d = _dati(sistema)
    if d is None or cat not in ("medio", "pesante"):
        return None
    ridotta = S.dati(sistema, "creature.costruzione")["movimento"]["ridotta"]
    return {**d["effetti"][cat], "velocita": int(ridotta[str(velocita)])}


def sollevare(forza: int, taglia: str = "Medium", quadrupede: bool = False, sistema: str = "pf1e") -> "dict | None":
    d = _dati(sistema)
    lim = limiti(forza, taglia, quadrupede, sistema)
    if lim is None:
        return None
    massimo = lim["pesante"]
    return {"sopra_la_testa": massimo, "da_terra": massimo * int(d["da_terra_per"]), "trascinare": massimo * int(d["trascinare_per"])}
