#!/usr/bin/env python3
"""R-292 lotto 20 per PF1e (R-325): le regole di combattimento e di magia scritte in prosa, come nomi e numeri.

Uso: estrai_regole_prosa_pf1e.py PRD_DIR [--scrivi] [--check]
  PRD_DIR  la cache di devonjones/PSRD-Data (book-cr.db, Core Rulebook: capitoli Special Attacks e Magic)

Dal capitolo «Special Attacks» (Combat), per dodici attacchi speciali del PRD (Aid Another, Charge, Feint, le sei
manovre di combattimento Bull Rush, Disarm, Grapple, Overrun, Sunder e Trip, poi Throw Splash Weapon, Mounted Combat
e Two-Weapon Fighting): il tipo di azione, se il testo dice
che l'attacco provoca un attacco di opportunità (`testo_cita_aoo`) e i modificatori numerici che il testo cita, nell'ordine.
Dal capitolo «Magic»: le tre portate standard con base e incremento per livello, i tipi di durata scelti, i bersagli
(i figli di «Aiming a Spell») e i tempi di lancio della sola sezione «Casting Time».

Differenze dal 3.5 (scritte nell'intestazione del toml): le manovre usano CMB e CMD invece delle prove contrapposte,
Throw Splash Weapon, Mounted Combat e Two-Weapon Fighting stanno sotto Special Attacks, e Feint è una prova di Bluff
con CD calcolata. Nessuna frase del PRD è copiata (ADR-0126): i modificatori sono numeri, il resto sono etichette.
Con --check esce 1 se il toml su disco non è quello che l'estrattore produce.
"""
from __future__ import annotations

import html
import json
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PRD = "devonjones/PSRD-Data@76ea4784"
OUT = ROOT / "sistemi" / "pf1e" / "dati" / "regole_prosa.toml"
ATTACCHI = ("Aid Another", "Bull Rush", "Charge", "Disarm", "Feint", "Grapple", "Overrun", "Sunder", "Trip",
            "Throw Splash Weapon", "Mounted Combat", "Two-Weapon Fighting")
PADRI_ATTACCHI = (3429, 3436)  # Special Attacks e Combat Maneuvers
ID_SPECIAL_ATTACKS = 3429
ID_MAGIC_RANGE_DURATION = 3513  # la sezione Magic che contiene Casting Time, Range, Aiming a Spell e Duration
ID_RANGE, ID_AIMING, ID_DURATION = 3549, 3557, 3571
PORTATE = ("Close", "Medium", "Long")
DURATE = ("Instantaneous", "Permanent", "Concentration", "Discharge", "Dismissible")
BERSAGLI = ("Target or Targets", "Effect", "Area", "Line of Effect")
# Frasi che restringono un numero a un caso (il dato tiene solo i modificatori generali dell'attacco): il requisito
# di BAB, la creatura oltre la prima, le gambe, le mani, la mano senza arma, un'intelligenza animale, un bersaglio
# assistito o stordito, l'attacco legato alla presa, il movimento in un luogo pericoloso, la cavalcatura.
CONDIZIONI_NON_GENERALI = ("base attack bonus", "beyond the first", "legs", "free hands", "unarmed", "nonhumanoid",
                           "intelligence", "assist", "does not break", "tie him", "hazardous", "charging character",
                           "mount", "stunned")
AZIONI = ("full-round", "standard", "move", "free", "swift", "immediate")


def _pulisci(t: str) -> str:
    t = html.unescape(re.sub(r"<[^>]+>", " ", t or "")).replace("\u2013", "-").replace("\u2212", "-").replace("\u2019", "'")
    return re.sub(r"\s+", " ", t)


