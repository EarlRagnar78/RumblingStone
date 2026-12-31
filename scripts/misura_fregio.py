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
| `testo_uguale`, `righe_perse` | col `--base`: ogni riga di main ricompare lettera per lettera nel volume nuovo (il testo non cambia; a capo e numero di pagina possono cambiare). La testatina di main e la linguetta vecchia non contano. Dal 2026-12-18 il fregio toglie la testatina e il margine alto scende: il confronto è sull'intero volume, non più pagina per pagina |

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
import collections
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
        # la nostra parte dal bordo superiore a 0,5 cm (ADR-0184): 16 pt di tolleranza
        if rc.y0 > 16 or rc.y1 > r.height * 0.8:
            continue
        a_destra = rc.x0 > r.width - fascia
        a_sinistra = rc.x1 < fascia
        if not (a_destra or a_sinistra):
            continue
        out.append({"rect": rc, "fill": tuple(f), "lato": "destra" if a_destra else "sinistra"})
    out.sort(key=lambda x: -x["rect"].height)
    return out[:1]


# sotto questa quota (pt dal bordo alto) una riga è la testatina di main: il corpo
# comincia a 2,1 cm = 59,5 pt. La testatina non c'è più col fregio (ADR-0184).
QUOTA_CORPO_MAIN_PT = 59.5


def _righe(pagina) -> list[dict]:
    """Le righe di testo della pagina, con l'inchiostro di ogni span.

    Il riquadro di uno span di PyMuPDF include lo spazio finale della riga,
    che si stampa dopo l'ultima lettera: misurare su quello dice che il testo
    tocca la linguetta quando non la tocca. Qui il bordo è quello delle lettere.
    """
    import pymupdf
    out = []
    for b in pagina.get_text("rawdict")["blocks"]:
        if b["type"]:
            continue
        for ln in b["lines"]:
            spans = []
            for sp in ln["spans"]:
                lettere = [c for c in sp["chars"] if c["c"].strip()]
                if not lettere:
                    continue
                ink = pymupdf.Rect(
                    min(c["bbox"][0] for c in lettere), min(c["bbox"][1] for c in lettere),
                    max(c["bbox"][2] for c in lettere), max(c["bbox"][3] for c in lettere))
                spans.append({"text": "".join(c["c"] for c in sp["chars"]), "ink": ink,
                              "color": sp["color"], "bbox": sp["bbox"]})
            if spans:
                ink_riga = spans[0]["ink"]
                for sp in spans[1:]:
                    ink_riga = ink_riga | sp["ink"]
                out.append({"dir": ln["dir"], "spans": spans, "ink": ink_riga,
                            "blocco": b["bbox"]})
    return out


def _testi_corpo(doc, nums, tipo: str, sotto_testatina: bool = False) -> list[str]:
    """Le lettere di ogni riga del corpo (non linguetta, non testatina di main)."""
    out = []
    for n in nums:
        if n > len(doc):
            continue
        p = doc[n - 1]
        lg = _linguette(p, tipo)
        zona = lg[0]["rect"] if lg else None
        for ln in _righe(p):
            if ln["dir"] != (1.0, 0.0):
                continue
            if zona is not None and ln["ink"].intersects(zona):
                continue
            if sotto_testatina and ln["ink"].y1 <= QUOTA_CORPO_MAIN_PT:
                continue
            t = "".join(ch for sp in ln["spans"] for ch in sp["text"] if ch.isalpha())
            if len(t) >= 7:
                out.append(t)
    return out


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
        righe = _righe(p)
        for lg in _linguette(p, tipo):
            rc = lg["rect"]
            con[lg["lato"]] += 1
            larghezze.append(rc.width / w)
            altezze.append(rc.height / h)
            bordo = (w - rc.x1) if lg["lato"] == "destra" else rc.x0
            bordi.append(round(bordo / MM, 1))
            y0s.append(round(rc.y0, 1))
            colori.add(tuple(round(c, 2) for c in lg["fill"]))
            for ln in righe:
                for sp in ln["spans"]:
                    if sp["ink"].intersects(rc) and sp["text"].strip():
                        etichette += 1
                        # il numero nel medaglione sta su un fondo chiaro: si misura l'etichetta
                        if sp["ink"].y1 < rc.y1 - 26:
                            contrasti.append(round(contrasto(int_a_rgb(sp["color"]), lg["fill"]), 1))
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
            for ln in righe:
                if ln["dir"] != (1.0, 0.0) or ln["blocco"][1] >= rc.y1:
                    continue
                ink = ln["ink"]
                if lg["lato"] == "destra" and ink.x1 <= lato_x + 0.1:
                    dist.append(lato_x - ink.x1)
                if lg["lato"] == "sinistra" and ink.x0 >= lato_x - 0.1:
                    dist.append(ink.x0 - lato_x)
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
        # Il confronto è sull'intero volume, non pagina per pagina: col fregio
        # la testatina non c'è più e il corpo guadagna spazio, quindi il testo
        # scorre diversamente. Si chiede che ogni riga di main ricompaia, lettera
        # per lettera, nel volume nuovo (a capo diverso, stesse lettere). Le
        # righe ripetute in main (intestazioni di tabella «(segue)») non contano:
        # il loro numero dipende dai punti di rottura, e il testo no.
        da_main = _testi_corpo(base_doc, nums, tipo, sotto_testatina=True)
        da_nuovo = "".join(_testi_corpo(doc, nums, tipo))
        # «(segue)» è l'intestazione che una tabella lunga ripete su ogni pagina:
        # quante volte compare dipende dove cade il punto di rottura, non dal testo
        perse = sorted({t for t in da_main if not t.endswith("segue") and t not in da_nuovo})
        r["pagine_base"] = len(base_doc)
        r["righe_perse"] = len(perse)
        r["testo_uguale"] = not perse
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
    if r.get("testo_uguale") is False:
        guasti.append("il testo del volume è cambiato (lettere diverse da main)")
    for g in guasti:
        print("✗", g, file=sys.stderr)
    return 1 if guasti else 0


if __name__ == "__main__":
    raise SystemExit(main())
