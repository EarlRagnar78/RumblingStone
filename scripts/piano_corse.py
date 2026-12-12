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

Il riallineo del blocco del README e la coda di merge (R-243, ADR-0183). Il job
`readme` apre una PR a ramo fisso `piano/readme` a ogni merge su main. Con i
controlli richiesti in modo stretto, il suo merge rende «behind» la PR del
piano che aspetta in auto-merge, e se quella tocca il README la rende «dirty».
`--coda-readme` dice se il riallineo deve aspettare: esce 3 (attesa, non
errore) se una PR aperta, non in bozza e diversa da `piano/readme`, ha
l'auto-merge attivo; 0 se la via è libera o se l'API non risponde (meglio un
riallineo in più che un blocco fermo). `--misura-readme` conta, nelle ultime
`--ore` ore, i riallinei uniti, i loro minuti dall'apertura al merge e i
«colpi»: le PR che al momento di un merge del riallineo avevano l'auto-merge
attivo e non erano ancora unite. Ogni colpo dice se la PR era in coda già
all'apertura del riallineo (lo ferma `--coda-readme`) o ci è entrata dopo (lo
ferma il workflow `piano-readme-cede.yml`, che toglie l'auto-merge al
riallineo aperto).

`--quiete-readme` (R-243, correzione dell'11/12) è il secondo cancello del
riallineo: esce 3 se l'ultimo commit su main ha meno di `--minuti` minuti
(predefinito 20), 0 se la coda di merge è ferma da almeno tanto o se l'API non
risponde. Il job `readme` non gira più a ogni merge ma da cron, ogni tre ore, e
parte solo con la coda vuota e main fermo: con 50 merge al giorno la sola
cessione dava ancora 15 riallinei uniti in 24 ore.

`--serve-readme` (R-259) dice al giro dei 20 minuti se lanciare il job
`readme` con un dispatch: esce 0 se il blocco del README su main non è
allineato, se l'ultimo riallineo (unito, o aperto e aggiornato) ha almeno
`--intervallo` ore (predefinito 3) e se main è fermo da almeno `--minuti`
minuti e se nessuna PR è in auto-merge (`coda_readme`, la stessa coda a cui
il job cede); 3 altrimenti, e 3 anche se l'API non risponde, perché resta il cron.
Serve perché GitHub fa partire le corse schedule di `piano.yml` con 12-17 ore
di ritardo (misura del 7-12/12): il cron da solo non dà più la finestra di tre
ore.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
from pathlib import Path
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


RAMO_README = "piano/readme"
ATTIVA = ("auto_merge_enabled", "auto_squash_enabled", "auto_rebase_enabled")


def coda_readme(aperte: list[dict]) -> list[int]:
    """Le PR aperte che il riallineo deve aspettare: non bozze, auto-merge attivo, non `piano/readme`."""
    return sorted(
        p["number"] for p in aperte
        if not p.get("draft") and p.get("auto_merge") and (p.get("head") or {}).get("ref") != RAMO_README
    )


def istante(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def in_coda(eventi: list[dict], t: dt.datetime) -> bool:
    """L'auto-merge della PR era attivo all'istante `t` e la PR non era ancora unita né chiusa?"""
    attiva = False
    for e in sorted(eventi, key=lambda e: e["quando"]):
        if istante(e["quando"]) >= t:
            break
        if e["evento"] in ATTIVA:
            attiva = True
        elif e["evento"] in ("auto_merge_disabled", "merged", "closed"):
            attiva = False
    return attiva


def quiete_readme(ultimo: str, adesso: dt.datetime) -> float:
    """Minuti passati dall'ultimo commit su main (`ultimo`, ISO 8601) ad `adesso`."""
    return round((adesso - istante(ultimo)).total_seconds() / 60, 1)


def ultimo_riallineo(prs: list[dict]) -> str | None:
    """L'istante dell'ultimo riallineo: `merged_at` delle PR `piano/readme` unite, `updated_at` di quelle aperte."""
    tempi = [p["merged_at"] if p.get("merged_at") else p["updated_at"]
             for p in prs if p.get("merged_at") or p.get("state") == "open"]
    return max(tempi, key=istante) if tempi else None


def serve_readme(ultimo: str, riallineo: str | None, allineato: bool, adesso: dt.datetime,
                 ore: float = 3, minuti: float = 20, coda: list[int] | tuple = ()) -> tuple[bool, str]:
    """Il giro deve lanciare il job `readme`? Blocco storto, `ore` dall'ultimo riallineo, main fermo da `minuti`
    e nessuna PR in auto-merge (`coda`, da `coda_readme`): con la coda piena il job cederebbe comunque (R-243)."""
    if allineato:
        return False, "il blocco del README su main è già allineato"
    if coda:
        return False, "in auto-merge " + ", ".join(f"#{n}" for n in coda) + ": il job cederebbe"
    if riallineo:
        passate = round((adesso - istante(riallineo)).total_seconds() / 3600, 2)
        if passate < ore:
            return False, f"l'ultimo riallineo ha {passate} ore, meno di {ore}"
    fermo = quiete_readme(ultimo, adesso)
    if fermo < minuti:
        return False, f"l'ultimo commit su main ha {fermo} minuti, meno di {minuti}"
    da = f"ultimo riallineo {riallineo}" if riallineo else "nessun riallineo precedente"
    return True, f"blocco storto, {da}, main fermo da {fermo} minuti"


def misura_readme(dati: dict) -> dict:
    """Riallinei, minuti dall'apertura al merge e colpi sulle PR in coda."""
    riallinei = [r for r in dati.get("riallinei", []) if r.get("unita")]
    colpi = []
    for r in riallinei:
        aperta, unita = istante(r["aperta"]), istante(r["unita"])
        for p in dati.get("pr", []):
            if p["numero"] == r["numero"] or not in_coda(p["eventi"], unita):
                continue
            colpi.append({"riallineo": r["numero"], "pr": p["numero"],
                          "quando": "in coda all'apertura" if in_coda(p["eventi"], aperta)
                          else "entrata in coda dopo l'apertura"})
    minuti = [(istante(r["unita"]) - istante(r["aperta"])).total_seconds() / 60 for r in riallinei]
    return {"riallinei": len(riallinei), "minuti": round(sum(minuti)),
            "mediana": round(sorted(minuti)[len(minuti) // 2], 1) if minuti else 0, "colpi": colpi}


def misura_readme_md(m: dict, ore: int) -> str:
    righe = [f"### Riallinei del README nelle ultime {ore} ore (R-243)", "",
             f"Riallinei uniti: {m['riallinei']} · minuti dall'apertura al merge: {m['minuti']} "
             f"(mediana {m['mediana']}) · PR in coda colpite: {len(m['colpi'])}"]
    for c in m["colpi"]:
        righe.append(f"- #{c['riallineo']} ha colpito #{c['pr']}: {c['quando']}")
    return "\n".join(righe) + "\n"


def gh_lista(percorso: str) -> list:
    out = subprocess.run(["gh", "api", "--paginate", percorso], capture_output=True, text=True, timeout=120)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip() or f"gh api {percorso}: uscita {out.returncode}")
    return json.loads(out.stdout.replace("][", ","))


def scarica_readme(repo: str, dal: dt.datetime) -> dict:
    """I riallinei uniti da `dal` e la storia dell'auto-merge delle PR aggiornate da allora."""
    proprietario = repo.split("/")[0]
    chiuse = gh_lista(f"repos/{repo}/pulls?state=closed&head={proprietario}:{RAMO_README}&per_page=100")
    riallinei = [{"numero": p["number"], "aperta": p["created_at"], "unita": p["merged_at"]}
                 for p in chiuse if p.get("merged_at") and istante(p["merged_at"]) >= dal]
    pr = []
    pagina = 1
    while True:
        lotto = gh_json(f"repos/{repo}/pulls?state=all&sort=updated&direction=desc&per_page=100&page={pagina}")
        for p in lotto:
            if istante(p["updated_at"]) < dal:
                break
            if p["head"]["ref"] == RAMO_README:
                continue
            eventi = [{"evento": e["event"], "quando": e["created_at"]}
                      for e in gh_lista(f"repos/{repo}/issues/{p['number']}/timeline?per_page=100")
                      if e.get("event") in ATTIVA + ("auto_merge_disabled", "merged", "closed") and e.get("created_at")]
            if any(e["evento"] in ATTIVA for e in eventi):
                pr.append({"numero": p["number"], "eventi": eventi})
        if len(lotto) < 100 or (lotto and istante(lotto[-1]["updated_at"]) < dal):
            break
        pagina += 1
    return {"riallinei": riallinei, "pr": pr}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    azione = ap.add_mutually_exclusive_group(required=True)
    azione.add_argument("--turno", action="store_true",
                        help="Dice per promozioni e lunedi se la corsa di oggi serve ancora; con $GITHUB_OUTPUT scrive promozioni=… e lunedi=….")
    azione.add_argument("--misura", action="store_true",
                        help="Corse attese, riuscite e giorni saltati negli ultimi N giorni finiti.")
    azione.add_argument("--coda-readme", action="store_true",
                        help="Esce 3 se una PR aperta e non in bozza ha l'auto-merge attivo: il riallineo del README aspetta (R-243).")
    azione.add_argument("--misura-readme", action="store_true",
                        help="Riallinei del README nelle ultime --ore ore e PR in coda che hanno colpito (R-243).")
    azione.add_argument("--quiete-readme", action="store_true",
                        help="Esce 3 se l'ultimo commit su main ha meno di --minuti minuti: il riallineo del README aspetta una coda ferma (R-243).")
    azione.add_argument("--serve-readme", action="store_true",
                        help="Esce 0 se il giro deve lanciare il job readme: blocco storto, --intervallo ore dall'ultimo riallineo, main fermo da --minuti, nessuna PR in auto-merge (R-259).")
    ap.add_argument("--minuti", type=int, default=20, help="Soglia di --quiete-readme e --serve-readme in minuti (predefinito 20).")
    ap.add_argument("--intervallo", type=float, default=3, help="Ore minime fra due riallinei per --serve-readme (predefinito 3).")
    ap.add_argument("--ore", type=int, default=24, help="Finestra di --misura-readme in ore (predefinito 24).")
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
    if a.serve_readme:
        return main_serve_readme(a)
    if a.coda_readme or a.misura_readme or a.quiete_readme:
        return main_readme(a)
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


def main_readme(a: argparse.Namespace) -> int:
    """`--coda-readme`, `--quiete-readme` e `--misura-readme` (R-243)."""
    try:
        if a.da_file:
            with open(a.da_file, encoding="utf-8") as f:
                dati = json.load(f)
        elif a.quiete_readme:
            commit = json.loads(subprocess.run(["gh", "api", f"repos/{a.repo}/commits/main"], capture_output=True,
                                               text=True, timeout=60, check=True).stdout)
            dati = {"ultimo": commit["commit"]["committer"]["date"]}
        elif a.coda_readme:
            dati = gh_lista(f"repos/{a.repo}/pulls?state=open&per_page=100")
        else:
            dati = scarica_readme(a.repo, dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=a.ore))
    except (OSError, RuntimeError, ValueError, KeyError, subprocess.TimeoutExpired,
            subprocess.CalledProcessError) as e:
        if a.coda_readme or a.quiete_readme:
            print(f"API muta ({e}): il riallineo procede, come prima di R-243.")
            return 0
        print(f"misura non disponibile: {e}", file=sys.stderr)
        return 3
    if a.quiete_readme:
        adesso = istante(dati["adesso"]) if dati.get("adesso") else dt.datetime.now(dt.timezone.utc)
        passati = quiete_readme(dati["ultimo"], adesso)
        if passati < a.minuti:
            print(f"Il riallineo del README aspetta: l'ultimo commit su main ha {passati} minuti, "
                  f"meno di {a.minuti}. Riprova alla corsa seguente.")
            return 3
        print(f"Main è fermo da {passati} minuti (soglia {a.minuti}): il riallineo del README procede.")
        return 0
    if a.coda_readme:
        coda = coda_readme(dati)
        if coda:
            print("Il riallineo del README aspetta: in auto-merge " + ", ".join(f"#{n}" for n in coda)
                  + ". Riparte al merge dell'ultima, con il blocco di tutte.")
            return 3
        print("Nessuna PR in auto-merge: il riallineo del README procede.")
        return 0
    m = misura_readme(dati)
    print(json.dumps(m, ensure_ascii=False, indent=1) if a.json else misura_readme_md(m, a.ore), end="" if not a.json else "\n")
    return 0


def main_serve_readme(a: argparse.Namespace) -> int:
    """`--serve-readme` (R-259): esce 0 se il giro deve lanciare il job `readme`, 3 se no o se l'API è muta."""
    try:
        if a.da_file:
            with open(a.da_file, encoding="utf-8") as f:
                dati = json.load(f)
        else:
            commit = json.loads(subprocess.run(["gh", "api", f"repos/{a.repo}/commits/main"], capture_output=True,
                                               text=True, timeout=60, check=True).stdout)
            proprietario = a.repo.split("/")[0]
            prs = gh_lista(f"repos/{a.repo}/pulls?state=all&head={proprietario}:{RAMO_README}&per_page=100")
            radice = Path(__file__).resolve().parents[1]
            controllo = subprocess.run([sys.executable, "scripts/piano_ripresa.py", "--check-readme"],
                                       cwd=radice, capture_output=True, text=True, timeout=120)
            aperte = gh_lista(f"repos/{a.repo}/pulls?state=open&per_page=100")
            dati = {"ultimo": commit["commit"]["committer"]["date"], "riallineo": ultimo_riallineo(prs),
                    "allineato": controllo.returncode == 0, "coda": coda_readme(aperte)}
        adesso = istante(dati["adesso"]) if dati.get("adesso") else dt.datetime.now(dt.timezone.utc)
        vai, motivo = serve_readme(dati["ultimo"], dati.get("riallineo"), bool(dati["allineato"]), adesso,
                                   a.intervallo, a.minuti, dati.get("coda") or [])
    except (OSError, RuntimeError, ValueError, KeyError, subprocess.TimeoutExpired,
            subprocess.CalledProcessError) as e:
        print(f"API muta ({e}): il giro non lancia, resta il cron.")
        return 3
    print(("Il giro lancia il riallineo: " if vai else "Il giro non lancia il riallineo: ") + motivo + ".")
    return 0 if vai else 3


if __name__ == "__main__":
    sys.exit(main())