def attacchi_da(corpi: list[tuple[str, str]]) -> list[dict]:
    """corpi: (nome, corpo HTML) di ogni attacco speciale, nell'ordine del PRD."""
    out = []
    for nome, corpo in corpi:
        primo_raw = (corpo or "").split("</p>", 1)[0]
        # il tipo d'azione si legge solo nel primo capoverso, e non se apre con un'etichetta in grassetto
        if re.match(r"\s*(?:<p[^>]*>)?\s*<(?:b|strong)>", primo_raw):
            azione = ""
        else:
            primo = _pulisci(primo_raw)
            azione = next((m.group(1) for m in re.finditer(r"\b(full-round|standard|move|free|swift|immediate) action", primo)), "")
        testo = _pulisci(corpo)
        # «does not provoke» nega l'attacco di opportunità: non conta come provoca
        provoca = bool(re.search(r"(?<!not )(?<!n't )provokes? an attack of opportunity", testo))
        # «you do not take the -4 penalty» nega il modificatore: non è un numero della regola
        senza_negati = re.sub(r"\b(?:don't|do not|doesn't) take the [+-]\d+", " ", testo)
        modificatori = []
        for frase in re.split(r"(?<=\.)\s", senza_negati):
            if any(k in frase.lower() for k in CONDIZIONI_NON_GENERALI):
                continue  # il numero vale per un caso (creatura oltre la prima, gambe, mani, mano sinistra...): escluso
            modificatori += re.findall(r"(?<![\w.])([+-]\d+)(?!\d*\s*(?:feet|ft))", frase)
        out.append({"nome": nome, "azione": azione, "testo_cita_aoo": provoca, "modificatori": modificatori})
    return out


def magia_da(corpi: dict[str, str]) -> dict:
    """corpi: il corpo HTML di Casting Time, Close, Medium, Long, delle durate e dei bersagli scelti, per nome."""
    portate = {}
    for nome in PORTATE:
        t = _pulisci(corpi.get(nome, ""))
        m = re.search(r"The \S+ reaches as far as (\d+) feet", t)
        if not m:
            raise ValueError(f"portata {nome}: frase non trovata")
        base = int(m.group(1))
        resto = t[m.end():m.end() + 140]
        m2 = re.match(r"(?: away from you)?\. The maximum range increases by (\d+) feet for every two full caster levels", resto)
        m3 = re.match(r" \+ (\d+) feet per caster level", resto)
        if not (m2 or m3):
            raise ValueError(f"portata {nome}: incremento per livello non trovato")
        inc, ogni = (int(m2.group(1)), 2) if m2 else (int(m3.group(1)), 1)
        portate[nome.lower()] = {"base_piedi": base, "piedi_per_incremento": inc, "livelli_per_incremento": ogni}
    ct = _pulisci(corpi.get("Casting Time", ""))
    tempi = {"standard": "1 standard action" in ct, "swift": "swift action" in ct,
             "round": "1 round" in ct, "minute": "1 minute" in ct}
    return {"portate": portate,
            "durate": [d for d in DURATE if d in corpi],
            "bersagli": [b for b in BERSAGLI if b in corpi],
            "tempi_di_lancio": [k for k, v in tempi.items() if v]}


def _corpi(c: sqlite3.Connection) -> tuple[list[tuple[str, str]], dict[str, str]]:
    marca = ",".join("?" * len(ATTACCHI))
    righe = c.execute(f"select section_id, name, body from sections where parent_id in (?,?) and name in ({marca}) order by lft",
                      (*PADRI_ATTACCHI, *ATTACCHI)).fetchall()
    attacchi = {n: (sid, b) for sid, n, b in righe}
    if set(attacchi) != set(ATTACCHI):
        raise ValueError(f"attacchi speciali mancanti: {sorted(set(ATTACCHI) - set(attacchi))}")
    # il corpo di un attacco più quello delle sue sottosezioni (Charge: «Attacking on a Charge» ha i bonus)
    corpi_att = []
    for n in ATTACCHI:
        sid, body = attacchi[n]
        figli = c.execute("select body from sections where parent_id=? order by lft", (sid,)).fetchall()
        corpi_att.append((n, " ".join([body or ""] + [f[0] or "" for f in figli])))
    magia: dict[str, str] = {}
    for nome, par in (("Casting Time", ID_MAGIC_RANGE_DURATION), ("Range", ID_MAGIC_RANGE_DURATION)):
        magia[nome] = c.execute("select body from sections where name=? and parent_id=?", (nome, par)).fetchone()[0]
    for nome in PORTATE:
        r = c.execute("select body from sections where name=? and parent_id=?", (nome, ID_RANGE)).fetchone()
        if r is None:
            raise ValueError(f"portata {nome}: sezione assente")
        magia[nome] = r[0]
    for nome, body in c.execute("select name, body from sections where parent_id=?", (ID_AIMING,)).fetchall():
        if nome in BERSAGLI:
            magia[nome] = body
    for nome, body in c.execute("select name, body from sections where parent_id=?", (ID_DURATION,)).fetchall():
        if nome in DURATE:
            magia[nome] = body
    return corpi_att, magia


