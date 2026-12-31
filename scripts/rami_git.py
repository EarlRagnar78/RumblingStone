#!/usr/bin/env python3
"""Scrive il --git della sveglia: i rami delle PR aperte, letti con `gh api` (solo REST).

Uso: python3 -I rami_git.py [--repo gsamuele78/RumblingStone] [--copia DIR] > git-HHMM.json
Con --copia ricopia in DIR il piano master e la memoria storica di questo checkout, che la sveglia legge
con --piano e --memoria-storica: una copia vecchia di un giro le fa proporre nodi già su main.
Per ogni PR aperta: head_ref, draft, ci (SUCCESS, PENDING, FAILURE, SALTATI), ultimo_commit,
avanti_di e indietro_di rispetto a main, mergeable_state (clean, blocked, behind, dirty, unknown),
title, url e nodi (i «Nodo: R-nnn» del corpo, che la sveglia non riusa
per un nodo nuovo). Nessun dato personale. SALTATI: tutti i check finiti, nessuno verde (solo skipped o
neutral): non è una CI verde, è una CI che non è girata.
"""
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # con -I la cartella dello script non è nel path
from dmcore import gh as _gh  # noqa: E402

# la riga «Nodo: R-nnn» da sola, nella forma di piano_ripresa.py (hook del push): il nodo che la PR prenota.
# Solo id R-nnn: con un id_nodo_regex diverso nella sveglia questo campo resta vuoto.
RE_NODO = re.compile(r"(?m)^[ \t]*Nodo:[ \t]*(R-\d+)[ \t]*\r?$")


def gh(percorso):
    try:
        return _gh.api(percorso)
    except _gh.GhError as e:
        raise SystemExit(f"gh api {percorso}: {e}")


def gh_pagine(percorso):
    """Tutte le pagine di un elenco (`--paginate --slurp`): oltre i 100 elementi
    una PR o un check rosso non deve sparire dal giro. Restituisce l'elenco delle pagine."""
    try:
        return _gh.api_args(["--paginate", "--slurp", percorso])
    except _gh.GhError as e:
        raise SystemExit(f"gh api {percorso}: {e}")


def ultimi_per_nome(runs):
    """Per ogni check tiene solo l'ultimo run della testa: un job rilanciato
    (evento edited, nuovo workflow run sullo stesso SHA) lascia i run vecchi."""
    ultimi = {}
    for x in runs:
        k = (x.get("app", {}).get("id"), x["name"])
        # un rilancio in coda non ha ancora started_at ed è il più recente
        chiave = (x.get("started_at") or "\uffff", x["id"])
        if k not in ultimi or chiave > ultimi[k][0]:
            ultimi[k] = (chiave, x)
    return [v[1] for v in ultimi.values()]


def ci(repo, sha):
    pagine = gh_pagine(f"repos/{repo}/commits/{sha}/check-runs?per_page=100")
    runs = ultimi_per_nome([x for pg in pagine for x in pg.get("check_runs", [])])
    if not runs:
        return "PENDING"
    if any(x["status"] != "completed" for x in runs):
        return "PENDING"
    if any(x["conclusion"] not in ("success", "skipped", "neutral") for x in runs):
        return "FAILURE"
    if not any(x["conclusion"] == "success" for x in runs):
        return "SALTATI"
    return "SUCCESS"


COPIE = ("plans/PIANO-RIPRESA-ORCHESTRATA.md", "plans/MEMORIA-STORICA.md")


def copia(cartella, radice=Path(__file__).resolve().parents[1]):
    """Ricopia i due file che la sveglia legge da questo checkout, così com'è (niente fetch): il giro lo lancia
    da un checkout di main aggiornato. Scrive su stderr ramo e commit da cui copia; esce se manca un file."""
    cartella.mkdir(parents=True, exist_ok=True)
    try:
        da = subprocess.run(["git", "-C", str(radice), "log", "-1", "--format=%h %D"], capture_output=True,
                            text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        da = ""
    print(f"--copia da {radice} ({da or 'commit non leggibile'})", file=sys.stderr)
    for f in COPIE:
        sorgente = radice / f
        if not sorgente.is_file():
            raise SystemExit(f"--copia: manca {sorgente}")
        shutil.copyfile(sorgente, cartella / sorgente.name)
        print(f"copiato {f} in {cartella}", file=sys.stderr)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--repo", default="gsamuele78/RumblingStone")
    a.add_argument("--copia", type=Path, help="cartella dove ricopiare piano master e memoria storica")
    args = a.parse_args()
    repo = args.repo
    if args.copia:
        copia(args.copia)
    rami = []
    for p in [x for pg in gh_pagine(f"repos/{repo}/pulls?state=open&per_page=100") for x in pg]:
        sha = p["head"]["sha"]
        # la distanza si misura da main anche per una PR su un altro ramo: la sveglia
        # legge avanti_di 0 come «già tutto su main»
        cmp_ = gh(f"repos/{repo}/compare/main...{sha}")
        commit = gh(f"repos/{repo}/commits/{sha}")
        dettaglio = gh(f"repos/{repo}/pulls/{p['number']}")  # mergeable_state c'è solo qui, non nell'elenco
        rami.append({"pr": p["number"], "head_ref": p["head"]["ref"], "draft": p["draft"],
                     "ci": ci(repo, sha), "ultimo_commit": commit["commit"]["committer"]["date"],
                     "stato": cmp_["status"], "avanti_di": cmp_["ahead_by"],
                     "indietro_di": cmp_["behind_by"],
                     "mergeable_state": dettaglio.get("mergeable_state") or "unknown", "title": p["title"], "url": p["html_url"],
                     "nodi": RE_NODO.findall(p.get("body") or "")})
    json.dump({"rami": rami}, sys.stdout, ensure_ascii=False, indent=1)
    print()


if __name__ == "__main__":
    main()
