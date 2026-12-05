#!/usr/bin/env python3
"""Attesa adattiva dei kernel Kaggle: ogni quanto guardare, dai tempi veri.

Jfs, 5/12: se un kernel su Kaggle parte in media dopo ore di coda, guardarlo
ogni 20 minuti sveglia il thread inutilmente; se dura quindici minuti, guardarlo
ogni ora lo scopre in ritardo. L'intervallo deve venire dai tempi misurati.

Come funziona, in breve:

- Il registro (JSONL, uno per riga) tiene tre tipi di eventi per ogni kernel:
  `lancio`, `stato` (coda, in_corso, completo, errore, quota, ignoto: le parole
  di `gpu_orchestra.classifica`) ed `esecuzione` (inizio e fine esatti, presi da
  un `riepilogo.json`). Da lì si ricavano due serie: il tempo in coda
  (lancio → primo `in_corso` visto) e la durata (primo `in_corso` → fine).
  I tempi ricavati dagli `stato` sono per eccesso di al più un intervallo di
  osservazione: è il limite di misurare solo con l'API, che non dà il tempo in
  coda.
- La stima dell'attesa che resta è la mediana dei campioni ancora più lunghi di
  quanto è già passato. Se il kernel ha già aspettato più di ogni campione, si
  assume che aspetterà ancora quanto ha aspettato (stima prudente, non misura).
- L'intervallo è una frazione (il 30%) dell'attesa stimata fino alla FINE
  del kernel (coda che resta + durata mediana: la coda non si guarda per sé), fra un minimo di
  2 minuti e un massimo di 60, con ±10% di jitter perché più thread non
  guardino insieme (backoff con jitter, lo standard dei client che fanno
  polling). Con meno di 3 campioni non si finge di sapere: si usa il valore
  fisso già in uso (20 minuti).
- Con lo stato `quota` non si guarda più: serve una decisione, non un altro
  controllo.

Il registro è condiviso fra i thread come quello della scala dei modelli:
`$KAGGLE_ATTESA_REGISTRO`, altrimenti `/mnt/project-files/consumi/kaggle-attesa.jsonl`
se la cartella esiste, altrimenti `.claude/.kaggle-attesa.jsonl` (ignorato da
git). Niente passa dalla rete tranne `kaggle kernels status`, che si può
sostituire in prova.

Uso:
  python3 scripts/kaggle_attesa.py lancio SLUG
  python3 scripts/kaggle_attesa.py osserva SLUG
  python3 scripts/kaggle_attesa.py prossimo SLUG
  python3 scripts/kaggle_attesa.py attendi SLUG [--max-ore 8]
  python3 scripts/kaggle_attesa.py semina RIEPILOGO.json SLUG
  python3 scripts/kaggle_attesa.py stima
  python3 scripts/kaggle_attesa.py simula [--sintetico N | --corse FILE]
"""
from __future__ import annotations

import argparse
import json
import os
import random
import statistics
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gpu_orchestra import classifica  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REGISTRO_LOCALE = ROOT / ".claude" / ".kaggle-attesa.jsonl"
CONDIVISO = Path("/mnt/project-files/consumi")

MIN_CAMPIONI = 3
FRAZIONE = 0.3
MINIMO_MIN = 2.0
MASSIMO_MIN = 60.0
FISSO_MIN = 20.0  # il controllo di oggi, usato finché mancano i dati
JITTER = 0.10
TERMINALI = ("completo", "errore")


def registro_predefinito(ambiente: dict | None = None, condiviso: Path = CONDIVISO) -> Path:
    ambiente = os.environ if ambiente is None else ambiente
    if ambiente.get("KAGGLE_ATTESA_REGISTRO"):
        return Path(ambiente["KAGGLE_ATTESA_REGISTRO"])
    try:
        if condiviso.is_dir():
            return condiviso / "kaggle-attesa.jsonl"
    except OSError:
        pass
    return REGISTRO_LOCALE


def _ora(testo) -> datetime | None:
    try:
        d = datetime.fromisoformat(str(testo).replace("Z", "+00:00"))
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def _iso(d: datetime) -> str:
    return d.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _min(a: datetime, b: datetime) -> float:
    return (b - a).total_seconds() / 60


def leggi(registro: Path) -> list[dict]:
    try:
        righe = registro.read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    eventi = []
    for r in righe:
        try:
            e = json.loads(r)
        except ValueError:
            continue  # una riga rotta non ferma la lettura
        if isinstance(e, dict) and _ora(e.get("t")) and e.get("slug") and e.get("ev"):
            eventi.append(e)
    return sorted(eventi, key=lambda e: _ora(e["t"]))


