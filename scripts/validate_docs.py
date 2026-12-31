#!/usr/bin/env python3
"""validate_docs.py — gate anti-deriva fra la documentazione e il filesystem.

Scopo
  Verifica che ogni percorso del repo **citato** nei documenti d'ingresso
  (`AGENTS.md`, `README.md`, `docs/INDEX.md`) esista davvero. Nasce dal finding
  T4 dell'audit 2026-08-05: `AGENTS.md` documentava `campaign/npcs/`,
  `campaign/locations/` e `campaign/encounters/` — nessuna delle tre esiste, i
  PNG vivono in `Bestiario/png/` — e istruiva gli agenti a cercarle.

  È la stessa cura che l'audit di luglio (F4) ha applicato alla tool map:
  la prosa scritta a mano **deriva** dal codice, quindi va verificata da un gate.

Cosa controlla
  1. **Blocchi-albero** nei fence markdown (righe con `├──`/`└──`): ricostruisce
     il percorso completo da indentazione + connettore e ne verifica l'esistenza.
  2. **Link markdown relativi** nei documenti in elenco.
  3. **Path inline** in backtick, solo quando sono inequivocabili: il primo
     segmento deve essere una directory top-level esistente del repo. Con
     `--sorgenti` (dal 2026-09-24) su tutti i markdown scritti a mano, tranne i
     documenti datati (§PERCORSI FRA BACKTICK).
  4. **Percorsi assoluti alla macchina di chi scrive** (`/home/<utente>/…`), che
     rendono un documento vero solo su un computer — solo con `--sorgenti`.

  Fuori scope per costruzione (niente falsi positivi): URL, ancore, glob
  (`*`, `?`), segnaposto (`<...>`, `[...]`, `percorso/relativo/...`), i path
  che il documento marca esplicitamente come esempio, e — dal lotto 4b — i link
  citati **dentro i backtick**: `` `![alt](path)` `` è un esempio di sintassi,
  non un'asserzione che `path` esista.

Uso
  python3 scripts/validate_docs.py [--verbose] [--json] [--doc FILE ...]
  python3 scripts/validate_docs.py --sorgenti

Input   AGENTS.md, README.md, docs/INDEX.md (override con --doc); con
        `--sorgenti`, tutti i markdown scritti a mano del repo (§SORGENTI)
Output  stdout testuale, oppure JSON con --json
Exit    0 = tutti i percorsi esistono · 1 = percorsi inesistenti · 2 = errore d'uso
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DEFAULT_DOCS = ["AGENTS.md", "README.md", "docs/INDEX.md"]

# Righe di un albero: "├── nome/", "└── nome.md", con indentazione "│   " o "    ".
TREE_LINE = re.compile(r"^(?P<indent>(?:[│|]\s{3}|\s{4})*)(?P<conn>[├└][─-]{2}\s+)?(?P<name>[^\s#`]+)")
LINK = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
INLINE = re.compile(r"`([^`\n]+)`")

# Un path inline è considerato tale solo se assomiglia a un percorso e non a prosa.
PLACEHOLDER = re.compile(r"[<>\[\]{}*?]|^\.{1,2}$|^percorso/|^path/|^nome-|^\[")

# Modelli di nome, non percorsi reali: `campaign/sessions/YYYY-MM-DD_session-N.md`,
# `campaign/npcs/[name-kebab-case].md`. Sono convenzioni di naming, non asserzioni
# sull'esistenza di un file.
NAME_TEMPLATE = re.compile(r"YYYY|MM-DD|_session-N|-N\.|\bN\.md$|kebab-case")

# Direttive di esclusione. Servono ai passaggi in cui un documento **cita un
# percorso per dire che non esiste** (le note storiche del lotto G2): senza una
# via d'uscita esplicita, il gate impedirebbe di documentare i propri errori.
#   <!-- validate-docs: ignore -->              → salta la riga su cui compare
#   <!-- validate-docs: ignore-begin --> … end  → salta l'intervallo
IGNORE_LINE = "<!-- validate-docs: ignore -->"
IGNORE_BEGIN = "<!-- validate-docs: ignore-begin -->"
IGNORE_END = "<!-- validate-docs: ignore-end -->"

# Nei file non-markdown la direttiva vive in un commento della lingua ospite.
IGNORE_LINE_ALT = "validate-docs: ignore"

# Un percorso dentro il checkout personale di qualcuno: il documento e' vero su
# un solo computer. Non e' un percorso inesistente — e' un percorso che non puo'
# esistere altrove — quindi ha una diagnosi sua.
#
# ⚠️ Il controllo NON e' «qualsiasi /home/»: al primo giro ha segnalato undici
# righe di `converters/*/DEPLOYMENT.md` — `User=htmlconverter` in una unit
# systemd, `ENV PATH=/home/converter/...` in un Dockerfile, il path standard di
# Homebrew su Linux. Quelle sono destinazioni di deploy su un server, non la
# scrivania di chi scrive, e sono corrette. Il segno che distingue le due cose
# e' il **nome del repo dentro il percorso**.
NOME_REPO = "RumblingStone"

# L'indice degli ADR: un elenco a mano accanto a una cartella. Al lotto 4b si era
# fermato ad ADR-0020 mentre la cartella era a 0048 — **ventotto assenze**, che il
# controllo sui percorsi non vede perche' i percorsi citati esistono tutti. E' la
# forma esatta di ADR-0041 (13 skill elencate su 18 esistenti).
INDICE_ADR = "docs/INDEX.md"
CARTELLA_ADR = "plans/adr"
LINK_ADR = re.compile(r"\(\.\./plans/adr/(ADR-\d{4}[^)]*\.md)\)")
TOKEN_HOME = re.compile(r"/home/[A-Za-z0-9._][A-Za-z0-9._-]*/[^\s`'\"()\[\]<>]*")

# --- SORGENTI ---------------------------------------------------------------
# Scritto a mano = tutto tranne cio' che una macchina rigenera o che arriva da
# terzi. I mirror per-agente li riconosce gia' `_is_generated_mirror`.
ESCLUSI_PREFISSO = (
    "build/",
    "homebrew/",
    "scripts/typst/packages/",   # pacchetti vendored, ADR-0026: non sono nostri
    # Le uscite degli agenti nelle corse di L11 (PIANO-AGENT-SKILLS-ESTERNE):
    # sono il dato della prova, scritto da chi non sa cosa c'e' nel repo. Un
    # corpo di PR scritto da un agente che cita un file da venire e' un
    # risultato da misurare, non un documento da correggere.
    "plans/scrittura/corse/",
    "plans/scrittura/scartate/",
    # I documenti di revisione di ciclo_prosa (ADR-0077) portano dentro il
    # master intero, con i suoi link relativi alla cartella del master: letti
    # da qui puntano tutti nel vuoto. Il master vero e' controllato al suo posto.
    "plans/scrittura/revisioni-",
    # La copia redatta della memoria del progetto (ADR-0151) la rigenera
    # `memoria_custode.py redigi` da una fonte fuori dal repo, che cita anche
    # file nei rami aperti: si corregge la memoria, non la copia.
    "plans/memoria-progetto/",
)
ESCLUSI_FRAMMENTO = ("/homebrew/",)
ESCLUSI_SUFFISSO = (".hb.md",)


def _e_generato(rel: str) -> bool:
    """Vero se il file e' un artefatto rigenerabile o vendored, non un sorgente."""
    return (
        _is_generated_mirror(rel)
        or rel.startswith(ESCLUSI_PREFISSO)
        or rel.endswith(ESCLUSI_SUFFISSO)
        or any(f in rel for f in ESCLUSI_FRAMMENTO)
    )


