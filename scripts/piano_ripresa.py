#!/usr/bin/env python3
"""piano_ripresa.py — legge e misura il registro `plans/PIANO-RIPRESA-ORCHESTRATA.md`.

Il registro tiene il lavoro rimasto come punti con casella (ADR-0161):

    - [ ] **R-004** Titolo
      - Resp: chi · Dip: R-001, R-002 · Dal: 2026-11-30 · Fonte: dove
      - Chiusura: quando è fatto
      - Misura: `comando` oppure «non verificabile: motivo»

Caselle: ` ` aperto, `~` in corso, `!` fermo su una scelta o una prova esterna,
`x` fatto. Questo script misura e controlla; non scrive niente.

Il registro è **rotto** (`--check` esce 1) se: un id è doppio; una dipendenza
non esiste, o si chiude su se stessa in un ciclo; manca un campo
(Resp, Dip, Dal, Chiusura, Misura); `Dal` non è una data; `Misura` non ha un
comando fra apici inversi né la formula «non verificabile»; ci sono più
punti `~` del limite (WIP, 1); un punto `x` ha una dipendenza non `x`.

    python3 scripts/piano_ripresa.py                 # tabella delle metriche
    python3 scripts/piano_ripresa.py --json          # tutto, per il workflow
    python3 scripts/piano_ripresa.py --check         # solo il cancello
    python3 scripts/piano_ripresa.py --github        # PR aperte non citate nel piano
    python3 scripts/piano_ripresa.py --oggi 2026-12-02

Senza `--github` la deriva si legge da `plans/lavoro-in-corso.json` (PR dei
filoni). Con `gh` assente o in errore dice «non misurato» e non cambia l'uscita.

Il registro è un **DAG a due livelli** (ADR-0161, regola 8). Ogni punto ha
`Padre:` (una ondata A-H o un altro punto): è l'albero che dice dove sta.
`Dip:` sono gli archi fra punti: possono attraversare i rami, mai chiudersi in
un ciclo. Un punto `x` vale solo con `Visto: #PR o SHA · data · chi` (la prova).
Lo stato di una ondata si calcola dai figli; non si scrive. Un thread entra nel
piano col campo `Thread:` di un punto: `--thread FILE.json` (elenco dei titoli
dei thread) rifiuta i thread non agganciati; `--thread-fonti FILE.json` (con `--check`: uscita della
sveglia o {titolo: fonte}) conta come agganciato un thread col nodo nel corpo di una PR aperta o nella coda.

    python3 scripts/piano_ripresa.py --mermaid      # il grafo, da incollare nella documentazione
    python3 scripts/piano_ripresa.py --thread titoli.json --check
    python3 scripts/piano_ripresa.py --rientro [--thread titoli.json]   # dove il lavoro ha deviato e come riportarlo
    python3 scripts/piano_ripresa.py --ordine       # i punti pronti, le card che attendono Jfs, i bloccati (per il coordinatore)
    python3 scripts/piano_ripresa.py --paralleli N [--json]   # fino a N nodi da avviare insieme, col tetto di contatore_token

`--paralleli N` sceglie fra i pronti di `--ordine`, nell'ordine di `--ordine`, fino a N nodi da avviare insieme (R-146).
Scarta il nodo `[~]` o con `Thread:` (già preso), quello che dipende, anche da lontano, da un nodo già scelto, e quello che
dichiara un file (percorsi fra apici inversi in titolo, Fonte, Chiusura e Misura) in comune con un nodo scelto o con un filone
non fermo di `plans/lavoro-in-corso.json` (campo `repo`; senza il file lo dice: «rami aperti non misurati»). Il piano, il CHANGELOG,
l'INDEX e la memoria storica non contano: li tocca ogni PR, e le PR le serializza il coordinatore. Il tetto lo dà `contatore_token`
(`decidi`): con ATTENDI stampa «ATTENDI: motivo» ed esce 3, con AVVIA k ne propone min(N, k); senza registro leggibile è ATTENDI.
Esce 0 con almeno un nodo, 3 con ATTENDI o senza nodi; `--json` stampa verdetto, scelti, scartati e rami.

Un punto `!` che attende Jfs porta `Card: cmsg_…`; senza, `--rientro` lo segnala (regola 9).

`--check` vale anche con `--mermaid` e `--rientro`; un `--thread` illeggibile
o che non sia una lista di stringhe esce 2.

Exit: 0 registro integro (anche con punti aperti: è una misura) · 1 registro
rotto sotto `--check` · 2 errore d'uso (file mancante). Solo stdlib.
"""
from __future__ import annotations

import argparse
import datetime as dt
import difflib
import graphlib
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
PIANO = Path("plans") / "PIANO-RIPRESA-ORCHESTRATA.md"
LAVORO = Path("plans") / "lavoro-in-corso.json"
WIP = 1
SOGLIA_FERMO = 14
SOGLIA_ETA = 30
CAMPI = ("Resp", "Dip", "Dal", "Chiusura", "Misura")
SCHEMA = 1  # versione del formato del registro; cambia solo con una migrazione scritta nel piano
CANALI = ("unstable", "testing", "stable")
# Promozione dei canali (ADR-0099, sul modello di Debian e Fedora): giorni di attesa nel canale
# di sotto per urgenza (come le età di britney), più il minimo per stable e le corse su main.
ETA_URGENZA = {"low": 10, "medium": 5, "high": 2}
ETA_STABLE = 14
CORSE_STABLE = 10
STATI = {" ": "aperto", "~": "in corso", "!": "fermo", "x": "fatto"}

RE_PUNTO = re.compile(r"^- \[(.)\] \*\*(R-\d+)\*\* (.+)$")
RE_RIGA = re.compile(r"^  - (.+)$")
RE_CAMPO = re.compile(r"(?:^|\s·\s)(Resp|Dip|Dal|Fonte|Padre|Visto|Thread|Card|Budget|Ramo|Canale|Urgenza|Ok|Promozione|Ordine|Milestone): ")
RE_ONDATA = re.compile(r"^## .*Ondata ([A-Z])\b")
RE_PROVA = re.compile(r"(?:#\d+|\b[0-9a-f]{7,40}\b)")
RE_CHIUSURA = re.compile(r"^(Chiusura|Misura): (.*)$")
RE_ID = re.compile(r"R-\d+")
# Il campo «Milestone:» del nodo (ADR-0177): una versione del registro delle milestone, oppure
# `continuo` (non blocca nessun rilascio) o `da-collocare` (transitorio, finisce fra gli avvisi).
MILESTONE_CONTINUO = "continuo"
MILESTONE_DA_COLLOCARE = "da-collocare"
REGISTRO_MILESTONE = Path("plans") / "milestone.json"


def leggi(testo: str) -> list[dict]:
    punti: list[dict] = []
    corrente: dict | None = None
    for riga in testo.splitlines():
        m = RE_PUNTO.match(riga)
        if m:
            corrente = {"stato": m.group(1), "id": m.group(2), "titolo": m.group(3), "campi": {}}
            punti.append(corrente)
            continue
        if corrente is None:
            continue
        m = RE_RIGA.match(riga)
        if not m:
            if riga.strip() and not riga.startswith("  "):
                corrente = None
            continue
        corpo = m.group(1)
        mc = RE_CHIUSURA.match(corpo)
        if mc:
            corrente["campi"][mc.group(1)] = mc.group(2).strip()
            continue
        parti = RE_CAMPO.split(corpo)
        # parti: ['', chiave, valore, chiave, valore, ...]
        for i in range(1, len(parti) - 1, 2):
            corrente["campi"][parti[i]] = parti[i + 1].strip()
    return punti


def dipendenze(p: dict) -> list[str]:
    return RE_ID.findall(p["campi"].get("Dip", ""))


def controlla_milestone(p: dict, versioni: set[str]) -> list[str]:
    """Le tre regole del campo `Milestone:` su un nodo (ADR-0177)."""
    i, v = p["id"], p["campi"].get("Milestone", "").strip()
    if not v:
        return [] if p["stato"] == "x" else [f"{i}: manca Milestone (una versione, «{MILESTONE_CONTINUO}» o «{MILESTONE_DA_COLLOCARE}»)"]
    if v not in versioni and v not in (MILESTONE_CONTINUO, MILESTONE_DA_COLLOCARE):
        return [f"{i}: Milestone «{v}» non è nel registro delle milestone né «{MILESTONE_CONTINUO}» né «{MILESTONE_DA_COLLOCARE}»"]
    if v in versioni and p["campi"].get("Ramo", "") == "campagna":
        return [f"{i}: è del ramo campagna e non può bloccare la milestone {v} (regola 13, R-111)"]
    return []


def controlla(punti: list[dict], ondate: set[str] | None = None,
              milestone: set[str] | None = None) -> list[str]:
    """`milestone`: le versioni del registro (ADR-0177). Se è None il campo non si controlla."""
    errori: list[str] = []
    ids = [p["id"] for p in punti]
    for i in sorted({i for i in ids if ids.count(i) > 1}):
        errori.append(f"{i}: id doppio")
    per_id = {p["id"]: p for p in punti}
    for p in punti:
        i = p["id"]
        if p["stato"] not in STATI:
            errori.append(f"{i}: casella «{p['stato']}» sconosciuta")
        for c in CAMPI:
            if not p["campi"].get(c):
                errori.append(f"{i}: manca il campo {c}")
        try:
            dt.date.fromisoformat(p["campi"].get("Dal", ""))
        except ValueError:
            if p["campi"].get("Dal"):
                errori.append(f"{i}: Dal «{p['campi']['Dal']}» non è una data AAAA-MM-GG")
        mis = p["campi"].get("Misura", "")
        if mis and "`" not in mis and "non verificabile" not in mis:
            errori.append(f"{i}: Misura senza comando fra apici né «non verificabile»")
        ordn = p["campi"].get("Ordine", "")
        if ordn and not ordn.strip().isdigit():
            errori.append(f"{i}: Ordine «{ordn}» non è un numero intero (la sequenza concordata, ADR-0161)")
        canale = p["campi"].get("Canale", "")
        if canale:
            if canale not in CANALI:
                errori.append(f"{i}: Canale «{canale}» non è unstable, testing o stable (ADR-0099)")
            elif canale == "stable":
                # il canale è quello di arrivo: stable si raggiunge solo da un nodo testing
                if not any(per_id[d]["campi"].get("Canale") == "testing" for d in dipendenze(p) if d in per_id):
                    errori.append(f"{i}: Canale stable senza una dipendenza da un nodo testing (ADR-0099, si sale di uno)")
                if "`" not in p["campi"].get("Misura", ""):
                    errori.append(f"{i}: Canale stable senza una Misura con comando (ADR-0099)")
        if milestone is not None:
            errori.extend(controlla_milestone(p, milestone))
        padre = p["campi"].get("Padre", "").strip()
        if ondate is not None:
            if not padre:
                errori.append(f"{i}: orfano, manca Padre")
            elif padre not in ondate and padre not in per_id:
                errori.append(f"{i}: Padre «{padre}» non è un'ondata né un punto")
            elif padre == i:
                errori.append(f"{i}: è padre di se stesso")
        if p["stato"] == "x" and ondate is not None and not RE_PROVA.search(p["campi"].get("Visto", "")):
            errori.append(f"{i}: è fatto ma il Visto non ha una prova (#PR o SHA)")
        for d in dipendenze(p):
            if d not in per_id:
                errori.append(f"{i}: dipendenza {d} inesistente")
            elif d == i:
                errori.append(f"{i}: dipende da se stesso")
            elif p["stato"] == "x" and per_id[d]["stato"] != "x":
                errori.append(f"{i}: è fatto ma {d} non lo è")
            elif p["stato"] == "~" and per_id[d]["stato"] != "x":
                errori.append(f"{i}: è in corso ma {d} non è chiuso (ordine di costruzione, ADR-0161)")
    # cicli sulle dipendenze (graphlib della stdlib: lo standard, senza codice nostro)
    try:
        graphlib.TopologicalSorter(
            {p["id"]: [d for d in dipendenze(p) if d in per_id and d != p["id"]] for p in punti}).prepare()
    except graphlib.CycleError as e:
        errori.append("ciclo: " + " → ".join(e.args[1]))
    # il sottografo della campagna non blocca la piattaforma (regola 13)
    campagna = {p["id"] for p in punti if p["campi"].get("Ramo", "") == "campagna"}
    for p in punti:
        if p["id"] not in campagna:
            for d in dipendenze(p):
                if d in campagna:
                    errori.append(f"{p['id']}: dipende da {d}, del ramo campagna, ma non è del ramo campagna")
    # cicli nei Padre
    for p in punti:
        visto, c = set(), p["id"]
        while c in per_id and per_id[c]["campi"].get("Padre") in per_id:
            if c in visto:
                errori.append(f"ciclo nei Padre: {p['id']}")
                break
            visto.add(c)
            c = per_id[c]["campi"]["Padre"]
    in_corso = [p["id"] for p in punti if p["stato"] == "~"]
    if len(in_corso) > WIP:
        errori.append(f"WIP {len(in_corso)} > {WIP}: {', '.join(in_corso)}")
    return errori