def scrivi(registro: Path, evento: dict) -> None:
    registro.parent.mkdir(parents=True, exist_ok=True)
    with registro.open("a", encoding="utf-8") as f:
        f.write(json.dumps(evento, ensure_ascii=False) + "\n")


# ------------------------------------------------------------------ storico

def corse(eventi: list[dict]) -> list[dict]:
    """Da eventi a corse: {slug, lancio, inizio, fine, coda_min, durata_min, esito}.

    Una corsa comincia a un `lancio` e finisce al primo stato terminale. Gli
    `esecuzione` esatti sono corse a sé, senza tempo in coda (non è registrato).
    """
    fuori, aperte = [], {}
    for e in eventi:
        slug, t, ev = e["slug"], _ora(e["t"]), e["ev"]
        if ev == "esecuzione":
            i, f = _ora(e.get("inizio")), _ora(e.get("fine"))
            if i and f and f >= i:
                fuori.append({"slug": slug, "lancio": None, "inizio": i, "fine": f, "coda_min": None,
                              "durata_min": _min(i, f), "esito": e.get("esito", "completo"), "esatta": True})
        elif ev == "lancio":
            aperte[slug] = {"slug": slug, "lancio": t, "inizio": None, "fine": None, "esatta": False}
        elif ev == "stato" and slug in aperte:
            c, s = aperte[slug], e.get("stato")
            if s == "in_corso" and c["inizio"] is None:
                c["inizio"] = t
            elif s in TERMINALI:
                c["fine"], c["esito"] = t, s
                c["coda_min"] = _min(c["lancio"], c["inizio"]) if c["inizio"] else None
                c["durata_min"] = _min(c["inizio"], t) if c["inizio"] else None
                fuori.append(aperte.pop(slug))
    return fuori


def quantile(valori: list[float], q: float) -> float | None:
    v = sorted(valori)
    if not v:
        return None
    k = (len(v) - 1) * q
    i = int(k)
    return v[i] if i + 1 >= len(v) else v[i] + (v[i + 1] - v[i]) * (k - i)


def serie(cs: list[dict], campo: str) -> list[float]:
    return [c[campo] for c in cs if c.get(campo) is not None]


def residuo(campioni: list[float], trascorso: float) -> tuple[float | None, str]:
    """Attesa che resta, in minuti, e come l'ho stimata."""
    if len(campioni) < MIN_CAMPIONI:
        return None, f"{len(campioni)} campioni, ne servono {MIN_CAMPIONI}"
    oltre = [c - trascorso for c in campioni if c > trascorso]
    if oltre:
        return statistics.median(oltre), f"mediana dei {len(oltre)} campioni più lunghi di {trascorso:.0f} min"
    return max(trascorso, MINIMO_MIN), f"già oltre tutti i {len(campioni)} campioni: assumo altrettanto"


def prossimo(cs: list[dict], stato: str, trascorso_min: float, rng: random.Random | None = None,
             frazione: float = FRAZIONE) -> dict:
    """Quando guardare di nuovo. `minuti` è None se non serve guardare ancora.

    Quello che interessa è la FINE del kernel, non il suo inizio: in coda
    l'attesa stimata è quella della coda più la durata mediana.
    """
    if stato in TERMINALI:
        return {"minuti": None, "motivo": f"finito ({stato}): scaricare, non aspettare"}
    if stato == "quota":
        return {"minuti": None, "motivo": "quota esaurita: serve una decisione, non un altro controllo"}
    campo = "durata_min" if stato == "in_corso" else "coda_min"
    res, come = residuo(serie(cs, campo), trascorso_min)
    if res is not None and stato != "in_corso":
        durate = serie(cs, "durata_min")
        if len(durate) >= MIN_CAMPIONI:
            res += statistics.median(durate)
            come += " + durata mediana"
    if res is None:
        base, motivo = FISSO_MIN, f"{come}: resta il controllo fisso di {FISSO_MIN:.0f} min"
    else:
        base = min(max(frazione * res, MINIMO_MIN), MASSIMO_MIN)
        motivo = f"{come}; fine stimata fra {res:.0f} min, intervallo {frazione * res:.0f}"
    j = (rng or random).uniform(1 - JITTER, 1 + JITTER)
    return {"minuti": round(min(max(base * j, MINIMO_MIN), MASSIMO_MIN), 1), "stima_residua_min": res,
            "motivo": motivo}


# ------------------------------------------------------------------ Kaggle