def sorgenti(*estensioni: str) -> list[str]:
    """I file scritti a mano con quelle estensioni, meno i generati e i vendored.

    Enumera da `git ls-files`, non da un elenco scritto a mano: e' la quarta
    regola di ADR-0045 — un lotto che lavora su un insieme dichiara da dove lo
    conta. `-z` perche' nel repo ci sono nomi con spazi (gli archi 00-09).

    🐛 **E conta anche i file NUOVI non ancora in stage**, dal 2026-09-16.
    Prima no, e il buco era vero: `git ls-files` elenca i file **tracciati**,
    quindi un documento appena creato era **invisibile al cancello** finche'
    qualcuno non lo aggiungeva. Chi scriveva un ADR nuovo con un link rotto
    dentro vedeva verde in locale e rosso in CI un minuto dopo, al primo
    `git add` — che e' il modo peggiore di scoprirlo, perche' il controllo
    locale aveva gia' dato il via libera.

    Successo davvero, ed e' cosi' che e' stato trovato: `ADR-0050`, creato nel
    lotto 4d-1, citava `ADR-0041-contare-cio-che-e-dichiarato.md` — un nome
    inventato, il file vero e' `ADR-0041-instradamento-delle-skill-con-un-gate`.
    Il giro completo dei sedici cancelli, eseguito apposta prima di spingere,
    l'aveva dato **verde due volte**.

    `--others --exclude-standard` aggiunge i non tracciati rispettando
    `.gitignore`, quindi build e artefatti restano fuori.
    """
    modelli = [f"*{e}" for e in (estensioni or (".md",))]
    tracciati = subprocess.run(["git", "ls-files", "-z", *modelli],
                               cwd=ROOT, capture_output=True, text=True,
                               check=True).stdout
    nuovi = subprocess.run(["git", "ls-files", "-z", "--others",
                            "--exclude-standard", *modelli],
                           cwd=ROOT, capture_output=True, text=True,
                           check=True).stdout
    trovati = set(tracciati.split("\0")) | set(nuovi.split("\0"))
    return sorted(f for f in trovati if f and not _e_generato(f))


def ignored_lines(text: str) -> set[int]:
    """Numeri di riga (1-based) esclusi dai controlli via direttiva."""
    out: set[int] = set()
    in_block = False
    for lineno, raw in enumerate(text.splitlines(), start=1):
        if IGNORE_BEGIN in raw:
            in_block = True
            out.add(lineno)
            continue
        if IGNORE_END in raw:
            in_block = False
            out.add(lineno)
            continue
        if in_block or IGNORE_LINE in raw or IGNORE_LINE_ALT in raw:
            out.add(lineno)
    return out


def percorsi_assoluti(rel: str) -> list[dict]:
    """Le righe che cablano il checkout personale di qualcuno.

    Chi *descrive* il difetto invece di commetterlo esce con la direttiva:
    `<!-- validate-docs: ignore -->` nei markdown, lo stesso testo dentro un
    commento nelle altre lingue. Senza una via d'uscita esplicita il gate
    impedirebbe di documentare i propri errori — e' la stessa scelta gia' fatta
    per i percorsi inesistenti.

    ⚠️ **Limite dichiarato**: un percorso personale che non nomina il repo
    (`/home/tizio/appunti.md`) non viene visto. E' il prezzo di non avere undici
    falsi positivi sui deploy dei convertitori, e vale lo stesso limite di
    ADR-0043: il gate copre il caso che si e' presentato davvero.
    """
    testo = (ROOT / rel).read_text(encoding="utf-8", errors="ignore")
    salta = ignored_lines(testo)
    fuori: list[dict] = []
    for lineno, riga in enumerate(testo.splitlines(), start=1):
        if lineno in salta:
            continue
        for token in TOKEN_HOME.findall(riga):
            if NOME_REPO not in token:
                continue
            fuori.append({"doc": rel, "line": lineno, "path": token,
                          "source": "assoluto",
                          "reason": "percorso dentro un checkout personale"})
            break
    return fuori


def _toplevel_dirs() -> set[str]:
    return {p.name for p in ROOT.iterdir() if p.is_dir() and not p.name.startswith(".")}


