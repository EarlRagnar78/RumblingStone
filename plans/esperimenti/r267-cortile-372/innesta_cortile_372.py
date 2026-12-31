#!/usr/bin/env python3
"""innesta_cortile_372.py — mette il cortile del 372 dentro quello del 1372 (R-267).

Il cortile interno del 372 (`ARC07-CORTILE-INTERNO.json`, 24 × 18 celle) è il
nucleo del cortile della MAPPA 2A: stesso disegno, traslato in modo che la
porta del nucleo e la statua stiano sull'asse della Porta Interna (scelta S1 di
Jfs, 16/12) e che nessun oggetto manchi (scelta S2). Il resto del cortile
allargato ospita i quattro edifici approvati da Jfs il 16/12.

Lo script è deterministico e idempotente: parte dal contratto della 2A, toglie
la vecchia statua, il vecchio portone dell'atrio e la loro uscita, aggiunge il
nucleo traslato e i quattro edifici, sposta sul libero vicino le unità che
cadono su una cella occupata e scrive l'elenco «da → a». Non tocca la griglia
del master: la griglia si ridipinge con `compile_map_json.py` dal contratto.

    python3 plans/esperimenti/r267-cortile-372/innesta_cortile_372.py [--mappa 2A|H3-1]           # stampa
    python3 plans/esperimenti/r267-cortile-372/innesta_cortile_372.py [--mappa 2A|H3-1] --scrivi  # riscrive
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
C372 = ROOT / "07_il Portale Della Forgia Eterna/Mappe/contratti-json/ARC07-CORTILE-INTERNO.json"
MAPPE = {
    "2A": ROOT / "08_La Battaglia Di Hammerfist/Mappe/fortezza-json/HF-2A-fortezza.json",
    "H3-1": ROOT / "08_La Battaglia Di Hammerfist/Mappe/fortezza-json/HF-H3-1-cortile-sfondato.json",
}
SC = 1.5
DCOL, DRIG = 48, 17  # traslazione del nucleo, in celle (colonne, righe); main() la cambia per la H3-1
# cortile interno, in celle (col0, riga0, col1, riga1): 2A colonne 30-89, righe 20-39
CORTILE = (30, 20, 90, 40)


def m(v):  # celle -> metri
    return round(v * SC, 1)


def rect_m(r):
    return [m(r[0] + DCOL), m(r[1] + DRIG), m(r[2]), m(r[3])]


def celle(rect):  # rettangolo in metri -> insieme di celle (col, riga)
    x, y, w, h = rect
    c0, r0 = round(x / SC), round(y / SC)
    return {(c, r) for c in range(c0, c0 + round(w / SC)) for r in range(r0, r0 + round(h / SC))}


def nucleo_372(spec372):
    """Regioni e strutture del 372 traslate, come (regioni, strutture)."""
    regioni, strutture = [], []
    for r in spec372["regions"]:
        if r["terrain"] in ("🏰", "⬛", "🟦"):  # il pavimento lavorato è già il ⬜ del cortile
            regioni.append({"terrain": r["terrain"], "rect": rect_m(r["rect"])})
    for s in spec372["structures"]:
        if s["type"] in ("☁", "⚔"):  # cielo aperto e arena del duello: non servono nel 1372
            continue
        if s["type"] == "🚪" and s.get("rect") == [14, 3, 2, 1]:  # l'atrio: lo rifà main(), a 6 m
            continue
        n = {"type": s["type"]}
        if "rect" in s:
            n["rect"] = rect_m(s["rect"])
        else:
            n["at"] = [m(s["at"][0] + DCOL), m(s["at"][1] + DRIG)]
        if s["type"] == "🗿":  # la 2A la dà alta 4 m su una base di 3 × 3 m: 2 × 2 celle, la riga del 372 e quella sotto
            n["rect"] = [m(11 + DCOL), m(4 + DRIG), m(2), m(2)]
            n["label"] = ("Statua del Re Antenato: la statua del 372, alta 4 m, base 3 × 3 m, appoggiata al muro "
                          "nord del nucleo e sull'asse della Porta Interna; dietro, il tunnel di fuga")
        strutture.append(n)
    return regioni, strutture


def edifici(oc=0, orr=0):
    """I quattro edifici del cortile allargato (Jfs 16/12, «Sì, nel cortile allargato»).
    Le coordinate sono quelle della 2A; `oc` e `orr` le portano sull'altra mappa."""
    def box(c, r, w, h):
        return {"terrain": "⬛", "rect": [m(c + oc), m(r + orr), m(w), m(h)]}

    def porta(c, r, w, h, nome):
        return {"type": "🚪", "rect": [m(c + oc), m(r + orr), m(w), m(h)], "label": nome}

    reg = [box(32, 21, 14, 4), box(74, 21, 14, 4), box(32, 28, 5, 10)]
    for c in (76, 80, 84):
        for r in (29, 34):
            reg.append({"terrain": "🎪", "rect": [m(c + oc), m(r + orr), m(4), m(3)]})
    st = [porta(39, 24, 2, 1, "Caserma ovest: quartieri e armeria (porta sul cortile)"),
          porta(80, 24, 2, 1, "Caserma est: magazzino e quartieri (porta sul cortile)"),
          porta(36, 32, 1, 2, "Sala lunga ovest: cappella (porta sul cortile)")]
    return reg, st


