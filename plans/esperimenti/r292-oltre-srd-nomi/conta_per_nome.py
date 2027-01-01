#!/usr/bin/env python3
"""R-292 lotto 19: il 3.5 oltre l'SRD contato per nome (talenti, incantesimi, classi), per manuale.

Uso: conta_per_nome.py LISTE_DIR [--scrivi|--check]
  LISTE_DIR  le pagine delle liste di dnd.arkalseif.info, una per pagina: feats.N.html, spells.N.html,
             classes.N.html, monsters.N.html, dove N e' il numero di pagina. La pagina N si legge con
             https://dnd.arkalseif.info/<lista>/index.html%3Fpage=N (la forma `?page=N` rende sempre la
             prima: il lotto 18 ha corretto cosi' il lotto 11). La pagina 1 si legge con `index.html` (`%3Fpage=1` rende una pagina d'errore). Il numero di pagine e' il piu' alto
             link `page=` della prima pagina (feats 182, spells 255, classes 52, monsters 3 il 21/12/2026: la lista dei mostri del sito e' corta,
             una cinquantina di voci, perche' D&D Tools ne ha trascritti pochi).

Che cosa misura. Per ogni voce delle liste che appartiene a un'edizione 3.5 (core, supplementals,
eberron, forgotten realms, dragonlance, adventures: le edizioni 3.0 e Oriental Adventures si
scartano) dice se il suo nome, normalizzato, e' fra i nomi dei dati del repo. Il conto e' per nome e per
edizione, e per manuale; nessun nome di regola dell'indice e' copiato nel repo, solo conti e titoli dei
manuali. Un nome presente in piu' manuali conta una volta per manuale. Il confronto non guarda il testo; i mostri si confrontano solo con le creature base del repo (`creature_base` e `creature_base_dndtools`), che non sono una fonte completa; le classi core mancanti includono le undici «Epic ...» della DMG:
dice se il nome c'e', non se i numeri sono giusti.
"""
from __future__ import annotations

import html
import json
import re
import sys
import tomllib
import unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATI = ROOT / "sistemi" / "dnd35" / "dati"
LISTE = {"feats": "talenti", "spells": "incantesimi", "classes": "classi", "monsters": "mostri"}
EDIZIONI_35 = ("core-35--1", "supplementals-35--5", "eberron-35--3", "forgotten-realms-35--4", "dragonlance--9", "adventures-35--11")
FONTE = "dnd.arkalseif.info (copia statica di D&D Tools)"
BASE = ("barbarian", "bard", "cleric", "druid", "fighter", "monk", "paladin", "ranger", "rogue", "sorcerer", "wizard",
        "adept", "aristocrat", "commoner", "expert", "warrior")

#: refusi della lista del sito, scritti come li scrivono l'indice di Crystal Keep o i dati PCGen
REFUSI = {"Ability Enchancer": "Ability Enhancer", "Inatenttive": "Inattentive",
          "Vow of Decadance": "Vow of Decadence",
          "Weapon Group (Slings and Thrown Weapon": "Weapon Group (Slings and Thrown Weapons)"}


