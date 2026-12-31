#!/usr/bin/env python3
"""
validate_skills.py — CI gate for the RumblingStone skill trees.

Checks (hard errors, exit 1):
  1. Every skills/<name>/SKILL.md has readable YAML frontmatter, with no key
     written twice and no YAML alias, name == directory name, and a description
     that is text, not empty or only whitespace, at most 1024 characters.
  A markdown file of skills/ that cannot be read (not UTF-8, a directory, a
  broken link) is an error too.
  2. Every markdown link [text](path) in skills/**/*.md that points to a
     relative path resolves to an existing file/dir (repo-relative fallback).
  3. Every data YAML in scripts/ (catalogs, alliances, loot, map templates)
     parses with yaml.safe_load.
  4. AGENTS.md routes every skill, both directions (ADR-0041):
     - every skills/<name>/ with a SKILL.md is cited in AGENTS.md
     - every skills/<name>/ cited in AGENTS.md exists on disk

Warnings (printed, exit 0):
  - `schema (avviso): ...`: the frontmatter does not validate against
    scripts/schemas/skill_frontmatter.schema.json (R-307), applied by
    `jsonschema`, or a `metadata` key is not text. A warning while `jsonschema`
    is in the testing channel (ADR-0099); without it, one warning says so.
  - a frontmatter field the specification does not list.
  - reference files not mentioned anywhere in their skill's SKILL.md
    (orphaned references an agent would never load).

Usage:  python3 scripts/validate_skills.py [--repo-root PATH]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    print("ERROR: PyYAML required (pip install pyyaml)", file=sys.stderr)
    sys.exit(2)

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)#\s]+)(?:#[^)]*)?\)")

# i due `---` stanno su una riga intera: dentro un valore non chiudono niente
FRONTMATTER_RE = re.compile(r"\A---[ \t]*\n(.*?)^---[ \t]*$", re.S | re.M)

DATA_YAML_GLOBS = [
    "scripts/*.yaml",
    "scripts/map_templates/*.yaml",
]


class _SenzaDoppioni(yaml.SafeLoader):
    """SafeLoader che rifiuta una chiave scritta due volte: PyYAML tiene l'ultima e tace."""


class FrontmatterRifiutato(yaml.YAMLError):
    """YAML che si legge ma che il frontmatter di una skill non ammette."""


def _componi_senza_alias(loader, parent, index):
    # un alias ripetuto a strati occupa poco qui e tutta la memoria in chi lo percorre
    if loader.check_event(yaml.events.AliasEvent):
        raise FrontmatterRifiutato("alias YAML non ammessi nel frontmatter: scrivi il valore per esteso")
    return yaml.SafeLoader.compose_node(loader, parent, index)


_SenzaDoppioni.compose_node = _componi_senza_alias


def _mappa_senza_doppioni(loader, nodo, deep=False):
    viste = set()
    for chiave, _ in nodo.value:
        if not isinstance(chiave, yaml.ScalarNode):
            continue  # una chiave composta la rifiuta gia' PyYAML
        if (chiave.tag, chiave.value) in viste:
            raise FrontmatterRifiutato(f"chiave ripetuta: {chiave.value}")
        viste.add((chiave.tag, chiave.value))
    return yaml.SafeLoader.construct_mapping(loader, nodo, deep=deep)


_SenzaDoppioni.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mappa_senza_doppioni)


def parse_frontmatter(text: str) -> dict | None:
    """Il frontmatter come mappa, None se manca o non si legge.

    Solleva `FrontmatterRifiutato` per una chiave ripetuta o un alias.
    """
    blocco = FRONTMATTER_RE.match(text)
    if not blocco:
        return None
    try:
        data = yaml.load(blocco.group(1), Loader=_SenzaDoppioni)
    except FrontmatterRifiutato:
        raise
    except Exception:  # PyYAML lancia anche ValueError o KeyError su scalari rotti
        return None
    return data if isinstance(data, dict) else None


