#!/usr/bin/env python3
"""rifinisci_geometria.py — proposta R-267: nucleo aperto sulla Porta Interna e fianchi in salita.

Parte dai contratti già innestati da `innesta_cortile_372.py`. Toglie i muri
ovest, est e sud del nucleo del 372 (il muro sud è la Porta Interna), lascia le
tracce a terra, porta postierla e torre est sul muro della Porta Interna e dà ai
fianchi della cinta un rilievo che segue le quote. Proposta per il DM, non canone.

    python3 plans/esperimenti/r267-cortile-372/rifinisci_geometria.py --scrivi
"""
import argparse
import json
import sys
from pathlib import Path

D = Path(__file__).resolve().parents[3] / "08_La Battaglia Di Hammerfist/Mappe/fortezza-json"
# x/y in metri. `nucleo`: colonne dei muri ovest ed est, righe dei muri sud, riga della Porta Interna.
M = {
    "2A": {"file": "HF-2A-fortezza.json", "ovest": 72.0, "est": 106.5, "nord": 30.0, "sud": 51.0,
           "porta": 60.0, "tracce": (34.5, 43.5, 54.0)},
    "H3-1": {"file": "HF-H3-1-cortile-sfondato.json", "ovest": 36.0, "est": 70.5, "nord": 4.5, "sud": 25.5,
             "porta": 34.5, "tracce": (9.0, 18.0, 28.5)},
}
FIANCHI = {
    "2A": [
        {"terrain": "⛰", "rect": [0.0, 30.0, 33.0, 37.5], "label": "Parete del fianco ovest (cortile interno, +100 m)"},
        {"terrain": "⛰", "rect": [33.0, 42.0, 3.0, 25.5]},
        {"terrain": "⛰", "rect": [36.0, 42.0, 3.0, 10.5]},
        {"type": "🪨", "rect": [36.0, 52.5, 3.0, 15.0], "label": "Cengia ovest: l'unica salita alla breccia"},
        {"terrain": "⛰", "rect": [147.0, 30.0, 33.0, 37.5], "label": "Parete del fianco est (cortile interno, +100 m)"},
        {"terrain": "⛰", "rect": [144.0, 42.0, 3.0, 25.5]},
        {"terrain": "⛰", "rect": [141.0, 42.0, 3.0, 10.5]},
        {"type": "🪨", "rect": [141.0, 52.5, 3.0, 15.0], "label": "Cengia est: l'unica salita alla breccia"},
        {"type": "🪨", "rect": [0.0, 67.5, 39.0, 42.0], "label": "Ghiaione ripido sotto il fianco ovest (dal piano a +80 m)"},
        {"type": "🪨", "rect": [150.0, 67.5, 30.0, 42.0], "label": "Ghiaione ripido sotto il fianco est"},
    ],
    # H3-1 = finestra della 2A (x−36 m, y−25,5 m): fianchi uguali alla 2A nelle righe in vista.
    # Niente cengie: esistevano solo per le brecce, che qui non ci sono.
    "H3-1": [
        {"terrain": "⛰", "rect": [0.0, 16.5, 3.0, 10.5]},
        {"terrain": "⛰", "rect": [105.0, 16.5, 3.0, 10.5]},
        {"type": "🪨", "rect": [0.0, 42.0, 3.0, 12.0], "label": "Ghiaione ripido sotto il fianco ovest (dal piano a +80 m)"},
    ],
}
# Unità e percorsi della H3-1: la cinta è intatta, i Mano Rossa salgono solo le due scale della scarpa
# (ARC08-DEF-2, Scena 7). 40 per lato, ai piedi delle scale; un percorso per scala, entrambi sul pianerottolo.
UNITA_H3 = [
    {"faction": "Nani", "name": "Nucleo (portatori, feriti, leader) (misti)", "token": "🔵", "area": {"rect": [45.0, 12.0, 18.0, 4.5]}, "quantity": 36},
    {"faction": "Nani", "name": "Anello difensivo — arco OVEST (guerrieri)", "token": "🔵", "area": {"rect": [39.0, 10.5, 3.0, 10.5]}, "quantity": 15},
    {"faction": "Nani", "name": "Anello difensivo — arco EST (guerrieri)", "token": "🔵", "area": {"rect": [66.0, 10.5, 3.0, 10.5]}, "quantity": 15},
    {"faction": "Nani", "name": "Anello difensivo — arco SUD (verso la Porta Interna) (guerrieri)", "token": "🔵", "area": {"rect": [42.0, 21.0, 18.0, 3.0]}, "quantity": 24},
    {"faction": "Nani", "name": "Re Thorek XIII (barella) (8 PF, morente)", "token": "🔵", "at": [52.5, 13.5]},
    {"faction": "Nani", "name": "Harbek Runaforte (Clr)", "token": "🔵", "at": [54.0, 13.5]},
    {"faction": "Nani", "name": "Borin Giuraferro (Ftr)", "token": "🔵", "at": [51.0, 6.0]},
    {"faction": "Nani", "name": "Dara Occhiolesto (Rgr)", "token": "🔵", "at": [54.0, 6.0]},
    {"faction": "Nani", "name": "Nala Cantapietre (Brd)", "token": "🔵", "at": [49.5, 6.0]},
    {"faction": "Mano Rossa", "name": "Orda ai piedi della scala OVEST, sale la scarpa (GS 1/2)", "token": "🔴", "area": {"rect": [9.0, 40.5, 12.0, 13.5]}, "quantity": 40},
    {"faction": "Mano Rossa", "name": "Orda ai piedi della scala EST, sale la scarpa (GS 1/2)", "token": "🔴", "area": {"rect": [87.0, 40.5, 12.0, 13.5]}, "quantity": 40},
]
MOVIMENTI_H3 = [
    {"name": "Assalto orchi su per la scala OVEST, fino al pianerottolo e alla PORTA INTERNA", "path": [[15.0, 46.5], [15.0, 39.0], [51.0, 39.0], [54.0, 36.0], [54.0, 25.5]], "color": "#d62828"},
    {"name": "Assalto orchi su per la scala EST, fino al pianerottolo e alla PORTA INTERNA", "path": [[93.0, 46.5], [93.0, 39.0], [57.0, 39.0], [54.0, 36.0], [54.0, 25.5]], "color": "#d62828"},
    {"name": "Evacuazione nani → tunnel dietro la statua (NORD)", "path": [[52.5, 13.5], [51.0, 6.0], [51.0, 4.5]], "color": "#2c8c3c"},
]
# Etichette del 372 che il contratto corrente già porta e la sorgente 9d3341d6 non ha.
ETICHETTE_H3 = {
    ("🏗", "at", (37.5, 13.5)): "Resti della gru del 372: basamento e anelli di ferro",
    ("🏗", "at", (69.0, 13.5)): "Resti della gru del 372: basamento e anelli di ferro",
    ("🏮", "rect", (39.0, 6.0, 3.0, 1.5)): "Fucina originale del 372, spenta, al suo posto",
}


