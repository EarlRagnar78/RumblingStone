"""Gate sulla posizione degli oggetti (R-288, ADR-0186): gli oggetti del contratto JSON stanno nelle caselle giuste della pittura?
Uso: gate_oggetti.py [--controllo] CONTRATTO.json IMMAGINE.png [...]   (immagine = sola scacchiera, 10x13 caselle, senza margini)
Metodo: per ogni casella un punteggio di salienza = densità di bordi (Canny) + deviazione standard locale + distanza di colore dalla
mediana del pavimento, nel 70 % centrale (fuori da griglia e contorno). Le caselle degli oggetti del JSON (structures, esclusi muri e porte, e units)
devono avere un punteggio più alto delle caselle vuote: AUC e richiamo sulle prime k caselle, con k = numero di caselle oggetto.
Soglie scritte PRIMA di misurare: AUC >= 0,80 e richiamo >= 0,60. Un oggetto spostato di una casella conta come mancato.
Limite: misura che qualcosa sta nella casella, non che sia l'oggetto giusto (per quello c'è il confronto a vista)."""
import sys, json
import numpy as np, cv2
SOGLIA_AUC, SOGLIA_RICHIAMO = 0.80, 0.60
def celle_oggetto(d):
    C, R = d["map_size"]; muri = set(); og = set()
    def espandi(e):
        if "rect" in e:
            x, y, w, h = e["rect"]; return [(x + i, y + j) for i in range(w) for j in range(h)]
        return [tuple(e["at"])]
    for r in d.get("regions", []):
        if r["terrain"] == "🏰": muri.update(espandi({"rect": r["rect"]}))
    for s in d.get("structures", []):
        if s["type"] in ("🚪",): continue
        og.update(espandi(s))
    for u in d.get("units", []): og.update(espandi(u))
    return C, R, muri, {c for c in og if c not in muri}
def punteggi(path, C, R):
    im = cv2.imread(path); h, w = im.shape[:2]; im = cv2.resize(im, (C * 96, R * 96), interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); ed = cv2.Canny(g, 80, 160) > 0; lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(float)
    loc = np.sqrt(np.maximum(cv2.GaussianBlur(g.astype(float) ** 2, (0, 0), 3) - cv2.GaussianBlur(g.astype(float), (0, 0), 3) ** 2, 0))
    s = {}; col = {}
    for y in range(R):
        for x in range(C):
            sl = (slice(int(y * 96 + 14), int(y * 96 + 82)), slice(int(x * 96 + 14), int(x * 96 + 82)))
            s[(x, y)] = (ed[sl].mean(), loc[sl].mean()); col[(x, y)] = np.median(lab[sl].reshape(-1, 3), 0)
    med = np.median(np.array(list(col.values())), 0)
    e = np.array([v[0] for v in s.values()]); l = np.array([v[1] for v in s.values()]); dc = np.array([np.linalg.norm(col[k] - med) for k in s])
    z = lambda a: (a - a.mean()) / (a.std() + 1e-9)
    tot = z(e) + z(l) + z(dc)
    return dict(zip(s.keys(), tot))
def auc(pos, neg):
    p = np.array(pos); n = np.array(neg)
    return float(((p[:, None] > n[None, :]).sum() + 0.5 * (p[:, None] == n[None, :]).sum()) / (len(p) * len(n)))
if __name__ == "__main__":
    CONTROLLO = "--controllo" in sys.argv
    if CONTROLLO: sys.argv.remove("--controllo")
    d = json.load(open(sys.argv[1], encoding="utf-8")); C, R, muri, og = celle_oggetto(d); ok = True
    if CONTROLLO:   # controllo negativo: gli stessi oggetti spostati di 3 colonne e 4 righe (stessa forma, posto sbagliato): il gate DEVE bocciare
        og = {((x + 3) % C, (y + 4) % R) for x, y in og} - muri
    print("celle oggetto: %d, celle muro: %d, celle libere: %d" % (len(og), len(muri), C * R - len(og) - len(muri)))
    for f in sys.argv[2:]:
        sc = punteggi(f, C, R); libere = [k for k in sc if k not in og and k not in muri]
        a = auc([sc[k] for k in og], [sc[k] for k in libere])
        top = set(sorted((k for k in sc if k not in muri), key=lambda k: -sc[k])[:len(og)]); rich = len(top & og) / len(og)
        esito = ("PASSA" if not CONTROLLO else "CONTROLLO NON BOCCIA") if a >= SOGLIA_AUC and rich >= SOGLIA_RICHIAMO else ("NON PASSA" if not CONTROLLO else "bocciato, come deve"); ok &= esito in ("PASSA", "bocciato, come deve")
        print("%-40s AUC %.3f richiamo@k %.2f  %s" % (f.split("/")[-1], a, rich, esito))
    if "--controllo" in sys.argv: pass
    sys.exit(0 if ok else 1)
