#!/usr/bin/env python3
"""Il contatore dei token e del costo: dice al coordinatore quanti thread avviare insieme.

Lo strumento MCP `get_session` dà, per ogni sessione dell'account, il consumo
CUMULATIVO (token in ingresso, in uscita, cache letta e scritta, costo in
dollari) e, sulla sola sessione che chiama, lo stato della finestra di 5 ore.
Questo script tiene un registro di istantanee di quei JSON, ne ricava la spesa
della settimana corrente (il reset settimanale è mercoledì 07:00 UTC) e decide
se si possono avviare da 2 a 4 thread insieme.

⚠️ È un'EURISTICA. Il costo è il prezzo equivalente dell'API, non la quota del
piano: la quota residua non si legge da nessun campo. Il budget è una stima
(INFERRED) da ricalibrare con `calibra` al primo limite settimanale registrato.

Uso:
  python3 scripts/contatore_token.py registra FILE... [--registro R] [--ora ISO]
  python3 scripts/contatore_token.py stato [--registro R] [--ora ISO] [--json]
  python3 scripts/contatore_token.py verdetto N [--registro R] [--ora ISO] [--json]
  python3 scripts/contatore_token.py calibra [--registro R] [--scrivi]
  python3 scripts/contatore_token.py finestre FILE... [--registro R] [--ora ISO]
  python3 scripts/contatore_token.py sonda [--registro R] [--comando CMD] [--timeout S]
  python3 scripts/contatore_token.py gradino [--registro R] [--ora ISO] [--json]
  python3 scripts/contatore_token.py --installa DIR      # copia per il coordinatore
  python3 scripts/contatore_token.py --check-copia FILE  # esce 1 se la copia è vecchia

FILE è l'uscita di `get_session` salvata (`-` per stdin): JSON puro, avvolto in
testo (blocco `<other-session ...>`), lista o JSONL. Il registro è un JSONL, di
default /mnt/project-files/consumi/registro.jsonl. La configurazione sta in
plans/contesto/consumi.json (o accanto allo script, o con --config); se manca
valgono i valori incorporati.

Le due finestre del piano (R-152). Lo stream-json di `claude -p` porta un
`rate_limit_event` con `unifiedWindows.five_hour` e `.seven_day`, ciascuna con
`utilization` (0-1): è l'unica misura vera dell'uso del piano. `finestre FILE`
ne registra l'ultimo evento; `sonda` lo ottiene lanciando una chiamata minima
a `claude -p` e lo registra. Con una lettura più giovane di
`finestre_eta_max_min` `verdetto` decide su quella (soglie: settimana 0,70,
cinque ore 0,75, di Jfs); senza, ricade sull'euristica sul costo e lo dice.
`gradino` dice la pausa: 0 sotto soglia, a sopra soglia (nessun avvio), b a
soglia+0,05 (pausa ai thread non urgenti fino al reset), c cinque ore ≥ 0,90
(freno d'emergenza). I costi per thread (0,03 della settimana, 0,15 delle
cinque ore) sono INFERRED da un solo banco a 4 corsie.

Codici d'uscita: `verdetto` 0 avvia, 3 attendi, 2 errore di input;
`gradino` 0 sotto soglia, 3 a, 4 b, 5 c, 2 senza lettura valida;
`sonda` 2 se `claude` manca o fallisce senza lettura;
`calibra` 3 se il registro non ha segnali di limite; `--check-copia` 1 se la
copia non corrisponde al sorgente. Per tutti 2 = input illeggibile.
Canale: unstable (ADR-0099). Solo stdlib.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import shlex
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

QUI = Path(__file__).resolve()
ROOT = QUI.parent.parent
NOME = "contatore_token.py"
REGISTRO = Path("/mnt/project-files/consumi/registro.jsonl")
CONFIG_REPO = ROOT / "plans" / "contesto" / "consumi.json"
CONFIG_ACCANTO = QUI.parent / "consumi.json"
INTESTAZIONE = "# copia di scripts/contatore_token.py, sha256 "
EURISTICA = ("Euristica sul costo equivalente API, non una lettura della quota "
             "del piano: il budget è una stima (INFERRED).")
CAMPI_USAGE = ("input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens", "cost_usd")
WEDNESDAY = 2

DEFAULT = {
    "budget_settimanale_usd": 300,
    "budget_fonte": "INFERRED: stima, da ricalibrare con `calibra` al primo limite registrato",
    "soglia": 0.70,
    "soglia_fonte": "Jfs 3/12 10:58: la settimana sotto il 70% e la finestra di 5 ore sotto il 75% (questa con R-152); il resto della quota ad altri progetti",
    "max_thread": 4,
    "costo_medio_thread_usd": 31.6,
    "reset_settimanale": "mercoledì 07:00 UTC",
    "rate_limit_max_eta_minuti": 30,
    "soglia_settimana": 0.70,
    "soglia_settimana_fonte": "Jfs 3/12 10:58: la settimana (seven_day) sotto il 70%",
    "soglia_cinque_ore": 0.75,
    "soglia_cinque_ore_fonte": "Jfs 3/12 10:58: la finestra di 5 ore (five_hour) sotto il 75%",
    "gradino_b_margine": 0.05,
    "gradino_b_margine_fonte": "INFERRED: il gradino b scatta a soglia + 0,05 su una delle due finestre (R-152, da confermare con Jfs)",
    "gradino_c_cinque_ore": 0.90,
    "gradino_c_cinque_ore_fonte": "INFERRED: freno d'emergenza con la finestra di 5 ore al 90% (R-152, da confermare con Jfs)",
    "finestre_eta_max_min": 30,
    "finestre_eta_max_fonte": "come rate_limit_max_eta_minuti: una lettura più vecchia di 30 minuti non comanda",
    "costo_thread_settimana": 0.03,
    "costo_thread_settimana_fonte": "INFERRED: un banco a 4 corsie ha preso 0,09 della settimana, cioè 0,0225 a thread (0,09/4), arrotondato per eccesso a 0,03 (un solo banco)",
    "costo_thread_cinque_ore": 0.20,
    "costo_thread_cinque_ore_fonte": "INFERRED: la misura di un solo banco a 4 corsie: 0,81 della finestra di 5 ore, cioè 0,20 a thread (0,81/4 = 0,2025); il brief iniziale diceva 0,15, sotto la misura, e la lettura a freddo l'ha alzato: da ricalibrare con più letture",
    "margine_reset_s": 60,
    "margine_reset_s_fonte": "INFERRED: un minuto dopo l'ora di reset dichiarata, perché il testo del reset ha la granularità dell'ora e l'orologio del thread può essere indietro; nessuna misura",
    "sonda_comando": ["claude", "-p", "--model", "haiku", "--output-format", "stream-json",
                      "--verbose", "--max-turns", "1", "Rispondi solo: ok"],
    "sonda_comando_fonte": "INFERRED: la chiamata più piccola che fa emettere il rate_limit_event (modello piccolo, un solo turno); provata solo sulla trace di un lancio, non su una sonda reale",
    "sonda_timeout_s": 120,
    "sonda_timeout_s_fonte": "INFERRED: due minuti, larghi per una chiamata da un turno; nessuna misura dei tempi reali",
    "registro": "/mnt/project-files/consumi/registro.jsonl",
    "registro_fonte": "il registro dei consumi del coordinatore (ADR-0163); lo legge anche sveglia_coordinatore.py quando manca --registro. INFERRED: il percorso è quello del progetto, altrove si cambia qui",
}


class ErroreInput(ValueError):
    """Input illeggibile o incompleto (codice d'uscita 2)."""


# ---------------------------------------------------------------- tempo

def _ora(testo: str | None) -> datetime:
    if not testo:
        return datetime.now(timezone.utc)
    try:
        d = datetime.fromisoformat(testo.strip().replace("Z", "+00:00"))
    except ValueError as e:
        raise ErroreInput(f"ora illeggibile: {testo!r} ({e})") from e
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def _iso(d: datetime) -> str:
    return d.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def ultimo_reset(ora: datetime) -> datetime:
    """Il mercoledì 07:00 UTC più recente non dopo `ora`."""
    ora = ora.astimezone(timezone.utc)
    c = ora.replace(hour=7, minute=0, second=0, microsecond=0)
    c -= timedelta(days=(c.weekday() - WEDNESDAY) % 7)
    if c > ora:
        c -= timedelta(days=7)
    return c


MESI = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


def _reset_da_testo(testo: str, ora: datetime) -> datetime | None:
    """«resets Dec 2, 7am (UTC)» -> datetime, o None se non si capisce."""
    m = re.search(r"resets\s+([A-Za-z]{3})[a-z]*\s+(\d{1,2}),?\s+(\d{1,2})(?::(\d\d))?\s*(am|pm)", testo, re.I)
    if not m or m.group(1).lower() not in MESI:
        return None
    h = int(m.group(3)) % 12 + (12 if m.group(5).lower() == "pm" else 0)
    try:
        d = datetime(ora.year, MESI[m.group(1).lower()], int(m.group(2)), h,
                     int(m.group(4) or 0), tzinfo=timezone.utc)
    except ValueError:
        return None
    if d < ora - timedelta(days=180):
        d = d.replace(year=d.year + 1)
    return d


# ---------------------------------------------------------------- parser

def _estrai(testo: str) -> list:
    """Valori JSON dal testo: puro, JSONL, o il primo oggetto bilanciato in mezzo al testo."""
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
    dec = json.JSONDecoder()
    i = 0
    while True:
        i = min([p for p in (t.find("{", i), t.find("[", i)) if p >= 0], default=-1)
        if i < 0:
            raise ErroreInput("nessun oggetto JSON nel testo")
        try:
            v, _ = dec.raw_decode(t, i)
        except json.JSONDecodeError:
            i += 1
            continue
        if isinstance(v, (dict, list)):
            return [v]
        i += 1


def _appiattisci(v) -> list[dict]:
    if isinstance(v, list):
        return [d for x in v for d in _appiattisci(x)]
    if isinstance(v, dict):
        if "ccr" in v and isinstance(v["ccr"], dict):
            return [v]
        for chiave in ("sessions", "items", "data"):
            if isinstance(v.get(chiave), list):
                return _appiattisci(v[chiave])
        if "id" in v:  # è già il blocco ccr
            return [{"ccr": v}]
    return []


def leggi_sessioni(testo: str) -> list[dict]:
    sessioni = [s for v in _estrai(testo) for s in _appiattisci(v)]
    if not sessioni:
        raise ErroreInput("nessuna sessione riconoscibile (manca `ccr.id`)")
    return sessioni


def riga_registro(sess: dict, ora: datetime) -> dict:
    ccr = sess["ccr"]
    ext = ccr.get("external_metadata") or sess.get("external_metadata") or {}
    usage = ext.get("usage") or {}
    ctx = ext.get("context_usage") or {}
    riga = {
        "ora": _iso(ora),
        "id": ccr.get("id"),
        "titolo": ccr.get("title"),
        "stato": ccr.get("session_status"),
        "creata": ccr.get("created_at"),
        "aggiornata": ccr.get("updated_at"),
        **{c: usage.get(c, 0) or 0 for c in CAMPI_USAGE},
        "contesto_usato": ctx.get("used_tokens"),
        "contesto_max": ctx.get("max_tokens"),
    }
    rl = ext.get("rate_limit_info")
    if isinstance(rl, dict):
        riga["rate_limit"] = rl
    dettaglio = ((ccr.get("post_turn_summary") or {}).get("status_detail")) or ""
    if re.search(r"weekly limit", dettaglio, re.I):
        riga["limite_settimanale"] = True
        riga["limite_dettaglio"] = dettaglio
        r = _reset_da_testo(dettaglio, ora)
        if r:
            riga["limite_reset"] = _iso(r)
    return riga


# ---------------------------------------------------------------- registro

def leggi_registro(percorso: Path) -> list[dict]:
    if not percorso.is_file():
        return []
    righe = []
    for n, r in enumerate(percorso.read_text(encoding="utf-8").splitlines(), 1):
        if not r.strip():
            continue
        try:
            d = json.loads(r)
            d["_t"] = _ora(d["ora"])
        except (json.JSONDecodeError, KeyError, ErroreInput) as e:
            raise ErroreInput(f"{percorso}:{n}: riga del registro illeggibile ({e})") from e
        righe.append(d)
    return sorted(righe, key=lambda d: d["_t"])


def _sessioni(righe: list[dict]) -> list[dict]:
    """Le righe del registro che sono istantanee di sessione (non le letture `finestre`)."""
    return [r for r in righe if r.get("tipo") != "finestre"]


# ---------------------------------------------------------------- finestre (R-152)

def _cerca_finestre(v, trovati: list[dict], scritto: str | None = None) -> None:
    """Raccoglie in `trovati` ogni dict `rate_limit_info` con `unifiedWindows` dentro `v`."""
    if isinstance(v, dict):
        scritto = v.get("written_at") if isinstance(v.get("written_at"), str) else scritto
        rl = v.get("rate_limit_info")
        if isinstance(rl, dict) and isinstance(rl.get("unifiedWindows"), dict):
            trovati.append({"rl": rl, "scritto": scritto})
        elif isinstance(v.get("unifiedWindows"), dict):
            trovati.append({"rl": v, "scritto": scritto})
        for x in v.values():
            if isinstance(x, (dict, list)):
                _cerca_finestre(x, trovati, scritto)
    elif isinstance(v, list):
        for x in v:
            _cerca_finestre(x, trovati, scritto)


def leggi_finestre(testo: str) -> dict | None:
    """L'ultima lettura delle due finestre nel testo (stream-json, JSONL, JSON puro o testo con JSON dentro).

    Ritorna {five_hour, five_hour_reset, seven_day, seven_day_reset, osservata, stati} o None."""
    trovati: list[dict] = []
    dec = json.JSONDecoder()
    for riga in testo.splitlines():
        if "unifiedWindows" not in riga:
            continue
        try:
            _cerca_finestre(json.loads(riga), trovati)
            continue
        except json.JSONDecodeError:
            pass
        i = riga.find("{")
        while i >= 0:  # testo con JSON in mezzo: il primo oggetto bilanciato di ogni punto di partenza
            try:
                v, fine = dec.raw_decode(riga, i)
                _cerca_finestre(v, trovati)
                i = riga.find("{", fine)
            except json.JSONDecodeError:
                i = riga.find("{", i + 1)
    if not trovati:  # JSON puro su più righe
        try:
            _cerca_finestre(json.loads(testo), trovati)
        except json.JSONDecodeError:
            pass
    letture = []
    for t in trovati:
        w = t["rl"]["unifiedWindows"]
        f, sd = w.get("five_hour"), w.get("seven_day")
        if not (isinstance(f, dict) and isinstance(sd, dict)):
            continue
        if not all(isinstance(x.get("utilization"), (int, float)) for x in (f, sd)):
            continue

        def reset(x):
            r = x.get("resetsAt")
            return _iso(datetime.fromtimestamp(r, timezone.utc)) if isinstance(r, (int, float)) else None

        letture.append({"five_hour": float(f["utilization"]), "five_hour_reset": reset(f),
                        "seven_day": float(sd["utilization"]), "seven_day_reset": reset(sd),
                        "osservata": t["scritto"], "stati": {"five_hour": f.get("status"), "seven_day": sd.get("status")}})
    if not letture:
        return None
    # l'ultima per orario scritto (se c'è), a parità l'ultima nel file
    return sorted(enumerate(letture), key=lambda iv: (iv[1]["osservata"] or "", iv[0]))[-1][1]


def riga_finestre(lettura: dict, ora: datetime, fonte: str) -> dict:
    riga = {"ora": _iso(ora), "tipo": "finestre",
            "five_hour": lettura["five_hour"], "five_hour_reset": lettura["five_hour_reset"],
            "seven_day": lettura["seven_day"], "seven_day_reset": lettura["seven_day_reset"],
            "fonte": fonte, "stati": lettura["stati"]}
    if lettura["osservata"]:
        riga["osservata"] = lettura["osservata"]
    return riga


def registra_finestre(files: list[Path], registro: Path, ora: datetime) -> list[dict]:
    """Legge `files`, aggiunge al registro una riga per file. Tutto o niente."""
    righe = []
    for f in files:
        if not f.is_file():
            raise ErroreInput(f"file non trovato: {f}")
        lettura = leggi_finestre(f.read_text(encoding="utf-8", errors="replace"))
        if lettura is None:
            raise ErroreInput(f"{f}: nessun rate_limit_event con unifiedWindows (five_hour e seven_day con utilization)")
        righe.append(riga_finestre(lettura, ora, f.name))
    registro.parent.mkdir(parents=True, exist_ok=True)
    with registro.open("a", encoding="utf-8") as fh:
        for r in righe:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    return righe


def lettura_valida(righe: list[dict], ora: datetime, cfg: dict) -> tuple[dict | None, str | None]:
    """L'ultima lettura `finestre` e, se non può comandare, il perché. (None, perché) se assente."""
    cand = [r for r in righe if r.get("tipo") == "finestre" and r["_t"] <= ora]
    if not cand:
        return None, "nessuna lettura delle finestre nel registro"

    def quando(r):
        return _ora(r["osservata"]) if r.get("osservata") else r["_t"]

    r = max(cand, key=quando)
    eta = round((ora - quando(r)).total_seconds() / 60, 1)
    lettura = {"five_hour": r["five_hour"], "five_hour_reset": r.get("five_hour_reset"),
               "seven_day": r["seven_day"], "seven_day_reset": r.get("seven_day_reset"),
               "stati": r.get("stati") or {}, "osservata": _iso(quando(r)), "eta_minuti": eta,
               "fonte": r.get("fonte")}
    massimo = float(cfg["finestre_eta_max_min"])
    if eta < -1:  # più di un minuto avanti all'orologio: non è una lettura che si possa dire «recente»
        return lettura, f"la lettura delle finestre è osservata nel futuro ({lettura['osservata']}, {-eta:.0f} minuti oltre l'ora)"
    if eta > massimo:
        return lettura, f"la lettura delle finestre ha {eta:.0f} minuti, oltre {massimo:.0f}"
    for nome in ("five_hour", "seven_day"):
        if lettura[f"{nome}_reset"] and _ora(lettura[f"{nome}_reset"]) <= ora:
            return lettura, f"la finestra {nome} si è già azzerata dopo la lettura"
    return lettura, None


def sul_gradino(lettura: dict, cfg: dict) -> dict:
    """Il gradino di pausa da una lettura valida: 0, a, b, c (soglie in config)."""
    eps = 1e-9
    sw, sf = float(cfg["soglia_settimana"]), float(cfg["soglia_cinque_ore"])
    m, c5 = float(cfg["gradino_b_margine"]), float(cfg["gradino_c_cinque_ore"])
    w, f = lettura["seven_day"], lettura["five_hour"]
    sopra = {"seven_day": w >= sw - eps, "five_hour": f >= sf - eps}
    sopra_b = {"seven_day": w >= sw + m - eps, "five_hour": f >= sf + m - eps}
    if f >= c5 - eps:
        g, reset_di = "c", ["five_hour"]
    elif any(sopra_b.values()):
        g, reset_di = "b", [k for k, v in sopra_b.items() if v]
    elif any(sopra.values()):
        g, reset_di = "a", [k for k, v in sopra.items() if v]
    else:
        g, reset_di = "0", []
    resets = [lettura[f"{k}_reset"] for k in reset_di if lettura.get(f"{k}_reset")]
    reset = max(resets) if resets else None
    codice = {"0": 0, "a": 3, "b": 4, "c": 5}[g]
    nomi = {"seven_day": "la settimana", "five_hour": "la finestra di 5 ore"}
    quali = ", ".join(f"{nomi[k]} a {lettura[k]:.2f}" for k in reset_di)
    frasi = {"0": f"settimana {w:.2f} (soglia {sw:.2f}), cinque ore {f:.2f} (soglia {sf:.2f}): sotto soglia",
             "a": f"sopra soglia: {quali} (soglie {sw:.2f} e {sf:.2f}): nessun nuovo avvio",
             "b": f"{quali}, a soglia + {m:.2f}: pausa ai thread non urgenti fino al reset",
             "c": f"finestra di 5 ore a {f:.2f}, da {c5:.2f}: freno d'emergenza, interrompere i non urgenti"}
    return {"gradino": g, "codice": codice, "reset": reset, "motivo": frasi[g],
            "seven_day": w, "five_hour": f}


def cmd_registra(a) -> int:
    ora = _ora(a.ora)
    righe = []
    for f in a.file:
        testo = sys.stdin.read() if f == "-" else Path(f).read_text(encoding="utf-8")
        righe += [riga_registro(s, ora) for s in leggi_sessioni(testo)]
    righe = [r for r in righe if r["id"]]
    if not righe:
        raise ErroreInput("nessuna sessione con id da registrare")
    a.registro.parent.mkdir(parents=True, exist_ok=True)
    with a.registro.open("a", encoding="utf-8") as fh:
        for r in righe:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"registrate {len(righe)} sessioni in {a.registro}")
    return 0


