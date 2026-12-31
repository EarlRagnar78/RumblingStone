"""Accordo giudice-DM: percentuale, kappa di Cohen, Wilson 95%, coerenza fra ordini, bias di posizione."""
import json, math, random, sys
from collections import defaultdict
from sklearn.metrics import cohen_kappa_score


def wilson(k, n, z=1.96):
    if n == 0:
        return (0, 0)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return round(c - m, 3), round(c + m, 3)


def carica(path):
    r = defaultdict(lambda: defaultdict(list))
    for l in open(path):
        j = json.loads(l); r[j["id"]][j["ordine"]].append(j["px"])
    return r


def misura(path, setp="set.json", solo=None):
    s = {c["id"]: c for c in json.load(open(setp))}
    r = carica(path)
    ids = [i for i in r if (not solo or s[i]["sottoinsieme"] == solo) and "xy" in r[i] and "yx" in r[i]]
    giusti = 0; coerenti = 0; primaA = 0; tot_ord = 0; umano = []; giud = []; giusti_singolo = 0; pari = 0; atteso = 0.0
    rng = random.Random(7)
    for i in ids:
        xy = sum(r[i]["xy"]) / len(r[i]["xy"]); yx = sum(r[i]["yx"]) / len(r[i]["yx"])
        px = (xy + yx) / 2  # media dei due ordini (EQ-Bench, MT-Bench)
        vince_x = px > 0.5 if px != 0.5 else rng.random() < 0.5
        giusto = vince_x == (s[i]["umano"] == "x")
        giusti += giusto
        pari += px == 0.5
        atteso += 0.5 if px == 0.5 else float((px > 0.5) == (s[i]["umano"] == "x"))
        giusti_singolo += ((xy > 0.5) == (s[i]["umano"] == "x"))
        coerenti += (xy > 0.5) == (yx > 0.5)
        # in posizione A: ordine xy → x è A; in yx → y è A
        primaA += (xy > 0.5) + (yx <= 0.5); tot_ord += 2
        # kappa: etichetta su una presentazione a caso fissata (così il DM non ha sempre la stessa lettera)
        flip = random.Random(i).random() < 0.5
        u = "A" if (s[i]["umano"] == "x") != flip else "B"
        g = "A" if vince_x != flip else "B"
        umano.append(u); giud.append(g)
    n = len(ids)
    return {"n": n, "accordo": round(giusti / n, 3) if n else None, "wilson95": wilson(giusti, n),
            "pari": pari, "accordo_atteso": round(atteso / n, 3) if n else None,
            "accordo_un_ordine": round(giusti_singolo / n, 3) if n else None,
            "kappa": round(cohen_kappa_score(umano, giud), 3) if n else None,
            "coerenza_ordini": round(coerenti / n, 3) if n else None,
            "sceglie_A": round(primaA / tot_ord, 3) if tot_ord else None}


if __name__ == "__main__":
    for p in sys.argv[1:]:
        for solo in (None, "qualita", "ritmo"):
            print(p, solo or "tutte", json.dumps(misura(p, solo=solo)))
