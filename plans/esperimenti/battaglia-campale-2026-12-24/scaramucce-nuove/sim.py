"""Prova a tavolino delle due scaramucce corte: A «La scala nella roccia», B «Il carro al guado».
Dadi, tabelle e numeri dei nani vengono da ../scaramuccia.py, che qui si importa e non si tocca.

    python3 sim.py            le percentuali scritte nei fogli
    python3 sim.py --facile   le due varianti piu' facili scritte nei fogli del DM
    python3 sim.py --taratura le varianti provate per scegliere i numeri

Tre modi di giocare: 'caso' tira a sorte ogni scelta; 'bene' segue la regola a parole
scritta in bene_a e bene_b, senza calcoli; 'ottimo' e' il tetto, la mossa migliore trovata
contando tutte le possibilita' (ignora ferite e reparti distrutti, che sono rari)."""
import random
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scaramuccia import B, CFG, NANI, bianco, rosso  # noqa: E402

MORALE = 1                                     # gia' sommato nei numeri del foglio del ponte
R = {k: v[0] + MORALE for k, v in NANI.items()}   # vet 11, bal 10
W = {k: v[1] + MORALE for k, v in NANI.items()}   # vet 22, bal 19
TENERE = dict(vet=6, bal=4)
EROE = dict(B, Dara=B["Dara"] + 2)             # il gatto e' gia' nel +22
UOMINI = CFG["pfu"]
TIPI = {t: (n, dif, 22 + au) for t, (au, dif, n) in CFG["tipi"].items()}   # briganti, difesa, assalto
GESTI = {1: ("Yrsa", "Nala"), 0: ("Harbek", "Dara")}
COPPIA = dict(Yrsa="vet", Harbek="vet", Dara="bal", Nala="bal")
ALTRO = dict(Yrsa="Harbek", Harbek="Yrsa", Dara="Nala", Nala="Dara")
A = dict(coda="BBM", stanco=6, gradini=4)     # chi sale, in ordine; il meno di chi resta davanti; il gradino della cima
G = dict(coda="MB", caselle=9)                # davanti ai Veterani i Mazzieri, davanti ai Balestrieri i Tagliaborse
# B = Tagliaborse, M = Mazzieri. Ordini: C Colpire, K Caricare, T Tenere, S Spingere.
D20 = range(1, 21)


# ---------- distribuzioni per il tetto ----------
def distr(valori):
    d = {}
    for v, p in valori:
        d[v] = d.get(v, 0) + p
    return tuple(d.items())


@lru_cache(None)
def drosso(m):
    return distr((rosso(x + m), 1 / 20) for x in D20)


@lru_cache(None)
def dbianco(m):
    """m = assalto - numero del bianco"""
    return distr((bianco(m - x), 1 / 20) for x in D20)


