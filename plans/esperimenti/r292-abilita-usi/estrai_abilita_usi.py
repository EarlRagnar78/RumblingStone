#!/usr/bin/env python3
"""R-292 lotto 10: le abilita' e i loro usi (CD, modificatori) dell'SRD 3.5 e del PRD PF1e.

Uso: estrai_abilita_usi.py SRD35_DIR PRD_DIR [--scrivi] [--check]
  SRD35_DIR  la cache di olimot/srd-v3.5-md (basic-rules-and-legal/skills-i.md e skills-ii.md)
  PRD_DIR    la cache di devonjones/PSRD-Data (book-cr.db: capitolo Using Skills e sezioni «skill»)
Senza --scrivi stampa i conti; con --scrivi riscrive i due toml; con --check esce 1 se i toml su
disco non sono quelli che l'estrattore produce o se qualcosa della fonte non e' arrivato.

Due liste per sistema. `abilita`: nome, caratteristica chiave, solo addestrate, penalita' di
armatura. Nel 3.5 vengono dall'intestazione di ogni abilita' («Balance (Dex; Armor Check
Penalty)»), nel PF1e dalla tabella `skill_attributes` del PRD. `tabelle`: ogni tabella di CD e di
modificatori (CD per usare un'abilita', prove contrapposte, gradi per classe, riepilogo delle
abilita' di classe), con l'abilita' a cui appartiene, lette cella per cella con il lettore del lotto 9.
Il riscontro e' il conto: ogni <table> dell'SRD e ogni sezione «table» con intestazione del PRD
dentro il capitolo e dentro le sezioni «skill» deve arrivare, e ogni abilita' della fonte deve avere
la sua voce. Solo nome e numeri: nessuna descrizione (ADR-0126).
"""
from __future__ import annotations

import importlib.util
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
_spec = importlib.util.spec_from_file_location("estrai_regole_gioco", ROOT / "plans/esperimenti/r292-regole-gioco/estrai_regole_gioco.py")
g = importlib.util.module_from_spec(_spec)
sys.modules["estrai_regole_gioco"] = g
_spec.loader.exec_module(g)
amb = g.amb
SRD, PRD = g.SRD, g.PRD
FILE_SRD = ["basic-rules-and-legal/skills-i.md", "basic-rules-and-legal/skills-ii.md"]
CAR = {"Str": "Forza", "Dex": "Destrezza", "Con": "Costituzione", "Int": "Intelligenza", "Wis": "Saggezza", "Cha": "Carisma"}
INTEST = re.compile(r"^#{2,3} (.+?)\s*(?:<small>)?\((Str|Dex|Con|Int|Wis|Cha|None)((?:;[^)]*)*)\)(?:</small>)?\s*$")


def abilita_srd(srd_dir: Path) -> list[dict]:
    out = []
    for f in FILE_SRD:
        for r in (srd_dir / f).read_text(encoding="utf-8").split("\n"):
            m = INTEST.match(r)
            if m:
                extra = [x.strip() for x in m.group(3).split(";") if x.strip()]
                out.append({"nome": m.group(1).strip(), "caratteristica": m.group(2),
                            "solo_addestrate": "Trained Only" in extra, "penalita_armatura": "Armor Check Penalty" in extra})
    return out


def abilita_prd(prd_dir: Path) -> tuple[list[dict], list[tuple[str, int, int]]]:
    c = sqlite3.connect(str(prd_dir / "book-cr.db"))
    out, intervalli = [], []
    for nome, att, acp, tr, lft, rgt in c.execute(
            "select s.name, a.attribute, a.armor_check_penalty, a.trained_only, s.lft, s.rgt "
            "from skill_attributes a join sections s on s.section_id=a.section_id order by s.lft"):
        out.append({"nome": nome, "caratteristica": att, "solo_addestrate": bool(tr), "penalita_armatura": bool(acp)})
        intervalli.append((nome, lft, rgt))
    return out, intervalli


def _pulito(nome: str) -> str:
    nome = re.sub(r"\s*<small>.*?</small>", "", nome)
    return re.sub(r"\s*\((?:Str|Dex|Con|Int|Wis|Cha|None)[^)]*\)$", "", nome).strip()


def tabelle_srd(srd_dir: Path, nomi: set[str]) -> tuple[list[dict], int]:
    out, attese = [], 0
    for f in FILE_SRD:
        g.amb.FILE_SRD = f
        attese += sum(r.count("<table") for r in (srd_dir / f).read_text(encoding="utf-8").split("\n"))
        for t in amb.tabelle_srd(srd_dir):
            nome = _pulito(t["nome"])
            out.append({"categoria": "abilita", **t, "nome": nome, "abilita": nome if nome in nomi else ""})
    amb.FILE_SRD = "basic-rules-and-legal/wilderness-weather-and-environment.md"
    return out, attese