def _exists(rel: str) -> bool:
    """Un percorso esiste se il file/dir c'è.

    Accetta anche la **citazione abbreviata** in uso nel repo per gli ADR e simili:
    `plans/adr/ADR-0003` designa senza ambiguità `ADR-0003-markdown-master-...md`.
    Vale solo se il prefisso identifica **un solo** file nella cartella: due match
    sono un'ambiguità, e un'ambiguità va segnalata come errore.
    """
    p = ROOT / rel
    if p.exists():
        return True
    parent, stem = p.parent, p.name
    if "." in stem or not parent.is_dir():
        return False
    matches = [c for c in parent.iterdir() if c.name.startswith(stem)]
    return len(matches) == 1


def _is_generated_mirror(rel: str) -> bool:
    """I mirror per-agente sono artefatti gitignored: citarli è corretto anche se assenti."""
    first = rel.split("/", 1)[0]
    return first.startswith(".") and first not in {".github", ".gitignore"}


# Un blocco con il linguaggio dichiarato è codice, non un albero: le righe di
# un diagramma Mermaid o di una sessione di shell (`flowchart LR`, `cd repo`)
# sembrano nomi di file. Trovato il 2026-10-23 con i diagrammi del README.
CODE_FENCES = {"mermaid", "bash", "sh", "shell", "console", "python", "py",
               "json", "yaml", "yml", "toml", "typst", "js", "javascript"}