# ---------------------------------------------------------------- calcolo

def spesa_settimana(righe: list[dict], ora: datetime) -> dict:
    """Spesa dall'ultimo reset a `ora`, per sessione, con i token per tipo."""
    inizio = ultimo_reset(ora)
    per_id: dict[str, list[dict]] = {}
    for r in _sessioni(righe):
        if r["_t"] <= ora:
            per_id.setdefault(r["id"], []).append(r)
    sessioni, tot = [], dict.fromkeys(CAMPI_USAGE, 0)
    for sid, snap in per_id.items():
        dopo = [s for s in snap if s["_t"] >= inizio]
        if not dopo:
            continue
        ultima = dopo[-1]
        prima = [s for s in snap if s["_t"] < inizio]
        sovrastima = False
        if prima:
            base = prima[-1]
        else:
            base = dict.fromkeys(CAMPI_USAGE, 0)
            creata = None
            for s in snap:
                if s.get("creata"):
                    try:
                        creata = _ora(s["creata"])
                    except ErroreInput:
                        pass
                    break
            if creata is None or creata < inizio:
                sovrastima = True
        diff = {c: max((ultima.get(c) or 0) - (base.get(c) or 0), 0) for c in CAMPI_USAGE}
        sessioni.append({"id": sid, "titolo": ultima.get("titolo"), "sovrastima": sovrastima, **diff})
        for c in CAMPI_USAGE:
            tot[c] += diff[c]
    sessioni.sort(key=lambda s: -s["cost_usd"])
    return {"inizio_settimana": _iso(inizio), "sessioni": sessioni, "totale": tot,
            "sovrastimate": sum(1 for s in sessioni if s["sovrastima"])}


