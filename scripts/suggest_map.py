#!/usr/bin/env python3
"""
suggest_map.py — pick a tactical map template for a D&D 3.5 encounter.

Templates live in scripts/map_templates/*.yaml (human-readable, editable).
Each template contains: name, environment, type, size, legend, grid, notes.

Usage:
    python3 scripts/suggest_map.py --env forest
    python3 scripts/suggest_map.py --env cave --type boss-lair
    python3 scripts/suggest_map.py --list
    python3 scripts/suggest_map.py --name dragon-lair

Output is ready-to-print D&D 3.5 tactical grid (5ft squares, ASCII) with
legend and tactical notes. DM can copy into session prep.
"""
from __future__ import annotations
import sys, argparse
from pathlib import Path

import yaml

TEMPLATES_DIR = Path(__file__).resolve().parent / "map_templates"

def leggi_template(text: str) -> dict:
    """Un template di mappa: YAML letto da PyYAML (R-301, ADR-0192).

    Il blocco `grid: |` conserva l'a-capo finale dello standard: qui si toglie, perché
    `render` lo mette tra due recinti. Prima un parser a mano leggeva male le chiavi
    quotate di `legend` (`"#"` restava con le virgolette)."""
    out = yaml.safe_load(text) or {}
    if not isinstance(out, dict):
        raise ValueError("il template non è un dizionario YAML")
    if isinstance(out.get("grid"), str):
        out["grid"] = out["grid"].rstrip()
    return out

def load_templates() -> list[dict]:
    if not TEMPLATES_DIR.exists():
        return []
    out = []
    for p in sorted(TEMPLATES_DIR.glob("*.yaml")):
        try:
            d = leggi_template(p.read_text(encoding="utf-8"))
            d["_file"] = p.name
            d["_id"] = p.stem
            out.append(d)
        except Exception as e:
            print(f"[suggest_map] Failed to parse {p.name}: {e}", file=sys.stderr)
    return out

def match(t: dict, env: str|None, ttype: str|None) -> bool:
    if env and env != "any":
        te = (t.get("environment") or "").lower()
        if te not in ("any", env.lower()) and env.lower() not in te:
            return False
    if ttype:
        tt = (t.get("type") or "").lower()
        if ttype.lower() not in tt and tt not in ttype.lower():
            return False
    return True

def render(t: dict) -> str:
    out = []
    out.append(f"# Map: {t.get('name','?')}  (`{t.get('_id')}`)")
    out.append(f"**Environment**: {t.get('environment','?')}  |  **Type**: {t.get('type','?')}  |  **Size**: {t.get('size','?')}  (5ft squares)")
    out.append("")
    out.append("## Grid\n\n```")
    out.append(t.get("grid","") or "(missing grid)")
    out.append("```\n")
    legend = t.get("legend") or {}
    if isinstance(legend, dict) and legend:
        out.append("## Legend\n")
        for k, v in legend.items():
            out.append(f"- `{k}` — {v}")
        out.append("")
    notes = t.get("notes") or []
    if isinstance(notes, list) and notes:
        out.append("## Tactical notes\n")
        for n in notes:
            out.append(f"- {n}")
        out.append("")
    out.append(f"---\n*Source template: `scripts/map_templates/{t.get('_file')}` — edit or add new YAML files to extend.*")
    return "\n".join(out)

def main():
    ap = argparse.ArgumentParser(description="Suggest a tactical map template.")
    ap.add_argument("--env", default=None, help="Environment filter: forest, cave, urban, swamp, ruins, dungeon, underdark, any")
    ap.add_argument("--type", dest="ttype", default=None, help="Type filter: ambush, corridor, open, complex, chokepoint, scattered, street, large-room, tower-level, arena, boss-lair")
    ap.add_argument("--name", default=None, help="Exact template id (filename without .yaml)")
    ap.add_argument("--list", action="store_true", help="List available templates")
    args = ap.parse_args()

    templates = load_templates()
    if not templates:
        print(f"[suggest_map] No templates in {TEMPLATES_DIR}.", file=sys.stderr)
        return 2

    if args.list or (not args.env and not args.ttype and not args.name):
        print(f"# Map templates available ({len(templates)})\n")
        print("| ID | Name | Environment | Type | Size |")
        print("|---|---|---|---|---|")
        for t in templates:
            print(f"| `{t['_id']}` | {t.get('name','?')} | {t.get('environment','?')} | {t.get('type','?')} | {t.get('size','?')} |")
        print("\nUsage: `python3 scripts/suggest_map.py --name <id>` or `--env <env>`.")
        return 0

    if args.name:
        hit = next((t for t in templates if t["_id"] == args.name), None)
        if not hit:
            print(f"[suggest_map] No template named '{args.name}'. Use --list.", file=sys.stderr)
            return 3
        print(render(hit)); return 0

    matches = [t for t in templates if match(t, args.env, args.ttype)]
    if not matches:
        print(f"[suggest_map] No templates match env='{args.env}' type='{args.ttype}'.", file=sys.stderr)
        return 4
    for t in matches:
        print(render(t)); print("\n")
    return 0

if __name__ == "__main__":
    sys.exit(main())
