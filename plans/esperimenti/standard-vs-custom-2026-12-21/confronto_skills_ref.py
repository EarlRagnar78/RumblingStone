#!/usr/bin/env python3
"""R-307: `skills-ref validate` accanto a `validate_skills.py` (canale unstable).

Fa girare sulle skill del repo, e su una batteria di sonde sul frontmatter, il
riferimento e il controllo del frontmatter di `validate_skills.py`
(`check_skills`, che valida lo schema pubblicato con `jsonschema`). Per «nostro»
una skill è non valida se ha un errore, che blocca, o un avviso `schema (avviso)`,
che non blocca. Le sonde seguono i vincoli della specifica Agent Skills (letta
il 2026-12-22 su agentskills.io/specification) e i punti in cui un parser YAML
può cambiare l'esito. Scrive l'elenco delle differenze in `skills-ref.md`.

Non blocca niente: le differenze non sono un errore. La libreria non sta nei
`requirements*.txt` (ADR-0099, unstable); si installa a mano:

    pip install skills-ref==0.1.1

Uso:
    python3 confronto_skills_ref.py            # stampa il rapporto
    python3 confronto_skills_ref.py --scrivi   # riscrive skills-ref.md
    python3 confronto_skills_ref.py --check    # 1 se skills-ref.md è vecchio

Esce 3 se `skills-ref` o `jsonschema` non sono installati.
"""
from __future__ import annotations

import argparse
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[2]
RAPPORTO = QUI / "skills-ref.md"
VERSIONE = "0.1.1"

sys.path.insert(0, str(RADICE / "scripts"))
import validate_skills  # noqa: E402


@dataclass(frozen=True)
class Sonda:
    id: str
    cartella: str
    testo: str
    spec: bool | None  # True valida, False no, None la specifica non lo dice
    regola: str


@dataclass(frozen=True)
class Riga:
    id: str
    regola: str
    spec: bool | None
    nostro: bool
    riferimento: bool
    motivo: str = ""
    blocca: bool = False  # il nostro ha un errore, non solo un avviso

    @property
    def diverge(self) -> bool:
        return self.nostro != self.riferimento


@dataclass(frozen=True)
class Skill:
    nome: str
    errori_nostri: list[str] = field(default_factory=list)
    errori_riferimento: list[str] = field(default_factory=list)
    avvisi_nostri: list[str] = field(default_factory=list)


def _sonda(id_: str, spec: bool | None, regola: str, *, nome: str | None = None,
           cartella: str | None = None, extra: str = "", descrizione: str = "Prova.",
           testo: str | None = None) -> Sonda:
    nome = id_ if nome is None else nome
    if testo is None:
        testo = f"---\nname: {nome}\ndescription: {descrizione}\n{extra}---\ncorpo\n"
    return Sonda(id_, nome if cartella is None else cartella, testo, spec, regola)


SONDE: tuple[Sonda, ...] = (
    _sonda("minima", True, "solo `name` e `description`"),
    _sonda("campi-facoltativi", True, "tutti i campi facoltativi",
           extra="license: MIT\ncompatibility: Python 3.13\nallowed-tools: Read\n"
                 "metadata:\n  autore: x\n"),
    _sonda("campo-sconosciuto", None, "un campo che la specifica non elenca",
           extra="versione: 1\n"),
    _sonda("nome-maiuscolo", False, "`name` solo minuscole", nome="Nome-Maiuscolo"),
    _sonda("nome-trattino-iniziale", False, "`name` non inizia con un trattino",
           nome="-iniziale"),
    _sonda("nome-doppio-trattino", False, "`name` senza `--`", nome="doppio--trattino"),
    _sonda("nome-sottolineato", False, "`name` solo lettere, numeri, trattini",
           nome="con_sottolineato"),
    _sonda("nome-accentato", None, "lettera accentata (la specifica dice `unicode` e `a-z`)",
           nome="nomè"),
    _sonda("nome-trattino-finale", False, "`name` non finisce con un trattino",
           nome="finale-"),
    _sonda("nome-64", True, "`name` di 64 caratteri", nome="a" * 64),
    _sonda("nome-65", False, "`name` al massimo 64 caratteri", nome="a" * 65),
    _sonda("nome-diverso", False, "`name` uguale alla cartella", cartella="altra-cartella"),
    _sonda("nome-mancante", False, "`name` obbligatorio",
           testo="---\ndescription: Prova.\n---\n"),
    _sonda("descrizione-mancante", False, "`description` obbligatoria",
           testo="---\nname: descrizione-mancante\n---\n"),
    _sonda("descrizione-vuota", False, "`description` non vuota", descrizione="''"),
    _sonda("descrizione-oltre-1024", False, "`description` al massimo 1024 caratteri",
           descrizione="a" * 1025),
    _sonda("descrizione-1024", True, "`description` di 1024 caratteri",
           descrizione="a" * 1024),
    _sonda("descrizione-elenco", False, "`description` è una stringa",
           testo="---\nname: descrizione-elenco\ndescription:\n  - a\n---\n"),
    _sonda("compatibilita-500", True, "`compatibility` di 500 caratteri",
           extra=f"compatibility: {'a' * 500}\n"),
    _sonda("compatibilita-vuota", False, "`compatibility` ha almeno 1 carattere",
           extra="compatibility: ''\n"),
    _sonda("compatibilita-oltre-500", False, "`compatibility` al massimo 500 caratteri",
           extra=f"compatibility: {'a' * 501}\n"),
    _sonda("compatibilita-elenco", False, "`compatibility` è una stringa",
           extra="compatibility:\n  - a\n"),
    _sonda("metadata-stringa", False, "`metadata` è una mappa", extra="metadata: testo\n"),
    _sonda("metadata-elenco", False, "`metadata` è una mappa, non un elenco",
           extra="metadata:\n  - a\n"),
    _sonda("metadata-annidata", False, "`metadata` ha valori stringa",
           extra="metadata:\n  autore:\n    nome: x\n"),
    _sonda("metadata-in-linea", True, "`metadata` scritta in linea (`{a: b}`)",
           extra="metadata: {autore: x}\n"),
    _sonda("strumenti-in-linea", False, "`allowed-tools` è una stringa, non un elenco",
           extra="allowed-tools: [Read, Grep]\n"),
    _sonda("strumenti-elenco", False, "`allowed-tools` è una stringa (elenco a righe)",
           extra="allowed-tools:\n  - Read\n"),
    _sonda("chiave-doppia", None, "chiave ripetuta (YAML la vieta)",
           extra="description: Seconda.\n"),
    _sonda("senza-frontmatter", False, "il frontmatter è obbligatorio", testo="corpo\n"),
    _sonda("frontmatter-aperto", False, "il frontmatter si chiude con `---`",
           testo="---\nname: frontmatter-aperto\ndescription: x\n"),
)


