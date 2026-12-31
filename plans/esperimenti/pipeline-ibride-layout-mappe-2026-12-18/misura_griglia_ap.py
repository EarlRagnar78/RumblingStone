"""Colore, spessore e opacità della griglia in una mappa a colori (R-288), uguale per gli AP e per la nostra.
Per ogni direzione si prende, riga per riga, la mediana dei pixel (robusta agli oggetti), si toglie lo sfondo con una media mobile
larga tre periodi, si piega il profilo sul periodo che massimizza il contrasto e si legge la sezione media della linea:
profondità in luminanza, larghezza a metà altezza (FWHM), colore RGB della linea e del pavimento, opacità stimata
supponendo un inchiostro nero (alfa = 1 - L/F) o chiaro (alfa = (L-F)/(255-F)), secondo il segno della sezione.
Uso: misura_griglia_ap.py NOME=file.png:periodo_atteso_px[:dpi] ..."""
import sys, json, numpy as np, cv2
def sezione(ch, atteso):
    h, w = ch.shape
    P = np.median(ch[h // 6:5 * h // 6], axis=0).astype(float)
    k = int(3 * atteso) | 1; base = np.convolve(np.pad(P, k // 2, mode="edge"), np.ones(k) / k, mode="valid"); Q = P - base
    best = None
    for p in np.arange(atteso * .92, atteso * 1.08, .02):
        idx = (np.arange(len(Q)) % p) / p; b = np.minimum((idx * 24).astype(int), 23)
        m = np.array([Q[b == i].mean() for i in range(24)]); a = m.max() - m.min()
        if best is None or a > best[0]: best = (a, p, m, b)
    return best, Q, P
def misura(path, atteso, dpi=200):
    im = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)
    g = im.mean(axis=2)
    (a, p, m, b), Q, P = sezione(g, atteso)
    i0 = int(np.argmin(m)); segno = "scura"
    if abs(m.max()) > abs(m.min()): i0 = int(np.argmax(m)); segno = "chiara"
    prof = np.roll(m, 12 - i0); picco = prof[12]; meta = picco / 2
    larg = int((np.abs(prof) >= abs(meta)).sum()) * p / 24
    # colore: pixel entro 1/48 di periodo dal centro della linea contro pixel a mezzo periodo
    X = np.arange(im.shape[1]); idx = (X % p) / p; c0 = (np.arange(24)[i0] + .5) / 24
    d = np.abs(((idx - c0 + .5) % 1) - .5); riga = d < 1.2 / p; cella = d > .35
    L = np.median(im[im.shape[0] // 6:5 * im.shape[0] // 6][:, riga].reshape(-1, 3), axis=0); F = np.median(im[im.shape[0] // 6:5 * im.shape[0] // 6][:, cella].reshape(-1, 3), axis=0)
    lum = lambda c: float(0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2])
    alfa = 1 - lum(L) / max(lum(F), 1) if segno == "scura" else (lum(L) - lum(F)) / max(255 - lum(F), 1)
    return {"periodo_px": round(float(p), 2), "ampiezza_luminanza": round(float(a), 1), "segno": segno,
            "larghezza_px": round(float(larg), 2), "larghezza_mm": round(float(larg) / dpi * 25.4, 2),
            "larghezza_su_casella_pc": round(100 * float(larg) / p, 1), "colore_linea_rgb": [int(x) for x in L],
            "colore_pavimento_rgb": [int(x) for x in F], "opacita_stimata": round(float(alfa), 2)}
if __name__ == "__main__":
    r = {}
    for a in sys.argv[1:]:
        n, rest = a.split("=", 1); f, per, *dpi = rest.split(":"); r[n] = misura(f, float(per), float(dpi[0]) if dpi else 200)
    print(json.dumps(r, indent=1))
