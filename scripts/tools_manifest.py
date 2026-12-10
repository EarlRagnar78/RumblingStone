#!/usr/bin/env python3
"""
tools_manifest.py — fonte di verita' -> artefatti derivati per i tool del repo.

La fonte di verita' e' ``scripts/tools.manifest.json`` (un array di descrittori
conformi a ``scripts/schemas/tool_manifest.schema.json``). Questo script:

  * VALIDA il manifest contro lo schema (subset pragmatico, stdlib-only) e
    verifica che ogni script del repo sia coperto (nessun tool "orfano");
  * GENERA gli artefatti che consumano altri tool/umani:
      - ``docs/tools/registry.json``   (registro machine-readable, ordinato)
      - ``docs/tools/README.md``       (tabelle categorizzate, leggibili)
      - ``docs/tools/mcp-tools.json``  (vista in stile MCP tool-definitions)

Uso:
    python3 scripts/tools_manifest.py --check       # gate CI (non scrive)
    python3 scripts/tools_manifest.py --emit-all    # rigenera tutti gli artefatti
    python3 scripts/tools_manifest.py --render-md    # solo docs/tools/README.md
    python3 scripts/tools_manifest.py --emit-mcp     # solo docs/tools/mcp-tools.json

Exit code (convenzione repo — vedi docs/reference/TOOL-AUTHORING-STANDARD.md):
    0 = ok
    1 = manifest non conforme / drift rilevato (--check)
    2 = errore d'uso

Dipendenze: solo stdlib (implementazione di riferimento dello standard).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "scripts"
MANIFEST = SCRIPTS / "tools.manifest.json"
SCHEMA = SCRIPTS / "schemas" / "tool_manifest.schema.json"
OUT_DIR = REPO / "docs" / "tools"

GEN_HEADER_MD = (
    "<!-- AUTO-GENERATO da scripts/tools_manifest.py — non modificare a mano.\n"
    "     Fonte: scripts/tools.manifest.json. Rigenera: "
    "python3 scripts/tools_manifest.py --emit-all -->\n"
)

CATEGORY_TITLES = {
    "A-session-prep": "A · Session Prep (incontri · mappe · tesoro)",
    "B-maps-pipeline": "B · Maps Pipeline (render · import · export · validate)",
    "C-post-session-canon": "C · Post-Session Canon (XP · state.md · branch)",
    "D-materials": "D · Materiali giocatore / DM (Homebrewery V3)",
    "E-bestiary-catalog": "E · Bestiario / Catalogo mostri",
    "F-skill-pipeline": "F · Pipeline skill multi-agente",
    "G-orchestration-governance": "G · Orchestrazione & Governance",
    "H-local-infra": "H · Infrastruttura locale (opt-in)",
    "I-converters": "I · Convertitori di contenuto",
    "J-data-assets": "J · Dati & Schemi",
    "lib": "Librerie (non-CLI)",
    "tests": "Test",
}
CATEGORY_ORDER = list(CATEGORY_TITLES.keys())


# --------------------------------------------------------------------------- #
# Caricamento
# --------------------------------------------------------------------------- #
def _load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        print(f"[tools_manifest] file mancante: {path}", file=sys.stderr)
        raise SystemExit(2)
    except json.JSONDecodeError as e:
        print(f"[tools_manifest] JSON non valido in {path}: {e}", file=sys.stderr)
        raise SystemExit(2)


def load_manifest():
    data = _load_json(MANIFEST)
    if not isinstance(data, dict) or "tools" not in data:
        print("[tools_manifest] manifest privo della chiave 'tools'", file=sys.stderr)
        raise SystemExit(2)
    return data


def _enum(schema: dict, *path: str):
    """Estrae una lista enum annidata dallo schema (mantiene gli enum in sync)."""
    node = schema.get("properties", {})
    for i, key in enumerate(path):
        node = node.get(key, {})
        if i < len(path) - 1:
            # scendi in items/properties a seconda della struttura
            if "items" in node:
                node = node["items"].get("properties", {})
            else:
                node = node.get("properties", {})
    return node.get("enum")


# --------------------------------------------------------------------------- #
# Validazione (subset pragmatico dello JSON Schema, stdlib-only)
# --------------------------------------------------------------------------- #
def validate(manifest: dict, schema: dict) -> list[str]:
    errors: list[str] = []
    required = schema.get("required", [])
    cat_enum = schema["properties"]["category"]["enum"]
    lang_enum = schema["properties"]["language"]["enum"]
    stab_enum = schema["properties"]["stability"]["enum"]
    arg_type_enum = schema["properties"]["args"]["items"]["properties"]["type"]["enum"]
    in_kind_enum = schema["properties"]["inputs"]["items"]["properties"]["kind"]["enum"]
    out_kind_enum = schema["properties"]["outputs"]["items"]["properties"]["kind"]["enum"]
    id_pat = re.compile(schema["properties"]["id"]["pattern"])

    seen_ids: set[str] = set()
    for i, t in enumerate(manifest["tools"]):
        tid = t.get("id", f"<voce #{i}>")
        for field in required:
            if field not in t:
                errors.append(f"{tid}: campo obbligatorio mancante '{field}'")
        if "id" in t:
            if not id_pat.match(t["id"]):
                errors.append(f"{tid}: id non conforme al pattern")
            if t["id"] in seen_ids:
                errors.append(f"{tid}: id duplicato")
            seen_ids.add(t["id"])
        if t.get("category") not in cat_enum:
            errors.append(f"{tid}: category '{t.get('category')}' fuori enum")
        if t.get("language") not in lang_enum:
            errors.append(f"{tid}: language '{t.get('language')}' fuori enum")
        if t.get("stability") not in stab_enum:
            errors.append(f"{tid}: stability '{t.get('stability')}' fuori enum")
        for b in ("stdlib_only", "idempotent"):
            if b in t and not isinstance(t[b], bool):
                errors.append(f"{tid}: '{b}' deve essere booleano")
        # use_case: la domanda a cui il tool risponde (lotto C di
        # PIANO-QUALITA-DEL-CODICE). Un campo obbligatorio che si puo' riempire
        # copiando il summary non serve a niente, quindi qui si controlla che
        # sia una domanda e che non sia il summary.
        uc = t.get("use_case")
        if isinstance(uc, str):
            if "?" not in uc:
                errors.append(f"{tid}: use_case non e' una domanda (manca il punto interrogativo)")
            if len(uc.strip()) < 20:
                errors.append(f"{tid}: use_case troppo corto per dire qualcosa")
            if uc.strip() == (t.get("summary") or "").strip():
                errors.append(f"{tid}: use_case e' una copia del summary")
        elif "use_case" in t:
            errors.append(f"{tid}: use_case deve essere una stringa")
        # args
        for a in t.get("args", []):
            if a.get("type") not in arg_type_enum:
                errors.append(f"{tid}: arg '{a.get('name')}' type '{a.get('type')}' fuori enum")
            for f in ("name", "type", "required", "desc"):
                if f not in a:
                    errors.append(f"{tid}: arg '{a.get('name')}' privo di '{f}'")
        # inputs / outputs
        for inp in t.get("inputs", []):
            if inp.get("kind") not in in_kind_enum:
                errors.append(f"{tid}: input kind '{inp.get('kind')}' fuori enum")
        for out in t.get("outputs", []):
            if out.get("kind") not in out_kind_enum:
                errors.append(f"{tid}: output kind '{out.get('kind')}' fuori enum")
        # blocchi obbligatori annidati
        det = t.get("determinism")
        if not isinstance(det, dict) or "deterministic" not in det:
            errors.append(f"{tid}: 'determinism.deterministic' mancante")
        fx = t.get("side_effects")
        if not isinstance(fx, dict) or not {"writes_canon", "git_commit", "network"} <= set(fx or {}):
            errors.append(f"{tid}: 'side_effects' incompleto (servono writes_canon/git_commit/network)")
        # sistema: le capacità chieste ai plugin dei sistemi di gioco (ADR-0111).
        # Che ogni sistema attivo le dichiari lo verifica scripts/sistemi.py --check.
        if "sistema" in t:
            sis = t["sistema"]
            cap = sis.get("capacita") if isinstance(sis, dict) else None
            if not isinstance(cap, list) or not cap or set(sis) != {"capacita"}:
                errors.append(f"{tid}: 'sistema' deve essere {{\"capacita\": [...]}} non vuoto")
            elif any(not isinstance(c, str) or not re.fullmatch(r"[a-z_]+\.[a-z_]+", c) for c in cap):
                errors.append(f"{tid}: 'sistema.capacita' ha un nome non nella forma area.nome")
        # il file esiste?
        p = REPO / t.get("path", "")
        if t.get("path") and not p.exists():
            errors.append(f"{tid}: path inesistente '{t.get('path')}'")
    return errors


def coverage(manifest: dict) -> list[str]:
    """Verifica che ogni script eseguibile del repo sia nel manifest."""
    problems: list[str] = []
    covered = {t["path"] for t in manifest["tools"]}
    # script Python e shell sotto scripts/ (escludendo Old/, dmcore interni,
    # tests/, e questo stesso generatore che e' nel manifest)
    for p in sorted(SCRIPTS.glob("*.py")):
        rel = str(p.relative_to(REPO))
        if rel not in covered:
            problems.append(f"scoperto (nessun manifest): {rel}")
    for p in sorted(SCRIPTS.glob("*.sh")):
        rel = str(p.relative_to(REPO))
        if rel not in covered:
            problems.append(f"scoperto (nessun manifest): {rel}")
    return problems


WORKFLOWS = REPO / ".github" / "workflows"
REGISTRO_MISURE = REPO / "plans" / "eval" / "componenti.json"

#: Verificatori che restano fuori da ogni workflow e dal registro delle misure,
#: con la ragione. Una riga qui è una scelta: si scrive il perché, o lo strumento
#: entra in CI. Oggi è vuota: ogni verificatore in coda è un lavoro aperto, non
#: un'eccezione (ADR-0124, ADR-0099).
ESENTI_CI: dict[str, str] = {
    "scripts/misura_contesto.py": "serve la tabella di /context di un thread vero (claude -p): su un runner di CI non c'è e un file finto misurerebbe il finto",
    "scripts/contenuti_nei_rami.py": "giudica i rami vivi di origin (--fetch), che cambiano ogni ora: in CI darebbe un esito che non dipende dalla PR; oggi esce 1 su un ramo reale",
    "scripts/build_oggetti_cc0.py": "le tessere degli oggetti non sono ancora fatte: --check esce 0 senza misurare niente, una prova finta; si lancia quando ci sono",
    "scripts/misura_ripetizioni_frasi.py": "serve sentence-transformers (canale unstable, ADR-0099): il pacchetto non è in requirements-dev e il job non lo installa",
}


def e_verificatore(t: dict) -> bool:
    """Un verificatore è uno script che dà un esito (`--check`) o che dichiara
    il suo canale testing o stable: è una misura, e una misura che nessun
    passo esegue non misura niente. Il perimetro è Python: un `.sh` non è
    classificato qui (limite dichiarato, nessun verificatore shell nel manifest).
    `--check` si cerca nell'invocazione e negli argomenti dichiarati."""
    if t.get("language") != "python" or not str(t.get("path", "")).endswith(".py"):
        return False
    summ = (t.get("summary") or "").lower()
    args_dichiarati = {str(a.get("name", "")) for a in t.get("args") or [] if isinstance(a, dict)}
    return ("--check" in (t.get("invocation") or "") or "--check" in args_dichiarati
            or "canale testing" in summ or "canale stable" in summ)


