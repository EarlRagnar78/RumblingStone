#!/usr/bin/env python3
"""misura_carattere.py — misura il carattere del corpo di un PDF, per metterlo accanto a un AP.

## Perché esiste

Jfs, 2026-12-18: «il carattere scelto è leggibile e migliora la leggibilità?
misurandolo con gli AP Paizo e Wizards». La risposta si dà con numeri che si
rileggono, non a occhio. Per un PDF e un intervallo di pagine di testo corrente
questo script dà:

| misura | che cosa dice |
|---|---|
| `font`, `corpo_pt` | il carattere e il corpo più frequenti |
| `x_height_em`, `x_height_pt` | l'altezza della x, misurata sui pixel delle righe: è lei, più del corpo, a decidere quanto si legge (Legge e Bigelow 2011, J. Vision 11(5):8) |
| `x_height_mm`, `angolo_gradi_a_40cm` | la stessa a 40 cm di lettura; la gamma di lettura fluente va da circa 0,2° a 2° (ib.) |
| `interlinea` | passo di riga diviso corpo |
| `larghezza_colonna_pt`, `car_per_riga` | la misura: 45-75 caratteri a una colonna (Bringhurst, *The Elements of Typographic Style* §2.1.2), 40-50 a più colonne |
| `inchiostro_per_carattere` | pixel d'inchiostro per carattere sul quadrato del corpo: il «peso» del carattere sulla pagina |
| `contrasto_wcag` | testo contro fondo, WCAG 2.1 SC 1.4.3: 4,5 è il minimo, 7 il livello AAA |
| `car_per_pagina`, `car_per_cm2` | la densità: confronta, non giudica |

## Cosa NON misura, dichiarato

La bellezza, la regolarità del colore tipografico, le legature, l'effetto della
carta. I numeri dicono se il carattere sta nella gamma degli AP; non dicono se
sia il più bello. Il metodo pixel misura la x di un carattere a tratti sottili
con un errore di qualche punto percentuale (confronto col file del font:
Priori Serif 0,347 pixel contro 0,353 dal file, Garamond 0,400 contro 0,400).

## Uso

    python3 scripts/misura_carattere.py PDF --pagine 21-38 [--json]
"""
from __future__ import annotations

import argparse
import collections
import json
import statistics
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

CM_LETTURA = 40.0


def _lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def _lum(rgb):
    return 0.2126 * _lin(rgb[0]) + 0.7152 * _lin(rgb[1]) + 0.0722 * _lin(rgb[2])


def _righe_corpo(doc, pagine):
    """(font, corpo) dominante e le sue righe orizzontali di almeno 25 caratteri."""
    conta = collections.Counter()
    righe = []
    for n in pagine:
        for b in doc[n - 1].get_text("dict")["blocks"]:
            if b["type"]:
                continue
            for ln in b["lines"]:
                if ln["dir"] != (1.0, 0.0):
                    continue
                t = "".join(s["text"] for s in ln["spans"])
                if len(t.strip()) < 25:
                    continue
                s = max(ln["spans"], key=lambda s: len(s["text"]))
                chiave = (s["font"].split("+")[-1], round(s["size"], 1))
                conta[chiave] += len(t)
                righe.append((n, round(b["bbox"][0]), ln, s, chiave, len(t)))
    return conta.most_common(1)[0][0], righe