def paths_from_tree_blocks(text: str) -> list[tuple[int, str]]:
    """Percorsi ricostruiti dai blocchi-albero. Ritorna [(riga, percorso)]."""
    out: list[tuple[int, str]] = []
    in_fence = False
    is_code = False
    stack: list[str] = []
    for lineno, raw in enumerate(text.splitlines(), start=1):
        if raw.lstrip().startswith("```"):
            in_fence = not in_fence
            is_code = in_fence and raw.lstrip()[3:].strip().lower() in CODE_FENCES
            stack = []
            continue
        if not in_fence or is_code:
            continue
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        m = TREE_LINE.match(line)
        if not m:
            continue
        name = m.group("name")
        if PLACEHOLDER.search(name) or NAME_TEMPLATE.search(name) or name in {"...", "…"}:
            continue
        depth = (len(m.group("indent")) // 4 + 1) if m.group("conn") else 0
        stack = stack[:depth]
        clean = name.rstrip("/")
        stack.append(clean)
        # Solo le foglie e i rami citati esplicitamente contano come asserzioni.
        out.append((lineno, "/".join(stack)))
    return out


def senza_code_span(riga: str) -> str:
    """La riga con i tratti fra backtick svuotati, lunghezza conservata.

    Un link dentro i backtick e' un **esempio di sintassi**, non un rimando:
    `![alt](path)` non asserisce che `path` esista. Prima del lotto 4b il gate
    non lo sapeva e produceva nove hit su ventisei — fra cui, per intero, la
    riga di `plans/CHANGELOG.md` che descriveva proprio questo difetto nel
    convertitore Typst. Si svuota invece di togliere per non spostare le colonne.
    """
    fuori, dentro = [], False
    for pezzo in re.split(r"(`+)", riga):
        if pezzo.startswith("`"):
            fuori.append(pezzo)
            dentro = not dentro
        else:
            fuori.append(" " * len(pezzo) if dentro else pezzo)
    return "".join(fuori)


def senza_commenti_html(testo: str) -> str:
    """Il testo con i commenti HTML svuotati, righe e lunghezze conservate.

    Terza famiglia di falsi positivi di questo gate, e la stessa forma delle
    due precedenti: un link dentro un commento **non e' un rimando**, e' una
    riga che spiega al DM la sintassi da usare. I tre `URL` rimasti nei
    booklet dopo il lotto E1 erano tutti cosi':

        <!-- Copertina: carica un'immagine sul brew e inserisci qui:
             ![background](URL){position:absolute,...} -->

    Un commento non viene reso da nessun lettore markdown, quindi il suo
    contenuto non puo' essere un riferimento vivo. Si svuota, non si toglie:
    i numeri di riga e di colonna devono restare veri.

    ⚠️ Vale **solo** dentro l'estrazione dei link: le direttive
    `<!-- validate-docs: ignore -->` e i marcatori `auto:begin` sono anche
    loro commenti, e vengono letti altrove **sul testo grezzo**.
    """
    fuori, i = [], 0
    while True:
        a = testo.find("<!--", i)
        if a < 0:
            fuori.append(testo[i:])
            return "".join(fuori)
        b = testo.find("-->", a)
        if b < 0:                       # commento non chiuso: svuota fino in fondo
            fuori.append(testo[i:a])
            fuori.append("".join(c if c == "\n" else " " for c in testo[a:]))
            return "".join(fuori)
        b += 3
        fuori.append(testo[i:a])
        fuori.append("".join(c if c == "\n" else " " for c in testo[a:b]))
        i = b


def paths_from_links(text: str, doc: Path) -> list[tuple[int, str]]:
    out: list[tuple[int, str]] = []
    for lineno, riga in enumerate(senza_commenti_html(text).splitlines(), start=1):
        raw = senza_code_span(riga)
        for _, tgt in LINK.findall(raw):
            if tgt.startswith(("http://", "https://", "#", "mailto:")):
                continue
            t = urllib.parse.unquote(tgt.split("#", 1)[0].strip())
            if not t or PLACEHOLDER.search(t) or NAME_TEMPLATE.search(t):
                continue
            rel = (doc.parent / t).resolve()
            try:
                out.append((lineno, str(rel.relative_to(ROOT))))
            except ValueError:
                continue
    return out


def paths_from_inline(text: str, tops: set[str]) -> list[tuple[int, str]]:
    out: list[tuple[int, str]] = []
    for lineno, raw in enumerate(text.splitlines(), start=1):
        for span in INLINE.findall(raw):
            s = span.strip()
            if "/" not in s or " " in s or PLACEHOLDER.search(s) or NAME_TEMPLATE.search(s):
                continue
            first = s.split("/", 1)[0]
            if first not in tops:
                continue
            out.append((lineno, s.rstrip("/")))
    return out


def indice_adr() -> list[dict]:
    """Gli ADR che esistono su disco e non compaiono in `docs/INDEX.md` §4.

    Un'assenza, non un percorso sbagliato: nessun link e' rotto, manca una riga.
    L'insieme si conta da `plans/adr/` — quarta regola di ADR-0045 — invece di
    fidarsi dell'elenco che si sta controllando.
    """
    indice = ROOT / INDICE_ADR
    cartella = ROOT / CARTELLA_ADR
    if not indice.exists() or not cartella.is_dir():
        return []
    citati = set(LINK_ADR.findall(indice.read_text(encoding="utf-8", errors="ignore")))
    esistenti = {f.name for f in cartella.glob("ADR-*.md")}
    return [{"doc": INDICE_ADR, "line": 0, "path": f"{CARTELLA_ADR}/{nome}",
             "source": "indice", "reason": "ADR esistente e non elencato"}
            for nome in sorted(esistenti - citati)]


def numeri_adr() -> "dict[str, list[str]]":
    """`numero -> file che lo usano`. Piu' di uno e' una collisione."""
    cartella = ROOT / CARTELLA_ADR
    if not cartella.is_dir():
        return {}
    fuori: "dict[str, list[str]]" = {}
    for f in sorted(cartella.glob("ADR-*.md")):
        m = re.match(r"ADR-(\d{4})", f.name)
        if m:
            fuori.setdefault(m.group(1), []).append(f.name)
    return fuori


#: I numeri ADR prenotati da un ramo o da una PR prima del merge (D7 di
#: PIANO-RECUPERO, 2026-10-10). `--prossimo-adr` guarda il disco del ramo in
#: cui gira: due rami aperti nello stesso giorno ricevevano lo stesso numero,
#: ed e' cosi' che `ADR-0086` e' nato due volte (#216 e #230).
PRENOTAZIONI_ADR = "plans/adr-prenotati.json"


def prenotazioni_adr(percorso: "Path | None" = None) -> "list[dict]":
    """Le prenotazioni: `numero` (4 cifre), `slug`, `chi`, `dal`."""
    f = percorso or ROOT / PRENOTAZIONI_ADR
    if not f.is_file():
        return []
    dati = json.loads(f.read_text(encoding="utf-8"))
    return dati.get("prenotati", [])


def prossimo_adr() -> str:
    """Il primo numero libero: dopo l'ultimo sul disco e l'ultimo prenotato."""
    usati = [int(n) for n in numeri_adr()]
    usati += [int(v["numero"]) for v in prenotazioni_adr()]
    return f"ADR-{max(usati, default=0) + 1:04d}"


def adr_prenotati_in_conflitto() -> list[dict]:
    """Un numero prenotato non si usa per un'altra decisione, e una
    prenotazione arrivata su disco si toglie nello stesso commit."""
    fuori = []
    numeri = numeri_adr()
    for v in prenotazioni_adr():
        for nome in numeri.get(v["numero"], []):
            atteso = f"ADR-{v['numero']}-{v['slug']}.md"
            motivo = ("prenotazione arrivata: toglierla da " + PRENOTAZIONI_ADR
                      if nome == atteso else
                      f"numero prenotato da {v['chi']} per «{v['slug']}»")
            fuori.append({"doc": f"{CARTELLA_ADR}/{nome}", "line": 0,
                          "path": f"ADR-{v['numero']}", "source": "prenotazione",
                          "reason": motivo})
    return fuori


def adr_duplicati() -> list[dict]:
    """🐛 Due ADR con lo stesso numero (regola d'oro, dal 2026-09-16).

    E' successo: `ADR-0049` e' stato dato **due volte in due giorni** — prima
    all'edizione commerciale (PR #138), poi al margine del bosco (PR #141),
    perche' chi scriveva il secondo non ha guardato la cartella. Nessun link
    era rotto e nessun ADR era assente dall'indice, quindi **nessuno dei
    controlli esistenti poteva vederlo**: l'indice si limitava a mostrare due
    righe con lo stesso numero.

    Il numero di un ADR e' la sua identita': si cita nei commit, nei piani,
    nel codice e nei changelog. Due decisioni che lo condividono rendono ogni
    citazione ambigua **all'indietro**, sui documenti gia' scritti.

    ⚠️ Il limite: questo vede la collisione **dopo** che il file esiste. Chi
    scrive un ADR nuovo trova il numero giusto con
    `python3 scripts/validate_docs.py --prossimo-adr`.
    """
    return [{"doc": f"{CARTELLA_ADR}/{f}", "line": 0, "path": f"ADR-{numero}",
             "source": "duplicato",
             "reason": f"numero ADR usato da {len(file)} decisioni diverse"}
            for numero, file in sorted(numeri_adr().items()) if len(file) > 1
            for f in file]


# --- IL «N ADR» DEL README (dal 2026-12-05, R-030) ---------------------------
# Il README dice quanti ADR ci sono («Piani, 123 ADR, ...») e il numero si era
# fermato mentre la cartella cresceva (123 contro 164). Si conta da `plans/adr/`
# (quarta regola di ADR-0045): i file `ADR-NNNN-*.md`, con il template
# ADR-0000 escluso. Un file che non ha quella forma non e' un ADR.
README_ADR = re.compile(r"\b(\d+)\s+ADR\b(?!-)")
FILE_ADR = re.compile(r"ADR-(\d{4})-.+\.md$")


def conta_adr(root: "Path | None" = None) -> int:
    cartella = (root or ROOT) / CARTELLA_ADR
    if not cartella.is_dir():
        return 0
    return sum(1 for f in cartella.iterdir()
               if f.is_file() and (m := FILE_ADR.match(f.name)) and m.group(1) != "0000")


def adr_nel_readme(root: "Path | None" = None) -> list[dict]:
    """Il «N ADR» del README e' il numero dei file ADR sul disco? Se il README
    non scrive il numero, lo segnala: il controllo non tace su un'assenza."""
    base = root or ROOT
    readme = base / "README.md"
    if not readme.is_file():
        return [{"doc": "README.md", "line": 0, "path": "README.md",
                 "source": "readme-adr", "reason": "README assente"}]
    vero = conta_adr(base)
    for n, riga in enumerate(readme.read_text(encoding="utf-8").splitlines(), 1):
        m = README_ADR.search(riga)
        if m:
            if int(m.group(1)) == vero:
                return []
            return [{"doc": "README.md", "line": n, "path": m.group(0),
                     "source": "readme-adr",
                     "reason": f"il README dice {m.group(1)} ADR, sul disco ce ne sono {vero}"}]
    return [{"doc": "README.md", "line": 0, "path": "N ADR", "source": "readme-adr",
             "reason": f"il README non scrive il numero di ADR (sul disco: {vero})"}]


# --- I NUMERI DEL README: DIAGRAMMI E SKILL (dal 2026-12-06) -----------------
# Il tag v1.1.0 e' uscito con «ventinove diagrammi» quando in ARCHITETTURA.md
# ce n'erano 30, e nessun cancello lo ha fermato. Stessa forma di
# `adr_nel_readme`: il numero scritto nel documento contro il conto sul disco.
# Il numero si scrive in cifre o in lettere italiane (da 1 a 99).
_UNITA = ["", "uno", "due", "tre", "quattro", "cinque", "sei", "sette", "otto", "nove"]
_DIECI = ["dieci", "undici", "dodici", "tredici", "quattordici", "quindici", "sedici",
          "diciassette", "diciotto", "diciannove"]
_DECINE = {2: "venti", 3: "trenta", 4: "quaranta", 5: "cinquanta", 6: "sessanta",
           7: "settanta", 8: "ottanta", 9: "novanta"}


def _tabella_numeri() -> dict:
    t = {_UNITA[i]: i for i in range(1, 10)}
    t.update({w: 10 + i for i, w in enumerate(_DIECI)})
    for d, nome in _DECINE.items():
        t[nome] = d * 10
        radice = nome[:-1]
        for u in range(1, 10):
            unita = _UNITA[u]
            if u in (1, 8):  # ventuno, ventotto: cade la vocale della decina
                t[radice + unita] = d * 10 + u
            else:
                t[nome + ("tré" if u == 3 else unita)] = d * 10 + u
                if u == 3:
                    t[nome + "tre"] = d * 10 + u
    return t


NUMERI_ITALIANI = _tabella_numeri()
_NUM = (r"\d+|" + "|".join(sorted(NUMERI_ITALIANI, key=len, reverse=True)))
README_DIAGRAMMI = re.compile(rf"\b({_NUM})\s+diagrammi\b", re.IGNORECASE)
README_SKILL = re.compile(rf"\b({_NUM})\s+skill\b", re.IGNORECASE)
ARCHITETTURA = "docs/explanation/ARCHITETTURA.md"


def _numero_italiano(parola: str) -> "int | None":
    parola = parola.lower()
    if parola.isdigit():
        return int(parola)
    return NUMERI_ITALIANI.get(parola)


_RECINTO = re.compile(r"^\s{0,3}(`{3,}|~{3,})\s*(\S*)")


def _recinti(testo: str):
    """Per ogni riga: (n, riga, dentro_recinto, info_se_apre_un_recinto_esterno).
    Un recinto si chiude solo con lo stesso carattere e almeno la stessa lunghezza:
    un blocco a 4 backtick contiene i blocchi a 3 che mostra come esempio."""
    aperto = None
    for n, riga in enumerate(testo.splitlines(), 1):
        m = _RECINTO.match(riga)
        if aperto is None:
            if m:
                aperto = (m.group(1)[0], len(m.group(1)))
                yield n, riga, True, m.group(2)
            else:
                yield n, riga, False, None
        else:
            if m and m.group(1)[0] == aperto[0] and len(m.group(1)) >= aperto[1] and not m.group(2):
                aperto = None
            yield n, riga, True, None


def conta_diagrammi(root: "Path | None" = None) -> "int | None":
    """None se ARCHITETTURA.md manca. Conta i recinti esterni ```mermaid e ~~~mermaid."""
    f = (root or ROOT) / ARCHITETTURA
    if not f.is_file():
        return None
    return sum(1 for _, _, _, info in _recinti(f.read_text(encoding="utf-8"))
               if info and info.lower().startswith("mermaid"))


def conta_skill(root: "Path | None" = None) -> "int | None":
    """None se skills/ manca."""
    cartella = (root or ROOT) / "skills"
    if not cartella.is_dir():
        return None
    return sum(1 for d in cartella.iterdir() if d.is_dir() and (d / "SKILL.md").is_file())


def _prosa(testo: str):
    """(n, riga) del testo senza blocchi recintati, commenti HTML (anche su piu'
    righe) e frammenti fra backtick."""
    righe = ["" if dentro else r for _, r, dentro, _ in _recinti(testo)]
    pulito = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"),
                    "\n".join(righe), flags=re.DOTALL)
    for n, riga in enumerate(pulito.split("\n"), 1):
        yield n, re.sub(r"`[^`]*`", "", riga)


