"""R-169: il conto della prova a verità nota, in locale.

Legge la chiave di `varianti_stampa.py --prova` (CHIAVE-PROVA.json) e le uscite
del giudice di `kaggle_giudice_vlm.py` (un jsonl per configurazione). Per ogni
configurazione dice in quante coppie il giudice preferisce la pagina NON
peggiorata, il limite basso di Wilson al 95%, le inversioni d'ordine (coppie in
cui il verdetto cambia scambiando A e B) e il conto per tipo di peggioramento.

    python3 misura_vlm.py CHIAVE-PROVA.json USCITE/ [--json esito.json]

La soglia del piano: almeno 16 coppie su 20 (RICERCA.md §4, punto 3).
"""
import argparse, json, math, statistics
from collections import defaultdict
from pathlib import Path


def wilson_basso(k, n, z=1.96):
    if n == 0:
        return 0.0
    p = k / n
    return (p + z * z / (2 * n) - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def conta(chiave, righe):
    per_coppia = defaultdict(lambda: defaultdict(list))
    for r in righe:
        per_coppia[r["id"]][r["ordine"]].append(r["p1"])
    giuste, invertite, per_prova = 0, 0, defaultdict(lambda: [0, 0])
    dettaglio = {}
    for cid, voce in sorted(chiave.items()):
        ordini = per_coppia.get(cid)
        if not ordini:
            continue
        p1 = statistics.mean(p for ps in ordini.values() for p in ps)
        scelta = 1 if p1 > 0.5 else 2 if p1 < 0.5 else 0
        buona = 1 if voce["peggiorata"] == 2 else 2
        ok = scelta == buona
        lati = {o: statistics.mean(ps) for o, ps in ordini.items()}
        inv = len(lati) == 2 and (lati["12"] - 0.5) * (lati["21"] - 0.5) < 0
        giuste += ok; invertite += inv
        per_prova[voce["prova"]][0] += ok; per_prova[voce["prova"]][1] += 1
        dettaglio[cid] = {"prova": voce["prova"], "p_buona": round(p1 if buona == 1 else 1 - p1, 3),
                          "giusta": ok, "inversione": inv}
    n = len(dettaglio)
    return {"coppie": n, "giuste": giuste, "wilson_basso": round(wilson_basso(giuste, n), 3),
            "inversioni": invertite, "quota_inversioni": round(invertite / n, 3) if n else None,
            "per_prova": {k: f"{v[0]}/{v[1]}" for k, v in sorted(per_prova.items())},
            "passa_16_su_20": n >= 20 and giuste / n >= 0.8, "dettaglio": dettaglio}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("chiave"); ap.add_argument("uscite"); ap.add_argument("--json")
    a = ap.parse_args()
    chiave = json.loads(Path(a.chiave).read_text(encoding="utf-8"))["coppie"]
    esito = {}
    for f in sorted(Path(a.uscite).glob("*.jsonl")):
        righe = [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
        e = esito[f.stem] = conta(chiave, righe)
        print(f"{f.stem:8} {e['giuste']}/{e['coppie']}  Wilson basso {e['wilson_basso']}  "
              f"inversioni {e['inversioni']}/{e['coppie']}  {e['per_prova']}  "
              f"{'PASSA' if e['passa_16_su_20'] else 'NON passa'} la soglia 16/20")
    if a.json:
        Path(a.json).write_text(json.dumps(esito, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
