#!/usr/bin/env python3
"""misura_piattaforma.py — la misura della piattaforma in un comando (P2, R-011).

Due domande, due modi.

`RUN_ID` (o `--da-file`) misura un run di `ci.yml`: secondi per job e per passo,
numero di prove, secondi dichiarati da pytest, rilievi di ruff e pacchetti
installati in una versione diversa da quella fissata nei `requirements*.txt`
dello stesso commit. Il JSON non porta l'ora in cui lo si chiede: due esecuzioni
sullo stesso run danno lo stesso testo. Un dato che non si può leggere (log
scaduto, `requirements` non più nel clone) è `null`, mai zero.
`--confronta PRIMA.json` divide la differenza di tempo del passo pytest fra
prove in più e secondi in più per prova.

`--check` non tocca la rete: legge i workflow e dice quante volte la suite di
`scripts/tests` viene eseguita e perché. Esce 1 se due passi la eseguono nello
stesso workflow, con la stessa Python e la stessa selezione.

Un tempo di CI dipende anche dal runner: con le stesse prove, i run del
2026-11 stavano attorno a 860 s e a 1.370 s. Un confronto fra due run soli non
separa il rumore dalla crescita.

Uscita: 0 bene, 1 `--check` fallito, 2 errore d'uso, 3 l'API non risponde.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))

from dmcore import gh  # noqa: E402

RADICE = Path(__file__).resolve().parents[1]
SUITE = "scripts/tests"
JOB_PRINCIPALE = "Validate skills & scripts"
PASSO_PYTEST = "Unit tests — pytest"
REQUISITI = ("requirements.txt", "requirements-dev.txt")

#: ciò che può stare davanti al corridore: variabili, `timeout N`, `uv run`, `coverage run`, `cd X &&`
_DAVANTI = r"(?:\s*(?:[A-Z_][A-Z0-9_]*=\S*|timeout\s+\S+|uv\s+run|cd\s+\S+\s*&&)\s+)*\s*"
_LANCIO = r"(?:(?:python[\d.]*|coverage\s+run)\s+-m\s+)"
RE_PYTEST = re.compile(rf"^{_DAVANTI}{_LANCIO}?pytest(?=\s|$)")
RE_UNITTEST = re.compile(rf"^{_DAVANTI}{_LANCIO}unittest\s+discover(?=\s|$)")
RE_ANSI = re.compile(r"\x1b\[[0-9;]*m")
RE_ORA = re.compile(r"^\d{4}-\d\d-\d\dT[\d:.]+Z ")
RE_ESITO = re.compile(r"(\d+) (passed|failed|skipped|errors?)\b")
RE_DURATA = re.compile(r" in ([\d.]+)s(?: \(|$)")
RE_INSTALLATO = re.compile(r"^ \+ ([A-Za-z0-9_.-]+)==(\S+)$")
RE_FISSATO = re.compile(r"^([A-Za-z0-9_.-]+)(?:\[[^\]]*\])?==([^\s;#]+)")


# ── i workflow ─────────────────────────────────────────────────────────────

def _comandi(run: str):
    """Le righe di un passo `run`, con le continuazioni «\\» riunite."""
    yield from (r.strip() for r in re.sub(r"\\\n\s*", " ", run).splitlines())


def _bersaglio(comando: str) -> dict:
    """Che cosa esegue un comando di test: percorsi, `-m`/`-k`, `-n`."""
    try:
        parti = shlex.split(comando, comments=True)
    except ValueError:
        parti = comando.split()
    corridore = "unittest" if "unittest" in parti else "pytest"
    parti = parti[parti.index(corridore) + 1:] if corridore in parti else parti[1:]
    percorsi, selezione, parallelo = [], [], False
    i = 0
    while i < len(parti):
        p = parti[i]
        if p in ("-m", "-k", "-n", "-o", "-W", "-p", "-s", "-t", "--deselect", "--ignore"):
            valore = parti[i + 1] if i + 1 < len(parti) else ""
            if p == "-m":
                selezione.append(valore)
            elif p == "-k":
                selezione.append(f"-k {valore}")
            elif p == "-s" and corridore == "unittest":
                percorsi.append(valore)
            parallelo = parallelo or p == "-n"
            i += 2
            continue
        if not p.startswith("-") and p != "discover":
            percorsi.append(p)
        i += 1
    percorsi = [os.path.normpath(p) for p in percorsi]
    return {"percorsi": percorsi, "marcatore": " ".join(selezione), "parallelo": parallelo,
            "suite_intera": SUITE in percorsi}


def analizza_workflow(cartella: Path) -> dict:
    """Le invocazioni di pytest nei workflow e quante esecuzioni della suite fanno."""
    invocazioni = []
    inneschi = {}
    for f in sorted(cartella.glob("*.yml")):
        dati = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        su = dati.get("on", dati.get(True)) or []  # YAML 1.1 legge `on` come True
        inneschi[f.name] = ", ".join([su] if isinstance(su, str) else su)
        for nome_job, job in (dati.get("jobs") or {}).items():
            passi = (job or {}).get("steps") or []
            python = next((str(p.get("with", {}).get("python-version", "")) for p in passi
                           if "setup-python" in str(p.get("uses", ""))), "")
            for passo in passi:
                for comando in _comandi(str(passo.get("run") or "")):
                    if not (RE_PYTEST.match(comando) or RE_UNITTEST.match(comando)):
                        continue
                    prova = bool(job.get("continue-on-error") or passo.get("continue-on-error"))
                    invocazioni.append({"workflow": f.name, "job": nome_job, "python": python,
                                        "canale": "testing" if prova else "stable",
                                        "passo": passo.get("name", ""), "comando": comando,
                                        **_bersaglio(comando)})
    # Un'esecuzione della suite è un job: le metà complementari (`-m X` e
    # `-m "not X"`) la compongono, due selezioni uguali la ripetono.
    esecuzioni: dict[tuple, list[str]] = {}
    for i in invocazioni:
        if i["suite_intera"]:
            esecuzioni.setdefault((i["workflow"], i["python"], i["job"]), []).append(i["marcatore"])
    doppioni, viste = [], {}
    for (flusso, python, job), marcatori in sorted(esecuzioni.items()):
        interi = _interi(marcatori)
        # la suite intera accanto a un'altra selezione, o la stessa selezione due volte
        if len(interi) > 1 and ("" in interi or len(set(interi)) < len(interi)):
            doppioni.append(f"{flusso}: il job {job} esegue la suite {len(interi)} volte")
        chiave = (flusso, python, tuple(interi))
        if chiave in viste:
            doppioni.append(f"{flusso}: i job {viste[chiave]} e {job} eseguono la stessa suite "
                            f"su Python {python or '?'}")
        viste.setdefault(chiave, job)
    return {"invocazioni": invocazioni, "esecuzioni_della_suite": len(esecuzioni),
            "doppioni": doppioni, "perche": _perche(invocazioni, inneschi)}


def _perche(invocazioni: list[dict], inneschi: dict[str, str]) -> list[str]:
    """Per ogni esecuzione della suite, che cosa la distingue dalle altre."""
    jobs: dict[tuple, list[dict]] = {}
    for i in invocazioni:
        if i["suite_intera"]:
            jobs.setdefault((i["workflow"], i["job"]), []).append(i)
    principale = next((v[0] for v in jobs.values() if v[0]["canale"] == "stable"), None)
    righe = []
    for (flusso, job), lista in jobs.items():
        primo, parti = lista[0], []
        if len(lista) > 1 and _interi([i["marcatore"] for i in lista]) == [""]:
            parti.append(f"{len(lista)} comandi che sono due metà di una suite sola"
                         + (", la prima in parallelo" if lista[0]["parallelo"] else ""))
        if principale and primo["python"] != principale["python"]:
            parti.append(f"prova su Python {primo['python']} ({primo['canale']})")
        if principale and flusso != principale["workflow"]:
            parti.append(f"altro workflow, che parte su: {inneschi.get(flusso) or '?'}")
        righe.append(f"perché {flusso} · {job}: {'; '.join(parti) or 'è l’esecuzione principale'}")
    return righe


def _interi(marcatori: list[str]) -> list[str]:
    """Le selezioni di un job, con ogni coppia complementare ridotta a «» (la suite intera)."""
    resto, interi = list(marcatori), []
    while resto:
        m = resto.pop(0)
        opposto = m[4:] if m.startswith("not ") else f"not {m}"
        if m and opposto in resto:
            resto.remove(opposto)
            m = ""
        interi.append(m)
    return interi


def motivi(analisi: dict) -> list[str]:
    """Una riga per invocazione: dove gira, in che canale, che cosa esegue."""
    righe = []
    for i in analisi["invocazioni"]:
        cosa = "la suite" if i["suite_intera"] else " ".join(i["percorsi"]) or "selezione propria"
        parte = f", solo «{i['marcatore']}»" if i["marcatore"] else ""
        modo = ", in parallelo" if i["parallelo"] else ""
        righe.append(f"{i['workflow']} · {i['job']} · Python {i['python'] or '?'} · "
                     f"{i['canale']}: {cosa}{parte}{modo}")
    return righe + analisi["perche"]


# ── il run ─────────────────────────────────────────────────────────────────

def _secondi(da: str | None, a: str | None) -> int | None:
    if not da or not a:
        return None
    f = lambda t: datetime.fromisoformat(t.replace("Z", "+00:00"))  # noqa: E731
    return int((f(a) - f(da)).total_seconds())


def _leggi_log(log: str) -> dict:
    esiti = {"passed": 0, "failed": 0, "skipped": 0}
    durata, ruff, installati = 0.0, None, {}
    gruppo, parallelo, riassunti = "", False, 0
    for grezza in log.splitlines():
        riga = RE_ORA.sub("", RE_ANSI.sub("", grezza.lstrip("\ufeff")))
        if riga.startswith("##[group]Run "):
            gruppo = riga[len("##[group]Run "):]
            if gruppo.startswith("ruff check"):
                ruff = ruff or 0
            if RE_PYTEST.match(gruppo) and " -n " in f"{gruppo} ":
                parallelo = True
            continue
        if m := RE_INSTALLATO.match(riga):
            installati[_norma(m[1])] = m[2]
        if gruppo.startswith("ruff check") and riga.startswith("##[error]") \
                and "Process completed" not in riga:
            ruff += 1
        if "pytest" in gruppo and (d := RE_DURATA.search(riga)) and RE_ESITO.search(riga):
            riassunti += 1
            durata += float(d[1])
            for n, nome in RE_ESITO.findall(riga):
                esiti["failed" if nome.startswith("error") else nome] += int(n)
    prove = {**esiti, "totale": sum(esiti.values())} if riassunti else None
    return {"prove": prove, "secondi_dichiarati_da_pytest": round(durata, 2) if riassunti else None,
            "parallelo": parallelo, "rilievi_ruff": ruff, "installati": installati}


def _norma(nome: str) -> str:
    return re.sub(r"[-_.]+", "-", nome).lower()


def fissati(testo: str) -> dict[str, str]:
    return {_norma(m[1]): m[2] for r in testo.splitlines() if (m := RE_FISSATO.match(r.strip()))}


def misura(grezzo: dict) -> dict:
    """Dal grezzo (run, job, log del job principale, versioni fissate) alla misura."""
    jobs = grezzo["jobs"]
    principale = next((j for j in jobs if j["name"] == JOB_PRINCIPALE), None)
    passi = {p["name"]: _secondi(p.get("started_at"), p.get("completed_at"))
             for p in (principale or {}).get("steps", []) if p.get("conclusion") != "skipped"}
    log = _leggi_log(grezzo["log"]) if grezzo.get("log") else None
    fuori = None
    if log and log["installati"] and grezzo.get("requisiti") is not None:
        fuori = {n: {"attesa": v, "installata": log["installati"][n]}
                 for n, v in sorted((_norma(k), v) for k, v in grezzo["requisiti"].items())
                 if n in log["installati"] and log["installati"][n] != v}
    return {"run": grezzo["run"]["id"], "commit": grezzo["run"]["head_sha"],
            "creato": grezzo["run"]["created_at"],
            "conclusione": principale and principale.get("conclusion"),
            "job": {j["name"]: _secondi(j.get("started_at"), j.get("completed_at")) for j in jobs},
            "passi": passi,
            "prove": log and log["prove"],
            "secondi_dichiarati_da_pytest": log and log["secondi_dichiarati_da_pytest"],
            "parallelo": log["parallelo"] if log else None,
            "rilievi_ruff": log and log["rilievi_ruff"],
            "fuori_versione": fuori}


def _passo_pytest(m: dict) -> int | None:
    return next((v for k, v in m["passi"].items() if k.startswith(PASSO_PYTEST)), None)


def confronta(prima: dict, dopo: dict) -> dict:
    """Tempo del passo pytest = prove × secondi per prova: quale dei due è cambiato."""
    t0, t1 = _passo_pytest(prima), _passo_pytest(dopo)
    n0, n1 = (prima.get("prove") or {}).get("totale"), (dopo.get("prove") or {}).get("totale")
    if not all((t0, t1, n0, n1)):
        return {"avviso": "non confrontabili: manca il tempo del passo o il numero delle prove"}
    esito = {"rapporto_tempo": round(t1 / t0, 2), "rapporto_prove": round(n1 / n0, 2),
             "rapporto_secondi_per_prova": round((t1 / n1) / (t0 / n0), 2),
             "secondi_per_prova": [round(t0 / n0, 3), round(t1 / n1, 3)]}
    if prima.get("parallelo") != dopo.get("parallelo"):
        esito["avviso"] = "uno solo dei due run è in parallelo: i secondi per prova non si confrontano"
    if "failure" in (prima.get("conclusione"), dopo.get("conclusione")):
        esito["avviso"] = "un run è rosso: le prove contate possono essere una parte sola"
    return esito


def scarica(run_id: int, repo: str) -> dict:
    """Il grezzo di un run, dall'API REST. Il log scaduto o le versioni assenti sono `None`."""
    base = f"repos/{repo}/actions"
    run = gh.api(f"{base}/runs/{run_id}")
    jobs = gh.api(f"{base}/runs/{run_id}/jobs?per_page=100")["jobs"]
    log = requisiti = None
    for j in jobs:
        if j["name"] == JOB_PRINCIPALE:
            try:
                log = gh.esegui("api", f"{base}/jobs/{j['id']}/logs")
            except gh.GhError as e:
                print(f"misura_piattaforma: log non leggibile ({e})", file=sys.stderr)
    testi = [subprocess.run(["git", "show", f"{run['head_sha']}:{f}"], cwd=RADICE,  # nosemgrep
                            capture_output=True, text=True) for f in REQUISITI]
    if all(t.returncode == 0 for t in testi):
        requisiti = fissati("\n".join(t.stdout for t in testi))
    else:
        print(f"misura_piattaforma: il commit {run['head_sha'][:8]} non è nel clone", file=sys.stderr)
    return {"run": {k: run[k] for k in ("id", "head_sha", "created_at")},
            "jobs": jobs, "log": log, "requisiti": requisiti}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("run_id", nargs="?", type=int, help="il run di ci.yml da misurare")
    ap.add_argument("--check", action="store_true", help="i workflow: quante volte gira la suite e perché")
    ap.add_argument("--da-file", type=Path, help="il grezzo di un run già scaricato, al posto dell'API")
    ap.add_argument("--confronta", type=Path, help="la misura precedente (JSON di questo comando)")
    ap.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", "gsamuele78/RumblingStone"))
    a = ap.parse_args(argv)
    if sum((a.check, a.run_id is not None, a.da_file is not None)) != 1:
        ap.error("serve uno e uno solo fra RUN_ID, --da-file e --check")

    if a.check:
        analisi = analizza_workflow(RADICE / ".github" / "workflows")
        print("\n".join(motivi(analisi)))
        print(f"esecuzioni della suite: {analisi['esecuzioni_della_suite']} "
              f"(invocazioni di pytest: {len(analisi['invocazioni'])})")
        for d in analisi["doppioni"]:
            print(f"DOPPIONE: {d}")
        if not analisi["esecuzioni_della_suite"]:
            print("nessun workflow esegue scripts/tests")
            return 1
        return 1 if analisi["doppioni"] else 0

    try:
        precedente = json.loads(a.confronta.read_text(encoding="utf-8")) if a.confronta else None
        if a.da_file:
            grezzo = json.loads(a.da_file.read_text(encoding="utf-8"))
        else:
            grezzo = scarica(a.run_id, a.repo)
        m = misura(grezzo)
        if precedente is not None:
            m["confronto"] = confronta(precedente, m)
    except gh.GhError as e:
        print(f"misura_piattaforma: {e}", file=sys.stderr)
        return 3
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        ap.error(f"file di ingresso illeggibile o di un'altra forma ({type(e).__name__}: {e})")
    print(json.dumps(m, ensure_ascii=False, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