_PRIMA_NON_CONTA = re.compile(r"\b(oltre|almeno|circa|più\s+di|piu'\s+di)\s+$", re.IGNORECASE)


# Limiti dichiarati: contano solo «N diagrammi» e «N skill» con N in cifre o in
# lettere italiane fino a 99; non si guardano i numeri sopra 99 in lettere, la
# forma inglese «skills», i migliaia col punto e le frasi spezzate a capo; un
# «N diagrammi» e' escluso se segue «per» o se lo precede «oltre», «almeno»,
# «circa», «piu' di», e un «N skill» se segue «di». Il perimetro e' README.md,
# docs/INDEX.md: i numeri in ARCHITETTURA.md e AGENTS.md non si controllano.
def fatti_nel_readme(root: "Path | None" = None) -> list[dict]:
    """I numeri di diagrammi e skill scritti nel README (e, per i diagrammi,
    in docs/INDEX.md) sono quelli sul disco? Il README deve scrivere entrambi:
    se manca, lo segnala. L'indice puo' non scrivere il numero dei diagrammi."""
    base = root or ROOT
    problemi: list[dict] = []
    controlli = [
        ("README.md", README_DIAGRAMMI, "diagrammi", conta_diagrammi(base),
         f"blocchi mermaid in {ARCHITETTURA}", True, ARCHITETTURA, re.compile(r"\s+per\b", re.I)),
        ("docs/INDEX.md", README_DIAGRAMMI, "diagrammi", conta_diagrammi(base),
         f"blocchi mermaid in {ARCHITETTURA}", False, ARCHITETTURA, re.compile(r"\s+per\b", re.I)),
        ("README.md", README_SKILL, "skill", conta_skill(base),
         "directory di skills/ con SKILL.md", True, "skills/", re.compile(r"\s+di\b", re.I)),
    ]
    for nome, rx, cosa, vero, dove, obbligatorio, fonte, dopo_no in controlli:
        f = base / nome
        if not f.is_file():
            if obbligatorio:
                problemi.append({"doc": nome, "line": 0, "path": nome,
                                 "source": "readme-fatti", "reason": f"{nome} assente"})
            continue
        if vero is None:
            if obbligatorio:
                problemi.append({"doc": nome, "line": 0, "path": fonte,
                                 "source": "readme-fatti",
                                 "reason": f"{fonte} assente: non si puo' contare {cosa}"})
            continue
        trovato = False
        for n, riga in _prosa(f.read_text(encoding="utf-8")):
            for m in rx.finditer(riga):
                if cosa == "diagrammi" and _PRIMA_NON_CONTA.search(riga[:m.start()]):
                    continue
                if dopo_no.match(riga, m.end()):
                    continue
                scritto = _numero_italiano(m.group(1))
                if scritto is None:
                    continue
                trovato = True
                if scritto != vero:
                    problemi.append({
                        "doc": nome, "line": n, "path": m.group(0),
                        "source": "readme-fatti",
                        "reason": f"{nome} dice {scritto} {cosa}, il disco ne ha {vero} ({dove})"})
        if not trovato and obbligatorio:
            problemi.append({"doc": nome, "line": 0, "path": f"N {cosa}",
                             "source": "readme-fatti",
                             "reason": f"{nome} non scrive il numero di {cosa} (sul disco: {vero})"})
    return problemi