def limite_settimanale(righe: list[dict], ora: datetime) -> dict | None:
    """L'ultima riga con segnale di limite settimanale dopo l'ultimo reset, se non è già scaduto."""
    inizio = ultimo_reset(ora)
    trovate = []
    for r in _sessioni(righe):
        if not r.get("limite_settimanale") or not (inizio <= r["_t"] <= ora):
            continue
        if r.get("limite_reset") and _ora(r["limite_reset"]) <= inizio:
            continue  # il limite che la sessione segnala è quello della settimana scorsa
        trovate.append(r)
    return trovate[-1] if trovate else None


def finestra(righe: list[dict], ora: datetime) -> dict | None:
    cand = [r for r in _sessioni(righe) if r.get("rate_limit") and r["_t"] <= ora]
    if not cand:
        return None
    r = cand[-1]
    rl = r["rate_limit"]
    reset = None
    if isinstance(rl.get("resetsAt"), (int, float)):
        reset = datetime.fromtimestamp(rl["resetsAt"], timezone.utc)
    return {"status": rl.get("status"), "tipo": rl.get("rateLimitType"),
            "reset": _iso(reset) if reset else None, "usa_overage": rl.get("isUsingOverage"),
            "istantanea": _iso(r["_t"]), "eta_minuti": round((ora - r["_t"]).total_seconds() / 60, 1)}


