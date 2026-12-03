#!/usr/bin/env python3
"""La sveglia del coordinatore: dai thread aperti ricava le azioni da fare, senza farle.

Un coordinatore che lancia thread in parallelo ne perde il filo: quelli che hanno
finito restano aperti, quelli fermi da un limite d'uso non ripartono, quelli che
consumano quando la quota è alta non si fermano. Questo script legge lo stato
(l'elenco dei thread, le istantanee delle sessioni, il piano, la memoria storica,
la coda, il registro delle finestre) e stampa una lista di azioni. Non chiama
nessuno strumento: le azioni (`risolvi`, `riprendi`, `programma`, `pausa`,
`emergenza`, `via`) le esegue chi lo lancia, con i suoi strumenti. Non conosce nessun
progetto: percorsi e regole arrivano da argomenti o da un JSON di configurazione.

Uso:
  python3 sveglia_coordinatore.py --threads FILE [--sessioni FILE...] [--piano FILE]
        [--memoria-storica FILE] [--coda DIR] [--registro FILE] [--urgenti ID_O_TITOLO,...]
        [--non-urgenti ID_O_TITOLO,...] [--prs FILE] [--config FILE] [--ora ISO] [--json]
  python3 sveglia_coordinatore.py --installa DIR      # copia autonoma con l'hash in testa
  python3 sveglia_coordinatore.py --check-copia FILE  # esce 1 se la copia è vecchia

Ingressi (tutti accettano JSON puro, JSONL o testo con JSON dentro):
  --threads FILE      l'elenco dei thread: lista, o {threads: [...]}; ogni thread ha id,
                      title, state (working, blocked, review_ready, done, failed, stopped)
                      e l'ultima attività. Facoltativi: session_id, last_error, status_detail,
                      rate_limit_info, resolved.
  --prs FILE          le PR (list_prs): lista o {pull_requests: [...]}; ogni PR ha number, title, state
                      (draft, open, merged, closed, anche maiuscolo), url e, facoltativi, ci_rollup_state
                      (SUCCESS, PENDING, FAILURE, ERROR) e session_id. Si abbinano al thread sul suffisso
                      del session_id («session_X» e «cse_X» hanno lo stesso X). Facoltativo: senza, nulla cambia.
  --sessioni FILE...  istantanee di una sessione ({ccr: {...}}): servono per il limite d'uso
                      (rate_limit_info.status/resetsAt, post_turn_summary.status_detail).
                      Si abbinano al thread per session_id, per id o per titolo.
  --piano FILE        un registro a caselle: righe `- [x] **R-nnn** titolo` e, sotto, i campi
                      `Thread: titolo` e `Visto: #PR · SHA · data · chi`.
  --memoria-storica FILE   voci `### MS-nnnn` con `- **PR:** #n` e `- **Nodo:** R-nnn`.
  --coda DIR          un file .md per thread, nome = titolo in forma slug (minuscolo, senza
                      accenti, trattini): «Fissare lo standard» -> fissare-lo-standard.md.
  --registro FILE     il registro delle finestre del piano (righe `{"tipo": "finestre", ...}`,
                      come lo scrive contatore_token.py): per il gradino di pausa.

Azioni (testo e --json), ognuna con tipo, thread, motivo e prove:
  risolvi    il thread è done/review_ready, il suo unico nodo è [x] con Visto (PR o SHA con una lettera
             a-f) e c'è una voce di memoria storica che cita il nodo, o la PR del Visto se la voce non
             ha un campo Nodo; oppure un file di coda. Un thread senza nodo si chiude solo col file di
             coda. Una voce con `Nodo: nessuno` o altri nodi non prova nulla. Se manca una prova, o il
             thread è in più nodi: `manca`, con l'elenco, mai `risolvi`.
  riprendi   failed/stopped per un limite d'uso, reset + margine passato, gradino 0 o non valutabile.
  attendi    il limite è passato ma il gradino è a/b/c: non riparte (`quando`: il reset di quella finestra).
  programma  il reset è nel futuro: `quando` è l'ora UTC per send_later; sopra soglia è il più tardo
             fra il reset del thread e quello della finestra sopra soglia.
  pausa      gradino b: i thread working non urgenti, fino al reset (`quando`).
  emergenza  gradino c (cinque ore da 0,90): i thread working non urgenti da interrompere.
  via        (solo con --prs) «dai il via / riavvia». Una PR aperta (draft/open), del piano (il titolo ha un
             id di nodo, con confini, e con --piano il nodo esiste nel piano) o abbinata a un thread, quando:
             (a) il thread manca, è risolto o non è attivo e la CI è SUCCESS: `gesto` = merge; oppure (b) il
             thread non è attivo da più di `attesa_via_min` minuti, anche con CI non verde: `gesto` = riavvia.
             Attivo = non risolto, working, status_category ≠ review_ready, ultima attività entro
             `attesa_via_min` minuti. Mai `via` per un thread blocked (con PR verde: `manca`, serve una
             persona), per PR merged/closed, né per un thread failed/stopped per un limite d'uso
             (riprendi/programma/attendi). Una PR senza session_id non si abbina: `manca`. Un thread
             done/review_ready con la PR ancora aperta non si risolve: è `via`. Con list_prs troncato, un
             thread finito senza PR visibile è `manca` («rilancia list_prs con limit più alto»).
             Campi: gesto, consuma, thread, thread_id, pr, url, ci, nodo, attesa_min, motivo, prove,
             messaggio (`messaggio_via`; null senza thread) e posizione. Un «riavvia» a gradino ≠ 0 o non
             valutabile ha consuma=true. Il merge lo fa il coordinatore col suo strumento, nell'ordine di
             `posizione` (prima `Ordine:` del nodo nel piano, poi il numero di PR), uno alla volta: la
             prima è «prima in coda». `via` non avvia thread nuovi: non dipende dal gradino.
  manca      una prova o un dato non c'è o non torna (reset di testo e JSON discordi, reset senza fuso,
             titolo di sessione ambiguo, reset della finestra assente): nessun gesto.
Il reset di un thread fermo viene dalla finestra che limita: una con status ≠ allowed, poi rateLimitType,
poi il massimo dei reset noti. I thread blocked sono lasciati stare («serve una persona»).
Urgente: un thread in review_ready, un id o titolo di --urgenti, un thread senza nodo nel piano,
un nodo non chiuso con `Urgenza: high` o con `Ordine:`. --non-urgenti dichiara fermabile un thread
(anche senza nodo); --urgenti vince.

Avvio: `avvio` (true/false) e `avvio_motivo` nell'esito, «NESSUN AVVIO: motivo» nel testo. Si avvia
solo a gradino 0; col gradino non valutabile non si avvia (fallisce chiuso).

Gradino: 0 sotto soglia, a sopra soglia, b a soglia + margine, c cinque ore >= 0,90, con le
stesse soglie di contatore_token.py (settimana 0,70, cinque ore 0,75). La lettura più
vecchia di `finestre_eta_max_min` (30), o osservata più di un minuto nel futuro, non conta: l'avviso
lo dice e non si ferma nessuno. Senza --registro si usa «registro» di --config; se manca anche
quello, avviso ATTENZIONE e nessun avvio.

Configurazione (--config, JSON; le chiavi che iniziano per `_` sono commenti; non si legge
nessun file da solo, quindi in questo repo si passa `--config plans/contesto/consumi.json`).
I DEFAULT sono quelli di questo repo (id dei nodi `R-nnn`, campi `Thread`/`Visto`/`Urgenza`/`Ordine`,
voci `MS-nnnn`): un altro progetto li cambia con id_nodo_regex, campo_thread, campo_visto,
campo_urgenza, campo_ordine, prefisso_ms, campi_piano. Altre chiavi: soglia_settimana, soglia_cinque_ore,
gradino_b_margine, gradino_c_cinque_ore, finestre_eta_max_min, stati_risolvibili, messaggio_ripresa,
attesa_via_min (20), messaggio_via, margine_reset_s, registro (il registro delle finestre, se manca --registro). Il file di
contatore_token.py va bene com'è.

Codici d'uscita: 0 nessuna azione, 1 almeno un'azione, 2 input illeggibile (o copia non verificabile).
Canale: unstable (ADR-0099). Solo stdlib; un file solo, gira con `python3 -I` da una copia.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path

QUI = Path(__file__).resolve()
NOME = "sveglia_coordinatore.py"
INTESTAZIONE = "# copia di scripts/sveglia_coordinatore.py, sha256 "

DEFAULT = {
    "soglia_settimana": 0.70,
    "soglia_cinque_ore": 0.75,
    "gradino_b_margine": 0.05,
    "gradino_c_cinque_ore": 0.90,
    "finestre_eta_max_min": 30,
    "stati_risolvibili": ["done", "review_ready"],
    "messaggio_ripresa": "Il limite d'uso è passato: riprendi il lavoro da dove ti eri fermato, senza rifare i passi già fatti.",
    "margine_reset_s": 60,
    "registro": None,
    "attesa_via_min": 20,  # minuti oltre i quali un thread fermo con la PR aperta aspetta il via
    "messaggio_via": ("La tua PR è verde e aspetta il via: allinea il ramo a main se serve, controlla la CI e, "
                      "se il piano lo prevede, mettila in auto-merge; altrimenti dimmi che cosa manca."),
    "tolleranza_testo_s": 300,  # testo e JSON dello stesso reset: il testo arriva all'ora o al minuto
    # i default di questo repo (RumblingStone): un altro progetto li cambia in --config
    "id_nodo_regex": r"R-\d+",
    "campo_thread": "Thread",
    "campo_visto": "Visto",
    "campo_urgenza": "Urgenza",
    "campo_ordine": "Ordine",
    "prefisso_ms": "MS-",
    "campi_piano": ["Resp", "Dip", "Dal", "Fonte", "Padre", "Visto", "Thread", "Card", "Budget", "Ramo",
                    "Canale", "Urgenza", "Ok", "Promozione", "Ordine"],
}
STATI = {"working", "blocked", "review_ready", "done", "failed", "stopped"}
RE_LIMITE = re.compile(r"\b(usage|weekly|five[- ]?hour|5[- ]?hour|session|rate)[ -]?limit\b|"
                       r"\blimit\b[^.\n]{0,40}\b(reached|hit|exceeded)\b|\bhit your[^.\n]{0,20}\blimit\b|"
                       r"\bout of (usage|credits)\b", re.I)
MESI = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


class ErroreInput(ValueError):
    """Input illeggibile o incompleto (codice d'uscita 2)."""


# ---------------------------------------------------------------- tempo

def _ora(testo: str | None) -> datetime:
    if not testo:
        return datetime.now(timezone.utc)
    try:
        d = datetime.fromisoformat(str(testo).strip().replace("Z", "+00:00"))
    except ValueError as e:
        raise ErroreInput(f"ora illeggibile: {testo!r} ({e})") from e
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def _iso(d: datetime) -> str:
    return d.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _epoca(v) -> datetime | None:
    if isinstance(v, (int, float)) and v > 0:
        return datetime.fromtimestamp(v / 1000 if v > 1e11 else v, timezone.utc)
    return None


def reset_da_testo(testo: str, ora: datetime) -> tuple[datetime | None, bool]:
    """«resets Dec 9, 7am (UTC)» -> (datetime UTC, False). Senza fuso -> (None, True); senza reset -> (None, False)."""
    m = re.search(r"resets?\s+(?:(?:on\s+)?([A-Za-z]{3})[a-z]*\s+(\d{1,2}),?\s+)?(?:at\s+)?(\d{1,2})(?::(\d\d))?\s*(am|pm)"
                  r"(?:\s*\(?(UTC|GMT|Z)\)?)?", testo, re.I)
    if not m:
        return None, False
    if not m.group(6):
        return None, True
    h = int(m.group(3)) % 12 + (12 if m.group(5).lower() == "pm" else 0)
    minuti = int(m.group(4) or 0)
    try:
        if m.group(1):
            mese = MESI.get(m.group(1).lower())
            if not mese:
                return None, False
            d = datetime(ora.year, mese, int(m.group(2)), h, minuti, tzinfo=timezone.utc)
            return (d.replace(year=d.year + 1) if d < ora - timedelta(days=180) else d), False
        d = ora.replace(hour=h, minute=minuti, second=0, microsecond=0)
        return (d if d >= ora else d + timedelta(days=1)), False
    except ValueError:
        return None, False


def slug(titolo: str) -> str:
    """Il nome di un file di coda (la stessa regola di memoria_coda.py), senza estensione."""
    s = unicodedata.normalize("NFKD", titolo.casefold())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


# ---------------------------------------------------------------- lettura degli ingressi

def estrai_json(testo: str) -> list:
    """Valori JSON dal testo: puro, JSONL, o oggetti bilanciati in mezzo al testo."""
    t = testo.strip()
    try:
        return [json.loads(t)]
    except json.JSONDecodeError:
        pass
    righe = [r.strip() for r in t.splitlines() if r.strip()]
    try:
        valori = [json.loads(r) for r in righe]
        if valori:
            return valori
    except json.JSONDecodeError:
        pass
    dec, i, trovati = json.JSONDecoder(), 0, []
    while True:
        cand = [p for p in (t.find("{", i), t.find("[", i)) if p >= 0]
        if not cand:
            break
        i = min(cand)
        try:
            v, fine = dec.raw_decode(t, i)
        except json.JSONDecodeError:
            i += 1
            continue
        if isinstance(v, (dict, list)):
            trovati.append(v)
            i = fine
        else:
            i += 1
    if not trovati:
        raise ErroreInput("nessun oggetto JSON nel testo")
    return trovati


def _leggi(percorso: Path, cosa: str) -> str:
    if not percorso.is_file():
        raise ErroreInput(f"{cosa} non trovato: {percorso}")
    return percorso.read_text(encoding="utf-8", errors="replace")


def _dict_thread(v, fuori: list) -> None:
    if isinstance(v, list):
        for x in v:
            _dict_thread(x, fuori)
    elif isinstance(v, dict):
        if "state" in v and ("title" in v or "id" in v or "thread_id" in v):
            fuori.append(v)
        else:
            for chiave in ("threads", "sessions", "items", "data", "result"):
                if chiave in v:
                    _dict_thread(v[chiave], fuori)


def leggi_thread(testo: str) -> list[dict]:
    grezzi: list[dict] = []
    for v in estrai_json(testo):
        _dict_thread(v, grezzi)
    if not grezzi:
        raise ErroreInput("nessun thread riconoscibile (servono i campi state e title o id)")
    thread = []
    for g in grezzi:
        stato = str(g.get("state") or "").strip().lower()
        if stato not in STATI:
            raise ErroreInput(f"stato di thread sconosciuto: {g.get('state')!r} (id {g.get('id')})")
        tid = g.get("id") or g.get("thread_id")
        thread.append({"id": tid, "title": str(g.get("title") or g.get("name") or tid or ""),
                       "state": stato, "session_id": g.get("session_id"),
                       "status_bucket": g.get("status_bucket"), "status_category": g.get("status_category"),
                       "ultima_attivita": g.get("last_activity") or g.get("lastActivity") or g.get("last_activity_at")
                       or g.get("updated_at"),
                       "resolved": bool(g.get("resolved")), "grezzo": g})
    return thread


def leggi_prs(testo: str) -> tuple[list[dict], bool]:
    """(PR, troncato): da list_prs, lista o {pull_requests: [...]}; `truncated: true` è riportato."""
    prs, troncato, contenitore = [], False, False

    def cerca(v):
        nonlocal troncato, contenitore
        if isinstance(v, list):
            contenitore = True
            for x in v:
                cerca(x)
        elif isinstance(v, dict):
            if "number" in v and "state" in v:
                prs.append(v)
                return
            if v.get("truncated"):
                troncato = True
            for chiave in ("pull_requests", "prs", "items", "data", "result"):
                if chiave in v:
                    contenitore = True
                    cerca(v[chiave])

    for v in estrai_json(testo):
        cerca(v)
    if not contenitore:  # una lista o {pull_requests: []} vuoti sono validi: nessuna PR
        raise ErroreInput("nessun elenco di PR riconoscibile (una lista, o {pull_requests: [...]})")
    return prs, troncato


def suffisso_sessione(sid) -> str | None:
    """«cse_X» e «session_X» hanno lo stesso suffisso X: è quello che abbina PR e thread."""
    if not sid or not str(sid).strip():
        return None
    s = str(sid).strip()
    return s.split("_", 1)[1] if "_" in s else s


def leggi_sessioni(testi: list[str]) -> list[dict]:
    """Istantanee di sessione: {id, title, status, rl, dettaglio}. Quelle senza `ccr` si ignorano."""
    trovate: list[dict] = []

    def cerca(v):
        if isinstance(v, list):
            for x in v:
                cerca(x)
        elif isinstance(v, dict):
            if isinstance(v.get("ccr"), dict):
                ccr = v["ccr"]
                ext = ccr.get("external_metadata") or v.get("external_metadata") or {}
                trovate.append({"id": ccr.get("id"), "title": ccr.get("title"), "status": ccr.get("session_status"),
                                "rl": ext.get("rate_limit_info") if isinstance(ext.get("rate_limit_info"), dict) else None,
                                "dettaglio": (ccr.get("post_turn_summary") or {}).get("status_detail") or ""})
            else:
                for chiave in ("sessions", "items", "data"):
                    if chiave in v:
                        cerca(v[chiave])

    for t in testi:
        for v in estrai_json(t):
            cerca(v)
    return trovate


def leggi_piano(testo: str, cfg: dict) -> list[dict]:
    campi = sorted(set(cfg["campi_piano"]) | {cfg["campo_thread"], cfg["campo_visto"], cfg["campo_urgenza"], cfg["campo_ordine"]})
    re_punto = re.compile(r"^- \[(.)\] \*\*(" + cfg["id_nodo_regex"] + r")\*\* (.+)$")
    re_campo = re.compile(r"(?:^|\s·\s)(" + "|".join(map(re.escape, campi)) + r"): ")
    punti, corrente = [], None
    for riga in testo.splitlines():
        m = re_punto.match(riga)
        if m:
            corrente = {"stato": m.group(1), "id": m.group(2), "titolo": m.group(3), "campi": {}}
            punti.append(corrente)
            continue
        if corrente is None:
            continue
        if not riga.startswith("  - "):
            if riga.strip() and not riga.startswith("  "):
                corrente = None
            continue
        corpo = riga[4:]
        if re.match(r"(Chiusura|Misura): ", corpo):
            continue
        parti = re_campo.split(corpo)
        for i in range(1, len(parti) - 1, 2):
            corrente["campi"][parti[i]] = parti[i + 1].strip()
    return punti


def leggi_ms(testo: str, cfg: dict) -> list[dict]:
    re_voce = re.compile(r"^### (" + re.escape(cfg["prefisso_ms"]) + r"\d+)\b")
    voci, corrente = [], None
    for riga in testo.splitlines():
        m = re_voce.match(riga)
        if m:
            corrente = {"id": m.group(1), "prs": set(), "nodi": set(), "nodo_dichiarato": False}
            voci.append(corrente)
            continue
        if corrente is None:
            continue
        m = re.match(r"^- \*\*(PR|Nodo):\*\*\s*(.*)$", riga)
        if m and m.group(1) == "PR":
            corrente["prs"] |= {int(n) for n in re.findall(r"#(\d+)", m.group(2))}
        elif m:
            corrente["nodo_dichiarato"] = True
            corrente["nodi"] |= set(re.findall(cfg["id_nodo_regex"], m.group(2)))
    return voci


def file_di_coda(cartella: Path | None) -> set[str]:
    if cartella is None:
        return set()
    if not cartella.is_dir():
        raise ErroreInput(f"cartella di coda non trovata: {cartella}")
    return {f.stem for f in cartella.glob("*.md") if f.is_file() and f.stat().st_size > 0 and f.stem != "LEGGIMI"}


# ---------------------------------------------------------------- configurazione e gradino

def carica_config(percorso: Path | None) -> dict:
    cfg = dict(DEFAULT)
    if percorso:
        try:
            dati = json.loads(_leggi(percorso, "configurazione"))
        except json.JSONDecodeError as e:
            raise ErroreInput(f"{percorso}: JSON illeggibile ({e})") from e
        if not isinstance(dati, dict):
            raise ErroreInput(f"{percorso}: serve un oggetto JSON")
        cfg.update({k: v for k, v in dati.items() if not k.startswith("_")})
    return cfg


def gradino_dal_registro(registro: Path | None, ora: datetime, cfg: dict) -> tuple[dict | None, str | None]:
    """(gradino, avviso). Lo stesso calcolo di `contatore_token.py gradino`; (None, avviso) se non si può dire."""
    if registro is None:
        return None, ("ATTENZIONE: nessun registro delle finestre (né --registro né «registro» in --config): "
                      "il gradino non è valutabile, nessun avvio e nessuna pausa")
    if not registro.is_file():
        return None, (f"ATTENZIONE: registro delle finestre non trovato ({registro}): "
                      "il gradino non è valutabile, nessun avvio e nessuna pausa")
    letture = []
    for n, r in enumerate(registro.read_text(encoding="utf-8").splitlines(), 1):
        if not r.strip():
            continue
        try:
            d = json.loads(r)
        except json.JSONDecodeError as e:
            raise ErroreInput(f"{registro}:{n}: riga illeggibile ({e})") from e
        if isinstance(d, dict) and d.get("tipo") == "finestre":
            letture.append(d)
    if not letture:
        return None, "nessuna lettura delle finestre nel registro: il gradino non è valutabile, nessuna pausa"

    def quando(d):
        return _ora(d.get("osservata") or d["ora"])

    ultima = max(letture, key=quando)
    eta = (ora - quando(ultima)).total_seconds() / 60
    massimo = float(cfg["finestre_eta_max_min"])
    if eta < -1:  # più di un minuto avanti all'orologio (la stessa soglia di contatore_token.py)
        return None, (f"la lettura delle finestre è osservata nel futuro ({_iso(quando(ultima))}, {-eta:.0f} minuti "
                      "oltre l'ora): scartata, gradino non valutabile, nessuna pausa")
    if eta > massimo:
        return None, f"la lettura delle finestre ha {eta:.0f} minuti, oltre {massimo:.0f}: gradino non valutabile, nessuna pausa"
    for k in ("five_hour", "seven_day"):
        if ultima.get(f"{k}_reset") and _ora(ultima[f"{k}_reset"]) <= ora:
            return None, f"la finestra {k} si è azzerata dopo la lettura: gradino non valutabile, nessuna pausa"
    eps = 1e-9
    sw, sf = float(cfg["soglia_settimana"]), float(cfg["soglia_cinque_ore"])
    m, c5 = float(cfg["gradino_b_margine"]), float(cfg["gradino_c_cinque_ore"])
    w, f = float(ultima["seven_day"]), float(ultima["five_hour"])
    sopra = {"seven_day": w >= sw - eps, "five_hour": f >= sf - eps}
    sopra_b = {"seven_day": w >= sw + m - eps, "five_hour": f >= sf + m - eps}
    if f >= c5 - eps:
        g, di = "c", ["five_hour"]
    elif any(sopra_b.values()):
        g, di = "b", [k for k, v in sopra_b.items() if v]
    elif any(sopra.values()):
        g, di = "a", [k for k, v in sopra.items() if v]
    else:
        g, di = "0", []
    resets = [_ora(ultima[f"{k}_reset"]) for k in di if ultima.get(f"{k}_reset")]
    return {"gradino": g, "reset": _iso(max(resets)) if resets else None, "seven_day": w, "five_hour": f,
            "osservata": _iso(quando(ultima))}, None


def avvio_dal_gradino(gradino: dict | None, avviso: str | None) -> tuple[bool, str]:
    """Si può avviare un thread nuovo? Solo a gradino 0; se il gradino non si sa, no (fallisce chiuso)."""
    if gradino is None:
        return False, avviso or "il gradino non è valutabile"
    quadro = f"settimana {gradino['seven_day']:.2f}, cinque ore {gradino['five_hour']:.2f}"
    if gradino["gradino"] == "0":
        return True, f"gradino 0 ({quadro}), sotto soglia"
    fino = f", fino al reset del {gradino['reset']}" if gradino["reset"] else ""
    return False, f"gradino {gradino['gradino']} ({quadro}), sopra soglia{fino}"


# ---------------------------------------------------------------- le azioni

def _azione(tipo: str, t: dict, motivo: str, prove: list[str] | None = None, **extra) -> dict:
    a = {"tipo": tipo, "thread": {"id": t["id"], "title": t["title"], "state": t["state"],
                                  "ultima_attivita": t["ultima_attivita"]},
         "motivo": motivo, "prove": prove or []}
    a.update(extra)
    return a


def visto_valido(visto: str) -> tuple[list[str], list[str]]:
    """Numeri di PR e SHA del Visto. Uno SHA ha 7-40 cifre esadecimali e almeno una lettera a-f
    (una data o un numero di sette cifre non lo è)."""
    prs = re.findall(r"#(\d+)", visto)
    shas = re.findall(r"\b(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b", visto)
    return prs, shas


def azione_risolvi(t: dict, nodi: list[dict], ms: list[dict], coda: set[str], con_piano: bool, cfg: dict) -> dict:
    prove, mancano = [], []
    coda_ok = slug(t["title"]) in coda
    if coda_ok:
        prove.append(f"file di coda {slug(t['title'])}.md")
    if not nodi:
        if not coda_ok:
            mancano.append("il file di coda (un thread senza nodo nel piano si chiude solo con quello)")
            if not con_piano:
                mancano.append("il piano non è stato dato: il nodo non si può cercare")
        if mancano:
            return _azione("manca", t, "thread senza nodo nel piano e senza voce di coda", prove, mancano=mancano)
        return _azione("risolvi", t, "thread senza nodo nel piano, con la voce di coda", prove)
    if len(nodi) > 1:
        return _azione("manca", t, "il thread compare in più nodi del piano", prove,
                       mancano=["più nodi per questo thread: " + ", ".join(n["id"] for n in nodi)
                                + " (quale chiude il thread lo decide una persona)"])
    nodo = nodi[0]
    prove.insert(0, f"nodo {nodo['id']} [{nodo['stato']}]")
    if nodo["stato"] != "x":
        mancano.append(f"il nodo {nodo['id']} è [{nodo['stato']}], non [x]")
    visto = nodo["campi"].get(cfg["campo_visto"], "")
    prs, shas = visto_valido(visto)
    if not (prs or shas):
        mancano.append(f"il {cfg['campo_visto']} del nodo {nodo['id']} (numero di PR o SHA)")
    else:
        prove.append(f"{cfg['campo_visto']} {visto}")
    voce = next((v for v in ms if nodo["id"] in v["nodi"]), None)
    via = f"cita il nodo {nodo['id']}"
    if voce is None:
        # la sola PR vale se la voce non dichiara nessun campo Nodo; con `Nodo: nessuno` o altri nodi non prova nulla
        voce = next((v for v in ms if not v["nodo_dichiarato"] and any(int(p) in v["prs"] for p in prs)), None)
        via = "cita la PR del Visto (nessun campo Nodo)"
    if voce is not None:
        prove.append(f"memoria storica {voce['id']} {via}")
    elif not coda_ok:
        solo_pr = next((v for v in ms if v["nodo_dichiarato"] and any(int(p) in v["prs"] for p in prs)), None)
        if solo_pr is not None:
            altri = ", ".join(sorted(solo_pr["nodi"])) or "nessun nodo"
            mancano.append(f"la voce {solo_pr['id']} cita la PR del Visto ma non {nodo['id']} (Nodo: {altri}): "
                           "solo PR, nessun nodo citato, non è una prova")
        mancano.append(f"una voce di memoria storica che citi {nodo['id']}, oppure il file di coda")
    if mancano:
        return _azione("manca", t, "prove incomplete per chiudere il thread", prove, mancano=mancano)
    return _azione("risolvi", t, f"nodo {nodo['id']} chiuso con {cfg['campo_visto']} e voce di memoria", prove)


def reset_del_limite(rl: dict) -> tuple[datetime | None, str]:
    """Il reset della finestra che limita davvero. Ordine: una finestra di unifiedWindows con status ≠ allowed,
    poi quella che nomina rateLimitType, poi il massimo dei reset noti (la finestra limitante non si sa);
    senza unifiedWindows, il resetsAt di primo livello."""
    top = _epoca(rl.get("resetsAt"))
    uw = rl.get("unifiedWindows") if isinstance(rl.get("unifiedWindows"), dict) else {}
    finestre = {k: v for k, v in uw.items() if isinstance(v, dict)}
    if not finestre:
        return top, "resetsAt di primo livello"
    bloccanti = [(k, _epoca(v.get("resetsAt"))) for k, v in finestre.items() if v.get("status") not in (None, "allowed")]
    bloccanti = [(k, r) for k, r in bloccanti if r]
    if bloccanti:
        k, r = max(bloccanti, key=lambda x: x[1])
        return r, f"finestra {k} (status ≠ allowed)"
    tipo = rl.get("rateLimitType")
    if tipo in finestre and _epoca(finestre[tipo].get("resetsAt")):
        return _epoca(finestre[tipo]["resetsAt"]), f"finestra {tipo} (rateLimitType)"
    noti = [r for r in [_epoca(v.get("resetsAt")) for v in finestre.values()] + [top] if r]
    if noti:
        return max(noti), "massimo dei reset (la finestra limitante non si sa)"
    return None, "nessun reset"


def limite_d_uso(t: dict, sess: dict | None, ora: datetime, cfg: dict) -> dict:
    """{limite, reset, fonti, problemi}: se è un limite d'uso, quando si azzera, da dove lo so e cosa non torna."""
    g = t["grezzo"]
    rls = [r for r in (g.get("rate_limit_info"), sess["rl"] if sess else None) if isinstance(r, dict)]
    testi = [str(x) for x in (g.get("last_error"), g.get("error"), g.get("status_detail"), g.get("message"),
                              sess["dettaglio"] if sess else None) if x]
    fonti, problemi, is_limite = [], [], False
    r_json = None
    for rl in rls:
        if rl.get("status") not in (None, "allowed"):
            is_limite = True
            fonti.append(f"rate_limit_info.status = {rl.get('status')}")
        r, da = reset_del_limite(rl)
        if r and r_json is None:
            r_json = r
            fonti.append(f"reset dal JSON: {da}")
    r_testo, senza_fuso = None, []
    for tx in testi:
        if RE_LIMITE.search(tx):
            is_limite = True
            fonti.append(f"«{tx[:80]}»")
            r, manca_fuso = reset_da_testo(tx, ora)
            if r and r_testo is None:
                r_testo = r
            elif manca_fuso:
                senza_fuso.append(tx[:80])
    reset = r_json or r_testo
    if r_json and r_testo and abs((r_json - r_testo).total_seconds()) > float(cfg["tolleranza_testo_s"]):
        problemi.append(f"il reset nel JSON ({_iso(r_json)}) e quello nel testo ({_iso(r_testo)}) non concordano: "
                        "non so quale finestra limita")
        reset = None
    elif reset is None and senza_fuso:
        problemi.append(f"il reset nel testo non ha il fuso orario («{senza_fuso[0]}»): non lo interpreto")
    if is_limite and reset:
        fonti.append(f"reset {_iso(reset)}")
    return {"limite": is_limite, "reset": reset, "fonti": fonti, "problemi": problemi}


def abbina_sessione(t: dict, sessioni: list[dict]) -> tuple[dict | None, list[dict]]:
    """(sessione, ambigue): per id si abbina una sola; per titolo, se ce n'è più d'una non si sceglie."""
    sid = t["grezzo"].get("session_id")
    for s in sessioni:
        if s["id"] and s["id"] in (sid, t["id"]):
            return s, []
    titolo = t["title"].strip().casefold()
    uguali = [s for s in sessioni if (s["title"] or "").strip().casefold() == titolo]
    if len(uguali) > 1:
        return None, uguali
    return (uguali[0] if uguali else None), []


MANCA_PR_NON_VISIBILE = "PR non visibile: list_prs troncato, rilancia list_prs con limit più alto"


def _minuti(ultima, ora: datetime) -> int | None:
    if not ultima:
        return None
    try:
        return int((ora - _ora(str(ultima))).total_seconds() // 60)
    except ErroreInput:
        return None


def thread_attivo(t: dict, ora: datetime, cfg: dict) -> bool:
    """Non risolto, working (anche per status_bucket) e attivo da meno di attesa_via_min minuti."""
    if t["resolved"] or t["state"] != "working" or t.get("status_bucket") not in (None, "working"):
        return False
    if t.get("status_category") == "review_ready":  # ha finito il turno
        return False
    m = _minuti(t["ultima_attivita"], ora)
    return m is not None and m <= float(cfg["attesa_via_min"])


def _manca_pr(p: dict, t: dict | None, motivo: str, mancano: list[str], prove: list[str]) -> dict:
    t = t or {"id": None, "title": f"PR #{p.get('number')}", "state": "(nessun thread)", "ultima_attivita": None}
    return _azione("manca", t, motivo, prove, mancano=mancano, pr=p.get("number"), url=p.get("url"))


def azioni_via(a_thread: list[dict], prs: list[dict], piano: list[dict], con_piano: bool, da_limite: set,
               gradino: dict | None, troncato: bool, cfg: dict, ora: datetime) -> tuple[list[dict], list[dict]]:
    """«Dai il via / riavvia»: PR aperte del piano o abbinate a un thread che non lavora. Mai eseguite.
    Torna (azioni, saltati): le azioni sono `via`, poi gli eventuali `manca`."""
    per_suffisso: dict[str, list[dict]] = {}
    for t in a_thread:
        k = suffisso_sessione(t.get("session_id"))
        if k:
            per_suffisso.setdefault(k, []).append(t)
    attesa = float(cfg["attesa_via_min"])
    ordine_nodo = {n["id"]: int(n["campi"][cfg["campo_ordine"]]) for n in piano
                   if n["campi"].get(cfg["campo_ordine"], "").strip().isdigit()}
    nodi_piano = {n["id"] for n in piano}
    re_nodo = re.compile(r"(?<![A-Za-z0-9])(?:" + cfg["id_nodo_regex"] + r")\b")
    if gradino is None:
        g_testo = "non valutabile"
    else:
        g_testo = gradino["gradino"]
    consuma_gradino = gradino is None or gradino["gradino"] != "0"
    trovate, manca, saltati = [], [], []
    for p in sorted(prs, key=lambda x: x.get("number") or 0):
        stato = str(p.get("state") or "").strip().lower()
        if stato not in ("draft", "open"):
            continue
        num = p.get("number")
        etichetta = f"PR #{num}"
        ci = str(p.get("ci_rollup_state") or "").strip().upper() or "assente"
        verde = ci == "SUCCESS"
        prove = [f"list_prs: #{num} {stato} {ci}"]
        m = re_nodo.search(str(p.get("title") or ""))
        nodo = m.group(0) if m else None
        del_piano = nodo is not None and (not con_piano or nodo in nodi_piano)
        chiave = suffisso_sessione(p.get("session_id"))
        if chiave is None:
            if del_piano:
                manca.append(_manca_pr(p, None, "PR del piano senza session_id: non si abbina a nessun thread",
                                       ["PR senza session_id: non so se un thread ci lavora"], prove))
            else:
                saltati.append({"thread": etichetta, "motivo": "non del piano e senza session_id: nessun thread da abbinare"})
            continue
        cand = per_suffisso.get(chiave, [])
        t = next((c for c in cand if not c["resolved"]), cand[0] if cand else None)
        if t is None and not del_piano:
            saltati.append({"thread": etichetta, "motivo": "non del piano (nessun nodo del piano nel titolo) e senza thread"})
            continue
        if t is not None and id(t) in da_limite:
            saltati.append({"thread": etichetta, "motivo": f"il thread «{t['title']}» segue la logica del limite d'uso"})
            continue
        if t is not None and t["state"] == "blocked" and not t["resolved"]:
            if verde:
                manca.append(_manca_pr(p, t, "thread bloccato con PR aperta e verde",
                                       ["thread bloccato con PR verde: guarda tu se aspetta solo il via"], prove))
            else:
                saltati.append({"thread": etichetta, "motivo": f"il thread «{t['title']}» è bloccato, serve una persona"})
            continue
        if t is not None and thread_attivo(t, ora, cfg):
            saltati.append({"thread": etichetta, "motivo": f"il thread «{t['title']}» è attivo"})
            continue
        vivo = t is not None and not t["resolved"]
        if vivo and t["state"] == "working" and _minuti(t["ultima_attivita"], ora) is None:
            saltati.append({"thread": etichetta, "motivo": f"il thread «{t['title']}» lavora, ma l'ultima attività non si legge"})
            continue
        m_att = _minuti(t["ultima_attivita"], ora) if vivo else None
        prove.append(f"list_threads: ultima attività {t['ultima_attivita']} (stato {t['state']}"
                     + (", risolto" if t["resolved"] else "") + ")" if t is not None
                     else "list_threads: nessun thread con la sessione di questa PR")
        if verde:
            gesto = "merge"
            if not vivo:
                motivo = ("PR verde senza thread: va in merge dal coordinatore (nessun messaggio)" if t is None else
                          "PR verde, thread risolto: va in merge dal coordinatore (nessun messaggio)")
                messaggio = None
            else:
                motivo = ("PR verde, il thread non lavora: va in merge dal coordinatore, nell'ordine di posizione "
                          "(o riavvia il thread col messaggio)")
                messaggio = cfg["messaggio_via"]
        elif vivo and m_att is not None and m_att > attesa:
            gesto = "riavvia"
            motivo = f"aspetta da {m_att} minuti: dai il via o riavvia per controllare la CI (CI {ci})"
            if t["state"] == "working":
                motivo += ". Se il thread è working, controlla prima che non stia eseguendo un comando lungo"
            messaggio = cfg["messaggio_via"]
        else:
            saltati.append({"thread": etichetta, "motivo": f"CI {ci} e il thread non aspetta da più di {attesa:.0f} minuti"
                            if t is not None else f"CI {ci} e nessun thread: niente da avviare"})
            continue
        consuma = gesto == "riavvia" and consuma_gradino
        if consuma:
            motivo += f". Riavviare consuma: gradino {g_testo}"
        trovate.append({"tipo": "via", "gesto": gesto, "consuma": consuma,
                        "thread": t["title"] if t is not None else "(nessun thread)",
                        "thread_id": t["id"] if t is not None else None, "pr": num, "url": p.get("url"), "ci": ci,
                        "nodo": nodo, "attesa_min": m_att, "motivo": motivo, "prove": prove, "messaggio": messaggio})
    trovate.sort(key=lambda a: (ordine_nodo.get(a["nodo"], 10 ** 9), a["pr"] or 0))
    for i, a in enumerate(trovate, 1):
        a["posizione"] = i
    if troncato:  # un thread working con category review_ready ha finito il turno: la sua PR potrebbe essere fuori elenco
        visibili = {suffisso_sessione(p.get("session_id")) for p in prs}
        for t in a_thread:
            if (t["state"] == "working" and t.get("status_category") == "review_ready" and not t["resolved"]
                    and not thread_attivo(t, ora, cfg) and suffisso_sessione(t.get("session_id")) not in visibili):
                manca.append(_azione("manca", t, "list_prs è troncato e il thread ha finito il turno", [],
                                     mancano=[MANCA_PR_NON_VISIBILE]))
    return trovate + manca, saltati


def calcola(a_thread: list[dict], sessioni: list[dict], piano: list[dict], ms: list[dict], coda: set[str],
            gradino: dict | None, urgenti: set[str], non_urgenti: set[str], cfg: dict, ora: datetime,
            con_piano: bool, prs: list[dict] | None = None, troncato: bool = False) -> tuple[list[dict], list[dict]]:
    per_thread: dict[str, list[dict]] = {}
    for p in piano:
        if p["campi"].get(cfg["campo_thread"]):
            per_thread.setdefault(slug(p["campi"][cfg["campo_thread"]]), []).append(p)

    def urgente(t: dict, nodi: list[dict]) -> tuple[bool, str]:
        chiavi = {slug(t["title"]), slug(str(t["id"]))}
        if t["state"] == "review_ready":
            return True, "in review_ready"
        if chiavi & urgenti or any(slug(n["id"]) in urgenti for n in nodi):
            return True, "indicato in --urgenti"
        if chiavi & non_urgenti or any(slug(n["id"]) in non_urgenti for n in nodi):
            return False, "indicato in --non-urgenti"
        if not nodi:
            return True, "senza nodo nel piano: non so se è sul cammino critico, non lo fermo"
        for n in nodi:
            if n["stato"] != "x" and (n["campi"].get(cfg["campo_urgenza"], "").strip().lower() == "high"
                                      or n["campi"].get(cfg["campo_ordine"], "").strip().isdigit()):
                return True, f"nodo {n['id']} sul cammino critico ({cfg['campo_urgenza']} high o {cfg['campo_ordine']})"
        return False, "nodo " + ", ".join(n["id"] for n in nodi) + " fuori dal cammino critico"

    azioni, saltati = [], []
    margine = timedelta(seconds=float(cfg["margine_reset_s"]))
    sopra = gradino is not None and gradino["gradino"] != "0"
    g_reset = _ora(gradino["reset"]) if sopra and gradino["reset"] else None
    ripartenza = _iso(g_reset + margine) if g_reset else None
    aperte = {suffisso_sessione(p.get("session_id")): p for p in (prs or [])
              if str(p.get("state") or "").strip().lower() in ("draft", "open") and suffisso_sessione(p.get("session_id"))}
    da_limite: set = set()
    for t in a_thread:
        nodi = per_thread.get(slug(t["title"]), [])
        if t["resolved"]:
            saltati.append({"thread": t["title"], "motivo": "già risolto"})
        elif t["state"] in cfg["stati_risolvibili"]:
            pr_aperta = aperte.get(suffisso_sessione(t.get("session_id")))
            visibili = {suffisso_sessione(p.get("session_id")) for p in (prs or [])}
            if prs is not None and troncato and pr_aperta is None and suffisso_sessione(t.get("session_id")) not in visibili:
                azioni.append(_azione("manca", t, "list_prs è troncato: la PR del thread potrebbe essere aperta",
                                      [], mancano=[MANCA_PR_NON_VISIBILE]))
            elif pr_aperta is not None:
                saltati.append({"thread": t["title"], "motivo": f"PR #{pr_aperta.get('number')} ancora aperta: "
                                "non si chiude il thread (vedi `via`)"})
            else:
                azioni.append(azione_risolvi(t, nodi, ms, coda, con_piano, cfg))
        elif t["state"] == "blocked":
            saltati.append({"thread": t["title"], "motivo": "bloccato, serve una persona"})
        elif t["state"] in ("failed", "stopped"):
            sess, ambigue = abbina_sessione(t, sessioni)
            if ambigue:
                azioni.append(_azione("manca", t, "più sessioni con lo stesso titolo", [],
                                      mancano=["abbinamento ambiguo: il titolo coincide con le sessioni "
                                               + ", ".join(str(s["id"]) for s in ambigue)
                                               + " (serve session_id nel thread)"]))
                continue
            info = limite_d_uso(t, sess, ora, cfg)
            reset, fonti = info["reset"], info["fonti"]
            if info["limite"]:
                da_limite.add(id(t))
            if not info["limite"]:
                saltati.append({"thread": t["title"], "motivo": f"{t['state']} senza un limite d'uso riconoscibile"})
            elif info["problemi"]:
                azioni.append(_azione("manca", t, "fermo per un limite d'uso, ma l'ora di reset non è affidabile",
                                      fonti, mancano=info["problemi"]))
            elif reset is None:
                azioni.append(_azione("manca", t, "fermo per un limite d'uso, ma non so quando si azzera", fonti,
                                      mancano=["l'ora di reset (resetsAt o «resets ...» nel dettaglio)"]))
            else:
                pronto = reset + margine
                if sopra:
                    perche = (f"gradino {gradino['gradino']}: settimana {gradino['seven_day']:.2f}, "
                              f"cinque ore {gradino['five_hour']:.2f}")
                    if pronto <= ora:
                        azioni.append(_azione("attendi", t, f"il suo limite si è azzerato il {_iso(reset)}, ma {perche}: "
                                              "non riparte finché la finestra sopra soglia non si azzera", fonti,
                                              quando=ripartenza))
                    elif g_reset is None:
                        azioni.append(_azione("manca", t, f"{perche}: la ripresa non si può programmare", fonti,
                                              mancano=["il reset della finestra sopra soglia (manca nel registro)"]))
                    else:
                        azioni.append(_azione("programma", t, f"il limite d'uso si azzera il {_iso(reset)}; {perche}: "
                                              "riparte col più tardo dei due reset", fonti,
                                              quando=_iso(max(pronto, g_reset + margine)),
                                              messaggio=cfg["messaggio_ripresa"]))
                elif pronto <= ora:
                    azioni.append(_azione("riprendi", t, f"il limite d'uso si è azzerato il {_iso(reset)}", fonti,
                                          messaggio=cfg["messaggio_ripresa"]))
                else:
                    azioni.append(_azione("programma", t, f"il limite d'uso si azzera il {_iso(reset)}", fonti,
                                          quando=_iso(pronto), messaggio=cfg["messaggio_ripresa"]))
        elif t["state"] == "working" and gradino and gradino["gradino"] in ("b", "c"):
            u, perche = urgente(t, nodi)
            if u:
                saltati.append({"thread": t["title"], "motivo": f"urgente ({perche}): non si ferma"})
                continue
            g = gradino["gradino"]
            prova = [f"lettura del {gradino['osservata']}"]
            if g_reset is None:
                azioni.append(_azione("manca", t, f"gradino {g}, ma il reset della finestra sopra soglia non è nel registro: "
                                      "non so fino a quando fermarlo", prova,
                                      mancano=["il reset della finestra sopra soglia (manca nel registro)"]))
            elif g == "b":
                azioni.append(_azione("pausa", t, f"gradino b: finestre a settimana {gradino['seven_day']:.2f}, "
                                      f"cinque ore {gradino['five_hour']:.2f}; non urgente ({perche})",
                                      prova, quando=ripartenza))
            else:
                azioni.append(_azione("emergenza", t, f"gradino c: cinque ore a {gradino['five_hour']:.2f}; "
                                      f"non urgente ({perche})", prova, quando=ripartenza))
    if prs is not None:
        via, saltati_via = azioni_via(a_thread, prs, piano, con_piano, da_limite, gradino, troncato, cfg, ora)
        azioni.extend(via)
        saltati.extend(saltati_via)
    return azioni, saltati


# ---------------------------------------------------------------- uscita

def stampa(esito: dict) -> None:
    g = esito["gradino"]
    print(f"Sveglia delle {esito['ora']}: gradino " + (f"{g['gradino']} (settimana {g['seven_day']:.2f}, "
          f"cinque ore {g['five_hour']:.2f}, lettura del {g['osservata']})" if g else "non valutabile"))
    for av in esito["avvisi"]:
        print(f"Avviso: {av}")
    print(("Avvio consentito: " if esito["avvio"] else "NESSUN AVVIO: ") + esito["avvio_motivo"])
    if not esito["azioni"]:
        print("Nessuna azione.")
    for az in esito["azioni"]:
        if az["tipo"] == "via":
            coda_txt = "  <- prima in coda (il merge è uno alla volta)" if az["posizione"] == 1 else ""
            print(f"{'via':<10} dai il via / riavvia ({az['gesto']}): {az['thread']}  [PR #{az['pr']}, CI {az['ci']}, "
                  f"posizione {az['posizione']}]{coda_txt}")
            print(f"  motivo: {az['motivo']}")
            print(f"  prove: " + "; ".join(az["prove"]))
            if az.get("url"):
                print(f"  url: {az['url']}")
            if az.get("thread_id"):
                print(f"  thread_id: {az['thread_id']}")
            print(f"  messaggio: {az['messaggio']}" if az["messaggio"] else "  messaggio: nessuno")
            continue
        t = az["thread"]
        print(f"{az['tipo']:<10} {t['title']}  [{t['id']}, {t['state']}]")
        print(f"  motivo: {az['motivo']}")
        if az.get("mancano"):
            print("  mancano: " + "; ".join(az["mancano"]))
        if az["prove"]:
            print("  prove: " + "; ".join(az["prove"]))
        if az.get("quando"):
            print(f"  quando (UTC, per send_later): {az['quando']}")
        if az.get("pr"):
            print(f"  PR #{az['pr']}: {az.get('url')}")
        if az.get("messaggio"):
            print(f"  messaggio: {az['messaggio']}")
    if esito["saltati"]:
        print(f"Lasciati stare ({len(esito['saltati'])}): " + "; ".join(f"{s['thread']} ({s['motivo']})" for s in esito["saltati"]))


def _chiavi(gruppi: list[str]) -> set[str]:
    """Id o titoli separati da virgole -> la forma slug (la stessa per titoli, id di thread e id di nodo)."""
    return {slug(x) for gruppo in gruppi for x in gruppo.split(",") if x.strip()}


def esegui(a) -> int:
    ora, cfg = _ora(a.ora), carica_config(a.config)
    thread = leggi_thread(_leggi(a.threads, "elenco dei thread"))
    sessioni = leggi_sessioni([_leggi(f, "istantanea") for f in a.sessioni]) if a.sessioni else []
    piano = leggi_piano(_leggi(a.piano, "piano"), cfg) if a.piano else []
    ms = leggi_ms(_leggi(a.memoria_storica, "memoria storica"), cfg) if a.memoria_storica else []
    coda = file_di_coda(a.coda)
    prs, troncato = leggi_prs(_leggi(a.prs, "elenco delle PR")) if a.prs else (None, False)
    registro = a.registro or (Path(cfg["registro"]) if cfg.get("registro") else None)
    gradino, avviso = gradino_dal_registro(registro, ora, cfg)
    avvio, avvio_motivo = avvio_dal_gradino(gradino, avviso)
    azioni, saltati = calcola(thread, sessioni, piano, ms, coda, gradino, _chiavi(a.urgenti), _chiavi(a.non_urgenti),
                              cfg, ora, a.piano is not None, prs, troncato)
    avvisi = [avviso] if avviso else []
    if troncato:
        avvisi.append("list_prs è troncato: ci sono PR non viste, e per quelle nessun «via» è possibile")
    esito = {"ora": _iso(ora), "gradino": gradino, "avvio": avvio, "avvio_motivo": avvio_motivo,
             "avvisi": avvisi, "azioni": azioni, "saltati": saltati}
    if a.json:
        print(json.dumps(esito, indent=2, ensure_ascii=False, default=str))
    else:
        stampa(esito)
    return 1 if azioni else 0


# ---------------------------------------------------------------- copia autonoma

def _corpo(dati: bytes) -> bytes:
    prima, _, resto = dati.partition(b"\n")
    return resto if prima.decode("utf-8", "replace").startswith(INTESTAZIONE) else dati


def cmd_installa(cartella: Path) -> int:
    corpo = _corpo(QUI.read_bytes())
    h = hashlib.sha256(corpo).hexdigest()
    cartella.mkdir(parents=True, exist_ok=True)
    dest = cartella / NOME
    dest.write_bytes((INTESTAZIONE + h + "\n").encode("utf-8") + corpo)
    dest.chmod(0o755)
    print(f"copia in {dest} (sha256 {h})")
    return 0


def _e_copia(percorso: Path) -> bool:
    return percorso.read_bytes().partition(b"\n")[0].decode("utf-8", "replace").startswith(INTESTAZIONE)


def cmd_check_copia(copia: Path) -> int:
    if not copia.is_file():
        raise ErroreInput(f"copia non trovata: {copia}")
    dati = copia.read_bytes()
    prima = dati.partition(b"\n")[0].decode("utf-8", "replace")
    if not prima.startswith(INTESTAZIONE):
        print(f"{copia}: manca la riga «{INTESTAZIONE.strip()}» in testa")
        return 1
    dichiarato = prima[len(INTESTAZIONE):].strip()
    reale = hashlib.sha256(_corpo(dati)).hexdigest()
    if dichiarato != reale:
        print(f"{copia}: modificata a mano (intestazione {dichiarato[:12]}, contenuto {reale[:12]})")
        return 1
    sorgente = QUI if not _e_copia(QUI) else QUI.parent.parent / "scripts" / NOME
    if not sorgente.is_file() or _e_copia(sorgente):
        print(f"{copia}: integra (sha256 {dichiarato[:12]}) ma non verificabile contro il sorgente: "
              f"questo script è una copia e accanto non c'è scripts/{NOME}; rilancia dal repo")
        return 2
    atteso = hashlib.sha256(_corpo(sorgente.read_bytes())).hexdigest()
    if atteso != dichiarato:
        print(f"{copia}: vecchia, il sorgente è {atteso[:12]} e la copia {dichiarato[:12]}: rifare con --installa")
        return 1
    print(f"{copia}: corrisponde al sorgente (sha256 {dichiarato[:12]})")
    return 0


EPILOGO = """\
La sequenza del coordinatore:
  list_threads -> get_session (per ogni thread) -> `contatore_token.py sonda` (o `finestre FILE` su una
  trace già fatta) -> `contatore_token.py gradino` -> sveglia_coordinatore.py -> esecuzione delle azioni.
  Questo script non chiama nessuno strumento: stampa le azioni, le esegue chi lo lancia.

Azioni e strumento che le esegue:
  risolvi    -> set_thread_resolved (il thread è finito e le prove ci sono)
  riprendi   -> message_thread col messaggio indicato (il limite d'uso è passato, il gradino non frena)
  programma  -> send_later all'ora `quando` (UTC) col messaggio indicato
  attendi    -> nessuno: il limite del thread è passato ma il gradino è a/b/c; rilanciare la sveglia
  pausa      -> message_thread «pausa» e send_later al reset (`quando`): gradino b, thread non urgenti
  emergenza  -> interrupt_session: gradino c (cinque ore da 0,90), thread non urgenti
  manca      -> nessuno: non c'è la prova o il dato; l'elenco `mancano` dice quale. Mai un gesto al buio.
  via        -> (solo con --prs; list_prs con limit 100) gesto «merge»: il merge lo fa il coordinatore col suo
                strumento, nell'ordine di `posizione`, uno alla volta (la prima è «prima in coda»), col
                `messaggio` al thread se c'è; gesto «riavvia»: message_thread col `messaggio` (consuma se il
                gradino non è 0).
Un thread blocked è in `saltati` («serve una persona»). Un thread senza nodo nel piano è urgente
(non si ferma): `--non-urgenti` lo dichiara fermabile, `--urgenti` vince su `--non-urgenti`.

Regole del via (solo con --prs; usare list_prs con limit 100, un elenco troncato lascia PR non viste):
  - una PR è del piano se il titolo ha un id di nodo (con --piano: che esiste nel piano); le altre si
    saltano, salvo che siano abbinate a un thread (suffisso del session_id: «session_X» = «cse_X»);
  - la CI deve essere SUCCESS per il gesto «merge»; con CI non verde si «riavvia» solo se il thread non è
    attivo da più di 20 minuti (`attesa_via_min`); un thread working fermo: controlla che non stia
    eseguendo un comando lungo;
  - un thread blocked non ha mai `via`: con PR verde è `manca`; un thread fermo per limite d'uso segue
    riprendi/programma/attendi;
  - list_prs troncato (avviso): un thread finito senza PR visibile è `manca`, non `risolvi`;
  - il merge è uno alla volta, nell'ordine di `posizione`; un «riavvia» consuma se il gradino non è 0.

Avvio di thread nuovi: l'esito ha `avvio` true/false e `avvio_motivo`; il testo stampa «NESSUN AVVIO: ...»
quando è false. Si avvia solo a gradino 0; col gradino non valutabile (registro assente, vecchio, osservato
nel futuro) non si avvia: fallisce chiuso. Il codice d'uscita non lo dice: leggere `avvio`.

Codici d'uscita: 0 nessuna azione, 1 almeno un'azione (attendi e manca comprese), 2 input illeggibile
(con --check-copia: 2 = copia non verificabile contro il sorgente).

File letti: --threads (list_threads), --prs (list_prs), --sessioni (get_session), --piano, --memoria-storica, --coda,
--registro (scritto da contatore_token.py; se manca, «registro» di --config), --config (di questo repo:
plans/contesto/consumi.json, lo stesso di contatore_token.py). Nessun file è letto da solo.
I nomi del piano (R-nnn, Thread, Visto, Urgenza, Ordine, MS-) sono quelli di questo repo: si cambiano in --config.
"""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], epilog=EPILOGO,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--installa", type=Path, metavar="DIR")
    ap.add_argument("--check-copia", type=Path, metavar="FILE")
    ap.add_argument("--threads", type=Path, help="l'elenco dei thread (JSON)")
    ap.add_argument("--sessioni", type=Path, nargs="*", default=[], help="istantanee di sessione")
    ap.add_argument("--prs", type=Path, help="le PR (list_prs): per il caso «dai il via / riavvia»")
    ap.add_argument("--piano", type=Path)
    ap.add_argument("--memoria-storica", type=Path)
    ap.add_argument("--coda", type=Path)
    ap.add_argument("--registro", type=Path, help="registro delle finestre (contatore_token.py)")
    ap.add_argument("--urgenti", action="append", default=[], metavar="ID_O_TITOLO,...",
                    help="thread (titolo, id) o nodi che non si fermano mai")
    ap.add_argument("--non-urgenti", action="append", default=[], metavar="ID_O_TITOLO,...",
                    help="thread (titolo, id) o nodi che si possono fermare, anche senza nodo nel piano")
    ap.add_argument("--config", type=Path)
    ap.add_argument("--ora", help="istante ISO (default: adesso, UTC), per i test")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.installa:
            return cmd_installa(a.installa)
        if a.check_copia:
            return cmd_check_copia(a.check_copia)
        if not a.threads:
            ap.print_help()
            return 2
        return esegui(a)
    except ErroreInput as e:
        print(f"errore: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
