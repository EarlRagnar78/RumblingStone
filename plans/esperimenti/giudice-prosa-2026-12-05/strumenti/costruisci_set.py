"""Ricostruisce il set di verità del giudice dalle due fonti del repo (nessun testo di terzi in questa cartella).

Fonti:
  qualita  plans/esperimenti/qualita-misurabile-2026-10-22/pipeline/VOTI.json   (coppie votate alla cieca, pari esclusi;
           x è sempre il testo scelto dal DM)
  ritmo    plans/esperimenti/prosa-cieco/ritmo-2026-11-19/ SCHEDA-A.md + CHIAVE-A.json + VOTI-A.txt (pari «=» esclusi;
           x è il testo A della scheda)

Uso:
  python3 costruisci_set.py [--out set.json] [--controlla RIFERIMENTO.json]
--controlla confronta con un set già prodotto: stesso sha256 oppure stessa lista di coppie (id, x, y, umano).
Esce 1 se differiscono.
"""
import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

RADICE = Path(__file__).resolve().parents[4]
VOTI_QUALITA = RADICE / "plans/esperimenti/qualita-misurabile-2026-10-22/pipeline/VOTI.json"
DIR_RITMO = RADICE / "plans/esperimenti/prosa-cieco/ritmo-2026-11-19"


def _pulisci(t):
    return "\n".join(l[2:] if l.startswith("> ") else l.lstrip(">") for l in t.strip().splitlines()).strip()


def costruisci(radice=RADICE):
    voti_q = radice / VOTI_QUALITA.relative_to(RADICE)
    dir_r = radice / DIR_RITMO.relative_to(RADICE)
    out = []
    for c in json.load(open(voti_q))["coppie"]:
        if c["pari"]:
            continue
        out.append({"id": c["id"], "fonte": c["fonte"], "x": c["vincente"], "y": c["perdente"], "umano": "x",
                    "sottoinsieme": "qualita"})
    scheda = (dir_r / "SCHEDA-A.md").read_text()
    chiave = {c["n"]: c for c in json.load(open(dir_r / "CHIAVE-A.json"))["coppie"]}
    voti = dict(l.split()[:2] for l in open(dir_r / "VOTI-A.txt") if l.strip())
    parti = re.split(r"^## Coppia (\d+)\s*$", scheda, flags=re.M)
    for i in range(1, len(parti), 2):
        n, corpo = int(parti[i]), parti[i + 1]
        a = re.search(r"\*\*A\*\*\s*\n(.*?)\n\s*\*\*B\*\*", corpo, re.S).group(1)
        b = re.search(r"\*\*B\*\*\s*\n(.*)", corpo, re.S).group(1)
        v = voti[str(n)]
        if v == "=":
            continue
        out.append({"id": f"ritmo-{n}", "fonte": "ritmo-2026-11-19", "x": _pulisci(a), "y": _pulisci(b),
                    "umano": "x" if v == "A" else "y", "sottoinsieme": "ritmo",
                    "controllo": chiave[n]["controllo"]})
    return out


def serializza(coppie):
    return json.dumps(coppie, ensure_ascii=False, indent=1)


def sha(testo):
    return hashlib.sha256(testo.encode()).hexdigest()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="set.json")
    ap.add_argument("--controlla", help="set di riferimento da confrontare")
    a = ap.parse_args()
    coppie = costruisci()
    testo = serializza(coppie)
    Path(a.out).write_text(testo)
    print(len(coppie), dict(Counter(c["sottoinsieme"] for c in coppie)), "sha256", sha(testo))
    if a.controlla:
        rif = Path(a.controlla).read_text()
        if sha(rif) == sha(testo):
            print("identico al riferimento (stesso sha256)")
        else:
            chiavi = lambda lst: [(c["id"], c["x"], c["y"], c["umano"]) for c in lst]
            if chiavi(json.loads(rif)) == chiavi(coppie):
                print("stessa lista di coppie, byte diversi (formattazione)")
            else:
                print("DIVERSO dal riferimento", file=sys.stderr)
                sys.exit(1)