# ---------------------------------------------------------------- config

def carica_config(esplicita: Path | None) -> dict:
    if esplicita:
        if not esplicita.is_file():
            raise ErroreInput(f"configurazione non trovata: {esplicita}")
        cand = [esplicita]
    else:
        cand = [CONFIG_REPO, CONFIG_ACCANTO]
    cfg = dict(DEFAULT)
    for c in cand:
        if c.is_file():
            try:
                cfg.update({k: v for k, v in json.loads(c.read_text(encoding="utf-8")).items()
                            if not k.startswith("_")})
            except json.JSONDecodeError as e:
                raise ErroreInput(f"{c}: JSON illeggibile ({e})") from e
            break
    return cfg


def percorso_config(esplicita: Path | None) -> Path:
    if esplicita:
        return esplicita
    for c in (CONFIG_REPO, CONFIG_ACCANTO):
        if c.is_file():
            return c
    return CONFIG_REPO if CONFIG_REPO.parent.is_dir() else CONFIG_ACCANTO


# ---------------------------------------------------------------- comandi

def _stato(a) -> tuple[dict, dict, datetime, list[dict]]:
    ora = _ora(a.ora)
    cfg = carica_config(a.config)
    righe = leggi_registro(a.registro)
    sp = spesa_settimana(righe, ora)
    budget = float(cfg["budget_settimanale_usd"])
    sp["budget_usd"] = budget
    sp["percentuale"] = round(100 * sp["totale"]["cost_usd"] / budget, 1) if budget else None
    sp["finestra_5h"] = finestra(righe, ora)
    lim = limite_settimanale(righe, ora)
    sp["limite_settimanale"] = ({"istantanea": _iso(lim["_t"]), "sessione": lim["id"],
                                 "dettaglio": lim.get("limite_dettaglio")} if lim else None)
    sp["avvertenza"] = EURISTICA
    lettura, non_valida = lettura_valida(righe, ora, cfg)
    sp["lettura_finestre"] = lettura
    sp["lettura_finestre_non_valida"] = non_valida  # None se può comandare
    return sp, cfg, ora, righe