def norm(t: str) -> str:
    t = unicodedata.normalize("NFKD", html.unescape(t)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", t)


def _toml(nome: str) -> dict:
    with open(DATI / nome, "rb") as fh:
        return tomllib.load(fh)


def _nomi_nuovi(file: str, tabella: str, confermati: bool) -> set:
    """I nomi oltre l'SRD di un file, confermati o da confermare (R-402, R-403)."""
    if not (DATI / file).exists():
        return set()
    return {n for n, v in _toml(file)[tabella].items() if (v["stato"] == "confermata") is confermati}


def da_confermare() -> dict[str, set[str]]:
    """I nomi che il repo ha da una fonte sola: non contano fra i confermati."""
    noti = nomi_repo()
    inc = {norm(n) for n in _nomi_nuovi("liste_incantesimi_nomi.toml", "voci_nomi", confermati=False)}
    cl = {norm(n) for n in _nomi_nuovi("classi_nomi.toml", "classi_nomi", confermati=False)}
    ta = {norm(n) for n in _nomi_nuovi("talenti_nomi.toml", "talenti_nomi", confermati=False)}
    return {"incantesimi": inc - noti["incantesimi"], "classi": cl - noti["classi"], "talenti": ta - noti["talenti"]}


def nomi_repo() -> dict[str, set[str]]:
    talenti = set(_toml("talenti.toml")["talenti"]) | set(_toml("talenti_manuali.toml")["talenti_manuali"])
    classi = set(_toml("classi_manuali.toml")["classi_manuali"]) | set(_toml("prestigio.toml")["prestigio"]) | set(BASE)
    inc = set(_toml("liste_incantesimi.toml")["scuole"]) | set(_toml("liste_incantesimi_dndtools.toml")["scuole_dndtools"])
    inc |= _nomi_nuovi("liste_incantesimi_nomi.toml", "voci_nomi", confermati=True)  # R-402
    man = _toml("liste_incantesimi_manuali.toml")
    # `liste_prese` ha per chiave il nome di una classe o di una creatura, non di un incantesimo: non entra.
    for gruppo in ("liste_manuali", "domini_manuali"):
        for per_livello in man[gruppo].values():
            for nomi in per_livello.values():
                inc |= set(nomi)
    classi |= _nomi_nuovi("classi_nomi.toml", "classi_nomi", confermati=True)  # R-403
    talenti |= _nomi_nuovi("talenti_nomi.toml", "talenti_nomi", confermati=True)  # R-404
    mostri = set(_toml("creature_base.toml")["creature_base"]) | set(_toml("creature_base_dndtools.toml")["creature_base_dndtools"])
    return {"mostri": {norm(n) for n in mostri}, "talenti": {norm(n) for n in talenti}, "incantesimi": {norm(n) for n in inc}, "classi": {norm(n) for n in classi}}


def voci(cartella: Path, lista: str):
    """(nome, edizione, titolo del manuale) di ogni voce della lista, in tutte le pagine."""
    prima = (cartella / f"{lista}.1.html").read_text(encoding="utf-8", errors="replace")
    n = max([1] + [int(x) for x in re.findall(r"page=(\d+)", prima)])
    visti: set = set()
    prima_pagina = None
    for p in range(1, n + 1):
        f = cartella / f"{lista}.{p}.html"
        if not f.exists():
            raise SystemExit(f"manca la pagina {p} di {n} della lista {lista}: {f.name}")
        t = f.read_text(encoding="utf-8", errors="replace")
        if any(int(x) > n for x in re.findall(r"page=(\d+)", t)):
            raise SystemExit(f"la pagina {p} della lista {lista} rimanda oltre la pagina {n}: il numero di pagine e' sbagliato")
        righe = []
        for riga in re.findall(r"<tr>\s*(.*?)</tr>", t, re.S):
            celle = re.findall(r"<td[^>]*>(.*?)</td>", riga, re.S)
            if len(celle) < 2:
                continue
            nome = html.unescape(re.sub(r"<[^>]+>", "", celle[0])).strip()
            # il link del manuale ha un segmento in piu' di quello dell'edizione: rulebooks/<ed>/<manuale>/...
            libro = [(m.group(1), html.unescape(m.group(2)).strip()) for c in celle[1:]
                     for m in re.finditer(r'href="[^"]*rulebooks/([^/"]+)/[^/"]+/[^"]*"[^>]*>([^<]*)', c)]
            if len(libro) > 1:
                raise SystemExit(f"la riga «{nome}» della pagina {p} di {lista} ha {len(libro)} link di manuale: il formato e' cambiato")
            if nome and libro:
                righe.append((REFUSI.get(nome, nome), libro[0][0], libro[0][1]))
        if not righe:
            raise SystemExit(f"la pagina {p} della lista {lista} non ha voci: {f.name}")
        if p == 1:
            prima_pagina = righe
        elif righe == prima_pagina:
            raise SystemExit(f"la pagina {p} della lista {lista} e' uguale alla prima: la copia ignora il numero di pagina")
        for r in righe:
            if r not in visti:  # la stessa voce nello stesso manuale due volte conta una
                visti.add(r)
                yield r


def misura(cartella: Path) -> dict:
    repo = nomi_repo()
    dubbi = da_confermare()
    out: dict = {}
    for lista, chiave in LISTE.items():
        per_ed: dict = defaultdict(lambda: {"voci": 0, "nel_repo": 0})
        per_libro: dict = defaultdict(lambda: {"voci": 0, "nel_repo": 0})
        for nome, ed, libro in voci(cartella, lista):
            if ed not in EDIZIONI_35:
                continue
            dentro = norm(nome) in repo[chiave]
            dubbio = norm(nome) in dubbi.get(chiave, ())
            for d in (per_ed[ed], per_libro[(ed, libro)]):
                d["voci"] += 1
                d["nel_repo"] += dentro
                if dubbio:
                    d["da_confermare"] = d.get("da_confermare", 0) + 1
        out[chiave] = {"edizioni": dict(per_ed), "libri": {f"{e}|{l}": v for (e, l), v in per_libro.items()}}
    return out


def scrivi_toml(m: dict) -> str:
    j = lambda s: json.dumps(s, ensure_ascii=False)
    out = ["# plans/esperimenti/r292-oltre-srd-nomi/misura.toml: il 3.5 oltre l'SRD contato per nome", "#",
           f"# GENERATO da conta_per_nome.py su {FONTE}.",
           "# `voci` = voci della lista del sito per quell'edizione o manuale; `nel_repo` = quante hanno il nome nei dati,",
           "# confermato; `da_confermare` = quante lo hanno da una fonte sola (la terza cifra per manuale).",
           "# Solo conti e titoli di manuali; nessun nome di regola.", ""]
    for chiave, r in m.items():
        for ed, v in sorted(r["edizioni"].items()):
            out += [f"[{j(chiave + '.' + ed)}]", f"voci = {v['voci']}", f"nel_repo = {v['nel_repo']}"]
            if "da_confermare" in v:
                out.append(f"da_confermare = {v['da_confermare']}")
            out.append("")
    for chiave, r in m.items():
        out += [f"[{chiave}_per_manuale]"]
        for k, v in sorted(r["libri"].items()):
            out.append(f"{j(k)} = {[v[c] for c in ('voci', 'nel_repo', 'da_confermare') if c in v]}")
        out.append("")
    return "\n".join(out)


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    m = misura(Path(args[0]))
    for chiave, r in m.items():
        tot = sum(v["voci"] for v in r["edizioni"].values())
        dentro = sum(v["nel_repo"] for v in r["edizioni"].values())
        dubbie = sum(v.get("da_confermare", 0) for v in r["edizioni"].values())
        print(f"{chiave:12} {tot:5} voci 3.5 · confermate {dentro:5} · da confermare {dubbie:4} "
              f"· mancano {tot - dentro - dubbie:5}")
        for ed, v in sorted(r["edizioni"].items()):
            print(f"   {ed:24} {v['voci']:5} · {v['nel_repo']:5}")
    testo = scrivi_toml(m)
    dest = Path(__file__).parent / "misura.toml"
    if "--scrivi" in argv:
        dest.write_text(testo, encoding="utf-8")
    if "--check" in argv and (not dest.exists() or dest.read_text(encoding="utf-8") != testo):
        print("ERRORE: misura.toml non e' quello che la misura produce")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