# --- PERCORSI FRA BACKTICK SU TUTTI I SORGENTI (dal 2026-09-24) -------------
# 🐛 Fino a questa data `--sorgenti` controllava solo i LINK markdown: un
# percorso citato fra backtick, `campaign/lore/campaign-history.md`, restava
# vero per il gate anche dopo che il file era sparito. Il lotto 4a l'aveva
# escluso con un motivo onesto, «una superficie di falsi positivi che nessuno
# ha misurato», e nessuno l'ha mai misurata. Misurata il 2026-09-24: 180 hit su
# 823 documenti, di cui 45 falsi positivi in quattro famiglie riconoscibili
# (segnaposto, uscite a runtime, file ignorati da git, numero di riga attaccato)
# e il resto rimandi rotti veri, quasi tutti al Bestiario prima del riordino.
#
# Il controllo c'era gia' stato: `validate_skill_paths.py`, scritto il
# 2026-05-02 nella review della PR #1 e spinto sul ramo DOPO il merge, quindi
# mai arrivato su `main`.

#: Documenti che fanno da REGISTRO: dicono cosa era vero quando sono stati
#: scritti, e un percorso che poi e' cambiato non li rende sbagliati. I loro
#: link restano controllati; i percorsi fra backtick no.
DATATI_PREFISSO = ("plans/adr/", "docs/audit/")
DATATI = {"plans/CHANGELOG.md", "plans/REGISTRO-LOTTI.md", "campaign/state-changelog.md"}

#: Un piano puo' nominare un file che ANCORA non esiste: si dichiara sulla riga.
#: Quando il file arriva, il marcatore diventa un errore: il piano va aggiornato.
FUTURO = "<!-- validate-docs: futuro -->"

SEGNAPOSTO_INLINE = re.compile(r"…|\.\.\.|\|")
NUMERO_DI_RIGA = re.compile(r":\d+(?:-\d+)?$")


def _e_datato(rel: str) -> bool:
    return rel in DATATI or rel.startswith(DATATI_PREFISSO) or "/_ARCHIVIO/" in rel


def _uscite_a_runtime() -> "list[re.Pattern]":
    """I percorsi che uno script CREA quando gira: esistono dopo, non nel repo.

    Due fonti, entrambe dati gia' presenti: le uscite dichiarate nel manifest
    dei tool e l'elenco della partita (`dmcore/partita.py`). Nessuna lista a mano.
    """
    modelli: list[str] = []
    man = ROOT / "scripts" / "tools.manifest.json"
    if man.exists():
        for t in json.loads(man.read_text(encoding="utf-8")).get("tools", []):
            modelli += [o["path"] for o in t.get("outputs", []) if "/" in o["path"]]
    try:
        sys.path.insert(0, str(ROOT / "scripts"))
        from dmcore.partita import PARTITA  # noqa: PLC0415
        modelli += [v.percorso for v in PARTITA]
    except ImportError:  # pragma: no cover
        pass
    out = []
    for m in modelli:
        rx = "".join("[^/]*" if c == "*" else re.escape(c) for c in m.rstrip("/"))
        rx = rx.replace("YYYY\\-MM\\-DD", "[0-9-]+")
        out.append(re.compile(f"^{rx}(?:/.*)?$"))
        # la cartella che contiene l'uscita esiste anche lei a runtime
        out.append(re.compile("^" + re.escape(m.rstrip("/").rsplit("/", 1)[0]) + "$"))
    return out


def _ignorati_da_git(percorsi: "list[str]") -> "set[str]":
    """I percorsi che `.gitignore` esclude: un clone locale, un'uscita di build.

    Ogni percorso si chiede due volte, anche con la barra finale: una cartella
    che NON esiste non la si riconosce come cartella, e un modello `ComfyUI/`
    senza la barra non la prende (misurato: i due README di `homebrew-local` e
    `comfyui-local` risultavano rotti con le loro voci gia' in `.gitignore`).
    """
    if not percorsi:
        return set()
    domande = [q for p in percorsi for q in (p, p.rstrip("/") + "/")]
    r = subprocess.run(["git", "check-ignore", "--stdin"], cwd=ROOT, input="\n".join(domande),
                       capture_output=True, text=True)
    return {q.rstrip("/") for q in r.stdout.split()} | set(r.stdout.split())


