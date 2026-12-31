#!/usr/bin/env python3
"""R-292 lotto 11: quanto del 3.5 oltre l'SRD e' nei dati del repo, misurato per manuale.

Uso: misura_35_oltre_srd.py ARK_DIR [--scrivi]
  ARK_DIR  le pagine d'indice dei manuali di dnd.arkalseif.info, una o piu' per edizione:
           core-35--1.html, supplementals-35--5.html, eberron-35--3.html,
           forgotten-realms-35--4.html, dragonlance--9.html
           (https://dnd.arkalseif.info/rulebooks/<edizione>/index.html), e per le edizioni con piu'
           pagine anche <edizione>.p2.html, <edizione>.p3.html... (index.html%3Fpage=N, vedi sotto).
Senza --scrivi stampa i conti; con --scrivi riscrive misura.toml accanto allo script; con --check
esce 1 se misura.toml non e' quello che la misura produce da queste pagine.

Che cosa misura, e che cosa no. L'indice dei manuali e' paginato a 20 voci. Sul sito, copia statica,
`index.html?page=N` ignora il parametro e rende sempre la prima pagina; la pagina N si legge con
il punto interrogativo codificato, `index.html%3Fpage=N` (verificato il 21/12/2026: Supplementals ha tre
pagine, 20+20+9 manuali). La prima versione di questo file leggeva solo la prima pagina e contava 62
manuali invece di 91 (rilievo P1 di Codex sulla #988). Le liste per nome (talenti, incantesimi, mostri,
classi, oggetti, abilita') hanno la stessa paginazione e non sono ancora lette da questo file. Gli altri
siti 3.5 (srd.dndtools.org, d20srd.org, fandom, rpgcrossing) rispondono 403 dal proxy del container
(verificato il 21/12/2026). Il conto per nome non e' qui: questo file misura, per ogni manuale
dell'indice, se nei dati del repo (talenti_manuali.toml e classi_manuali.toml, che portano il campo
`libro`) c'e' almeno una voce di quel manuale, e quante. Nessun nome di regola dell'indice e'
copiato: solo i titoli dei manuali, che sono dati bibliografici.
"""
from __future__ import annotations

import html
import json
import re
import sys
import tomllib
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATI = ROOT / "sistemi" / "dnd35" / "dati"
EDIZIONI = {"core-35--1": "Core (3.5)", "supplementals-35--5": "Supplementals (3.5)", "eberron-35--3": "Eberron (3.5)",
            "forgotten-realms-35--4": "Forgotten Realms (3.5)", "dragonlance--9": "Dragonlance"}
# i dati di Eberron e Dragonlance portano l'etichetta dell'edizione («3.5 Eberron»), non quella del singolo manuale:
# le loro voci si contano a parte, e dei singoli manuali di quelle edizioni non si puo' dire nulla da `libro`.
ETICHETTA_EDIZIONE = {"eberron-35--3": "eberron", "dragonlance--9": "dragonlance"}
FONTE = "dnd.arkalseif.info/rulebooks (copia statica di D&D Tools)"
# titoli che il repo scrive con un'altra forma (campo `libro` di PCGen e dndtools) -> forma dell'indice
ALIAS = {"playershandbookv35": "playershandbook", "dungeonmastersguidev35": "dungeonmastersguide",
         "monstermanualv35": "monstermanual", "forgottenrealmscampaignsetting": "forgottenrealmscampaignsetting"}


def norm(t: str) -> str:
    t = html.unescape(t)
    t = re.sub(r"^3\.5\s+", "", t.strip())
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"[^a-z0-9]", "", t)
    return ALIAS.get(t, t)


