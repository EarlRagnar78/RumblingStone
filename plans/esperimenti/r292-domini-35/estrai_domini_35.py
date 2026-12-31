#!/usr/bin/env python3
"""R-292 lotto 16: i 22 domini dell'SRD 3.5 come nomi e numeri.

Uso: estrai_domini_35.py SRD35_DIR [--scrivi] [--check]
  SRD35_DIR  la cache di olimot/srd-v3.5-md (spells/spell-list-i.md, sezione «Cleric Domains»)
Per ogni dominio: il nome e i nove incantesimi per livello. Il potere concesso non si copia
(ADR-0126: solo nomi e numeri); il file dice solo se il potere esiste. Senza --scrivi stampa i
conti; con --check esce 1 se il toml su disco non è quello che l'estrattore produce.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRD = "olimot/srd-v3.5-md@c7f30a0c"
OUT = ROOT / "sistemi" / "dnd35" / "dati" / "domini.toml"
ATTESI = 22


def _norm(s: str) -> str:
    s = html.unescape(re.sub(r"<[^>]+>", "", s)).replace("\u2019", "'")
    return re.sub(r"\s+", " ", s).strip().lower()


def leggi(srd: Path) -> list[dict]:
    t = (srd / "spells" / "spell-list-i.md").read_text(encoding="utf-8")
    t = t.split("\n## Cleric Domains", 1)[1]
    t = re.split(r"\n## ", t, maxsplit=1)[0]
    dom = []
    for blocco in re.split(r"^### ", t, flags=re.M)[1:]:
        nome = blocco.split("\n", 1)[0].strip()
        if not nome.endswith(" Domain"):
            continue
        incant = {}
        for lv, riga in re.findall(r"<tr><td>(\d)</td><td>(.*?)</td></tr>", blocco):
            n = re.match(r"\s*<strong>(.*?)</strong>", riga).group(1)
            incant[int(lv)] = re.sub(r"[:*]", "", _norm(n)).strip()
        dom.append({"nome": nome[:-len(" Domain")], "incantesimi": incant})
    return dom


def riscontro(dom: list[dict]) -> list[str]:
    err = []
    if len(dom) != ATTESI:
        err.append(f"domini: {len(dom)} trovati, {ATTESI} attesi")
    for d in dom:
        if sorted(d["incantesimi"]) != list(range(1, 10)) or not all(d["incantesimi"].values()):
            err.append(f"{d['nome']}: incantesimi per livello non da 1 a 9")
    return err


def testo(dom: list[dict]) -> str:
    r = ["# sistemi/dnd35/dati/domini.toml — generato da plans/esperimenti/r292-domini-35/estrai_domini_35.py",
         f"# da SRD 3.5, {SRD} (Open Game Content, OGL 1.0a). Non si corregge a mano.",
         "# Solo nomi e numeri: il nome del dominio e gli incantesimi per livello; nessuna descrizione (R-292, lotto 16).", ""]
    for d in sorted(dom, key=lambda x: x["nome"]):
        r += ["[[domini]]", f'nome = "{d["nome"]}"', 'tipo = "dominio"', 'libro = "srd"', "", "[domini.incantesimi]"]
        r += [f'{l} = "{n}"' for l, n in sorted(d["incantesimi"].items())] + [""]
    return "\n".join(r)


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1].startswith("--"):
        print(__doc__); return 2
    dom = leggi(Path(sys.argv[1]))
    err = riscontro(dom)
    if err:
        print("\n".join(err), file=sys.stderr); return 1
    t = testo(dom)
    if "--scrivi" in sys.argv:
        OUT.write_text(t, encoding="utf-8"); print(f"scritto {OUT.relative_to(ROOT)}: {len(dom)} domini")
    elif "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != t:
            print("domini.toml non coincide con la cache", file=sys.stderr); return 1
        print("domini.toml coincide")
    else:
        print(len(dom), "domini")
    return 0


if __name__ == "__main__":
    sys.exit(main())
