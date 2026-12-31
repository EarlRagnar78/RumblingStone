"""
config — configurazione del gruppo di campagna (`campaign/group.yaml`).

YAML semplice "chiave: valore", letto da PyYAML (R-301, ADR-0192: prima un
parser a mano). Esempio:

    # Gruppo attivo di questa working copy (piano AUTOMAZIONE §3)
    group: rumblingstone-dm-gianfranco

Il branch di canone corrispondente è `campaign-group-<group>` — lo stesso
schema di `scripts/new-campaign-group.sh` (Playbook §7).
"""

from __future__ import annotations

from pathlib import Path

import yaml

GROUP_FILE = Path("campaign") / "group.yaml"
BRANCH_PREFIX = "campaign-group-"


class ConfigError(RuntimeError):
    pass


def _leggi(path: Path) -> dict:
    """`group.yaml` letto da PyYAML (R-301): un dizionario, o ConfigError."""
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        raise ConfigError(f"{path}: YAML non valido: {e}") from e
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ConfigError(f"{path}: ci si aspetta chiavi e valori, non {type(data).__name__}")
    return data


def load_group(repo: Path) -> "str | None":
    """Nome del gruppo configurato, o None se group.yaml non esiste."""
    path = repo / GROUP_FILE
    if not path.exists():
        return None
    group = _leggi(path).get("group") or ""
    if not isinstance(group, str) or not group:
        raise ConfigError(f"{path}: chiave 'group' mancante o vuota")
    return group


def write_group(repo: Path, group: str) -> Path:
    path = repo / GROUP_FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "# Gruppo di campagna attivo in questa working copy.\n"
        "# Il canone vive sul branch campaign-group-<group> (ADR-0007;\n"
        "# vedi campaign/DM-CAMPAIGN-PLAYBOOK.md §7).\n"
        + yaml.safe_dump({"group": group}, default_flow_style=False),
        encoding="utf-8",
    )
    return path


def group_branch(group: str) -> str:
    return f"{BRANCH_PREFIX}{group}"