def ondate_del_testo(testo: str) -> set[str]:
    return {m.group(1) for r in testo.splitlines() if (m := RE_ONDATA.match(r))}


def radice_ondata(p: dict, per_id: dict, ondate: set[str]) -> str:
    c, visti = p, set()
    while c["id"] not in visti:
        visti.add(c["id"])
        pa = c["campi"].get("Padre", "")
        if pa in ondate:
            return pa
        if pa not in per_id:
            break
        c = per_id[pa]
    return "?"


def stato_ondate(punti: list[dict], ondate: set[str]) -> dict:
    """Lo stato di un'ondata si calcola dai figli (fatti, totale), mai a mano."""
    per_id = {p["id"]: p for p in punti}
    r = {o: {"fatti": 0, "totale": 0} for o in sorted(ondate)}
    for p in punti:
        o = radice_ondata(p, per_id, ondate)
        if o in r:
            r[o]["totale"] += 1
            r[o]["fatti"] += p["stato"] == "x"
    for v in r.values():
        v["stato"] = ("fatta" if v["totale"] and v["fatti"] == v["totale"]
                      else "iniziata" if v["fatti"] else "aperta")
    return r


def thread_non_agganciati(titoli: list[str], punti: list[dict], fonti: dict[str, str] | None = None) -> list[str]:
    """I titoli senza nodo. `fonti` (titolo -> da dove viene il nodo) conta come aggancio: un nodo
    dichiarato nel corpo di una PR aperta o nella coda del thread vale finché la sua PR non è su main."""
    agganciati = " ".join(p["campi"].get("Thread", "") + " " + p["titolo"] for p in punti).lower()
    dichiarati = {k.lower() for k, v in (fonti or {}).items() if v}
    return [t for t in titoli if t.lower() not in agganciati and t.lower() not in dichiarati]


def fonti_thread(dati) -> dict[str, str] | None:
    """Da `--thread-fonti`: o {titolo: fonte} o l'uscita JSON della sveglia (`fermi` con `nodi` e `fonte_nodo`).
    Un thread senza nodi non entra. None se la forma non si riconosce."""
    if isinstance(dati, dict) and isinstance(dati.get("fermi"), list):
        dati = {f.get("title", ""): (f.get("fonte_nodo") or "nodo dichiarato") for f in dati["fermi"]
                if isinstance(f, dict) and isinstance(f.get("title"), str) and f.get("nodi")}
    if isinstance(dati, dict) and all(isinstance(k, str) and isinstance(v, str) for k, v in dati.items()):
        return dati
    return None


def rientri(punti: list[dict], oggi: dt.date, d: dict, titoli: list[str] | None,
            lavoro: dict[str, tuple[str, str]] | None = None) -> list[str]:
    """Per ogni deviazione, il messaggio che dice come riportare il lavoro nel piano.

    `lavoro` è l'uscita di `lavoro_in_git`: se c'è, un nodo non [x] con una PR entrata senza
    «Chiude: sì» (il Visto al merge l'ha saltata) riceve la proposta di Visto, da dare solo
    se il criterio della sua Misura è soddisfatto."""
    out: list[str] = []
    for n, (dove, chiude) in sorted((lavoro or {}).items()):
        p = next((x for x in punti if x["id"] == n), None)
        if p and p["stato"] != "x" and chiude != "sì":
            out.append(f"{n} ha una PR entrata senza «Chiude: sì» ({dove}): se il criterio della sua Misura è soddisfatto, "
                       f"aggiungi «Visto: #PR · data · chi» e [x] con `piano_ripresa.py --visto {n} PR SHA CHI`; "
                       "se no, resta com'è.")
    for n in (d.get("non_citate") or []) if d.get("misurata") else []:
        out.append(f"PR #{n} non ha un nodo. Aggiungi sotto un'ondata: «- [~] **R-nnn** Titolo» con "
                   f"«Padre: X · Resp: … · Dip: …», «Chiusura:», «Misura:» e cita #{n} nel titolo; "
                   "oppure scrivi nella PR «Nodo: R-nnn» se il punto c'è già.")
    for t in thread_non_agganciati(titoli or [], punti):
        out.append(f"Thread «{t}» non ha un nodo. Aggiungi «Thread: {t}» al punto che porta, oppure un punto nuovo "
                   "sotto il suo padre; nelle istruzioni del thread vale la riga «Nodo: R-nnn».")
    for p in punti:
        i, c = p["id"], p["campi"]
        if p["stato"] == "x" and not RE_PROVA.search(c.get("Visto", "")):
            out.append(f"{i} è [x] senza prova. Aggiungi «Visto: #PR o SHA · data · chi», oppure riportalo a [ ].")
        try:
            eta = (oggi - dt.date.fromisoformat(c.get("Dal", ""))).days
        except ValueError:
            continue
        if p["stato"] == "!" and "Jfs" in (c.get("Resp", "") + c.get("Chiusura", "")) and not c.get("Card"):
            out.append(f"{i} attende Jfs e non ha una card. Apri la card con la soluzione consigliata (scheda, file e riga), "
                       "scrivi «Card: cmsg_…» nel punto e segnala al coordinatore con una riga: le card le porta lui.")
        if p["stato"] == " " and eta > SOGLIA_FERMO:
            out.append(f"{i} è aperto da {eta} giorni. Scegli: prendilo (thread e [~]), mettilo [!] con chi lo sblocca, "
                       "o chiudilo come superato con la riga Chiusura che dice da cosa.")
        if p["stato"] == "~" and titoli is not None and not any(
                t.lower() in (c.get("Thread", "") + " " + p["titolo"]).lower() for t in titoli):
            out.append(f"{i} è [~] ma nessun thread aperto lo porta. Rimetti [ ] o [!], oppure scrivi «Thread: titolo».")
    return out


def promozioni(punti: list[dict], oggi: dt.date, corse: int | None = None, blocchi: set[str] | None = None) -> list[dict]:
    """Chi può salire di canale e perché no (le «excuses» di Debian).

    Un nodo `testing` o `stable` ancora aperto sale quando il nodo del canale di sotto da cui
    dipende è chiuso da abbastanza giorni (Visto), nessun 🔴, bug o misura peggiore lo blocca
    (`blocchi`, passati da chi chiama), e per stable ci sono almeno CORSE_STABLE corse su main e
    il visto di Jfs (`Ok: Jfs`, il karma di Bodhi). Non unisce niente: dice «pronto» o il motivo."""
    per_id = {p["id"]: p for p in punti}
    blocchi = blocchi or set()
    out = []
    for p in punti:
        c = p["campi"]
        a = c.get("Canale", "").strip()
        if a not in ("testing", "stable") or p["stato"] == "x":
            continue
        da = CANALI[CANALI.index(a) - 1]
        motivi = []
        sotto = [per_id[d] for d in dipendenze(p) if d in per_id and per_id[d]["campi"].get("Canale", "").strip() == da]
        giorni = None
        if not sotto:
            if p["stato"] == " ":
                motivi.append("non ancora implementato: la promozione aspetta il lavoro (casella [ ])")
            else:
                motivi.append(f"non dipende da nessun nodo del canale {da}: scrivi «Dip:» con il nodo da cui sale")
        else:
            aperti = [x["id"] for x in sotto if x["stato"] != "x"]
            if aperti:
                motivi.append(f"{', '.join(aperti)} ({da}) non è chiuso")
            else:
                date = [dt.date.fromisoformat(m.group(0)) for x in sotto
                        if (m := re.search(r"\d{4}-\d{2}-\d{2}", x["campi"].get("Visto", "")))]
                if date:
                    giorni = (oggi - max(date)).days
                else:
                    motivi.append(f"il Visto di {sotto[0]['id']} non ha una data")
        urg = c.get("Urgenza", "medium").strip()
        if urg not in ETA_URGENZA:
            motivi.append(f"urgenza «{urg}» sconosciuta")
            urg = "medium"
        minimo = max(ETA_URGENZA[urg], ETA_STABLE) if a == "stable" else ETA_URGENZA[urg]
        if giorni is not None and giorni < minimo:
            motivi.append(f"età {giorni} giorni su {minimo} (urgenza {urg})")
        if p["stato"] == "!":
            motivi.append("la casella è ! (fermo su una scelta o una prova esterna)")
        if p["id"] in blocchi or any(x["id"] in blocchi for x in sotto):
            motivi.append("c'è un 🔴, un bug bloccante o una misura peggiore del canale di sotto")
        if a == "stable":
            if corse is None:
                motivi.append("corse su main non misurate")
            elif corse < CORSE_STABLE:
                motivi.append(f"corse su main {corse} su {CORSE_STABLE}")
            if "jfs" not in c.get("Ok", "").lower():
                motivi.append("manca il visto di Jfs (Ok: Jfs)")
        if c.get("Promozione") and not motivi:
            motivi.append(f"promozione già proposta il {c['Promozione']}")
            gia = True
        else:
            gia = False
        out.append({"nodo": p["id"], "da": da, "a": a, "pronto": not motivi, "gia": gia, "motivi": motivi})
    return out


