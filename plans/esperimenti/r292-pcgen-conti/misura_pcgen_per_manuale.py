#!/usr/bin/env python3
"""misura_pcgen_per_manuale.py — quanti nomi per manuale ha PCGen e quanti ne ha il repo (R-292).

Il conto per nome del 3.5 oltre l'SRD non si poteva verificare dai siti raggiungibili
(lotto 11). I dati PCGen di BahamutDragon/pcgen hanno una cartella per manuale. Qui si
leggono in sola lettura e si contano i NOMI distinti di talenti e di classi per manuale,
e si confrontano con le voci del repo (`talenti_manuali.toml`, `classi_manuali.toml`,
campo `libro`). Nessun nome e nessun testo di PCGen entra nel repo: `misura.toml` tiene
solo i conti.

Uso
  RS_PCGEN_CACHE=/percorso/pcgen python3 misura_pcgen_per_manuale.py            # stampa
  RS_PCGEN_CACHE=... python3 misura_pcgen_per_manuale.py --scrivi               # misura.toml
  RS_PCGEN_CACHE=... python3 misura_pcgen_per_manuale.py --check                # confronta

Clone (sola lettura, solo i file .lst WotC 3.5):
  git clone --depth 1 --filter=blob:none --sparse https://github.com/BahamutDragon/pcgen
  git -C pcgen sparse-checkout set --no-cone '/data/35e/wizards_of_the_coast/**/*.lst'
Licenza: nel clone non c'è un file di licenza per i dati WotC; i dati restano di terzi e
qui si leggono soltanto per contare.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import tomllib
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
AQUI = Path(__file__).resolve().parent
DATI = ROOT / "sistemi" / "dnd35" / "dati"
BASE = Path("data/35e/wizards_of_the_coast")


def nome_libro(cartella: str) -> str:
    """`complete_mage` → `complete mage`, per il confronto senza maiuscole."""
    return cartella.split("/")[-1].replace("_", " ")


def conta_pcgen(clone: Path) -> dict[str, dict[str, int]]:
    """Per manuale: nomi distinti di talenti (`*_feats.lst`) e di classi (`CLASS:` in `*_classes.lst`)."""
    radice = clone / BASE
    ris: dict[str, dict[str, set[str]]] = defaultdict(lambda: {"talenti": set(), "classi": set()})
    for dp, _dn, fn in os.walk(radice):
        for f in fn:
            m = re.search(r"_(feats|classes)\.lst$", f)
            if not m:
                continue
            man = nome_libro(os.path.relpath(dp, radice))
            tipo = "talenti" if m.group(1) == "feats" else "classi"
            for riga in open(os.path.join(dp, f), encoding="utf-8", errors="replace"):
                if not riga.strip() or riga.startswith("#") or riga.startswith("SOURCE"):
                    continue
                n = riga.split("\t")[0].strip()
                if tipo == "classi":
                    if not n.startswith("CLASS:"):
                        continue
                    n = n[6:]
                if not n or any(x in n for x in (".MOD", ".COPY", ".FORGET")):
                    continue
                ris[man][tipo].add(n.lower())
    return {m: {t: len(v) for t, v in d.items()} for m, d in sorted(ris.items())}


ROMANI = {"ii": "2", "iii": "3", "iv": "4", "v": "5", "vi": "6"}


def chiave(nome: str) -> str:
    """Una sola chiave per le etichette dello stesso manuale: «Player's Handbook II» = «players_handbook_2»."""
    n = re.sub(r"^3\.5 ", "", nome.strip().lower()).replace("'", "").replace("\u2019", "")
    return " ".join(ROMANI.get(t, t) for t in re.split(r"[^a-z0-9]+", n) if t)


def conta_repo() -> dict[str, dict[str, int]]:
    """Per libro: voci di `talenti_manuali.toml` e `classi_manuali.toml` (nome del libro in minuscolo)."""
    ris: dict[str, dict[str, int]] = defaultdict(lambda: {"talenti": 0, "classi": 0})
    t = tomllib.loads((DATI / "talenti_manuali.toml").read_text(encoding="utf-8"))
    for v in t["talenti_manuali"].values():
        ris[chiave(v.get("libro", ""))]["talenti"] += 1
    c = tomllib.loads((DATI / "classi_manuali.toml").read_text(encoding="utf-8"))
    for v in c["classi_manuali"].values():
        ris[chiave(v.get("libro", ""))]["classi"] += 1
    return dict(ris)


def misura(clone: Path) -> dict:
    pc, rp = conta_pcgen(clone), conta_repo()
    righe = {}
    for man, d in pc.items():
        r = rp.get(chiave(man), {"talenti": 0, "classi": 0})
        righe[man] = {"pcgen_talenti": d["talenti"], "repo_talenti": r["talenti"],
                      "pcgen_classi": d["classi"], "repo_classi": r["classi"]}
    return {"manuali": righe}


def toml(m: dict, commit: str) -> str:
    out = ["# plans/esperimenti/r292-pcgen-conti/misura.toml — conti per manuale, solo numeri (R-292)",
           f"# Generato da misura_pcgen_per_manuale.py; PCGen: BahamutDragon/pcgen@{commit}, sola lettura.",
           "# `pcgen_*` = nomi distinti nei file .lst del manuale; `repo_*` = voci del repo con quel `libro`.", ""]
    for man, r in m["manuali"].items():
        out.append(f'["{man}"]')
        out += [f"{k} = {v}" for k, v in r.items()] + [""]
    return "\n".join(out)


def main() -> int:
    d = os.environ.get("RS_PCGEN_CACHE")
    if not d or not (Path(d) / BASE).is_dir():
        print("RS_PCGEN_CACHE non punta a un clone PCGen con data/35e/wizards_of_the_coast", file=sys.stderr)
        return 2
    clone = Path(d)
    commit = subprocess.run(["git", "-C", str(clone), "rev-parse", "--short=7", "HEAD"],
                            capture_output=True, text=True).stdout.strip() or "?"
    m = misura(clone)
    testo = toml(m, commit)
    f = AQUI / "misura.toml"
    if "--scrivi" in sys.argv:
        f.write_text(testo, encoding="utf-8")
        print(f"scritto {f.relative_to(ROOT)}")
    elif "--check" in sys.argv:
        if not f.exists() or f.read_text(encoding="utf-8") != testo:
            print("misura.toml non coincide con il clone", file=sys.stderr)
            return 1
        print("misura.toml coincide")
    else:
        print(testo)
    return 0


if __name__ == "__main__":
    sys.exit(main())
