#!/usr/bin/env python3
"""misura_fregio.py — misura il fregio del margine esterno di un booklet e lo mette accanto agli AP.

## Perché esiste

Jfs, 2026-12-18: negli AP la pagina destra porta, dall'angolo in alto verso metà
pagina sul bordo esterno, un fregio che dice in quale sezione dell'avventura
sei; farne uno nostro, «misurando il risultato e paragonando a quello
dell'AP». Questo script è la misura. Non giudica la bellezza: dice se il
fregio c'è, dove sta, quanto pesa sulla pagina e se leggerlo costa fatica.

## Cosa misura (per un PDF `--tipo nostro`, `paizo` o `wizards`)

| misura | che cosa dice |
|---|---|
| `pagine_destre_con_fregio`, `pagine_sinistre_con_fregio` | quante pagine lo portano, e da che parte |
| `larghezza_pagina`, `altezza_pagina` | la linguetta in quota della pagina (Paizo: 5,1 % x 5,7 %) |
| `distanza_bordo_mm` | dal taglio: sotto 5 mm una stampante di casa lo taglia |
| `distanza_dal_testo_pt` | dal blocco di testo più vicino: sotto 0 sarebbe sovrapposto |
| `colori_distinti` | quanti colori compaiono nelle linguette |
| `contrasto_etichetta` | WCAG 2.1 SC 1.4.3 fra il colore del testo e quello della linguetta, minimo 4,5 |
| `posizione_costante` | la linguetta sta alla stessa quota su tutte le pagine che la portano |
| `testo_orizzontale_uguale` | col `--base`: il testo orizzontale di ogni pagina, il corpo, identico al PDF di main (zero densità in più) |

I tre tipi leggono la linguetta in modo diverso perché gli AP la fanno
diversa: Paizo è un rettangolo pieno d'angolo, senza testo; Wizards è
un'etichetta ruotata nel margine; la nostra è un rettangolo pieno con testo
ruotato. Gli originali degli AP restano in /mnt/project-files (non entrano nel
repo); qui entrano solo le misure.

## Uso

    python3 scripts/misura_fregio.py NUOVO.pdf --base MAIN.pdf --check
    python3 scripts/misura_fregio.py BURNT.pdf --tipo paizo
    python3 scripts/misura_fregio.py RHOD.pdf --tipo wizards --pagine 21-117
"""
from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

MM = 72 / 25.4
MARGINE_STAMPABILE_MM = 5.0   # una stampante di casa non stampa nei primi ~5 mm
CONTRASTO_MIN = 4.5           # WCAG 2.1, SC 1.4.3, testo normale (livello AA)