def metti_promozione(testo: str, nodo: str, oggi: dt.date) -> str | None:
    """Scrive `Promozione: data` sul nodo: l'unica modifica della PR di promozione."""
    righe = testo.split("\n")
    for k, r in enumerate(righe):
        m = RE_PUNTO.match(r)
        if m and m.group(2) == nodo:
            j = k + 1
            while j < len(righe) and righe[j].startswith("  - "):
                if righe[j].startswith("  - Padre:"):
                    righe[j] = re.sub(r" · Promozione: [^·]*", "", righe[j]) + f" · Promozione: {oggi.isoformat()}"
                    return "\n".join(righe)
                j += 1
            return None
    return None


def chiave_ordine(p: dict) -> tuple:
    """Prima i punti con `Ordine:` (la sequenza concordata con Jfs), poi gli altri per ondata e numero."""
    o = p["campi"].get("Ordine", "").strip()
    return (int(o) if o.isdigit() else 10**6, p["campi"].get("Padre", "~"), p["id"])


def con_pr_entrata(punti: list[dict], lavoro: dict[str, tuple[str, str]] | None) -> dict[str, str]:
    """I nodi non [x] con una PR già entrata senza «Chiude: sì» (serve il Visto, non una partenza): id → dove."""
    out = {}
    for n, (dove, chiude) in (lavoro or {}).items():
        p = next((x for x in punti if x["id"] == n), None)
        if p and p["stato"] != "x" and chiude != "sì":
            out[n] = dove
    return out


def sequenza(punti: list[dict], entrati: dict[str, str] | None = None) -> list[str]:
    """La sequenza concordata: ogni punto non chiuso con `Ordine:`, in ordine, e che cosa lo ferma."""
    per_id = {p["id"]: p for p in punti}
    righe = []
    for p in sorted((p for p in punti if p["campi"].get("Ordine", "").strip().isdigit() and p["stato"] != "x"), key=chiave_ordine):
        aperte = [d for d in dipendenze(p) if not d_ok(punti, d) and d in per_id]
        if p["stato"] == "!":
            esito = "attende una scelta di Jfs"
        else:
            esito = "pronto" if not aperte else "attende " + ", ".join(aperte)
            if not aperte and p["id"] in (entrati or {}):
                esito = "pronto, ma ha già una PR su main: serve il Visto (--rientro)"
        righe.append(f"  {p['campi']['Ordine'].strip():>3}. {p['id']} {p['titolo'][:60]} · {esito}")
    return ["Sequenza concordata (campo Ordine; il primo pronto è il prossimo):"] + (righe or ["  nessun punto con Ordine"])


def ordine(punti: list[dict], lavoro: dict[str, tuple[str, str]] | None = None) -> list[str]:
    """Ordine di ripresa: i punti non chiusi i cui Dip sono tutti [x], per ondata e numero; poi i fermi con la loro card."""
    righe = []
    entrati = con_pr_entrata(punti, lavoro)
    for p in sorted(punti, key=chiave_ordine):
        if p["stato"] in (" ", "~") and all(d_ok(punti, d) for d in dipendenze(p)):
            nota = " · PR già su main: serve il Visto" if p["id"] in entrati else ""
            righe.append(f"{p['id']} [{p['campi'].get('Padre', '?')}] {p['titolo'][:70]} · Resp: {p['campi'].get('Resp', '')[:40]}{nota}")
    attesa = [f"{p['id']} attende: {p['campi'].get('Card') or 'card da aprire'}" for p in punti if p["stato"] == "!"
              and "Jfs" in (p["campi"].get("Resp", "") + p["campi"].get("Chiusura", ""))]
    sospesi = {p["id"] for p in punti if p["stato"] == "!"}
    non_pronti = [p for p in punti if p["stato"] in (" ", "~") and not all(d_ok(punti, d) for d in dipendenze(p))]
    in_sospeso = [p["id"] for p in non_pronti if any(d in sospesi for d in dipendenze(p))]
    bloccati = [p["id"] for p in non_pronti if p["id"] not in in_sospeso]
    # un nodo in sospeso (attende una scelta) ferma solo ciò che ne dipende: i rami indipendenti proseguono (regola 17)
    return ["Pronti a partire (uno alla volta, WIP 1), indipendenti dai nodi in sospeso:"] + [f"  {r}" for r in righe] + \
           sequenza(punti, entrati) + \
           ["Attendono Jfs (non bloccano gli altri rami):"] + [f"  {r}" for r in attesa] + \
           [f"Fermi solo per un nodo in sospeso: {len(in_sospeso)}", f"Bloccati da una dipendenza aperta: {len(bloccati)}"]


# ---------------------------------------------------------------- paralleli (R-146)

# Condivisi per costruzione: ogni PR li tocca, e il coordinatore serializza le PR (ADR-0161, regola 10).
FILE_COMUNI = {"plans/PIANO-RIPRESA-ORCHESTRATA.md", "plans/CHANGELOG.md", "plans/INDEX.md",
               "plans/MEMORIA-STORICA.md", "README.md", "MEMORIA.md"}
RE_APICI = re.compile(r"`([^`\s]+)`")
RE_LINEE = re.compile(r":\d+(?:-\d+)?$")
RE_ESTENSIONE = re.compile(r"\.(py|md|json|yml|yaml|typ|toml|txt|sh|html|css|svg)$")


def _contatore():
    """Importa `contatore_token` dalla cartella dello script, ovunque si lanci."""
    aqui = str(Path(__file__).resolve().parent)
    messo = aqui not in sys.path
    if messo:
        sys.path.insert(0, aqui)
    try:
        import contatore_token
        return contatore_token
    finally:
        if messo:
            sys.path.remove(aqui)


def verdetto_token(n: int) -> dict:
    """Il verdetto di `contatore_token` per N thread (la sua `_stato` e la sua `decidi`, non una copia).

    Qualunque cosa vada storta (modulo, registro o configurazione illeggibili) è ATTENDI: non si azzarda."""
    try:
        ct = _contatore()
        sp, cfg, _, _ = ct._stato(argparse.Namespace(ora=None, config=None, registro=ct.REGISTRO))
        return ct.decidi(sp, cfg, n)
    except Exception as e:  # noqa: BLE001 - il verdetto non deve mai far cadere il coordinatore
        motivo = f"verdetto non calcolabile ({type(e).__name__}: {str(e)[:120]})"
        return {"decisione": "ATTENDI", "k": 0, "richiesti": n, "motivo": motivo, "riga": f"ATTENDI: {motivo}"}


def file_del_nodo(p: dict) -> set[str]:
    """I percorsi che un nodo dichiara: i token fra apici inversi, senza spazi, che sembrano file o cartelle.

    Si leggono titolo, Fonte, Chiusura e Misura; un comando con spazi (`python3 …`) non è un percorso."""
    testo = " ".join([p["titolo"]] + [p["campi"].get(c, "") for c in ("Fonte", "Chiusura", "Misura")])
    trovati = set()
    for t in RE_APICI.findall(testo):
        t = RE_LINEE.sub("", t).rstrip(",.;")
        if t.startswith(("-", "http", "~", "/")) or any(c in t for c in "*<>…=$|"):
            continue
        if ("/" in t or RE_ESTENSIONE.search(t)) and t not in FILE_COMUNI:
            trovati.add(t)
    return trovati


def _si_toccano(a: str, b: str) -> bool:
    """Due percorsi coincidono, o uno è una cartella che contiene l'altro."""
    a, b = a.rstrip("/"), b.rstrip("/")
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")


def _antenati(punti: list[dict], i: str) -> set[str]:
    per_id = {p["id"]: p for p in punti}
    visti: set[str] = set()
    pila = list(dipendenze(per_id[i])) if i in per_id else []
    while pila:
        d = pila.pop()
        if d not in visti:
            visti.add(d)
            if d in per_id:
                pila.extend(dipendenze(per_id[d]))
    return visti


def file_dei_rami(radice: Path) -> tuple[dict[str, set[str]] | None, str]:
    """I file (campo `repo`) dei filoni non fermi di `plans/lavoro-in-corso.json`, per filone; None se non si legge."""
    f = radice / LAVORO
    if not f.is_file():
        return None, f"rami aperti non misurati: {LAVORO.as_posix()} assente"
    try:
        dati = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return None, f"rami aperti non misurati: {LAVORO.as_posix()} illeggibile ({e})"
    out = {fi.get("id", "?"): {x for x in fi.get("repo", []) if isinstance(x, str)}
           for fi in dati.get("filoni", []) if fi.get("stato") != "fermo"}
    return out, f"rami aperti: {sum(1 for v in out.values() if v)} filoni non fermi con file dichiarati in {LAVORO.as_posix()}"


def pronti_per_paralleli(punti: list[dict]) -> tuple[list[dict], list[tuple[str, str]]]:
    """I pronti di `--ordine` (stesso criterio e stesso ordine) divisi in liberi e già presi (nodo `[~]` o con `Thread:`)."""
    liberi, presi = [], []
    for p in sorted(punti, key=chiave_ordine):
        if p["stato"] in (" ", "~") and all(d_ok(punti, d) for d in dipendenze(p)):
            thread = p["campi"].get("Thread", "").strip()
            if p["stato"] == "~" or thread:
                presi.append((p["id"], "già preso" + (f" dal thread «{thread}»" if thread else " (è in corso)")))
            else:
                liberi.append(p)
    return liberi, presi


def scegli_paralleli(punti: list[dict], candidati: list[str], tetto: int,
                     rami: dict[str, set[str]] | None) -> tuple[list[dict], list[tuple[str, str]]]:
    """Dai candidati, nell'ordine dato, sceglie fino a `tetto` nodi senza dipendenze fra loro né file in comune.

    Ritorna (scelti, scartati con il motivo). Si ferma quando il tetto è pieno: i candidati dopo non sono giudicati."""
    per_id = {p["id"]: p for p in punti}
    scelti: list[dict] = []
    scartati: list[tuple[str, str]] = []
    occupati: dict[str, str] = {}  # file -> chi lo tiene
    for filone, files in (rami or {}).items():
        for x in files:
            occupati.setdefault(x, f"ramo aperto «{filone}»")
    for i in candidati:
        if len(scelti) >= tetto:
            break
        p = per_id[i]
        motivo = None
        for s in scelti:
            if s["id"] in _antenati(punti, i):
                motivo = f"dipende da {s['id']}"
            elif i in _antenati(punti, s["id"]):
                motivo = f"{s['id']} dipende da lui, anche indirettamente"
            if motivo:
                break
        if motivo is None:
            for x in sorted(file_del_nodo(p)):
                chi = next((c for f, c in occupati.items() if _si_toccano(x, f)), None)
                if chi:
                    motivo = f"conflitto di file con {chi}: {x}"
                    break
        if motivo:
            scartati.append((i, motivo))
            continue
        scelti.append(p)
        for x in file_del_nodo(p):
            occupati.setdefault(x, p["id"])
    return scelti, scartati