# Lo schema del frontmatter e' copiato byte per byte da agentskills/agentskills
# (Apache-2.0), PR #169, aperta e non unita quando e' stata presa:
# https://raw.githubusercontent.com/agentskills/agentskills/refs/pull/169/head/schema/skill.schema.json
# Non si modifica a mano: si ricopia dalla fonte.
SCHEMA_FRONTMATTER = Path(__file__).resolve().parent / "schemas" / "skill_frontmatter.schema.json"

#: I tipi JSON detti a chi legge l'errore.
TIPI = {"string": "un testo", "object": "una mappa"}


#: Commit, data e licenza della copia, e le impronte contro cui confrontarla.
FONTE_SCHEMA = SCHEMA_FRONTMATTER.with_name("skill_frontmatter.fonte.json")


def _scarica(url: str) -> bytes | None:
    """Il contenuto di `url`, None se non esiste."""
    try:
        with urllib.request.urlopen(url, timeout=30) as risposta:
            return risposta.read()
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def avvisi_fonte(fonte: dict, scarica=_scarica) -> list[str]:
    """Che cosa e' cambiato a monte rispetto alla copia dello schema."""
    def diverso(chiave: str, impronta: str) -> bool:
        dati = scarica(fonte["url"][chiave])
        return dati is not None and hashlib.sha256(dati).hexdigest() != fonte[impronta]

    avvisi = []
    if diverso("pr", "sha256_schema"):
        avvisi.append("la PR dello schema e' cambiata dalla copia")
    if diverso("main", "sha256_schema"):
        avvisi.append("su main della specifica c'e' uno schema diverso dalla copia")
    if diverso("spec", "sha256_specifica"):
        avvisi.append("il testo della specifica e' cambiato: rileggere i vincoli del frontmatter")
    return avvisi


def controlla_fonte() -> int:
    """Scarica le fonti e avvisa. 0 anche con avvisi; 3 se la rete non risponde."""
    try:
        avvisi = avvisi_fonte(json.loads(FONTE_SCHEMA.read_text(encoding="utf-8")))
    except OSError as e:
        print(f"WARN  fonte dello schema non raggiungibile: {e}")
        return 3
    for a in avvisi:
        print(f"WARN  {a}")
    print(f"validate_skills --controlla-fonte: {len(avvisi)} avvisi")
    return 0


def _messaggio(e, campo: str) -> str:
    if e.validator == "type":
        return (f"campo `{campo}`: deve essere {TIPI.get(e.validator_value, e.validator_value)}, "
                f"non {type(e.instance).__name__}")
    if e.validator == "maxLength":
        return f"campo `{campo}`: {len(e.instance)} caratteri, oltre i {e.validator_value}"
    if e.validator == "minLength":
        return f"campo `{campo}`: vuoto"
    if e.validator == "pattern":
        return (f"campo `{campo}`: {e.instance!r} non ammesso; solo minuscole ASCII, cifre e "
                "trattini singoli, senza trattino all'inizio o alla fine")
    return f"campo `{campo}`: {e.message}"


#: La specifica agentskills.io fissa la descrizione a 1024 caratteri.
TETTO_DESCRIZIONE = 1024

#: Il prefisso degli esiti dello schema, avvisi finche' `jsonschema` e' in testing.
AVVISO_SCHEMA = "schema (avviso): "


def _validatore():
    """`(validatore, motivo)`: senza validatore il motivo dice perche'.

    `jsonschema` e' in testing (ADR-0099): niente di suo puo' fermare il controllo.
    """
    try:
        from jsonschema import Draft202012Validator

        return Draft202012Validator(json.loads(SCHEMA_FRONTMATTER.read_text(encoding="utf-8"))), ""
    except ImportError:
        return None, "manca jsonschema: pip install -r requirements.txt"
    except Exception as e:
        return None, f"jsonschema o lo schema non si caricano ({type(e).__name__})"


