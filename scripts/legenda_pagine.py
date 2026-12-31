#!/usr/bin/env python3
"""La legenda da stampa che non entra in una pagina va su più fogli (R-346).

Rimpicciolirla la porta sotto i 7 pt: le voci si mettono in colonne finché il
foglio è pieno, poi si apre il foglio dopo. Solo stdlib; misure in px virtuali
del gruppo della legenda.
"""
from __future__ import annotations


def impagina(alti_st: list[float], alti_leg: list[float], col_st: int, col_leg: int, alto: float) -> list[dict]:
    """I fogli: `st` e `leg` sono (indice, colonna, altezza già occupata), `y_leg`
    è dove sta il titolo «Legenda», `alto` l'altezza del foglio."""
    fogli: list[dict] = []

    def nuovo() -> dict:
        fogli.append({"st": [], "leg": [], "y_leg": None, "alto": 0.0})
        return fogli[-1]

    def colonne(chiave: str, voci: list, quante: int, da: int, foglio: dict, cima: float) -> tuple[dict, float]:
        colonna, fatto, fondo = 0, 0.0, cima
        for i, a in enumerate(voci[da:], da):
            if fatto and cima + fatto + a > alto - 10:
                colonna, fatto = colonna + 1, 0.0
                if colonna == quante:
                    return colonne(chiave, voci, quante, i, nuovo(), 56 if chiave == "st" else 52)
            if chiave == "leg" and foglio["y_leg"] is None:
                foglio["y_leg"] = cima - 30
            foglio[chiave].append((i, colonna, fatto))
            fatto += a
            fondo = max(fondo, cima + fatto)
            foglio["alto"] = max(foglio["alto"], fondo + 10)
        return foglio, fondo

    foglio, fondo = colonne("st", alti_st, col_st, 0, nuovo(), 56) if alti_st else (nuovo(), 6)
    if alti_leg:
        cima = fondo + 46           # 16 di stacco e 30 di titolo
        if cima + max(alti_leg) > alto - 10:
            foglio, cima = nuovo(), 52
        colonne("leg", alti_leg, col_leg, 0, foglio, cima)
    return fogli
