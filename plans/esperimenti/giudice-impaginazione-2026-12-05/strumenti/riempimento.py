#!/usr/bin/env python3
"""R-169 punto 3: quota di area coperta da testo e immagini per pagina (PyMuPDF), solo descrittivo.
Uso: riempimento.py file.pdf out.json
Quadro = x 43..552.3, y 48..790 (area sotto la testatina e sopra il piede). Maschera a 1 pt.
Varianti: B = bbox dei blocchi (testo+immagini); L = bbox delle righe di testo + immagini;
D = B piu' i riempimenti vettoriali (campiture di riquadri, tabelle)."""
import sys, json, warnings
warnings.filterwarnings("ignore")
import numpy as np, pymupdf
X0,X1,Y0,Y1 = 43,553,48,790
W,H = X1-X0, Y1-Y0
def mark(m, r):
    x0=max(int(np.floor(r[0]))-X0,0); x1=min(int(np.ceil(r[2]))-X0,W)
    y0=max(int(np.floor(r[1]))-Y0,0); y1=min(int(np.ceil(r[3]))-Y0,H)
    if x1>x0 and y1>y0: m[y0:y1,x0:x1]=True
def pct(a,q): return float(np.percentile(a,q))
def run(path):
    d=pymupdf.open(path); rows=[]
    for pno,p in enumerate(d):
        mB=np.zeros((H,W),bool); mL=np.zeros((H,W),bool); mD=np.zeros((H,W),bool)
        for b in p.get_text("dict")["blocks"]:
            mark(mB,b["bbox"]); mark(mD,b["bbox"])
            if b["type"]==1: mark(mL,b["bbox"])
            else:
                for l in b["lines"]: mark(mL,l["bbox"])
        for dr in p.get_drawings():
            if dr.get("fill") is None: continue
            r=dr["rect"]
            if r.width>=500 and r.height<3: continue   # filetti
            if r.width*r.height>0.9*595*842: continue   # fondo pagina
            mark(mD,r)
        rows.append(dict(pagina=pno+1,B=mB.mean(),L=mL.mean(),D=mD.mean()))
    return rows
def stats(rows):
    out={}
    inner=rows[1:-1]
    for k in "BLD":
        a=np.array([r[k] for r in rows]); b=np.array([r[k] for r in inner])
        out[k]=dict(tutte=dict(n=len(a),mediana=pct(a,50),p10=pct(a,10),p90=pct(a,90),sotto40=int((a<.4).sum())),
                    senza_prima_ultima=dict(n=len(b),mediana=pct(b,50),p10=pct(b,10),p90=pct(b,90),sotto40=int((b<.4).sum()),sotto40_pagine=[r["pagina"] for r in inner if r[k]<.4][:60]))
    return out
if __name__=="__main__":
    rows=run(sys.argv[1]); s=stats(rows)
    json.dump(dict(file=sys.argv[1].split("/")[-1],stats=s,pagine=rows),open(sys.argv[2],"w"),indent=1)
    print(sys.argv[1].split("/")[-1])
    for k,v in s.items():
        t=v["senza_prima_ultima"]; print(" ",k,"tutte med %.3f"%v["tutte"]["mediana"],"| senza prima/ultima n=%d med %.3f p10 %.3f p90 %.3f sotto40 %d"%(t["n"],t["mediana"],t["p10"],t["p90"],t["sotto40"]))