def percorsi_inline(rel: str, tops: set[str], runtime: "list[re.Pattern]") -> list[dict]:
    """I percorsi fra backtick che non esistono, fuori dai documenti datati."""
    if _e_datato(rel):
        return []
    testo = (ROOT / rel).read_text(encoding="utf-8", errors="ignore")
    salta = ignored_lines(testo)
    righe = testo.splitlines()
    candidati: list[tuple[int, str]] = []
    fuori: list[dict] = []
    futuri_per_riga: "dict[int, list[str]]" = {}
    for lineno, p in paths_from_inline(testo, tops):
        if lineno in salta or _is_generated_mirror(p) or SEGNAPOSTO_INLINE.search(p):
            continue
        p = NUMERO_DI_RIGA.sub("", p)
        if FUTURO in righe[lineno - 1]:
            futuri_per_riga.setdefault(lineno, []).append(p)
            continue
        if _exists(p) or any(r.match(p) for r in runtime):
            continue
        candidati.append((lineno, p))
    ignorati = _ignorati_da_git([p for _, p in candidati])
    for lineno, p in candidati:
        if p not in ignorati:
            fuori.append({"doc": rel, "line": lineno, "path": p, "source": "inline",
                          "reason": "percorso inesistente"})
    for lineno, ps in futuri_per_riga.items():
        if ps and all(_exists(p) for p in ps):
            fuori.append({"doc": rel, "line": lineno, "path": ", ".join(ps),
                          "source": "futuro",
                          "reason": "il file promesso esiste: il marcatore «futuro» "
                                    "e la riga del piano vanno aggiornati"})
    return fuori