def cmd_stato(a) -> int:
    sp, cfg, ora, _ = _stato(a)
    if a.json:
        print(json.dumps(sp, indent=2, ensure_ascii=False))
        return 0
    t = sp["totale"]
    print(f"Settimana dal {sp['inizio_settimana']} (reset {cfg['reset_settimanale']}), a {_iso(ora)}")
    for s in sp["sessioni"]:
        nota = "  [sovrastima: base sconosciuta, conta per intero]" if s["sovrastima"] else ""
        print(f"  {s['cost_usd']:9.2f} $  {s['id']}  {s['titolo'] or ''}{nota}")
    print(f"Totale: {t['cost_usd']:.2f} $ su {sp['budget_usd']:.0f} $ ({sp['percentuale']}%), "
          f"{len(sp['sessioni'])} sessioni, {sp['sovrastimate']} sovrastimate")
    print(f"Token: ingresso {t['input_tokens']:,}, uscita {t['output_tokens']:,}, "
          f"cache letta {t['cache_read_tokens']:,}, cache scritta {t['cache_write_tokens']:,}")
    w = sp["finestra_5h"]
    if w:
        print(f"Finestra 5 ore: {w['status']}, reset {w['reset']}, istantanea di {w['eta_minuti']} min fa")
    else:
        print("Finestra 5 ore: nessuna istantanea (serve `get_session` dalla sessione che registra)")
    if sp["limite_settimanale"]:
        print(f"Limite settimanale segnalato: {sp['limite_settimanale']['dettaglio']}")
    print(sp["avvertenza"])
    return 0


def _fra(reset: str | None) -> str:
    return f"reset {reset}" if reset else "reset sconosciuto"


