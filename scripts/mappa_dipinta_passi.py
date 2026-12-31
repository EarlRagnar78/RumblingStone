#!/usr/bin/env python3
"""I passi sulla CPU della pipeline ibrida delle mappe dipinte (R-288, ADR-0186).

Sono gli script di `plans/esperimenti/pipeline-ibride-layout-mappe-2026-12-18/`
riportati come funzioni che prendono immagini (array) e parametri, senza leggere
file né argomenti di riga di comando, così si provano su una pittura sintetica
piccola. Chi li chiama con i file è `scripts/mappa_dipinta.py`, e chi li lancia
da utente è `python3 scripts/dm.py mappa-dipinta`.

Nessun passo è pittura del modello: sono post-elaborazioni sulla CPU, dichiarate
tali nell'ordine in cui si applicano:

1. `canny_da_pianta`: ritaglio della pianta e bordi Canny (ingresso del ControlNet);
2. `trasferisci_colore`: luminosità di una pittura, colore dell'altra;
3. `composita_muri`: le celle muro del contratto JSON prese dalla pittura del colore;
4. `post_contrasto`: CLAHE e nitidezza (modo «forte»);
5. `strati`: griglia marcata, contorno dei muri, coordinate, chiavi d'area, scala, bussola;
6. misure: `misura_mappa` e `confronta_intervalli` (contro gli AP), `gate_oggetti`,
   `muri_pavimento`.

Le immagini sono array OpenCV (BGR, uint8) dove non si dice altro. OpenCV, numpy,
Pillow e scikit-image non sono stdlib (ADR-0037): si importano dentro le
funzioni, e se mancano `LibreriaMancante` dice quale pacchetto installare.
"""
from __future__ import annotations

import base64
import importlib
import io
import re
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

LETTERE = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
AIUTO_CV = "pip install -r requirements-dev.txt (opencv-python-headless, numpy, Pillow, scikit-image)"


class LibreriaMancante(RuntimeError):
    """Una libreria facoltativa non c'è: il messaggio dice come averla."""


def libreria(nome: str, aiuto: str = AIUTO_CV) -> Any:
    try:
        return importlib.import_module(nome)
    except ImportError as e:
        raise LibreriaMancante(f"manca la libreria «{nome}»: {aiuto}") from e


def _cv() -> Any:
    return libreria("cv2")


def _np() -> Any:
    return libreria("numpy")


# ------------------------------------------------------------------ contratto

def _celle(e: dict) -> list[tuple[int, int]]:
    if "rect" in e:
        x, y, w, h = e["rect"]
        return [(x + i, y + j) for i in range(w) for j in range(h)]
    return [tuple(e["at"])]


def celle_muro(contratto: dict, terreno: str = "🏰") -> set[tuple[int, int]]:
    """Le celle (colonna, riga), da 0, delle regioni di quel terreno."""
    celle: set[tuple[int, int]] = set()
    for r in contratto.get("regions", []):
        if r["terrain"] == terreno:
            celle.update(_celle({"rect": r["rect"]}))
    return celle


def chiavi(contratto: dict) -> list[tuple[int, str, str, int, str]]:
    """Chiavi d'area dal contratto: [(numero, col_iniziale, col_finale, riga, testo)].

    Una chiave per gruppo di simboli uguali (i muri 🏰 esclusi), numerate nell'ordine di lettura
    (riga 01 in alto, poi colonna). Il testo viene da `simboli_locali` o dalla legenda universale.
    """
    import render_map_svg as R
    loc = contratto.get("simboli_locali", {})
    gruppi: dict[str, list] = {}
    for e in list(contratto.get("structures", [])) + list(contratto.get("units", [])):
        t = e.get("type") or e.get("token")
        if t == "🏰":
            continue
        gruppi.setdefault(t, []).extend(_celle(e))
    out = []
    for t, cel in sorted(gruppi.items(), key=lambda kv: min((c[1], c[0]) for c in kv[1])):
        cel = sorted(set(cel), key=lambda c: (c[1], c[0]))
        nome = loc.get(t) or (R.SYMBOLS.get(t) or {}).get("it") or t
        dove = ", ".join("%s%02d" % (LETTERE[c[0]], c[1] + 1) for c in cel[:4])
        dove += (" e altre %d" % (len(cel) - 4)) if len(cel) > 4 else ""
        c0, r0 = cel[0]
        out.append((LETTERE[c0], LETTERE[c0], r0 + 1, "%s %s" % (nome.split(" (")[0].split(" = ")[0], dove)))
    return [(i + 1, a, b, r, t) for i, (a, b, r, t) in enumerate(out)]


