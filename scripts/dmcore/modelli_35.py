"""dmcore/modelli_35.py — i conti dei modelli dell'SRD 3.5 (R-292, lotto 2).

Legge `sistemi/dnd35/dati/modelli.toml` e dà tre conti esatti: il GS dopo il modello, l'armatura
naturale e le caratteristiche. Non riscrive un blocco intero (come `modelli.py` per PF1e): tipo, DV,
attacchi e difese stanno nei dati e li legge chi li serve. Solo stdlib.
"""
from __future__ import annotations

from fractions import Fraction

from . import sistemi as S


def _modelli() -> dict:
    return S.dati("dnd35", "regole.modelli")["modelli"]


def _frazione(v) -> Fraction:
    return Fraction(str(v)) if not isinstance(v, str) or "/" not in v else Fraction(v)


def gs_con_modello(modello: str, gs_base, dv: float) -> Fraction:
    """Il GS della creatura col modello. `gs_base` è il GS della base (numero o «1/2»); `dv` i suoi DV.
    Scheletro e zombi non guardano la base: il GS lo danno solo i DV (tabella del modello)."""
    m = _modelli()[modello]
    if "gs_fisso_per_dv" in m:
        for massimo, valore in m["gs_fisso_per_dv"]:
            if dv <= massimo:
                return _frazione(valore)
        raise ValueError(f"{modello}: oltre {m['gs_fisso_per_dv'][-1][0]} DV non si può applicare")
    base = _frazione(gs_base)
    if "gs_per_dv" in m:
        for massimo, delta in m["gs_per_dv"]:
            if dv <= massimo:
                return base + delta
    if "gs_per_dv_animale" in m:
        raise ValueError(f"{modello}: il GS dipende dai DV dell'animale base, usa `gs_licantropo`")
    risultato = base + m.get("gs", 0)
    return max(risultato, Fraction(m["gs_minimo"])) if "gs_minimo" in m else risultato


def gs_licantropo(gs_base, dv_animale: int) -> Fraction:
    for massimo, delta in _modelli()["lycanthrope"]["gs_per_dv_animale"]:
        if dv_animale <= massimo:
            return _frazione(gs_base) + delta
    raise ValueError("DV dell'animale fuori tabella")


def naturale_con_modello(modello: str, base: int, taglia: str | None = None) -> int:
    """L'armatura naturale dopo il modello: somma (mezzi celesti e demoni, mezzo drago, vampiro,
    licantropo, zombi con la tabella per taglia), massimo con 5 (lich) o tabella per taglia che sostituisce (scheletro)."""
    m = _modelli()[modello]
    if "naturale_per_taglia" in m:
        chiave = {"Fine": "Tiny_o_meno", "Diminutive": "Tiny_o_meno", "Tiny": "Tiny_o_meno"}.get(taglia, taglia)
        valore = m["naturale_per_taglia"][chiave]
        return valore if m.get("naturale_sostituisce") else base + valore
    if m.get("naturale_modo") == "minimo":
        return max(base, m["naturale"])
    return base + m.get("naturale", 0)


def caratteristiche_con_modello(modello: str, car: dict) -> dict:
    """Applica le variazioni di caratteristica. «senza» toglie il punteggio (None); un numero in `fisso`
    per zombi e scheletri (Sag 10, Car 1) sostituisce il valore, le altre sommano."""
    m = _modelli()[modello]
    fisse = {"Sag", "Car"} if modello in ("skeleton", "zombie") else set()
    fuori = dict(car)
    for nome, v in m.get("caratteristiche", {}).items():
        if v == "senza":
            fuori[nome] = None
        elif nome in fisse:
            fuori[nome] = v
        else:
            fuori[nome] = (fuori.get(nome) or 0) + v
    return fuori
