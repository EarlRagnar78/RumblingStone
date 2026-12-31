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
    python3 scripts/piano_ripresa.py --appesi [--check]   # piani senza nodo e nodi provati senza Visto
    python3 scripts/piano_ripresa.py --diff-nodo BASE TESTA R-410 --corpo FILE   # lotto di Visti

`--appesi` e il lotto di Visti **eseguono i comandi dei criteri** (ADR-0161). `--appesi --check` esce 1 se
restano nodi coi criteri veri, PR unita, senza Visto e senza «Resta-aperto: motivo»; 2 se git non si legge.

Senza `--github` la deriva si legge da `plans/lavoro-in-corso.json` (PR dei
filoni). Con `gh` assente o in errore dice «non misurato» e non cambia l'uscita.

Il registro è un **DAG a due livelli** (ADR-0161, regola 8). Ogni punto ha
`Padre:` (una ondata A-H o un altro punto): è l'albero che dice dove sta.
`Dip:` sono gli archi fra punti: possono attraversare i rami, mai chiudersi in
un ciclo. Un punto `x` vale solo con `Visto: #PR o SHA · data · chi` (la prova).
Lo stato di una ondata si calcola dai figli; non si scrive. Un thread entra nel
piano col campo `Thread:` di un punto: `--thread FILE` (il `thread.tsv` di R-140,
o un elenco JSON dei titoli) rifiuta i thread non agganciati; `--thread-fonti FILE.json` (con `--check`: uscita della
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

    python3 scripts/piano_ripresa.py --colloca "testo della richiesta" [--json]   # dove entra una richiesta nuova (R-139)
    python3 scripts/piano_ripresa.py --colloca-misura [--serie titolo|chiusura15] [--solo-dal AAAA-MM-GG]   # quanto ci azzecca, sul piano stesso
    python3 scripts/piano_ripresa.py --colloca ... --colloca-modo auto|base|completo

`--colloca` ha due modi e dichiara sempre quello usato (nella prima riga del testo e nel campo `modo` del `--json`).

Modo base, solo stdlib: due voti, Okapi BM25 (i tre nodi più vicini votano l'ondata) e Complement Naive Bayes (alpha 1,
TF-IDF sublineare) addestrato sulle ondate dei nodi; il punteggio di ogni ondata è la media dei due.

Modo completo (S10, `scripts/colloca_ml.py`, canale unstable di ADR-0099): la media a pesi uguali di dieci voti con le librerie
standard di fatto, scikit-learn (Complement NB su parole e su caratteri, LinearSVC e regressione logistica sulle parole, LinearSVC
sui caratteri, kNN a n-grammi), bm25s (kNN BM25), due embedding in cache locale (multilingual-e5-small: regressione logistica e
kNN; paraphrase-multilingual-MiniLM-L12-v2: kNN) e MAPIE per il conformale delle misure. Si importa tutto dentro le funzioni:
senza le librerie `--hook` e il modo base restano stdlib. Nessun download a runtime, semi e thread fissi: due esecuzioni danno
lo stesso esito. Un `--colloca` richiede, a freddo, qualche decina di secondi (si caricano i modelli e si calcolano gli
embedding del piano); `--colloca-misura` circa 76 secondi per serie, confronto col base compreso.

`--colloca-modo auto` (default) usa il completo se librerie (`requirements-completo.txt`) e modelli (revisioni fissate in
`colloca_ml.MODELLI`) ci sono, altrimenti ripiega sul base e scrive il motivo («ripiego: mancano: ...»). `completo` forzato senza
il necessario esce 2; `base` forza lo stdlib. Ogni modo ha le sue costanti (`COSTANTI_COLLOCA`: soglia, Platt, quantile conforme),
ricalcolate con la stessa procedura sul proprio motore.

Per entrambi: l'ondata consigliata è il massimo della media e la fiducia è quel massimo. Risponde anche con la probabilità
stimata (calibrazione di Platt), le ondate possibili (insieme conformale, alpha 0,2), il tipo (espansione di un nodo, foglia
nuova, ramo nuovo) e le prime tre posizioni. Sopra la soglia del modo (`SOGLIA_COLLOCA` 0,44 il base, 0,36 il completo) il punto
si può aggiungere da solo e `--colloca` esce 0; sotto la collocazione è dubbia, serve una card con le tre posizioni e esce 3.
Non scrive nel piano (lo fa solo l'hook, più sotto). La soglia è la mediana delle soglie di una validazione incrociata (10 pieghe per 20 semi, bersaglio di
precisione 0,80) che `--colloca-misura` stampa, con i coefficienti di Platt e il quantile conforme; col modo completo stampa
anche il confronto a paia col base (AURC, IC95 bootstrap, test del segno). I confini del tipo non sono misurati.
Perché è fatto così: ADR-0180 e docs/explanation/COLLOCAZIONE-DELLE-RICHIESTE-PERCHE.md.

Il seguito di R-139 (tre pezzi; solo l'hook, e solo in modalità «soglia», scrive nel piano):
  --hook-prompt            evento UserPromptSubmit: alla prima richiesta di un thread chiama `colloca` in modo base. Modalità
                           «soglia» (costante `HOOK_COLLOCA_AZIONE`, predefinita): sopra la soglia di scrittura
                           `SOGLIA_COLLOCA_SCRIVI` (0,60 nel modo base, più alta di 0,44 perché 0,44 non arriva all'80% fuori
                           campione) AGGIUNGE il nodo al piano (`[ ]`, Padre l'ondata, id libero, `Collocato-da: hook C-…`, Resp,
                           Chiusura e Misura da completare, nessun Visto né Budget), senza committarlo; solo se il piano è in git e
                           senza modifiche non committate, la richiesta non somiglia a un nodo che c'è, non cita né dichiara un
                           nodo, e dopo la scrittura `controlla` non dà errori nuovi (se no ripristina il piano). Si annulla con
                           `git checkout -- plans/PIANO-RIPRESA-ORCHESTRATA.md`. Sotto soglia, o se non può scrivere, SUGGERISCE
                           (ondata, tipo, prossimo id) o dice che serve una card. «suggerisce» non scrive mai. Una volta per
                           thread (marcatore per session_id in /tmp; senza session_id non fa niente), muto su «ok», «/comando»,
                           testi che citano o dichiarano un nodo; timeout `HOOK_COLLOCA_TIMEOUT`, esce SEMPRE 0.
                           `COLLOCA_HOOK=suggerisce|spento`, `PIANO_RIPRESA_OFF=1` o `.piano-off` lo cambiano o lo spengono.
  --colloca "T" --colloca-card   la card di scelta per l'esito dubbio (uscita 3): le prime ondate possibili con la probabilità
                           stimata, il nodo padre più vicino come consigliata; con --json la card (campo `card` anche nel --json
                           di --colloca). Non posta niente: lo fa il coordinatore.
  --colloca-registra       con --colloca: accoda la collocazione a `plans/colloca-esiti.jsonl` (l'hook lo fa sempre). Una riga
                           per richiesta, forma breve senza indirizzi, link, @nome, id di card e numeri lunghi (repo pubblico).
  --colloca-esito ID ONDATA   registra l'ondata davvero scelta (lettera, o R-nnn) quando il nodo nasce; l'ultima vince; esce 2 se
                           l'id o l'ondata non esistono. Il registro è solo in coda (jsonl).
  --colloca-esiti [--json] la percentuale di collocazioni automatiche giuste (proposta contro ondata scelta, solo con esito noto),
                           le card e i senza esito; la riga per il riepilogo del lunedì (job `lunedi` di piano.yml).
  --visto NODO PR SHA CHI  scrive [x] e Visto; se il nodo ha `Collocato-da: hook C-…` registra da solo l'ondata davvero scelta (la
                           radice dei suoi Padre) per quell'id, come `--colloca-esito`: idempotente, muto se manca il registro
                           o l'id, mai bloccante. `--check` boccia un nodo `Collocato-da` senza la sua riga in
                           `plans/colloca-esiti.jsonl` (il thread la committa col nodo; `.gitattributes`: `merge=union`).

Un punto `!` che attende Jfs porta `Card: cmsg_…`; senza, `--rientro` lo segnala (regola 9).

`--aggiorna-readme` scrive due blocchi: il cruscotto (`piano:inizio/fine` in docs/reference/LAVORO-RIMASTO.md) e la barra
della prossima versione (`release:inizio/fine` in README.md), cioè la più bassa con nodi nel piano e senza `## [X.Y.Z]` nel
CHANGELOG; `--check-readme` li controlla tutti e due (esce 2 se manca un marcatore, e allora non scrive niente).

`--check` vale anche con `--mermaid` e `--rientro`; un `--thread` illeggibile,
un TSV senza righe di dati o un JSON che non sia una lista di stringhe esce 2.

Exit: 0 registro integro (anche con punti aperti: è una misura) · 1 registro
rotto sotto `--check` · 2 errore d'uso (file mancante, o `--colloca-modo completo` senza librerie e modelli). Stdlib;
il modo completo di `--colloca` importa le sue librerie solo quando serve (`colloca_ml.py`).
"""
from __future__ import annotations

import argparse
import datetime as dt
import difflib
import graphlib
import hashlib
import json
import math
import os
import random
import re
import shutil
import signal
import statistics
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import subprocess
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dmcore import gh as ghapi  # noqa: E402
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
# Il visto di Jfs è un «Ok:» che comincia col suo nome: «Ok: no Jfs» non vale.
RE_OK_JFS = re.compile(r"jfs(\s*\([^)]*\))?\s*$", re.I)
RE_OK_NO = re.compile(r"no\b", re.I)
MANCA_OK = "manca il visto di Jfs (Ok: Jfs)"
STATI = {" ": "aperto", "~": "in corso", "!": "fermo", "x": "fatto"}

RE_PUNTO = re.compile(r"^- \[(.)\] \*\*(R-\d+)\*\* (.+)$")
RE_RIGA = re.compile(r"^  - (.+)$")
RE_CAMPO = re.compile(r"(?:^|\s·\s)(Resp|Dip|Dal|Fonte|Padre|Visto|Thread|Card|Budget|Ramo|Canale|Urgenza|Ok|Scheda-ok|Promozione|Ordine|Milestone|Collocato-da|Resta-aperto|Spostato|Blocca-release): ")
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


def _release(p: dict) -> tuple[int, ...] | None:
    """La release del nodo come numeri confrontabili, o None se non ne ha una (continuo, da-collocare, vuoto)."""
    m = re.fullmatch(r"v(\d+(?:\.\d+)*)", p["campi"].get("Milestone", "").strip())
    return tuple(int(x) for x in m.group(1).split(".")) if m else None


def stalli_milestone(punti: list[dict]) -> list[str]:
    """ADR-0205, regola 1: un nodo non sta in una release precedente a quella di una dipendenza ancora aperta."""
    per_id = {p["id"]: p for p in punti}
    out = []
    for p in punti:
        mia = _release(p)
        if p["stato"] == "x" or mia is None:
            continue
        for d in dipendenze(p):
            altra = _release(per_id[d]) if d in per_id and per_id[d]["stato"] != "x" else None
            if altra is not None and altra > mia:
                out.append(f"{p['id']}: è su {p['campi']['Milestone'].strip()} ma dipende da {d}, aperto su "
                           f"{per_id[d]['campi']['Milestone'].strip()}: la release non si chiude mai (ADR-0205)")
    return out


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
        scheda = p["campi"].get("Scheda-ok", "")
        if scheda:
            try:
                dt.date.fromisoformat(scheda)
            except ValueError:
                errori.append(f"{i}: Scheda-ok «{scheda}» non è una data AAAA-MM-GG")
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
    if milestone is not None:
        errori.extend(stalli_milestone(punti))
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


STATI_THREAD_CHIUSI = {"done", "resolved", "risolto", "chiuso"}


def leggi_thread(testo, nome=""):
    """I titoli dei thread aperti: da un `.tsv` (titolo, stato, ultimo movimento), altrimenti da un elenco JSON.

    Nel TSV l'intestazione è facoltativa e le righe con uno stato chiuso si
    scartano, perché R-140 chiede un nodo per ogni thread *aperto*. Un TSV senza
    righe di dati, o con una riga senza stato, alza ValueError: un export
    troncato non deve sembrare «nessun thread senza nodo».
    """
    if not str(nome).endswith(".tsv"):
        return json.loads(testo)
    righe = [[c.strip() for c in r.split("\t")] for r in testo.removeprefix("\ufeff").splitlines() if r.strip()]
    if righe and [c.lower() for c in righe[0][:2]] == ["titolo", "stato"]:
        righe = righe[1:]
    if not righe:
        raise ValueError("il TSV non ha righe di dati")
    for r in righe:
        if len(r) < 2 or not r[0] or not r[1]:
            raise ValueError(f"riga TSV senza titolo o stato: {' '.join(r)[:80]!r}")
    return [r[0] for r in righe if r[1].lower() not in STATI_THREAD_CHIUSI]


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
            lavoro: dict[str, tuple[str, str]] | None = None, testo: str = "") -> list[str]:
    """Per ogni deviazione, il messaggio che dice come riportare il lavoro nel piano.

    `lavoro` è l'uscita di `lavoro_in_git`: se c'è, un nodo non [x] con una PR entrata senza
    «Chiude: sì» (il Visto al merge l'ha saltata) riceve la proposta di Visto, da dare solo
    se il criterio della sua Misura è soddisfatto."""
    out: list[str] = []
    import stato_compito

    entrati = con_pr_entrata(punti, lavoro)
    motivati = []
    for n, (dove, chiude) in sorted((lavoro or {}).items()):
        p = next((x for x in punti if x["id"] == n), None)
        if n in entrati and resta_aperto(p, stato_compito.criteri(testo, n)):
            motivati.append(f"{n} resta aperto con motivo (PR entrata: {dove}): {p['campi']['Resta-aperto']}")
        elif p and p["stato"] != "x" and chiude != "sì":
            out.append(f"{n} ha una PR entrata senza «Chiude: sì» ({dove}): se il criterio della sua Misura è soddisfatto, "
                       f"aggiungi «Visto: #PR · data · chi» e [x] con `piano_ripresa.py --visto {n} PR SHA CHI`; "
                       "se no, resta com'è.")
    if motivati:
        out.append(f"Nodi con PR entrata senza chiusura: {len(entrati)}, di cui {len(motivati)} restano aperti con un "
                   "motivo scritto (elencati a parte, non chiusi).")
        for riga in motivati:
            out.append(riga)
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
    il visto di Jfs (`Ok: Jfs`, il karma di Bodhi). Non unisce niente: dice «pronto» o il motivo.
    Se manca solo il visto, `aspetta_jfs` chiede la scheda; con `Scheda-ok: data` non la richiede."""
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
            if not RE_OK_JFS.match(c.get("Ok", "").strip()):
                motivi.append(MANCA_OK)
        aspetta_jfs = motivi == [MANCA_OK]
        ok = c.get("Ok", "").strip()
        if aspetta_jfs and RE_OK_NO.match(ok):
            motivi = [f"Jfs ha detto no, resta in testing: {ok}"]
            aspetta_jfs = False
        elif aspetta_jfs and c.get("Scheda-ok"):
            motivi = [f"scheda già inviata il {c['Scheda-ok']}, manca la risposta"]
            aspetta_jfs = False
        if c.get("Promozione") and not motivi:
            motivi.append(f"promozione già proposta il {c['Promozione']}")
            gia = True
        else:
            gia = False
        out.append({"nodo": p["id"], "da": da, "a": a, "pronto": not motivi, "gia": gia, "motivi": motivi,
                    "aspetta_jfs": aspetta_jfs, "titolo": p["titolo"], "giorni": giorni, "minimo": minimo})
    return out


def schede_promozione(righe: list[dict], oggi: dt.date, corse: int | None) -> str:
    """Il testo delle schede da mandare a Jfs per i nodi in cui manca solo il suo visto."""
    schede = [f"""Scheda {x['nodo']}
Domanda: Promuovo {x['nodo']} «{x['titolo']}» a stable?
Misura: {x['giorni']} giorni in testing (minimo {x['minimo']}), {corse} corse verdi di piano.yml su main (minimo {CORSE_STABLE}; un indizio, non le corse del componente).
Che cosa cambia: il componente passa al canale stable e il suo controllo diventa bloccante.
Scelte:
- «Sì, a stable» (consigliata)
- «No, resta in testing (dimmi il motivo)»
Consigliata: «Sì, a stable», solo per quanto lo script misura (età, corse, blocchi dichiarati).
I falsi allarmi e il +5% di tempo lo script non li misura: vanno letti dai log prima di inviare la scheda.
Dopo l'invio: scrivi «Scheda-ok: {oggi.isoformat()}» sulla riga «Padre:» del nodo; col sì aggiungi «Ok: Jfs», col no «Ok: no, motivo».
""" for x in righe if x["aspetta_jfs"]]
    return "\n".join(schede) if schede else "Nessuna scheda di promozione da inviare.\n"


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


def con_pr_entrata(punti: list[dict], lavoro: dict[str, tuple[str, str]] | None, anche_chiude: bool = False) -> dict[str, str]:
    """I nodi non [x] con una PR già entrata senza «Chiude: sì» (serve il Visto, non una partenza): id → dove.

    Con `anche_chiude` valgono anche quelli con «Chiude: sì» che aspettano ancora il Visto (--appesi)."""
    out = {}
    for n, (dove, chiude) in (lavoro or {}).items():
        p = next((x for x in punti if x["id"] == n), None)
        if p and p["stato"] != "x" and (anche_chiude or chiude != "sì"):
            out[n] = dove
    return out


LIMITE = 10  # righe per elenco di --ordine e --rientro; 0 = tutte (R-117, quarto lotto)


def taglia(righe: list[str], limite: int, prefisso: str = "  ", tieni=None) -> list[str]:
    """Le prime `limite` righe e, se ne restano, una riga che dice quante e come vederle (0 = tutte).

    `tieni` riconosce la riga che chi legge cerca: la prima che lo soddisfa resta anche oltre il tetto."""
    if not limite or len(righe) <= limite:
        return righe
    mostrate = righe[:limite]
    if tieni and not any(map(tieni, mostrate)):
        mostrate += [r for r in righe[limite:] if tieni(r)][:1]
    resto = len(righe) - len(mostrate)
    return mostrate + ([f"{prefisso}… e altri {resto} (`--limite 0` per tutti)"] if resto else [])


TIPI_RIENTRO = ("Nodi con PR entrata senza chiusura", "resta aperto con motivo", "ha una PR entrata senza", "non ha un nodo. Aggiungi sotto", "non ha un nodo. Aggiungi «Thread",
                "è [x] senza prova", "attende Jfs e non ha una card", "è aperto da", "è [~] ma nessun thread")


def taglia_rientri(righe: list[str], limite: int) -> list[str]:
    """Il tetto vale per ogni tipo di deviazione: 91 proposte di Visto non devono nascondere un thread senza nodo."""
    if not limite:
        return righe
    gruppi: dict[int, list[str]] = {}
    for r in righe:
        gruppi.setdefault(next((i for i, t in enumerate(TIPI_RIENTRO) if t in r), len(TIPI_RIENTRO)), []).append(r)
    return [x for g in gruppi.values() for x in taglia(g, limite, "")]


def sequenza(punti: list[dict], entrati: dict[str, str] | None = None, limite: int = 0) -> list[str]:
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
    # il primo pronto è il prossimo: resta visibile anche oltre il tetto. «pronto, ma ha già una PR» non lo è
    mostrate = taglia(righe, limite, tieni=lambda r: r.endswith("· pronto"))
    return ["Sequenza concordata (campo Ordine; il primo pronto è il prossimo):"] + (mostrate or ["  nessun punto con Ordine"])


def ordine(punti: list[dict], lavoro: dict[str, tuple[str, str]] | None = None, limite: int = 0) -> list[str]:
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
    return ["Pronti a partire (uno alla volta, WIP 1), indipendenti dai nodi in sospeso:"] + \
           taglia([f"  {r}" for r in righe], limite, tieni=lambda r: not r.endswith("serve il Visto")) + \
           sequenza(punti, entrati, limite) + \
           ["Attendono Jfs (non bloccano gli altri rami):"] + taglia([f"  {r}" for r in attesa], limite) + \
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
        try:
            pagine = ghapi.api("repos/{owner}/{repo}/pulls?state=open&per_page=100", paginate=True, cwd=RADICE)
            aperte = {int(p["number"]) for p in pagine}
        except ghapi.GhError as e:
            return {"fonte": "gh", "misurata": False, "motivo": str(e)[:200]}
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
    return out + avvisi_stalli(punti)


def avvisi_stalli(punti: list[dict]) -> list[str]:
    """ADR-0205: ciò che può tenere ferma una release e non rompe il registro."""
    per_id = {p["id"]: p for p in punti}
    out = []
    for p in punti:
        if p["stato"] == "x":
            continue
        i, c = p["id"], p["campi"]
        if _release(p) is not None:
            v = c["Milestone"].strip()
            for d in dipendenze(p):
                if d in per_id and per_id[d]["stato"] != "x" and _release(per_id[d]) is None:
                    out.append(f"{i} ({v}) dipende da {d}, senza release («{per_id[d]['campi'].get('Milestone', '').strip()}»): "
                               "se aspetta troppo ferma la release")
            if p["stato"] == "!" and not c.get("Blocca-release", "").strip().lower().startswith("s"):
                out.append(f"{i} è [!] su {v}: non tiene ferma la release; alla chiusura passa alla successiva "
                           "con «Spostato:», come limite noto")
        volte = len(re.findall(r"→|->", c.get("Spostato", "")))
        if volte >= 2:
            out.append(f"{i} spostato {volte} volte di release ({c['Spostato']}): torna a Jfs, da rifare o togliere")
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


def lavoro_in_git(n_commit: int = 2000, rif: str = "HEAD") -> dict[str, tuple[str, str]] | str:
    """Per ogni nodo con un trailer «Nodo: R-nnn», lo SHA e il suo «Chiude:» (sì, no o vuoto).

    Conta solo il trailer: un paragrafo del messaggio (separato da una riga vuota) che comincia con
    «Nodo: R-nnn», non una citazione dentro il testo. Un squash porta i paragrafi di tutti i
    commit: vale ogni paragrafo per conto suo. Se lo stesso nodo ha più trailer, vince «sì».
    Ritorna il motivo come stringa se git non si può leggere."""
    try:
        r = subprocess.run(["git", "log", "--format=%h%x1f%s%x1f%b%x1e", "-n", str(n_commit), rif], capture_output=True,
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
# Dove vive il blocco generato: era il README, dal 2026-12-10 (R-082) è una pagina di docs/.
CRUSCOTTO = "docs/reference/LAVORO-RIMASTO.md"


def _corto(t: str, n: int = 60) -> str:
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


# La barra della prossima versione. Testo e non immagine: nessun servizio esterno, e il diff dice cosa è cambiato.
# Il badge `github/milestones/progress-percent` di shields.io è scartato: conta issue e PR chiuse, non i nodi.
INIZIO_RELEASE, FINE_RELEASE = "<!-- release:inizio -->", "<!-- release:fine -->"
README_RADICE = "README.md"
LARGHEZZA_BARRA = 20
APERTI_NEL_README = 10
RE_VERSIONE = re.compile(r"v(\d+)\.(\d+)\.(\d+)")


def prossima_versione(punti: list[dict], changelog: str) -> str | None:
    """La versione più bassa con nodi nel piano e senza `## [X.Y.Z]` nel CHANGELOG, o None."""
    versioni = {m.group(0): tuple(map(int, m.groups())) for p in punti
                if (m := RE_VERSIONE.fullmatch(p["campi"].get("Milestone", "").strip()))}
    da_fare = [v for v in versioni if not re.search(rf"^## \[{re.escape(v[1:])}\]", changelog, re.M)]
    return min(da_fare, key=versioni.get) if da_fare else None


def barra_release(punti: list[dict], changelog: str, link_piano_criteri: str, limite: int | None = None,
                  link_elenco: str | None = None) -> str:
    """Una riga: barra, percentuale per difetto, nodi fatti su totali, nodi aperti e il rimando ai criteri.

    Solo interi e nessuna data: lo stesso piano dà sempre la stessa riga."""
    v = prossima_versione(punti, changelog)
    if v is None:
        return "**Prossima versione**: nessuna versione non rilasciata ha nodi nel piano."
    nodi = [p for p in punti if p["campi"].get("Milestone", "").strip() == v]
    aperti = [p["id"] for p in nodi if p["stato"] != "x"]
    fatti = len(nodi) - len(aperti)
    piene = LARGHEZZA_BARRA * fatti // len(nodi)
    elenco = ", ".join(aperti[:limite]) or "nessuno"
    if limite is not None and len(aperti) > limite:
        elenco += f" e altri {len(aperti) - limite}"
    coda = f" ([elenco]({link_elenco}))" if link_elenco else ""
    return (f"**Prossima versione: {v}** `{'█' * piene}{'░' * (LARGHEZZA_BARRA - piene)}` "
            f"{100 * fatti // len(nodi)}% · {fatti} nodi fatti su {len(nodi)} · aperti: {elenco}{coda}. "
            f"Nodi fatti non vuol dire release pronta: i [criteri]({link_piano_criteri}) sono di più, "
            "e li misura `python3 scripts/milestone_pronte.py`.")


def cruscotto(punti: list[dict], ondate: set[str], titoli_o: dict[str, str], oggi: dt.date,
              changelog: str = "") -> str:
    """Il blocco del cruscotto (docs/reference/LAVORO-RIMASTO.md): un diagramma Mermaid per ondata e la tabella, tutto dal registro."""
    so = stato_ondate(punti, ondate)
    m = metriche(punti, oggi)
    cls = {"fatta": "fatto", "iniziata": "incorso", "aperta": "aperto"}
    righe = [INIZIO, f"Registro del lavoro rimasto: {m['punti']} punti, {m['chiusi_percento']}% chiusi "
             f"([piano](../../plans/PIANO-RIPRESA-ORCHESTRATA.md), generato da `scripts/piano_ripresa.py --aggiorna-readme`).", "",
             barra_release(punti, changelog, "../../plans/milestone.json"), "",
             "```mermaid", "graph LR"]
    for o, v in so.items():
        righe.append(f'  {o}["{o} · {_corto(titoli_o.get(o, ""))}<br/>{v["fatti"]}/{v["totale"]}"]:::{cls[v["stato"]]}')
    righe += ["  classDef fatto fill:#2e7d32,color:#fff", "  classDef incorso fill:#f9a825", "  classDef aperto fill:#eceff1,color:#000",
              "```", "", "| Ondata | Fatti | Stato |", "|---|---|---|"]
    righe += [f"| {o} · {titoli_o.get(o, '')} | {v['fatti']}/{v['totale']} | {v['stato']} |" for o, v in so.items()]
    righe.append(FINE)
    return "\n".join(righe)


def sostituisci_blocco(testo: str, blocco: str, inizio: str = INIZIO, fine: str = FINE) -> str | None:
    i, j = testo.find(inizio), testo.find(fine)
    if i < 0 or j < 0:
        return None
    return testo[:i] + blocco + testo[j + len(fine):]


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


def _solo_allungato(prima: dict, dopo: dict) -> dict:
    """I campi di `dopo` senza «Spostato» se è la storia di `prima` più altri passi (collocazione, ADR-0205);
    cancellarla o riscriverla resta un cambio del nodo, altrimenti «spostato due volte» si azzera in silenzio."""
    vecchio, nuovo = prima.get("Spostato", ""), dopo.get("Spostato", "")
    if nuovo != vecchio and nuovo.startswith(vecchio):
        return {k: v for k, v in dopo.items() if k != "Spostato"} | ({"Spostato": vecchio} if vecchio else {})
    return dopo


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
        elif i in a and _contenuto(a[i]) != _contenuto(b[i] | {"campi": _solo_allungato(a[i]["campi"], b[i]["campi"])}):
            out.append(f"{i} cambiato ma la PR dichiara {nodo}")
    if nodo in ("nuovo", "nessuno") or nodo.startswith("nessuno"):
        out = [x for x in out if "cambiato" in x or "tolto" in x]
    return out


# --- R-409: il lotto di Visti, l'unica PR che cambia più nodi (ADR-0161, eccezione «lotto di Visti») ----------

NODO_LOTTO, TETTO_LOTTO = "R-410", 10
RE_RIGA_LOTTO = re.compile(r"^Visto-lotto:\s*(R-\d+)\s*·\s*(\d+)/(\d+)\s*$")
RE_VISTO_LOTTO = re.compile(r" · Visto: #\d+ · [0-9a-f]{7,40} · \d{4}-\d{2}-\d{2} · [^·]+")
RE_APERTO_LOTTO = re.compile(r"^Resta-aperto-lotto:\s*(R-\d+)\s*$")
INIZIO_RESTA = " · Resta-aperto: "
# Il motivo di un nodo che resta aperto: il comando che non passa, il suo esito, che cosa manca (almeno 10 caratteri).
RE_MOTIVO = re.compile(r"`([^`]+)` (?:esce [1-9]\d*|oltre il tempo); manca: \S[^·]{9,}")
FORMA_MOTIVO = "«Resta-aperto: `comando` esce N (o «oltre il tempo»); manca: che cosa»"


def comando_del_motivo(valore: str) -> str | None:
    """Il comando che un «Resta-aperto:» ben scritto dà per non passato; None se manca comando, esito o cosa manca."""
    m = RE_MOTIVO.fullmatch(valore.strip())
    return m.group(1) if m else None


def resta_aperto(p: dict, criteri: list[dict] | None) -> bool:
    """Il nodo ha un motivo scritto per restare aperto. Se ha criteri a comando il motivo deve nominarne uno nella
    forma di `FORMA_MOTIVO`; se non ne ha, basta che qualcosa sia scritto."""
    valore = p["campi"].get("Resta-aperto", "").strip()
    comandi = {c["comando"] for c in criteri or [] if c["comando"]}
    return comando_del_motivo(valore) in comandi if comandi else bool(valore)


def righe_lotto(corpo: str) -> list[str]:
    """Le righe «Visto-lotto:» e «Resta-aperto-lotto:» del corpo: se ce n'è una, la PR si dichiara lotto di Visti."""
    return [r.strip() for r in RE_COMMENTO_HTML.sub("", corpo).splitlines()
            if r.startswith(("Visto-lotto:", "Resta-aperto-lotto:"))]


def _senza_blocco(testo: str, nodo: str) -> list[str]:
    """Le righe del piano senza quelle del nodo (intestazione e righe rientrate)."""
    out, dentro = [], False
    for r in testo.split("\n"):
        m = RE_PUNTO.match(r)
        if m:
            dentro = m.group(2) == nodo
        elif not r.startswith("  "):
            dentro = False
        if not dentro:
            out.append(r)
    return out


def _cambio_ammesso(a: str, b: str) -> str | None:
    """Che cosa di permesso trasforma la riga `a` nella riga `b`: casella, visto, criterio, resta; None se altro."""
    if RE_PUNTO.match(a) and re.sub(r"^- \[[ ~]\]", "- [x]", a) == b:
        return "casella"
    if a.startswith("  - Padre:") and "Visto:" not in a and b.startswith(a) and RE_VISTO_LOTTO.fullmatch(b[len(a):]):
        return "visto"
    if a.startswith("  - Padre:") and "Visto:" not in a and "Resta-aperto:" not in a and b.startswith(a + INIZIO_RESTA) \
            and RE_MOTIVO.fullmatch(b[len(a) + len(INIZIO_RESTA):]):
        return "resta"
    if a.startswith("    - [ ] ") and b == "    - [x] " + a[len("    - [ ] "):]:
        return "criterio"
    return None


def diff_lotto(base: str, testa: str, nodo: str, righe: list[str], radice: Path) -> tuple[list[str], int]:
    """I problemi di un lotto di Visti (vuoto: passa) e quanti nodi firma. La prova di ogni nodo si rilancia qui."""
    import stato_compito

    if nodo != NODO_LOTTO:
        return [f"lotto di Visti: la PR deve dichiarare «Nodo: {NODO_LOTTO}», non {nodo}"], 0
    a, b = _senza_blocco(base, NODO_LOTTO), _senza_blocco(testa, NODO_LOTTO)
    err: list[str] = []
    dichiarati: dict[str, tuple[int, int]] = {}
    aperti: set[str] = set()
    for r in righe:
        m = RE_RIGA_LOTTO.match(r) or RE_APERTO_LOTTO.match(r)
        if not m or m.group(1) in dichiarati or m.group(1) in aperti:
            err.append(f"lotto di Visti: «{r}» non va: una riga per nodo, «Visto-lotto: R-nnn · k/n» "
                       "o «Resta-aperto-lotto: R-nnn»")
        elif len(m.groups()) == 3:
            dichiarati[m.group(1)] = (int(m.group(2)), int(m.group(3)))
        else:
            aperti.add(m.group(1))
    if len(a) != len(b):
        ida, idb = {p["id"] for p in leggi(base)}, {p["id"] for p in leggi(testa)}
        nodi = "".join(f", {i} aggiunto" for i in sorted(idb - ida)) + "".join(f", {i} tolto" for i in sorted(ida - idb))
        return err + [f"lotto di Visti: righe aggiunte o tolte dal piano (erano {len(a)}, sono {len(b)}){nodi}"], 0
    cambiati: dict[str, set[str]] = {}
    qui = None
    for x, y in zip(a, b):
        m = RE_PUNTO.match(x)
        if m:
            qui = m.group(2)
        elif x.strip() and not x.startswith("  "):
            qui = None
        if x == y:
            continue
        tipo = _cambio_ammesso(x, y)
        if qui is None or tipo is None:
            aiuto = f"; la forma è {FORMA_MOTIVO}" if "Resta-aperto:" in y else ""
            err.append(f"lotto di Visti: {qui or 'testo fuori dai nodi'}: cambio non ammesso, «{y.strip()[-80:]}»{aiuto}")
        if qui is not None:
            cambiati.setdefault(qui, set()).add(tipo or "altro")
    if len(cambiati) > TETTO_LOTTO:
        err.append(f"lotto di Visti: {len(cambiati)} nodi cambiati, al massimo {TETTO_LOTTO}")
    stato_base = {p["id"]: p["stato"] for p in leggi(base)}
    for i in cambiati:
        if "resta" in cambiati[i]:
            if cambiati[i] != {"resta"} or stato_base.get(i) == "x":
                err.append(f"lotto di Visti: {i} resta aperto: cambia solo «Resta-aperto:», niente [x], Visto o criteri")
            if i not in aperti:
                err.append(f"lotto di Visti: {i} cambia ma nel corpo manca la riga «Resta-aperto-lotto: {i}»")
            continue
        if "casella" not in cambiati[i]:
            err.append(f"lotto di Visti: {i} cambia senza passare a [x] da [ ] o [~]")
        if "visto" not in cambiati[i]:
            err.append(f"lotto di Visti: {i} non aggiunge «Visto: #PR · SHA · data · chi» sulla riga «Padre:»")
        if i not in dichiarati:
            err.append(f"lotto di Visti: {i} cambia ma nel corpo manca la riga «Visto-lotto: {i} · k/n»")
    err += [f"lotto di Visti: {i} è dichiarato ma {i} non cambia" for i in [*dichiarati, *aperti] if i not in cambiati]
    if err:  # non si eseguono i comandi di un piano che il cancello ha già bocciato
        return err, len(cambiati)
    for i in cambiati:
        cs = stato_compito.criteri(testa, i)
        if "resta" in cambiati[i]:
            motivo = next(p["campi"]["Resta-aperto"] for p in leggi(testa) if p["id"] == i)
            cmd = comando_del_motivo(motivo)
            if cmd not in {c["comando"] for c in cs or []}:
                err.append(f"lotto di Visti: {i}, «{cmd}» non è un criterio del nodo: il motivo nomina una sua prova")
            elif stato_compito.esegui_criterio(cmd, radice):
                err.append(f"lotto di Visti: {i}, la prova «{cmd}» passa: il nodo non resta aperto per quella")
            continue
        if not cs:
            err.append(f"lotto di Visti: {i} non ha «Criteri:»: non c'è una prova da rilanciare, va in una PR sua")
            continue
        if any(not c["comando"] for c in cs):
            err.append(f"lotto di Visti: {i} ha un criterio senza comando: non si rilancia, va in una PR sua")
            continue
        err += [f"lotto di Visti: {i}, il criterio «{c['testo']}» non è spuntato" for c in cs if not c["spunta"]]
        calc = stato_compito.calcola(testa, i, esegui=True, cwd=radice)
        err += [f"lotto di Visti: {i}, la prova di «{t}» non passa" for t in calc["falliti"]]
        k, n = dichiarati[i]
        if (k, n) != (calc["fatti"], calc["totale"]):
            err.append(f"lotto di Visti: {i} dichiara {k}/{n}, la CI misura {calc['fatti']}/{calc['totale']}")
    return err, len(cambiati)


# --- R-409: il lavoro appeso ---------------------------------------------------------------------------------

INDICE_PIANI = Path("plans") / "INDEX.md"
RE_PROVA_DI_SE = re.compile(r"piano_ripresa\.py[^|;&]*--appesi")


def _blocchi_dei_nodi(testo: str) -> str:
    """Il testo di tutti i nodi (titolo, campi, criteri), senza la prosa del piano."""
    out, dentro = [], False
    for r in testo.split("\n"):
        if RE_PUNTO.match(r):
            dentro = True
        elif r.strip() and not r.startswith("  "):
            dentro = False
        if dentro:
            out.append(r)
    return "\n".join(out)


def piani_senza_nodo(indice: str, piano: str) -> list[str]:
    """I piani aperti (Stato che comincia con 🟡 o 🔵) che nessun nodo nomina, per nome del file o per etichetta."""
    nodi = _blocchi_dei_nodi(piano)
    out = []
    for riga in indice.splitlines():
        m = re.match(r"\| \[([^\]]+)\]\(([^)]+)\)", riga)
        celle = re.split(r"(?<!\\)\|", riga)
        if not m or len(celle) < 4 or not celle[3].strip().startswith(("🟡", "🔵")):
            continue
        stem = Path(m.group(2)).stem
        nomi = {m.group(1), stem, re.sub(r"-\d{4}-\d{2}(-\d{2})?$", "", stem)}
        if stem != PIANO.stem and not any(re.search(rf"(?<![\w-]){re.escape(n)}(?![\w-])", nodi) for n in nomi):
            out.append(stem)
    return out


def nodi_appesi(testo: str, punti: list[dict], lavoro: dict[str, tuple[str, str]],
                radice: Path, senza_prove: bool = False) -> tuple[list[str], list[str], list[str], list[str]]:
    """Fra i nodi con una PR entrata e senza Visto: (provati senza motivo, con «Resta-aperto:», non verificabili,
    con la prova che non passa).

    Provato: ha «Criteri:», ognuno con un comando, e tutti passano adesso. Un nodo la cui prova è «--appesi»
    stesso non si valuta: aspetterebbe sé stesso. Con `senza_prove` non si esegue niente e contano tutti i nodi
    con criteri a comando: un insieme che contiene i provati, quindi il conto è più severo. Ogni comando distinto gira una volta, in parallelo sui core
    (in fila la corsa sul piano vero passava i dieci minuti)."""
    import stato_compito

    per_id = {p["id"]: p for p in punti}
    motivati, muti, da_provare = [], [], {}
    for i, dove in sorted(con_pr_entrata(punti, lavoro, anche_chiude=True).items()):
        cs = stato_compito.criteri(testo, i)
        if resta_aperto(per_id[i], cs):
            motivati.append(i)
            continue
        if not cs or any(not c["comando"] for c in cs):
            muti.append(i)
        elif not any(RE_PROVA_DI_SE.search(c["comando"]) for c in cs):
            da_provare[i] = (dove, [c["comando"] for c in cs])
    if senza_prove:
        return [f"{i} ({dove})" for i, (dove, _) in da_provare.items()], motivati, muti, []
    comandi = list(dict.fromkeys(c for _, cs in da_provare.values() for c in cs))
    with ThreadPoolExecutor(os.cpu_count() or 1) as ex:
        passa = dict(zip(comandi, ex.map(lambda c: stato_compito.esegui_criterio(c, radice), comandi)))
    veri = [f"{i} ({dove})" for i, (dove, cs) in da_provare.items() if all(passa[c] for c in cs)]
    rossi = [i for i, (_, cs) in da_provare.items() if not all(passa[c] for c in cs)]
    return veri, motivati, muti, rossi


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


# --- R-139: dove sta una richiesta nuova (BM25 + Complement Naive Bayes, soglia misurata) ---------------------------
# Due voti indipendenti, entrambi solo stdlib e deterministici (nessun modello da scaricare, nessun seme):
#  1. Okapi BM25 (k1 1,5 · b 0,75) sul titolo e la Chiusura di ogni nodo: i tre nodi più vicini votano l'ondata;
#  2. Complement Naive Bayes (Rennie et al. 2003; alpha 1, il valore di scikit-learn) su TF-IDF delle stesse parole,
#     addestrato sulle ondate dei nodi: dà la probabilità di ogni ondata.
# Le parole si riducono ai primi 6 caratteri (singolare e plurale si incontrano).
# I due voti si mediano (peso uguale): l'ondata è il massimo della media e la fiducia è quel massimo. Poi la calibrazione di
# Platt dà la probabilità stimata e l'insieme conformale le ondate possibili (ADR-0180).
# Il banco con le altre tecniche provate è in MS-0421, ADR-0180 e docs/explanation/COLLOCAZIONE-DELLE-RICHIESTE-PERCHE.md.
BM25_K1, BM25_B, COLLOCA_PREFISSO, NB_ALPHA = 1.5, 0.75, 6, 1.0
# Soglia: la mediana delle soglie scelte da una validazione incrociata (10 pieghe × 20 semi, bersaglio di precisione 0,80,
# scelta sul training e applicata al test): 0,44 sui titoli e 0,43 sulle prime quindici parole della Chiusura.
SOGLIA_COLLOCA = 0.44
# Soglia di SCRITTURA dell'hook (modalità «soglia»), più alta di quella del suggerimento perché 0,44 non arriva all'80% fuori
# campione (78%): la validazione incrociata con bersaglio 0,90 sul training sceglie 0,60 (mediana), e applicata al test dà
# precisione 85% (serie titolo) e 87% (serie Chiusura 15) con copertura 20% e 22%. Misura del 2026-12-10 sui 170 nodi
# (`--colloca-misura`, chiave `scrittura`). Il completo non è misurato in questo ambiente: None = non scrive.
SOGLIA_COLLOCA_SCRIVI = {"base": 0.60, "completo": None}
# Calibrazione di Platt (regressione logistica sulla sola fiducia) e insieme conformale (LAC, alpha 0,2), calcolati da
# `--colloca-misura` sul leave-one-out del piano. Il test non li confronta con numeri fissi: controlla che calibrino (ECE, Brier,
# copertura conforme); se il piano cambia, `--colloca-misura` scrive «ricalibrare» (`incertezza.deriva`) e dà le righe da cambiare.
PLATT_A, PLATT_B = 8.6, -3.2  # rimisurati l'11/12 su 196 nodi (R-232 aggiunto): erano 6,7 e -2,5
CONFORMALE_ALPHA, CONFORMALE_Q = 0.2, 0.94
# Quanto le costanti ristimate da `--colloca-misura` possono scostarsi da quelle in uso prima che la misura scriva «ricalibrare»
# (un avviso, mai un errore: la costante giusta cambia col corpus). Misura dell'11/12 sul piano di 196 nodi: ristimando su 40
# sottocampioni all'80% lo scarto sta in a [-1,5; +1,2], b [-0,65; +0,59], q [-0,01; 0], soglia [-0,04; 0] (fino a 0,12 con 136 nodi); togliendo 30 nodi
# (casuali, 15%) arriva a a -2,0, b +1,0, q -0,12. La tolleranza sta sopra il peggiore dei due.
DERIVA_TOLLERANZA = {"platt_a": 2.5, "platt_b": 1.2, "q": 0.15, "soglia": 0.15}
# Costanti del modo completo (S10, scripts/colloca_ml.py): ricalcolate con la stessa procedura sul modo completo
# (`--colloca-misura --colloca-modo completo`: soglia_cv, _adatta_platt, quantile conforme), mai copiate dal base.
# Misura del 2026-12-10 sui 170 nodi, serie titolo: soglia mediana 0,36; Platt a 8,0 b -2,6; q conforme 0,86.
COSTANTI_COLLOCA = {
    "base": {"soglia": SOGLIA_COLLOCA, "platt_a": PLATT_A, "platt_b": PLATT_B, "q": CONFORMALE_Q},
    "completo": {"soglia": 0.36, "platt_a": 8.0, "platt_b": -2.6, "q": 0.86},
}
MODI_COLLOCA = ("auto", "base", "completo")
# Fra punteggio normalizzato del primo nodo e tipo: NON misurati (il piano non dice se un nodo è nato come espansione).
SOGLIA_ESPANSIONE, SOGLIA_RAMO_NUOVO = 0.30, 0.10
PAROLE_VUOTE_COLLOCA = frozenset("il lo la le gli un una uno i di del dello della dei degli delle da dal dalla dai dalle in "
                                 "nel nella nei nelle sul sulla per con su tra fra che chi come e ed o ma non si al alla "
                                 "alle agli ai a se è sono sia più anche ogni oppure quando dove senza sotto sopra dopo "
                                 "prima".split())


def _parole_colloca(testo: str) -> list[str]:
    return [w[:COLLOCA_PREFISSO] for w in re.findall(r"[a-zàèéìòù0-9]+", testo.lower())
            if len(w) > 2 and w not in PAROLE_VUOTE_COLLOCA]


def _bm25(docs: list[list[str]], query: list[str]) -> tuple[list[float], float]:
    """(punteggio di ogni documento, massimo teorico della query: serve a normalizzare)."""
    n = len(docs)
    medio = sum(len(d) for d in docs) / n if n else 0
    df = Counter(w for d in docs for w in set(d))
    idf = {w: math.log(1 + (n - df.get(w, 0) + 0.5) / (df.get(w, 0) + 0.5)) for w in set(query)}
    punteggi = []
    for d in docs:
        tf, sc = Counter(d), 0.0
        for w, i in idf.items():
            f = tf.get(w, 0)
            if f:
                sc += i * f * (BM25_K1 + 1) / (f + BM25_K1 * (1 - BM25_B + BM25_B * len(d) / medio))
        punteggi.append(sc)
    return punteggi, sum(idf.values()) * (BM25_K1 + 1)


def _tfidf(tokens: list[str], idf: dict[str, float]) -> dict[str, float]:
    """TF sublineare (1 + ln tf) per IDF, normalizzato L2; le parole fuori dal vocabolario cadono (come in scikit-learn)."""
    v = {w: (1 + math.log(c)) * idf[w] for w, c in Counter(tokens).items() if w in idf}
    norma = math.sqrt(sum(x * x for x in v.values()))
    return {w: x / norma for w, x in v.items()} if norma else {}


def _complement_nb(docs: list[list[str]], etichette: list[str], query: list[str], alpha: float = NB_ALPHA) -> dict[str, float]:
    """Probabilità di ogni etichetta per la query (Complement NB su TF-IDF, come `ComplementNB(alpha=1)` di
    scikit-learn: peso della parola per la classe c = -log di (somma TF-IDF fuori da c + alpha) normalizzata)."""
    n = len(docs)
    df = Counter(w for d in docs for w in set(d))
    idf = {w: math.log((1 + n) / (1 + c)) + 1 for w, c in df.items()}
    conteggio: dict[str, Counter] = {}
    totale: Counter = Counter()
    for d, e in zip(docs, etichette):
        for w, x in _tfidf(d, idf).items():
            conteggio.setdefault(e, Counter())[w] += x
            totale[w] += x
    q = _tfidf(query, idf)
    jll = {}
    for e, cnt in conteggio.items():
        complemento = {w: totale[w] - cnt.get(w, 0.0) + alpha for w in idf}
        log_somma = math.log(sum(complemento.values()))
        jll[e] = sum(x * -(math.log(complemento[w]) - log_somma) for w, x in q.items())
    if not jll:
        return {}
    m = max(jll.values())
    z = sum(math.exp(x - m) for x in jll.values())
    return {e: math.exp(x - m) / z for e, x in jll.items()}


def _platt(fiducia: float, a: float | None = None, b: float | None = None) -> float:
    """Probabilità stimata che l'ondata consigliata sia giusta (calibrazione di Platt della fiducia)."""
    a, b = (PLATT_A if a is None else a), (PLATT_B if b is None else b)
    return 1 / (1 + math.exp(-(a * fiducia + b)))


def _colloca_ml():
    """Importa `colloca_ml` (modo completo) dalla cartella dello script; pigro: le librerie pesanti nascono solo lì."""
    aqui = str(Path(__file__).resolve().parent)
    messo = aqui not in sys.path
    if messo:
        sys.path.insert(0, aqui)
    try:
        import colloca_ml
        return colloca_ml
    finally:
        if messo:
            sys.path.remove(aqui)


def scegli_modo_colloca(richiesto: str = "auto") -> tuple[str, str]:
    """(modo usato, motivo del ripiego). `auto`: completo se librerie e modelli ci sono (in cache locale, nessun download),
    altrimenti base. `completo` forzato senza il necessario dà ('', motivo): chi chiama esce con errore, non ripiega in silenzio."""
    if richiesto == "base":
        return "base", ""
    try:
        ok, motivo = _colloca_ml().disponibile()
    except Exception as exc:  # nemmeno il modulo si importa: il modo base resta
        ok, motivo = False, f"colloca_ml non si carica: {exc}"
    if ok:
        return "completo", ""
    return ("base", motivo) if richiesto == "auto" else ("", motivo)


def _modello_completo(punti: list[dict], ondate: set[str]):
    """Il modello S10 sul piano: documento = titolo + Chiusura, etichetta = ondata del nodo."""
    per_id = {p["id"]: p for p in punti}
    return _colloca_ml().Completo([p["id"] for p in punti],
                                  [p["titolo"] + " " + p["campi"].get("Chiusura", "") for p in punti],
                                  [radice_ondata(p, per_id, ondate) for p in punti], _parole_colloca)


def colloca(richiesta: str, punti: list[dict], ondate: set[str], titoli_ond: dict[str, str] | None = None,
            escludi: str | None = None, modo: str = "base", modello=None) -> dict:
    """Dove entra una richiesta nuova: l'ondata consigliata, i nodi vicini, il tipo e la fiducia. Non scrive.
    `escludi` toglie un nodo dal corpus (la misura leave-one-out). `modo`: «base» (stdlib) o «completo» (S10,
    `colloca_ml`); con `modello` già costruito sul piano non si ricarica niente (la misura lo riusa)."""
    cost = COSTANTI_COLLOCA[modo]
    corpus = [p for p in punti if p["id"] != escludi]
    per_id = {p["id"]: p for p in punti}
    q = _parole_colloca(richiesta)
    esito = {"richiesta": richiesta, "modo": modo, "soglia": cost["soglia"], "fiducia": 0.0, "probabilita": 0.0,
             "azione": "card", "tipo": None, "padre": None, "vicini": [], "posizioni": [], "ondate_possibili": [],
             "punteggi": {}, "prossimo_id": None, "soglia_scrivi": SOGLIA_COLLOCA_SCRIVI.get(modo), "scrivibile": False}
    ids = [int(m.group(1)) for p in punti if (m := re.fullmatch(r"R-(\d+)", p["id"]))]
    esito["prossimo_id"] = f"R-{max(ids) + 1:03d}" if ids else None
    if not q or not corpus:
        return esito
    docs = [_parole_colloca(p["titolo"] + " " + p["campi"].get("Chiusura", "")) for p in corpus]
    onda = {p["id"]: radice_ondata(p, per_id, ondate) for p in corpus}
    if modo == "completo":
        modello = modello or _modello_completo(punti, ondate)
        indice = {p["id"]: k for k, p in enumerate(punti)}
        punteggi_nodo, dett = modello.punteggi(richiesta, indice[escludi] if escludi in indice else None)
        sc = dett["bm25"]
        massimo = _bm25(docs, q)[1]  # solo il normalizzatore del tipo: la formula, non i punteggi
    else:
        sc, massimo = _bm25(docs, q)
    ordine_ = sorted(range(len(corpus)), key=lambda k: (-sc[k], corpus[k]["id"]))
    vicini = [k for k in ordine_[:3] if sc[k] > 0]
    if not vicini:
        return esito
    if modo == "completo":
        punteggi = punteggi_nodo
    else:
        voti: dict[str, float] = {}
        for k in vicini:
            voti[onda[corpus[k]["id"]]] = voti.get(onda[corpus[k]["id"]], 0) + sc[k]
        totale = sum(voti.values())
        quota = {o: v / totale for o, v in voti.items()}
        prob = _complement_nb(docs, [onda[p["id"]] for p in corpus], q)
        if not prob:
            return esito
        punteggi = {o: 0.5 * prob.get(o, 0.0) + 0.5 * quota.get(o, 0.0) for o in set(prob) | set(quota)}
    graduatoria = sorted(punteggi.items(), key=lambda x: (-x[1], x[0]))
    top, p_top = graduatoria[0]
    esito["fiducia"] = round(p_top, 2)
    esito["punteggi"] = {o: round(v, 4) for o, v in graduatoria}
    esito["probabilita"] = round(_platt(p_top, cost["platt_a"], cost["platt_b"]), 2)
    esito["ondate_possibili"] = [o for o, v in graduatoria if v >= 1 - cost["q"]]
    norm = sc[vicini[0]] / massimo if massimo else 0.0
    esito["vicini"] = [{"nodo": corpus[k]["id"], "titolo": corpus[k]["titolo"], "ondata": onda[corpus[k]["id"]],
                        "punteggio": round(sc[k], 2)} for k in vicini]
    for o, v in graduatoria[:3]:
        primo = next((x for x in esito["vicini"] if x["ondata"] == o), None)
        if primo is None:
            primo = next(({"nodo": p["id"]} for p, d in zip(corpus, docs) if onda[p["id"]] == o), {"nodo": None})
        esito["posizioni"].append({"ondata": o, "titolo_ondata": (titoli_ond or {}).get(o, ""),
                                   "quota": round(v, 2), "nodo_piu_vicino": primo["nodo"]})
    esito["padre"] = {"ondata": top, "titolo": (titoli_ond or {}).get(top, "")}
    if norm >= SOGLIA_ESPANSIONE:
        esito["tipo"] = f"espansione di {esito['vicini'][0]['nodo']}"
    elif norm >= SOGLIA_RAMO_NUOVO:
        esito["tipo"] = f"foglia nuova sotto l'ondata {top}"
    else:
        esito["tipo"] = f"ramo nuovo sotto l'ondata {top}"
    esito["azione"] = "aggiungi" if p_top >= cost["soglia"] else "card"
    esito["soglia_scrivi"] = SOGLIA_COLLOCA_SCRIVI.get(modo)
    esito["scrivibile"] = esito["soglia_scrivi"] is not None and round(p_top, 4) >= esito["soglia_scrivi"]
    return esito


def soglia_cv(righe: list[tuple[float, bool]], bersaglio: float = 0.80, pieghe: int = 10, semi: int = 20) -> dict:
    """Validazione incrociata della soglia: in ogni piega la soglia è la più bassa che sul training (con almeno 10
    collocazioni) dà precisione >= `bersaglio`; applicata alla piega di test. Dà la mediana delle soglie e la copertura
    e la precisione fuori campione, mediate su `semi` rimescolamenti (random.Random(seme): deterministico)."""
    n = len(righe)
    soglie, tot, auto, giusti = [], 0, 0, 0
    for seme in range(semi):
        ordine_ = list(range(n))
        random.Random(seme).shuffle(ordine_)
        for k in range(pieghe):
            test = set(ordine_[k::pieghe])
            training = [righe[i] for i in ordine_ if i not in test]
            scelta = None
            for c in sorted({r[0] for r in training}):
                sopra = [r for r in training if r[0] >= c]
                if len(sopra) >= 10 and sum(r[1] for r in sopra) / len(sopra) >= bersaglio:
                    scelta = c
                    break
            prova = [righe[i] for i in test]
            tot += len(prova)
            if scelta is not None:
                soglie.append(scelta)
                sopra = [r for r in prova if r[0] >= scelta]
                auto += len(sopra)
                giusti += sum(r[1] for r in sopra)
    soglie.sort()
    return {"bersaglio": bersaglio, "soglia_mediana": round(soglie[len(soglie) // 2], 2) if soglie else None,
            "copertura": round(auto / tot, 2) if tot else 0.0, "precisione": round(giusti / auto, 2) if auto else 0.0}


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Intervallo di Wilson al 95% di una proporzione k su n (nessuna libreria: la formula è di una riga)."""
    if n == 0:
        return 0.0, 0.0
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def cv_annidata(righe: list[tuple[float, bool]], bersaglio: float = 0.90, pieghe: int = 10, semi: int = 20,
                boot: int = 2000) -> dict:
    """La soglia di scrittura misurata fuori campione: in ogni piega la soglia è la più bassa che sul training (almeno 10
    collocazioni) dà precisione >= `bersaglio`, applicata alla piega di test. Dà la soglia mediana, la precisione e la copertura
    fuori campione, e l'IC95 della precisione (bootstrap sui nodi, `random.Random(1)`, deterministico)."""
    n = len(righe)
    auto, giusti, soglie = [0] * n, [0] * n, []
    for seme in range(semi):
        ordine_ = list(range(n))
        random.Random(seme).shuffle(ordine_)
        for k in range(pieghe):
            test = set(ordine_[k::pieghe])
            training = [righe[i] for i in ordine_ if i not in test]
            scelta = None
            for c in sorted({r[0] for r in training}):
                sopra = [r for r in training if r[0] >= c]
                if len(sopra) >= 10 and sum(r[1] for r in sopra) / len(sopra) >= bersaglio:
                    scelta = c
                    break
            if scelta is None:
                continue
            soglie.append(scelta)
            for i in test:
                if righe[i][0] >= scelta:
                    auto[i] += 1
                    giusti[i] += righe[i][1]
    if not sum(auto):
        return {"bersaglio": bersaglio, "soglia_mediana": None, "copertura": 0.0, "precisione": 0.0, "ic95": [0.0, 0.0]}
    rnd, ps = random.Random(1), []
    for _ in range(boot):
        ix = [rnd.randrange(n) for _ in range(n)]
        a = sum(auto[i] for i in ix)
        if a:
            ps.append(sum(giusti[i] for i in ix) / a)
    ps.sort()
    soglie.sort()
    return {"bersaglio": bersaglio, "soglia_mediana": round(soglie[len(soglie) // 2], 2),
            "copertura": round(sum(auto) / (semi * n), 2), "precisione": round(sum(giusti) / sum(auto), 2),
            "ic95": [round(ps[int(0.025 * len(ps))], 2), round(ps[int(0.975 * len(ps)) - 1], 2)]}


def _adatta_platt(righe: list[tuple[float, bool]]) -> tuple[float, float]:
    """Regressione logistica a una variabile (Newton-Raphson, penalità L2 minima): p = 1 / (1 + exp(-(a x + b)))."""
    a, b = 1.0, 0.0
    for _ in range(50):
        g = [0.0, 0.0]
        h = [[1e-6, 0.0], [0.0, 1e-6]]
        for x, ok in righe:
            p = 1 / (1 + math.exp(-(a * x + b)))
            e, w = p - ok, p * (1 - p)
            g[0] += e * x
            g[1] += e
            h[0][0] += w * x * x
            h[0][1] += w * x
            h[1][0] += w * x
            h[1][1] += w
        det = h[0][0] * h[1][1] - h[0][1] * h[1][0]
        if abs(det) < 1e-12:
            break
        da = (h[1][1] * g[0] - h[0][1] * g[1]) / det
        db = (h[0][0] * g[1] - h[1][0] * g[0]) / det
        a, b = a - da, b - db
        if abs(da) + abs(db) < 1e-9:
            break
    return a, b


def _ece(prob: list[float], giusti: list[bool], classi: int = 5) -> float:
    """Errore di calibrazione atteso: classi di uguale numerosità sulle probabilità, media pesata di |confidenza - esattezza|."""
    ordine_ = sorted(range(len(prob)), key=lambda i: (prob[i], i))
    n, tot = len(ordine_), 0.0
    for c in range(classi):
        blocco = ordine_[c * n // classi:(c + 1) * n // classi]
        if blocco:
            tot += len(blocco) / n * abs(sum(prob[i] for i in blocco) / len(blocco) - sum(giusti[i] for i in blocco) / len(blocco))
    return tot


def _quantile_conforme(punteggi: list[float], alpha: float) -> float:
    """Quantile di non conformità (LAC, split conformal): il ceil((m+1)(1-alpha))-esimo più piccolo."""
    m = len(punteggi)
    k = min(m, math.ceil((m + 1) * (1 - alpha)))
    return sorted(punteggi)[k - 1]


def incertezza_colloca(righe: list[tuple[float, bool]], vere: list[float], pieghe: int = 10, semi: int = 5,
                       matrice: list[list[float]] | None = None, y: list[int] | None = None) -> dict:
    """Calibrazione di Platt e insieme conformale, misurati fuori campione (10 pieghe × 5 semi): `righe` sono
    (fiducia, ondata giusta) e `vere` il punteggio dell'ondata vera. Dà i coefficienti adattati su tutto il leave-one-out
    (quelli di PLATT_A/B e CONFORMALE_Q), l'errore di calibrazione prima e dopo, e di quanti punti è l'insieme conformale.
    Con `matrice` (un vettore di punteggi per richiesta, colonne = ondate) e `y` (l'indice dell'ondata vera) l'insieme
    fuori campione lo calcola anche MAPIE (`colloca_ml.insiemi_mapie`) e si dichiara se coincide col calcolo a mano."""
    n = len(righe)
    a, b = _adatta_platt(righe)
    q = _quantile_conforme([1 - v for v in vere], CONFORMALE_ALPHA)
    ece_p, ece_d, br_p, br_d, cop = [], [], [], [], 0.0
    cop_mapie, uguali, dim_oof = 0.0, True, 0.0
    for seme in range(semi):
        ordine_ = list(range(n))
        random.Random(seme).shuffle(ordine_)
        oof = [0.0] * n
        copre = 0
        for k in range(pieghe):
            test = ordine_[k::pieghe]
            fuori = set(test)
            train = [i for i in ordine_ if i not in fuori]
            pa, pb = _adatta_platt([righe[i] for i in train])
            qk = _quantile_conforme([1 - vere[i] for i in train], CONFORMALE_ALPHA)
            for i in test:
                oof[i] = _platt(righe[i][0], pa, pb)
                copre += (1 - vere[i]) <= qk
            if matrice is not None:
                ins = _colloca_ml().insiemi_mapie([matrice[i] for i in train], [y[i] for i in train],
                                                  [matrice[i] for i in test], CONFORMALE_ALPHA)
                for riga, i in zip(ins, test):
                    cop_mapie += bool(riga[y[i]])
                    dim_oof += int(riga.sum())
                    # nella forma della non conformità (1 - s <= q): «s >= 1 - q» perde un pareggio per l'arrotondamento di 1 - (1 - s)
                    uguali = uguali and all(bool(c) == ((1 - matrice[i][j]) <= qk) for j, c in enumerate(riga))
        ece_p.append(_ece([r[0] for r in righe], [r[1] for r in righe]))
        ece_d.append(_ece(oof, [r[1] for r in righe]))
        br_p.append(sum((r[0] - r[1]) ** 2 for r in righe) / n)
        br_d.append(sum((oof[i] - righe[i][1]) ** 2 for i in range(n)) / n)
        cop += copre / n
    conf = {"alpha": CONFORMALE_ALPHA, "q": round(q, 2), "copertura": round(cop / semi, 2)}
    if matrice is not None:
        conf |= {"copertura_mapie": round(cop_mapie / (semi * n), 2), "insieme_medio_fuori_campione": round(dim_oof / (semi * n), 2),
                 "mapie_uguale_al_calcolo_a_mano": uguali}
    return {"platt": {"a": round(a, 1), "b": round(b, 1), "ece_prima": round(sum(ece_p) / semi, 3),
                      "ece_dopo": round(sum(ece_d) / semi, 3), "brier_prima": round(sum(br_p) / semi, 3),
                      "brier_dopo": round(sum(br_d) / semi, 3)},
            "conformale": conf}


def costanti_in_uso(righe: list[tuple[float, bool]], vere: list[float], cost: dict) -> dict:
    """Le costanti del codice (Platt a/b, q conforme, soglia del modo) applicate alle previsioni fuori campione del corpus:
    errore di calibrazione e Brier con le costanti in uso contro la fiducia grezza, e la copertura dell'insieme conformale con
    q in uso. È la proprietà che il test deve proteggere; le costanti stesse possono cambiare col corpus."""
    n = len(righe)
    giusti = [r[1] for r in righe]
    prob = [_platt(r[0], cost["platt_a"], cost["platt_b"]) for r in righe]
    sopra = [r for r in righe if r[0] >= cost["soglia"]]
    return {"platt": {"a": cost["platt_a"], "b": cost["platt_b"],
                      "ece_grezzo": round(_ece([r[0] for r in righe], giusti), 3), "ece_in_uso": round(_ece(prob, giusti), 3),
                      "brier_grezzo": round(sum((r[0] - r[1]) ** 2 for r in righe) / n, 3),
                      "brier_in_uso": round(sum((prob[i] - giusti[i]) ** 2 for i in range(n)) / n, 3)},
            "conformale": {"alpha": CONFORMALE_ALPHA, "q": cost["q"],
                           "copertura": round(sum(v >= 1 - cost["q"] for v in vere) / n, 2)},
            "soglia": {"valore": cost["soglia"], "automatici": len(sopra),
                       "precisione": round(sum(r[1] for r in sopra) / len(sopra), 2) if sopra else 0.0,
                       "copertura": round(len(sopra) / n, 2)}}


def deriva_costanti(inc: dict, soglia_cv: float | None, cost: dict, modo: str = "base", tolleranza: dict | None = None) -> dict:
    """Differenza fra le costanti ristimate da questa misura (Platt a/b e q di `inc`, soglia mediana della validazione
    incrociata) e quelle in uso. Oltre la tolleranza, o con costanti in uso che non calibrano meglio del grezzo, `avviso` dice
    «ricalibrare» e le righe da cambiare: è un avviso (la misura esce 0), non un errore."""
    tol = tolleranza or DERIVA_TOLLERANZA
    stima = {"platt_a": inc["platt"]["a"], "platt_b": inc["platt"]["b"], "q": inc["conformale"]["q"], "soglia": soglia_cv}
    d: dict = {"tolleranza": tol}
    supera = []
    for k, v in stima.items():
        if v is None:
            continue
        d[k] = {"in_uso": cost[k], "ristimata": v, "differenza": round(v - cost[k], 3)}
        if abs(v - cost[k]) > tol[k]:
            supera.append(k)
    d["supera"] = supera
    uso = inc.get("costanti_in_uso") or {}
    motivi = [f"{k} si scosta di {d[k]['differenza']:+} (tolleranza {tol[k]})" for k in supera]
    if uso and uso["platt"]["ece_in_uso"] >= uso["platt"]["ece_grezzo"]:
        motivi.append(f"con le costanti in uso l'errore di calibrazione ({uso['platt']['ece_in_uso']}) non scende sotto il grezzo "
                      f"({uso['platt']['ece_grezzo']})")
    if uso and uso["conformale"]["copertura"] < 1 - CONFORMALE_ALPHA - 0.05:
        motivi.append(f"la copertura conforme in uso è {uso['conformale']['copertura']:.0%}, sotto il nominale {1 - CONFORMALE_ALPHA:.0%}")
    d["ricalibrare"] = bool(motivi)
    d["avviso"] = None
    if motivi:
        if modo == "completo":
            nuove = (f'COSTANTI_COLLOCA["completo"] = {{"soglia": {soglia_cv}, "platt_a": {stima["platt_a"]}, '
                     f'"platt_b": {stima["platt_b"]}, "q": {stima["q"]}}}')
        else:
            nuove = (f"PLATT_A, PLATT_B = {stima['platt_a']}, {stima['platt_b']}; CONFORMALE_Q = {stima['q']}; "
                     f"SOGLIA_COLLOCA = {soglia_cv}")
        d["avviso"] = ("ricalibrare: " + "; ".join(motivi) + f". Costanti suggerite (scripts/piano_ripresa.py): {nuove}. "
                       "Poi rimisurare e aggiornare la riga di data e nodi accanto alla costante.")
    return d


def _aurc(righe: list[tuple[float, bool]]) -> float:
    """Area sotto la curva precisione-copertura: precisione media delle prime k collocazioni più sicure, per k = 1..n."""
    r = sorted(righe, key=lambda t: -t[0])
    c = tot = 0.0
    for i, t in enumerate(r, 1):
        c += t[1]
        tot += c / i
    return tot / len(r) if r else 0.0


def _richiesta_serie(p: dict, serie: str) -> str:
    """La richiesta provata per un nodo: «titolo», o le prime quindici parole della Chiusura («chiusura15»)."""
    if serie == "chiusura15":
        return " ".join(p["campi"].get("Chiusura", "").split()[:15])
    if serie == "fonte":  # il testo della richiesta com'è stata scritta: il campo Fonte, che non entra nel corpus
        return p["campi"].get("Fonte", "")
    return p["titolo"]


def _prove_colloca(punti: list[dict], ondate: set[str], solo_dal: str | None, modo: str, serie: str, modello=None) -> dict:
    """Il leave-one-out: per ogni nodo, la sua richiesta collocata senza di lui. Dà le righe (fiducia, giusta), il
    punteggio dell'ondata vera, i punteggi di ogni ondata e l'ondata vera."""
    per_id = {p["id"]: p for p in punti}
    prove = [p for p in punti if not solo_dal or p["campi"].get("Dal") == solo_dal]
    if serie == "fonte":
        prove = [p for p in prove if len(p["campi"].get("Fonte", "").split()) >= HOOK_COLLOCA_MIN_PAROLE]
    if modo == "completo":
        modello = modello or _modello_completo(punti, ondate)
        modello.precarica([_richiesta_serie(p, serie) for p in prove])
    out = {"prove": prove, "righe": [], "veri": [], "esiti": [], "vere": [], "tipi": []}
    for p in prove:
        e = colloca(_richiesta_serie(p, serie), punti, ondate, None, escludi=p["id"], modo=modo, modello=modello)
        vera = radice_ondata(p, per_id, ondate)
        out["righe"].append((e["punteggi"][e["padre"]["ondata"]] if e["padre"] else 0.0, bool(e["padre"]) and e["padre"]["ondata"] == vera))
        out["veri"].append(e["punteggi"].get(vera, 0.0))
        out["esiti"].append(e["punteggi"])
        out["vere"].append(vera)
        out["tipi"].append(e["tipo"] or "")
    return out


def misura_scrittura(righe: list[tuple[float, bool]], tipi: list[str], soglia: float | None,
                     soglia_suggerimento: float = SOGLIA_COLLOCA) -> dict | None:
    """Quanti nodi l'hook scriverebbe da sé nel leave-one-out e quanti nell'ondata giusta, con IC95 di Wilson: sopra la soglia di
    scrittura (`sopra`) e togliendo le richieste che somigliano a un nodo che c'è (`hook`, come fa l'hook), contro il solo
    suggerimento sopra la soglia del suggerimento (`suggerimento`); più la validazione incrociata della soglia (`cv`)."""
    if soglia is None or not righe:
        return None
    n = len(righe)

    def conta(scelte):
        k = sum(1 for _, g in scelte if g)
        lo, hi = wilson(k, len(scelte))
        return {"automatici": len(scelte), "giusti": k, "sbagliati": len(scelte) - k, "copertura": round(len(scelte) / n, 2),
                "precisione": round(k / len(scelte), 2) if scelte else 0.0, "ic95": [round(lo, 2), round(hi, 2)]}
    sopra = [(r[0], r[1]) for r in righe if r[0] >= soglia]
    hook = [(r[0], r[1]) for r, tp in zip(righe, tipi) if r[0] >= soglia and not tp.startswith("espansione")]
    sugg = [(r[0], r[1]) for r in righe if r[0] >= soglia_suggerimento]
    return {"soglia": soglia, "sopra": conta(sopra), "hook": conta(hook), "suggerimento": conta(sugg),
            "cv": cv_annidata(righe) if n >= 30 else None}


def misura_colloca(punti: list[dict], ondate: set[str], solo_dal: str | None = None, modo: str = "base",
                   serie: str = "titolo", modello=None, prove: dict | None = None) -> dict:
    """Leave-one-out: ogni nodo (il suo titolo come richiesta, o le prime quindici parole della Chiusura con
    `serie="chiusura15"`) è collocato senza se stesso, e si confronta l'ondata consigliata con la sua. Dà esattezza,
    copertura e precisione sopra soglia, la base (l'ondata più grande), la soglia per validazione incrociata
    (`soglia_cv`) e l'incertezza. `modo` sceglie le costanti (soglia, q) e il motore («base» stdlib, «completo» S10)."""
    cost = COSTANTI_COLLOCA[modo]
    pv = prove or _prove_colloca(punti, ondate, solo_dal, modo, serie, modello)
    righe, veri, vere = pv["righe"], pv["veri"], pv["vere"]
    n = len(pv["prove"])
    dimensioni = [sum(1 for v in e.values() if v >= 1 - cost["q"]) for e in pv["esiti"]]
    coperti = [v >= 1 - cost["q"] for v in veri]
    giuste = sum(r[1] for r in righe)
    sopra = [r for r in righe if r[0] >= cost["soglia"]]
    auto, auto_giuste = len(sopra), sum(r[1] for r in sopra)
    tutte = Counter(vere)
    scrittura = misura_scrittura(righe, pv["tipi"], SOGLIA_COLLOCA_SCRIVI.get(modo), cost["soglia"]) if n >= 30 else None
    matrice = y = None
    if modo == "completo" and n >= 30:
        # MAPIE vuole righe che sommano 1 (tolleranza stretta): i punteggi arrotondati a 4 cifre si rinormalizzano, e il
        # punteggio dell'ondata vera per il conformale a mano è lo stesso della matrice, così i due calcoli si confrontano.
        classi = sorted({radice_ondata(p, {x["id"]: x for x in punti}, ondate) for p in punti})
        matrice = [[e.get(c, 0.0) for c in classi] for e in pv["esiti"]]
        matrice = [[x / sum(r) for x in r] if sum(r) else r for r in matrice]
        y = [classi.index(v) for v in vere]
        veri = [matrice[i][y[i]] for i in range(n)]
        dimensioni = [sum(1 for x in r if x >= 1 - cost["q"]) for r in matrice]
        coperti = [veri[i] >= 1 - cost["q"] for i in range(n)]
    cv = soglia_cv(righe) if n >= 30 else None
    inc = None
    if cv:
        inc = incertezza_colloca(righe, veri, matrice=matrice, y=y)
        inc["costanti_in_uso"] = costanti_in_uso(righe, veri, cost)
        inc["deriva"] = deriva_costanti(inc, cv["soglia_mediana"], cost, modo)
    return {"modo": modo, "serie": serie, "nodi": n, "esatti": giuste, "esattezza": round(giuste / n, 2) if n else 0.0,
            "aurc": round(_aurc(righe), 3),
            "automatici": auto, "automatici_giusti": auto_giuste,
            "precisione_automatici": round(auto_giuste / auto, 2) if auto else 0.0,
            "copertura": round(auto / n, 2) if n else 0.0,
            "base": round(max(tutte.values()) / n, 2) if n else 0.0, "soglia": cost["soglia"],
            "cv": cv, "scrittura": scrittura,
            "incertezza": (inc
                           | {"dubbie": round(1 - len(sopra) / n, 2),
                              "insieme_medio": round(sum(dimensioni) / n, 2),
                              "insieme_singoli": round(sum(d == 1 for d in dimensioni) / n, 2),
                              "coperti_con_costanti": round(sum(coperti) / n, 2)}) if inc else None}


def confronto_modi(punti: list[dict], ondate: set[str], serie: str = "titolo", solo_dal: str | None = None,
                   modello=None, boot: int = 1000, prove_completo: dict | None = None) -> dict:
    """Modo completo contro modo base sugli stessi nodi (a paia): AURC, differenza con IC95 bootstrap (ricampionamento dei
    nodi, `random.Random(5)`), ondate giuste e test del segno sui nodi in cui i due modi differiscono."""
    a = _prove_colloca(punti, ondate, solo_dal, "base", serie)
    b = prove_completo or _prove_colloca(punti, ondate, solo_dal, "completo", serie, modello)
    n = len(a["righe"])
    rnd = random.Random(5)
    diff = []
    for _ in range(boot):
        ix = [rnd.randrange(n) for _ in range(n)]
        diff.append(_aurc([b["righe"][i] for i in ix]) - _aurc([a["righe"][i] for i in ix]))
    diff.sort()
    vinti = sum(1 for x, y in zip(a["righe"], b["righe"]) if y[1] and not x[1])
    persi = sum(1 for x, y in zip(a["righe"], b["righe"]) if x[1] and not y[1])
    m = vinti + persi
    k = min(vinti, persi)
    p_segno = min(1.0, 2 * sum(math.comb(m, i) for i in range(k + 1)) / 2 ** m) if m else 1.0
    da, db = _aurc(a["righe"]), _aurc(b["righe"])
    return {"serie": serie, "nodi": n, "aurc_base": round(da, 3), "aurc_completo": round(db, 3),
            "delta_aurc": round(db - da, 3), "ic95": [round(diff[int(0.025 * boot)], 3), round(diff[int(0.975 * boot) - 1], 3)],
            "esatti_base": sum(r[1] for r in a["righe"]), "esatti_completo": sum(r[1] for r in b["righe"]),
            "guadagnati": vinti, "persi": persi, "p_segno": round(p_segno, 3)}


def testo_colloca(e: dict) -> str:
    modo = f"modo {e['modo']}" + (f", ripiego: {e['ripiego']}" if e.get("ripiego") else "")
    if not e["padre"]:
        return f"colloca [{modo}]: nessuna parola della richiesta compare nel piano: serve una card, nessuna posizione da proporre."
    r = [f"colloca [{modo}]: ondata {e['padre']['ondata']} {e['padre']['titolo']} · {e['tipo']} · fiducia {e['fiducia']:.2f} "
         f"(soglia {e['soglia']:.2f}) · probabilità stimata che sia giusta {e['probabilita']:.0%}"]
    if e["azione"] == "aggiungi":
        r.append(f"sopra la soglia: aggiungere il punto sotto {e['padre']['ondata']} (numero libero nel piano: {e['prossimo_id']}; "
                 "controllare le PR aperte, che prenotano numeri non ancora nel piano)")
    else:
        r.append("sotto la soglia: card con le prime posizioni, la prima è la consigliata")
    r.append(f"ondate possibili (insieme conformale, copertura attesa {1 - CONFORMALE_ALPHA:.0%}): {', '.join(e['ondate_possibili'])}"
             + (" · una sola: poco dubbio" if len(e["ondate_possibili"]) == 1 else f" · {len(e['ondate_possibili'])} candidate: dubbia"))
    for i, x in enumerate(e["posizioni"][:3], 1):
        r.append(f"  {i}. ondata {x['ondata']} {x['titolo_ondata']} · quota {x['quota']:.2f} · nodo più vicino {x['nodo_piu_vicino']}")
    for x in e["vicini"]:
        r.append(f"  vicino {x['nodo']} ({x['ondata']}) {x['punteggio']}: {x['titolo'][:90]}")
    return "\n".join(r)


def testo_misura_colloca(m: dict) -> str:
    modo = f"modo {m['modo']}" + (f", ripiego: {m['ripiego']}" if m.get("ripiego") else "")
    r = (f"colloca [{modo}, serie {m['serie']}]: {m['nodi']} nodi provati, ondata giusta {m['esatti']} ({m['esattezza']:.0%}); "
         f"base (sempre l'ondata più grande) {m['base']:.0%}; AURC {m['aurc']:.3f}; "
         f"sopra la soglia {m['soglia']:.2f}: {m['automatici']} automatici ({m['copertura']:.0%}), giusti {m['automatici_giusti']} ({m['precisione_automatici']:.0%})")
    if m["cv"]:
        r += (f"; validazione incrociata (bersaglio {m['cv']['bersaglio']:.2f}): soglia mediana {m['cv']['soglia_mediana']}, "
              f"fuori campione copertura {m['cv']['copertura']:.0%}, precisione {m['cv']['precisione']:.0%}")
    if m.get("scrittura"):
        s = m["scrittura"]
        r += (f"\nscrittura dell'hook (soglia {s['soglia']:.2f}): sopra soglia {s['sopra']['automatici']} nodi ({s['sopra']['copertura']:.0%}), "
              f"giusti {s['sopra']['giusti']} ({s['sopra']['precisione']:.0%}, IC95 [{s['sopra']['ic95'][0]:.2f}; {s['sopra']['ic95'][1]:.2f}]); "
              f"senza le richieste che somigliano a un nodo che c'è: {s['hook']['automatici']} ({s['hook']['copertura']:.0%}), giusti "
              f"{s['hook']['giusti']} ({s['hook']['precisione']:.0%}, IC95 [{s['hook']['ic95'][0]:.2f}; {s['hook']['ic95'][1]:.2f}]); "
              f"il solo suggerimento (soglia {m['soglia']:.2f}): {s['suggerimento']['automatici']} ({s['suggerimento']['copertura']:.0%}), "
              f"giusti {s['suggerimento']['giusti']} ({s['suggerimento']['precisione']:.0%})")
        if s["cv"]:
            c = s["cv"]
            r += (f"; validazione incrociata (bersaglio {c['bersaglio']:.2f}): soglia mediana {c['soglia_mediana']}, fuori campione "
                  f"copertura {c['copertura']:.0%}, precisione {c['precisione']:.0%} (IC95 [{c['ic95'][0]:.2f}; {c['ic95'][1]:.2f}])")
    if m["incertezza"]:
        i = m["incertezza"]
        r += (f"; incertezza: errore di calibrazione {i['platt']['ece_prima']} → {i['platt']['ece_dopo']} con Platt "
              f"(a {i['platt']['a']}, b {i['platt']['b']}); insieme conformale al {1 - CONFORMALE_ALPHA:.0%}: "
              f"q {i['conformale']['q']}, copertura fuori campione {i['conformale']['copertura']:.0%}, "
              f"{i['insieme_medio']} ondate in media, {i['insieme_singoli']:.0%} con una sola; "
              f"dubbie (sotto soglia) {i['dubbie']:.0%}")
        u, dv = i["costanti_in_uso"], i["deriva"]
        r += (f"\ncostanti in uso (a {u['platt']['a']}, b {u['platt']['b']}, q {u['conformale']['q']}, soglia {u['soglia']['valore']}): "
              f"errore di calibrazione {u['platt']['ece_grezzo']} grezzo → {u['platt']['ece_in_uso']}, Brier {u['platt']['brier_grezzo']} → "
              f"{u['platt']['brier_in_uso']}, copertura conforme {u['conformale']['copertura']:.0%}; sopra la soglia "
              f"{u['soglia']['automatici']} nodi ({u['soglia']['copertura']:.0%}), precisione {u['soglia']['precisione']:.0%}")
        r += "; deriva ristimate - in uso: " + ", ".join(f"{k} {dv[k]['differenza']:+}" for k in ("platt_a", "platt_b", "q", "soglia") if k in dv)
        r += f" (tolleranza {', '.join(f'{k} {v}' for k, v in dv['tolleranza'].items())})"
        if dv["avviso"]:
            r += "\nAVVISO " + dv["avviso"]
        if "copertura_mapie" in i["conformale"]:
            c = i["conformale"]
            r += (f"; MAPIE: copertura {c['copertura_mapie']:.0%}, {c['insieme_medio_fuori_campione']} ondate in media fuori campione, "
                  f"{'uguale' if c['mapie_uguale_al_calcolo_a_mano'] else 'DIVERSO'} dal calcolo a mano")
    if m.get("confronto_base"):
        c = m["confronto_base"]
        r += (f"\nconfronto col modo base ({c['nodi']} nodi, stesse richieste): AURC {c['aurc_base']:.3f} → {c['aurc_completo']:.3f}, "
              f"differenza {c['delta_aurc']:+.3f} (IC95 [{c['ic95'][0]:+.3f}, {c['ic95'][1]:+.3f}]); ondate giuste "
              f"{c['esatti_base']} → {c['esatti_completo']} (guadagnate {c['guadagnati']}, perse {c['persi']}, test del segno p={c['p_segno']})")
    return r


def misura_mensile(punti: list[dict], oggi: dt.date, titoli: list[str] | None) -> str:
    """La riga del mese per il CHANGELOG: pezzi persi e punti oltre soglia (regola 16)."""
    persi = rientri(punti, oggi, {"misurata": False}, titoli)
    scaduti = sum(1 for x in potatura(punti, oggi) if "giorni" in x)
    return f"{oggi.strftime('%Y-%m')} · pezzi persi emersi dalla riconciliazione: {len(persi)} · punti oltre {SOGLIA_ETA} giorni: {scaduti} · punti: {len(punti)}"


# ---- R-139, seguito: hook all'avvio del thread, card sotto soglia, registro degli esiti ----
# L'hook (`--hook-prompt`, UserPromptSubmit) ha tre valori, nella costante `HOOK_COLLOCA_AZIONE` o nella variabile
# `COLLOCA_HOOK` (che vince); per spegnerlo senza toccare il codice anche `PIANO_RIPRESA_OFF=1` o il file `.piano-off`:
#  - «suggerisce»: dice ondata, tipo e prossimo id, e non scrive mai nel piano;
#  - «soglia» (predefinito, decisione di Jfs del 10/12 «modifica se riesce a individuare decentemente invece di suggerire»):
#    se la fiducia è sopra `SOGLIA_COLLOCA_SCRIVI` (0,60 nel modo base: precisione fuori campione 85-87%, copertura 20-22%) AGGIUNGE
#    il nodo al piano (non lo committa); sotto quella soglia, e in ogni caso in cui non può scrivere, ripiega su «suggerisce»;
#  - «spento»: niente. Un valore sconosciuto vale «spento», mai una scrittura.
# QUANDO SCRIVE (tutte insieme): la richiesta è la prima del thread (marcatore per `session_id`, che deve esserci), non cita un
# nodo né dichiara «Nodo:», la fiducia è sopra la soglia di scrittura, la richiesta NON somiglia a un nodo che c'è (tipo
# «espansione»: lì il thread prende quel nodo, un nodo nuovo sarebbe un doppione), il piano è in git e SENZA modifiche non committate, la
# stessa richiesta non è già stata scritta oggi, e dopo la scrittura `controlla` non trova errori nuovi.
# COME SI ANNULLA: `git checkout -- plans/PIANO-RIPRESA-ORCHESTRATA.md` (il nodo non è committato), o `git revert` se il thread
# l'ha già committato; l'hook ripristina da sé il piano se la scrittura o il controllo falliscono.
HOOK_COLLOCA_AZIONE = "soglia"
HOOK_COLLOCA_MODO = "base"      # il completo costa ~30 s: nell'hook solo il base (0,13 s); cambiarlo vuole un timeout più alto
HOOK_COLLOCA_TIMEOUT = 5.0      # secondi: scaduti, l'hook esce 0 in silenzio e non marca il thread
HOOK_COLLOCA_MIN_PAROLE = 5     # sotto, il testo non è una richiesta («ok», «procedi»): niente suggerimento
#: Gli avvisi automatici (notifiche di sistema, relè del coordinatore) arrivano come prompt ma non sono una richiesta
#: dell'utente: l'hook li lascia passare senza collocarli e senza marcare il thread (visto in un thread vero, 11/12).
RE_NON_UMANO = re.compile(r"NOT USER INPUT|SYSTEM NOTIFICATION|<task-notification|<coordinator-relay|NON-USER SOURCE", re.I)
REGISTRO_COLLOCA = Path("plans") / "colloca-esiti.jsonl"
RE_DATI_PERSONALI = re.compile(r"https?://\S+|\S+@\S+|@\w+|cmsg_\w+|\b\d{6,}\b")


def richiesta_breve(testo: str, parole: int = 12, massimo: int = 100) -> str:
    """La richiesta in forma breve per il registro, che sta in un repo pubblico: via indirizzi, link, @nome, id di card e
    numeri lunghi; al più 12 parole e 100 caratteri. I nomi propri scritti in chiaro non si riconoscono: restano."""
    pulito = RE_DATI_PERSONALI.sub(" ", testo)
    return " ".join(pulito.split()[:parole])[:massimo].strip()


def _leggi_registro_colloca(radice: Path) -> list[dict]:
    f = radice / REGISTRO_COLLOCA
    if not f.is_file():
        return []
    righe = []
    for r in f.read_text(encoding="utf-8").splitlines():
        try:
            d = json.loads(r)
        except ValueError:
            continue
        if isinstance(d, dict) and d.get("id"):
            righe.append(d)
    return righe


def id_colloca(richiesta: str, oggi: str) -> str:
    """L'id della collocazione: dipende dal giorno e dalla richiesta breve, così la stessa richiesta non si registra due volte."""
    return "C-" + hashlib.sha1(f"{oggi}|{richiesta_breve(richiesta)}".encode("utf-8")).hexdigest()[:8]


def registra_colloca(e: dict, radice: Path, oggi: str, azione: str | None = None) -> str:
    """Accoda la collocazione al registro (jsonl, solo in coda) e dà l'id; la stessa richiesta breve nello stesso giorno
    non si ripete. `esito_reale` resta vuoto finché il nodo non nasce (`--colloca-esito`). Non tocca il piano.
    `azione`: «suggerito», «card» o «scritto» (l'hook ha aggiunto il nodo); senza, la ricava dall'esito."""
    breve = richiesta_breve(e["richiesta"])
    i = id_colloca(e["richiesta"], oggi)
    if any(r["id"] == i and "richiesta" in r for r in _leggi_registro_colloca(radice)):
        return i
    f = radice / REGISTRO_COLLOCA
    f.parent.mkdir(parents=True, exist_ok=True)
    riga = {"id": i, "data": oggi, "richiesta": breve, "modo": e["modo"], "proposta": (e.get("padre") or {}).get("ondata"),
            "probabilita": e["probabilita"], "fiducia": e["fiducia"],
            "azione": azione or ("suggerito" if e["azione"] == "aggiungi" else "card"), "esito_reale": None}
    with f.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(riga, ensure_ascii=False) + "\n")
    return i


def registra_esito_colloca(radice: Path, i: str, ondata: str, oggi: str) -> bool:
    """Accoda l'ondata davvero scelta per la collocazione `i`; l'ultima vince. False se l'id non c'è."""
    if not any(r["id"] == i and "richiesta" in r for r in _leggi_registro_colloca(radice)):
        return False
    with (radice / REGISTRO_COLLOCA).open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"id": i, "esito_reale": ondata, "data": oggi}, ensure_ascii=False) + "\n")
    return True


def colloca_senza_riga(punti: list[dict], radice: Path) -> list[str]:
    """Gli errori di `--check` per i nodi `Collocato-da: hook C-…` la cui collocazione non è in `plans/colloca-esiti.jsonl`:
    il thread che ha ricevuto il nodo committa anche la riga del registro, nella sua PR (R-139). Una sola riga di collocazione
    basta (un esito da solo no: l'id deve avere la sua `richiesta`)."""
    visti = {r["id"] for r in _leggi_registro_colloca(radice) if "richiesta" in r}
    errori = []
    for p in punti:
        m = re.search(r"\bhook (C-[0-9a-f]+)", p["campi"].get("Collocato-da", ""))
        if m and m.group(1) not in visti:
            errori.append(f"{p['id']}: Collocato-da {m.group(1)} non ha la sua riga in {REGISTRO_COLLOCA}: "
                          "committa il registro insieme al nodo (l'hook scrive tutti e due nel checkout)")
    return errori


def esito_al_visto(radice: Path, nuovo_testo: str, nodo: str, oggi: str) -> str | None:
    """Quando un nodo con `Collocato-da: hook C-…` riceve il Visto, registra l'ondata davvero scelta (la radice dei suoi
    Padre) per quell'id, così `--colloca-esiti` conta senza lavoro a mano. Dà l'ondata registrata, o None se non c'era niente
    da fare: nodo senza `Collocato-da`, registro o id mancanti, esito già uguale. Non solleva MAI: il Visto non dipende da qui."""
    try:
        punti = leggi(nuovo_testo)
        per_id = {p["id"]: p for p in punti}
        n = per_id.get(nodo)
        m = re.search(r"\bhook (C-[0-9a-f]+)", n["campi"].get("Collocato-da", "")) if n else None
        if not m:
            return None
        ondata = radice_ondata(n, per_id, ondate_del_testo(nuovo_testo))
        cid = m.group(1)
        voci = [r for r in _leggi_registro_colloca(radice) if r["id"] == cid]
        if not any("richiesta" in r for r in voci):
            return None
        ultimo = next((r["esito_reale"] for r in reversed(voci) if r.get("esito_reale")), None)
        if ultimo == ondata:
            return None
        return ondata if registra_esito_colloca(radice, cid, ondata, oggi) else None
    except Exception:  # noqa: BLE001 - il Visto non si ferma per un registro rotto
        return None


def esiti_colloca(radice: Path) -> dict:
    """La percentuale di collocazioni automatiche giuste: la proposta contro l'ondata davvero scelta (ultimo esito per id).
    Conta solo quelle con l'esito noto; le card sono a parte (la consigliata coincide con la scelta?)."""
    voci: dict[str, dict] = {}
    for r in _leggi_registro_colloca(radice):
        if "richiesta" in r:
            voci.setdefault(r["id"], dict(r))
        elif r["id"] in voci:
            voci[r["id"]]["esito_reale"] = r.get("esito_reale")
    auto = [v for v in voci.values() if v.get("azione") in ("suggerito", "scritto")]
    card = [v for v in voci.values() if v.get("azione") == "card"]
    a_noti = [v for v in auto if v.get("esito_reale")]
    c_noti = [v for v in card if v.get("esito_reale")]
    giuste = sum(1 for v in a_noti if v["proposta"] == v["esito_reale"])
    return {"automatiche": len(auto), "scritte": sum(1 for v in auto if v.get("azione") == "scritto"), "automatiche_con_esito": len(a_noti), "automatiche_giuste": giuste,
            "percentuale": (giuste / len(a_noti)) if a_noti else None,
            "card": len(card), "card_con_esito": len(c_noti),
            "card_consigliata_giusta": sum(1 for v in c_noti if v["proposta"] == v["esito_reale"]),
            "senza_esito": len(voci) - len(a_noti) - len(c_noti)}


def testo_esiti_colloca(s: dict) -> str:
    if not s["automatiche"] and not s["card"]:
        return "colloca: nessuna collocazione registrata"
    if s["percentuale"] is None:
        riga = f"collocate in automatico giuste: nessun esito ancora ({s['automatiche']} collocazioni automatiche)"
    else:
        riga = (f"collocate in automatico giuste: {s['percentuale']:.0%} ({s['automatiche_giuste']} su "
                f"{s['automatiche_con_esito']} con esito noto, {s['automatiche']} automatiche in tutto)")
    if s.get("scritte"):
        riga += f" · di cui scritte nel piano dall'hook {s['scritte']}"
    riga += f" · card {s['card']} (esito noto {s['card_con_esito']}, consigliata giusta {s['card_consigliata_giusta']})"
    return riga + f" · senza esito ancora {s['senza_esito']}"


def card_colloca(e: dict) -> dict | None:
    """Il testo di una card di scelta per una collocazione dubbia (uscita 3): una scelta, spiegata in parole chiare, con le
    ondate possibili (l'insieme conformale, almeno due) e le loro probabilità stimate, e come consigliata il nodo padre più
    vicino. Non posta niente: lo usa il coordinatore. Sopra la soglia non c'è card (None)."""
    if e["azione"] != "card":
        return None
    breve = richiesta_breve(e["richiesta"])
    if not e["padre"]:
        testo = (f"Dove va la richiesta «{breve}»? Nessuna parola della richiesta compare nel piano, quindi non c'è una posizione "
                 "da proporre. Serve che tu la collochi a parole.")
        return {"titolo": "Dove entra questa richiesta nel piano", "domanda": testo, "opzioni": [
                {"ondata": None, "etichetta": "la colloco io a parole", "consigliata": False}], "consigliata": None, "testo": testo}
    cost = COSTANTI_COLLOCA[e["modo"]]
    pos = {x["ondata"]: x for x in e["posizioni"]}
    prime = [x["ondata"] for x in e["posizioni"]]  # le prime tre posizioni, per punteggio
    ordine = [o for o in prime if o in e["ondate_possibili"]]
    for o in prime:
        if len(ordine) >= 2:
            break
        if o not in ordine:
            ordine.append(o)
    altre = [o for o in e["ondate_possibili"] if o not in prime]  # possibili ma oltre la terza: dette, non proposte
    opzioni = []
    for k, o in enumerate(ordine):
        x = pos.get(o, {"titolo_ondata": "", "nodo_piu_vicino": None})
        opzioni.append({"ondata": o, "titolo_ondata": x["titolo_ondata"], "nodo_padre": x["nodo_piu_vicino"],
                        "probabilita": round(_platt(e["punteggi"].get(o, 0.0), cost["platt_a"], cost["platt_b"]), 2),
                        "quota": round(e["punteggi"].get(o, 0.0), 2), "consigliata": k == 0})
    opzioni.append({"ondata": None, "etichetta": "nessuna di queste: la colloco io a parole", "consigliata": False})
    c = opzioni[0]
    consigliata = {"ondata": c["ondata"], "nodo_padre": c["nodo_padre"],
                   "etichetta": f"sotto {c['nodo_padre']}, ondata {c['ondata']} {c['titolo_ondata']}".strip()}
    r = [f"Dove entra nel piano la richiesta «{breve}»?",
         f"Il calcolo non è abbastanza sicuro (fiducia {e['fiducia']:.2f}, soglia {e['soglia']:.2f}, modo {e['modo']}): due o più "
         "ondate sono plausibili. Scegli una posizione; la probabilità è una stima, non una garanzia."]
    for n, o in enumerate(opzioni, 1):
        if o["ondata"] is None:
            r.append(f"  {n}. {o['etichetta']}")
        else:
            r.append(f"  {n}. ondata {o['ondata']} {o['titolo_ondata']} · probabilità stimata {o['probabilita']:.0%} · "
                     f"accanto a {o['nodo_padre']}" + (" · CONSIGLIATA" if o["consigliata"] else ""))
    if altre:
        r.append(f"Anche possibili, ma meno vicine: {', '.join(altre)}.")
    r.append(f"Consigliata: {consigliata['etichetta']}. Il numero libero nel piano è {e['prossimo_id']} (controllare le PR aperte).")
    return {"titolo": "Dove entra questa richiesta nel piano", "domanda": r[0], "opzioni": opzioni,
            "consigliata": consigliata, "altre_ondate": altre, "testo": "\n".join(r)}


class _Scaduto(Exception):
    pass


def _con_timeout(secondi: float, f, *a):
    """Esegue f(*a) con un timer di sistema (solo Unix, solo thread principale); senza il timer lo esegue e basta."""
    def scatta(_s, _f):
        raise _Scaduto()
    try:
        vecchio = signal.signal(signal.SIGALRM, scatta)
        signal.setitimer(signal.ITIMER_REAL, secondi)
    except (ValueError, AttributeError, OSError):
        return f(*a)
    try:
        return f(*a)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, vecchio)


def titolo_nodo(richiesta: str, massimo: int = 90) -> str:
    """Il titolo breve di un nodo preso dalla richiesta: la prima frase, senza indirizzi, @nome, id di card, R-nnn, grassetti
    e apici, a capo e con la maiuscola, al più `massimo` caratteri tagliati a una parola intera. Deterministico."""
    t = RE_DATI_PERSONALI.sub(" ", richiesta)
    t = RE_ID.sub(" ", t).replace("*", " ").replace("`", " ")
    frase = next((x for x in re.split(r"(?<=[.!?])\s+|\n", t) if x.strip()), "")
    frase = " ".join(frase.split()).strip(" .:;,-")
    if len(frase) > massimo:
        frase = frase[:massimo].rsplit(" ", 1)[0].rstrip(" .:;,-")
    return frase[:1].upper() + frase[1:]


def _costruisci_nodo(i: str, titolo: str, ondata: str, cid: str, oggi: str) -> list[str]:
    """Il nodo minimo che l'hook aggiunge, nella forma del piano: `[ ]`, nessun Visto, nessun Budget, nessun Thread, e i campi
    da completare dichiarati come tali (Chiusura, Misura «non verificabile»). Milestone `da-collocare` (transitorio, ADR-0177)."""
    return [f"- [ ] **{i}** {titolo}",
            f"  - Padre: {ondata} · Resp: thread (da assegnare) · Dip: — · Dal: {oggi} · Fonte: richiesta del thread, collocata "
            f"dall'hook di collocazione (ADR-0180) · Collocato-da: hook {cid} · Milestone: {MILESTONE_DA_COLLOCARE}",
            "  - Chiusura: da scrivere dal thread: il punto è stato aggiunto dall'hook alla prima richiesta e non ha ancora un criterio.",
            "  - Misura: non verificabile: da scrivere dal thread, il punto è appena collocato e non ha ancora un comando."]


def _inserisci_nodo(testo: str, ondata: str, nodo: list[str]) -> str | None:
    """Mette il nodo (con una riga vuota prima, come nel piano) dopo l'ultimo punto della sezione dell'ondata, riga dei
    sottopunti compresa; None se la sezione non ha punti. Non tocca nessun'altra riga."""
    righe = testo.split("\n")
    inizio = next((k for k, r in enumerate(righe) if (m := RE_ONDATA.match(r)) and m.group(1) == ondata), None)
    if inizio is None:
        return None
    fine, dentro, ultimo = len(righe), False, None
    for k in range(inizio + 1, len(righe)):
        r = righe[k]
        if r.startswith("## "):
            fine = k
            break
        if RE_PUNTO.match(r):
            dentro, ultimo = True, k
        elif dentro and r.strip() and r.startswith("  "):
            ultimo = k
        elif r.strip():
            dentro = False
    if ultimo is None:
        return None
    return "\n".join(righe[:ultimo + 1] + [""] + nodo + righe[ultimo + 1:fine] + righe[fine:])


class _ControlloFallito(Exception):
    pass


def _piano_pulito_in_git(radice: Path) -> bool:
    """Il piano è tracciato da git e non ha modifiche non committate (l'hook non scrive sul lavoro di un altro nodo)."""
    import subprocess
    r = subprocess.run(["git", "-C", str(radice), "status", "--porcelain", "--", str(PIANO)], capture_output=True, text=True,
                       timeout=3)
    return r.returncode == 0 and r.stdout.strip() == ""


def scrivi_nodo_piano(e: dict, prompt: str, radice: Path, cid: str, oggi: str) -> tuple[str | None, str]:
    """Aggiunge al piano il nodo della richiesta collocata (non committa). Dà (id del nodo, "") o (None, motivo per cui non
    ha scritto). Se la scrittura o il controllo falliscono ripristina il piano byte per byte. Mai su un piano con modifiche non
    committate. Il controllo è `controlla` (lo stesso di `--check`) e conta solo gli errori NUOVI."""
    f = radice / PIANO
    try:
        if not _piano_pulito_in_git(radice):
            return None, "il piano ha modifiche non committate, o non è in git"
    except Exception as exc:  # noqa: BLE001 — git assente o lento: non si scrive
        return None, f"git non risponde ({type(exc).__name__})"
    originale = f.read_bytes()
    try:
        testo = originale.decode("utf-8")
        ondata = e["padre"]["ondata"]
        i = e["prossimo_id"]
        titolo = titolo_nodo(prompt)
        if not i or not titolo:
            return None, "nessun id libero o nessun titolo ricavabile"
        versioni = versioni_milestone(radice)
        prima = set(controlla(leggi(testo), ondate_del_testo(testo) or None, versioni))
        nuovo = _inserisci_nodo(testo, ondata, _costruisci_nodo(i, titolo, ondata, cid, oggi))
        if nuovo is None:
            return None, f"l'ondata {ondata} non ha punti dove accodare"
    except Exception as exc:  # noqa: BLE001 — niente è stato scritto
        return None, f"preparazione fallita ({type(exc).__name__}: {exc})"
    try:
        f.write_text(nuovo, encoding="utf-8")
        punti = leggi(nuovo)
        nodo = next((p for p in punti if p["id"] == i), None)
        if nodo is None or nodo["campi"].get("Padre") != ondata:
            raise _ControlloFallito("il nodo scritto non si rilegge")
        dopo = set(controlla(punti, ondate_del_testo(nuovo) or None, versioni)) - prima
        if dopo:
            raise _ControlloFallito("; ".join(sorted(dopo))[:200])
    except BaseException as exc:  # noqa: BLE001 — anche il timeout: il piano torna com'era
        f.write_bytes(originale)
        return None, f"ripristinato: {exc}" if isinstance(exc, _ControlloFallito) else f"ripristinato ({type(exc).__name__})"
    return i, ""


def _marcatori_default() -> Path:
    import tempfile
    return Path(tempfile.gettempdir()) / "piano-colloca"


def esegui_hook_prompt(grezzo: str, radice: Path | None = None, marcatori: Path | None = None,
                       timeout: float | None = None) -> int:
    """UserPromptSubmit (R-139): alla prima richiesta di un thread chiama `colloca` (modo base). Con «suggerisce» dice
    all'agente ondata e prossimo id (additionalContext) e non scrive. Con «soglia» (predefinito), se la fiducia è sopra
    `SOGLIA_COLLOCA_SCRIVI`, AGGIUNGE il nodo al piano (`scrivi_nodo_piano`; condizioni e modo di annullare in testa alla
    sezione) e lo dice; se non può, ripiega sul suggerimento. Una volta per thread (marcatore per session_id: senza
    session_id l'hook non fa niente, perché non può sapere se il thread è lo stesso), silenzioso su «ok», comandi «/x»,
    testi che citano già un nodo o dichiarano «Nodo:». Accoda la riga del registro. Esce 0 sempre: un errore, un timeout o un
    piano illeggibile lasciano il thread libero."""
    radice = radice or RADICE
    try:
        azione = os.environ.get("COLLOCA_HOOK") or HOOK_COLLOCA_AZIONE
        if azione not in ("suggerisce", "soglia") or spento():
            return 0
        ev = json.loads(grezzo)
        prompt = ev.get("prompt") if isinstance(ev, dict) else None
        if not isinstance(prompt, str) or not ev.get("session_id"):
            return 0
        prompt = re.sub(r"<system-reminder[^>]*>.*?</system-reminder[^>]*>", " ", prompt, flags=re.S).strip()
        if (prompt.startswith("/") or len(prompt.split()) < HOOK_COLLOCA_MIN_PAROLE or RE_ID.search(prompt)
                or RE_NODO.search(prompt) or RE_NON_UMANO.search(prompt[:300])):
            return 0
        sessione = re.sub(r"[^\w.-]", "_", str(ev["session_id"]))[:80]
        marcatori = marcatori or _marcatori_default()
        marcatore = marcatori / sessione
        if marcatore.exists():
            return 0
        testo = (radice / PIANO).read_text(encoding="utf-8")
        punti, ondate = leggi(testo), ondate_del_testo(testo)
        if not punti:
            return 0
        t = prompt[:1200]
        e = _con_timeout(HOOK_COLLOCA_TIMEOUT if timeout is None else timeout, colloca, t, punti, ondate,
                         titoli_ondate(testo), None, HOOK_COLLOCA_MODO)
        try:
            marcatori.mkdir(parents=True, exist_ok=True)
            marcatore.write_text("", encoding="utf-8")
        except OSError:
            pass
        if not e["padre"]:
            return 0
        oggi = dt.date.today().isoformat()
        cid = id_colloca(e["richiesta"], oggi)
        scritto, perche_no = None, ""
        if azione == "soglia" and e["azione"] == "aggiungi":
            if not e["scrivibile"]:
                perche_no = (f"fiducia {e['fiducia']:.2f} sotto la soglia di scrittura "
                             f"{e['soglia_scrivi']:.2f}" if e["soglia_scrivi"] is not None else "il modo non ha una soglia di scrittura misurata")
            elif (e["tipo"] or "").startswith("espansione"):
                perche_no = (f"la richiesta somiglia al nodo {e['vicini'][0]['nodo']}: se è lo stesso lavoro si prende quello "
                             "(campo Thread), non si aggiunge un doppione")
            elif any(r["id"] == cid and "richiesta" in r for r in _leggi_registro_colloca(radice)):
                perche_no = "la stessa richiesta è già stata collocata oggi"
            else:
                scritto, perche_no = scrivi_nodo_piano(e, t, radice, cid, oggi)
        i = registra_colloca(e, radice, oggi, "scritto" if scritto else None)
        comando = f"python3 scripts/piano_ripresa.py --colloca-esito {i} <ondata o R-nnn>"
        if scritto:
            msg = (f"Collocazione automatica (R-139, modo {e['modo']}): la richiesta somiglia all'ondata {e['padre']['ondata']} "
                   f"«{e['padre']['titolo']}» ({e['tipo']}), probabilità stimata {e['probabilita']:.0%}, fiducia "
                   f"{e['fiducia']:.2f} sopra la soglia di scrittura {e['soglia_scrivi']:.2f}. L'hook ha AGGIUNTO al piano, non "
                   f"committato, il punto {scritto} «{titolo_nodo(t)}» sotto l'ondata {e['padre']['ondata']}, con Resp, Chiusura "
                   f"e Misura da completare e Milestone {MILESTONE_DA_COLLOCARE}. Tocca a te: scrivi Chiusura e Misura, controlla "
                   f"l'ondata (se è sbagliata cambia Padre e registra `{comando}`), dichiara «Nodo: {scritto}» nel commit e nella "
                   f"PR (un'altra PR potrebbe aver preso lo stesso numero: guarda le PR aperte) e aggiungi le righe di "
                   f"CHANGELOG, INDEX e memoria storica come per ogni nodo. Se il punto non ti serve: "
                   f"`git checkout -- plans/PIANO-RIPRESA-ORCHESTRATA.md`.")
        elif e["azione"] == "aggiungi":
            msg = (f"Collocazione automatica (R-139, modo {e['modo']}): la richiesta somiglia all'ondata {e['padre']['ondata']} "
                   f"«{e['padre']['titolo']}» ({e['tipo']}), probabilità stimata {e['probabilita']:.0%}, sopra la soglia "
                   f"{e['soglia']:.2f}. Se il lavoro è nuovo, il punto entra sotto quell'ondata; numero libero nel piano: "
                   f"{e['prossimo_id']} (controlla le PR aperte, che prenotano numeri non ancora nel piano). È un suggerimento: "
                   f"non scrive il piano"
                   + (f" (non l'ho scritto: {perche_no})" if perche_no else "")
                   + f". Quando il nodo nasce, registra l'ondata scelta: `{comando}`.")
        else:
            msg = (f"Collocazione dubbia (R-139, modo {e['modo']}): fiducia {e['fiducia']:.2f} sotto la soglia {e['soglia']:.2f}; "
                   f"ondate possibili {', '.join(e['ondate_possibili']) or e['padre']['ondata']}. Non aggiungere il nodo da te: "
                   "chiedi al coordinatore una card (il testo lo dà `python3 scripts/piano_ripresa.py --colloca \"<richiesta>\" "
                   f"--colloca-card`). Quando la scelta c'è, registrala: `{comando}`.")
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": msg}},
                         ensure_ascii=False))
    except _Scaduto:
        print("piano_ripresa: colloca troppo lento, hook saltato", file=sys.stderr)
    except Exception as exc:  # noqa: BLE001 — un hook rotto non ferma il thread
        print(f"piano_ripresa: errore interno dell'hook colloca ({type(exc).__name__}: {exc})", file=sys.stderr)
    return 0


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
    ap.add_argument("--corpo", default=None, metavar="FILE",
                    help="con --diff-nodo: il corpo della PR; con righe «Visto-lotto: R-nnn · k/n» vale il lotto di Visti (R-409)")
    ap.add_argument("--appesi", action="store_true",
                    help="piani aperti senza nodo e nodi provati con PR unita senza Visto (esegue i criteri; --check esce 1)")
    ap.add_argument("--senza-prove", action="store_true",
                    help="con --appesi: non esegue i criteri; contano tutti i nodi con criteri a comando (più severo)")
    ap.add_argument("--main", default=None, metavar="FILE",
                    help="con --diff-nodo: il piano di main; i nodi uguali a main sono arrivati da lì (riallineo, ADR-0169)")
    ap.add_argument("--visto", nargs=4, metavar=("NODO", "PR", "SHA", "CHI"), help="scrive [x] e Visto sul nodo (l'action al merge); registra anche l'esito di una collocazione dell'hook")
    ap.add_argument("--promozioni", action="store_true", help="chi può salire di canale e perché no (ADR-0099)")
    ap.add_argument("--schede-promozione", action="store_true",
                    help="il testo della scheda per Jfs di ogni nodo a cui manca solo il suo visto (non invia niente)")
    ap.add_argument("--proponi", default=None, metavar="NODO", help="scrive Promozione: oggi sul nodo pronto (la PR di promozione)")
    ap.add_argument("--corse", type=int, default=None, help="corse verdi su main, per la promozione a stable")
    ap.add_argument("--blocchi", default="", help="nodi con un 🔴, un bug o una misura peggiore, separati da virgola")
    ap.add_argument("--rientro", action="store_true", help="elenca le deviazioni e come riportarle nel piano")
    ap.add_argument("--limite", type=int, default=LIMITE, metavar="N",
                    help=f"righe per elenco di --ordine e per tipo di deviazione di --rientro (default {LIMITE}, 0 = tutte)")
    ap.add_argument("--thread", default=None, help="thread.tsv del piano (titolo, stato, ultimo movimento; le righe chiuse si scartano) o JSON con i titoli dei thread aperti")
    ap.add_argument("--colloca", default=None, metavar="TESTO",
                    help="dove entra una richiesta nuova: ondata, tipo, fiducia (modo base o completo, soglia misurata; R-139). Esce 0 sopra la soglia, 3 sotto")
    ap.add_argument("--colloca-card", action="store_true",
                    help="con --colloca: il testo della card di scelta se l'esito è dubbio (uscita 3), altrimenti «nessuna card» (uscita 0); "
                         "con --json la card in JSON. Non posta niente")
    ap.add_argument("--colloca-registra", action="store_true",
                    help="con --colloca: accoda la collocazione a plans/colloca-esiti.jsonl (l'hook lo fa da sé); scrive solo lì")
    ap.add_argument("--colloca-esito", nargs=2, metavar=("ID", "ONDATA"),
                    help="registra l'ondata davvero scelta (lettera, o un R-nnn che si risolve nella sua ondata) per la collocazione ID")
    ap.add_argument("--colloca-esiti", action="store_true",
                    help="la percentuale di collocazioni automatiche giuste (proposta contro ondata scelta), per il riepilogo del lunedì")
    ap.add_argument("--hook-prompt", action="store_true",
                    help="evento UserPromptSubmit su stdin: alla prima richiesta del thread, sopra la soglia di scrittura aggiunge il nodo al piano "
                         "(non lo committa; solo su un piano pulito in git; si annulla con git checkout), altrimenti suggerisce ondata e "
                         "prossimo id (modo base, timeout, esce sempre 0; costante HOOK_COLLOCA_AZIONE: soglia|suggerisce|spento)")
    ap.add_argument("--colloca-misura", action="store_true",
                    help="misura --colloca sul piano (leave-one-out) col modo scelto; con il completo aggiunge il confronto col base")
    ap.add_argument("--colloca-modo", default="auto", choices=MODI_COLLOCA,
                    help="motore di --colloca e --colloca-misura: «completo» (S10: dieci voti con scikit-learn, bm25s, MAPIE e due "
                         "embedding in cache locale), «base» (stdlib) o «auto» (default: completo se ci sono librerie e modelli, "
                         "altrimenti base). Forzare «completo» senza il necessario esce 2")
    ap.add_argument("--serie", default="titolo", choices=("titolo", "chiusura15", "fonte"),
                    help="con --colloca-misura: la richiesta provata è il titolo del nodo, le prime 15 parole della Chiusura, o il campo "
                         "Fonte (la richiesta com'è stata scritta, solo i nodi con almeno 5 parole di Fonte)")
    ap.add_argument("--solo-dal", default=None, metavar="AAAA-MM-GG", help="con --colloca-misura: solo i nodi con quel Dal")
    ap.add_argument("--thread-fonti", default=None,
                    help="JSON {titolo: fonte} o uscita della sveglia: i thread col nodo nel corpo di una PR o nella coda")
    ap.add_argument("--oggi", default=None, help="AAAA-MM-GG, per misure ripetibili")
    ap.add_argument("--radice", default=None, help="radice del repo (per i test)")
    a = ap.parse_args(argv)
    if a.limite < 0:
        ap.error("--limite vuole un numero da 0 in su (0 = tutte)")
    if a.hook:
        return esegui_hook(sys.stdin.read(), Path.cwd())
    global RADICE
    if a.radice:
        RADICE = Path(a.radice).resolve()
    if a.hook_prompt:
        return esegui_hook_prompt(sys.stdin.read(), RADICE)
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
            titoli = leggi_thread(Path(a.thread).read_text(encoding="utf-8"), a.thread)
        except (OSError, ValueError) as e:
            print(f"piano_ripresa: --thread illeggibile: {e}", file=sys.stderr)
            return 2
        if not isinstance(titoli, list) or not all(isinstance(t, str) for t in titoli):
            print("piano_ripresa: --thread vuole un elenco JSON di titoli (stringhe) o il thread.tsv del piano", file=sys.stderr)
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
        righe = righe_lotto(Path(a.corpo).read_text(encoding="utf-8")) if a.corpo else []
        if righe:
            err, n = diff_lotto(Path(base).read_text(encoding="utf-8"), Path(testa).read_text(encoding="utf-8"),
                                nodo, righe, RADICE)
            print("\n".join(err) if err else f"lotto di Visti: {n} nodi, prove rilanciate e passate")
            return 1 if err else 0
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
        scelta = esito_al_visto(RADICE, nuovo, nodo, oggi.isoformat())
        if scelta:
            print(f"{nodo}: esito della collocazione registrato, ondata {scelta} ({REGISTRO_COLLOCA})")
        return 0
    if a.schede_promozione and a.corse is None:
        ap.error("--schede-promozione vuole --corse N (le corse verdi su main)")
    if a.promozioni or a.proponi or a.schede_promozione:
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
        if a.schede_promozione:
            print(schede_promozione(r, oggi, a.corse), end="")
            return 0
        for x in r:
            esito = "PRONTO" if x["pronto"] else "ASPETTA JFS" if x["aspetta_jfs"] else "fermo"
            print(f"{x['nodo']} {x['da']} → {x['a']}: {esito}" + ("" if x["pronto"] else " · " + "; ".join(x["motivi"])))
        return 0
    if a.colloca_esiti:
        r = esiti_colloca(RADICE)
        print(json.dumps(r, ensure_ascii=False, indent=2) if a.json else testo_esiti_colloca(r))
        return 0
    if a.colloca_esito:
        i, o = a.colloca_esito
        ond = radice_ondata(next(p for p in punti if p["id"] == o), {p["id"]: p for p in punti}, ondate) \
            if o in {p["id"] for p in punti} else o
        if ond not in ondate:
            print(f"piano_ripresa: «{o}» non è un'ondata né un nodo del piano (ondate: {', '.join(sorted(ondate))})", file=sys.stderr)
            return 2
        if not registra_esito_colloca(RADICE, i, ond, oggi.isoformat()):
            print(f"piano_ripresa: la collocazione {i} non è nel registro ({REGISTRO_COLLOCA})", file=sys.stderr)
            return 2
        print(f"{i}: ondata scelta {ond}")
        return 0
    if (a.colloca_card or a.colloca_registra) and a.colloca is None:
        print("piano_ripresa: --colloca-card e --colloca-registra vogliono --colloca \"testo\"", file=sys.stderr)
        return 2
    if a.colloca is not None or a.colloca_misura:
        modo, motivo = scegli_modo_colloca(a.colloca_modo)
        if not modo:
            print(f"colloca: modo completo non disponibile ({motivo}). Installare requirements-completo.txt e i due modelli "
                  "in cache locale, o usare --colloca-modo base.", file=sys.stderr)
            return 2
    if a.colloca is not None:
        t0 = time.perf_counter()
        try:
            e = colloca(a.colloca, punti, ondate, titoli_ondate(testo), modo=modo)
        except Exception as exc:  # solo in auto: il ripiego non deve lasciare il DM senza risposta
            if a.colloca_modo != "auto" or modo == "base":
                raise
            modo, motivo = "base", f"il modo completo ha fallito ({type(exc).__name__}: {exc})"
            e = colloca(a.colloca, punti, ondate, titoli_ondate(testo), modo=modo)
        e["modo_richiesto"] = a.colloca_modo
        if motivo:
            e["ripiego"] = motivo
        card = card_colloca(e)
        if card:
            e["card"] = card
        if a.colloca_registra:
            e["id_registro"] = registra_colloca(e, RADICE, oggi.isoformat())
        if a.colloca_card:
            print((json.dumps(card, ensure_ascii=False, indent=2) if a.json else card["testo"]) if card
                  else ("null" if a.json else "nessuna card: la collocazione è sopra la soglia"))
        else:
            print(json.dumps(e, ensure_ascii=False, indent=2) if a.json else testo_colloca(e))
        print(f"colloca: {time.perf_counter() - t0:.1f} s", file=sys.stderr)
        return 0 if e["azione"] == "aggiungi" else 3
    if a.colloca_misura:
        t0 = time.perf_counter()
        modello = _modello_completo(punti, ondate) if modo == "completo" else None
        pv = _prove_colloca(punti, ondate, a.solo_dal, modo, a.serie, modello)  # il leave-one-out si fa una volta
        m = misura_colloca(punti, ondate, a.solo_dal, modo, a.serie, modello, pv)
        if modo == "completo":
            m["confronto_base"] = confronto_modi(punti, ondate, a.serie, a.solo_dal, modello, prove_completo=pv)
        m["modo_richiesto"] = a.colloca_modo
        if motivo:
            m["ripiego"] = motivo
        print(json.dumps(m, ensure_ascii=False, indent=2) if a.json else testo_misura_colloca(m))
        print(f"colloca-misura: {time.perf_counter() - t0:.1f} s", file=sys.stderr)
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
        cl = RADICE / "CHANGELOG.md"
        changelog = cl.read_text(encoding="utf-8") if cl.is_file() else ""
        blocco = cruscotto(punti, ondate, titoli_ondate(testo), oggi, changelog)
        if a.cruscotto:
            print(blocco)
            return 0
        barra = barra_release(punti, changelog, "plans/milestone.json", APERTI_NEL_README, CRUSCOTTO)
        # Prima si calcolano tutti e due i file, poi si scrive: con un marcatore mancante non cambia niente.
        nuovi = {}
        for nome, contenuto, inizio, fine in ((CRUSCOTTO, blocco, INIZIO, FINE),
                                              (README_RADICE, INIZIO_RELEASE + barra + FINE_RELEASE,
                                               INIZIO_RELEASE, FINE_RELEASE)):
            rf = RADICE / nome
            vecchio = rf.read_text(encoding="utf-8") if rf.is_file() else ""
            nuovo = sostituisci_blocco(vecchio, contenuto, inizio, fine)
            if nuovo is None:
                print(f"piano_ripresa: in {nome} mancano i marcatori {inizio} e {fine}", file=sys.stderr)
                return 2
            nuovi[nome] = (rf, vecchio, nuovo)
        storti = [n for n, (_, vecchio, nuovo) in nuovi.items() if vecchio != nuovo]
        if a.aggiorna_readme:
            for n in storti:
                nuovi[n][0].write_text(nuovi[n][2], encoding="utf-8")
            print(f"aggiornati: {', '.join(storti)}" if storti else "blocchi già allineati")
            return 0
        if storti:
            print(f"il blocco del piano non è allineato in {', '.join(storti)}: "
                  "python3 scripts/piano_ripresa.py --aggiorna-readme")
            return 1
        print(f"{CRUSCOTTO} e {README_RADICE} allineati")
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
        print("\n".join(ordine(punti, lav if isinstance(lav, dict) else None, a.limite)))
        return 1 if (a.check and errori) else 0
    if a.appesi:
        rif = subprocess.run(["git", "rev-parse", "-q", "--verify", "origin/main"], capture_output=True, cwd=RADICE)
        lav = lavoro_in_git(rif="origin/main" if rif.returncode == 0 else "HEAD")
        if not isinstance(lav, dict):
            print(f"piano_ripresa: --appesi, {lav}", file=sys.stderr)
            return 2
        indice = RADICE / INDICE_PIANI
        orfani = piani_senza_nodo(indice.read_text(encoding="utf-8"), testo) if indice.is_file() else []
        veri, motivati, muti, rossi = nodi_appesi(testo, punti, lav, RADICE, a.senza_prove)
        print(f"Piani aperti senza un nodo che li citi: {len(orfani)}")
        for k, x in enumerate(orfani, 1):
            print(f"  {k}. {x}")
        quali = "a comando (non rilanciati)" if a.senza_prove else "veri"
        print(f"Nodi con PR entrata e senza Visto: {len(con_pr_entrata(punti, lav, anche_chiude=True))}, "
              f"di cui con «Resta-aperto:» {len(motivati)} (aperti: contano nel totale)")
        for k, i in enumerate(motivati, 1):
            print(f"  {k}. {i}: {next(p for p in punti if p['id'] == i)['campi']['Resta-aperto']}")
        print(f"Nodi coi criteri {quali} e PR unita, senza Visto né motivo: {len(veri)}")
        for k, x in enumerate(veri, 1):
            print(f"  {k}. {x}")
        print(f"Con PR unita e senza Visto, fuori da questo conto oltre ai «Resta-aperto:»: "
              f"non verificabili (senza criteri o senza comando): {len(muti)}; con la prova che non passa o oltre il "
              f"tempo: {len(rossi)}")
        return 1 if a.check and veri else 0
    if a.rientro:
        lav = lavoro_in_git()
        r = rientri(punti, oggi, deriva(testo, a.github), titoli, lav if isinstance(lav, dict) else None, testo)
        print("\n".join(taglia_rientri([f"- {x}" for x in r], a.limite)) if r else "Nessuna deviazione: ogni lavoro ha il suo nodo.")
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
        errori = errori + colloca_senza_riga(punti, RADICE)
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