def paralleli(punti: list[dict], n: int, radice: Path, come_json: bool = False) -> int:
    """`--paralleli N`: il verdetto prima, poi la scelta. 0 con almeno un nodo, 3 con ATTENDI o nessun nodo."""
    v = verdetto_token(n)
    rami, nota_rami = file_dei_rami(radice)
    scelti: list[dict] = []
    scartati: list[tuple[str, str]] = []
    esito_vuoto = None
    if v["decisione"] != "AVVIA":
        esito_vuoto = v["riga"] if v["riga"].startswith("ATTENDI") else f"ATTENDI: {v.get('motivo')}"
    else:
        liberi, presi = pronti_per_paralleli(punti)
        scelti, scartati = scegli_paralleli(punti, [p["id"] for p in liberi], min(n, int(v["k"])), rami)
        # i già presi stanno fra i pronti: a tetto pieno si citano quelli che precedono l'ultimo scelto, altrimenti tutti
        pieno = len(scelti) >= min(n, int(v["k"]))
        ultimo = max((chiave_ordine(p) for p in scelti), default=None) if pieno else None
        per_id = {p["id"]: p for p in punti}
        scartati = [(i, m) for i, m in presi if ultimo is None or chiave_ordine(per_id[i]) <= ultimo] + scartati
        if not scelti:
            esito_vuoto = "nessun nodo da avviare insieme: i pronti sono presi, in conflitto o finiti"
    if come_json:
        print(json.dumps({"richiesti": n, "verdetto": {k: v.get(k) for k in ("decisione", "k", "motivo", "riga")},
                          "scelti": [{"id": p["id"], "titolo": p["titolo"]} for p in scelti],
                          "scartati": [{"id": i, "motivo": m} for i, m in scartati],
                          "rami": nota_rami, "esito": esito_vuoto}, ensure_ascii=False, indent=2))
        return 3 if esito_vuoto else 0
    if v["decisione"] != "AVVIA":
        print(esito_vuoto)
        return 3
    print(f"Nodi da avviare insieme (chiesti {n}, tetto {v['k']}):")
    for p in scelti:
        print(f"  {p['id']} [{p['campi'].get('Padre', '?')}] {p['titolo'][:70]}")
    if not scelti:
        print("  nessuno")
    print("Scartati:")
    for i, m in scartati or [("—", "nessuno")]:
        print(f"  {i}: {m}")
    print(nota_rami)
    print(f"File dei nodi: percorsi in apici inversi nel testo; non contano {', '.join(sorted(FILE_COMUNI))}.")
    print(f"Verdetto: {v['riga']}")
    if esito_vuoto:
        print(esito_vuoto)
    return 3 if esito_vuoto else 0


def mermaid(punti: list[dict], ondate: set[str]) -> str:
    per_id = {p["id"]: p for p in punti}
    cls = {"x": "fatto", "~": "incorso", "!": "fermo", " ": "aperto"}
    out = ["graph LR"]
    for o in sorted(ondate):
        out.append(f'  subgraph {o}["Ondata {o}"]')
        for p in punti:
            if radice_ondata(p, per_id, ondate) == o:
                out.append(f'    {p["id"].replace("-", "")}["{p["id"]}"]:::{cls.get(p["stato"], "aperto")}')
        out.append("  end")
    for p in punti:
        for d in dipendenze(p):
            if d in per_id:
                out.append(f'  {d.replace("-", "")} --> {p["id"].replace("-", "")}')
    out += ["  classDef fatto fill:#2e7d32,color:#fff", "  classDef incorso fill:#f9a825",
            "  classDef fermo fill:#c62828,color:#fff", "  classDef aperto fill:#eceff1"]
    return "\n".join(out)


def metriche(punti: list[dict], oggi: dt.date) -> dict:
    n = len(punti)
    per_stato = {nome: 0 for nome in STATI.values()}
    for p in punti:
        per_stato[STATI.get(p["stato"], "?")] = per_stato.get(STATI.get(p["stato"], "?"), 0) + 1
    aperti = [p for p in punti if p["stato"] != "x"]
    eta: list[int] = []
    for p in aperti:
        try:
            eta.append((oggi - dt.date.fromisoformat(p["campi"].get("Dal", ""))).days)
        except ValueError:
            pass
    non_verif = [p["id"] for p in punti if "non verificabile" in p["campi"].get("Misura", "")]
    pronti = [p["id"] for p in aperti if p["stato"] in (" ", "~")
              and all(d_ok(punti, d) for d in dipendenze(p))]
    return {
        "punti": n,
        "per_stato": per_stato,
        "chiusi_percento": round(100 * per_stato["fatto"] / n, 1) if n else 0.0,
        "eta_mediana_giorni": int(statistics.median(eta)) if eta else 0,
        "eta_massima_giorni": max(eta) if eta else 0,
        f"oltre_{SOGLIA_ETA}_giorni": sum(1 for e in eta if e > SOGLIA_ETA),
        "non_verificabili": len(non_verif),
        "non_verificabili_id": non_verif,
        "fermi_id": [p["id"] for p in punti if p["stato"] == "!"],
        "in_corso_id": [p["id"] for p in punti if p["stato"] == "~"],
        "pronti_a_partire_id": pronti,
    }


def d_ok(punti: list[dict], i: str) -> bool:
    return any(p["id"] == i and p["stato"] == "x" for p in punti)


def pr_citate(testo: str) -> set[int]:
    return {int(x) for x in re.findall(r"#(\d+)", testo)}


def deriva(testo: str, github: bool) -> dict:
    citate = pr_citate(testo)
    if github:
        gh = shutil.which("gh")
        if not gh:
            return {"fonte": "gh", "misurata": False, "motivo": "gh assente"}
        try:
            r = subprocess.run(
                [gh, "api", "repos/{owner}/{repo}/pulls?state=open&per_page=100", "--jq", ".[].number"],
                capture_output=True, text=True, timeout=60, cwd=RADICE)
        except (OSError, subprocess.TimeoutExpired) as e:
            return {"fonte": "gh", "misurata": False, "motivo": str(e)}
        if r.returncode != 0:
            return {"fonte": "gh", "misurata": False, "motivo": r.stderr.strip()[:200]}
        aperte = {int(x) for x in r.stdout.split()}
        fonte = "gh"
    else:
        f = RADICE / LAVORO
        if not f.is_file():
            return {"fonte": "lavoro-in-corso.json", "misurata": False, "motivo": "file assente"}
        try:
            dati = json.loads(f.read_text(encoding="utf-8"))
        except ValueError as e:
            return {"fonte": "lavoro-in-corso.json", "misurata": False, "motivo": str(e)}
        aperte = {int(n) for fi in dati.get("filoni", []) for n in fi.get("pr", [])
                  if str(n).isdigit()}
        fonte = "lavoro-in-corso.json"
    return {"fonte": fonte, "misurata": True, "non_citate": sorted(aperte - citate)}


def tabella(m: dict, d: dict, errori: list[str]) -> str:
    s = m["per_stato"]
    righe = [
        f"Piano di ripresa: {m['punti']} punti, {m['chiusi_percento']}% chiusi",
        f"  fatti {s['fatto']} · in corso {s['in corso']} · fermi {s['fermo']} · aperti {s['aperto']}",
        f"  età dei punti non chiusi: mediana {m['eta_mediana_giorni']} g, "
        f"massima {m['eta_massima_giorni']} g, oltre {SOGLIA_ETA} g: {m[f'oltre_{SOGLIA_ETA}_giorni']}",
        f"  non verificabili: {m['non_verificabili']} · fermi su altri: {', '.join(m['fermi_id']) or '—'}",
        f"  pronti a partire: {', '.join(m['pronti_a_partire_id']) or '—'}",
        f"  in corso: {', '.join(m['in_corso_id']) or '—'} (limite {WIP})",
    ]
    if d.get("misurata"):
        nc = d["non_citate"]
        righe.append(f"  deriva ({d['fonte']}): PR aperte non citate nel piano: "
                     + (", ".join(f"#{n}" for n in nc) if nc else "nessuna"))
    else:
        righe.append(f"  deriva: non misurata ({d.get('motivo', '')})")
    if errori:
        righe.append("Registro rotto:")
        righe += [f"  - {e}" for e in errori]
    else:
        righe.append("Registro integro.")
    return "\n".join(righe)


def versioni_milestone(radice: Path) -> set[str] | None:
    """Le versioni di `plans/milestone.json`, o None se il registro non c'è (il campo non si controlla)."""
    f = radice / REGISTRO_MILESTONE
    if not f.is_file():
        return None
    try:
        return {f"v{m['versione']}" for m in json.loads(f.read_text(encoding="utf-8"))["milestone"]}
    except (ValueError, KeyError, TypeError):
        return None


def riepilogo_milestone(punti: list[dict], versioni: set[str], stati: dict[str, dict] | None = None) -> dict:
    """Avanzamento (nodi fatti su nodi della milestone) e prontezza (criteri veri), tenuti separati.

    `stati`: per versione `{"stato", "criteri_veri", "criteri"}` da `milestone_pronte.py --json`;
    senza, la prontezza resta «non misurata» e le eccezioni sulle milestone rilasciate non si vedono.
    """
    stati = stati or {}
    voci = {}
    for v in sorted(versioni, key=lambda x: tuple(int(n) for n in x[1:].split("."))):
        nodi = [p for p in punti if p["campi"].get("Milestone", "").strip() == v]
        fatti = [p for p in nodi if p["stato"] == "x"]
        st = stati.get(v)
        voci[v] = {"nodi": len(nodi), "fatti": len(fatti),
                   "avanzamento": round(100 * len(fatti) / len(nodi), 1) if nodi else None,
                   "stato": st["stato"] if st else "non misurato",
                   "criteri_veri": st["criteri_veri"] if st else None,
                   "criteri": st["criteri"] if st else None,
                   "aperti": [p["id"] for p in nodi if p["stato"] != "x"]}
    eccezioni = []
    for v, voce in voci.items():
        if voce["stato"] == "rilasciata" and voce["aperti"]:
            eccezioni.append(f"{', '.join(voce['aperti'])}: aperti su {v}, già rilasciata (il lavoro nuovo va alla milestone dopo)")
    coll = [p["id"] for p in punti if p["campi"].get("Milestone", "").strip() == MILESTONE_DA_COLLOCARE and p["stato"] != "x"]
    if coll:
        eccezioni.append(f"{', '.join(coll)}: Milestone «{MILESTONE_DA_COLLOCARE}», da collocare")
    senza = [p["id"] for p in punti if not p["campi"].get("Milestone", "").strip() and p["stato"] != "x"]
    if senza:
        eccezioni.append(f"{', '.join(senza)}: senza Milestone")
    continui = sum(1 for p in punti if p["campi"].get("Milestone", "").strip() == MILESTONE_CONTINUO)
    return {"milestone": voci, "continui": continui, "eccezioni": eccezioni}