def misura(pdf: Path, pagine: list[int], dpi_x: int = 600, campione: int = 40) -> dict:
    import numpy as np
    import pymupdf
    doc = pymupdf.open(pdf)
    pagine = [n for n in pagine if n <= len(doc)]
    (font, corpo), righe = _righe_corpo(doc, pagine)
    L = [r for r in righe if r[4] == (font, corpo)]
    # passo di riga: differenze di linea di base nella stessa colonna
    colonne = collections.defaultdict(list)
    for n, x0, ln, s, _, _ in L:
        colonne[(n, round(x0 / 20))].append(s["origin"][1])
    passi = []
    for v in colonne.values():
        v.sort()
        passi += [b - a for a, b in zip(v, v[1:]) if corpo * 1.05 < b - a < corpo * 2.0]
    passo = statistics.median(passi)
    larghezze = [ln["bbox"][2] - ln["bbox"][0] for _, _, ln, _, _, _ in L]
    wmax = statistics.quantiles(larghezze, n=10)[-1]
    piene = [k for _, _, ln, _, _, k in L if ln["bbox"][2] - ln["bbox"][0] >= 0.93 * wmax]
    # x-height e inchiostro, sui pixel di righe lunghe
    xh, dens, cr = [], [], []
    for n, _, ln, s, _, k in L:
        if k < 45 or len(xh) >= campione:
            continue
        r = pymupdf.Rect(ln["bbox"])
        p = doc[n - 1]
        pm = p.get_pixmap(dpi=dpi_x, clip=r, colorspace=pymupdf.csGRAY, alpha=False)
        g = np.frombuffer(pm.samples, dtype=np.uint8).reshape(pm.h, pm.w)
        a = 255 - g.astype(float)
        base = (s["origin"][1] - r.y0) * dpi_x / 72
        su = a.sum(1)[: int(base)][::-1]
        if len(su) < 5:
            continue
        pk = np.percentile(su[: int(corpo * dpi_x / 72 * 0.5)], 75)
        i = next((i for i, v in enumerate(su) if v < 0.5 * pk and i > 2), None)
        if i:
            xh.append(i / (corpo * dpi_x / 72))
        pc = p.get_pixmap(dpi=300, clip=r, colorspace=pymupdf.csRGB, alpha=False)
        rgb = np.frombuffer(pc.samples, dtype=np.uint8).reshape(pc.h, pc.w, 3).astype(float)
        gg = rgb.mean(2)
        bg = np.percentile(gg, 90)
        dens.append((gg < bg * 0.5).sum() / (k * (corpo * 300 / 72) ** 2))
        fg = rgb[gg <= np.percentile(gg, 1.5)].mean(0)
        fo = rgb[gg >= np.percentile(gg, 60)].mean(0)
        l1, l2 = sorted((_lum(fo), _lum(fg)), reverse=True)
        cr.append((l1 + 0.05) / (l2 + 0.05))
    xh_em = statistics.median(xh)
    xh_pt = xh_em * corpo
    xh_mm = xh_pt * 25.4 / 72
    import math
    tot = statistics.mean(len(doc[n - 1].get_text()) for n in pagine)
    pr = doc[pagine[0] - 1].rect
    return {
        "file": pdf.name, "pagine_misurate": len(pagine), "righe_misurate": len(L),
        "font": font, "corpo_pt": corpo,
        "x_height_em": round(xh_em, 3), "x_height_pt": round(xh_pt, 2), "x_height_mm": round(xh_mm, 2),
        "angolo_gradi_a_40cm": round(math.degrees(math.atan(xh_mm / (CM_LETTURA * 10))), 3),
        "passo_pt": round(passo, 2), "interlinea": round(passo / corpo, 3),
        "larghezza_colonna_pt": round(wmax, 1),
        "car_per_riga": statistics.median(piene) if piene else None,
        "inchiostro_per_carattere": round(statistics.median(dens), 3),
        "contrasto_wcag": round(statistics.median(cr), 1),
        "car_per_pagina": round(tot), "car_per_cm2": round(tot / (pr.width * pr.height / 28.35 ** 2), 1),
    }


def _intervallo(s: str) -> list[int]:
    out: list[int] = []
    for pezzo in s.split(","):
        a, _, b = pezzo.partition("-")
        out += list(range(int(a), int(b or a) + 1))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--pagine", required=True, help="pagine di testo corrente, es. 21-38 o 21-26,33-38")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        r = misura(a.pdf, _intervallo(a.pagine))
    except ImportError as e:
        print(f"manca una libreria: {e}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        for k, v in r.items():
            print(f"{k:28} {v}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