def stato_kaggle(slug: str, esegui=None) -> tuple[str, str]:
    esegui = esegui or _esegui
    cod, out = esegui(["kaggle", "kernels", "status", slug])
    if cod != 0:
        return "ignoto", out.strip()[-200:]
    return classifica(out), out.strip()[-200:]


def _esegui(cmd: list[str]) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=120)  # nosemgrep: python.lang.security.audit.dangerous-subprocess-use-audit
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def _stato_aperto(eventi: list[dict], slug: str) -> tuple[str, datetime | None, datetime | None]:
    """Stato, lancio e inizio della corsa aperta di uno slug (o ignoto, None, None)."""
    lancio = inizio = None
    stato = "ignoto"
    for e in eventi:
        if e["slug"] != slug:
            continue
        if e["ev"] == "lancio":
            lancio, inizio, stato = _ora(e["t"]), None, "coda"
        elif e["ev"] == "stato":
            nuovo = e.get("stato", stato)
            if not lancio and nuovo not in TERMINALI and nuovo != "quota":
                continue  # senza lancio registrato conta solo ciò che chiude l'attesa
            stato = nuovo
            if stato == "in_corso" and inizio is None and lancio:
                inizio = _ora(e["t"])
    return stato, lancio, inizio


def osserva(slug: str, registro: Path, esegui=None, adesso: datetime | None = None) -> dict:
    adesso = adesso or datetime.now(timezone.utc)
    s, nota = stato_kaggle(slug, esegui)
    scrivi(registro, {"t": _iso(adesso), "slug": slug, "ev": "stato", "stato": s})
    return {"slug": slug, "stato": s, "nota": nota}


def consiglia(slug: str, registro: Path, adesso: datetime | None = None, rng=None) -> dict:
    adesso = adesso or datetime.now(timezone.utc)
    eventi = leggi(registro)
    stato, lancio, inizio = _stato_aperto(eventi, slug)
    base = inizio if stato == "in_corso" and inizio else lancio
    trascorso = _min(base, adesso) if base else 0.0
    r = prossimo(corse(eventi), stato, trascorso, rng)
    r.update({"slug": slug, "stato": stato, "trascorso_min": round(trascorso, 1)})
    return r


def attendi(slug: str, registro: Path, max_ore: float = 8, esegui=None, dormi=time.sleep,
            ora=lambda: datetime.now(timezone.utc), rng=None, scrivi_riga=print) -> dict:
    """Guarda il kernel finché finisce, sceglie da sé l'intervallo. Esce a `max_ore`."""
    limite = ora() + timedelta(hours=max_ore)
    while True:
        o = osserva(slug, registro, esegui, ora())
        c = consiglia(slug, registro, ora(), rng)
        scrivi_riga(f"{_iso(ora())} {slug} {o['stato']} (trascorsi {c['trascorso_min']} min) → {c['minuti']} min: {c['motivo']}")
        if o["stato"] == "ignoto":
            return {"slug": slug, "stato": "ignoto", "motivo": f"stato non leggibile: {o['nota']}"}
        if c["minuti"] is None:
            return {"slug": slug, "stato": o["stato"], "motivo": c["motivo"]}
        if ora() + timedelta(minutes=c["minuti"]) > limite:
            return {"slug": slug, "stato": o["stato"], "motivo": f"oltre il limite di {max_ore} h: riferire"}
        dormi(c["minuti"] * 60)


def semina(riepilogo_json: Path, slug: str, registro: Path) -> int:
    """Porta in registro inizio e fine di un `riepilogo.json` (campi inizio/fine, o liste)."""
    dati = json.loads(riepilogo_json.read_text(encoding="utf-8"))
    n = 0
    for r in (dati if isinstance(dati, list) else [dati]):
        i, f = r.get("inizio") or r.get("start"), r.get("fine") or r.get("end")
        if _ora(i) and _ora(f):
            scrivi(registro, {"t": _iso(_ora(f)), "slug": slug, "ev": "esecuzione", "inizio": i, "fine": f})
            n += 1
    return n


# ------------------------------------------------------------------ stima e prova

def riepilogo(cs: list[dict]) -> dict:
    out = {"corse": len(cs)}
    for nome, campo in (("coda", "coda_min"), ("durata", "durata_min")):
        v = serie(cs, campo)
        out[nome] = {"n": len(v), "p50": quantile(v, 0.5), "p90": quantile(v, 0.9)} if v else {"n": 0}
    return out