def _nel_testo(path: str, testo: str) -> bool:
    """Il percorso o il nome del file, come parola intera: `verifica_scheda.py`
    conta, `xverifica_scheda.py` no."""
    nome = path.split("/")[-1]
    if re.search(r"(?<![\w/])" + re.escape(path) + r"(?!\w)", testo):
        return True
    return re.search(r"(?<![\w/.])" + re.escape(nome) + r"(?!\w)", testo) is not None


def verificatori_fuori_ci(manifest: dict, workflows_text: str, registro_text: str,
                          esenti: dict[str, str] | None = None) -> tuple[list[str], list[str]]:
    """Restituisce (orfani, eccezioni superflue). Orfano: un verificatore che né
    un workflow né il registro delle misure nominano, e che non ha un'eccezione
    motivata. Superflua: un'eccezione per uno che non è verificatore, per uno
    già coperto, o senza una ragione di almeno trenta caratteri."""
    esenti = ESENTI_CI if esenti is None else esenti
    richiesti = {t["path"] for t in manifest["tools"] if e_verificatore(t)}

    def coperto(p: str) -> bool:
        return _nel_testo(p, workflows_text) or _nel_testo(p, registro_text)

    orfani = [p for p in sorted(richiesti) if not coperto(p) and p not in esenti]
    superflue = []
    for p, ragione in esenti.items():
        if p not in richiesti:
            superflue.append(f"{p}: non è un verificatore del manifest")
        elif coperto(p):
            superflue.append(f"{p}: già in CI o nel registro, l'eccezione non serve")
        elif len((ragione or "").strip()) < 30:
            superflue.append(f"{p}: ragione troppo corta (meno di 30 caratteri)")
    return orfani, superflue


