"""Pittura composita (R-288): pavimento da una pittura, celle muro del contratto JSON da un'altra, stessa pianta e stesso Canny.
Uso: composita_muri.py BASE.png MURI.png CONTRATTO.json USCITA.png   (BASE e MURI: sola scacchiera, 10x13 caselle, stessa misura)
Le celle muro sono le regioni 🏰 del contratto; il confine passa sulle linee delle caselle (nessuna sfumatura).
Post-elaborazione dichiarata: l'unione non è una pittura del modello."""
import sys, json
import cv2
base, muri, contr, out = sys.argv[1:5]
a = cv2.imread(base); b = cv2.imread(muri); assert a.shape == b.shape
d = json.load(open(contr, encoding="utf-8")); C, R = d["map_size"]; h, w = a.shape[:2]
for r in d.get("regions", []):
    if r["terrain"] != "🏰": continue
    x, y, rw, rh = r["rect"]
    x0, x1, y0, y1 = round(x * w / C), round((x + rw) * w / C), round(y * h / R), round((y + rh) * h / R)
    a[y0:y1, x0:x1] = b[y0:y1, x0:x1]
cv2.imwrite(out, a)
