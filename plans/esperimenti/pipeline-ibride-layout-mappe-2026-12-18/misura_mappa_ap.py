"""Misure oggettive di una mappa a colori, uguali per le mappe degli AP e per la nostra dipinta (R-288, P4).
Ogni immagine si ridimensiona a 768 px di larghezza e si guarda la finestra interna (84 % per lato, per
escludere bordo di pergamena e cornice). Misure, tutte su pixel:
  - colore: saturazione e valore medi (HSV), contrasto RMS della luminanza, numero di colori (4 bit per canale)
    che coprono il 90 % dei pixel
  - dettaglio: densità dei bordi (Canny 100/200 sulla finestra sfocata)
  - griglia: periodo trovato dall'autocorrelazione del profilo di gradiente, caselle per larghezza, contrasto WCAG
    fra i pixel sulle linee della griglia e il centro delle caselle
  - separazione muro/pavimento: distanza di luminanza fra le due classi di Otsu sulle medie a celle di 24 px
Uso: misura_mappa_ap.py NOME=file.png[:periodo_noto_px] ...   (il periodo noto si dà solo per la nostra, dove la griglia è del JSON)"""
import sys, json, numpy as np, cv2
from skimage.filters import threshold_otsu
def lum(rgb):
    c = rgb / 255.0; c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]
def periodo(g):
    gx = np.abs(np.diff(g.astype(float), axis=1)).mean(axis=0); gy = np.abs(np.diff(g.astype(float), axis=0)).mean(axis=1)
    res = []
    for p in (gx, gy):
        p = p - p.mean(); ac = np.correlate(p, p, "full")[len(p) - 1:]; ac /= ac[0] + 1e-9
        lo, hi = 14, min(110, len(p) // 3); k = lo + int(np.argmax(ac[lo:hi])); res.append((k, float(ac[k])))
    return res
def contrasto_griglia(rgb, per_x, per_y):
    L = lum(rgb.astype(float)); h, w = L.shape
    def fase(profilo, per):
        best = max(range(int(per)), key=lambda f: np.mean([profilo[int(round(f + i * per))] for i in range(int((len(profilo) - f - 1) / per))]))
        return best
    gx = np.abs(np.diff(L, axis=1)).mean(axis=0); gy = np.abs(np.diff(L, axis=0)).mean(axis=1)
    fx, fy = fase(gx, per_x), fase(gy, per_y)
    xs = [int(round(fx + i * per_x)) for i in range(int((w - fx - 1) / per_x))]
    ys = [int(round(fy + i * per_y)) for i in range(int((h - fy - 1) / per_y))]
    mask = np.zeros((h, w), bool)
    for x in xs: mask[:, max(0, x - 1):x + 2] = True
    for y in ys: mask[max(0, y - 1):y + 2, :] = True
    centro = np.zeros((h, w), bool)
    for x in xs:
        for y in ys:
            cx, cy = int(x + per_x / 2), int(y + per_y / 2)
            centro[max(0, cy - 4):cy + 5, max(0, cx - 4):cx + 5] = True
    a, b = L[mask].mean(), L[centro & ~mask].mean()
    return float((max(a, b) + .05) / (min(a, b) + .05)), len(xs), len(ys)
def misura(path, noto=None):
    im = cv2.imread(path); h0, w0 = im.shape[:2]
    im = cv2.resize(im, (768, int(h0 * 768 / w0)), interpolation=cv2.INTER_AREA); h, w = im.shape[:2]
    m = int(.08 * w); mh = int(.08 * h); im = im[mh:h - mh, m:w - m]; h, w = im.shape[:2]
    rgb = cv2.cvtColor(im, cv2.COLOR_BGR2RGB); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    q = (rgb >> 4).reshape(-1, 3).astype(int); cod = q[:, 0] * 256 + q[:, 1] * 16 + q[:, 2]
    cnt = np.sort(np.bincount(cod, minlength=4096))[::-1]; ncol = int(np.searchsorted(np.cumsum(cnt), .9 * cnt.sum()) + 1)
    e = cv2.Canny(cv2.GaussianBlur(g, (3, 3), 0), 100, 200) > 0
    (px, rx), (py, ry) = periodo(g)
    r = {"finestra_px": [w, h], "saturazione": round(float(hsv[..., 1].mean() / 255), 3), "valore": round(float(hsv[..., 2].mean() / 255), 3),
         "contrasto_rms": round(float(g.std() / 255), 3), "colori_90pc": ncol, "densita_bordi": round(float(e.mean()), 4),
         "periodo_trovato_px": [px, py], "forza_autocorrelazione": [round(rx, 2), round(ry, 2)]}
    if noto:
        r["periodo_noto_px"] = float(noto)   # l'immagine è già a 768 px: la casella resta di 768/colonne
        per = r["periodo_noto_px"]
    else:
        per = (px + py) / 2
    cg, nx, ny = contrasto_griglia(rgb, per, per)
    r["griglia"] = {"periodo_usato_px": round(per, 1), "caselle_per_larghezza": round(w / per, 1), "contrasto_wcag_linee_centro": round(cg, 2)}
    cel = g[:h // 24 * 24, :w // 24 * 24].reshape(h // 24, 24, w // 24, 24).mean((1, 3)); t = threshold_otsu(cel)
    r["separazione_otsu"] = round(float((cel[cel >= t].mean() - cel[cel < t].mean()) / 255), 3)
    return r
if __name__ == "__main__":
    out = {}
    for a in sys.argv[1:]:
        nome, rest = a.split("=", 1); f, _, per = rest.partition(":"); out[nome] = misura(f, per or None)
    print(json.dumps(out, indent=1, ensure_ascii=False))