def libri_sito(ark: Path) -> dict[str, list[str]]:
    out = {}
    for slug in EDIZIONI:
        prima = (ark / f"{slug}.html").read_text(encoding="utf-8", errors="replace")
        testi = [prima]
        n = 2
        # il numero di pagine si legge dai link di ogni pagina gia' letta: un indice che ne mostra solo
        # una finestra (1 2 3 ... 12) non fa fermare la lettura alla piu' alta del primo elenco
        ultima = lambda: max([1] + [int(x) for t in testi for x in re.findall(r"index\.html\?page=(\d+)", t)])
        while n <= ultima():
            f = ark / f"{slug}.p{n}.html"
            if not f.exists():
                raise SystemExit(f"manca la pagina {n} dell'indice {slug}: {f.name}")
            testi.append(f.read_text(encoding="utf-8", errors="replace"))
            nuovi = re.findall(r'<td><a href="[^"]*--\d+/index\.html">([^<]*)</a>', testi[-1])
            visti = {x for t in testi[:-1] for x in re.findall(r'<td><a href="[^"]*--\d+/index\.html">([^<]*)</a>', t)}
            if not nuovi or set(nuovi) <= visti:
                raise SystemExit(f"la pagina {n} dell'indice {slug} non porta titoli nuovi (e' un'altra pagina ripetuta?): {f.name} non e' index.html%3Fpage={n}")
            n += 1
        out[slug] = [html.unescape(x).strip() for t in testi
                     for x in re.findall(r'<td><a href="[^"]*--\d+/index\.html">([^<]*)</a>', t)]
    return out


def libri_repo() -> Counter:
    c: Counter = Counter()
    for f, k in (("talenti_manuali.toml", "talenti_manuali"), ("classi_manuali.toml", "classi_manuali")):
        with open(DATI / f, "rb") as fh:
            for v in tomllib.load(fh)[k].values():
                if v.get("libro"):
                    c[norm(v["libro"])] += 1
    return c


def misura(ark: Path) -> dict:
    repo, sito = libri_repo(), libri_sito(ark)
    out = {}
    for slug, libri in sito.items():
        con = {b: repo[norm(b)] for b in libri if repo[norm(b)]}
        senza = [b for b in libri if not repo[norm(b)]]
        out[slug] = {"edizione": EDIZIONI[slug], "libri": len(libri), "con_dati": len(con), "senza_dati": senza,
                     "voci_nei_dati": sum(con.values()),
                     "voci_con_etichetta_di_edizione": repo[ETICHETTA_EDIZIONE[slug]] if slug in ETICHETTA_EDIZIONE else 0}
    return out


def scrivi_toml(m: dict) -> str:
    j = lambda s: json.dumps(s, ensure_ascii=False)
    out = ["# plans/esperimenti/r292-oltre-srd/misura.toml — il 3.5 oltre l'SRD misurato per manuale",
           "#", f"# GENERATO da misura_35_oltre_srd.py su {FONTE}.",
           "# `con_dati` = manuali con almeno una voce (talento o classe) nei dati del repo; `voci_nei_dati` = quante.",
           "# Il conto per nome non e' misurabile da qui (vedi il docstring dello script).", ""]
    for slug, r in m.items():
        out += [f"[{j(slug)}]", f"edizione = {j(r['edizione'])}", f"libri = {r['libri']}", f"con_dati = {r['con_dati']}",
                f"voci_nei_dati = {r['voci_nei_dati']}", f"voci_con_etichetta_di_edizione = {r['voci_con_etichetta_di_edizione']}", f"senza_dati = [{', '.join(j(b) for b in r['senza_dati'])}]", ""]
    return "\n".join(out)


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    m = misura(Path(args[0]))
    for r in m.values():
        print(f"{r['edizione']:24} {r['libri']:3} manuali · con dati {r['con_dati']:3} · senza {len(r['senza_dati']):3} · {r['voci_nei_dati']} voci (+{r['voci_con_etichetta_di_edizione']} con etichetta d'edizione)")
        for b in r["senza_dati"]:
            print("   senza dati:", b)
    testo = scrivi_toml(m)
    dest = Path(__file__).parent / "misura.toml"
    if "--scrivi" in argv:
        dest.write_text(testo, encoding="utf-8")
        print("scritto: plans/esperimenti/r292-oltre-srd/misura.toml")
    if "--check" in argv:
        if not dest.exists() or dest.read_text(encoding="utf-8") != testo:
            print("ERRORE: misura.toml non e' quello che la misura produce")
            return 1
        print("ok: misura.toml e' quello che la misura produce")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
