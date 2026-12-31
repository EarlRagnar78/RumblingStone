#!/usr/bin/env python3
"""Giro 3: lunghezza contro anticipazioni. Misura i testi e, con --lettori DIR, scrive le schede cieche."""
import json
import random
import sys
import textwrap
from pathlib import Path

import misura_coppie as m

QUI = Path(__file__).resolve().parent


def testi() -> dict:
    righe = m.righe_master()
    dati = json.loads((QUI / "giro3-testi.json").read_text(encoding="utf-8"))
    for d in dati.values():
        d["versioni"] = {"oggi": m.prima(d["riga"], righe), **d["versioni"]}
    return dati


def main() -> int:
    dati = testi()
    print("| Box | Versione | Righe (75) | Parole | Frase più lunga | Sensi | Gulpease | P1 |\n|---|---|---|---|---|---|---|---|")
    for d in dati.values():
        for v, t in d["versioni"].items():
            x = m.misura(t)
            print(f"| {d['nome']} | {v} | {len(textwrap.wrap(t, 75))} | {x['parole']} | {x['max']} | {x['sensi']} | {x['gulpease']} | {x['p1']} |")
    if "--lettori" in sys.argv:
        fuori = Path(sys.argv[sys.argv.index("--lettori") + 1])
        chiave = {}
        for n in range(1, 6):
            rnd, parti = random.Random(100 + n), []
            for k, d in dati.items():
                ordine = list(d["versioni"])
                rnd.shuffle(ordine)
                chiave[f"{n}-{k}"] = dict(zip("ABCD", ordine))
                parti.append(f"## {d['nome']}\n" + "\n".join(f"\n**{s}.** {d['versioni'][v]}\n" for s, v in zip("ABCD", ordine)))
            (fuori / f"scheda-{n}.md").write_text("\n".join(parti), encoding="utf-8")
        (QUI / "giro3-chiave.json").write_text(json.dumps(chiave, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
