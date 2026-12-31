#!/usr/bin/env python3
"""
check_plans_discipline.py — gate della "regola d'oro" dei piani (ADR-0009).

Blocca (exit 1) un range di commit che modifica file STRUTTURALI del repo
senza aggiornare plans/CHANGELOG.md nello stesso range. Strutturale =
scripts/, skills/, converters/, .github/, plans/adr/ (l'infrastruttura).
Il contenuto di campagna (campaign/, archi 00_-09_, Bestiario/, PG/) NON
è strutturale: le sessioni giocate al tavolo non richiedono changelog.

Eccezione Dependabot (PRATICHE PI-3b, 2026-10-07): se TUTTI i commit del
range che toccano file strutturali sono di dependabot[bot], il gate passa. La
PR di Dependabot e' gia' la sua traccia (cosa, da che versione, a quale), e
prima di questa eccezione le PR #207-#212 venivano bocciate solo per la riga
mancante, aggiunta poi a mano una per una. Basta un commit umano strutturale
nel range, anche una correzione dentro la PR di Dependabot, e la riga torna
obbligatoria.

Colonne del CHANGELOG (P15, 2026-10-23): se il range tocca plans/CHANGELOG.md,
ogni riga di dati (quelle che cominciano con «| 20») deve avere le cinque
colonne data, piano, lotto, riferimento, esito. Un «|» dentro il testo si scrive
«\\|», anche dentro il codice, come vuole GFM. Prima di questo controllo due righe
del 2026-10-12 erano entrate senza esito e sei righe avevano un «|» non
protetto che spezzava la tabella.

Addendum della memoria storica (ADR-0127, 2026-11-12): se il range aggiunge
righe di dati a plans/CHANGELOG.md, deve aggiungere anche almeno una voce
«### MS-NNNN» a plans/MEMORIA-STORICA.md: le decisioni, le misure, le
questioni aperte e i rimandi che la riga del changelog non tiene. Così la
storia entra nel repo al merge, prima che qualcuno accorci la memoria delle
sessioni (che sta fuori dal repo e la CI non vede).

Promemoria ADR (warning, exit 0): se il range introduce una nuova skill,
un nuovo script top-level o tocca i workflow CI senza toccare plans/adr/,
stampa l'invito a valutare un ADR. Non bloccante: «serve un ADR?» non è
decidibile da uno script — la decisione resta umana.

Dove gira:
  - CI (.github/workflows/ci.yml), solo su pull_request, contro il base ref;
  - hook pre-push locale (installato da scripts/install-git-hooks.sh);
    bypass consapevole: `git push --no-verify`.

Uso:
  python3 scripts/check_plans_discipline.py --base origin/main
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path
import sys

CHANGELOG = "plans/CHANGELOG.md"
STORICA = "plans/MEMORIA-STORICA.md"
STRUCTURAL_PREFIXES = ("scripts/", "skills/", "converters/", ".github/", "plans/adr/")
ADR_PREFIX = "plans/adr/"
DEPENDABOT_EMAIL = "49699333+dependabot[bot]@users.noreply.github.com"
CHANGELOG_COLONNE = 5
_SEPARATORE = re.compile(r"(?<!\\)\|")


def git(args: list[str], cwd: str) -> str:
    return subprocess.check_output(["git", *args], cwd=cwd, text=True).strip()


def changed_files(base: str, head: str, cwd: str) -> list[tuple[str, str]]:
    """[(status, path)] tra merge-base(base, head) e head."""
    merge_base = git(["merge-base", "--end-of-options", base, head], cwd)
    out = git(["diff", "--name-status", "--end-of-options", f"{merge_base}..{head}"], cwd)
    rows: list[tuple[str, str]] = []
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        status, path = parts[0][:1], parts[-1]  # per R100 conta la destinazione
        rows.append((status, path))
    return rows


def structural_authors(base: str, head: str, cwd: str) -> set[str]:
    """Email degli autori dei commit (merge esclusi) che toccano file strutturali."""
    merge_base = git(["merge-base", "--end-of-options", base, head], cwd)
    out = git(["log", "--no-merges", "--format=%x00%ae", "--name-only",
               "--end-of-options", f"{merge_base}..{head}"], cwd)
    authors: set[str] = set()
    for block in out.split("\x00")[1:]:
        lines = [x for x in block.splitlines() if x.strip()]
        if lines and any(f.startswith(STRUCTURAL_PREFIXES) for f in lines[1:]):
            authors.add(lines[0])
    return authors


def changelog_righe_storte(testo: str) -> list[tuple[int, int]]:
    """[(numero di riga, colonne)] delle righe di dati che non hanno 5 colonne.

    Conta come GFM: separa sui «|» non preceduti da «\\», e il «|» finale
    della riga è facoltativo.
    """
    storte: list[tuple[int, int]] = []
    for n, riga in enumerate(testo.splitlines(), 1):
        if not riga.startswith("| 20"):
            continue
        r = riga.strip()
        celle = len(_SEPARATORE.findall(r)) - (1 if r.endswith("|") else 0)
        if celle != CHANGELOG_COLONNE:
            storte.append((n, celle))
    return storte


def righe_aggiunte(base: str, head: str, cwd: str, path: str, prefisso: str) -> int:
    """Quante righe che cominciano con `prefisso` il range aggiunge a `path`."""
    diff = git(["diff", "--unified=0", "--end-of-options", f"{base}...{head}", "--", path], cwd)
    return sum(1 for r in diff.splitlines()
               if r.startswith("+" + prefisso) and not r.startswith("+++"))


def needs_adr_reminder(rows: list[tuple[str, str]]) -> list[str]:
    reasons = []
    for status, path in rows:
        if status == "A" and path.startswith("skills/") and path.endswith("/SKILL.md"):
            reasons.append(f"nuova skill: {path}")
        if status == "A" and path.startswith("scripts/") and path.count("/") == 1 \
                and (path.endswith(".py") or path.endswith(".sh")):
            reasons.append(f"nuovo script top-level: {path}")
        if path.startswith(".github/workflows/"):
            reasons.append(f"workflow CI modificato: {path}")
    return reasons


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--base", default="origin/main", help="ref di confronto (default: origin/main)")
    ap.add_argument("--head", default="HEAD", help="ref da verificare (default: HEAD)")
    ap.add_argument("--repo-root", default=".", help="root del repo git")
    ap.add_argument("--json", action="store_true",
                    help="emette il report in JSON (opt-in) invece del testo")
    args = ap.parse_args()

    def _emit(code: int, status: str, **extra) -> int:
        if args.json:
            print(json.dumps({"tool": "check_plans_discipline", "ok": code == 0,
                              "status": status, **extra}, indent=2, ensure_ascii=False))
        return code

    try:
        rows = changed_files(args.base, args.head, args.repo_root)
    except subprocess.CalledProcessError:
        # Clone shallow o ref assente: meglio un gate saltato E dichiarato
        # che un falso rosso — la CI usa fetch-depth: 0 apposta.
        if not args.json:
            print(f"⚠ check_plans_discipline: impossibile calcolare il diff "
                  f"{args.base}..{args.head} (clone shallow? ref mancante?) — gate SALTATO")
        return _emit(0, "skipped-no-diff")

    paths = [p for _, p in rows]
    changelog = Path(args.repo_root) / CHANGELOG
    if CHANGELOG in paths and changelog.exists():
        storte = changelog_righe_storte(changelog.read_text(encoding="utf-8"))
        if storte:
            if args.json:
                return _emit(1, "changelog-colonne", righe=[n for n, _ in storte])
            print(f"✗ {CHANGELOG}: righe senza le {CHANGELOG_COLONNE} colonne "
                  "| data | piano | lotto | riferimento | esito |")
            for n, celle in storte[:15]:
                print(f"    - riga {n}: {celle} colonne")
            print("  Un «|» dentro il testo si scrive «\\|», anche fra apici inversi.")
            return 1
    if CHANGELOG in paths:
        nuove_righe = righe_aggiunte(args.base, args.head, args.repo_root, CHANGELOG, "| 20")
        nuove_voci = righe_aggiunte(args.base, args.head, args.repo_root, STORICA, "### MS-")
        if nuove_righe and not nuove_voci:
            if args.json:
                return _emit(1, "memoria-storica-missing", righe_changelog=nuove_righe)
            print(f"✗ ADDENDUM MANCANTE (ADR-0127): il range aggiunge {nuove_righe} righe a "
                  f"{CHANGELOG} ma nessuna voce a {STORICA}.")
            print("  Aggiungi in coda almeno una voce «### MS-NNNN · AAAA-MM-GG · titolo» con")
            print("  Data, PR, ADR, Temi, Origine, Testo: decisioni, misure, questioni aperte,")
            print("  rimandi che la riga del changelog non tiene. Modello nel file stesso;")
            print("  verifica con `python3 scripts/memoria_storica.py --check`.")
            return 1
    structural = [p for p in paths if p.startswith(STRUCTURAL_PREFIXES)]
    if not structural:
        if not args.json:
            print("✓ check_plans_discipline: nessun file strutturale nel range — ok")
        return _emit(0, "no-structural-changes")

    if CHANGELOG not in paths and structural_authors(
            args.base, args.head, args.repo_root) == {DEPENDABOT_EMAIL}:
        if not args.json:
            print(f"✓ check_plans_discipline: {len(structural)} file strutturali, tutti "
                  f"da commit di Dependabot — la PR e' la traccia (PI-3b), riga non richiesta")
        return _emit(0, "dependabot-only", structural=structural)

    if CHANGELOG not in paths:
        if args.json:
            return _emit(1, "changelog-missing", structural=structural)
        print("✗ REGOLA D'ORO VIOLATA (skill rumblingstone-plans / ADR-0009):")
        print(f"  il range modifica {len(structural)} file strutturali ma NON tocca {CHANGELOG}.")
        for p in structural[:15]:
            print(f"    - {p}")
        if len(structural) > 15:
            print(f"    … e altri {len(structural) - 15}")
        print("  Aggiungi la riga di tracciatura: | data | piano | lotto | PR/commit | esito |")
        print("  (e aggiorna plans/INDEX.md se il lavoro chiude/avanza un piano).")
        return 1

    reasons = needs_adr_reminder(rows)
    adr_reminders = sorted(set(reasons)) if (reasons and not any(
        p.startswith(ADR_PREFIX) for p in paths)) else []
    if args.json:
        return _emit(0, "ok", structural=structural, adr_reminders=adr_reminders)

    print(f"✓ check_plans_discipline: {len(structural)} file strutturali + riga in {CHANGELOG} — ok")
    if adr_reminders:
        print("⚠ PROMEMORIA ADR (non bloccante): il range contiene scelte potenzialmente")
        print("  strutturali senza alcun tocco a plans/adr/ — valuta se serve un ADR:")
        for r in adr_reminders:
            print(f"    - {r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