# ------------------------------------------------------------------ 1. ingresso

def canny_da_pianta(pianta: Any, ritaglio: tuple, dimensione: tuple, soglie: tuple, sfocatura: int,
                    rosa: tuple, base_rosa: tuple) -> tuple[Any, Any]:
    """Ritaglia la scacchiera dal render a pianta (PIL), la porta a `dimensione` e ne ricava il Canny.

    `rosa` = (riga0, riga1, col0, col1) della rosa dei venti a `base_rosa` (larghezza, altezza):
    è decorazione del render, non geometria, e si azzera nel Canny, scalata alla dimensione vera.
    Restituisce (ritaglio PIL RGB, Canny uint8 a un canale).
    """
    cv2, np = _cv(), _np()
    pil = libreria("PIL.Image")
    rit = pianta.convert("RGB").crop(tuple(ritaglio)).resize(tuple(dimensione), pil.LANCZOS)
    g = cv2.GaussianBlur(np.asarray(rit.convert("L")), (sfocatura, sfocatura), 0)
    e = cv2.Canny(g, soglie[0], soglie[1])
    k = dimensione[0] / base_rosa[0]
    r0, r1, c0, c1 = (round(v * k) for v in rosa)
    e[r0:r1, c0:c1] = 0
    return rit, e


def canny_incorporato(testo_kernel: str) -> Any:
    """Il Canny scritto nel kernel Kaggle (`CANNY = "<base64 di un PNG>"`), come array a un canale; None se non c'è."""
    m = re.search(r'^CANNY = "([A-Za-z0-9+/=]+)"', testo_kernel, re.M)
    if not m:
        return None
    np, pil = _np(), libreria("PIL.Image")
    a = np.asarray(pil.open(io.BytesIO(base64.b64decode(m.group(1)))))
    return a if a.ndim == 2 else a[..., 0]


# ------------------------------------------------------------------ 2-4. CPU