def avvisi_schema(fm: dict, validatore) -> list[str]:
    """Gli avvisi del frontmatter contro lo schema pubblicato."""
    schema = validatore.schema
    fuori, sconosciuti = [], []
    for e in validatore.iter_errors(fm):
        campo = ".".join(str(p) for p in e.path)
        if e.validator == "required":
            fuori += [f"campo `{k}`: manca" for k in e.validator_value if k not in e.instance]
        elif e.validator == "additionalProperties" and not campo:
            # Decisione R-307: un campo che la specifica non elenca si avvisa,
            # senza il prefisso perche' non e' una violazione.
            sconosciuti += [f"campo `{k}` fuori dalla specifica agentskills.io"
                            for k in e.instance if k not in schema["properties"]]
        else:
            fuori.append(_messaggio(e, campo))
    # la specifica vuole anche le chiavi di `metadata` testuali; lo schema no
    metadata = fm.get("metadata")
    if isinstance(metadata, dict):
        fuori += [f"campo `metadata`: la chiave {k!r} non e' un testo"
                  for k in metadata if not isinstance(k, str)]
    # `required` da' un errore per campo, e ognuno li elenca tutti
    return list(dict.fromkeys([AVVISO_SCHEMA + m for m in fuori] + sconosciuti))


def _leggi(f: Path, root: Path, errors: list[str]) -> str | None:
    """Il testo di `f`, o None con l'errore aggiunto a `errors`."""
    try:
        if f.exists() and not (f.is_file() or f.is_dir()):
            raise OSError("non e' un file")
        return f.read_text(encoding="utf-8")
    except UnicodeDecodeError as e:
        motivo = f"non e' UTF-8 (byte {e.start})"
    except OSError as e:  # una cartella, un link rotto, un permesso
        motivo = e.strerror or str(e) or type(e).__name__
    errors.append(f"{f.relative_to(root)}: non si legge: {motivo}")
    return None