def decidi_finestre(lettura: dict, cfg: dict, n: int) -> dict:
    """Il verdetto sulla lettura misurata delle due finestre (R-152)."""
    eps = 1e-9
    sw, sf = float(cfg["soglia_settimana"]), float(cfg["soglia_cinque_ore"])
    cw, cf = float(cfg["costo_thread_settimana"]), float(cfg["costo_thread_cinque_ore"])
    w, f = lettura["seven_day"], lettura["five_hour"]
    stati = lettura.get("stati") or {}
    motivi = []
    if w >= sw - eps:
        motivi.append(f"la settimana è a {w:.2f}, soglia {sw:.2f} ({_fra(lettura['seven_day_reset'])})")
    if f >= sf - eps:
        motivi.append(f"la finestra di 5 ore è a {f:.2f}, soglia {sf:.2f} ({_fra(lettura['five_hour_reset'])})")
    for nome, st in (("seven_day", stati.get("seven_day")), ("five_hour", stati.get("five_hour"))):
        if st and st != "allowed":
            motivi.append(f"la finestra {nome} è «{st}»")
    tetti = {"richiesti": n, "max_thread": int(cfg["max_thread"]),
             "settimana": math.floor((sw - w) / cw + eps) if cw > 0 else 0,
             "cinque_ore": math.floor((sf - f) / cf + eps) if cf > 0 else 0}
    k = 0 if motivi else max(0, min(tetti.values()))
    if not motivi and k == 0:
        stretto = "settimana" if tetti["settimana"] <= tetti["cinque_ore"] else "cinque ore"
        motivi.append(f"margine troppo corto per un thread: settimana {w:.2f}/{sw:.2f}, cinque ore {f:.2f}/{sf:.2f} "
                      f"({stretto} per prima; costo per thread {cw} e {cf}, INFERRED)")
    motivo = "; ".join(motivi) if motivi else None
    if k >= 2:
        decisione, riga = "AVVIA", f"AVVIA {k} thread insieme"
    elif k == 1:
        decisione, riga = "AVVIA", "AVVIA 1 thread, uno alla volta"
    else:
        decisione, riga = "ATTENDI", f"ATTENDI: {motivo}"
    return {"decisione": decisione, "k": k, "richiesti": n, "motivo": motivo, "riga": riga,
            "ramo": "finestre", "tetti": tetti, "finestre": lettura,
            "soglia_settimana": sw, "soglia_cinque_ore": sf,
            "costo_thread_settimana": cw, "costo_thread_cinque_ore": cf,
            "costi_fonte": {"settimana": cfg.get("costo_thread_settimana_fonte"),
                            "cinque_ore": cfg.get("costo_thread_cinque_ore_fonte")},
            "soglia_fonte": cfg.get("soglia_settimana_fonte"),
            "avvertenza": ("Lettura misurata delle due finestre del piano (rate_limit_event); "
                           "i costi per thread sono INFERRED da un solo banco.")}


def decidi(sp: dict, cfg: dict, n: int) -> dict:
    """Il verdetto, senza stampare: usato da `verdetto` e dai test.

    Con una lettura valida delle finestre decide su quella; senza, sull'euristica sul costo."""
    lettura = sp.get("lettura_finestre")
    if lettura is not None and sp.get("lettura_finestre_non_valida") is None:
        return decidi_finestre(lettura, cfg, n)
    v = decidi_euristica(sp, cfg, n)
    v["ramo"] = "euristica"
    perche = sp.get("lettura_finestre_non_valida") or "nessuna lettura delle finestre nel registro"
    nota = f"lettura delle finestre assente o vecchia: euristica sul costo ({perche})"
    v["motivo"] = nota if not v["motivo"] else f"{v['motivo']} [{nota}]"
    if v["decisione"] == "ATTENDI":
        v["riga"] = f"ATTENDI: {v['motivo']}"
    return v


def decidi_euristica(sp: dict, cfg: dict, n: int) -> dict:
    budget, soglia = float(cfg["budget_settimanale_usd"]), float(cfg["soglia"])
    costo, tetto = float(cfg["costo_medio_thread_usd"]), min(n, int(cfg["max_thread"]))
    spesa = sp["totale"]["cost_usd"]
    w, motivo = sp["finestra_5h"], None
    if w is None:
        motivo = "nessuna istantanea della finestra di 5 ore: non so se posso lavorare"
    elif w["status"] != "allowed":
        motivo = f"la finestra di 5 ore è «{w['status']}» (reset {w['reset']})"
    elif w["eta_minuti"] > float(cfg["rate_limit_max_eta_minuti"]):
        motivo = (f"l'istantanea della finestra ha {w['eta_minuti']:.0f} minuti, "
                  f"oltre {cfg['rate_limit_max_eta_minuti']}: va rifatta")
    elif sp["limite_settimanale"]:
        motivo = f"limite settimanale segnalato dopo il reset: {sp['limite_settimanale']['dettaglio']}"
    k = 0
    if motivo is None:
        while k < tetto and spesa + (k + 1) * costo <= soglia * budget:
            k += 1
        if k == 0:
            motivo = (f"{spesa:.0f} $ + {costo:.0f} $ oltre la soglia {soglia:.0%} di {budget:.0f} $ "
                      f"({soglia * budget:.0f} $)")
    if k >= 2:
        decisione, riga = "AVVIA", f"AVVIA {k} thread insieme"
    elif k == 1:
        decisione, riga = "AVVIA", "AVVIA 1 thread, uno alla volta"
    else:
        decisione, riga = "ATTENDI", f"ATTENDI: {motivo}"
    return {"decisione": decisione, "k": k, "richiesti": n, "motivo": motivo, "riga": riga,
            "spesa_usd": round(spesa, 2), "budget_usd": budget, "soglia": soglia,
            "costo_medio_thread_usd": costo, "margine_usd": round(soglia * budget - spesa, 2),
            "soglia_fonte": cfg.get("soglia_fonte"), "avvertenza": EURISTICA}


def cmd_verdetto(a) -> int:
    if a.n < 1:
        raise ErroreInput("N deve essere almeno 1")
    sp, cfg, _, _ = _stato(a)
    v = decidi(sp, cfg, a.n)
    if a.json:
        print(json.dumps(v, indent=2, ensure_ascii=False))
    elif v["ramo"] == "finestre":
        w = v["finestre"]
        print(v["riga"])
        print(f"Ramo: finestre misurate (letta {w['osservata']}, {w['eta_minuti']:.0f} min fa). "
              f"Settimana {w['seven_day']:.2f} su {v['soglia_settimana']:.2f}, "
              f"cinque ore {w['five_hour']:.2f} su {v['soglia_cinque_ore']:.2f}.")
        t = v["tetti"]
        print(f"k = min(richiesti {t['richiesti']}, tetto {t['max_thread']}, settimana {t['settimana']}, "
              f"cinque ore {t['cinque_ore']}); costo per thread {v['costo_thread_settimana']} e "
              f"{v['costo_thread_cinque_ore']} (INFERRED).")
        print(v["avvertenza"])
    else:
        print(v["riga"])
        print("Ramo: euristica sul costo (nessuna lettura valida delle finestre).")
        print(f"Spesa della settimana {v['spesa_usd']} $, margine alla soglia {v['margine_usd']} $, "
              f"costo medio per thread {v['costo_medio_thread_usd']} $.")
        if v["soglia_fonte"]:
            print(f"Soglia: {v['soglia_fonte']}")
        print(v["avvertenza"])
    return 0 if v["decisione"] == "AVVIA" else 3