def tabelle_prd(prd_dir: Path, intervalli: list[tuple[str, int, int]]) -> tuple[list[dict], int]:
    c = sqlite3.connect(str(prd_dir / "book-cr.db"))
    lft, rgt = c.execute("select lft, rgt from sections where name='Using Skills' and parent_id=2658").fetchone()
    out, attese = g.tabelle_in(c, "abilita", lft, rgt)
    for t in out:
        t["abilita"] = ""
    for nome, a, b in intervalli:
        t, n = g.tabelle_in(c, "abilita", a, b)
        for x in t:
            x["abilita"] = nome
        out += t
        attese += n
    return out, attese


def scrivi_toml(intestazione: str, abil: list[dict], tabs: list[dict]) -> str:
    v = amb._val
    out = [intestazione.rstrip() + "\n"]
    for a in abil:
        out.append("[[abilita]]")
        out += [f"{k} = {v(a[k])}" for k in ("nome", "caratteristica", "solo_addestrate", "penalita_armatura")]
        out.append("")
    for t in tabs:
        out.append("[[tabelle]]")
        out.append(f"abilita = {v(t['abilita'])}")
        out.append(f"nome = {v(t['nome'])}")
        out.append(f"colonne = {v(t['colonne'])}")
        out.append("righe = [")
        out += [f"  {v(r)}," for r in t["righe"]]
        out.append("]\n")
    return "\n".join(out)


def intestazione(sistema: str) -> str:
    fonte = (f"SRD 3.5, Skills I e Skills II ({SRD}, Open Game Content, OGL 1.0a)" if sistema == "dnd35"
             else f"PRD PF1e, Core Rulebook, Using Skills e sezioni delle abilita' ({PRD}, Open Game Content, OGL 1.0a)")
    return (f"# sistemi/{sistema}/dati/abilita_usi.toml — abilita' e CD dei loro usi\\n#\\n".replace("\\n", "\n") +
            f"# GENERATO da plans/esperimenti/r292-abilita-usi/estrai_abilita_usi.py da {fonte}.\n"
            f"# Non si corregge a mano. Solo nome e numeri; nessuna descrizione (R-292, lotto 10).\n"
            f"# `abilita`: caratteristica chiave, solo addestrate, penalita' di armatura. `tabelle`: CD e modificatori per uso.\n")


def costruisci(srd_dir: Path, prd_dir: Path):
    a35 = abilita_srd(srd_dir)
    t35, att35 = tabelle_srd(srd_dir, {a["nome"] for a in a35})
    a1e, interv = abilita_prd(prd_dir)
    t1e, att1e = tabelle_prd(prd_dir, interv)
    t35, av35, sc35 = g.pulisci(t35)
    t1e, av1e, sc1e = g.pulisci(t1e)
    avvisi = av35 + av1e
    if len(t35) < att35:
        avvisi.append(f"SRD: {len(t35)} tabelle lette su {att35}")
    if len(t1e) < att1e:
        avvisi.append(f"PRD: {len(t1e)} tabelle lette su {att1e}")
    if len({a["nome"] for a in a35}) != len(a35) or len(a35) < 36:
        avvisi.append(f"SRD: {len(a35)} abilita' trovate nelle intestazioni, ne attese 36")
    if len(a1e) != 26:
        avvisi.append(f"PRD: {len(a1e)} abilita' in skill_attributes, ne attese 26")
    return a35, t35, a1e, t1e, avvisi, (att35, att1e)


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 2:
        print(__doc__)
        return 2
    a35, t35, a1e, t1e, avvisi, (n35, n1e) = costruisci(Path(args[0]), Path(args[1]))
    print(f"3.5: {len(a35)} abilita', {len(t35)} tabelle da {n35} <table> · PF1e: {len(a1e)} abilita', {len(t1e)} tabelle da {n1e} sezioni")
    print(f"  tabelle legate a un'abilita': 3.5 {sum(bool(t['abilita']) for t in t35)} · PF1e {sum(bool(t['abilita']) for t in t1e)}")
    for a in avvisi:
        print("  AVVISO:", a)
    testi = {ROOT / "sistemi/dnd35/dati/abilita_usi.toml": scrivi_toml(intestazione("dnd35"), a35, t35),
             ROOT / "sistemi/pf1e/dati/abilita_usi.toml": scrivi_toml(intestazione("pf1e"), a1e, t1e)}
    if "--scrivi" in argv:
        for p, t in testi.items():
            p.write_text(t, encoding="utf-8")
        print("scritti:", ", ".join(str(p.relative_to(ROOT)) for p in testi))
    if "--check" in argv:
        errori = [str(p.relative_to(ROOT)) for p, t in testi.items() if not p.exists() or p.read_text(encoding="utf-8") != t]
        if errori or avvisi:
            print("ERRORE:", errori or avvisi)
            return 1
        print("ok: i toml sono quelli che l'estrattore produce e ogni abilita' e ogni tabella della fonte e' arrivata")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
