#!/usr/bin/env python3
"""R-292 lotto 9: tabelle di combattimento, magia ed esplorazione dell'SRD 3.5 e del PRD PF1e.

Uso: estrai_regole_gioco.py SRD35_DIR PRD_DIR [--scrivi] [--check]
  SRD35_DIR  la cache di olimot/srd-v3.5-md (combat-i, combat-ii, carrying-movement-and-exploration, magic-overview)
  PRD_DIR    la cache di devonjones/PSRD-Data (book-cr.db, capitoli Combat, Magic e Additional Rules)
Senza --scrivi stampa i conti; con --scrivi riscrive i due toml; con --check esce 1 se i toml su
disco non sono quelli che l'estrattore produce o se una tabella della fonte non e' arrivata.

Come lavora. Ogni tabella dei capitoli e' letta cella per cella (stesso lettore del lotto 6,
estrai_ambienti.py: colspan e rowspan per le intestazioni, <sup> tolti). Il riscontro e' il conto:
ogni <table> dell'SRD e ogni sezione «table» del PRD dei capitoli scelti deve diventare almeno una
tabella nel toml, e ogni riga deve avere tante celle quante colonne (salvo le righe di sezione a
una cella sola, che si scartano e si contano). Escluse di proposito le tabelle di eta' e di
altezza e peso (creazione del personaggio), e quelle che hanno gia' un file proprio.
Solo nome e numeri: nessuna descrizione (ADR-0126).
"""
from __future__ import annotations

import importlib.util
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
_spec = importlib.util.spec_from_file_location("estrai_ambienti", ROOT / "plans/esperimenti/r292-ambienti/estrai_ambienti.py")
amb = importlib.util.module_from_spec(_spec)
sys.modules["estrai_ambienti"] = amb
_spec.loader.exec_module(amb)

SRD, PRD = amb.SRD, amb.PRD
FILE_SRD = {
    "combattimento": ["basic-rules-and-legal/combat-i-basics.md",
                      "basic-rules-and-legal/combat-ii-movement-modifiers-and-special-actions.md"],
    "esplorazione": ["basic-rules-and-legal/carrying-movement-and-exploration.md"],
    "magia": ["spells/magic-overview.md"],
}
CAPITOLI_PRD = {"combattimento": "Combat", "magia": "Magic", "esplorazione": "Additional Rules"}
FUORI_PRD = ("Random Starting Ages", "Aging Effects", "Random Height and Weight", "Alignment Steps")
# nelle sezioni «table» senza nome vale quello della sezione madre
CATEGORIE = ("combattimento", "esplorazione", "magia")


def tabelle_srd(srd_dir: Path) -> tuple[list[dict], int]:
    out, attese = [], 0
    for cat in CATEGORIE:
        for f in FILE_SRD[cat]:
            amb.FILE_SRD = f
            attese += sum(r.count("<table") for r in (srd_dir / f).read_text(encoding="utf-8").split("\n"))
            for t in amb.tabelle_srd(srd_dir):
                out.append({"categoria": cat, **t})
    amb.FILE_SRD = "basic-rules-and-legal/wilderness-weather-and-environment.md"
    return out, attese


def tabelle_in(c: sqlite3.Connection, cat: str, lft: int, rgt: int) -> tuple[list[dict], int]:
    """le sezioni «table» con intestazione dentro un intervallo lft/rgt del PRD."""
    out, attese = [], 0
    for nome, corpo, parent in c.execute(
            "select s.name, s.body, (select p.name from sections p where p.section_id=s.parent_id) "
            "from sections s where s.lft>=? and s.rgt<=? and s.type='table' order by s.lft", (lft, rgt)):
        nome = (nome or "").removeprefix("Table: ").strip() or (parent or "").removeprefix("Table: ")
        if nome in FUORI_PRD or "<th" not in (corpo or ""):
            continue                 # senza intestazione sono diagrammi o immagini, non tabelle di regole
        attese += 1
        trs = [amb._celle(t) for t in re.findall(r"<tr[^>]*>(.*?)</tr>", corpo or "", flags=re.S)]
        intest, righe, i = [], [], 0
        while i < len(trs) and trs[i] and all(t == "th" for t, *_ in trs[i]):
            if intest and len(trs[i]) == 1 and len(intest[0]) > 1:
                break                                        # titolo di sezione subito sotto l'intestazione
            intest.append(trs[i])
            i += 1
        for tr in trs[i:]:
            if len(tr) == 1 and tr[0][0] == "th":
                righe.append({"sez": tr[0][1]})              # riga di sezione, non una nuova intestazione
            elif len(tr) >= 2:
                righe.append([x for _, x, _, _ in tr])
        if intest and righe:
            cols = amb._colonne_prd(intest)
            out.append({"categoria": cat, "nome": nome, "colonne": [x or "Voce" for x in cols], "righe": righe})
    return out, attese


def tabelle_prd(prd_dir: Path) -> tuple[list[dict], int]:
    c = sqlite3.connect(str(prd_dir / "book-cr.db"))
    out, attese = [], 0
    for cat in CATEGORIE:
        lft, rgt = c.execute("select lft, rgt from sections where name=? and parent_id=2658",
                             (CAPITOLI_PRD[cat],)).fetchone()
        t, a = tabelle_in(c, cat, lft, rgt)
        out += t
        attese += a
    return out, attese