def carica_riferimento():
    """`(validate, versione)` di skills-ref, o None se non è installato."""
    try:
        from importlib.metadata import version

        from skills_ref.validator import validate
    except ImportError:
        return None
    return validate, version("skills-ref")


def _riferimento(validate, cartella: Path) -> list[str]:
    try:
        return list(validate(cartella))
    except Exception as e:  # un crash del riferimento è un esito da riportare
        return [f"{type(e).__name__}: {e}"]


def _di_schema(avvisi: list[str]) -> list[str]:
    return [a for a in avvisi if f": {validate_skills.AVVISO_SCHEMA}" in a]


def _del_percorso(voci: list[str], cartella: Path) -> list[str]:
    return [v for v in voci if Path(v.split(":", 1)[0]) in (cartella, cartella / "SKILL.md")]


def confronta(validate, sonde: tuple[Sonda, ...] = SONDE) -> list[Riga]:
    righe = []
    for s in sonde:
        with tempfile.TemporaryDirectory() as d:
            cartella = Path(d) / "skills" / s.cartella
            cartella.mkdir(parents=True)
            (cartella / "SKILL.md").write_text(s.testo, encoding="utf-8")
            errori, avvisi = validate_skills.check_skills(Path(d))
            suoi = _riferimento(validate, cartella)
        motivo = suoi[0].splitlines()[0] if suoi else ""
        righe.append(Riga(s.id, s.regola, s.spec, not (errori or _di_schema(avvisi)),
                          not suoi, motivo, blocca=bool(errori)))
    return righe


def skill_vere(validate, radice: Path = RADICE) -> list[Skill]:
    errori, avvisi = validate_skills.check_skills(radice)
    esiti = []
    for cartella in sorted(d for d in (radice / "skills").iterdir() if d.is_dir()):
        chiave = Path("skills") / cartella.name
        esiti.append(Skill(cartella.name, _del_percorso(errori, chiave),
                           _riferimento(validate, cartella),
                           _del_percorso(_di_schema(avvisi), chiave)))
    return esiti


def _esito(v: bool | None) -> str:
    return "non lo dice" if v is None else ("valida" if v else "non valida")


def _cella(testo: str) -> str:
    testo = testo.replace("|", "\\|")
    return testo if len(testo) <= 90 else testo[:87] + "..."


