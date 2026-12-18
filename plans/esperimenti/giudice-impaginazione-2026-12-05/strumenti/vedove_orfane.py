#!/usr/bin/env python3
"""R-169: rilevatore di vedove e orfane da PDF (PyMuPDF). Sola misura.
orfana = prima riga di un paragrafo sola in fondo a una colonna;
vedova = ultima riga di un paragrafo sola in cima alla colonna dopo.
Uso: vedove_orfane.py file.pdf [--json out.json]"""
import sys, json, warnings
warnings.filterwarnings("ignore")
import pymupdf

import os
BODY = float(os.environ.get("WO_SIZE", "10.2"))
FONT_PREFIX = os.environ.get("WO_FONT", "EBGaramond")
TOL = 0.15
INDENT = 5.0          # rientro di prima riga sopra questo = inizio paragrafo
SHORT = 6.0           # riga che finisce prima di colR-6 = ultima riga del paragrafo
GAP = 1.45            # salto verticale > GAP*passo => nuovo paragrafo
HEAD_Y, FOOT_Y = 48, 790
TEXTW = 496.0

def page_geometry(page):
    """Margine sinistro L dalla riga sotto la testatina (rule 's' a y~42, larga ~496)."""
    for dr in page.get_drawings():
        r = dr["rect"]
        if dr["type"] == "s" and 480 < r.width < 510 and r.height < 1 and 35 < r.y0 < 50:
            return r.x0, r.x1
    return None

def zones(page):
    z = []
    P = page.rect.width * page.rect.height
    for dr in page.get_drawings():
        r = dr["rect"]
        if r.width * r.height > 0.5 * P:
            continue
        if dr["type"] == "f":
            if r.width <= 3 and r.height >= 12:          # barra verticale di un riquadro
                z.append(pymupdf.Rect(r.x0, r.y0, r.x0 + 236, r.y1))
            elif r.width > 20 and r.height > 8:           # campitura (cella, riquadro)
                z.append(r)
        elif dr["type"] in ("s", "fs") and r.width > 60 and r.height > 15:
            z.append(r)
    return z

def classify_line(l):
    spans = [s for s in l["spans"] if s["text"].strip()]
    if not spans:
        return None
    tot = sum(len(s["text"].strip()) for s in spans)
    body = sum(len(s["text"].strip()) for s in spans
               if abs(s["size"] - BODY) <= TOL and s["font"].startswith(FONT_PREFIX))
    return body / tot if tot else 0

def analyse(path, tabrects=None):
    d = pymupdf.open(path)
    cols = []   # per (page, colonna): lista di elementi ordinati per y
    skipped = []
    stats = {"righe_corpo": 0, "righe_F": 0}
    for pno, page in enumerate(d):
        geo = page_geometry(page)
        if not geo:
            skipped.append(pno + 1); continue
        L, R = geo
        mid = (L + R) / 2
        zs = zones(page)
        items = {"L": [], "R": [], "F": []}
        for b in page.get_text("dict")["blocks"]:
            if b["type"] == 1:
                x0, y0, x1, y1 = b["bbox"]
                if (y1 - y0) < 5 and (x1 - x0) > 300: continue
                c = "L" if x1 <= mid + 5 else "R" if x0 >= mid - 5 else "F"
                items[c].append(dict(kind="img", y0=y0, y1=y1, x0=x0, x1=x1))
                continue
            for l in b["lines"]:
                x0, y0, x1, y1 = l["bbox"]
                if y1 < HEAD_Y or y0 > FOOT_Y: continue
                frac = classify_line(l)
                if frac is None: continue
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                inbox = any(z.x0 - 1 <= cx <= z.x1 + 1 and z.y0 - 1 <= cy <= z.y1 + 1 for z in zs)
                intab = False
                if tabrects:
                    intab = any(r[0] - 1 <= cx <= r[2] + 1 and r[1] - 1 <= cy <= r[3] + 1 for r in tabrects.get(str(pno + 1), []))
                    inbox = inbox or intab
                isbody = frac >= 0.8 and not inbox
                c = "L" if x1 <= mid + 5 else "R" if x0 >= mid - 5 else "F"
                text = "".join(s["text"] for s in l["spans"])
                items[c].append(dict(kind="body" if isbody else "other", tab=intab, x0=x0, x1=x1, y0=y0, y1=y1, text=text))
        for c in "LR":
            its = sorted(items[c], key=lambda e: (e["y0"], e["x0"]))
            # frammenti della stessa riga (PyMuPDF spezza sui vuoti grandi): unisci per y
            mg = []
            for e in its:
                if mg and e["kind"] == mg[-1]["kind"] and e["kind"] in ("body", "other") and abs(e["y0"] - mg[-1]["y0"]) < 2.0 and e.get("tab") == mg[-1].get("tab"):
                    m = mg[-1]
                    m["x0"] = min(m["x0"], e["x0"]); m["x1"] = max(m["x1"], e["x1"])
                    m["y1"] = max(m["y1"], e["y1"]); m["text"] += " " + e["text"]
                else:
                    mg.append(dict(e))
            its = mg
            # una cella di tabella o riga di etichetta sullo stesso y di un'altra riga della colonna: unisci per y
            cl = L if c == "L" else mid + 8.5
            cr = mid - 8.5 if c == "L" else R
            cols.append(dict(page=pno + 1, col=c, L=cl, R=cr, items=its))
        stats["righe_F"] += sum(1 for e in items["F"] if e["kind"] == "body")
    return d, cols, skipped, stats