def applica(nome, spec):
    c = M[nome]
    muro_nucleo = lambda r: r.get("terrain") == "🏰" and (
        (r["rect"][0] in (c["ovest"], c["est"]) and r["rect"][2] == 1.5 and r["rect"][1] > c["nord"])
        or r["rect"][1] == c["sud"] and r["rect"][3] == 1.5)
    spec["regions"] = [r for r in spec["regions"] if not muro_nucleo(r)]
    s = []
    for x in spec["structures"]:
        t, at, rc = x["type"], x.get("at"), x.get("rect")
        if t == "🚪" and rc and rc[1] == c["sud"]:
            continue  # la porta del nucleo è la Porta Interna: non se ne disegna una seconda
        if t == "🚪" and at and at[1] == c["sud"]:
            x = {"type": "🧱", "at": [at[0], c["porta"]], "label": "Postierla del 372, murata nella Porta Interna"}
        elif t == "🗼" and at and at == [c["est"], c["sud"]]:
            x = {"type": "🗼", "at": [c["est"], c["porta"] - 1.5], "label": "Torre est del 372: mozzicone nel muro sud"}
        elif t == "🪨" and x.get("label", "").startswith("BRECCIA"):
            continue  # brecce nella cinta e nel muro del nucleo: la cinta è intatta (H3-1)
        if nome == "H3-1":
            for chiave, lab in ETICHETTE_H3.items():
                if t == chiave[0] and chiave[1] in x and tuple(x[chiave[1]]) == chiave[2]:
                    x = {**x, "label": lab}
        s.append(x)
    for y in c["tracce"]:
        for col in (c["ovest"], c["est"]):
            s.append({"type": "🪨", "rect": [col, y, 1.5, 1.5],
                      "label": "Traccia del muro del 372, abbattuto (macerie)"})
    if nome == "H3-1":  # le quattro scale della 2A, traslate
        have = {tuple(x["at"]) for x in s if x["type"] == "🪜" and "at" in x}
        s += [{"type": "🪜", "at": at} for at in ([7.5, 12.0], [99.0, 12.0], [9.0, 39.0], [97.5, 39.0])
              if tuple(at) not in have]
    spec["regions"] += [f for f in FIANCHI[nome] if "terrain" in f]
    spec["structures"] = s + [f for f in FIANCHI[nome] if "type" in f]
    if nome == "H3-1":
        spec["units"] = UNITA_H3
        spec["movements"] = MOVIMENTI_H3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scrivi", action="store_true")
    a = ap.parse_args()
    for nome, c in M.items():
        p = D / c["file"]
        spec = json.loads(p.read_text(encoding="utf-8"))
        if any(x.get("label", "").startswith("Traccia del muro") for x in spec["structures"]):
            print(f"{nome}: già rifinito")
            continue
        applica(nome, spec)
        print(f"{nome}: fatto")
        if a.scrivi:
            p.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
