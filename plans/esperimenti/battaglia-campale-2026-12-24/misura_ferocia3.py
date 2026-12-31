"""Misura dell'orda terrificante (ferocia 3) con hobgoblin AU 13 e orchi AU 9 (25/12, ARC08-02 §5).

    python3 misura_ferocia3.py 4000 > misura_ferocia3.txt

Stessi semi di misure_urgenze.py, schema C2, politica delle urgenze «stato», squadra A
(Borin, Dara, Harbek, Nala), gioco «bene» e «caso». Stampa: senza brecce G1-2, breccia G3,
almeno un obiettivo fallito, per cento e errore al 95%.
"""
import sys
from multiprocessing import Pool

import urgenze as U

SEMI = (1372, 2024, 7)
PARTY = ("Borin", "Dara", "Harbek", "Nala")


def un_seme(a):
    gioco, seme, n = a
    out = []
    for i in range(n):
        b = U.Battaglia(gioco, seed=seme * 100000 + 2 * i, party=PARTY, scheda="C2",
                        politica_urg="stato", forza=1.0, costo=1.5, ferocia=3)
        out.append(b.gioca())
    return out


def q(t, f):
    v = 100 * sum(map(f, t)) / len(t)
    return v, 1.96 * (v * (100 - v) / len(t)) ** .5


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
    with Pool(3) as pool:
        for gioco in ("bene", "caso"):
            blocchi = pool.map(un_seme, [(gioco, s, n) for s in SEMI])
            t = [x for b in blocchi for x in b]
            senza = q(t, lambda o: o["senza_brecce12"])
            g3 = q(t, lambda o: o["brecce_g"][2] > 0)
            fall = q(t, lambda o: 2 in o["obiettivi"].values())
            print(f"ferocia 3 | {gioco} | N={len(t)} | senza brecce G1-2 {senza[0]:.1f} ±{senza[1]:.1f} "
                  f"| breccia G3 {g3[0]:.1f} ±{g3[1]:.1f} | un obiettivo fallito {fall[0]:.1f} ±{fall[1]:.1f}")
            sys.stdout.flush()
