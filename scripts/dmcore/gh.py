"""gh — l'unico punto da cui gli script del DM chiamano `gh api` (R-303, ADR-0192).

Prima ogni script lanciava `subprocess.run(["gh", "api", ...])` a modo suo: chi con
timeout e chi senza, chi con la paginazione e chi no, chi alzava RuntimeError e chi
SystemExit. Qui la forma è una: `api(percorso)` restituisce il JSON, `api(percorso,
paginate=True)` tutte le pagine (una lista unica, anche con `--slurp`), e ogni guasto è
una `GhError` col messaggio di `gh`. Solo REST (`gh api` senza GraphQL), solo stdlib.
"""
from __future__ import annotations

import json
import os
import subprocess

TIMEOUT = 60


class GhError(RuntimeError):
    """`gh api` è uscito con un errore, non c'è `gh`, o non ha risposto in tempo."""


def _lancia(cmd: list[str], etichetta: str, token: str | None, timeout: int, input: str | None,
            cwd: "str | os.PathLike | None" = None) -> str:
    env = {**os.environ, "GH_TOKEN": token} if token else None
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, input=input, env=env, cwd=cwd)  # nosemgrep: python.lang.security.audit.dangerous-subprocess-use-audit
    except FileNotFoundError as e:
        raise GhError("gh non è installato") from e
    except subprocess.TimeoutExpired as e:
        raise GhError(f"gh api {etichetta}: nessuna risposta in {timeout} s") from e
    if r.returncode:
        raise GhError(r.stderr.strip()[:300] or f"gh api {etichetta}: uscita {r.returncode}")
    return r.stdout


def _json(testo: str, etichetta: str):
    if not testo.strip():
        return None
    try:
        return json.loads(testo)
    except json.JSONDecodeError as e:
        raise GhError(f"gh api {etichetta}: la risposta non è JSON") from e


def api_args(args: list[str], *, corpo: dict | None = None, token: str | None = None, timeout: int = 90):
    """`gh api <args>` con le opzioni già in lista (`["-X", "POST", "repos/x/y/z"]`), per le
    scritture: `corpo` va in JSON su stdin con `--input -`. Risposta vuota: `{}`."""
    cmd = ["gh", "api", *args, *(["--input", "-"] if corpo is not None else [])]
    etichetta = args[0] if args and not args[0].startswith("-") else (args[-1] if args else "")
    out = _lancia(cmd, etichetta, token, timeout, json.dumps(corpo) if corpo is not None else None)
    dati = _json(out, etichetta)
    return {} if dati is None else dati


def esegui(*args: str, ingresso: str | None = None, token: str | None = None,
           timeout: int = TIMEOUT, cwd: "str | os.PathLike | None" = None) -> str:
    """`gh <args>` e il suo stdout come testo (per i comandi con `-f`, `-H` o una risposta che
    non è JSON, come un file in forma grezza). Un guasto è una `GhError`."""
    return _lancia(["gh", *args], " ".join(args[:2]), token, timeout, ingresso, cwd)


def api(percorso: str, *, paginate: bool = False, token: str | None = None,
        timeout: int = TIMEOUT, input: str | None = None, metodo: str | None = None,
        cwd: "str | os.PathLike | None" = None):
    """Il JSON di `gh api <percorso>`.

    `paginate=True` legge tutte le pagine e le unisce in una lista (`--paginate --slurp`,
    le pagine che sono liste si appiattiscono). `token` va in `GH_TOKEN` per questa sola
    chiamata. `input` è il corpo JSON per una scrittura, con `metodo`."""
    cmd = ["gh", "api"]
    if paginate:
        cmd += ["--paginate", "--slurp"]
    if metodo:
        cmd += ["-X", metodo]
    if input is not None:
        cmd += ["--input", "-"]
    cmd.append(percorso)
    dati = _json(_lancia(cmd, percorso, token, timeout, input, cwd), percorso)
    if paginate and isinstance(dati, list):
        piatta: list = []
        for pagina in dati:
            piatta.extend(pagina if isinstance(pagina, list) else [pagina])
        return piatta
    return dati