def build_paragraphs(cols):
    """Scorre le colonne in ordine di lettura e restituisce i paragrafi come liste di (idx_colonna, riga)."""
    paras = []
    cur = None
    prev_col = None
    for ci, col in enumerate(cols):
        its = col["items"]
        pitch = 13.0
        prev = None
        for k, e in enumerate(its):
            if e["kind"] != "body":
                cur = None; prev = e; continue
            indent = e["x0"] - col["L"] > INDENT
            continues_from_prev_col = False
            if k == 0 and prev_col is not None and cur is not None:
                pc = cols[prev_col]
                same_flow = (pc["page"] == col["page"] and pc["col"] == "L" and col["col"] == "R") or \
                            (pc["page"] + 1 == col["page"] and pc["col"] == "R" and col["col"] == "L")
                last = pc["items"][-1] if pc["items"] else None
                last_end = last is not None and last["kind"] == "body" and last["x1"] < pc["R"] - SHORT
                if same_flow and not indent and not last_end and last is cur[-1][1]:
                    continues_from_prev_col = True
            if continues_from_prev_col:
                cur.append((ci, e))
            else:
                new = True
                if prev is not None and prev["kind"] == "body" and cur is not None and not indent:
                    gap = e["y0"] - prev["y0"]
                    prev_end = prev["x1"] < col["R"] - SHORT
                    if gap <= GAP * pitch and not prev_end:
                        new = False
                if new:
                    cur = []; paras.append(cur)
                cur.append((ci, e))
            prev = e
        prev_col = ci
        if not its or its[-1]["kind"] != "body":
            cur = None
    return paras

def detect(cols):
    paras = build_paragraphs(cols)
    out = {"orfane": [], "vedove": []}
    for p in paras:
        cs = [c for c, _ in p]
        if len(set(cs)) < 2 or len(p) < 2:
            continue
        first_col = cs[0]; last_col = cs[-1]
        n_first = sum(1 for c in cs if c == first_col)
        n_last = sum(1 for c in cs if c == last_col)
        col0 = cols[first_col]; col1 = cols[last_col]
        if n_first == 1:
            e = p[0][1]
            out["orfane"].append(dict(page=col0["page"], col=col0["col"], y=round(e["y0"]), len=len(p),
                                      txt=e["text"][:70]))
        if n_last == 1:
            e = p[-1][1]
            colw = col1["R"] - col1["L"]
            out["vedove"].append(dict(page=col1["page"], col=col1["col"], y=round(e["y0"]), len=len(p),
                                      width_frac=round((e["x1"] - e["x0"]) / colw, 2), txt=e["text"][:70]))
    return paras, out

if __name__ == "__main__":
    path = sys.argv[1]
    d, cols, skipped, stats = analyse(path)
    paras, out = detect(cols)
    nb = sum(1 for c in cols for e in c["items"] if e["kind"] == "body")
    nmulti = sum(1 for p in paras if len(p) >= 2)
    res = dict(file=path.split("/")[-1], pagine=len(d), pagine_saltate=skipped, righe_corpo=nb,
               paragrafi=len(paras), paragrafi_2plus=nmulti, righe_corpo_larghe_F=stats["righe_F"],
               n_orfane=len(out["orfane"]), n_vedove=len(out["vedove"]), **out)
    if "--json" in sys.argv:
        json.dump(res, open(sys.argv[sys.argv.index("--json") + 1], "w"), ensure_ascii=False, indent=1)
    print({k: v for k, v in res.items() if k not in ("orfane", "vedove")})
    for k in ("orfane", "vedove"):
        for r in out[k]: print(k, r)