def trasferisci_colore(dettaglio: Any, colore: Any, modo: str = "locale", sigma: float = 6.0) -> Any:
    """Luminosità L di `dettaglio` (Lab), canali a e b di `colore`.

    locale: a e b di `colore` sfocati con `sigma` px (a 1024 px di larghezza): il colore segue la zona.
    globale: a e b di `dettaglio` portati a media e deviazione standard di `colore` (Reinhard).
    """
    cv2, np = _cv(), _np()
    if dettaglio.shape != colore.shape:
        raise ValueError(f"le due pitture hanno misure diverse: {dettaglio.shape} contro {colore.shape}")
    if modo not in ("locale", "globale"):
        raise ValueError(f"modo del colore sconosciuto: {modo!r} (locale | globale)")
    A = cv2.cvtColor(dettaglio, cv2.COLOR_BGR2LAB).astype(np.float32)
    B = cv2.cvtColor(colore, cv2.COLOR_BGR2LAB).astype(np.float32)
    for c in (1, 2):
        if modo == "globale":
            A[..., c] = (A[..., c] - A[..., c].mean()) / (A[..., c].std() + 1e-6) * B[..., c].std() + B[..., c].mean()
        else:
            A[..., c] = cv2.GaussianBlur(B[..., c], (0, 0), sigma)
    return cv2.cvtColor(np.clip(A, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)


def composita_muri(base: Any, muri: Any, contratto: dict, terreno: str = "🏰") -> Any:
    """Le regioni muro del contratto prese da `muri`, il resto da `base`; il confine sta sulle linee delle caselle."""
    if base.shape != muri.shape:
        raise ValueError(f"le due pitture hanno misure diverse: {base.shape} contro {muri.shape}")
    a = base.copy()
    C, R = contratto["map_size"]
    h, w = a.shape[:2]
    for r in contratto.get("regions", []):
        if r["terrain"] != terreno:
            continue
        x, y, rw, rh = r["rect"]
        x0, x1, y0, y1 = round(x * w / C), round((x + rw) * w / C), round(y * h / R), round((y + rh) * h / R)
        a[y0:y1, x0:x1] = muri[y0:y1, x0:x1]
    return a


def post_contrasto(im: Any, modo: str, par: dict) -> Any:
    """Post-elaborazione dichiarata, non pittura.

    forte: CLAHE su L di Lab (clip e griglia dai parametri), poi nitidezza (addWeighted con la sfocata).
    morbido: bilaterale prima, poi CLAHE più dolce, senza nitidezza (provato e non adottato).
    """
    cv2 = _cv()
    if modo not in ("forte", "morbido"):
        raise ValueError(f"modo del contrasto sconosciuto: {modo!r} (forte | morbido)")
    p = par[modo]
    if modo == "morbido":
        im = cv2.bilateralFilter(im, *p["bilaterale"])
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    l = cv2.createCLAHE(clipLimit=p["clahe_clip"], tileGridSize=tuple(p["clahe_griglia"])).apply(l)
    im = cv2.cvtColor(cv2.merge([l, a, b]), cv2.COLOR_LAB2BGR)
    if modo == "forte":
        u = p["unsharp"]
        im = cv2.addWeighted(im, u["peso"], cv2.GaussianBlur(im, (0, 0), u["sigma"]), u["peso_sfocata"], 0)
    return im


# ------------------------------------------------------------------ 5. strati

def _carattere(base: str, dimensione: int, grassetto: bool) -> Any:
    pil = libreria("PIL.ImageFont")
    try:
        return pil.truetype(base + ("-Bold" if grassetto else "") + ".ttf", dimensione)
    except OSError:   # niente DejaVu: il carattere di riserva di Pillow, che ha una misura
        return pil.load_default(dimensione)


def strati(im: Any, contratto: dict, par: dict, stile: str, chiavi_area: list, terreno: str = "🏰") -> Any:
    """Strati sopra la pittura (BGR), tutti presi dal contratto: griglia da 1,5 m, contorno dei muri,
    coordinate A-J e 01-13, chiavi d'area numerate, scala e bussola. La pittura sotto non si tocca.

    La mappa ha il nord in basso (`@north S`): la riga 01 sta in alto come nel render a pianta, e la bussola lo dice.
    Le larghezze dei tratti stanno in proporzione alla larghezza dell'immagine (768 px = 1).
    Restituisce un'immagine PIL RGB con margine per le coordinate e una fascia in basso.
    """
    if stile not in par["stili"]:
        raise ValueError(f"stile di griglia sconosciuto: {stile!r} ({' | '.join(par['stili'])})")
    cv2 = _cv()
    pil_i, pil_d = libreria("PIL.Image"), libreria("PIL.ImageDraw")
    C, RW = contratto["map_size"]
    muri = celle_muro(contratto, terreno)
    sfondo = pil_i.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert("RGBA")
    w, h = sfondo.size
    cw, ch = w / C, h / RW
    K = w / 768
    larg = lambda px: max(1, round(px * K))   # noqa: E731
    ov = pil_i.new("RGBA", sfondo.size, (0, 0, 0, 0))
    d = pil_d.Draw(ov)
    st = par["stili"][stile]

    def tratto(p):
        s = st["scuro"]
        d.line(p, fill=tuple(s[:4]), width=larg(s[4]))
        if st.get("chiaro"):
            c = st["chiaro"]
            d.line(p, fill=tuple(c[:4]), width=larg(c[4]))
    for c in range(C + 1):
        x = round(c * (w - 1) / C)
        tratto([(x, 0), (x, h)])
    for r in range(RW + 1):
        y = round(r * (h - 1) / RW)
        tratto([(0, y), (w, y)])
    co = par["contorno_muri"]
    for (c, r) in sorted(muri):
        x0, y0 = c * cw, r * ch
        for (dc, dr, seg) in ((0, -1, (x0, y0, x0 + cw, y0)), (0, 1, (x0, y0 + ch, x0 + cw, y0 + ch)),
                              (-1, 0, (x0, y0, x0, y0 + ch)), (1, 0, (x0 + cw, y0, x0 + cw, y0 + ch))):
            if (c + dc, r + dr) not in muri and 0 <= c + dc < C and 0 <= r + dr < RW:
                d.line(seg, fill=tuple(co[:4]), width=larg(co[4]))
    sfondo = pil_i.alpha_composite(sfondo, ov)

    M = par["margine_px"]
    B = 250 + 28 * max(0, (len(chiavi_area) + 1) // 2 - 3)
    T = pil_i.new("RGB", (w + 2 * M, h + M + B), (236, 224, 196))
    T.paste(sfondo.convert("RGB"), (M, M))
    d = pil_d.Draw(T)
    f = lambda s, g=True: _carattere(par["carattere"], s, g)   # noqa: E731
    inchiostro, carta = (30, 20, 10), (250, 244, 220)
    for c in range(C):
        d.text((M + c * cw + cw / 2, M / 2), LETTERE[c], font=f(26), fill=inchiostro, anchor="mm")
    for n in range(RW):
        d.text((M / 2, M + n * ch + ch / 2), "%02d" % (n + 1), font=f(20), fill=inchiostro, anchor="mm")
    for num, c0, _c1, riga, _t in chiavi_area:
        x = M + LETTERE.index(c0) * cw + 24
        y = M + (riga - 1) * ch + 24   # angolo in alto a sinistra: non copre l'oggetto
        d.ellipse([x - 21, y - 21, x + 21, y + 21], fill=carta, outline=(15, 8, 4), width=4)
        d.text((x, y), str(num), font=f(26), fill=(15, 8, 4), anchor="mm")
    y0 = M + h + 22
    d.rectangle([M, y0, M + 3 * cw, y0 + 14], outline=(15, 8, 4), fill=carta, width=3)   # scala: 3 quadretti = 4,5 m
    for i in (0, 2):
        d.rectangle([M + i * cw, y0, M + (i + 1) * cw, y0 + 14], fill=(15, 8, 4))
    d.text((M, y0 + 22), "1 quadretto = 1,5 m (5 ft)  ·  barra = 4,5 m", font=f(18, False), fill=inchiostro)
    bx, by = w + M - 70, y0 + 40   # bussola: nord in basso
    d.polygon([(bx, by + 38), (bx - 13, by), (bx + 13, by)], fill=(15, 8, 4))
    d.line([(bx, by - 38), (bx, by)], fill=(15, 8, 4), width=4)
    d.text((bx, by + 56), "N", font=f(24), fill=(15, 8, 4), anchor="mm")
    for i, (num, _a, _b, _r, t) in enumerate(chiavi_area):
        x = M + (i % 2) * (w // 2 + 10)
        y = y0 + 108 + (i // 2) * 28
        d.text((x, y), "%d  %s" % (num, t), font=f(17, False), fill=inchiostro)
    return T


# ------------------------------------------------------------------ 6. misure

#: Le sei metriche confrontate con gli AP, nell'ordine di RICERCA §17.
METRICHE = ("saturazione", "valore", "rms", "colori_90", "bordi", "otsu")


def misura_mappa(im: Any, par: dict) -> dict:
    """Misure oggettive di una mappa a colori, uguali per gli AP e per la nostra (`misura_mappa_ap.py`).

    Larghezza ridotta a `ap_larghezza_px`, finestra interna (`ap_finestra_interna` della larghezza e dell'altezza:
    esclude bordo e cornice); saturazione e valore medi (HSV), contrasto RMS della luminanza, colori (4 bit per canale)
    che coprono il 90 % dei pixel, densità dei bordi (Canny 100/200 sulla finestra sfocata), separazione muro/pavimento
    come distanza di luminanza fra le due classi di Otsu sulle medie a celle di 24 px.
    La misura della griglia (periodo, contrasto WCAG) resta in `misura_mappa_ap.py`: sottostima le griglie a doppio tratto.
    """
    cv2, np = _cv(), _np()
    otsu = libreria("skimage.filters").threshold_otsu
    h0, w0 = im.shape[:2]
    lw = par["ap_larghezza_px"]
    im = cv2.resize(im, (lw, int(h0 * lw / w0)), interpolation=cv2.INTER_AREA)
    h, w = im.shape[:2]
    taglio = (1 - par["ap_finestra_interna"]) / 2
    m, mh = int(taglio * w), int(taglio * h)
    im = im[mh:h - mh, m:w - m]
    rgb = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    q = (rgb >> 4).reshape(-1, 3).astype(int)
    cod = q[:, 0] * 256 + q[:, 1] * 16 + q[:, 2]
    cnt = np.sort(np.bincount(cod, minlength=4096))[::-1]
    ncol = int(np.searchsorted(np.cumsum(cnt), .9 * cnt.sum()) + 1)
    e = cv2.Canny(cv2.GaussianBlur(g, (3, 3), 0), 100, 200) > 0
    hh, ww = g.shape
    cel = g[:hh // 24 * 24, :ww // 24 * 24].reshape(hh // 24, 24, ww // 24, 24).mean((1, 3))
    t = otsu(cel)
    return {"saturazione": round(float(hsv[..., 1].mean() / 255), 3), "valore": round(float(hsv[..., 2].mean() / 255), 3),
            "rms": round(float(g.std() / 255), 3), "colori_90": ncol, "bordi": round(float(e.mean()), 4),
            "otsu": round(float((cel[cel >= t].mean() - cel[cel < t].mean()) / 255), 3)}


def confronta_intervalli(misure: dict, riferimento: dict) -> dict:
    """Per ognuna delle sei metriche: l'intervallo [min, max] dei riferimenti AP e se la nostra ci sta dentro (estremi inclusi)."""
    out = {}
    for k in METRICHE:
        valori = [r[k] for r in riferimento.values()]
        lo, hi = min(valori), max(valori)
        out[k] = {"valore": misure[k], "intervallo": [lo, hi], "dentro": lo <= misure[k] <= hi}
    return out


def _salienza(im: Any, C: int, R: int, par: dict) -> dict:
    cv2, np = _cv(), _np()
    L, mg = par["lato_cella_px"], par["margine_cella_px"]
    im = cv2.resize(im, (C * L, R * L), interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    ed = cv2.Canny(g, 80, 160) > 0
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(float)
    gf = g.astype(float)
    loc = np.sqrt(np.maximum(cv2.GaussianBlur(gf ** 2, (0, 0), 3) - cv2.GaussianBlur(gf, (0, 0), 3) ** 2, 0))
    s, col = {}, {}
    for y in range(R):
        for x in range(C):
            sl = (slice(y * L + mg, y * L + L - mg), slice(x * L + mg, x * L + L - mg))
            s[(x, y)] = (ed[sl].mean(), loc[sl].mean())
            col[(x, y)] = np.median(lab[sl].reshape(-1, 3), 0)
    med = np.median(np.array(list(col.values())), 0)
    e = np.array([v[0] for v in s.values()])
    lc = np.array([v[1] for v in s.values()])
    dc = np.array([np.linalg.norm(col[k] - med) for k in s])
    z = lambda a: (a - a.mean()) / (a.std() + 1e-9)   # noqa: E731
    return dict(zip(s.keys(), z(e) + z(lc) + z(dc)))


def _auc(pos: list, neg: list) -> float:
    np = _np()
    p, n = np.array(pos), np.array(neg)
    return float(((p[:, None] > n[None, :]).sum() + 0.5 * (p[:, None] == n[None, :]).sum()) / (len(p) * len(n)))


def celle_oggetto(contratto: dict, terreno: str = "🏰") -> tuple[set, set]:
    """(celle oggetto, celle muro): oggetti = structures (porte 🚪 escluse) e units, fuori dai muri."""
    muri = celle_muro(contratto, terreno)
    og: set = set()
    for s in contratto.get("structures", []):
        if s["type"] != "🚪":
            og.update(_celle(s))
    for u in contratto.get("units", []):
        og.update(_celle(u))
    return {c for c in og if c not in muri}, muri


def gate_oggetti(im: Any, contratto: dict, par: dict, controllo: bool = False, terreno: str = "🏰") -> dict:
    """Gate sulla posizione degli oggetti (ADR-0186): gli oggetti del contratto stanno nelle caselle giuste?

    `im` è la sola scacchiera, senza margini. Per ogni casella un punteggio di salienza (bordi, deviazione
    standard locale, distanza di colore dalla mediana) nella parte centrale; le caselle degli oggetti devono
    avere un punteggio più alto delle libere: AUC e richiamo sulle prime k caselle (k = numero di oggetti).
    Soglie scritte prima di misurare. Con `controllo` gli stessi oggetti si spostano di alcune colonne e righe
    (posto sbagliato): il gate DEVE bocciare, altrimenti non misura la posizione.
    Limite: dice che nella casella c'è qualcosa di saliente, non che sia l'oggetto giusto.
    """
    C, R = contratto["map_size"]
    og, muri = celle_oggetto(contratto, terreno)
    if controllo:
        dx, dy = par["controllo_spostamento_celle"]
        og = {((x + dx) % C, (y + dy) % R) for x, y in og} - muri
    sc = _salienza(im, C, R, par)
    libere = [k for k in sc if k not in og and k not in muri]
    a = _auc([sc[k] for k in og], [sc[k] for k in libere])
    top = set(sorted((k for k in sc if k not in muri), key=lambda k: -sc[k])[:len(og)])
    rich = len(top & og) / len(og)
    return {"celle_oggetto": len(og), "celle_muro": len(muri), "celle_libere": C * R - len(og) - len(muri),
            "auc": round(a, 3), "richiamo": round(rich, 2),
            "passa": a >= par["soglia_auc"] and rich >= par["soglia_richiamo"], "controllo": controllo}


def muri_pavimento(im: Any, contratto: dict, terreno: str, margine: float) -> dict:
    """Quanto si distinguono muri e pavimento, con la maschera esatta dal contratto (non da Otsu).

    Luminosità media, densità di bordi Canny e grana (deviazione standard locale) nei due insiemi di celle,
    nella parte centrale di ogni casella (`margine` relativo per lato) per non misurare griglia e contorno.
    """
    cv2, np = _cv(), _np()
    C, R = contratto["map_size"]
    muri = celle_muro(contratto, terreno)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(float) / 255
    ed = cv2.Canny((g * 255).astype("uint8"), 80, 160) > 0
    loc = cv2.GaussianBlur(g * g, (0, 0), 3) - cv2.GaussianBlur(g, (0, 0), 3) ** 2
    h, w = g.shape
    cw, ch = w / C, h / R
    gruppi: dict[str, list] = {"m": [], "p": []}
    for r in range(R):
        for c in range(C):
            x0, x1 = int(c * cw + cw * margine), int((c + 1) * cw - cw * margine)
            y0, y1 = int(r * ch + ch * margine), int((r + 1) * ch - ch * margine)
            gruppi["m" if (c, r) in muri else "p"].append((slice(y0, y1), slice(x0, x1)))

    def st(sl):
        v = np.concatenate([g[s].ravel() for s in sl])
        return (float(v.mean()), float(np.mean([ed[s].mean() for s in sl])),
                float(np.mean([np.sqrt(np.maximum(loc[s], 0)).mean() for s in sl])))
    (lm, em, sm), (lp, ep, sp) = st(gruppi["m"]), st(gruppi["p"])
    return {"celle_muro": len(gruppi["m"]), "celle_pavimento": len(gruppi["p"]),
            "luminosita_muro": round(lm, 3), "luminosita_pavimento": round(lp, 3), "delta_luminosita": round(abs(lp - lm), 3),
            "bordi_muro": round(em, 3), "bordi_pavimento": round(ep, 3), "delta_bordi": round(abs(ep - em), 3),
            "grana_muro": round(sm, 3), "grana_pavimento": round(sp, 3), "delta_grana": round(abs(sp - sm), 3)}