DAREA = distr([(n, .8 / 4) for n in (2, 3, 4, 5)] + [(n // 2, .2 / 4) for n in (2, 3, 4, 5)])


def opzioni(eroe, canto, area, cura, bersagli):
    out = [("com", None)] + [("comb", b) for b in bersagli]
    if eroe == "Nala" and not canto:
        out.append(("canto", None))
    if eroe == "Harbek":
        out += [("area", b) for b in bersagli] if area else []
        out += [("cura", "vet"), ("cura", "bal")] if cura else []
    return out


# ---------- A: la scala ----------
def tetto_a(cfg):
    coda = cfg["coda"]

    @lru_cache(None)
    def valore(r, i, n, pv, pb, su, prima, canto, area, cura):
        if i >= len(coda):
            return 1.0, None
        if r > 4:
            return 1.0, None
        _, dif, ass = TIPI[coda[i]]
        e1, e2 = GESTI[r % 2]
        meglio = (-1, None)
        for g1 in opzioni(e1, canto, area, cura, (0,)):
            for g2 in opzioni(e2, canto, area, cura, (0,)):
                c2 = canto or g2[0] == "canto"
                com = 2 if "com" in (g1[0], g2[0]) else 0
                b = c2 + com
                ar2 = area - (g1[0] == "area")
                stati = {(n, pv, pb, su): 1.0}
                for e, g in ((e1, g1), (e2, g2)):
                    if g[0] == "cura":
                        nuovi = {}
                        for (m, v, w, u), p in stati.items():
                            for d in (1, 2, 3, 4):
                                k = min(d, v if g[1] == "vet" else w)
                                s = (m, v - k, w, max(0, u - k)) if g[1] == "vet" else (m, v, w - k, max(0, u - k))
                                nuovi[s] = nuovi.get(s, 0) + p / 4
                        stati = nuovi
                    elif g[0] in ("comb", "area"):
                        stati = togli_a(stati, drosso(EROE[e] - dif) if g[0] == "comb" else DAREA)
                for dav in ("vet", "bal"):
                    die = "bal" if dav == "vet" else "vet"
                    st = cfg["stanco"] if prima == dav else 0
                    s1 = togli_a(stati, drosso(R[die] + b - dif))
                    for o in "CKT":
                        s2 = s1 if o == "T" else togli_a(s1, drosso(R[dav] + b - st + (2 if o == "K" else 0) - dif))
                        bn = W[dav] + b - st + {"C": 0, "K": -2, "T": TENERE[dav]}[o]
                        tot = 0
                        for (m, v, w, u), p in s2.items():
                            if m <= 0:
                                j = i + 1
                                tot += p * valore(r + 1, j, TIPI[coda[j]][0] if j < len(coda) else 0, v, w, u, dav, c2, ar2,
                                                  cura and g1[0] != "cura")[0]
                                continue
                            for k, q in dbianco(ass - bn):
                                v2, w2 = (v + k, w) if dav == "vet" else (v, w + k)
                                if u + k + 1 < cfg["gradini"]:
                                    tot += p * q * valore(r + 1, i, m, v2, w2, u + k + 1, dav, c2, ar2, cura and g1[0] != "cura")[0]
                        if tot > meglio[0] + 1e-12:
                            meglio = (tot, (g1, g2, dav, o))
        return meglio
    return valore


def togli_a(stati, d):
    out = {}
    for (n, v, w, u), p in stati.items():
        for k, q in d:
            s = (max(0, n - k), v, w, u)
            out[s] = out.get(s, 0) + p * q
    return out


def bene_a(s, cfg):
    """A parole: Nala canta, gli altri combattono; davanti ci va chi e' fresco. Si Colpisce se il
    cerchio puo' cadere in questo round (7 o meno), se no si Tiene. Harbek cura con due o piu' a
    terra nello stesso reparto, se no lancia un incantesimo."""
    e1, e2 = GESTI[s["r"] % 2]
    g1, g2 = ("comb", 0), ("comb", 0)
    if e2 == "Nala" and not s["canto"]:
        g2 = ("canto", None)
    if e1 == "Harbek":
        peggio = max(s["persi"], key=s["persi"].get)
        if s["cura"] and s["persi"][peggio] >= 2:
            g1 = ("cura", peggio)
        elif s["area"]:
            g1 = ("area", 0)
    dav = {"vet": "bal", "bal": "vet", None: "vet"}[s["prima"]]
    return g1, g2, dav, "C" if s["n"] <= 7 else "T"


def caso_a(s, cfg, rng):
    e1, e2 = GESTI[s["r"] % 2]
    a = (s["canto"], s["area"], s["cura"], (0,))
    return scegli(rng, opzioni(e1, *a)), scegli(rng, opzioni(e2, *a)), rng.choice(["vet", "bal"]), rng.choice("CKT")


def scegli(rng, op):
    """prima il gesto, poi il bersaglio: due bersagli non raddoppiano la probabilita'"""
    g = rng.choice(sorted({x[0] for x in op}))
    return rng.choice([x for x in op if x[0] == g])


def gioca_a(rng, cfg, modo, tetto=None, bene=bene_a):
    d = lambda n: rng.randint(1, n)
    s = dict(r=1, i=0, n=TIPI[cfg["coda"][0]][0], persi=dict(vet=0, bal=0), su=0, prima=None, canto=False, area=2, cura=True)
    fer, caduti = set(), 0
    for r in range(1, 5):
        s["r"] = r
        _, dif, ass = TIPI[cfg["coda"][s["i"]]]
        if modo == "ottimo":
            g1, g2, dav, o = tetto(r, s["i"], s["n"], s["persi"]["vet"], s["persi"]["bal"], s["su"], s["prima"], s["canto"], s["area"], s["cura"])[1]
        else:
            g1, g2, dav, o = caso_a(s, cfg, rng) if rng.random() >= modo else bene(s, cfg)
        com = 2 if "com" in (g1[0], g2[0]) else 0
        inizio = s["n"]
        for e, g in zip(GESTI[r % 2], (g1, g2)):
            if g[0] == "canto":
                s["canto"] = True
            elif g[0] == "comb":
                s["n"] -= min(s["n"], rosso(d(20) + EROE[e] - (2 if e in fer else 0) - dif))
            elif g[0] == "area":
                k = d(4) + 1
                s["area"] -= 1
                s["n"] -= min(s["n"], k // 2 if d(20) >= 17 else k)
            elif g[0] == "cura":
                s["cura"] = False
                k = min(d(4), s["persi"][g[1]])
                s["persi"][g[1]] -= k
                s["su"] = max(0, s["su"] - k)
        fer = set()
        b = com + s["canto"]
        for k in ("vet", "bal"):
            st = cfg["stanco"] if k == dav == s["prima"] else 0
            if k != dav or o != "T":
                s["n"] -= min(s["n"], rosso(d(20) + R[k] + b - st + (2 if k == dav and o == "K" else 0) - dif))
        st = cfg["stanco"] if dav == s["prima"] else 0
        caduti += inizio - s["n"]
        if s["n"] > 0:
            k = bianco(ass - (d(20) + W[dav] + b - st + {"C": 0, "K": -2, "T": TENERE[dav]}[o]))
            s["persi"][dav] += k
            s["su"] += k + 1
            if k == 3:
                fer = {ALTRO[e] for e in GESTI[r % 2] if COPPIA[e] == dav}
        if s["su"] >= cfg["gradini"]:
            return 0, r, sum(s["persi"].values()), caduti, 0
        s["prima"] = dav
        if s["n"] <= 0:
            s["i"] += 1
            if s["i"] >= len(cfg["coda"]):
                return 1, r, sum(s["persi"].values()), caduti, 0
            s["n"] = TIPI[cfg["coda"][s["i"]]][0]
    return 1, 4, sum(s["persi"].values()), caduti, 0


# ---------- B: il guado ----------
def togli_b(stati, d, bers):
    """bers = cerchio scelto; se e' gia' caduto si colpisce l'altro"""
    out = {}
    for (x, y), p in stati.items():
        primo = x if bers == 0 else y
        t = bers if primo > 0 else 1 - bers
        for k, q in d[t]:
            s = (max(0, x - k), y) if t == 0 else (x, max(0, y - k))
            out[s] = out.get(s, 0) + p * q
    return out


MOD_BIANCO = lambda k, o: {"C": 0, "S": 0, "K": -2, "T": TENERE[k]}[o]
PASSI = dict(C=1, K=1, T=1, S=2)                # caselle del carro, se il reparto non perde soldati


def tetto_b(cfg):
    """le ferite e i reparti distrutti non ci sono: sono rari e il tetto cambia poco"""
    @lru_cache(None)
    def gesti(tipi, x, y, r, g1, g2):
        dif = [TIPI[t][1] for t in tipi]
        st = {(x, y): 1.0}
        for e, g in zip(GESTI[r % 2], (g1, g2)):
            if g[0] == "comb":
                st = togli_b(st, [drosso(EROE[e] - q) for q in dif], g[1])
            elif g[0] == "area":
                st = togli_b(st, [DAREA, DAREA], g[1])
        return tuple(st.items())

    @lru_cache(None)
    def colpi(tipi, x, y, r, g1, g2, bonus, mv, mb):
        dif = [TIPI[t][1] for t in tipi]
        st = dict(gesti(tipi, x, y, r, g1, g2))
        for i, (k, m) in enumerate((("vet", mv), ("bal", mb))):
            if m is not None:
                st = togli_b(st, [drosso(R[k] + bonus + m - q) for q in dif], i)
        return tuple(st.items())

    @lru_cache(None)
    def valore(r, x, y, carro, canto, area):
        if carro >= cfg["caselle"]:
            return 1.0, None
        if r > 4 or carro + 4 * (5 - r) < cfg["caselle"]:
            return 0.0, None
        n, tipi = (x, y), tuple(cfg["coda"])
        vivi = tuple(i for i in (0, 1) if n[i] > 0)
        e1, e2 = GESTI[r % 2]
        meglio = (-1, None)
        for g1 in opzioni(e1, canto, area, False, vivi):
            for g2 in opzioni(e2, canto, area, False, vivi):
                c2 = canto or g2[0] == "canto"
                b = c2 + (2 if "com" in (g1[0], g2[0]) else 0)
                for ov in "CKTS":
                    for ob in "CKTS":
                        tot = 0
                        pv, pb = (dict(dbianco(TIPI[tipi[i]][2] - W[k] - b - MOD_BIANCO(k, o))).get(0, 0)
                                  for i, k, o in ((0, "vet", ov), (1, "bal", ob)))
                        for (p1, p2), p in colpi(tipi, n[0], n[1], r, g1, g2, b, dict(C=0, K=2).get(ov), dict(C=0, K=2).get(ob)):
                            a, c = pv if p1 > 0 else 1.0, pb if p2 > 0 else 1.0
                            for u, q in ((0, (1 - a) * (1 - c)), (PASSI[ov], a * (1 - c)), (PASSI[ob], c * (1 - a)), (PASSI[ov] + PASSI[ob], a * c)):
                                if q > 1e-12:
                                    tot += p * q * valore(r + 1, p1, p2, min(cfg["caselle"], carro + u), c2, area - (g1[0] == "area"))[0]
                        if tot > meglio[0] + 1e-12:
                            meglio = (tot, (g1, g2, ov, ob))
        return meglio
    return valore


def bene_b(s, cfg, reparti="SS"):
    """A parole: Nala canta, Harbek lancia un incantesimo, gli altri combattono, tutti contro il
    cerchio con meno briganti; all'ultimo round Dara comanda. I reparti spingono sempre."""
    e1, e2 = GESTI[s["r"] % 2]
    vivi = [i for i in (0, 1) if s["n"][i] > 0]
    t = min(vivi, key=lambda i: s["n"][i]) if vivi else 0
    g1 = ("area", t) if e1 == "Harbek" and s["area"] else ("comb", t)
    g2 = ("canto", None) if e2 == "Nala" and not s["canto"] else ("com", None) if s["r"] == 4 else ("comb", t)
    return g1, g2, dict(vet=reparti[0], bal=reparti[1])


def caso_b(s, rng):
    e1, e2 = GESTI[s["r"] % 2]
    vivi = tuple(i for i in (0, 1) if s["n"][i] > 0) or (0,)
    a = (s["canto"], s["area"], s["cura"], vivi)
    return scegli(rng, opzioni(e1, *a)), scegli(rng, opzioni(e2, *a)), dict(vet=rng.choice("CKTS"), bal=rng.choice("CKTS"))


def gioca_b(rng, cfg, modo, tetto=None, bene=bene_b):
    d = lambda n: rng.randint(1, n)
    tipi = cfg["coda"]
    s = dict(r=1, n=[TIPI[t][0] for t in tipi], carro=0, persi=dict(vet=0, bal=0), canto=False, area=2, cura=True)
    fer, caduti, tot, n = set(), 0, 0, s["n"]
    verso = lambda t: t if n[t] > 0 else 1 - t

    def togli(t, k):
        nonlocal caduti
        t = verso(t)
        k = min(n[t], k)
        n[t] -= k
        caduti += k

    for r in range(1, 5):
        s["r"] = r
        if modo == "ottimo":
            mossa = tetto(r, n[0], n[1], s["carro"], s["canto"], s["area"])[1]
            if mossa is None:            # il carro non puo' piu' arrivare in tempo
                return 0, r, tot, caduti, s["carro"]
        vive = [k for k in ("vet", "bal") if s["persi"][k] < UOMINI[k]]
        if modo == "ottimo":
            g1, g2, o = mossa[0], mossa[1], dict(vet=mossa[2], bal=mossa[3])
        else:
            g1, g2, o = caso_b(s, rng) if rng.random() >= modo else bene(s, cfg)
        com = 2 if "com" in (g1[0], g2[0]) else 0
        for e, g in zip(GESTI[r % 2], (g1, g2)):
            if g[0] == "canto":
                s["canto"] = True
            elif g[0] == "comb":
                togli(g[1], rosso(d(20) + EROE[e] - (2 if e in fer else 0) - TIPI[tipi[verso(g[1])]][1]))
            elif g[0] == "area":
                k = d(4) + 1
                s["area"] -= 1
                togli(g[1], k // 2 if d(20) >= 17 else k)
            elif g[0] == "cura":
                s["cura"] = False
                if g[1] in vive:
                    s["persi"][g[1]] = max(0, s["persi"][g[1]] - d(4))
        fer = set()
        b = com + s["canto"] - (1 if len(vive) < 2 else 0)
        for i, k in enumerate(("vet", "bal")):
            if k in vive and o[k] in "CK":
                togli(i, rosso(d(20) + R[k] + b + (2 if o[k] == "K" else 0) - TIPI[tipi[verso(i)]][1]))
        saldi = set(vive)
        for i, k in enumerate(("vet", "bal")):
            if n[i] > 0:
                chi = k if k in vive else vive[0]
                q = bianco(TIPI[tipi[i]][2] - (d(20) + W[chi] + b + MOD_BIANCO(chi, o[chi])))
                s["persi"][chi] = min(UOMINI[chi], s["persi"][chi] + q)
                if q:
                    saldi.discard(chi)
                if q == 3:
                    fer |= {ALTRO[e] for e in GESTI[r % 2] if COPPIA[e] == chi}
        tot = sum(s["persi"].values())
        s["carro"] += sum(PASSI[o[k]] for k in saldi)
        if s["carro"] >= cfg["caselle"]:
            return 1, r, tot, caduti, s["carro"]
        if all(s["persi"][k] >= UOMINI[k] for k in UOMINI):
            return 0, r, tot, caduti, s["carro"]
    return 0, 4, tot, caduti, s["carro"]


# ---------- altri modi di giocare, per vedere se la scelta conta ----------
def a_fissi(s, cfg):
    """sempre i Veterani davanti, anche stanchi"""
    g1, g2, _, o = bene_a(s, cfg)
    return g1, g2, "vet", o


def a_colpisce(s, cfg):
    """il riquadro «Non sapete che cosa scegliere?» del ponte: il reparto Colpisce sempre"""
    g1, g2, dav, _ = bene_a(s, cfg)
    return g1, g2, dav, "C"


def b_prima_colpisce(s, cfg):
    """al round 1 Colpiscono tutti e due, poi spingono"""
    return bene_b(s, cfg, "CC" if s["r"] == 1 else "SS")


def b_prudente(s, cfg):
    """Tengono finche' bastano due caselle a round, se no spingono"""
    return bene_b(s, cfg, "TT" if cfg["caselle"] - s["carro"] <= 2 * (5 - s["r"]) else "SS")


def b_mai_spinge(s, cfg):
    return bene_b(s, cfg, "CC")


def misura(gioca, cfg, modo, n=20000, **altro):
    rng = random.Random(1372)
    x = [gioca(rng, cfg, modo, **altro) for _ in range(n)]
    quando = {r: round(100 * sum(e[0] == 1 and e[1] == r for e in x) / n) for r in range(1, 5)}
    perse = {r: round(100 * sum(e[0] == 0 and e[1] == r for e in x) / n) for r in range(1, 5)}
    medie = [round(sum(e[i] for e in x) / n, 1) for i in (2, 3, 4)]
    return round(100 * sum(e[0] for e in x) / n), "vinte al round", quando, "perse al round", perse, "soldati persi, briganti caduti, caselle", medie


if __name__ == "__main__":
    P = (1, .7, .5, 0)
    if "--taratura" in sys.argv:
        for g in (3, 4, 5):
            for st in (4, 6, 8):
                cfg = dict(A, gradini=g, stanco=st)
                print("A gradini", g, "stanco", st, [misura(gioca_a, cfg, p, 6000)[0] for p in P], "Veterani fissi", misura(gioca_a, cfg, 1, bene=a_fissi)[0])
        for c in ("BB", "BM", "MB"):
            for k in (8, 9, 10):
                cfg = dict(G, coda=c, caselle=k)
                print("B cerchi", c, "caselle", k, [misura(gioca_b, cfg, p, 6000)[0] for p in P], "prima Colpiscono", misura(gioca_b, cfg, 1, bene=b_prima_colpisce)[0])
        sys.exit()
    if "--facile" in sys.argv:
        print("A, cima al quinto gradino", [misura(gioca_a, dict(A, gradini=5), p)[0] for p in P])
        print("B, 8 caselle", [misura(gioca_b, dict(G, caselle=8), p)[0] for p in P])
        sys.exit()
    print("quota di scelte prese bene", P)
    for nome, gioca, cfg in (("A", gioca_a, A), ("B", gioca_b, G)):
        for p in P:
            print(nome, p, misura(gioca, cfg, p))
    print("A, altri modi", {f.__name__: misura(gioca_a, A, 1, bene=f)[0] for f in (a_fissi, a_colpisce)})
    print("B, altri modi", {f.__name__: misura(gioca_b, G, 1, bene=f)[0] for f in (b_prima_colpisce, b_prudente, b_mai_spinge)})
    ta, tb = tetto_a(A), tetto_b(G)
    n = [TIPI[t][0] for t in A["coda"] + G["coda"]]
    print("A tetto", round(100 * ta(1, 0, n[0], 0, 0, 0, None, False, 2, True)[0]), "giocato", misura(gioca_a, A, "ottimo", 5000, tetto=ta)[0])
    print("B tetto", round(100 * tb(1, n[3], n[4], 0, False, 2)[0]), "giocato", misura(gioca_b, G, "ottimo", 5000, tetto=tb)[0])