def tabella_milestone(r: dict) -> str:
    righe = ["| Milestone | Nodi fatti | Avanzamento | Stato | Criteri veri |", "|---|---|---|---|---|"]
    for v, x in r["milestone"].items():
        av = f"{x['avanzamento']}%" if x["avanzamento"] is not None else "—"
        cr = f"{x['criteri_veri']}/{x['criteri']}" if x["criteri"] else "non misurato"
        righe.append(f"| {v} | {x['fatti']}/{x['nodi']} | {av} | {x['stato']} | {cr} |")
    righe.append(f"\nNodi `continuo` (fuori dai rilasci): {r['continui']}")
    righe += [f"ECCEZIONE {e}" for e in r["eccezioni"]]
    return "\n".join(righe)


def avvisi(punti: list[dict]) -> list[str]:
    """Cose da sistemare che non rompono il registro: `--check` le conta e basta."""
    out = []
    senza = [p["id"] for p in punti if p["stato"] in (" ", "~")
             and all(d_ok(punti, d) for d in dipendenze(p)) and not p["campi"].get("Budget")]
    if senza:
        out.append(f"{len(senza)} punti pronti senza Budget (regola 11): {', '.join(senza[:6])}{'…' if len(senza) > 6 else ''}")
    coll = [p["id"] for p in punti if p["stato"] != "x" and p["campi"].get("Milestone", "").strip() == MILESTONE_DA_COLLOCARE]
    if coll:
        out.append(f"{len(coll)} nodi con Milestone «{MILESTONE_DA_COLLOCARE}»: {', '.join(coll[:6])}{'…' if len(coll) > 6 else ''}")
    return out


def titoli_ondate(testo: str) -> dict[str, str]:
    r = {}
    for riga in testo.splitlines():
        m = re.match(r"^## .*Ondata ([A-Z])\s*·\s*(.+)$", riga)
        if m:
            r[m.group(1)] = m.group(2).strip()
    return r


def ramo(punti: list[dict], chiave: str, ondate: set[str]) -> list[str]:
    """Il nodo (o l'ondata) con i figli e le dipendenze dirette: ciò che un thread deve leggere (regola 12)."""
    per_id = {p["id"]: p for p in punti}
    per_ondata = chiave in ondate
    if not per_ondata and chiave not in per_id:
        return [f"«{chiave}» non è un punto né un'ondata"]

    def riga(p: dict) -> str:
        c = p["campi"]
        extra = " · ".join(f"{k}: {c[k]}" for k in ("Padre", "Resp", "Dip", "Budget", "Visto", "Card") if c.get(k))
        return f"[{p['stato']}] {p['id']} {p['titolo']}" + (f"  ({extra})" if extra else "")

    if per_ondata:
        sel = [p for p in punti if radice_ondata(p, per_id, ondate) == chiave]
        return [f"Ondata {chiave}: {len(sel)} punti"] + [riga(p) for p in sel]
    p = per_id[chiave]
    out = [riga(p), "  Chiusura: " + p["campi"].get("Chiusura", ""), "  Misura: " + p["campi"].get("Misura", "")]
    figli = [q for q in punti if q["campi"].get("Padre") == chiave]
    dips = [per_id[d] for d in dipendenze(p) if d in per_id]
    if dips:
        out += ["Dipende da:"] + ["  " + riga(q) for q in dips]
    if figli:
        out += ["Figli:"] + ["  " + riga(q) for q in figli]
    return out


def potatura(punti: list[dict], oggi: dt.date) -> list[str]:
    """Candidati alla potatura mensile: fermi da oltre 30 giorni e titoli quasi uguali (regola 14)."""
    out = []
    for p in punti:
        if p["stato"] == "x":
            continue
        try:
            eta = (oggi - dt.date.fromisoformat(p["campi"].get("Dal", ""))).days
        except ValueError:
            continue
        if eta > SOGLIA_ETA:
            out.append(f"{p['id']} aperto da {eta} giorni: prendilo, chiudilo come superato (con la riga Chiusura) o toglilo con card")
    for i, a in enumerate(punti):
        for b in punti[i + 1:]:
            # i gradini di un canale (testing, stable) hanno titoli uguali per costruzione: ADR-0099
            if a["id"] in dipendenze(b) or b["id"] in dipendenze(a):
                continue
            if difflib.SequenceMatcher(None, a["titolo"].lower(), b["titolo"].lower()).ratio() > 0.85:
                out.append(f"{a['id']} e {b['id']} hanno titoli quasi uguali: duplicati?")
    return out


def lavoro_in_git(n_commit: int = 2000) -> dict[str, tuple[str, str]] | str:
    """Per ogni nodo con un trailer «Nodo: R-nnn», lo SHA e il suo «Chiude:» (sì, no o vuoto).

    Conta solo il trailer: un paragrafo del messaggio (separato da una riga vuota) che comincia con
    «Nodo: R-nnn», non una citazione dentro il testo. Un squash porta i paragrafi di tutti i
    commit: vale ogni paragrafo per conto suo. Se lo stesso nodo ha più trailer, vince «sì».
    Ritorna il motivo come stringa se git non si può leggere."""
    try:
        r = subprocess.run(["git", "log", "--format=%h%x1f%s%x1f%b%x1e", "-n", str(n_commit)], capture_output=True,
                           text=True, timeout=60, cwd=RADICE)
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"non misurato: {e}"
    if r.returncode != 0:
        return f"non misurato: git esce {r.returncode}"
    return trailer_nodi(r.stdout)


def trailer_nodi(grezzo: str) -> dict[str, tuple[str, str]]:
    """Il cuore di `lavoro_in_git`, separato per provarlo senza git: `grezzo` è l'uscita di git log."""
    trovati: dict[str, tuple[str, str]] = {}
    for blocco in grezzo.split("\x1e"):
        parti = blocco.strip().split("\x1f")
        if len(parti) < 3:
            continue
        for par in re.split(r"\n\s*\n", parti[2]):
            m = re.match(r"\W*Nodo:\s*(R-\d+)", par)
            if not m:
                continue
            ch = re.search(r"^\W*Chiude:\s*(s[iì]|no)\s*$", par, re.M | re.I)
            chiude = ("sì" if ch.group(1).lower().startswith("s") else "no") if ch else ""
            prima = trovati.get(m.group(1))
            if prima is None or (chiude == "sì" and prima[1] != "sì"):
                trovati[m.group(1)] = (f"{parti[0]} {parti[1][:60]}", chiude)
    return trovati


def ricostruisci(punti: list[dict]) -> list[str]:
    """Rilegge git: i trailer «Nodo: R-nnn» dicono quali nodi hanno lavoro entrato (regola 15). Non scrive.

    Un nodo non [x] è una differenza solo se un trailer dice «Chiude: sì»: «Chiude: no» è lavoro a
    pezzi e un nodo solo citato nel testo non conta (misurato il 2/12: quattro falsi positivi)."""
    trovati = lavoro_in_git()
    if isinstance(trovati, str):
        return [trovati]
    per_id = {p["id"]: p for p in punti}
    out = []
    for n, (dove, chiude) in sorted(trovati.items()):
        if n in per_id and per_id[n]["stato"] != "x" and chiude == "sì":
            out.append(f"{n} ha una PR «Chiude: sì» in git ({dove}) ma nel piano non è [x]: aggiungi il Visto")
        elif n not in per_id:
            out.append(f"{n} è citato in git ({dove}) e non esiste nel piano")
    for p in punti:
        if p["stato"] == "x":
            m = re.search(r"\b([0-9a-f]{7,40})\b", p["campi"].get("Visto", ""))
            if m:
                rr = subprocess.run(["git", "cat-file", "-e", m.group(1) + "^{commit}"], capture_output=True, cwd=RADICE)
                if rr.returncode != 0:
                    out.append(f"{p['id']}: lo SHA del Visto ({m.group(1)}) non è nella storia di questo clone")
    return out or [f"nessuna differenza fra il piano e la storia ({len(trovati)} nodi con un trailer)"]


def stato(punti: list[dict], ondate: set[str], titoli_o: dict[str, str], titoli: list[str] | None, oggi: dt.date,
          lavoro: dict[str, tuple[str, str]] | None = None) -> str:
    """Lo specchietto: formato stabile, generato, mai scritto a mano (richiesta di Jfs del 2/12)."""
    per_id = {p["id"]: p for p in punti}
    so = stato_ondate(punti, ondate)
    m = metriche(punti, oggi)
    righe = [f"## Stato del piano al {oggi.isoformat()}", "",
             f"{m['punti']} punti · {m['chiusi_percento']}% chiusi · in corso {len(m['in_corso_id'])} · fermi {len(m['fermi_id'])}", "",
             "| Ondata | Titolo | Fatti | % |", "|---|---|---|---|"]
    for o, v in so.items():
        pc = round(100 * v["fatti"] / v["totale"]) if v["totale"] else 0
        righe.append(f"| {o} | {titoli_o.get(o, '')} | {v['fatti']}/{v['totale']} | {pc}% |")
    righe += ["", "In corso:"]
    for p in punti:
        if p["stato"] == "~":
            righe.append(f"- {p['id']} {p['titolo'][:80]} (ondata {radice_ondata(p, per_id, ondate)}, {p['campi'].get('Thread', 'senza thread')})")
    if not m["in_corso_id"]:
        righe.append("- nessuno")
    if titoli is not None:
        righe += ["", "Thread attivi:"]
        for t in titoli:
            nodo = next((p["id"] for p in punti if t.lower() in (p["campi"].get("Thread", "") + " " + p["titolo"]).lower()), "senza nodo")
            righe.append(f"- {t} → {nodo}")
    righe += ["", "Attendono Jfs:"]
    att = [p for p in punti if p["stato"] == "!" and "Jfs" in (p["campi"].get("Resp", "") + p["campi"].get("Chiusura", ""))]
    righe += [f"- {p['id']} {p['campi'].get('Card') or 'senza card'}" for p in att] or ["- nessuno"]
    entrati = con_pr_entrata(punti, lavoro)
    pronti = sorted((per_id[i] for i in m["pronti_a_partire_id"] if per_id[i]["stato"] == " " and i not in entrati), key=chiave_ordine)
    righe += ["", "Prossimi pronti: " + (", ".join(p["id"] for p in pronti[:6]) or "—")]
    visto = sorted(i for i in entrati if i in m["pronti_a_partire_id"] and per_id[i]["stato"] == " ")
    if visto:
        righe.append("Pronti ma con una PR già su main, serve il Visto (`--rientro`): " + ", ".join(visto))
    if lavoro is None:
        righe.append("Git non letto: i nodi con una PR già su main non sono esclusi dai pronti.")
    return "\n".join(righe)


INIZIO, FINE = "<!-- piano:inizio -->", "<!-- piano:fine -->"


def _corto(t: str, n: int = 26) -> str:
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "…"