def check_skills(root: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    skills_dir = root / "skills"
    skill_dirs = sorted(d for d in skills_dir.iterdir() if d.is_dir())
    if not skill_dirs:
        return ["no skill directories found under skills/"], warnings

    validatore, motivo = _validatore()
    if validatore is None:
        warnings.append(
            f"scripts/schemas/{SCHEMA_FRONTMATTER.name}: {AVVISO_SCHEMA}frontmatter non "
            f"confrontato con lo schema: {motivo}")

    for skill in skill_dirs:
        skill_md = skill / "SKILL.md"
        if not skill_md.exists() and not skill_md.is_symlink():
            errors.append(f"{skill.relative_to(root)}: missing SKILL.md")
            continue
        text = _leggi(skill_md, root, errors)
        if text is None:
            continue
        rel = skill_md.relative_to(root)
        try:
            fm = parse_frontmatter(text)
        except FrontmatterRifiutato as e:
            errors.append(f"{rel}: {e}")
            continue
        if fm is None:
            errors.append(f"{rel}: missing or unparseable YAML frontmatter")
            continue
        if fm.get("name") != skill.name:
            errors.append(
                f"{rel}: frontmatter name {fm.get('name')!r} != directory name {skill.name!r}"
            )
        # come su main: un `description` non testuale lo segnala solo lo schema
        descrizione = str(fm.get("description") or "")
        if not descrizione.strip():
            errors.append(f"{rel}: frontmatter description missing/empty")
        # La specifica agentskills.io fissa la descrizione a 1024 caratteri.
        # Misurato il 2026-09-30 con lo `skill_lint.py` di awesome-llm-apps
        # (PIANO-AGENT-SKILLS-ESTERNE L6): tre skill oltre, 1.068-1.195.
        elif len(descrizione) > TETTO_DESCRIZIONE:
            errors.append(
                f"{rel}: description di {len(descrizione)} caratteri, oltre i "
                f"{TETTO_DESCRIZIONE} della specifica agentskills.io")
        if validatore is not None:
            try:
                warnings += [f"{rel}: {a}" for a in avvisi_schema(fm, validatore)]
            except Exception as e:  # la verifica e' in avviso anche quando si rompe
                warnings.append(f"{rel}: {AVVISO_SCHEMA}confronto non riuscito ({type(e).__name__})")

        # Orphaned reference files (warning only)
        refs_dir = skill / "references"
        if refs_dir.is_dir():
            for ref in sorted(refs_dir.glob("*.md")):
                if ref.name not in text:
                    warnings.append(
                        f"{ref.relative_to(root)}: not mentioned in {skill.name}/SKILL.md"
                    )
    return errors, warnings


def check_links(root: Path) -> list[str]:
    errors: list[str] = []
    for md in sorted((root / "skills").rglob("*.md")):
        text = _leggi(md, root, errors)
        if text is None:
            continue
        for match in LINK_RE.finditer(text):
            target = match.group(1)
            if re.match(r"^[a-z][a-z0-9+.-]*:", target):  # URL scheme
                continue
            # resolve relative to the file, then repo root as fallback
            cands = [md.parent / target, root / target]
            if not any(c.exists() for c in cands):
                errors.append(
                    f"{md.relative_to(root)}: broken relative link -> {target}"
                )
    return errors


def check_yaml_data(root: Path) -> list[str]:
    errors: list[str] = []
    for pattern in DATA_YAML_GLOBS:
        for path in sorted(root.glob(pattern)):
            try:
                yaml.safe_load(path.read_text(encoding="utf-8"))
            except yaml.YAMLError as exc:
                errors.append(f"{path.relative_to(root)}: YAML parse error: {exc}")
    return errors


SKILL_REF_RE = re.compile(r"skills/([A-Za-z0-9_-]+)/")


def check_agents_routing(root: Path) -> list[str]:
    """ADR-0041: AGENTS.md instrada ogni skill, e non ne cita di inesistenti.

    Il controllo e' bidirezionale di proposito. La direzione skill -> documento
    prende l'omissione (una skill nuova che nessuno ha instradato). La direzione
    documento -> skill prende il residuo (una skill rinominata o rimossa che
    lascia in AGENTS.md un puntatore morto). Il gate non giudica il testo:
    sa contare, e conta la sola cosa che si e' rotta davvero.
    """
    errors: list[str] = []
    agents = root / "AGENTS.md"
    if not agents.exists():
        return ["AGENTS.md: assente — non si puo' verificare l'instradamento (ADR-0041)"]
    text = _leggi(agents, root, errors)
    if text is None:
        return errors

    on_disk = {d.name for d in (root / "skills").iterdir()
               if d.is_dir() and (d / "SKILL.md").exists()}
    cited = set(SKILL_REF_RE.findall(text))

    for name in sorted(on_disk - cited):
        errors.append(
            f"AGENTS.md: la skill 'skills/{name}/' esiste ma non e' instradata "
            f"(ADR-0041 — aggiungila alla tabella per compito e all'inventario)"
        )
    for name in sorted(cited - on_disk):
        errors.append(
            f"AGENTS.md: cita 'skills/{name}/' che non esiste su disco "
            f"(ADR-0041 — puntatore morto: rinominata o rimossa?)"
        )
    return errors


def check_orchestrazione(root: Path) -> list[str]:
    """ADR-0058: ogni skill sta in **uno** strato, e ogni conflitto ha un vincitore.

    🔴 **Il difetto che presidia.** Le regole di precedenza fra skill esistevano
    gia' — in **cinque punti diversi** di `AGENTS.md`, tutte in prosa: «la
    coerenza batte lo stile», «sopra `narrative-style`, che resta il fondo»,
    «regole opposte», «le righe si sommano», «read-aloud ceilings winning any
    conflict». Prosa sparsa non si puo' verificare, e una skill nuova poteva
    nascere senza che nessuno decidesse dove sta.

    Tre controlli, e nessuno giudica il testo:

    1. **Copertura**: ogni skill su disco compare in **esattamente uno** strato.
       Una skill nuova non collocata e' rossa; una collocata due volte anche.
    2. **Onesta'**: gli strati non nominano skill inesistenti.
    3. **Conflitti**: ogni riga della tabella dei conflitti nomina skill vere e
       porta un vincitore dichiarato.
    """
    errors: list[str] = []
    f = root / "skills" / "ORCHESTRAZIONE.md"
    if not f.exists() and not f.is_symlink():
        return ["skills/ORCHESTRAZIONE.md: assente (ADR-0058)"]
    text = _leggi(f, root, errors)
    if text is None:
        return errors

    def _tabella(marca: str) -> "list[str]":
        i = text.find(marca)
        if i < 0:
            return []
        fine = text.find("\n## ", i)
        return [r for r in text[i:fine if fine > 0 else len(text)].splitlines()
                if r.startswith("|")]

    righe_strati = _tabella("<!-- orchestrazione: strati -->")
    if not righe_strati:
        return ["ORCHESTRAZIONE.md: manca il marcatore «orchestrazione: strati»"]

    on_disk = {d.name for d in (root / "skills").iterdir()
               if d.is_dir() and (d / "SKILL.md").exists()}

    collocate: "dict[str, list[str]]" = {}
    for riga in righe_strati:
        celle = [c.strip() for c in riga.strip("|").split("|")]
        if len(celle) < 3 or celle[0].startswith(("---", "Strato")):
            continue
        strato = celle[0]
        for nome in SKILL_REF_RE.findall(riga) or re.findall(r"`([a-z0-9-]+)`", celle[2]):
            collocate.setdefault(nome, []).append(strato)

    for nome in sorted(on_disk - set(collocate)):
        errors.append(
            f"ORCHESTRAZIONE.md: la skill '{nome}' non sta in nessuno strato "
            "(ADR-0058 — una skill senza posto nella gerarchia viene saltata "
            "o caricata a caso)")
    for nome in sorted(set(collocate) - on_disk):
        errors.append(f"ORCHESTRAZIONE.md: lo strato cita '{nome}', che non esiste")
    for nome, strati in sorted(collocate.items()):
        if len(strati) > 1:
            errors.append(
                f"ORCHESTRAZIONE.md: '{nome}' sta in {len(strati)} strati "
                f"({', '.join(strati)}) — la gerarchia deve essere una sola")

    righe_conf = _tabella("<!-- orchestrazione: conflitti -->")
    if not righe_conf:
        errors.append("ORCHESTRAZIONE.md: manca il marcatore «orchestrazione: conflitti»")
    for riga in righe_conf:
        celle = [c.strip() for c in riga.strip("|").split("|")]
        if len(celle) < 4 or celle[0].startswith(("---", "#")):
            continue
        # ⚠️ La tabella usa i nomi CORTI («indagine», «narrative-style»), che e'
        # come il repo li scrive in prosa. Il gate risolve il prefisso invece di
        # pretendere nomi lunghi: una tabella illeggibile non la rilegge nessuno.
        for nome in re.findall(r"`([a-z0-9-]+)`", celle[1]):
            if nome not in on_disk and f"rumblingstone-{nome}" not in on_disk:
                errors.append(
                    f"ORCHESTRAZIONE.md conflitto {celle[0]}: cita '{nome}', "
                    "che non e' una skill")
        if not celle[2]:
            errors.append(
                f"ORCHESTRAZIONE.md conflitto {celle[0]}: nessun vincitore "
                "dichiarato — un conflitto senza risoluzione si ridiscute ogni volta")
    return errors


#: I momenti del ciclo, e il loro ordine. Una regola fuori da questi non ha un
#: posto nel ciclo, e una regola senza posto nel ciclo si salta.
MOMENTI = ("🟦 PRIMA", "🟨 DURANTE", "🟥 DOPO")


def check_regole_doro(root: Path) -> list[str]:
    """ADR-0061: ogni regola d'oro ha un momento, un comando vero, un verificatore.

    🔴 **Il difetto che presidia**, misurato su `AGENTS.md` il 2026-09-20:

    * le sei regole avevano **tre forme diverse** (tre voci di elenco, tre
      titoli con blockquote) e **nessun pattern le estraeva tutte**;
    * `AGENTS.md` conteneva **tre** elenchi che partono da `1.`, e «regola 8»
      si riferiva al terzo: il numero da solo non identificava niente;
    * l'ordine dei numeri **non** era l'ordine di esecuzione (G1 non e'
      eseguibile prima di G5);
    * **nessun cancello** le guardava, che e' la condizione di ADR-0056
      applicata alle regole che ADR-0056 ha generato.

    Quattro controlli, e nessuno giudica il merito di una regola:

    1. **Identita'**: gli id sono `G1`..`GN`, unici, e ci sono tutti.
    2. **Momento**: ogni regola ne dichiara uno fra quelli previsti.
    3. **Comando**: se una regola nomina uno script, quello script **esiste**
       (ADR-0053 applicata alle regole d'oro).
    4. **Conflitti**: ogni riga della tabella dei conflitti porta un verdetto.
    """
    errors: list[str] = []
    f = root / "skills" / "REGOLE-DORO.md"
    if not f.exists() and not f.is_symlink():
        return ["skills/REGOLE-DORO.md: assente (ADR-0061)"]
    text = _leggi(f, root, errors)
    if text is None:
        return errors

    def _tabella(marca: str) -> "list[str]":
        i = text.find(marca)
        if i < 0:
            return []
        fine = text.find("\n## ", i)
        return [r for r in text[i:fine if fine > 0 else len(text)].splitlines()
                if r.startswith("|")]

    righe = _tabella("<!-- regole-doro: tabella -->")
    if not righe:
        return ["REGOLE-DORO.md: manca il marcatore «regole-doro: tabella»"]

    visti: "dict[str, str]" = {}
    for riga in righe:
        celle = [c.strip() for c in riga.strip("|").split("|")]
        if len(celle) < 6 or celle[0].startswith(("---", "id")):
            continue
        m = re.fullmatch(r"\*\*(G\d+)\*\*", celle[0])
        if not m:
            errors.append(
                f"REGOLE-DORO.md: id '{celle[0]}' non e' nella forma **G<numero>** "
                "— il numero nudo collide con le altre liste numerate di AGENTS.md")
            continue
        gid = m.group(1)
        if gid in visti:
            errors.append(f"REGOLE-DORO.md: l'id {gid} compare due volte")
        visti[gid] = celle[1]
        if celle[1] not in MOMENTI:
            errors.append(
                f"REGOLE-DORO.md {gid}: momento '{celle[1]}' non previsto "
                f"(attesi: {', '.join(MOMENTI)}) — una regola senza momento "
                "nel ciclo si salta")
        if not celle[5]:
            errors.append(
                f"REGOLE-DORO.md {gid}: nessun verificatore dichiarato — "
                "una regola che nessuno guarda e' un'intenzione (ADR-0056)")
        # 🔴 Sedicesimo caso della famiglia, e stavolta l'ha preso il test
        # scritto per provare il cancello all'indietro. La prima stesura
        # cercava r"`(scripts/...)`" con i backtick attaccati al percorso, ma
        # le celle scrivono `python3 scripts/fase1.py <bersagli>`: il backtick
        # sta prima di «python3», non prima di «scripts/», e il controllo
        # **non e' mai scattato**, ne' sul repo vero ne' sul sabotaggio.
        for cella in (celle[4], celle[5]):
            for percorso in re.findall(r"\b(scripts/[\w./-]+\.py)", cella):
                if not (root / percorso).exists():
                    errors.append(
                        f"REGOLE-DORO.md {gid}: nomina '{percorso}', che non esiste")

    if visti:
        attesi = {f"G{i}" for i in range(1, len(visti) + 1)}
        mancanti = sorted(attesi - set(visti), key=lambda s: int(s[1:]))
        if mancanti:
            errors.append(
                f"REGOLE-DORO.md: id mancanti nella sequenza: {', '.join(mancanti)}")

    agents = _leggi(root / "AGENTS.md", root, errors)
    if agents is None:
        return errors
    for gid in sorted(visti, key=lambda s: int(s[1:])):
        if gid not in agents:
            errors.append(
                f"AGENTS.md: la regola {gid} e' nella tabella e non nella "
                "narrazione — le due devono nominare le stesse regole")

    righe_conf = _tabella("<!-- regole-doro: conflitti -->")
    if not righe_conf:
        errors.append("REGOLE-DORO.md: manca il marcatore «regole-doro: conflitti»")
    for riga in righe_conf:
        celle = [c.strip() for c in riga.strip("|").split("|")]
        if len(celle) < 4 or celle[0].startswith(("---", "#")):
            continue
        if not celle[2]:
            errors.append(
                f"REGOLE-DORO.md conflitto {celle[0]}: nessun verdetto dichiarato")
    return errors


# ADR-0114: la scheda della skill. Le sezioni nell'ordine di
# docs/reference/GUIDA-SCHEDE-PROMPT.md; «Vincoli sui fatti» solo nelle skill di
# contenuto (la presidia test_vincoli_delle_skill.py). Sono ERRORI dal
# 2026-11-25: stable dopo il canale testing di ADR-0099 (168 run su main a
# zero avvisi), come i cancelli di ADR-0109.
SEZIONI_SCHEDA = (
    "Quando no", "Fonti", "Procedura", "Formato d'uscita",
    "Prima di consegnare", "Cancelli deterministici",
)
DATA_RE = re.compile(r"\b20\d\d-\d\d-\d\d\b")


def check_schede(root: Path) -> list[str]:
    """Errori della scheda skill (ADR-0114): sezioni, date nel corpo, prove."""
    errori: list[str] = []
    for f in sorted((root / "skills").glob("*/SKILL.md")):
        nome = f.parent.name
        testo = _leggi(f, root, errori)
        if testo is None:
            continue
        m = re.match(r"---\n.*?\n---\n", testo, re.S)
        corpo = testo[m.end():] if m else testo
        titoli = [t.strip() for t in re.findall(r"^## (.+)$", corpo, re.M)]
        mancano = [s for s in SEZIONI_SCHEDA
                   if not any(t.startswith(s) for t in titoli)]
        if mancano:
            errori.append(f"skills/{nome}: scheda senza {', '.join(mancano)} (ADR-0114)")
        presenti = [s for s in SEZIONI_SCHEDA
                    if any(t.startswith(s) for t in titoli)]
        ordine = [next(i for i, t in enumerate(titoli) if t.startswith(s)) for s in presenti]
        if ordine != sorted(ordine):
            errori.append(f"skills/{nome}: sezioni della scheda fuori ordine (ADR-0114)")
        date = len(DATA_RE.findall(corpo))
        if date:
            errori.append(f"skills/{nome}: {date} date nel corpo; la storia va nell'ADR (ADR-0114)")
        ev = f.parent / "evals"
        n = len([d for d in ev.iterdir() if d.is_dir()]) if ev.is_dir() else 0
        if n < 3:
            errori.append(f"skills/{nome}: {n} casi di prova in evals/, ne servono 3 (ADR-0114)")
    return errori


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
    )
    ap.add_argument("--json", action="store_true",
                    help="emette il report in JSON (opt-in) invece del testo")
    ap.add_argument("--controlla-fonte", action="store_true",
                    help="confronta la copia dello schema con la fonte (serve la rete; non in CI)")
    args = ap.parse_args()
    # un surrogato isolato in una chiave YAML non deve far cadere la stampa
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    if args.controlla_fonte:
        return controlla_fonte()
    root = args.repo_root.resolve()

    skill_errors, warnings = check_skills(root)
    schede_errors = check_schede(root)
    link_errors = check_links(root)
    yaml_errors = check_yaml_data(root)
    routing_errors = check_agents_routing(root)
    orch_errors = check_orchestrazione(root)
    regole_errors = check_regole_doro(root)
    errors = (skill_errors + schede_errors + link_errors + yaml_errors + routing_errors
              + orch_errors + regole_errors)
    n_skills = len(list((root / "skills").glob("*/SKILL.md")))

    if args.json:
        print(json.dumps({
            "tool": "validate_skills", "ok": not errors,
            "skills": n_skills, "errors": errors, "warnings": warnings,
        }, indent=2, ensure_ascii=False))
        return 1 if errors else 0

    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")

    print(
        f"\nvalidate_skills: {n_skills} skills checked — "
        f"{len(errors)} error(s), {len(warnings)} warning(s)"
    )
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