def cmd_finestre(a) -> int:
    righe = registra_finestre([Path(f) for f in a.file], a.registro, _ora(a.ora))
    for r in righe:
        print(f"finestre da {r['fonte']}: cinque ore {r['five_hour']:.2f} (reset {r['five_hour_reset']}), "
              f"settimana {r['seven_day']:.2f} (reset {r['seven_day_reset']})")
    print(f"registrate {len(righe)} letture in {a.registro}")
    return 0


def cmd_sonda(a) -> int:
    cfg = carica_config(a.config)
    comando = shlex.split(a.comando) if a.comando else list(cfg["sonda_comando"])
    timeout = a.timeout if a.timeout else float(cfg["sonda_timeout_s"])
    ora = _ora(a.ora)
    try:
        r = subprocess.run(comando, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
    except FileNotFoundError:
        raise ErroreInput(f"sonda: comando non trovato: {comando[0]}. Serve la CLI `claude` nel PATH "
                          "(o --comando); senza, la lettura delle finestre non si può ottenere.") from None
    except subprocess.TimeoutExpired:
        raise ErroreInput(f"sonda: «{comando[0]}» non ha risposto entro {timeout:.0f} s") from None
    except OSError as e:
        raise ErroreInput(f"sonda: «{comando[0]}» non parte ({e})") from e
    a.registro.parent.mkdir(parents=True, exist_ok=True)
    uscita = a.registro.parent / f"sonda-{ora.strftime('%Y%m%dT%H%M%SZ')}.jsonl"
    uscita.write_text(r.stdout, encoding="utf-8")
    if leggi_finestre(r.stdout) is None:
        coda = (r.stderr or r.stdout).strip().splitlines()[-1:] or ["nessuna uscita"]
        raise ErroreInput(f"sonda: uscita {r.returncode} senza rate_limit_event con unifiedWindows "
                          f"(uscita salvata in {uscita}; ultima riga: {coda[0][:160]})")
    if r.returncode != 0:
        print(f"sonda: «{comando[0]}» è uscito con {r.returncode}, ma la lettura c'è e la registro", file=sys.stderr)
    a.file = [str(uscita)]
    return cmd_finestre(a)


def cmd_gradino(a) -> int:
    ora, cfg = _ora(a.ora), carica_config(a.config)
    lettura, non_valida = lettura_valida(leggi_registro(a.registro), ora, cfg)
    if lettura is None or non_valida:
        msg = f"nessuna lettura valida delle finestre: {non_valida or 'registro senza letture'}; lancia `sonda`"
        if a.json:
            print(json.dumps({"gradino": None, "motivo": msg}, ensure_ascii=False))
        else:
            print(msg, file=sys.stderr)
        return 2
    g = sul_gradino(lettura, cfg)
    g["lettura"] = {"osservata": lettura["osservata"], "eta_minuti": lettura["eta_minuti"]}
    if a.json:
        print(json.dumps(g, indent=2, ensure_ascii=False))
    else:
        print(f"gradino {g['gradino']}: {g['motivo']}")
        if g["gradino"] == "b":
            print(f"Pausa ai thread non urgenti fino a {g['reset']} UTC (da usare come ora di send_later).")
        elif g["gradino"] == "c":
            print(f"Interrompere i thread non urgenti (interrupt_session); reset della finestra di 5 ore: {g['reset']} UTC.")
        elif g["gradino"] == "a" and g["reset"]:
            print(f"Nessun avvio fino al reset ({g['reset']} UTC) della finestra sopra soglia.")
    return g["codice"]


def cmd_calibra(a) -> int:
    righe = leggi_registro(a.registro)
    segnali = [r for r in righe if r.get("limite_settimanale")]
    # l'ultimo segnale non scaduto per la sua settimana
    segnale = None
    for r in reversed(segnali):
        if limite_settimanale(righe, r["_t"]) is not None:
            segnale = r
            break
    if segnale is None:
        print("Nessun segnale di limite settimanale nel registro: il budget resta una stima. "
              + EURISTICA)
        return 3
    sp = spesa_settimana(righe, segnale["_t"])
    spesa = round(sp["totale"]["cost_usd"], 2)
    prop = {"budget_settimanale_usd": spesa,
            "budget_fonte": f"calibrato: spesa della settimana dal {sp['inizio_settimana']} "
                            f"al limite registrato il {_iso(segnale['_t'])}"
                            + (" (sovrastima possibile)" if sp["sovrastimate"] else "")}
    print(json.dumps(prop, ensure_ascii=False))
    if a.scrivi:
        dest = percorso_config(a.config)
        cfg = json.loads(dest.read_text(encoding="utf-8")) if dest.is_file() else dict(DEFAULT)
        cfg.update(prop)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"scritto in {dest}")
    else:
        print("Non scritto: rilancia con --scrivi, o copia la riga nel file di configurazione.")
    return 0


# ---------------------------------------------------------------- copia per il coordinatore

def _corpo(dati: bytes) -> bytes:
    """Il sorgente senza l'eventuale riga d'intestazione di una copia."""
    prima, _, resto = dati.partition(b"\n")
    return resto if prima.decode("utf-8", "replace").startswith(INTESTAZIONE) else dati


def _e_copia(percorso: Path) -> bool:
    prima = percorso.read_bytes().partition(b"\n")[0].decode("utf-8", "replace")
    return prima.startswith(INTESTAZIONE)


