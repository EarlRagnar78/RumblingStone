#!/usr/bin/env python3
"""Le corse programmate di `piano.yml`: turno del giorno e misura dei buchi (R-157).

GitHub può ritardare o scartare una corsa programmata quando il carico è alto,
soprattutto a inizio ora, e una corsa scartata non lascia nessun errore a cui
reagire: semplicemente non c'è. Il 5/12 la promozione delle 05:00 non è
partita. Per questo `piano.yml` ha quattro cron sfalsati al giorno, e prima dei
job gira un turno che decide se la corsa di oggi serve ancora.

`--turno` risponde per i due job, `promozioni` (ogni giorno) e `lunedi` (solo
di lunedì): un job serve se oggi non c'è già una sua corsa riuscita su `main`.
Una corsa lanciata a mano (`workflow_dispatch`) passa sempre, per rilanciare.
Il controllo è idempotente: quattro tentativi in un giorno fanno al più una
corsa riuscita per job.

`--misura` conta, sugli ultimi N giorni già finiti (oggi escluso, perché ha
ancora tentativi davanti), le corse attese, quelle riuscite e i giorni saltati.
Il job delle promozioni la stampa nella issue «Stato del piano», così un buco
si vede il giorno dopo.

I dati vengono dall'API REST di GitHub con `gh api`: le corse di `piano.yml`
su `main` (eventi `schedule` e `workflow_dispatch`) e i loro job. Con
`--da-file F` si legge invece un JSON già scaricato, la lista dei job nella
forma `{"run_id", "evento", "job", "esito", "inizio"}`: serve ai test e a
rifare un conto senza rete.

Uscita: 0 sempre, salvo errori d'uso (2) o un'API che non risponde (3). Il
turno, con un'API muta, risponde «sì» per entrambi i job: meglio una corsa in
più che una saltata.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
from collections import Counter

NOMI_JOB = {
    "promozioni": "Promozione dei canali",
    "lunedi": "Riconciliazione del lunedì",
}
EVENTI = ("schedule", "workflow_dispatch")


def data_di(istante: str) -> dt.date:
    """La data UTC di un istante ISO 8601 dell'API (`2026-12-05T05:43:11Z`)."""
    return dt.datetime.fromisoformat(istante.replace("Z", "+00:00")).astimezone(dt.timezone.utc).date()


def giorni_riusciti(jobs: list[dict], job: str, escludi_run: int | None = None) -> set[dt.date]:
    """Le date in cui il job `job` (chiave di NOMI_JOB) ha una corsa riuscita."""
    nome = NOMI_JOB[job]
    return {
        data_di(j["inizio"])
        for j in jobs
        if j.get("job") == nome
        and j.get("esito") == "success"
        and j.get("evento") in EVENTI
        and j.get("inizio")
        and (escludi_run is None or j.get("run_id") != escludi_run)
    }


def previsto(job: str, giorno: dt.date) -> bool:
    """Il job ha una corsa programmata in quel giorno?"""
    return job == "promozioni" or giorno.weekday() == 0


def serve(jobs: list[dict], job: str, oggi: dt.date, evento: str, run_corrente: int | None = None) -> tuple[bool, str]:
    """Il turno: il job deve girare adesso? Torna (sì/no, motivo)."""
    if evento == "workflow_dispatch":
        return True, "lancio a mano"
    if not previsto(job, oggi):
        return False, "oggi non è in calendario"
    if oggi in giorni_riusciti(jobs, job, escludi_run=run_corrente):
        return False, "già riuscita oggi"
    return True, "nessuna corsa riuscita oggi"


def misura(jobs: list[dict], oggi: dt.date, giorni: int) -> dict:
    """Corse attese, riuscite e giorni saltati negli ultimi `giorni` giorni finiti."""
    finestra = [oggi - dt.timedelta(days=k) for k in range(giorni, 0, -1)]
    esito = {}
    for job in NOMI_JOB:
        fatti = giorni_riusciti(jobs, job)
        attesi = [g for g in finestra if previsto(job, g)]
        saltati = [g for g in attesi if g not in fatti]
        per_giorno = Counter(
            data_di(j["inizio"]) for j in jobs
            if j.get("job") == NOMI_JOB[job] and j.get("esito") == "success" and j.get("inizio")
        )
        esito[job] = {
            "attese": len(attesi),
            "riuscite": len(attesi) - len(saltati),
            "saltate": [g.isoformat() for g in saltati],
            "doppie": sorted(g.isoformat() for g in attesi if per_giorno[g] > 1),
        }
    return {"dal": finestra[0].isoformat() if finestra else None,
            "al": finestra[-1].isoformat() if finestra else None,
            "job": esito}