def check_doc(doc_rel: str, tops: set[str], solo_link: bool = False) -> list[dict]:
    """I percorsi citati e inesistenti di un documento.

    `solo_link` restringe al controllo dei link markdown. Serve a `--sorgenti`:
    alberi e path inline sono tarati sui tre documenti d'ingresso, e scatenarli
    su seicento file aprirebbe una superficie di falsi positivi che nessuno ha
    misurato — l'errore che il lotto 4a aveva evitato apposta.
    """
    doc = ROOT / doc_rel
    if not doc.exists():
        return [{"doc": doc_rel, "line": 0, "path": doc_rel, "source": "doc", "reason": "documento assente"}]
    text = doc.read_text(encoding="utf-8", errors="ignore")
    skip = ignored_lines(text)
    found: list[dict] = []
    seen: set[tuple[str, str]] = set()
    controlli = [("link", paths_from_links(text, doc))]
    if not solo_link:
        controlli = [("tree", paths_from_tree_blocks(text)),
                     *controlli,
                     ("inline", paths_from_inline(text, tops))]
    for source, items in controlli:
        for lineno, rel in items:
            if lineno in skip or (source, rel) in seen:
                continue
            seen.add((source, rel))
            if _is_generated_mirror(rel) or _exists(rel):
                continue
            found.append({"doc": doc_rel, "line": lineno, "path": rel, "source": source,
                          "reason": "percorso inesistente"})
    return found


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        prog="validate_docs.py",
        description="Verifica che i percorsi citati nei documenti d'ingresso esistano davvero.",
    )
    ap.add_argument("--doc", action="append", metavar="FILE",
                    help="Documento da controllare (ripetibile). Default: AGENTS.md, README.md, docs/INDEX.md.")
    ap.add_argument("--sorgenti", action="store_true",
                    help="Tutti i markdown scritti a mano: link relativi, percorsi fra backtick, percorsi assoluti. "
                         "Esclude generati, mirror per-agente e pacchetti vendored.")
    ap.add_argument("--verbose", action="store_true", help="Elenca anche i percorsi verificati con successo.")
    ap.add_argument("--json", action="store_true", help="Report in JSON (opt-in).")
    ap.add_argument("--readme-adr", action="store_true",
                    help="Solo il controllo del «N ADR» del README contro i file di plans/adr/ "
                         "(template ADR-0000 escluso).")
    ap.add_argument("--readme-fatti", action="store_true",
                    help="Solo il controllo dei numeri di diagrammi (README, docs/INDEX.md) e di skill "
                         "(README) contro ARCHITETTURA.md e skills/.")
    ap.add_argument("--prossimo-adr", action="store_true",
                    help="Stampa l'ultimo ADR sul disco, i numeri prenotati in plans/adr-prenotati.json e il primo numero libero. "
                         "Da eseguire PRIMA di scrivere un ADR nuovo: e' la regola "
                         "d'oro dei numeri (ADR-0009).")
    args = ap.parse_args(argv)

    if getattr(args, "prossimo_adr", False):
        usati = numeri_adr()
        print(f"Ultimo ADR sul disco: ADR-{max(usati, default='0000')}"
              f"  ({len(usati)} numeri usati, {sum(len(v) for v in usati.values())} file)")
        for v in prenotazioni_adr():
            print(f"Prenotato: ADR-{v['numero']} «{v['slug']}» ({v['chi']}, dal {v['dal']})")
        print(f"Il prossimo numero libero: {prossimo_adr()}")
        collisioni = {n: f for n, f in usati.items() if len(f) > 1}
        if collisioni:
            print("\n⚠ collisioni gia' presenti:", file=sys.stderr)
            for n, f in sorted(collisioni.items()):
                print(f"  ADR-{n}: " + " · ".join(f), file=sys.stderr)
            return 1
        return 0

    if args.sorgenti and args.doc:
        ap.error("--sorgenti enumera l'insieme da solo: non si combina con --doc")
    if args.readme_adr and args.readme_fatti:
        ap.error("--readme-adr e --readme-fatti girano da soli: non si combinano")

    tops = _toplevel_dirs()
    problems: list[dict] = []

    if args.readme_adr:
        if args.doc or args.sorgenti:
            ap.error("--readme-adr gira da solo")
        problems = adr_nel_readme()
        if args.json:
            print(json.dumps({"report_version": 1, "docs": ["README.md"], "problems": problems},
                             indent=2, ensure_ascii=False, sort_keys=False))
            return 1 if problems else 0
        for p in problems:
            print(f"  {p['doc']}:{p['line']}  [{p['source']}]  {p['reason']}", file=sys.stderr)
        if not problems:
            print(f"✓ validate_docs: il README dice il numero vero di ADR ({conta_adr()})")
        return 1 if problems else 0

    if args.readme_fatti:
        if args.doc or args.sorgenti:
            ap.error("--readme-fatti gira da solo")
        problems = fatti_nel_readme()
        if args.json:
            print(json.dumps({"report_version": 1, "docs": ["README.md", "docs/INDEX.md"],
                              "problems": problems}, indent=2, ensure_ascii=False, sort_keys=False))
            return 1 if problems else 0
        for p in problems:
            print(f"  {p['doc']}:{p['line']}  [{p['source']}]  {p['reason']}", file=sys.stderr)
        if not problems:
            print(f"✓ validate_docs: il README dice i numeri veri "
                  f"({conta_diagrammi()} diagrammi, {conta_skill()} skill)")
        return 1 if problems else 0

    if args.sorgenti:
        docs = sorgenti(".md")
        runtime = _uscite_a_runtime()
        for d in docs:
            problems.extend(check_doc(d, tops, solo_link=True))
            problems.extend(percorsi_inline(d, tops, runtime))
        # I path assoluti si cercano anche negli script: e' li' che fanno danno.
        for d in sorgenti(".md", ".py"):
            problems.extend(percorsi_assoluti(d))
        problems.extend(indice_adr())
        problems.extend(adr_duplicati())
        problems.extend(adr_prenotati_in_conflitto())
        problems.extend(adr_nel_readme())
        problems.extend(fatti_nel_readme())
    else:
        docs = args.doc or DEFAULT_DOCS
        for d in docs:
            problems.extend(check_doc(d, tops))
        if not args.doc:
            problems.extend(adr_nel_readme())
            problems.extend(fatti_nel_readme())

    problems.sort(key=lambda p: (p["doc"], p["line"], p["path"]))

    if args.json:
        # R-117, terzo lotto: con --sorgenti «docs» sono ~1.700 percorsi
        # (125 KB) che nessuno legge; l'elenco torna con --verbose.
        rapporto = {"report_version": 1, "docs_totali": len(docs)}
        if args.verbose or not args.sorgenti:
            rapporto["docs"] = docs
        rapporto["problems"] = problems
        print(json.dumps(rapporto, indent=2, ensure_ascii=False, sort_keys=False))
        return 1 if problems else 0

    assoluti = [p for p in problems if p["source"] == "assoluto"]
    mancanti = [p for p in problems if p["source"] == "indice"]
    duplicati = [p for p in problems if p["source"] == "duplicato"]
    prenotati = [p for p in problems if p["source"] == "prenotazione"]
    inesistenti = [p for p in problems
                   if p["source"] not in {"assoluto", "indice", "futuro", "prenotazione",
                                           "readme-adr", "readme-fatti"}]
    futuri = [p for p in problems if p["source"] == "futuro"]

    if not problems:
        coda = ", nessun percorso inesistente ne' assoluto" if args.sorgenti else ", nessun percorso inesistente"
        print(f"✓ validate_docs: {len(docs)} documenti{coda}")
        if args.verbose:
            for d in docs:
                print(f"  · {d}")
        return 0

    print(f"✗ validate_docs: {len(problems)} percorsi da correggere\n", file=sys.stderr)
    for p in problems:
        dettaglio = p["reason"] if p["source"] in {"readme-adr", "readme-fatti"} else p["path"]
        print(f"  {p['doc']}:{p['line']}  [{p['source']}]  {dettaglio}", file=sys.stderr)
    if inesistenti:
        print("\nLa documentazione asserisce una struttura che il filesystem non ha.",
              file=sys.stderr)
        print("Correggere il documento (o creare il percorso). Finding T4, audit 2026-08-05.",
              file=sys.stderr)
    if futuri:
        print(f"\n{len(futuri)} riga/e dichiarano «futuro» un file che adesso esiste.",
              file=sys.stderr)
        print("Il piano racconta ancora come da fare una cosa fatta: aggiornarlo e "
              "togliere il marcatore.", file=sys.stderr)
    if mancanti:
        print(f"\n{len(mancanti)} ADR esistono e non sono elencati in {INDICE_ADR} §4.",
              file=sys.stderr)
        print("Un indice a mano accanto a una cartella si sfasa. Aggiungere la riga.",
              file=sys.stderr)
    if duplicati:
        numeri = sorted({p["path"] for p in duplicati})
        print(f"\n{len(numeri)} numero/i ADR usato/i da piu' decisioni: "
              + ", ".join(numeri), file=sys.stderr)
        print("Il numero di un ADR e' la sua identita': si cita nei commit, nei piani",
              file=sys.stderr)
        print("e nei changelog, e due decisioni che lo condividono rendono ambigua ogni",
              file=sys.stderr)
        print("citazione gia' scritta. Rinumerare quello piu' recente e correggere i",
              file=sys.stderr)
        print(f"riferimenti. Il primo libero: {prossimo_adr()}", file=sys.stderr)
    if prenotati:
        for p in prenotati:
            print(f"\n{p['path']}: {p['reason']}.", file=sys.stderr)
        print(f"Il primo numero libero: {prossimo_adr()}", file=sys.stderr)
    if assoluti:
        print("\nUn percorso assoluto rende il documento vero su un solo computer.",
              file=sys.stderr)
        print("Renderlo relativo alla radice del repo. Se la riga *descrive* il difetto",
              file=sys.stderr)
        print("invece di commetterlo, marcarla: <!-- validate-docs: ignore -->",
              file=sys.stderr)
    return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(2)