def spento() -> bool:
    """Interruttore di emergenza: `PIANO_RIPRESA_OFF=1` o il file `.piano-off` (ignorato da git) spengono l'hook."""
    return os.environ.get("PIANO_RIPRESA_OFF") == "1" or (RADICE / ".piano-off").exists()


def esegui_hook(grezzo: str, cwd: Path | None = None) -> int:
    """PreToolUse su Bash: un `git push` con commit senza «Nodo:» si ferma (regola 8). 0 passa, 2 blocca."""
    if spento():
        return 0
    try:
        cmd = json.loads(grezzo).get("tool_input", {}).get("command", "")
        if comando_corpo_pr(cmd):
            corpo = corpo_del_comando(cmd, cwd or Path.cwd())
            mancano = sezioni_mancanti(corpo) if corpo is not None else []
            if mancano:
                print("piano_ripresa: il corpo della PR non ha il riassunto leggibile (R-158): " + "; ".join(mancano)
                      + ". Completalo prima di mandarlo: `python3 scripts/piano_ripresa.py --bozza-corpo` scrive la bozza "
                      "dal diff, dalla riga del CHANGELOG e dalla voce MS; il modello è .github/pull_request_template.md.",
                      file=sys.stderr)
                return 2
            return 0
        if not re.search(r"(^|[;&|]\s*)git\s+push\b", cmd):
            return 0
        d = cwd or RADICE
        ramo_ = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True, cwd=d,
                               timeout=10).stdout.strip()
        if ramo_ in ("main", "HEAD", "") or ramo_.startswith("campaign-group"):
            return 0
        log = subprocess.run(["git", "log", "origin/main..HEAD", "--format=%B%x1e"], capture_output=True, text=True,
                             cwd=d, timeout=20)
        if log.returncode != 0 or not log.stdout.strip():
            return 0
        senza = [b for b in log.stdout.split("\x1e") if b.strip() and not RE_NODO.search(b)]
        if len(senza) == len([b for b in log.stdout.split("\x1e") if b.strip()]):
            print("piano_ripresa: nessun commit di questo ramo ha la riga «Nodo: R-nnn». Aggiungila in fondo al messaggio "
                  "(«Nodo: nuovo» se il lavoro non c'è nel piano, «Nodo: nessuno (motivo)» se non ne ha bisogno): "
                  "`python3 scripts/piano_ripresa.py --ordine` dice dove agganciarti.", file=sys.stderr)
            return 2
    except Exception as e:  # noqa: BLE001 — un hook rotto non ferma il lavoro
        print(f"piano_ripresa: errore interno dell'hook ({e}), push lasciato passare", file=sys.stderr)
    return 0


def cruscotto(punti: list[dict], ondate: set[str], titoli_o: dict[str, str], oggi: dt.date) -> str:
    """Il blocco del README: un diagramma Mermaid per ondata e la tabella, tutto dal registro."""
    so = stato_ondate(punti, ondate)
    m = metriche(punti, oggi)
    cls = {"fatta": "fatto", "iniziata": "incorso", "aperta": "aperto"}
    righe = [INIZIO, f"Registro del lavoro rimasto: {m['punti']} punti, {m['chiusi_percento']}% chiusi "
             f"([piano](plans/PIANO-RIPRESA-ORCHESTRATA.md), generato da `scripts/piano_ripresa.py --cruscotto`).", "",
             "```mermaid", "graph LR"]
    for o, v in so.items():
        righe.append(f'  {o}["{o} · {_corto(titoli_o.get(o, ""))}<br/>{v["fatti"]}/{v["totale"]}"]:::{cls[v["stato"]]}')
    righe += ["  classDef fatto fill:#2e7d32,color:#fff", "  classDef incorso fill:#f9a825", "  classDef aperto fill:#eceff1,color:#000",
              "```", "", "| Ondata | Fatti | Stato |", "|---|---|---|"]
    righe += [f"| {o} · {titoli_o.get(o, '')} | {v['fatti']}/{v['totale']} | {v['stato']} |" for o, v in so.items()]
    righe.append(FINE)
    return "\n".join(righe)


def sostituisci_blocco(testo: str, blocco: str) -> str | None:
    i, j = testo.find(INIZIO), testo.find(FINE)
    if i < 0 or j < 0:
        return None
    return testo[:i] + blocco + testo[j + len(FINE):]


RE_NODO = re.compile(r"^[ \t]*Nodo:\s*(R-\d+|nuovo|nessuno\b.*)\s*$", re.M)


def nodo_dichiarato(testo: str) -> str | None:
    m = RE_NODO.search(testo)
    return m.group(1).strip() if m else None


RE_CHIUDE = re.compile(r"^Chiude:\s*(s[iì]|no)\s*$", re.M | re.I)


def chiude_mancante(testo: str) -> str | None:
    """Una PR che dichiara un nodo R-nnn dice anche se lo chiude: senza «Chiude:» il Visto non parte e nessuno lo sa."""
    n = nodo_dichiarato(testo)
    if n and re.fullmatch(r"R-\d+", n) and not RE_CHIUDE.search(testo):
        return (f"«Nodo: {n}» senza «Chiude:». Aggiungi «Chiude: sì» se il merge chiude {n} (parte il Visto), "
                f"altrimenti «Chiude: no».")
    return None


# R-158 (Jfs, 5/12): in testa al corpo il riassunto per chi non legge il diff, con le sezioni del
# modello .github/pull_request_template.md. Fonti: il modello delle PR di GitHub e Google
# eng-practices, «Writing good CL descriptions» (che cosa cambia, perché, contesto, limiti).
SEZIONI_PR = ("Cosa fa", "Perché", "Parte del progetto", "Come si verifica", "Rischi e limiti")
RE_TITOLO_PR = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$")
RE_COMMENTO_HTML = re.compile(r"<!--.*?-->", re.S)


def _chiave_sezione(titolo: str) -> str:
    return titolo.strip().rstrip(":").lower().replace("perche", "perché")


RE_API_PULLS = re.compile(r"^(/?repos/[^/\s]+/[^/\s]+/)?pulls(/\d+)?/?$")


def comando_corpo_pr(cmd: str) -> bool:
    """Un comando che crea una PR o ne riscrive il corpo: `gh pr create|edit`, o `gh api` su `.../pulls[/N]` con il campo body."""
    if re.search(r"\bgh\s+pr\s+(create|edit)\b", cmd):
        return True
    return bool(re.search(r"\bgh\s+api\b", cmd) and re.search(r"\bbody=", cmd)
                and any(RE_API_PULLS.match(t) for t in re.split(r"\s+", cmd)))


def corpo_del_comando(cmd: str, cwd: Path) -> str | None:
    """Il corpo che il comando sta per mandare, se si legge senza eseguire niente; None se non si legge (allora passa)."""
    import shlex
    try:
        tok = shlex.split(cmd)
    except ValueError:
        return None
    pr = bool(re.search(r"\bgh\s+pr\b", cmd))

    def leggi(f: str) -> str | None:
        if f in ("-", "") or "$" in f:
            return None
        q = Path(f) if Path(f).is_absolute() else cwd / f
        return q.read_text(encoding="utf-8") if q.is_file() else None

    for i, t in enumerate(tok):
        nxt = tok[i + 1] if i + 1 < len(tok) else None
        if pr and t in ("--body", "-b") and nxt is not None:
            return None if "$" in nxt else nxt
        if pr and t in ("--body-file", "-F") and nxt:
            return leggi(nxt)
        if pr and t.startswith("--body="):
            return None if "$" in t else t[7:]
        if pr and t.startswith("--body-file="):
            return leggi(t[12:])
        if not pr and t in ("-f", "-F", "--field", "--raw-field") and nxt and nxt.startswith("body="):
            v = nxt[5:]
            if t in ("-F", "--field") and v.startswith("@"):
                return leggi(v[1:])
            return None if "$" in v else v
    return None


AREE_PR = (("scripts/", "script e controlli"), (".github/", "CI di GitHub"), ("plans/", "piano e archivio dei piani"),
           ("docs/", "documentazione"), ("skills/", "skill"), (".claude/", "configurazione di Claude Code e agenti"),
           ("Bestiario/", "Bestiario"), ("campaign/", "campagna e stato"), ("converters/", "convertitori"))


def bozza_corpo(d: Path, base: str = "origin/main") -> str:
    """La bozza del corpo dal ramo: Cosa fa dalla riga del CHANGELOG, Perché dalla voce MS, Parte del progetto dai file.

    Come si verifica e Rischi e limiti restano commenti: li scrive chi ha fatto il lavoro, e finché sono vuoti
    `--sezioni-in` e l'hook non lasciano passare il corpo."""
    def git(*a: str) -> str:
        r = subprocess.run(["git", *a], capture_output=True, text=True, cwd=d, timeout=30)
        return r.stdout if r.returncode == 0 else ""

    def aggiunte(f: str) -> list[str]:
        return [x[1:].strip() for x in git("diff", f"{base}...HEAD", "--", f).splitlines()
                if x.startswith("+") and not x.startswith("+++") and x[1:].strip()]

    file_ = [x for x in git("diff", "--name-only", f"{base}...HEAD").splitlines() if x]
    conta: dict[str, int] = {}
    for f in file_:
        area = next((n for pre, n in AREE_PR if f.startswith(pre)), None)
        if area is None:
            area = "arco o modulo " + f.split("/")[0] if "/" in f and f[:2].isdigit() else ("radice del repo" if "/" not in f else f.split("/")[0])
        conta[area] = conta.get(area, 0) + 1
    def _testo(x):
        # una riga di tabella del CHANGELOG (| data | piano | cosa | file | note |) dà solo la colonna «cosa»
        celle = [c.strip() for c in x.strip().strip("|").split("|")]
        return celle[2] if x.startswith("|") and len(celle) >= 3 else x.lstrip("-* ").strip()
    cosa = [_testo(x) for x in aggiunte("plans/CHANGELOG.md") if x.startswith(("-", "*", "|"))]
    ms = aggiunte("plans/MEMORIA-STORICA.md")
    ms_id = next((m.group(0) for x in ms for m in [re.search(r"MS-\d{4}", x)] if m), "MS-NNNN")
    origine = [re.sub(r"^-\s*\*\*Origine:\*\*\s*", "", x) for x in ms if x.startswith("- **Origine:**")]
    perche = origine[0] if origine else next((x for x in ms if not x.startswith(("#", "- **")) and len(x) > 40), "")
    log = git("log", f"{base}..HEAD", "--format=%B%x1e")
    nodo = nodo_dichiarato(log) or "R-nnn"
    m_ch = RE_CHIUDE.search(log)
    chi = "sì" if m_ch and m_ch.group(1).lower().startswith("s") else "no"
    nota = "<!-- bozza da --bozza-corpo: rileggi e riscrivi in parole chiare -->"
    righe = ["## Cosa fa", "", nota, "\n".join(cosa) if cosa else "<!-- nessuna riga nuova nel CHANGELOG: scrivi che cosa cambia -->", "",
             "## Perché", "", perche or "<!-- nessuna voce MS nuova: scrivi il problema e la richiesta -->", "",
             "## Parte del progetto", "",
             "\n".join(f"- {a}: {n} file" for a, n in sorted(conta.items(), key=lambda x: -x[1])) or "<!-- nessun file cambiato -->", "",
             "## Come si verifica", "", "<!-- i comandi e la misura prima e dopo; «non eseguito» per ciò che non è girato -->", "",
             "## Rischi e limiti", "", "<!-- cosa può rompersi, cosa resta fuori, come si torna indietro -->", "",
             "---", "", f"Nodo: {nodo}", f"Chiude: {chi}", f"MS: {ms_id}"]
    return "\n".join(righe) + "\n"


