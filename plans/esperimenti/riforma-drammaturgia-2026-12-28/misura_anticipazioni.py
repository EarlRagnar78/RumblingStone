#!/usr/bin/env python3
"""Prova: un box nomina un luogo o un personaggio che entra «In scena» più avanti?

Legge le righe «**In scena** — Dove: … — Chi: …» di un master e segnala i box e
le battute che nominano una voce comparsa per la prima volta in una scena dopo.
È un indicatore per chi rilegge: una meta che si vede da lì è lecita. Di norma
guarda solo i nomi di più parole («oceano di roccia»), perché quelli di una
parola sola («mura», «sala») danno quasi soltanto falsi allarmi; --tutte li conta.

Uso: python3 misura_anticipazioni.py [--tutte] MASTER.md [MASTER.md …]
"""
import re
import sys

SCENA = re.compile(r"^### SCENA (\d+)")
INSCENA = re.compile(r"^\*\*In scena\*\* — Dove: (.*?) — Chi: (.*)$")
ARTICOLO = re.compile(r"^(?:il|lo|la|i|gli|le|un|uno|una)\s+|^l'", re.I)


def voci(campo):
    for v in campo.split("·"):
        v = ARTICOLO.sub("", v.strip().rstrip(".")).strip()
        if v and v.lower() != "nessuno" and len(v) > 3:
            yield v.lower()


def blocchi(righe):
    """(riga, scena, testo) di ogni citazione che contiene testo in corsivo."""
    scena, buf, inizio = 0, [], 0
    for n, r in enumerate(righe + [""], 1):
        m = SCENA.match(r)
        if m:
            scena = int(m.group(1))
        if r.startswith(">") and r.strip() != ">":
            if not buf:
                inizio = n
            buf.append(r[1:].strip())
        elif buf:
            t = " ".join(buf)
            buf = []
            detto = re.sub(r"\*\*.*?\*\*", " ", t)
            corsivi = re.findall(r"\*([^*]+)\*", detto)
            if scena and corsivi and ("Read-aloud" in t or "«" in t):
                yield inizio, scena, " ".join(corsivi)


def misura(percorso, tutte=False):
    righe = open(percorso, encoding="utf-8").read().splitlines()
    prima, scena = {}, 0
    for r in righe:
        m = SCENA.match(r)
        if m:
            scena = int(m.group(1))
        m = INSCENA.match(r)
        if m:
            for v in [*voci(m.group(1)), *voci(m.group(2))]:
                if not tutte and " " not in v:
                    continue
                prima[v] = min(prima.get(v, 999), scena)
    tot, colpi = 0, []
    for n, s, t in blocchi(righe):
        tot += 1
        for v, q in prima.items():
            if q > s and re.search(rf"\b{re.escape(v)}\b", t, re.I):
                colpi.append((n, s, v, q))
    return tot, colpi


if __name__ == "__main__":
    tutte = "--tutte" in sys.argv
    for p in [a for a in sys.argv[1:] if a != "--tutte"]:
        tot, colpi = misura(p, tutte)
        print(f"{p}: {tot} testi letti, {len(colpi)} segnalazioni")
        for n, s, v, q in colpi:
            print(f"  riga {n}, scena {s}: «{v}» entra in scena alla {q}")