def rapporto(righe: list[Riga], vere: list[Skill], versione: str) -> str:
    divergenti = [r for r in righe if r.diverge]
    lascia = [r.id for r in righe if r.spec is False and r.nostro]
    lascia_rif = [r.id for r in righe if r.spec is False and r.riferimento]
    boccia = [r.id for r in righe if r.spec is True and not r.nostro]
    boccia_rif = [r.id for r in righe if r.spec is True and not r.riferimento]
    bloccate = sum(bool(s.errori_nostri) for s in vere)
    avvisate = sum(bool(s.avvisi_nostri) and not s.errori_nostri for s in vere)
    ferma = [r.id for r in righe if r.spec is False and r.blocca]
    dice = [r.id for r in righe if r.spec is False and not r.nostro and not r.blocca]
    bocciate_rif = sum(bool(s.errori_riferimento) for s in vere)

    def elenco(nomi: list[str]) -> str:
        return ", ".join(f"`{n}`" for n in nomi) if nomi else "nessuna"

    out = [
        "# R-307: `skills-ref validate` accanto a `validate_skills.py`",
        "",
        f"Generato da `confronto_skills_ref.py --scrivi` con skills-ref {versione}. Non si",
        "modifica a mano. Specifica: agentskills.io/specification, letta il 2026-12-22.",
        "",
        "«Nostro» è `check_skills`, la parte di `validate_skills.py` che legge le skill: il",
        "frontmatter passa dallo schema di `scripts/schemas/skill_frontmatter.schema.json` con",
        "`jsonschema`. Gli altri controlli dello script non entrano nel confronto.",
        "",
        "Blocca (exit 1): frontmatter assente o illeggibile, alias YAML, chiave ripetuta,",
        "`name` diverso dalla cartella, `description` assente, non testuale, vuota o oltre",
        "1024 caratteri. Avvisa (exit 0): il resto dello schema e le chiavi di `metadata`,",
        "finché `jsonschema` è nel canale testing (ADR-0099).",
        "",
        "## Sulle skill del repo",
        "",
        f"Skill esaminate: {len(vere)}. Bloccate da `check_skills`: {bloccate}.",
        f"Con solo avvisi dello schema: {avvisate}.",
        f"Bocciate da skills-ref: {bocciate_rif}.",
    ]
    for s in vere:
        for e in s.errori_nostri + s.avvisi_nostri + s.errori_riferimento:
            out.append(f"- `{s.nome}`: {_cella(e.splitlines()[0])}")
    out += [
        "",
        "## Sulle sonde",
        "",
        f"I due validatori danno esiti diversi su {len(divergenti)} sonde su {len(righe)}.",
        "",
        "| Sonda | Che cosa prova | Specifica | Nostro | skills-ref | Primo motivo di skills-ref |",
        "|---|---|---|---|---|---|",
    ]
    for r in righe:
        segno = f"**{r.id}**" if r.diverge else r.id
        nostro = _esito(r.nostro)
        if not r.nostro:
            nostro += " (blocca)" if r.blocca else " (avvisa)"
        out.append(f"| {segno} | {_cella(r.regola)} | {_esito(r.spec)} | {nostro} "
                   f"| {_esito(r.riferimento)} | {_cella(r.motivo)} |")
    out += [
        "",
        "## Contro la specifica",
        "",
        f"- Non valide per la specifica e accettate dal nostro: {elenco(lascia)}.",
        f"- Non valide per la specifica che il nostro blocca ({len(ferma)}): {elenco(ferma)}.",
        f"- Non valide per la specifica per cui il nostro avvisa soltanto ({len(dice)}): {elenco(dice)}.",
        f"- Non valide per la specifica e accettate da skills-ref: {elenco(lascia_rif)}.",
        f"- Valide per la specifica e bocciate dal nostro: {elenco(boccia)}.",
        f"- Valide per la specifica e bocciate da skills-ref: {elenco(boccia_rif)}.",
        "",
        "La colonna «Specifica» è un giudizio scritto a mano nelle sonde, sonda per sonda.",
        "",
        "## Che cosa resta fuori dal confronto",
        "",
        "- `validate_skills.py` controlla anche i link relativi, i dati YAML, l'instradamento",
        "  in `AGENTS.md` e gli strati, le regole e le schede delle skill. skills-ref no.",
        "- La specifica ammette qualunque cartella oltre a `scripts/`, `references/` e",
        "  `assets/`, e nessuno dei due le controlla.",
        "- Le sonde sono casi scelti sul frontmatter: un vincolo senza sonda, o un'altra",
        "  forma di YAML, può comportarsi diversamente.",
        "",
    ]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    modo = ap.add_mutually_exclusive_group()
    modo.add_argument("--scrivi", action="store_true", help="riscrive il rapporto")
    modo.add_argument("--check", action="store_true", help="1 se il rapporto è vecchio")
    args = ap.parse_args(argv)
    caricato = carica_riferimento()
    if caricato is None:
        print(f"skills-ref non installato: pip install skills-ref=={VERSIONE}", file=sys.stderr)
        return 3
    if validate_skills._validatore() is None:
        print("jsonschema non installato: pip install -r requirements.txt", file=sys.stderr)
        return 3
    validate, versione = caricato
    testo = rapporto(confronta(validate), skill_vere(validate), versione)
    if args.scrivi:
        RAPPORTO.write_text(testo, encoding="utf-8")
        return 0
    if args.check:
        if RAPPORTO.exists() and RAPPORTO.read_text(encoding="utf-8") == testo:
            return 0
        print(f"{RAPPORTO.name} non corrisponde: rigenera con --scrivi", file=sys.stderr)
        return 1
    print(testo)
    return 0


if __name__ == "__main__":
    sys.exit(main())