def libere_vicino(cella, occupate, centri):
    """Cella libera più vicina; a pari distanza, quella che cambia meno le distanze dai due centri."""
    c0, r0 = cella
    mig = None
    for dc in range(-12, 13):
        for dr in range(-12, 13):
            c, r = c0 + dc, r0 + dr
            if (c, r) in occupate or not (CORTILE[0] <= c < CORTILE[2] and CORTILE[1] <= r < CORTILE[3]):
                continue
            d = max(abs(dc), abs(dr))
            var = sum(abs(max(abs(c - x), abs(r - y)) - max(abs(c0 - x), abs(r0 - y))) for x, y in centri)
            chiave = (d, var)
            if mig is None or chiave < mig[0]:
                mig = (chiave, (c, r))
    return mig[1]


def porta_atrio_e_tunnel(spec, col, riga, w=4):
    """Il portone dell'atrio (6 m) e il ❔ del tunnel nel muro nord del nucleo."""
    return [{"type": "❔", "at": [m(col - 1), m(riga)]},  # nel muro, a fianco della statua: ha un lato percorribile
            {"type": "🚪", "rect": [m(col + 2), m(riga), m(w), m(1)],
             "label": "Porta dell'atrio della cittadella (6 m): cade il Giorno 3"}]


def innesta_2a(spec):
    vecchi = [s for s in spec["structures"]
              if s["type"] in ("🗿", "❔") or (s["type"] == "🚪" and s["rect"][1] == 28.5)]
    spec["structures"] = [s for s in spec["structures"] if s not in vecchi]
    reg, st = nucleo_372(json.loads(C372.read_text(encoding="utf-8")))
    ereg, est = edifici()
    st += porta_atrio_e_tunnel(spec, 59, 20)
    for mv in spec["movements"]:
        if mv["name"].startswith("Ritirata"):
            mv["path"] = [[88.5, 79.5], [57.75, 70.5], [57.75, 64.5], [88.5, 64.5], [88.5, 61.5],
                          [88.5, 45.0], [87.0, 36.0], [87.0, 31.5], [87.0, 30.75]]
    return reg, st, ereg, est, len(vecchi), {}


def innesta_h31(spec):
    """H3-1: il cortile è lo stesso della 2A, spostato di 24 colonne e 17 righe (6, 3 invece di 30, 20)."""
    vecchi = [s for s in spec["structures"] if s["type"] in ("🗿", "❔", "🔒")]
    spec["structures"] = [s for s in spec["structures"] if s not in vecchi]
    reg, st = nucleo_372(json.loads(C372.read_text(encoding="utf-8")))
    ereg, est = edifici(-24, -17)
    st += [{"type": "❔", "at": [m(34), m(3)]},  # nel muro, a fianco della statua: ha un lato percorribile
           {"type": "🔒", "rect": [m(37), m(3), m(4), m(1)],
            "label": "Porta dell'atrio, sbarrata: gli orchi la sfondano dopo la ritirata"}]
    # statua: la 2A la dà alta 4 m su una base di 3 × 3 m (2 × 2 celle); qui conserva la sua regola di gioco
    for s in st:
        if s["type"] == "🗿":
            s["label"] = ("Statua del Re Antenato (4 m; base spingibile For CD 20 / Storia CD 15: rivela il "
                          "tunnel); sta appoggiata al muro nord del nucleo, sull'asse della Porta Interna")
    # brecce nei muri del nucleo, allineate a quelle della cinta (card di Jfs sulla H3-1)
    for nome, col in (("OVEST", 24), ("EST", 47)):
        st.append({"type": "🪨", "rect": [m(col), m(12), m(1), m(3)],
                   "label": f"BRECCIA {nome} nel muro del nucleo del 372 (macerie, terreno difficile)"})
    # la pozza d'acido a (44, 12) cadrebbe sotto l'arco est: va nella cella libera fra il nucleo e l'arco sud
    for s in spec["structures"]:
        if s["type"] == "💀" and s["at"] == [66.0, 18.0]:
            s["at"] = [m(38), m(13)]
    # i nani si dispongono attorno alla statua e alla porta del nucleo
    nuove = {"Nucleo": {"rect": [m(30), m(8), m(12), m(3)]},
             "Anello difensivo — arco OVEST": {"rect": [m(26), m(7), m(2), m(7)]},
             "Anello difensivo — arco EST": {"rect": [m(44), m(7), m(2), m(7)]},
             "Anello difensivo — arco SUD": {"rect": [m(28), m(14), m(12), m(2)]}}
    for u in spec["units"]:
        for k, a in nuove.items():
            if u["name"].startswith(k):
                u["area"] = a
        for k, (c, r) in {"Re Thorek": (35, 9), "Harbek": (36, 9), "Borin": (34, 4),
                          "Dara": (36, 4), "Nala": (33, 4)}.items():
            if u["name"].startswith(k):
                u["at"] = [m(c), m(r)]
    for mv in spec["movements"]:
        if mv["name"].startswith("Assalto orchi su per la scala ovest"):
            mv["path"] = [[45.0, 46.5], [22.5, 42.0], [22.5, 39.0], [54.0, 39.0], [54.0, 36.0], [54.0, 25.5]]
        elif mv["name"].startswith("Assalto orchi dalla BRECCIA EST"):
            mv["path"] = [[106.5, 22.5], [99.0, 22.5], [73.5, 22.5], [73.5, 19.5], [70.5, 19.5]]
        elif mv["name"].startswith("Assalto orchi dalla BRECCIA OVEST"):
            mv["path"] = [[0.0, 22.5], [7.5, 22.5], [7.5, 13.5], [33.0, 13.5], [33.0, 19.5], [36.0, 19.5]]
        elif mv["name"].startswith("Evacuazione"):
            mv["path"] = [[52.5, 13.5], [51.0, 6.0], [51.0, 4.5]]
    return reg, st, ereg, est, len(vecchi), {}