RE_RECINTO = re.compile(r"^ {0,3}(`{3,}(?=[^`]*$)|~{3,})")  # CommonMark: l'info string di un recinto a backtick non ha backtick


def _senza_codice(testo: str) -> str:
    """Toglie i blocchi di codice recintati (``` o ~~~): un titolo o un testo lì dentro non è del riassunto."""
    out, aperto = [], None
    for riga in testo.splitlines():
        m = RE_RECINTO.match(riga)
        if aperto is None:
            if m:
                aperto = m.group(1)
                continue
            out.append(riga)
        elif m and m.group(1)[0] == aperto[0] and len(m.group(1)) >= len(aperto) and riga.strip() == m.group(1):
            aperto = None
    return "\n".join(out)


def sezioni_mancanti(testo: str) -> list[str]:
    """Le sezioni del riassunto che il corpo non ha, o che ha vuote (solo il commento del modello), o che non stanno in testa.

    Una sezione finisce al titolo seguente, a una riga «---» o alla prima riga tecnica (Nodo:, Chiude:, MS:).
    Le cinque sezioni vengono per prime, nell'ordine del modello: prima ammettono solo righe vuote, commenti
    HTML e la riga in corsivo d'attribuzione dei thread (`_Requested by ..._`). Il codice recintato non conta."""
    testo = RE_COMMENTO_HTML.sub("", _senza_codice(testo or ""))
    corpi: dict[str, list[str]] = {}
    attuale = None
    eventi: list[tuple[str, str]] = []  # (tipo, chiave o riga) di ciò che precede il riassunto completo
    for riga in testo.splitlines():
        m = RE_TITOLO_PR.match(riga)
        if (m and riga.lstrip().startswith("###") and attuale is not None
                and _chiave_sezione(m.group(1)) not in {_chiave_sezione(s) for s in SEZIONI_PR}):
            corpi[attuale].append(riga)  # un sottotitolo dentro una sezione ne è il contenuto
            continue
        if m:
            attuale = _chiave_sezione(m.group(1))
            corpi.setdefault(attuale, [])
            eventi.append(("titolo", m.group(1).strip()))
            continue
        tecnica = riga.strip() == "---" or re.match(r"^(Nodo|Chiude|MS):", riga)
        if tecnica:
            attuale = None
            eventi.append(("riga", riga.strip()))
            continue
        if attuale is not None and riga.strip():
            corpi[attuale].append(riga)
        elif attuale is None and riga.strip() and not eventi:
            s = riga.strip()
            if not (len(s) > 1 and s.startswith("_") and s.endswith("_")):
                eventi.append(("riga", s))
    out = []
    for s in SEZIONI_PR:
        k = _chiave_sezione(s)
        if k not in corpi:
            out.append(f"manca «## {s}»")
        elif not corpi[k]:
            out.append(f"«## {s}» è vuota")
    attese = [s for s in SEZIONI_PR if _chiave_sezione(s) in corpi]
    for tipo, val in eventi:
        if not attese:
            break
        if tipo == "titolo" and _chiave_sezione(val) == _chiave_sezione(attese[0]):
            attese.pop(0)
            continue
        if tipo == "titolo" and _chiave_sezione(val) in {_chiave_sezione(x) for x in SEZIONI_PR}:
            nome = next(x for x in SEZIONI_PR if _chiave_sezione(x) == _chiave_sezione(val))
            if nome in attese:
                out.append(f"«## {nome}» viene prima di «## {attese[0]}»: l'ordine è quello del modello")
            break
        prima = f"## {val}" if tipo == "titolo" else val
        if len(attese) < len([s for s in SEZIONI_PR if _chiave_sezione(s) in corpi]):
            out.append(f"fra le sezioni del riassunto c'è «{prima}», prima di «## {attese[0]}»: vanno di seguito")
        else:
            out.append(f"le sezioni del riassunto non sono in testa: prima c'è «{prima}»")
        break
    return out


def _senza_ordine(campi: dict) -> dict:
    """Ordine (regola 19), Card (puntatore alla decisione di Jfs, regola 9) e Milestone (a quale rilascio punta
    il nodo, ADR-0177) non sono il contenuto del nodo: cambiarli non lo tocca. Sono la collocazione del nodo
    nel piano, decisa da chi lo ordina, e una migrazione di collocazione tocca tutti i nodi insieme."""
    return {k: v for k, v in campi.items() if k not in ("Ordine", "Card", "Milestone")}


def _contenuto(p: dict) -> tuple:
    return (p["stato"], p["titolo"], _senza_ordine(p["campi"]))


def diff_nodo(base: str, testa: str, nodo: str, main: str | None = None) -> list[str]:
    """La PR tocca solo il proprio nodo (regola 10): confronta i punti letti da base e testa.

    Con `main` (il piano di main, ADR-0169) un nodo che nella testa è uguale alla sua copia su main
    è arrivato da main e non è della PR: è il caso del riallineo del ramo di gruppo."""
    a = {p["id"]: p for p in leggi(base)}
    b = {p["id"]: p for p in leggi(testa)}
    m = {p["id"]: p for p in leggi(main)} if main is not None else None
    out = []
    for i in sorted(set(a) | set(b)):
        if i == nodo:
            continue
        if m is not None and ((i in b and i in m and _contenuto(b[i]) == _contenuto(m[i])) or (i not in b and i not in m)):
            continue
        if i in a and i not in b:
            out.append(f"{i} tolto dal piano ma la PR dichiara {nodo}")
        elif i in a and _contenuto(a[i]) != _contenuto(b[i]):
            out.append(f"{i} cambiato ma la PR dichiara {nodo}")
    if nodo in ("nuovo", "nessuno") or nodo.startswith("nessuno"):
        out = [x for x in out if "cambiato" in x or "tolto" in x]
    return out


def metti_visto(testo: str, nodo: str, pr: str, sha: str, oggi: dt.date, chi: str) -> str | None:
    """Scrive la casella [x] e il Visto sul nodo. Chi la chiama (l'action al merge) è l'unico a scrivere il piano."""
    righe = testo.split("\n")
    for k, r in enumerate(righe):
        m = RE_PUNTO.match(r)
        if m and m.group(2) == nodo:
            righe[k] = re.sub(r"^- \[.\]", "- [x]", r)
            j = k + 1
            while j < len(righe) and righe[j].startswith("  - "):
                if righe[j].startswith("  - Padre:"):
                    righe[j] = re.sub(r" · Visto: .*$", "", righe[j]) + f" · Visto: #{pr} · {sha[:8]} · {oggi.isoformat()} · {chi}"
                    return "\n".join(righe)
                j += 1
            return None
    return None


