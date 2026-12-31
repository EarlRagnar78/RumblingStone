#!/usr/bin/env python3
"""R-292 lotto 17: i PNG tipo con livelli di classe del PRD PF1e come nomi e numeri.

Uso: estrai_png_livelli.py PRD_DIR [--scrivi] [--check]
  PRD_DIR  la cache di devonjones/PSRD-Data (book-*.db, tabella creature_details)
Sono le voci che `estrai_creature_base.py` scarta per scelta dichiarata: quelle con livelli di
classe o razza superiore (campi `level` e `super_race`). Per ognuna: taglia, tipo, profilo
(razza e classi come scritti dal libro), classi con livello quando il profilo si legge, punti
ferita, CA, attacco base, tiri salvezza, caratteristiche e grado di sfida. Nessuna descrizione
(ADR-0126). Senza --scrivi stampa i conti; con --check esce 1 se il toml non è quello prodotto.
"""
from __future__ import annotations

import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PRD = "devonjones/PSRD-Data@76ea4784"
OUT = ROOT / "sistemi" / "pf1e" / "dati" / "png_livelli.toml"
ATTESE = 655
CAR = (("strength", "for"), ("dexterity", "des"), ("constitution", "cos"),
       ("intelligence", "int"), ("wisdom", "sag"), ("charisma", "car"))


def _n(s: str | None):
    m = re.match(r"\s*([+-]?\d+)", s or "")
    return int(m.group(1)) if m else None


def classi(profilo: str) -> tuple[str, dict[str, int]]:
    """«human fighter 10/eldritch knight 3» → («human», {fighter: 10, eldritch knight: 3}); vuoto se non si legge.

    Nella prima parte l'ultima parola è la classe e il resto la razza; nelle altre la parte intera è la classe.
    """
    out, razza = {}, ""
    for i, parte in enumerate(profilo.lower().split("/")):
        # «bugbear ranger (trapper) 8»: l'archetipo tra parentesi non e' la classe e non deve far perdere i livelli
        m = re.fullmatch(r"([a-z][a-z' -]*?)(?:\s*\([^)]*\))?\s+(\d+)", parte.strip())
        if not m:
            return "", {}
        nome = m.group(1).strip()
        if i == 0:
            *r, nome = nome.split()
            razza = " ".join(r)
        out[nome] = int(m.group(2))
    return razza, out


def leggi(prd: Path) -> list[dict]:
    voci = []
    for f in sorted(prd.glob("book-*.db")):
        con = sqlite3.connect(f"file:{f}?mode=ro", uri=True)
        con.row_factory = sqlite3.Row
        for r in con.execute("select s.name as nome, d.* from creature_details d join sections s on s.section_id = d.section_id "
                             "where (d.level is not null and d.level != '') or (d.super_race is not null and d.super_race != '')"):
            profilo = (r["super_race"] or r["level"] or "").strip().lower()
            v: dict = {"nome": r["nome"].strip().lower(), "libro": f.stem[5:], "taglia": (r["size"] or "").strip(),
                       "profilo": profilo}
            if r["creature_type"]:
                v["tipo"] = r["creature_type"].strip().lower()
            razza, cl = classi(profilo)
            if cl:
                v["classi"] = cl
                if razza:
                    v["razza"] = razza
            hp = re.match(r"(\d+)", r["hp"] or "")
            if hp:
                v["pf"] = int(hp.group(1))
            ca = re.match(r"(\d+), touch (\d+), flat-footed (\d+)", r["ac"] or "")
            if ca:
                v["ca"], v["ca_contatto"], v["ca_impreparato"] = map(int, ca.groups())
            for col, k in (("base_attack", "bab"), ("fortitude", "tempra"), ("reflex", "riflessi"), ("will", "volonta")):
                n = _n(r[col])
                if n is not None:
                    v[k] = n
            car = {it: _n(r[col]) for col, it in CAR if _n(r[col]) is not None}
            if car:
                v["car"] = car
            gs = re.match(r"(\d+(?:/\d+)?)", r["cr"] or "")
            if gs:
                v["gs"] = gs.group(1)
            voci.append(v)
    return voci


def riscontro(voci: list[dict]) -> list[str]:
    err = []
    if len(voci) != ATTESE:
        err.append(f"voci: {len(voci)} trovate, {ATTESE} attese")
    for k in ("pf", "ca", "car", "gs", "bab"):
        manca = sum(1 for v in voci if k not in v)
        if manca > 80:
            err.append(f"{manca} voci senza «{k}»: più di 80")
    return err


def _val(x) -> str:
    if isinstance(x, dict):
        return "{ " + ", ".join(f"{k if re.fullmatch(r'[A-Za-z0-9_-]+', k) else _val(k)} = {_val(v)}" for k, v in x.items()) + " }"
    if isinstance(x, str):
        return '"' + x.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return str(x)


def testo(voci: list[dict]) -> str:
    cont = Counter(v["nome"] for v in voci)
    chiavi = []
    for v in sorted(voci, key=lambda x: (x["nome"], x["libro"])):
        chiavi.append((v["nome"] if cont[v["nome"]] == 1 else f'{v["nome"]} ({v["libro"]})', v))
    r = ["# sistemi/pf1e/dati/png_livelli.toml — i PNG tipo con livelli di classe del PRD PF1e (R-292, lotto 17)",
         "#",
         "# GENERATO da plans/esperimenti/r292-png-livelli/estrai_png_livelli.py sulla tabella creature_details di tutti i",
         f"# book-*.db di {PRD} (PRD PF1e, OGL 1.0a). Non si corregge a mano.",
         "# Le voci con livelli di classe o razza superiore, che creature_base.toml lascia fuori. `profilo` è razza e classi come",
         "# li scrive il libro; `classi` c'è solo dove il profilo si legge come «classe livello/classe livello».",
         "# Solo nomi e numeri (ADR-0126). La chiave ha il libro fra parentesi dove il nome si ripete.",
         f"# {len(voci)} voci.", "", "[png_livelli]"]
    for k, v in chiavi:
        campi = {x: y for x, y in v.items() if x != "nome"}
        r.append(f'"{k}" = {_val(campi)}')
    return "\n".join(r) + "\n"


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1].startswith("--"):
        print(__doc__); return 2
    voci = leggi(Path(sys.argv[1]))
    err = riscontro(voci)
    if err:
        print("\n".join(err), file=sys.stderr); return 1
    t = testo(voci)
    if "--scrivi" in sys.argv:
        OUT.write_text(t, encoding="utf-8"); print(f"scritto {OUT.relative_to(ROOT)}: {len(voci)} voci, {sum(1 for v in voci if 'classi' in v)} con classi")
    elif "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != t:
            print("png_livelli.toml non coincide con la cache", file=sys.stderr); return 1
        print("png_livelli.toml coincide")
    else:
        print(len(voci), "voci,", sum(1 for v in voci if "classi" in v), "con classi")
    return 0


if __name__ == "__main__":
    sys.exit(main())