def pulisci(tabs: list[dict]) -> tuple[list[dict], list[str], int]:
    """regolarizza: righe di sezione -> colonna «Gruppo»; righe corte (cella a cavallo) -> ripetute;
    note a una cella scartate e contate; nomi unici per categoria."""
    avvisi, scartate, visti, out = [], 0, {}, []
    for t in tabs:
        t = dict(t)
        righe = [r if isinstance(r, dict) else list(r) for r in t["righe"]]
        cols = list(t["colonne"])
        larg = [len(r) for r in righe if isinstance(r, list) and len(r) >= 2]
        if not larg:
            avvisi.append(f"tabella senza righe utili: {t['nome']} ({t['categoria']})")
            continue
        W = max(set(larg), key=larg.count)
        if len(cols) != W:                                    # intestazione a due livelli: i valori sono nella prima riga
            k = next((j for j, r in enumerate(righe) if isinstance(r, list) and len(r) == W and r[0] == ""), None)
            if k is None:
                avvisi.append(f"intestazione che non torna: {t['nome']} ({len(cols)} colonne, righe da {W})")
                continue
            cols = ["Voce"] + righe.pop(k)[1:]
        gruppo, nuove, ha_gruppi = "", [], False
        for r in righe:
            if isinstance(r, dict):
                gruppo, ha_gruppi = r["sez"], True
                continue
            if len(r) == W and r[0] and all(x == "" for x in r[1:]):   # riga di sezione dell'SRD
                gruppo, ha_gruppi = r[0], True
                continue
            if len(r) < 2:
                scartate += 1
                continue
            if len(r) < W:                                    # cella a cavallo: il valore vale per le colonne coperte
                r = r + [r[-1]] * (W - len(r))
            if len(r) != W:
                scartate += 1
                continue
            nuove.append([gruppo] + r)
        if not nuove:
            avvisi.append(f"tabella senza righe utili: {t['nome']} ({t['categoria']})")
            continue
        t["colonne"] = ["Gruppo"] + [c or "Voce" for c in cols]
        t["righe"] = [r if ha_gruppi else r[1:] for r in nuove]
        if not ha_gruppi:
            t["colonne"] = t["colonne"][1:]
        k = (t["categoria"], t.get("abilita", ""), t["nome"])
        visti[k] = visti.get(k, 0) + 1
        if visti[k] > 1:
            t["nome"] = f"{t['nome']} ({visti[k]})"
        out.append(t)
    return out, avvisi, scartate


def scrivi_toml(intestazione: str, tabs: list[dict]) -> str:
    out = [intestazione.rstrip() + "\n"]
    for t in tabs:
        out.append("[[tabelle]]")
        out.append(f"categoria = {amb._val(t['categoria'])}")
        out.append(f"nome = {amb._val(t['nome'])}")
        out.append(f"colonne = {amb._val(t['colonne'])}")
        out.append("righe = [")
        out += [f"  {amb._val(r)}," for r in t["righe"]]
        out.append("]\n")
    return "\n".join(out)


def intestazione(sistema: str) -> str:
    fonte = (f"SRD 3.5, capitoli Combat, Carrying/Movement/Exploration e Magic Overview ({SRD}, Open Game Content, OGL 1.0a)"
             if sistema == "dnd35" else f"PRD PF1e, Core Rulebook, capitoli Combat, Magic e Additional Rules ({PRD}, Open Game Content, OGL 1.0a)")
    return (f"# sistemi/{sistema}/dati/regole_gioco.toml — tabelle di combattimento, magia ed esplorazione\n#\n"
            f"# GENERATO da plans/esperimenti/r292-regole-gioco/estrai_regole_gioco.py da {fonte}.\n"
            f"# Non si corregge a mano. Solo nome e numeri; nessuna descrizione (R-292, lotto 9).\n"
            f"# Ogni tabella e' letta cella per cella; categoria = combattimento | magia | esplorazione.\n")


def costruisci(srd_dir: Path, prd_dir: Path):
    t35, a35 = tabelle_srd(srd_dir)
    t1e, a1e = tabelle_prd(prd_dir)
    t35, av35, sc35 = pulisci(t35)
    t1e, av1e, sc1e = pulisci(t1e)
    avvisi = av35 + av1e
    if len(t35) < a35:
        avvisi.append(f"SRD: {len(t35)} tabelle lette su {a35} nella fonte")
    if len(t1e) < a1e:
        avvisi.append(f"PRD: {len(t1e)} tabelle lette su {a1e} sezioni")
    return t35, t1e, avvisi, (a35, sc35, a1e, sc1e)


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 2:
        print(__doc__)
        return 2
    t35, t1e, avvisi, (a35, sc35, a1e, sc1e) = costruisci(Path(args[0]), Path(args[1]))
    print(f"3.5: {len(t35)} tabelle da {a35} <table> ({sc35} righe a una cella scartate) · "
          f"PF1e: {len(t1e)} tabelle da {a1e} sezioni ({sc1e} righe scartate)")
    for cat in CATEGORIE:
        print(f"  {cat}: 3.5 {sum(t['categoria']==cat for t in t35)} · PF1e {sum(t['categoria']==cat for t in t1e)}")
    for a in avvisi:
        print("  AVVISO:", a)
    testi = {ROOT / "sistemi/dnd35/dati/regole_gioco.toml": scrivi_toml(intestazione("dnd35"), t35),
             ROOT / "sistemi/pf1e/dati/regole_gioco.toml": scrivi_toml(intestazione("pf1e"), t1e)}
    if "--scrivi" in argv:
        for p, t in testi.items():
            p.write_text(t, encoding="utf-8")
        print("scritti:", ", ".join(str(p.relative_to(ROOT)) for p in testi))
    if "--check" in argv:
        errori = [str(p.relative_to(ROOT)) for p, t in testi.items() if not p.exists() or p.read_text(encoding="utf-8") != t]
        if errori or avvisi:
            print("ERRORE:", errori or avvisi)
            return 1
        print("ok: i toml sono quelli che l'estrattore produce e ogni tabella della fonte e' arrivata")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