def _workflows_text() -> str:
    """Il testo dei workflow `.yml` e `.yaml`, senza le righe di commento: una
    menzione in un commento non è un'esecuzione."""
    file = sorted([*WORKFLOWS.glob("*.yml"), *WORKFLOWS.glob("*.yaml")])
    righe = (r for p in file for r in p.read_text(encoding="utf-8").splitlines()
             if not r.lstrip().startswith("#"))
    return "\n".join(righe)


def check_help_flags(manifest: dict) -> list[str]:
    """Cross-check morbido: per i tool Python 'stable', verifica che i flag
    dichiarati compaiano nel testo di --help (rileva doc che mente)."""
    import subprocess

    warnings: list[str] = []
    for t in manifest["tools"]:
        if t.get("language") != "python" or t.get("stability") != "stable":
            continue
        # i flag dei subcomandi non compaiono nell'--help top-level: salta
        if any(a.get("type") == "subcommand" for a in t.get("args", [])):
            continue
        path = REPO / t["path"]
        if not path.exists():
            continue
        try:
            out = subprocess.run(
                [sys.executable, str(path), "--help"],
                capture_output=True, text=True, timeout=30, cwd=str(REPO),
            )
        except Exception as e:  # pragma: no cover - ambiente
            warnings.append(f"{t['id']}: impossibile eseguire --help ({e})")
            continue
        help_text = (out.stdout or "") + (out.stderr or "")
        if out.returncode != 0:
            warnings.append(f"{t['id']}: '--help' esce con codice {out.returncode}")
        for a in t.get("args", []):
            name = a["name"]
            if a["type"] in ("subcommand",) or "/" in name or " " in name:
                continue  # positional/subcommand: match troppo fragile
            flag = name.split("/")[0]
            if flag.startswith("--") and flag not in help_text:
                warnings.append(f"{t['id']}: flag '{flag}' assente da --help")
    return warnings