def simula(corse_prova: list[tuple[float, float]], rng: random.Random | None = None,
           frazione: float = FRAZIONE) -> dict:
    """Mette a confronto tre modi di guardare su corse (coda, durata) in minuti.

    Per ogni corsa l'adattivo impara solo dalle altre (leave-one-out): non
    guarda il proprio risultato. Misura i controlli fatti e il ritardo fra la
    fine vera e il controllo che se ne accorge.
    """
    rng = rng or random.Random(0)

    def corri(c, d, regola) -> tuple[int, float]:
        fine, t, n = c + d, 0.0, 0
        while True:
            t += regola(t, c)
            n += 1
            if t >= fine:
                return n, t - fine

    risultati = {}
    for nome, mk in (("fisso_20", lambda altre: (lambda t, c: 20.0)),
                     ("fisso_60", lambda altre: (lambda t, c: 60.0)),
                     ("adattivo", lambda altre: _regola_adattiva(altre, rng, frazione))):
        controlli, ritardi = [], []
        for i, (c, d) in enumerate(corse_prova):
            altre = [x for j, x in enumerate(corse_prova) if j != i]
            n, rit = corri(c, d, mk(altre))
            controlli.append(n)
            ritardi.append(rit)
        risultati[nome] = {"controlli_medi": round(statistics.mean(controlli), 1),
                           "ritardo_medio_min": round(statistics.mean(ritardi), 1),
                           "ritardo_p95_min": round(quantile(ritardi, 0.95), 1)}
    return {"corse": len(corse_prova), "politiche": risultati}


def _regola_adattiva(altre: list[tuple[float, float]], rng, frazione: float = FRAZIONE):
    storia = [{"coda_min": c, "durata_min": d} for c, d in altre]

    def regola(t: float, c: float) -> float:
        # `c` è la coda vera: serve solo a dire in che fase è il kernel, come
        # farebbe lo stato letto da Kaggle (coda o in_corso).
        if t < c:
            return prossimo(storia, "coda", t, rng, frazione)["minuti"]
        return prossimo(storia, "in_corso", t - c, rng, frazione)["minuti"]
    return regola


def corse_sintetiche(n: int, seme: int = 7) -> list[tuple[float, float]]:
    """SINTETICHE: coda lognormale con mediana 90 min (stima di Jfs: «ogni 3 ore»), durata 5-130 min."""
    rng = random.Random(seme)
    return [(rng.lognormvariate(4.5, 0.9), rng.uniform(5, 130)) for _ in range(n)]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--registro", type=Path, default=None)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for nome in ("lancio", "osserva", "prossimo"):
        sub.add_parser(nome).add_argument("slug")
    a = sub.add_parser("attendi")
    a.add_argument("slug")
    a.add_argument("--max-ore", type=float, default=8)
    s = sub.add_parser("semina")
    s.add_argument("riepilogo", type=Path)
    s.add_argument("slug")
    sub.add_parser("stima")
    si = sub.add_parser("simula")
    si.add_argument("--sintetico", type=int, default=0, help="N corse sintetiche (dichiarate tali)")
    si.add_argument("--corse", type=Path, help="JSON: lista di [coda_min, durata_min] veri")
    si.add_argument("--frazione", type=float, default=FRAZIONE)
    arg = ap.parse_args(argv)
    reg = arg.registro or registro_predefinito()

    if arg.cmd == "lancio":
        scrivi(reg, {"t": _iso(datetime.now(timezone.utc)), "slug": arg.slug, "ev": "lancio"})
        print(f"registrato il lancio di {arg.slug} in {reg}")
    elif arg.cmd == "osserva":
        print(json.dumps(osserva(arg.slug, reg), ensure_ascii=False))
    elif arg.cmd == "prossimo":
        print(json.dumps(consiglia(arg.slug, reg), ensure_ascii=False))
    elif arg.cmd == "attendi":
        print(json.dumps(attendi(arg.slug, reg, arg.max_ore), ensure_ascii=False))
    elif arg.cmd == "semina":
        print(f"{semina(arg.riepilogo, arg.slug, reg)} corse seminate in {reg}")
    elif arg.cmd == "stima":
        print(json.dumps(riepilogo(corse(leggi(reg))), ensure_ascii=False, indent=2))
    elif arg.cmd == "simula":
        if arg.corse:
            dati, etichetta = [tuple(x) for x in json.loads(arg.corse.read_text())], "VERE"
        elif arg.sintetico:
            dati, etichetta = corse_sintetiche(arg.sintetico), "SINTETICHE"
        else:
            ap.error("serve --sintetico N o --corse FILE")
        print(f"corse {etichetta}")
        print(json.dumps(simula(dati, frazione=arg.frazione), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
