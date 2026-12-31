#!/usr/bin/env python3
"""Scrive `sistemi/pf1e/dati/armi_nomi_it.toml`: i nomi italiani delle armi PF1e dei libri (R-233).

Uso: python3 -I estrai_nomi_armi_pf1e.py <cartella con le pagine salvate di Golarion Insider>            # scrive
     python3 -I estrai_nomi_armi_pf1e.py --check <cartella>                                              # 1 se non aggiornato

Le pagine «Armi» e «Armi da Fuoco» di Golarion Insider (wiki italiano di Pathfinder 1e) sono salvate a mano
da chi mantiene il repo: il sito non si legge in automatico (controllo anti-bot) e le pagine non entrano nel
repo. Dalla tabella si prende SOLO il nome italiano e la corrispondenza numerica con l'arma inglese di
`armi_manuali.toml`: nessun testo copiato. La tabella non ha il nome inglese né il rimando al PRD, quindi
l'abbinamento è per firma: costo, danno Piccola, danno Media, minaccia e moltiplicatore, gittata (in metri: piedi
× 0,3). Un nome entra solo se la firma ha UNA sola riga italiana e UNA sola arma inglese; le armi del Core, che il
3.5 ha già col nome italiano, si saltano. Il resto (firma ambigua o assente) resta senza nome italiano.
Deterministico: stesso ingresso, stessi byte.
"""
from __future__ import annotations

import re
import sys
import tomllib
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEST = ROOT / "sistemi" / "pf1e" / "dati" / "armi_nomi_it.toml"
PAGINE = ("Armi - Golarion Insider__Pathfinder Wiki.html", "Armi da Fuoco - Golarion Insider__Pathfinder Wiki.html")


def _righe(path: Path) -> list:
    s = path.read_text(encoding="utf-8", errors="ignore")
    out = []
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", s, re.S):
        c = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", x)).replace("\xa0", " ").strip()
             for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S)]
        if len(c) >= 8:
            out.append(c)
    return out


def _crit(t: str):
    m = re.match(r"(?:(\d+)-20/)?[x×](\d+)$", t.replace("–", "-").replace("—", "-"))
    return (int(m.group(1)) if m and m.group(1) else 20, int(m.group(2))) if m else None


def _firma_it(c: list) -> tuple:
    _, costo, dp, dm, cr, gi = c[:6]
    mo = re.match(r"([\d.,]+)\s*mo", costo)
    mo = float(mo.group(1).replace(".", "").replace(",", ".")) if mo else None
    g = re.match(r"([\d,]+)\s*m", gi)
    g = round(float(g.group(1).replace(",", ".")) / 0.3) if g else None
    return (mo, dp, dm, _crit(cr), g)


def _firma_en(a: dict) -> tuple:
    return (float(a["mo"]) if a.get("mo") is not None else None, a.get("dado_piccola"), a.get("dado"),
            (a["minaccia"], a["moltiplicatore"]) if "minaccia" in a else None, a.get("gittata"))


def testo(cartella: Path) -> str:
    righe = [c for p in PAGINE for c in _righe(cartella / p)]
    manuali = tomllib.loads((ROOT / "sistemi" / "pf1e" / "dati" / "armi_manuali.toml").read_text(encoding="utf-8"))["armi_manuali"]
    core = tomllib.loads((ROOT / "sistemi" / "dnd35" / "dati" / "armi.toml").read_text(encoding="utf-8"))["armi"]
    nomi_core = {n.lower() for a in core for n in a["nomi"]}
    it, en = defaultdict(list), defaultdict(list)
    for c in righe:
        f = _firma_it(c)
        nome = re.sub(r"(?:\s*\([^)]{1,2}\))+\s*$", "", c[0]).strip()          # «(G)», «(O)», «(2)»: sigle di libro e note del wiki
        if f[3] and nome.lower() not in nomi_core:
            it[f].append(nome)
    for a in manuali:
        en[_firma_en(a)].append(a["nome"])
    coppie = sorted((en[k][0], it[k][0]) for k in it if k in en and len(it[k]) == 1 and len(en[k]) == 1)
    out = ["# sistemi/pf1e/dati/armi_nomi_it.toml — i nomi italiani di armi PF1e dei libri (R-233)",
           "#",
           "# GENERATO da plans/esperimenti/regole-pf1e-aonprd-2026-12-09/estrai_nomi_armi_pf1e.py dalle tabelle «Armi»",
           "# e «Armi da Fuoco» di Golarion Insider (wiki italiano di Pathfinder 1e), salvate a mano: il sito non si",
           "# legge in automatico e le pagine non sono nel repo. Non si corregge a mano. Solo il nome italiano e la",
           "# corrispondenza numerica con l'arma di armi_manuali.toml (nome inglese del PRD): nessun testo copiato.",
           "# L'abbinamento è per firma (costo, danno Piccola e Media, minaccia e moltiplicatore, gittata); entra",
           "# solo chi ha una firma con una sola riga italiana e una sola arma inglese. Le altre armi dei libri",
           f"# restano senza nome italiano. {len(coppie)} nomi su {len(manuali)} armi.",
           ""]
    for e, i in coppie:
        out += ["[[nome_it]]", f'en = "{e}"', f'it = "{i}"',
                'fonte = "Golarion Insider, tabella Armi (wiki italiano di Pathfinder 1e), abbinamento per firma"', ""]
    return "\n".join(out)


def main(argv: "list[str]") -> int:
    check = "--check" in argv
    resto = [a for a in argv if a != "--check"]
    if not resto or not all((Path(resto[0]) / p).is_file() for p in PAGINE):
        print("estrai_nomi_armi_pf1e: serve la cartella con le due pagine di Golarion Insider salvate a mano", file=sys.stderr)
        return 2
    nuovo = testo(Path(resto[0]))
    if check:
        if not DEST.is_file() or DEST.read_text(encoding="utf-8") != nuovo:
            print(f"estrai_nomi_armi_pf1e: {DEST.relative_to(ROOT)} non è aggiornato", file=sys.stderr)
            return 1
        return 0
    DEST.write_text(nuovo, encoding="utf-8")
    print(f"estrai_nomi_armi_pf1e: scritto {DEST.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
