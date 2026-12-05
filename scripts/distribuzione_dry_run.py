#!/usr/bin/env python3
"""Prova a secco della distribuzione su EarlRagnar78 (R-138, ADR-0162). Non scrive nulla.

Legge il repo di distribuzione con il token dell'App e riporta: se auto-merge e
squash sono attivi, se il ramo main ha le regole (PR obbligatoria, niente force
push), quanti commit e file separano i due alberi. Esce 1 se una condizione manca.
Solo stdlib e `git`/`gh` già presenti sul runner.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import subprocess
import sys

DEST = "EarlRagnar78/Rumblingstone"


def _run(cmd: list[str], cwd: str | None = None, env: dict | None = None) -> str:
    # i comandi sono liste costruite qui, mai testo dell'utente
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env, timeout=120)  # nosemgrep: python.lang.security.audit.dangerous-subprocess-use-audit
    if r.returncode:
        raise RuntimeError(f"{' '.join(cmd[:3])}…: {r.stderr.strip()[:300]}")
    return r.stdout


def impostazioni(repo: dict) -> list[str]:
    """Le condizioni di merge del repo di distribuzione; vuota se tutto è a posto."""
    mancano = []
    if not repo.get("allow_auto_merge"):
        mancano.append("auto-merge spento")
    if not repo.get("allow_squash_merge"):
        mancano.append("squash spento")
    return mancano


def regole_main(regole: list[dict]) -> list[str]:
    """`regole` è la risposta di rules/branches/main: servono PR obbligatoria e niente force push."""
    tipi = {r.get("type") for r in regole}
    mancano = []
    if "pull_request" not in tipi:
        mancano.append("PR obbligatoria assente su main")
    if "non_fast_forward" not in tipi:
        mancano.append("force push non bloccato su main")
    return mancano


def _env_git(token: str) -> dict:
    """Ambiente per `git` con l'intestazione di autenticazione: il token non entra nell'URL né in argv."""
    basic = base64.b64encode(f"x-access-token:{token}".encode()).decode()
    return {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": "http.https://github.com/.extraheader",
            "GIT_CONFIG_VALUE_0": f"AUTHORIZATION: basic {basic}"}


def divergenza(dest_url: str, cartella: str = ".", env: dict | None = None) -> dict:
    """Commit e file che separano il repo corrente dal main di destinazione (solo lettura)."""
    _run(["git", "fetch", "--quiet", "--no-tags", dest_url, "main"], cartella, env)
    da_noi = int(_run(["git", "rev-list", "--count", "FETCH_HEAD..HEAD"], cartella))
    da_loro = int(_run(["git", "rev-list", "--count", "HEAD..FETCH_HEAD"], cartella))
    stat = _run(["git", "diff", "--shortstat", "FETCH_HEAD", "HEAD"], cartella).strip()
    nomi = [n for n in _run(["git", "diff", "--name-only", "FETCH_HEAD", "HEAD"], cartella).split("\n") if n]
    return {"commit_nostri": da_noi, "commit_loro": da_loro, "file_diversi": len(nomi), "stat": stat, "primi_file": nomi[:20]}


def _gh(path: str, token: str):
    r = subprocess.run(["gh", "api", path], capture_output=True, text=True, env={**os.environ, "GH_TOKEN": token}, timeout=60)  # nosemgrep: python.lang.security.audit.dangerous-subprocess-use-audit
    if r.returncode:
        raise RuntimeError(f"gh api {path}: {r.stderr.strip()[:200]}")
    return json.loads(r.stdout)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dest", default=DEST)
    ap.add_argument("--token", default=None, help="sconsigliato: su argv si vede nei processi; meglio la variabile DISTRIB_TOKEN")
    a = ap.parse_args(argv)
    token = a.token or os.environ.get("DISTRIB_TOKEN", "")
    if not token:
        print("manca il token: variabile DISTRIB_TOKEN", file=sys.stderr)
        return 2
    out: dict = {"destinazione": a.dest, "scrive": False}
    problemi: list[str] = []
    try:
        repo = _gh(f"repos/{a.dest}", token)
        out["impostazioni"] = {k: repo.get(k) for k in ("allow_auto_merge", "allow_squash_merge", "default_branch", "private")}
        problemi += impostazioni(repo)
        regole = _gh(f"repos/{a.dest}/rules/branches/main", token)
        out["regole_main"] = [r.get("type") for r in regole]
        problemi += regole_main(regole)
        out["divergenza"] = divergenza(f"https://github.com/{a.dest}.git", env=_env_git(token))
    except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as e:
        problemi.append(f"lettura fallita: {str(e)[:200].replace(token, '***')}")
    out["problemi"] = problemi
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 1 if problemi else 0


if __name__ == "__main__":
    sys.exit(main())