def cmd_installa(cartella: Path) -> int:
    corpo = _corpo(QUI.read_bytes())
    h = hashlib.sha256(corpo).hexdigest()
    cartella.mkdir(parents=True, exist_ok=True)
    dest = cartella / NOME
    dest.write_bytes((INTESTAZIONE + h + "\n").encode("utf-8") + corpo)
    dest.chmod(0o755)
    print(f"copia in {dest} (sha256 {h})")
    return 0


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
    sorgente = QUI if not _e_copia(QUI) else ROOT / "scripts" / NOME
    if not sorgente.is_file() or _e_copia(sorgente):
        print(f"{copia}: integra (sha256 {dichiarato[:12]}) ma non verificabile contro il sorgente: "
              f"questo script è una copia e accanto non c'è scripts/{NOME}; rilancia dal repo")
        return 2
    atteso = hashlib.sha256(_corpo(sorgente.read_bytes())).hexdigest()
    if atteso != dichiarato:
        print(f"{copia}: vecchia, il sorgente è {atteso[:12]} e la copia {dichiarato[:12]}: "
              "rifare con --installa")
        return 1
    print(f"{copia}: corrisponde al sorgente (sha256 {dichiarato[:12]})")
    return 0


# ---------------------------------------------------------------- main

EPILOGO = """\
La sequenza del coordinatore:
  list_threads -> get_session (per ogni thread) -> `sonda` (o `finestre FILE` su una trace già
  fatta) -> `gradino` -> sveglia_coordinatore.py -> esecuzione delle azioni con gli strumenti
  del coordinatore (set_thread_resolved, message_thread, send_later, interrupt_session).

Sottocomandi:
  registra FILE...   istantanee di get_session nel registro (spesa in dollari, euristica)
  finestre FILE...   la lettura delle due finestre da stream-json di `claude -p`
  sonda              lancia `claude -p` (CONSUMA una chiamata) e registra le finestre
  stato              la spesa della settimana corrente
  verdetto N         AVVIA k thread insieme, o ATTENDI (finestre misurate, se recenti)
  gradino            0, a, b o c: quando pausare i thread non urgenti
  calibra            propone il budget dal primo limite settimanale registrato

Codici d'uscita:
  0 ok, AVVIA, gradino 0       1 copia non corrispondente (--check-copia)
  2 input illeggibile, sonda fallita, gradino non valutabile; con --check-copia, copia non verificabile
  3 ATTENDI, o gradino a       4 gradino b       5 gradino c

Fonti dei file: registro JSONL (default /mnt/project-files/consumi/registro.jsonl), configurazione
plans/contesto/consumi.json (soglie, costi per thread, comando della sonda; ogni valore ha la sua fonte).
Soglie: settimana sotto 0,70, cinque ore sotto 0,75 (Jfs 3/12). Canale unstable (ADR-0099, ADR-0163).
"""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], epilog=EPILOGO,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--installa", type=Path, metavar="DIR", help="copia lo script in DIR con l'hash in testa")
    ap.add_argument("--check-copia", type=Path, metavar="FILE", help="esce 1 se la copia non corrisponde al sorgente")
    sub = ap.add_subparsers(dest="cmd")

    def comuni(p, ora=True):
        p.add_argument("--registro", type=Path, default=REGISTRO, help=f"registro JSONL (default {REGISTRO})")
        if ora:
            p.add_argument("--ora", help="istante ISO (default: adesso, UTC), per i test")

    p = sub.add_parser("registra", help="aggiunge al registro le istantanee di get_session")
    p.add_argument("file", nargs="+", help="JSON di get_session, o - per stdin")
    comuni(p)
    p = sub.add_parser("stato", help="spesa della settimana corrente")
    comuni(p)
    p.add_argument("--config", type=Path)
    p.add_argument("--json", action="store_true", help="uscita per le macchine")
    p = sub.add_parser("verdetto", help="quanti di N thread avviare")
    p.add_argument("n", type=int, metavar="N")
    comuni(p)
    p.add_argument("--config", type=Path)
    p.add_argument("--json", action="store_true", help="uscita per le macchine")
    p = sub.add_parser("finestre", help="registra l'ultima lettura delle due finestre da stream-json di claude -p")
    p.add_argument("file", nargs="+", help="stream-json/JSONL (o testo con JSON dentro) con un rate_limit_event")
    comuni(p)
    p = sub.add_parser("sonda", help="lancia una chiamata minima a claude -p e registra le finestre (consuma una chiamata)",
                       description="Lancia una chiamata minima a `claude -p` e registra le finestre. "
                                   "Ogni lancio consuma una chiamata della quota: non metterla in un ciclo stretto.")
    comuni(p)
    p.add_argument("--config", type=Path)
    p.add_argument("--comando", help="comando al posto di quello in configurazione (stringa, per i test)")
    p.add_argument("--timeout", type=float, help="secondi (default: sonda_timeout_s)")
    p = sub.add_parser("gradino", help="gradino di pausa dall'ultima lettura: 0, a, b, c")
    comuni(p)
    p.add_argument("--config", type=Path)
    p.add_argument("--json", action="store_true", help="uscita per le macchine")
    p = sub.add_parser("calibra", help="propone il budget dal primo limite settimanale registrato")
    comuni(p, ora=False)
    p.add_argument("--config", type=Path)
    p.add_argument("--scrivi", action="store_true", help="scrive il budget nel file di configurazione")

    a = ap.parse_args(argv)
    try:
        if a.installa:
            return cmd_installa(a.installa)
        if a.check_copia:
            return cmd_check_copia(a.check_copia)
        if not a.cmd:
            ap.print_help()
            return 2
        return {"registra": cmd_registra, "stato": cmd_stato, "verdetto": cmd_verdetto,
                "calibra": cmd_calibra, "finestre": cmd_finestre, "sonda": cmd_sonda,
                "gradino": cmd_gradino}[a.cmd](a)
    except ErroreInput as e:
        print(f"errore: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
