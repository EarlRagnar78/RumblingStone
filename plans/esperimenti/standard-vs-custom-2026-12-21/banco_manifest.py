#!/usr/bin/env python3
"""R-302: il manifest dei tool con difetti iniettati. Quanti ne prende `tools_manifest.validate`?

    python3 plans/esperimenti/standard-vs-custom-2026-12-21/banco_manifest.py [--json]

Parte da una copia del primo tool del manifest, ci inietta un difetto alla volta e conta
quante volte `validate` lo segnala. Il numero non deve scendere (criterio di R-302).
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))
import tools_manifest as tm  # noqa: E402

DIFETTI = {
    "manca un campo obbligatorio (summary)": lambda t: t.pop("summary"),
    "id fuori pattern": lambda t: t.update(id="ID Con Spazi"),
    "category fuori enum": lambda t: t.update(category="Z-inesistente"),
    "language fuori enum": lambda t: t.update(language="cobol"),
    "stability fuori enum": lambda t: t.update(stability="rotto"),
    "stdlib_only non booleano": lambda t: t.update(stdlib_only="si"),
    "idempotent non booleano": lambda t: t.update(idempotent=1),
    "use_case senza punto interrogativo": lambda t: t.update(use_case="Una frase lunga abbastanza ma senza domanda"),
    "use_case troppo corto": lambda t: t.update(use_case="Come?"),
    "use_case uguale al summary": lambda t: t.update(use_case=t["summary"] + "?", summary=t["summary"] + "?"),
    "arg con type fuori enum": lambda t: t["args"].append({"name": "--x", "type": "boh", "required": False, "desc": "x"}) or t,
    "arg senza desc": lambda t: t["args"].append({"name": "--x", "type": "str", "required": False}) or t,
    "input con kind fuori enum": lambda t: t.update(inputs=[{"path": "x", "kind": "boh", "required": True}]),
    "output con kind fuori enum": lambda t: t.update(outputs=[{"path": "x", "kind": "boh", "overwrites": False, "generated_header": False}]),
    "determinism senza deterministic": lambda t: t.update(determinism={}),
    "side_effects incompleto": lambda t: t.update(side_effects={"network": False}),
    "sistema non nella forma": lambda t: t.update(sistema={"capacita": []}),
    "sistema con nome sbagliato": lambda t: t.update(sistema={"capacita": ["MaiuscoloSbagliato"]}),
    "path inesistente": lambda t: t.update(path="scripts/non_esiste_davvero.py"),
    "campo sconosciuto (additionalProperties)": lambda t: t.update(campo_inventato=1),
    "exit_codes con chiave non numerica": lambda t: t.update(exit_codes={"zero": "ok"}),
    "args non è una lista": lambda t: t.update(args="--x"),
}


def conta() -> dict:
    manifest = tm.load_manifest()
    schema = tm._load_json(tm.SCHEMA)
    base = copy.deepcopy(manifest["tools"][0])
    base_err = tm.validate({"tools": [base]}, schema)
    presi, persi = [], []
    for nome, mut in DIFETTI.items():
        t = copy.deepcopy(base)
        mut(t)
        try:
            err = tm.validate({"tools": [t]}, schema)
        except Exception as e:                      # un crash non è una segnalazione ordinata
            err = []
            nome = f"{nome} [crash: {type(e).__name__}]"
        (presi if err else persi).append(nome)
    return {"base_pulita": not base_err, "difetti": len(DIFETTI), "presi": len(presi), "persi": persi}


if __name__ == "__main__":
    r = conta()
    print(json.dumps(r, ensure_ascii=False, indent=None if "--json" in sys.argv else 2))
