"""Le misure di partenza sui criteri 1-6 e 9-11 di 07-SOGLIE.

    python3 misure.py 4000 squadre > misure.txt            (circa 10 minuti, 4 core)
    python3 misure.py 4000 sensibilita >> misure.txt       (circa 12 minuti)
    python3 misure.py 4000 sensibilita grimjaw_g3 >> ...   (riparte da quella riga)
"""
import collections
import sys
from multiprocessing import Pool

import sim

SEMI = (1372, 2024, 7)
SQUADRE = {"A": ("Borin", "Dara", "Harbek", "Nala"),
           "B": ("Yrsa", "Dara", "Harbek", "Ragnhild"),
           "C": ("Borin", "Dara", "Yrsa", "Ragnhild")}
OBIETTIVI = ("breccia", "comandanti", "cantitrici", "posizioni")
SENSIBILITA = [("ferocia", 1), ("ferocia", 3), ("trappole", 0), ("trappole", 6), ("morale", 0),
               ("morale", 2), ("macigni", "debole"), ("sorvolo", "uno"), ("p_drago", 0), ("p_drago", .5),
               ("paura_round", 0), ("paura_round", 4), ("breccia_cancello", "solo_se_ceduto"),
               ("dm_eroi", "duello"), ("dara_vicini", ()), ("dara_vicini", sim.SETTORI), ("riserva", ()),
               ("grimjaw_g3", False), ("re_a_terra", False), ("cure_singole", 0), ("cure_singole", 6),
               ("cure_massa", 3)]


def un_seme(a):
    politica, party, par, seme, n = a
    return [sim.Battaglia(politica, seed=seme * 100000 + 2 * i, party=party, **par).gioca() for i in range(n)]


def misura(pool, politica, party="A", n=4000, **par):
    blocchi = pool.map(un_seme, [(politica, SQUADRE[party], par, s, n) for s in SEMI])
    tutti = [x for b in blocchi for x in b]

    def q(f):
        v = 100 * sum(map(f, tutti)) / len(tutti)
        per_seme = [100 * sum(map(f, b)) / len(b) for b in blocchi]
        err = 1.96 * (v * (100 - v) / len(tutti)) ** .5
        return v, err, max(per_seme) - min(per_seme)

    def media(k):
        return sum(x[k] for x in tutti) / len(tutti)

    m = {"senza": q(lambda o: o["senza_brecce12"]), "nov11": q(lambda o: o["novita"] >= 11),
         "novita": media("novita"), "d20": media("d20"), "decisioni": media("decisioni"), "vivi": media("vivi"),
         "brec": [q(lambda o, g=g: o["brecce_g"][g] > 0) for g in range(3)],
         "pesa": [q(lambda o, g=g: o["brecce_g"][g] > 0 or o["persi_g"][g]) for g in range(3)],
         "fallito": {k: q(lambda o, k=k: o["obiettivi"][k] == 2) for k in OBIETTIVI},
         "non_pieno": {k: q(lambda o, k=k: o["obiettivi"][k] > 0) for k in OBIETTIVI},
         "un_fallito": q(lambda o: 2 in o["obiettivi"].values()),
         "grimjaw_fuori": q(lambda o: o["grimjaw"] != "atteso"),
         "gorthak_fuori": q(lambda o: o["gorthak"] != "atteso")}
    gesti, prot = {}, {}
    for h in SQUADRE[party]:
        c = collections.Counter()
        for o in tutti:
            c.update(o["gesti"][h])
        tot = sum(c.values()) or 1
        gesti[h] = {k: 100 * v / tot for k, v in c.most_common()}
        prot[h] = [q(lambda o, h=h, g=g: o["decisivo"][h][g])[0] for g in range(3)]
    m["gesti"], m["prot"] = gesti, prot
    return m


def f(t):
    return f"{t[0]:.1f}±{t[1]:.1f}"


def main(n, che="squadre", da=None):
    with Pool(3) as pool:
        righe = [(None, None)] + SENSIBILITA
        if da:
            righe = righe[[k for k, _ in righe].index(da):]
        if che == "sensibilita":
            sensibilita(pool, n, righe)
            return
        print(f"# {len(SEMI)} semi {SEMI}, {n} battaglie per seme; errore al 95%")
        for party in SQUADRE:
            for politica in ("bene", "caso", "niente", "semplice"):
                if politica == "semplice" and party != "A":
                    continue
                m = misura(pool, politica, party, n)
                print(f"\n== squadra {party} {SQUADRE[party]} | {politica}")
                print(f"senza brecce g1-2 {f(m['senza'])} (scarto fra semi {m['senza'][2]:.1f})")
                print(f"novità medie {m['novita']:.1f} su 14; battaglie con 11+ {f(m['nov11'])}")
                print("breccia g1/g2/g3 " + " / ".join(map(f, m["brec"])))
                print("danno che pesa (breccia o reparto perso) g1/g2/g3 " + " / ".join(map(f, m["pesa"])))
                print("fallito " + "; ".join(f"{k} {f(v)}" for k, v in m["fallito"].items()))
                print("non pieno " + "; ".join(f"{k} {f(v)}" for k, v in m["non_pieno"].items()))
                print(f"almeno un obiettivo fallito {f(m['un_fallito'])}")
                print(f"comandanti fuori: Gorthak {f(m['gorthak_fuori'])}, Grimjaw {f(m['grimjaw_fuori'])}")
                print(f"reparti vivi {m['vivi']:.2f}/8; d20 {m['d20']:.0f}; decisioni {m['decisioni']:.0f}")
                for h, g in m["gesti"].items():
                    print(f"  {h}: gesti " + ", ".join(f"{k} {v:.0f}%" for k, v in g.items())
                          + " | decisivo g1/g2/g3 " + "/".join(f"{v:.0f}" for v in m["prot"][h]))
                sys.stdout.flush()


def sensibilita(pool, n, righe):
    print("\n== sensibilità (squadra A, bene): senza brecce, almeno un fallito, reparti vivi")
    for k, v in righe:
        par = {} if k is None else {k: v}
        b = misura(pool, "bene", "A", n, **par)
        c = misura(pool, "caso", "A", n, **par)
        print(f"{k}={v}: senza {b['senza'][0]:.1f} (caso {c['senza'][0]:.1f}); fallito "
              f"{b['un_fallito'][0]:.1f}; vivi {b['vivi']:.2f}")
        sys.stdout.flush()


if __name__ == "__main__":
    a = sys.argv[1:]
    main(int(a[0]) if a else 4000, *a[1:])
