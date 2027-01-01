"""Plugin «github» (R-317): i tool che parlano con GitHub, dal manifest.

Il plugin non esegue niente da solo: i suoi tool sono quelli del manifest, e l'esecutore
(`dmcore.esecutore`) li lancia con le sue difese. Qui sta solo il controllo di salute.
"""
from __future__ import annotations

import json
from pathlib import Path

MANIFEST = Path(__file__).resolve().parents[2] / "scripts" / "tools.manifest.json"
STRUMENTI = ("milestone_pr", "milestone_pronte", "piano_corse", "rami_git", "release_notes", "lavoro_in_corso", "registro_versioni", "distribuzione_dry_run", "distribuzione_allinea")


def dm_verifica():
    """Ogni tool dichiarato esiste nel manifest e il suo script c'è."""
    esiti = []
    dati = {t["id"]: t for t in json.loads(MANIFEST.read_text(encoding="utf-8"))["tools"]}
    for nome in STRUMENTI:
        t = dati.get(nome)
        if t is None:
            esiti.append({"controllo": f"github.{nome}", "stato": "errore",
                          "motivo": f"«{nome}» non è nel manifest dei tool", "luogo": "scripts/tools.manifest.json"})
            continue
        script = Path(t["path"])
        if not script.is_absolute():
            script = MANIFEST.parents[1] / script
        esiti.append({"controllo": f"github.{nome}", "stato": "ok" if script.is_file() else "errore",
                      "motivo": "tool e script presenti" if script.is_file() else f"manca {t['path']}",
                      "luogo": t["path"]})
    return esiti