# --------------------------------------------------------------------------- #
# Generazione artefatti
# --------------------------------------------------------------------------- #
def _sorted_tools(manifest: dict):
    def key(t):
        try:
            ci = CATEGORY_ORDER.index(t["category"])
        except ValueError:
            ci = len(CATEGORY_ORDER)
        return (ci, t["id"])
    return sorted(manifest["tools"], key=key)


def emit_registry(manifest: dict) -> str:
    reg = {
        "generated_by": "scripts/tools_manifest.py",
        "source": "scripts/tools.manifest.json",
        "manifest_version": manifest.get("manifest_version"),
        "tool_count": len(manifest["tools"]),
        "tools": _sorted_tools(manifest),
    }
    return json.dumps(reg, indent=2, ensure_ascii=False, sort_keys=False) + "\n"


#: Categorie che non escono mai come tool MCP: librerie e dati non si «eseguono».
MCP_ESCLUSE = ("lib", "tests", "J-data-assets")

#: I linguaggi che sappiamo lanciare. `mixed` non e' un linguaggio: e' una
#: cartella con dentro un README che spiega cosa fare a mano.
MCP_LINGUAGGI = ("python", "bash")


def mcp_eseguibile(t: dict, root: Path | None = None) -> bool:
    """Vero se questo tool si puo' davvero **lanciare**.

    Serve perche' il manifest descrive anche cose che non sono programmi:
    `converters/html-to-markdown` e `converters/pdf-to-md-engine` sono
    **cartelle** con un README, e la loro «invocazione» e' letteralmente
    *«(vedi converters/…/README)»*. Annunciarle a un client come tool
    eseguibili significa prometterle e poi fallire al primo tentativo.
    """
    if t["category"] in MCP_ESCLUSE or t["language"] not in MCP_LINGUAGGI:
        return False
    # `system`: installa o toglie pacchetti con sudo (ambiente.py). Non esce
    # come tool MCP nemmeno con --allow-write: la macchina non si cambia da un
    # client, la cambia chi digita la password.
    if t.get("side_effects", {}).get("system"):
        return False
    return ((root or REPO) / t["path"]).is_file()