def misura_md(m: dict) -> str:
    righe = [f"### Corse programmate dal {m['dal']} al {m['al']} (R-157)", "",
             "| Job | Attese | Riuscite | Giorni saltati |", "|---|---|---|---|"]
    for job, r in m["job"].items():
        saltate = ", ".join(r["saltate"]) or "nessuno"
        righe.append(f"| {NOMI_JOB[job]} | {r['attese']} | {r['riuscite']} | {saltate} |")
    if any(r["saltate"] for r in m["job"].values()):
        righe += ["", "**Buco:** in un giorno saltato nessuno dei quattro cron è partito o tutti sono falliti. "
                  "Si rilancia a mano con `workflow_dispatch`."]
    return "\n".join(righe) + "\n"


def gh_json(percorso: str) -> dict:
    out = subprocess.run(["gh", "api", percorso], capture_output=True, text=True, timeout=60)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip() or f"gh api {percorso}: uscita {out.returncode}")
    return json.loads(out.stdout)


def scarica(repo: str, dal: dt.date) -> list[dict]:
    """I job delle corse di `piano.yml` su main, create dal giorno `dal`.

    Le corse si leggono a pagine di 100 fino all'ultima: con quattro cron al
    giorno, i push e i lanci a mano, una finestra lunga supera la prima pagina.
    """
    jobs: list[dict] = []
    for evento in EVENTI:
        pagina = 1
        while True:
            corse = gh_json(f"repos/{repo}/actions/workflows/piano.yml/runs"
                            f"?branch=main&event={evento}&created=%3E%3D{dal.isoformat()}"
                            f"&per_page=100&page={pagina}")
            lotto = corse.get("workflow_runs", [])
            for corsa in lotto:
                dati = gh_json(f"repos/{repo}/actions/runs/{corsa['id']}/jobs?per_page=100")
                for j in dati.get("jobs", []):
                    jobs.append({"run_id": corsa["id"], "evento": evento, "job": j.get("name"),
                                 "esito": j.get("conclusion"), "inizio": j.get("started_at")})
            if len(lotto) < 100:
                break
            pagina += 1
    return jobs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    azione = ap.add_mutually_exclusive_group(required=True)
    azione.add_argument("--turno", action="store_true",
                        help="Dice per promozioni e lunedi se la corsa di oggi serve ancora; con $GITHUB_OUTPUT scrive promozioni=… e lunedi=….")
    azione.add_argument("--misura", action="store_true",
                        help="Corse attese, riuscite e giorni saltati negli ultimi N giorni finiti.")
    ap.add_argument("--giorni", type=int, default=7, help="Finestra della misura in giorni (predefinito 7).")
    ap.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", "gsamuele78/RumblingStone"))
    ap.add_argument("--evento", default=os.environ.get("GITHUB_EVENT_NAME", "schedule"),
                    help="Evento della corsa corrente (predefinito $GITHUB_EVENT_NAME).")
    ap.add_argument("--oggi", help="Data UTC AAAA-MM-GG al posto di oggi (per i test).")
    ap.add_argument("--da-file", help="JSON dei job già scaricato, al posto dell'API.")
    ap.add_argument("--json", action="store_true", help="Uscita in JSON.")
    a = ap.parse_args(argv)
    if a.giorni < 1:
        ap.error("--giorni vuole almeno 1")
    oggi = dt.date.fromisoformat(a.oggi) if a.oggi else dt.datetime.now(dt.timezone.utc).date()
    run_corrente = int(os.environ["GITHUB_RUN_ID"]) if os.environ.get("GITHUB_RUN_ID", "").isdigit() else None

    dal = oggi - dt.timedelta(days=a.giorni if a.misura else 0)
    try:
        if a.da_file:
            with open(a.da_file, encoding="utf-8") as f:
                jobs = json.load(f)
        else:
            jobs = scarica(a.repo, dal)
        errore = None
    except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as e:
        jobs, errore = [], str(e)

    if a.turno:
        risposte = {}
        for job in NOMI_JOB:
            if errore and a.evento != "workflow_dispatch":
                vai, motivo = previsto(job, oggi), f"API muta ({errore}): giro per non saltare"
            else:
                vai, motivo = serve(jobs, job, oggi, a.evento, run_corrente)
            risposte[job] = {"vai": vai, "motivo": motivo}
        uscita = os.environ.get("GITHUB_OUTPUT")
        if uscita:
            with open(uscita, "a", encoding="utf-8") as f:
                for job, r in risposte.items():
                    f.write(f"{job}={'true' if r['vai'] else 'false'}\n")
        if a.json:
            print(json.dumps({"oggi": oggi.isoformat(), "evento": a.evento, **risposte}, ensure_ascii=False))
        else:
            for job, r in risposte.items():
                print(f"{job}: {'sì' if r['vai'] else 'no'} · {r['motivo']}")
        return 0

    if errore:
        print(f"misura non disponibile: {errore}", file=sys.stderr)
        return 3
    m = misura(jobs, oggi, a.giorni)
    print(json.dumps(m, ensure_ascii=False, indent=1) if a.json else misura_md(m), end="" if not a.json else "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