def misura_mensile(punti: list[dict], oggi: dt.date, titoli: list[str] | None) -> str:
    """La riga del mese per il CHANGELOG: pezzi persi e punti oltre soglia (regola 16)."""
    persi = rientri(punti, oggi, {"misurata": False}, titoli)
    scaduti = sum(1 for x in potatura(punti, oggi) if "giorni" in x)
    return f"{oggi.strftime('%Y-%m')} · pezzi persi emersi dalla riconciliazione: {len(persi)} · punti oltre {SOGLIA_ETA} giorni: {scaduti} · punti: {len(punti)}"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--piano", default=str(PIANO))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--github", action="store_true")
    ap.add_argument("--mermaid", action="store_true", help="stampa il grafo in Mermaid")
    ap.add_argument("--ordine", action="store_true", help="l'ordine con cui riprendere i punti e le card che attendono Jfs")
    ap.add_argument("--paralleli", type=int, default=None, metavar="N", help="fino a N nodi da avviare insieme, col tetto di contatore_token")
    ap.add_argument("--hook", action="store_true", help="evento PreToolUse su stdin: ferma un push senza «Nodo:»")
    ap.add_argument("--ramo", default=None, help="legge solo un nodo (R-nnn) o un'ondata (lettera)")
    ap.add_argument("--potatura", action="store_true", help="candidati alla potatura mensile")
    ap.add_argument("--ricostruisci", action="store_true", help="confronta il piano con git (non scrive)")
    ap.add_argument("--stato", action="store_true", help="lo specchietto di stato, in markdown")
    ap.add_argument("--milestone", action="store_true",
                    help="avanzamento per milestone (nodi fatti su totali) e le eccezioni; con --json, in JSON (ADR-0177)")
    ap.add_argument("--stati", default=None, metavar="FILE",
                    help="con --milestone: l'uscita di `milestone_pronte.py --json`, per prontezza e milestone rilasciate")
    ap.add_argument("--cruscotto", action="store_true", help="il blocco del README")
    ap.add_argument("--aggiorna-readme", action="store_true", help="riscrive il blocco del README")
    ap.add_argument("--check-readme", action="store_true", help="esce 1 se il blocco del README non è allineato")
    ap.add_argument("--misura-mensile", action="store_true", help="la riga del mese per il CHANGELOG")
    ap.add_argument("--chiude-in", default=None, metavar="FILE", help="controlla che un «Nodo: R-nnn» abbia «Chiude: sì|no»")
    ap.add_argument("--bozza-corpo", nargs="?", const="origin/main", default=None, metavar="BASE",
                    help="la bozza del corpo della PR dal ramo corrente rispetto a BASE (origin/main): R-158")
    ap.add_argument("--sezioni-in", default=None, metavar="FILE",
                    help="controlla che il corpo della PR abbia il riassunto leggibile (Cosa fa, Perché, Parte del progetto, Come si verifica, Rischi e limiti)")
    ap.add_argument("--nodo-in", default=None, metavar="FILE", help="controlla che il testo dichiari «Nodo:»")
    ap.add_argument("--diff-nodo", nargs=3, metavar=("BASE", "TESTA", "NODO"), help="file base e testa del piano e nodo dichiarato")
    ap.add_argument("--main", default=None, metavar="FILE",
                    help="con --diff-nodo: il piano di main; i nodi uguali a main sono arrivati da lì (riallineo, ADR-0169)")
    ap.add_argument("--visto", nargs=4, metavar=("NODO", "PR", "SHA", "CHI"), help="scrive [x] e Visto sul nodo (l'action al merge)")
    ap.add_argument("--promozioni", action="store_true", help="chi può salire di canale e perché no (ADR-0099)")
    ap.add_argument("--proponi", default=None, metavar="NODO", help="scrive Promozione: oggi sul nodo pronto (la PR di promozione)")
    ap.add_argument("--corse", type=int, default=None, help="corse verdi su main, per la promozione a stable")
    ap.add_argument("--blocchi", default="", help="nodi con un 🔴, un bug o una misura peggiore, separati da virgola")
    ap.add_argument("--rientro", action="store_true", help="elenca le deviazioni e come riportarle nel piano")
    ap.add_argument("--thread", default=None, help="JSON con i titoli dei thread aperti")
    ap.add_argument("--thread-fonti", default=None,
                    help="JSON {titolo: fonte} o uscita della sveglia: i thread col nodo nel corpo di una PR o nella coda")
    ap.add_argument("--oggi", default=None, help="AAAA-MM-GG, per misure ripetibili")
    ap.add_argument("--radice", default=None, help="radice del repo (per i test)")
    a = ap.parse_args(argv)
    if a.hook:
        return esegui_hook(sys.stdin.read(), Path.cwd())
    global RADICE
    if a.radice:
        RADICE = Path(a.radice).resolve()
    f = RADICE / a.piano
    if not f.is_file():
        print(f"piano_ripresa: {a.piano} non esiste", file=sys.stderr)
        return 2
    try:
        oggi = dt.date.fromisoformat(a.oggi) if a.oggi else dt.date.today()
    except ValueError:
        print("piano_ripresa: --oggi vuole AAAA-MM-GG", file=sys.stderr)
        return 2
    testo = f.read_text(encoding="utf-8")
    punti = leggi(testo)
    ondate = ondate_del_testo(testo)
    versioni = versioni_milestone(RADICE)
    errori = controlla(punti, ondate or None, versioni)
    m_schema = re.search(r"^\*\*Schema\*\*: (\d+)", testo, re.M)
    if not m_schema:
        errori.append(f"manca la riga «**Schema**: {SCHEMA}» nell'intestazione del piano")
    elif int(m_schema.group(1)) != SCHEMA:
        errori.append(f"Schema {m_schema.group(1)} del piano, lo script conosce {SCHEMA}: serve la migrazione")
    titoli = None
    if a.thread:
        try:
            titoli = json.loads(Path(a.thread).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            print(f"piano_ripresa: --thread illeggibile: {e}", file=sys.stderr)
            return 2
        if not isinstance(titoli, list) or not all(isinstance(t, str) for t in titoli):
            print("piano_ripresa: --thread vuole un elenco JSON di titoli (stringhe)", file=sys.stderr)
            return 2
        fonti = None
        if a.thread_fonti:
            try:
                fonti = fonti_thread(json.loads(Path(a.thread_fonti).read_text(encoding="utf-8")))
            except (OSError, ValueError) as e:
                print(f"piano_ripresa: --thread-fonti illeggibile: {e}", file=sys.stderr)
                return 2
            if fonti is None:
                print("piano_ripresa: --thread-fonti vuole {titolo: fonte} o l'uscita JSON della sveglia", file=sys.stderr)
                return 2
        errori += [f"thread non agganciato: «{t}»" for t in thread_non_agganciati(titoli, punti, fonti)]
    if not punti:
        errori.append("nessun punto letto")
    if a.chiude_in:
        m = chiude_mancante(Path(a.chiude_in).read_text(encoding="utf-8") if a.chiude_in != "-" else sys.stdin.read())
        print(m or "la riga «Chiude:» c'è, o il nodo non è un R-nnn")
        return 1 if m else 0
    if a.bozza_corpo:
        print(bozza_corpo(Path.cwd(), a.bozza_corpo), end="")
        return 0
    if a.sezioni_in:
        m = sezioni_mancanti(Path(a.sezioni_in).read_text(encoding="utf-8") if a.sezioni_in != "-" else sys.stdin.read())
        for x in m:
            print(x)
        if m:
            print("Il modello è .github/pull_request_template.md: in testa il riassunto per una persona, sotto Nodo, Chiude e MS.")
        else:
            print("il riassunto c'è: le cinque sezioni sono piene")
        return 1 if m else 0
    if a.nodo_in:
        n = nodo_dichiarato(Path(a.nodo_in).read_text(encoding="utf-8") if a.nodo_in != "-" else sys.stdin.read())
        if not n:
            print("manca la riga «Nodo: R-nnn» (o «Nodo: nuovo», o «Nodo: nessuno (motivo)»). Cerca il tuo nodo con "
                  "`python3 scripts/piano_ripresa.py --ordine`; se il lavoro è nuovo, aggiungi il punto sotto il suo padre.")
            return 1
        if re.fullmatch(r"R-\d+", n) and n not in {p["id"] for p in punti}:
            print(f"{n} non esiste nel piano")
            return 1
        print(f"nodo dichiarato: {n}")
        return 0
    if a.diff_nodo:
        base, testa, nodo = a.diff_nodo
        su_main = Path(a.main).read_text(encoding="utf-8") if a.main else None
        err = diff_nodo(Path(base).read_text(encoding="utf-8"), Path(testa).read_text(encoding="utf-8"), nodo, su_main)
        print("\n".join(err) if err else f"la PR tocca solo {nodo}")
        return 1 if err else 0
    if a.visto:
        nodo, pr, sha, chi = a.visto
        per = {q["id"]: q for q in punti}
        if nodo in per:
            attese = [d for d in dipendenze(per[nodo]) if d in per and not d_ok(punti, d)]
            if attese:
                # un Visto fuori ordine non è un errore: aspetta la dipendenza, main non diventa rosso
                print(f"{nodo} in attesa di {', '.join(attese)}: il Visto non è scritto")
                return 3
        nuovo = metti_visto(testo, nodo, pr, sha, oggi, chi)
        if nuovo is None:
            print(f"piano_ripresa: {nodo} non trovato", file=sys.stderr)
            return 2
        f.write_text(nuovo, encoding="utf-8")
        print(f"{nodo} è [x] con Visto #{pr}")
        return 0
    if a.promozioni or a.proponi:
        r = promozioni(punti, oggi, a.corse, {x.strip() for x in a.blocchi.split(",") if x.strip()})
        if a.proponi:
            q = [x for x in r if x["nodo"] == a.proponi and x["pronto"]]
            nuovo = metti_promozione(testo, a.proponi, oggi) if q else None
            if nuovo is None:
                print(f"piano_ripresa: {a.proponi} non è pronto a salire", file=sys.stderr)
                return 1
            f.write_text(nuovo, encoding="utf-8")
            print(f"{a.proponi}: promozione {q[0]['da']} → {q[0]['a']} proposta")
            return 0
        for x in r:
            esito = "PRONTO" if x["pronto"] else "fermo"
            print(f"{x['nodo']} {x['da']} → {x['a']}: {esito}" + ("" if x["pronto"] else " · " + "; ".join(x["motivi"])))
        return 0
    if a.ramo:
        print("\n".join(ramo(punti, a.ramo, ondate)))
        return 0
    if a.potatura:
        r = potatura(punti, oggi)
        print("\n".join(f"- {x}" for x in r) if r else "Nessun candidato alla potatura.")
        return 0
    if a.ricostruisci:
        print("\n".join(ricostruisci(punti)))
        return 0
    if a.stato:
        lav = lavoro_in_git()
        print(stato(punti, ondate, titoli_ondate(testo), titoli, oggi, lav if isinstance(lav, dict) else None))
        return 0
    if a.misura_mensile:
        print(misura_mensile(punti, oggi, titoli))
        return 0
    if a.cruscotto or a.aggiorna_readme or a.check_readme:
        blocco = cruscotto(punti, ondate, titoli_ondate(testo), oggi)
        if a.cruscotto:
            print(blocco)
            return 0
        rf = RADICE / "README.md"
        nuovo = sostituisci_blocco(rf.read_text(encoding="utf-8"), blocco)
        if nuovo is None:
            print(f"piano_ripresa: nel README mancano i marcatori {INIZIO} e {FINE}", file=sys.stderr)
            return 2
        if a.aggiorna_readme:
            rf.write_text(nuovo, encoding="utf-8")
            print("README aggiornato")
            return 0
        if nuovo != rf.read_text(encoding="utf-8"):
            print("il blocco del piano nel README non è allineato: python3 scripts/piano_ripresa.py --aggiorna-readme")
            return 1
        print("README allineato")
        return 0
    if a.paralleli is not None:
        if a.paralleli < 1:
            print("piano_ripresa: --paralleli vuole N almeno 1", file=sys.stderr)
            return 2
        if a.check and errori:
            print("piano_ripresa: registro rotto, niente da avviare (python3 scripts/piano_ripresa.py --check)")
            return 1
        return paralleli(punti, a.paralleli, RADICE, a.json)
    if a.ordine:
        lav = lavoro_in_git()
        print("\n".join(ordine(punti, lav if isinstance(lav, dict) else None)))
        return 1 if (a.check and errori) else 0
    if a.rientro:
        lav = lavoro_in_git()
        r = rientri(punti, oggi, deriva(testo, a.github), titoli, lav if isinstance(lav, dict) else None)
        print("\n".join(f"- {x}" for x in r) if r else "Nessuna deviazione: ogni lavoro ha il suo nodo.")
        return 1 if a.check and errori else 0
    if a.milestone:
        stati = None
        if a.stati:
            try:
                dati = json.loads(Path(a.stati).read_text(encoding="utf-8"))
                stati = {f"v{x['versione']}": {"stato": x["stato"], "criteri": len(x["criteri"]),
                                               "criteri_veri": sum(1 for c in x["criteri"] if c["vero"])}
                         for x in dati["milestone"]}
            except (OSError, ValueError, KeyError, TypeError) as e:
                print(f"piano_ripresa: --stati illeggibile: {e}", file=sys.stderr)
                return 2
        if versioni is None:
            print("piano_ripresa: manca plans/milestone.json", file=sys.stderr)
            return 2
        r = riepilogo_milestone(punti, versioni, stati)
        print(json.dumps(r, ensure_ascii=False, indent=2) if a.json else tabella_milestone(r))
        return 1 if a.check and (errori or r["eccezioni"]) else 0
    if a.mermaid:
        print(mermaid(punti, ondate))
        return 1 if a.check and errori else 0
    if a.check:
        for e in errori:
            print(f"ERRORE {e}")
        av = avvisi(punti)
        print("piano_ripresa: " + ("rotto" if errori else f"integro, {len(punti)} punti")
              + (f" · avvisi: {len(av)}" if av else ""))
        for x in av:
            print(f"AVVISO {x}")
        return 1 if errori else 0
    m = metriche(punti, oggi)
    d = deriva(testo, a.github)
    if a.json:
        print(json.dumps({"metriche": m, "ondate": stato_ondate(punti, ondate), "deriva": d, "errori": errori,
                          "punti": [{"id": p["id"], "stato": STATI.get(p["stato"], "?"),
                                     "titolo": p["titolo"], **p["campi"]} for p in punti]},
                         ensure_ascii=False, indent=2))
    else:
        print(tabella(m, d, errori))
    return 0


if __name__ == "__main__":
    sys.exit(main())
