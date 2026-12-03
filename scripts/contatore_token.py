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
  python3 scripts/contatore_token.py --installa DIR      # copia per il coordinatore
  python3 scripts/contatore_token.py --check-copia FILE  # esce 1 se la copia è vecchia

FILE è l'uscita di `get_session` salvata (`-` per stdin): JSON puro, avvolto in
testo (blocco `<other-session ...>`), lista o JSONL. Il registro è un JSONL, di
default /mnt/project-files/consumi/registro.jsonl. La configurazione sta in
plans/contesto/consumi.json (o accanto allo script, o con --config); se manca
valgono i valori incorporati.

Codici d'uscita: `verdetto` 0 avvia, 3 attendi, 2 errore di input;
`calibra` 3 se il registro non ha segnali di limite; `--check-copia` 1 se la
copia non corrisponde al sorgente. Per tutti 2 = input illeggibile.
Canale: unstable (ADR-0099). Solo stdlib.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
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
    for r in righe:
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
    for r in righe:
        if not r.get("limite_settimanale") or not (inizio <= r["_t"] <= ora):
            continue
        if r.get("limite_reset") and _ora(r["limite_reset"]) <= inizio:
            continue  # il limite che la sessione segnala è quello della settimana scorsa
        trovate.append(r)
    return trovate[-1] if trovate else None


def finestra(righe: list[dict], ora: datetime) -> dict | None:
    cand = [r for r in righe if r.get("rate_limit") and r["_t"] <= ora]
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


def decidi(sp: dict, cfg: dict, n: int) -> dict:
    """Il verdetto, senza stampare: usato da `verdetto` e dai test."""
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
    else:
        print(v["riga"])
        print(f"Spesa della settimana {v['spesa_usd']} $, margine alla soglia {v['margine_usd']} $, "
              f"costo medio per thread {v['costo_medio_thread_usd']} $.")
        if v["soglia_fonte"]:
            print(f"Soglia: {v['soglia_fonte']}")
        print(v["avvertenza"])
    return 0 if v["decisione"] == "AVVIA" else 3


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
    sorgente = ROOT / "scripts" / NOME
    if not sorgente.is_file():
        sorgente = QUI  # girando da una copia, il sorgente disponibile è lei stessa
    atteso = hashlib.sha256(_corpo(sorgente.read_bytes())).hexdigest()
    if atteso != dichiarato:
        print(f"{copia}: vecchia, il sorgente è {atteso[:12]} e la copia {dichiarato[:12]}: "
              "rifare con --installa")
        return 1
    print(f"{copia}: corrisponde al sorgente (sha256 {dichiarato[:12]})")
    return 0


# ---------------------------------------------------------------- main

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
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
                "calibra": cmd_calibra}[a.cmd](a)
    except ErroreInput as e:
        print(f"errore: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