def main() -> int:
    global DCOL, DRIG, CORTILE
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--mappa", choices=sorted(MAPPE), default="2A")
    ap.add_argument("--scrivi", action="store_true", help="riscrive il contratto della mappa")
    a = ap.parse_args()
    if a.mappa == "H3-1":
        DCOL, DRIG, CORTILE = 24, 0, (6, 3, 66, 23)
    path = MAPPE[a.mappa]
    spec = json.loads(path.read_text(encoding="utf-8"))
    statua_x = m(11 + DCOL)
    if any(s.get("type") == "🗿" and s["rect"][0] == statua_x for s in spec["structures"]):
        print("già innestato: niente da fare")
        return 0
    reg, st, ereg, est, tolte, _ = (innesta_2a if a.mappa == "2A" else innesta_h31)(spec)
    for s in spec["structures"]:  # B2 è la torre di espansione del 1372, non la torre nord del 372
        if "label" in s and "la torre nord del 372" in s["label"]:
            s["label"] = s["label"].replace("la torre nord del 372", "la torre di espansione del 1372")
    spec["regions"] += reg + ereg
    spec["structures"] += st + est

    # le unità che cadono su una cella occupata vanno sulla più vicina libera
    occ = set()
    for r in reg + ereg:
        if r["terrain"] in ("🏰", "⬛", "🟦", "🎪"):
            occ |= celle(r["rect"])
    for s in st + est:
        if "rect" in s and s["type"] in ("🗿", "⚒", "🏮", "🏗", "🔔", "🗼", "🪨", "🚪", "🔒"):
            occ |= celle(s["rect"])
        elif "at" in s and s["type"] in ("⚒", "🏗", "🔔", "🗼", "🪨", "❔"):
            occ.add((int(s["at"][0] // SC), int(s["at"][1] // SC)))
    centri = [(60 - 48 + DCOL, 40 - 17 + DRIG), (59 - 48 + DCOL, 21 - 17 + DRIG)]
    spostate, bloccate = [], []
    for u in spec["units"]:
        if "at" in u:
            c = (int(u["at"][0] // SC), int(u["at"][1] // SC))
            if c in occ and not (a.mappa == "H3-1" and u["name"].startswith("Dara")):  # Dara sta sulla statua
                n = libere_vicino(c, occ, centri)
                u["at"] = [m(n[0]), m(n[1])]
                spostate.append((u["name"], c, n))
        elif "area" in u:
            cs = celle(u["area"]["rect"])
            if cs & occ:
                bloccate.append((u["name"], sorted(cs & occ)[:6]))

    print(f"{a.mappa}: regioni +{len(reg) + len(ereg)}, strutture +{len(st) + len(est)} (tolte {tolte})")
    for nome, da, a_ in spostate:
        print(f"  sposta {nome}: {da} → {a_}")
    for nome, cs in bloccate:
        print(f"  ⚠ area su celle occupate: {nome} {cs}")
    if a.scrivi:
        path.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"scritto {path.relative_to(ROOT)}")
    return 1 if bloccate else 0


if __name__ == "__main__":
    sys.exit(main())
