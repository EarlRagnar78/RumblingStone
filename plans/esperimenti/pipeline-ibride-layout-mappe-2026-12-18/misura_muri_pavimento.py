"""Quanto si distinguono muri e pavimento, con la maschera esatta dal JSON/master (non da Otsu).
Uso: misura_muri_pavimento.py MASTER.md NOME=IMMAGINE_SENZA_MARGINI.png ...
Per ogni immagine: luminosità media muri/pavimento (differenza), densità di bordi Canny nei due insiemi (differenza),
deviazione standard locale (grana). Si usa il 70% centrale di ogni casella, per non misurare la griglia e il contorno."""
import sys, re, json
sys.path.insert(0, "scripts")
import numpy as np, cv2
import render_map_svg as R
md = sys.argv[1]; C, RW = 10, 13
txt = open(md, encoding="utf-8").read(); blocco = txt[txt.index("STANZA DELLA CORONA — 15 m"):]
righe = {}
for l in blocco.split("\n"):
    m = re.match(r"^(\d\d)\s+(.*)", l)
    if m and len(righe) < RW and int(m.group(1)) not in righe:
        c = R.parse_row_cells(m.group(2))
        if len(c) >= C: righe[int(m.group(1))] = c[:C]
out = {}
for a in sys.argv[2:]:
    nome, f = a.split("=", 1); im = cv2.imread(f); h, w = im.shape[:2]
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(float) / 255
    ed = cv2.Canny((g * 255).astype("uint8"), 80, 160) > 0
    loc = cv2.GaussianBlur(g * g, (0, 0), 3) - cv2.GaussianBlur(g, (0, 0), 3) ** 2
    cw, ch = w / C, h / RW; M = {"m": [], "p": []}
    for r in range(1, RW + 1):
        for c in range(C):
            x0, x1 = int(c * cw + cw * .15), int((c + 1) * cw - cw * .15); y0, y1 = int((r - 1) * ch + ch * .15), int(r * ch - ch * .15)
            M["m" if righe[r][c] == "🏰" else "p"].append((slice(y0, y1), slice(x0, x1)))
    def st(L):
        v = np.concatenate([g[s].ravel() for s in L]); e = np.mean([ed[s].mean() for s in L]); s_ = np.mean([np.sqrt(np.maximum(loc[s], 0)).mean() for s in L])
        return v.mean(), e, s_
    (lm, em, sm), (lp, ep, sp) = st(M["m"]), st(M["p"])
    out[nome] = {"celle_muro": len(M["m"]), "celle_pavimento": len(M["p"]), "luminosita_muro": round(lm, 3), "luminosita_pavimento": round(lp, 3),
                 "delta_luminosita": round(abs(lp - lm), 3), "bordi_muro": round(em, 3), "bordi_pavimento": round(ep, 3), "delta_bordi": round(abs(ep - em), 3),
                 "grana_muro": round(sm, 3), "grana_pavimento": round(sp, 3), "delta_grana": round(abs(sp - sm), 3)}
print(json.dumps(out, indent=1, ensure_ascii=False))