def leggi(prd: Path) -> dict:
    c = sqlite3.connect(f"file:{prd / 'book-cr.db'}?mode=ro", uri=True)
    try:
        corpi_att, magia = _corpi(c)
    finally:
        c.close()
    return {"attacchi": attacchi_da(corpi_att), "magia": magia_da(magia)}


def riscontro(d: dict) -> list[str]:
    err = []
    if len(d["attacchi"]) != len(ATTACCHI):
        err.append(f"attacchi speciali: {len(d['attacchi'])} trovati, {len(ATTACCHI)} attesi")
    if set(d["magia"]["portate"]) != {"close", "medium", "long"}:
        err.append("portate: mancano close, medium o long")
    if not {"Instantaneous", "Permanent", "Concentration"} <= set(d["magia"]["durate"]):
        err.append("durate: mancano Instantaneous, Permanent o Concentration")
    return err


def _j(s) -> str:
    return json.dumps(s, ensure_ascii=False)


def testo(d: dict) -> str:
    r = ["# sistemi/pf1e/dati/regole_prosa.toml — generato da plans/esperimenti/r292-regole-prosa/estrai_regole_prosa_pf1e.py",
         f"# dal Core Rulebook PF1e, PRD {PRD} (Open Game License, la stessa fonte di condizioni e abilità). Non si corregge a mano.",
         "# Solo nomi e numeri: tipo d'azione, attacco di opportunità e modificatori citati dal testo (R-292, lotto 20 per PF1e).",
         "# Differenze dal 3.5: le sei manovre di combattimento usano CMB e CMD, non prove contrapposte; Feint è una prova di Bluff",
         "# con CD calcolata. Throw Splash Weapon, Mounted Combat e Two-Weapon Fighting stanno nel Core sotto Special Attacks.",
         "# `modificatori` sono solo i numeri generali dell'attacco: quelli che valgono per un caso (creatura oltre la prima,",
         "# gambe, mani, presa, bersaglio stordito o assistito, BAB richiesto, cavalcatura) sono esclusi, non etichettati.",
         "# `testo_cita_aoo` è la presenza della frase affermativa nel testo, non un giudizio sulla regola.",
         "# `durate` sono i tipi scelti tra quelli del PRD (Discharge e Dismissible compresi); `bersagli` sono i figli di Aiming a Spell.", ""]
    for a in d["attacchi"]:
        r += ["[[attacchi_speciali]]", f"nome = {_j(a['nome'])}", f"azione = {_j(a['azione'])}",
              f"testo_cita_aoo = {str(a['testo_cita_aoo']).lower()}", f"modificatori = {_j(a['modificatori'])}", ""]
    for nome, p in d["magia"]["portate"].items():
        r += [f"[portate.{nome}]", f"base_piedi = {p['base_piedi']}", f"piedi_per_incremento = {p['piedi_per_incremento']}",
              f"livelli_per_incremento = {p['livelli_per_incremento']}", ""]
    r += ["[magia]", f"durate = {_j(d['magia']['durate'])}", f"bersagli = {_j(d['magia']['bersagli'])}",
          f"tempi_di_lancio = {_j(d['magia']['tempi_di_lancio'])}", ""]
    return "\n".join(r)


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    d = leggi(Path(args[0]))
    err = riscontro(d)
    for e in err:
        print("ERRORE:", e)
    print(f"{len(d['attacchi'])} attacchi speciali, {len(d['magia']['portate'])} portate, {len(d['magia']['durate'])} durate, {len(d['magia']['bersagli'])} bersagli")
    if err:
        return 1
    t = testo(d)
    if "--scrivi" in argv:
        OUT.write_text(t, encoding="utf-8")
    if "--check" in argv and (not OUT.exists() or OUT.read_text(encoding="utf-8") != t):
        print("ERRORE: regole_prosa.toml non è quello che l'estrattore produce")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