def mcp_key(nome_arg: str) -> str:
    """Il nome che un argomento CLI prende dentro l'`inputSchema` MCP.

    Sta qui, e non in due copie, perche' lo usano **due** consumatori: chi genera
    `docs/tools/mcp-tools.json` e il server che poi ricostruisce la riga di
    comando (`scripts/mcp_server.py`). Con due regole per lo stesso nome, una
    delle due invecchia e il server chiama i tool con flag che non esistono.
    """
    base = nome_arg.split("/")[0].lstrip("-").replace(" ", "_") or nome_arg
    # 🐛 Fino al 2026-10-07 un sottocomando si chiamava come l'elenco delle sue
    # scelte («status|guard|ensure»), e l'API dei tool accetta solo nomi di
    # proprieta' `[a-zA-Z0-9_.-]{1,64}`: il client scartava l'intero tool, e il
    # server ne esponeva 75 su 77 (`campaign_branch` e `dm`). Le scelte restano
    # nell'`enum`; la chiave diventa «comando». Il posizionale si ricostruisce
    # dal nome nel manifest, non dalla chiave, quindi la riga di comando non cambia.
    if "|" in base:
        return "comando"
    return re.sub(r"[^a-zA-Z0-9_.-]", "_", base)[:64]


def emit_mcp(manifest: dict) -> str:
    """Vista in stile MCP tool-definitions (name/description/inputSchema)."""
    _TMAP = {"int": "integer", "float": "number", "bool": "boolean",
             "path": "string", "str": "string", "choice": "string",
             "subcommand": "string"}
    tools = []
    for t in _sorted_tools(manifest):
        if not mcp_eseguibile(t):
            continue
        props, required = {}, []
        for a in t.get("args", []):
            key = mcp_key(a["name"])
            schema = {"type": _TMAP.get(a["type"], "string"), "description": a["desc"]}
            if a.get("choices"):
                schema["enum"] = a["choices"]
            props[key] = schema
            if a.get("required"):
                required.append(key)
        tools.append({
            "name": t["id"].replace("/", "_").replace("-", "_"),
            # Il caso d'uso viene prima: chi sceglie fra 46 tool ha bisogno di
            # sapere a quale domanda rispondono, non di come sono fatti.
            "description": f'{t["use_case"]}\n\n{t["summary"]}',
            "use_case": t["use_case"],
            "invocation": t["invocation"],
            "inputSchema": {
                "type": "object",
                "properties": props,
                "required": required,
                "additionalProperties": False,
            },
            "outputs": [o["path"] for o in t.get("outputs", [])],
            "exit_codes": t.get("exit_codes", {}),
            "deterministic": t.get("determinism", {}).get("deterministic"),
        })
    return json.dumps(
        {"generated_by": "scripts/tools_manifest.py", "tools": tools},
        indent=2, ensure_ascii=False,
    ) + "\n"


def _md_flags(t: dict) -> str:
    parts = []
    for a in t.get("args", []):
        tag = a["name"]
        if a.get("required"):
            tag = f"**{tag}**"
        parts.append(tag)
    return " · ".join(parts) if parts else "—"


def _md_bool(b) -> str:
    return "✔" if b else "—"


def emit_markdown(manifest: dict) -> str:
    lines = [GEN_HEADER_MD, "# Registro dei tool — RumblingStone", "",
             "> Vista umana del contratto machine-readable "
             "[`registry.json`](registry.json). "
             "Fonte di verita': `scripts/tools.manifest.json`.", "",
             f"**{len(manifest['tools'])} tool** · convenzione exit code "
             "`0=ok · 1=errore-dominio · 2=errore-uso`.", "",
             "**Da un client MCP** ([`mcp-tools.json`](mcp-tools.json), "
             "[ADR-0030](../../plans/adr/ADR-0030-server-mcp-sui-tool.md)): "
             "`python3 scripts/mcp_server.py` — JSON-RPC su stdio, catalogo preso "
             "da questo stesso manifest. È **read-only per difetto**: i tool "
             "marcati «Canone» qui sotto sono elencati ma non partono senza "
             "`--allow-write`, perché il canone si scrive su un branch di gruppo "
             "con l'occhio del DM sopra (ADR-0007). Le voci esposte sono "
             f"{sum(1 for x in manifest['tools'] if mcp_eseguibile(x))}: le "
             "cartelle di `converters/` non sono programmi e non compaiono.", ""]
    by_cat: dict[str, list] = {}
    for t in _sorted_tools(manifest):
        by_cat.setdefault(t["category"], []).append(t)
    for cat in CATEGORY_ORDER:
        tools = by_cat.get(cat)
        if not tools:
            continue
        lines.append(f"## {CATEGORY_TITLES[cat]}")
        lines.append("")
        lines.append("| Tool | Scopo | Parametri | Determ. | Canone | Git | Exit |")
        lines.append("|---|---|---|:--:|:--:|:--:|---|")
        for t in tools:
            det = _md_bool(t.get("determinism", {}).get("deterministic"))
            canon = _md_bool(t.get("side_effects", {}).get("writes_canon"))
            git = _md_bool(t.get("side_effects", {}).get("git_commit"))
            exits = " · ".join(f"`{k}`" for k in sorted(t.get("exit_codes", {}), key=int))
            lines.append(
                f"| `{t['path'].split('/')[-1] or t['id']}` | {t['use_case']}<br>{t['summary']} "
                f"| {_md_flags(t)} | {det} | {canon} | {git} | {exits or '—'} |"
            )
        lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("Aggiungere un tool? Vedi "
                 "[`../reference/TOOL-AUTHORING-STANDARD.md`](../reference/TOOL-AUTHORING-STANDARD.md).")
    lines.append("")
    return "\n".join(lines)


