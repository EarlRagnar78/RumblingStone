#!/usr/bin/env python3
"""Scrive `sistemi/pf1e/dati/talenti_mitici_it.toml`: i nomi italiani dei talenti mitici PF1e (R-249).

Uso: python3 -I estrai_nomi_mitici_pf1e.py <cartella con la pagina salvata di Golarion Insider>           # scrive
     python3 -I estrai_nomi_mitici_pf1e.py --check <cartella>                                             # 1 se non aggiornato

La pagina «Database Talenti» di Golarion Insider (wiki italiano di Pathfinder 1e) è salvata a mano da chi
mantiene il repo: il sito non si legge in automatico (controllo anti-bot) e la pagina non entra nel repo. Le righe
di tipo «Mitici» hanno il nome italiano («Acrobatico (Mitico)») e il nome originale del talento di base
(«Acrobatic»): il talento mitico del PRD si chiama «Acrobatic, Mythic». Il lessico `lessico_it_pf1.tsv` esclude
di proposito le versioni mitiche (il nome inglese coinciderebbe con quello di base), per questo non li ha. Un nome
entra solo se «<originale>, Mythic» è un talento di `talenti.toml` e la riga italiana è una sola. Solo i nomi,
nessun testo copiato. Deterministico: stesso ingresso, stessi byte.
"""
from __future__ import annotations

import re
import sys
import tomllib
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEST = ROOT / "sistemi" / "pf1e" / "dati" / "talenti_mitici_it.toml"
PAGINA = "Database Talenti - Golarion Insider__Pathfinder Wiki.html"


def _righe(path: Path) -> list:
    import html
    s = path.read_text(encoding="utf-8", errors="ignore")
    out = []
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", s, re.S):
        c = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", x))).replace("\xa0", " ").strip()
             for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S)]
        if len(c) >= 6:
            out.append(c)
    return out


def testo(cartella: Path) -> str:
    talenti = tomllib.loads((ROOT / "sistemi" / "pf1e" / "dati" / "talenti.toml").read_text(encoding="utf-8"))["talenti"]
    per_minuscole = {n.lower(): n for n in talenti}
    it = defaultdict(list)
    for c in _righe(cartella / PAGINA):
        if c[2] == "Mitici":
            nome = per_minuscole.get(f"{c[1]}, Mythic".lower())
            if nome:
                it[nome].append(c[0])
    coppie = sorted((n, v[0]) for n, v in it.items() if len(v) == 1)
    mitici = sum(1 for n in talenti if n.endswith(", Mythic"))
    out = ["# sistemi/pf1e/dati/talenti_mitici_it.toml — i nomi italiani dei talenti mitici PF1e (R-249)",
           "#",
           "# GENERATO da plans/esperimenti/regole-pf1e-aonprd-2026-12-09/estrai_nomi_mitici_pf1e.py dalla tabella",
           "# «Database Talenti» di Golarion Insider (wiki italiano di Pathfinder 1e), salvata a mano: il sito non si",
           "# legge in automatico e la pagina non è nel repo. Non si corregge a mano. Solo il nome italiano delle righe",
           "# di tipo «Mitici», abbinato per nome originale al talento «<originale>, Mythic» di talenti.toml: nessun",
           "# testo copiato. Il lessico lessico_it_pf1.tsv non li ha, perché esclude le versioni mitiche.",
           f"# {len(coppie)} nomi su {mitici} talenti mitici.",
           "",
           "[talenti_mitici_it]"]
    out += [f'"{e}" = "{i}"' for e, i in coppie]
    return "\n".join(out) + "\n"


def main(argv: "list[str]") -> int:
    check = "--check" in argv
    resto = [a for a in argv if a != "--check"]
    if not resto or not (Path(resto[0]) / PAGINA).is_file():
        print("estrai_nomi_mitici_pf1e: serve la cartella con la pagina «Database Talenti» di Golarion Insider salvata a mano",
              file=sys.stderr)
        return 2
    nuovo = testo(Path(resto[0]))
    if check:
        if not DEST.is_file() or DEST.read_text(encoding="utf-8") != nuovo:
            print(f"estrai_nomi_mitici_pf1e: {DEST.relative_to(ROOT)} non è aggiornato", file=sys.stderr)
            return 1
        return 0
    DEST.write_text(nuovo, encoding="utf-8")
    print(f"estrai_nomi_mitici_pf1e: scritto {DEST.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
