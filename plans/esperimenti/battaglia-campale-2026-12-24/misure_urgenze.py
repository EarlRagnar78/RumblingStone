"""Misura il modello delle urgenze sui criteri 1-5, 9-11 di 07-SOGLIE e sulle urgenze.

    python3 misure_urgenze.py 4000 > misure_urgenze.txt        (3 semi x n battaglie per cella)
    python3 misure_urgenze.py 300 pilota                       (controllo rapido)

Celle: schema A, schema B, nessuna urgenza (riferimento), ciascuno con le quattro
politiche delle urgenze. Gioco «bene» su tutte; «caso» e «niente» solo con la
politica delle urgenze «bene» (per i criteri 5 e 10).
"""
import collections
import sys
from multiprocessing import Pool

import urgenze as U

SEMI = (1372, 2024, 7)
PARTY = ("Borin", "Dara", "Harbek", "Nala")
POLITICHE_URG = ("bene", "caso", "sempre-urgenze", "sempre-settore")


def un_seme(a):
    gioco, scheda, pu, seme, n, forza, costo = a
    out = []
    for i in range(n):
        b = U.Battaglia(gioco, seed=seme * 100000 + 2 * i, party=PARTY, scheda=scheda,
                        politica_urg=pu, forza=forza, costo=costo)
        out.append(b.gioca())
    return out


def misura(pool, gioco, scheda, pu, n, forza=1.0, costo=1.5):
    blocchi = pool.map(un_seme, [(gioco, scheda, pu, s, n, forza, costo) for s in SEMI])
    t = [x for b in blocchi for x in b]
    N = len(t)

    def q(f):
        v = 100 * sum(map(f, t)) / N
        return v, 1.96 * (v * (100 - v) / N) ** .5

    m = {"N": N,
         "nov_media": sum(x["novita"] for x in t) / N,
         "nov11": q(lambda o: o["novita"] >= 11),
         "senza": q(lambda o: o["senza_brecce12"]),
         "pesa": [q(lambda o, g=g: o["brecce_g"][g] > 0 or o["persi_g"][g]) for g in range(3)],
         "fallito": q(lambda o: 2 in o["obiettivi"].values()),
         "vivi": sum(x["vivi"] for x in t) / N}
    gesti = collections.Counter()
    decisivo = {h: [0, 0, 0] for h in PARTY}
    for o in t:
        for h in PARTY:
            c = collections.Counter(o["gesti"][h])
            tot = sum(c.values()) or 1
            gesti[h] = max(gesti[h], 100 * max(c.values(), default=0) / tot) if False else gesti[h]
            for g in range(3):
                decisivo[h][g] += bool(o["decisivo"][h][g])
    m["gesto_max"] = {}
    for h in PARTY:
        mx = 0.0
        tot_h = collections.Counter()
        for o in t:
            tot_h.update(o["gesti"][h])
        s = sum(tot_h.values()) or 1
        mx = max(tot_h.values(), default=0) / s * 100
        m["gesto_max"][h] = mx
    m["decisivo"] = {h: [100 * v / N for v in decisivo[h]] for h in PARTY}
    # urgenze
    tot_urg = sum(x["urgenze_tot"] for x in t)
    scop = collections.Counter()
    for o in t:
        scop.update(o["urgenze_scoperte"])
    m["urg_per_battaglia"] = tot_urg / N
    m["scoperte_per_battaglia"] = sum(len(o["urgenze_scoperte"]) for o in t) / N
    m["tutto_coperto"] = q(lambda o: len(o["urgenze_scoperte"]) == 0) if tot_urg else None
    m["lasciata"] = {k: 100 * v / max(1, sum(1 for o in t for _ in range(0)) or N) for k, v in scop.items()}
    m["lasciata"] = {k: 100 * v / N for k, v in scop.items()}
    m["inviati"] = sum(x["inviati"] for x in t) / N
    return m


def riga(nome, m):
    return (f"{nome}: nov media {m['nov_media']:.1f}, 11+ {m['nov11'][0]:.1f}% | "
            f"senza brecce G1-2 {m['senza'][0]:.1f}% | pesa G1/G2/G3 "
            + " / ".join(f"{p[0]:.1f}" for p in m["pesa"])
            + f" | fallito {m['fallito'][0]:.1f}% | vivi {m['vivi']:.2f} | "
            f"urg/battaglia {m['urg_per_battaglia']:.2f}, scoperte {m['scoperte_per_battaglia']:.2f}, "
            f"tutto coperto {m['tutto_coperto'][0] if m['tutto_coperto'] else '-'}%, inviati {m['inviati']:.1f}")


def main(n, modo=""):
    with Pool(3) as pool:
        print(f"# {len(SEMI)} semi {SEMI}, {n} battaglie per seme, errore 95%")
        print(riga("riferimento (nessuna urgenza), bene", misura(pool, "bene", "no", "sempre-settore", n)))
        for scheda in ("A", "B"):
            for pu in POLITICHE_URG:
                m = misura(pool, "bene", scheda, pu, n)
                print(f"\n== schema {scheda} | urgenze {pu} | gioco bene")
                print(riga("  ", m))
                print("  gesto max per eroe: " + ", ".join(f"{h} {v:.0f}%" for h, v in m["gesto_max"].items()))
                print("  decisivo g1/g2/g3: " + " | ".join(
                    f"{h} " + "/".join(f"{v:.0f}" for v in m["decisivo"][h]) for h in PARTY))
                print("  lasciata (% battaglie): " + ", ".join(f"{k} {v:.0f}" for k, v in sorted(m["lasciata"].items())))
                if pu == "bene":
                    c = misura(pool, "caso", scheda, pu, n)
                    v = misura(pool, "niente", scheda, pu, n)
                    print(f"  caso: senza {c['senza'][0]:.1f}, fallito {c['fallito'][0]:.1f}; "
                          f"niente: senza {v['senza'][0]:.1f}, vivi {v['vivi']:.2f}")
                sys.stdout.flush()


if __name__ == "__main__":
    a = sys.argv[1:]
    main(int(a[0]) if a else 4000)