def write_if_changed(path: Path, content: str) -> bool:
    path.parent.mkdir(parents=True, exist_ok=True)
    old = path.read_text(encoding="utf-8") if path.exists() else None
    if old == content:
        return False
    path.write_text(content, encoding="utf-8")
    return True


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true",
                    help="gate CI: valida manifest + copertura + coerenza flag; non scrive")
    ap.add_argument("--emit-all", action="store_true", help="rigenera tutti gli artefatti")
    ap.add_argument("--render-md", action="store_true", help="rigenera solo docs/tools/README.md")
    ap.add_argument("--emit-mcp", action="store_true", help="rigenera solo docs/tools/mcp-tools.json")
    ap.add_argument("--strict-help", action="store_true",
                    help="con --check, il cross-check flag/--help diventa fatale")
    ap.add_argument("--ci", action="store_true",
                    help="verificatori fuori da ogni workflow e dal registro delle misure "
                         "(ESENTI_CI con la ragione); esce 1 se ce ne sono")
    args = ap.parse_args(argv)

    manifest = load_manifest()
    schema = _load_json(SCHEMA)

    if args.ci:
        orfani, superflue = verificatori_fuori_ci(
            manifest, _workflows_text(), REGISTRO_MISURE.read_text(encoding="utf-8"))
        richiesti = [t for t in manifest["tools"] if e_verificatore(t)]
        for p in orfani:
            print(f"  ✗ fuori da CI e dal registro: {p}", file=sys.stderr)
        for s in superflue:
            print(f"  ✗ eccezione superflua: {s}", file=sys.stderr)
        if orfani or superflue:
            print(f"✗ verificatori: {len(orfani)} fuori da CI e dal registro su {len(richiesti)}, "
                  f"{len(superflue)} eccezioni superflue", file=sys.stderr)
            return 1
        print(f"✓ verificatori: tutti i {len(richiesti)} in CI o nel registro, o con una ragione")
        return 0

    if args.check:
        errors = validate(manifest, schema)
        errors += coverage(manifest)
        warnings = check_help_flags(manifest)
        for w in warnings:
            print(f"  ⚠ {w}", file=sys.stderr)
        for e in errors:
            print(f"  ✗ {e}", file=sys.stderr)
        if args.strict_help:
            errors += warnings
        if errors:
            print(f"✗ tools_manifest: {len(errors)} problema/i", file=sys.stderr)
            return 1
        print(f"✓ tools_manifest: {len(manifest['tools'])} tool conformi, "
              f"copertura completa ({len(warnings)} warning)")
        return 0

    if not (args.emit_all or args.render_md or args.emit_mcp):
        ap.print_help()
        return 2

    # per generare, il manifest deve essere valido
    errors = validate(manifest, schema)
    if errors:
        for e in errors:
            print(f"  ✗ {e}", file=sys.stderr)
        print("✗ tools_manifest: manifest non valido, generazione annullata", file=sys.stderr)
        return 1

    changed = []
    if args.emit_all or args.render_md:
        if write_if_changed(OUT_DIR / "README.md", emit_markdown(manifest)):
            changed.append("docs/tools/README.md")
    if args.emit_all:
        if write_if_changed(OUT_DIR / "registry.json", emit_registry(manifest)):
            changed.append("docs/tools/registry.json")
    if args.emit_all or args.emit_mcp:
        if write_if_changed(OUT_DIR / "mcp-tools.json", emit_mcp(manifest)):
            changed.append("docs/tools/mcp-tools.json")

    if changed:
        print("✓ aggiornati: " + ", ".join(changed))
    else:
        print("✓ nessuna modifica (artefatti gia' allineati)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
