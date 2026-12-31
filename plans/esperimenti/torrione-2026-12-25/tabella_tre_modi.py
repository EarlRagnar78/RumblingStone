"""Tre modi di giocare (bene, bene e uniti, male) sotto la soglia A (sergente a meta' o due guardie a terra).
Seme fisso, 20.000 partite per riga. Stampa silenzio, partenze pulite dopo il corno, almeno un morto,
e la media di morti per partita."""
import argparse
import random
import simula_torrione as s

ap = argparse.ArgumentParser()
ap.add_argument("--n", type=int, default=20000)
ap.add_argument("--soglia", default="A_guardie")
a = ap.parse_args()
for modo in ["bene", "uniti", "male"]:
    for pat in [True, False]:
        rng = random.Random(s.SEME)
        silenzio = pp = almeno = morti_tot = allarme = a_terra_tot = 0
        pf_tot = 0
        for _ in range(a.n):
            r = s.partita(rng, modo, s.gruppo_base(), patrol_viva=pat, silenzio=True, soglia=a.soglia)
            if r["corno"] is None:
                silenzio += 1
            elif r["escaped"] and not r["morti"] and not r["cadute"]:
                pp += 1
            if r["morti"]:
                almeno += 1
            morti_tot += len(r["morti"])
            pf_tot += r["pf_persi"]
            a_terra_tot += r["a_terra"]
            allarme += bool(r["allarme_fine"])
        print(f"{modo} | pattuglia {'viva' if pat else 'uccisa'} | silenzio {100*silenzio/a.n:.1f} | "
              f"partenza pulita dopo corno {100*pp/a.n:.1f} | almeno un morto {100*almeno/a.n:.1f} | "
              f"morti per partita {morti_tot/a.n:.3f} | pf persi per partita (4 PG) {pf_tot/a.n:.1f} | "
              f"PG a terra per partita {a_terra_tot/a.n:.2f} | allarme alla fine {100*allarme/a.n:.1f}")