def _lin(c: float) -> float:
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def luminanza(rgb: tuple[float, float, float]) -> float:
    """Luminanza relativa WCAG 2.1 di un colore con canali 0..1."""
    r, g, b = (_lin(x) for x in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrasto(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    """Rapporto di contrasto WCAG 2.1 fra due colori con canali 0..1."""
    la, lb = sorted((luminanza(a), luminanza(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def int_a_rgb(v: int) -> tuple[float, float, float]:
    return ((v >> 16 & 255) / 255, (v >> 8 & 255) / 255, (v & 255) / 255)


def _linguette(pagina, tipo: str) -> list[dict]:
    """Il rettangolo pieno più alto che sta nel margine esterno, in alto."""
    r = pagina.rect
    fascia = 70 if tipo == "paizo" else 60
    out = []
    for d in pagina.get_drawings():
        f = d.get("fill")
        rc = d["rect"]
        if not f or rc.width < 8 or rc.width > 45 or rc.height < 20:
            continue
        if rc.y0 > 5 or rc.y1 > r.height * 0.8:
            continue
        a_destra = rc.x0 > r.width - fascia
        a_sinistra = rc.x1 < fascia
        if not (a_destra or a_sinistra):
            continue
        out.append({"rect": rc, "fill": tuple(f), "lato": "destra" if a_destra else "sinistra"})
    out.sort(key=lambda x: -x["rect"].height)
    return out[:1]


def _testo_orizzontale(pagina, fuori=None) -> str:
    """Il testo orizzontale della pagina; `fuori` esclude lo spazio della linguetta (il suo numero di capitolo)."""
    import pymupdf
    righe = []
    for b in pagina.get_text("dict")["blocks"]:
        if b["type"]:
            continue
        for ln in b["lines"]:
            if ln["dir"] == (1.0, 0.0):
                if fuori is not None and pymupdf.Rect(ln["bbox"]).intersects(fuori):
                    continue
                righe.append("".join(s["text"] for s in ln["spans"]))
    return hashlib.sha1("\n".join(righe).encode()).hexdigest()


def misura(pdf: Path, tipo: str, base: Path | None, pagine: range | None) -> dict:
    import pymupdf
    doc = pymupdf.open(pdf)
    base_doc = pymupdf.open(base) if base else None
    nums = list(pagine) if pagine else list(range(1, len(doc) + 1))
    nums = [n for n in nums if n <= len(doc)]
    con = {"destra": 0, "sinistra": 0}
    larghezze, altezze, bordi, distanze, colori, contrasti, y0s = [], [], [], [], set(), [], []
    etichette = 0
    sotto_il_fregio: list[int] = []
    for n in nums:
        p = doc[n - 1]
        w, h = p.rect.width, p.rect.height
        if tipo == "wizards":
            # etichetta ruotata nel margine esterno: una per pagina
            lato = None
            for b in p.get_text("dict")["blocks"]:
                if b["type"] == 0 and (b["bbox"][0] > w - 70 or b["bbox"][2] < 70) and b["bbox"][1] < h * 0.5:
                    for ln in b["lines"]:
                        if ln["dir"] != (1.0, 0.0) and "".join(s["text"] for s in ln["spans"]).strip():
                            lato = "destra" if b["bbox"][0] > w / 2 else "sinistra"
            if lato:
                etichette += 1
                con[lato] += 1
            continue
        for lg in _linguette(p, tipo):
            rc = lg["rect"]
            con[lg["lato"]] += 1
            larghezze.append(rc.width / w)
            altezze.append(rc.height / h)
            bordo = (w - rc.x1) if lg["lato"] == "destra" else rc.x0
            bordi.append(round(bordo / MM, 1))
            y0s.append(round(rc.y0, 1))
            colori.add(tuple(round(c, 2) for c in lg["fill"]))
            for b in p.get_text("dict")["blocks"]:
                if b["type"] != 0:
                    continue
                for ln in b["lines"]:
                    for s in ln["spans"]:
                        if pymupdf.Rect(s["bbox"]).intersects(rc) and s["text"].strip():
                            etichette += 1
                            # il numero nel medaglione sta su un fondo chiaro: si misura l'etichetta
                            if s["bbox"][3] < rc.y1 - 26:
                                contrasti.append(round(contrasto(int_a_rgb(s["color"]), lg["fill"]), 1))
            # che cosa sta sotto la linguetta (la linguetta sta sopra a tutto)
            sotto = 0
            for im in p.get_image_info():
                ib = pymupdf.Rect(im["bbox"])
                if ib.width < w * 0.95 and (ib & rc).get_area() > 16:
                    sotto += 1
            for d in p.get_drawings():
                dr = d["rect"]
                if d.get("fill") and dr.width < w * 0.9 and dr != rc and not rc.contains(dr) and (dr & rc).get_area() > 16:
                    sotto += 1
            sotto_il_fregio.append(sotto)
            lato_x = rc.x0 if lg["lato"] == "destra" else rc.x1
            dist = []
            for b in p.get_text("dict")["blocks"]:
                if b["type"] != 0 or not any(ln["dir"] == (1.0, 0.0) for ln in b["lines"]):
                    continue
                bb = b["bbox"]
                if lg["lato"] == "destra" and bb[2] <= lato_x + 0.1 and bb[1] < rc.y1:
                    dist.append(lato_x - bb[2])
                if lg["lato"] == "sinistra" and bb[0] >= lato_x - 0.1 and bb[1] < rc.y1:
                    dist.append(bb[0] - lato_x)
            if dist:
                distanze.append(round(min(dist), 1))
    r = {
        "file": pdf.name,
        "tipo": tipo,
        "pagine": len(nums),
        "pagine_destre_con_fregio": con["destra"],
        "pagine_sinistre_con_fregio": con["sinistra"],
        "etichette_nel_fregio": etichette,
    }
    if larghezze:
        r.update({
            "larghezza_pagina": round(statistics.median(larghezze), 4),
            "altezza_pagina": round(statistics.median(altezze), 4),
            "distanza_bordo_mm": min(bordi),
            "distanza_dal_testo_pt": min(distanze) if distanze else None,
            "colori_distinti": len(colori),
            "posizione_costante": len(set(y0s)) == 1,
            "pagine_con_qualcosa_sotto_il_fregio": sum(1 for x in sotto_il_fregio if x),
            "contrasto_etichetta": min(contrasti) if contrasti else None,
        })
    if base_doc is not None:
        diverse = []
        for n in nums:
            if n > len(base_doc):
                continue
            lg = _linguette(doc[n - 1], tipo)
            zona = lg[0]["rect"] + (-2, 0, 2, 28) if lg else None
            if _testo_orizzontale(doc[n - 1], zona) != _testo_orizzontale(base_doc[n - 1], zona):
                diverse.append(n)
        r["pagine_base"] = len(base_doc)
        r["pagine_con_testo_orizzontale_diverso"] = len(diverse)
        r["testo_orizzontale_uguale"] = len(doc) == len(base_doc) and not diverse
    return r


def _intervallo(s: str | None) -> range | None:
    if not s:
        return None
    a, _, b = s.partition("-")
    return range(int(a), int(b or a) + 1)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--tipo", choices=("nostro", "paizo", "wizards"), default="nostro")
    ap.add_argument("--base", type=Path, help="il PDF di main da confrontare")
    ap.add_argument("--pagine", help="intervallo, es. 21-117")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--check", action="store_true",
                    help="esce 1 se il fregio esce dall'area stampabile, copre il testo, "
                         "ha contrasto sotto 4,5 o cambia il corpo")
    a = ap.parse_args(argv)
    r = misura(a.pdf, a.tipo, a.base, _intervallo(a.pagine))
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        for k, v in r.items():
            print(f"{k:42} {v}")
    if not a.check:
        return 0
    guasti = []
    if r.get("distanza_bordo_mm") is not None and r["distanza_bordo_mm"] < MARGINE_STAMPABILE_MM:
        guasti.append("fuori dall'area stampabile")
    if r.get("distanza_dal_testo_pt") is not None and r["distanza_dal_testo_pt"] < 0:
        guasti.append("copre il testo")
    if r.get("contrasto_etichetta") is not None and r["contrasto_etichetta"] < CONTRASTO_MIN:
        guasti.append("contrasto sotto 4,5")
    if r.get("testo_orizzontale_uguale") is False:
        guasti.append("il corpo del testo è cambiato")
    for g in guasti:
        print("✗", g, file=sys.stderr)
    return 1 if guasti else 0


if __name__ == "__main__":
    raise SystemExit(main())
