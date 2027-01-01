#!/usr/bin/env python3
"""
dm.py — CLI unica del DM RumblingStone (orchestratore, MAI logica).

Un solo punto d'ingresso per il flusso pre/durante/post sessione del
DM-CAMPAIGN-PLAYBOOK. Ogni sottocomando invoca gli script esistenti in
`scripts/` senza duplicarne una riga (ADR-0002); gli script restano
invocabili singolarmente. Solo stdlib; idempotente. Le scritture di canone
(`campaign/state.md`) avvengono SOLO via `session end` → `state_apply.py`,
col triplo vincolo di ADR-0007: branch di gruppo (mai main), conferma
diff del DM, regioni marcate `auto:`.

Sottocomandi (fase del Playbook tra parentesi):
    prep      (§2)   catalogo → incontri → mappa → loot per la prossima sessione
    maps      (prep) render SVG / valida le griglie emoji / texture: il tema con le
                     texture CC0 per tutte le mappe / pianta: lo stile delle piante
                     (ADR-0102) / citta: le piante delle città del repo, o l'URL
                     di una scheda Watabou /
                     misura: la resa misurata, simboli e terreni (ADR-0086)
    asset     (prep) texture e oggetti CC0 del tema texture (texture, oggetti) e
                     asset di 2-Minute Tabletop per il tema dipinto: installa,
                     stato, controlla (R4 di PIANO-RESA-E-ASSET-DELLE-MAPPE)
    post      (§4)   ledger XP → proposta diff state.md → checklist §4
    session   (§4+§7) ciclo su branch-per-gruppo (ADR-0007): end/next/status/branch
    gruppo    (§7)   gruppo nuovo da un modulo: ramo, reset, stato derivato (4f-4)
    recap     (§4.6) recap spoiler-safe per i player (+ --hype → Homebrewery)
    handout   (prep) handout giocatori in markdown Homebrewery V3
    bestiario (prep) i cinque script delle creature: estrai, deriva, attributi,
                     creatura, conformita
    regole    (prep) il lavoro sulle regole: verifica (verifica_scheda), estrai-classi,
                     estrai-liste (gli estrattori di plans/esperimenti/, ADR-0099)
    prosa     (prep) la catena della prosa in ordine (ADR-0101): misura, ciclo,
                     mqm, sintassi, coerenza, domande, migliora, cieco, banco, voto
    sistemi   (tutte) i sistemi di gioco (ADR-0111): quali sono attivi, il sistema
                     di un file (--di), la matrice strumenti × sistemi, il
                     cancello (--check); i flag passano a scripts/sistemi.py
    mappa-dipinta (prep) la pipeline ibrida delle mappe dipinte (ADR-0186): piano,
                     prepara, pittura (stampa il comando Kaggle; spinge solo con
                     --lancia e a regola delle 4 ore rispettata), cpu, misure
    skills    (manutenzione) build/sync pipeline skill multi-agente
    doctor    (tutte) diagnosi ambiente e freschezza del catalogo

Esempi:
    python3 scripts/dm.py prep --el 13 --env forest --factions red-hand
    python3 scripts/dm.py maps validate
    python3 scripts/dm.py post --session 2026-05-03_session-3.md
    python3 scripts/dm.py recap --hype
    python3 scripts/dm.py handout --tipo lettera --da bozza.md
    python3 scripts/dm.py bestiario creatura --gs 7 --ruolo bruto
    python3 scripts/dm.py regole verifica Bestiario --check
    python3 scripts/dm.py prosa coerenza fatti "07_il Portale Della Forgia Eterna"
    python3 scripts/dm.py sistemi --di "10-stand-alone/Il-Drappo-di-Tarsilia/README.md"
    python3 scripts/dm.py doctor

I flag non riconosciuti da `prep`/`recap` vengono inoltrati allo script
sottostante (es. `--seed`, `--narrative`): vedi `<script>.py --help`.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
REPO = SCRIPTS.parent
CATALOG = SCRIPTS / "monster_catalog.yaml"
CATALOG_STALE_DAYS = 7  # oltre → suggerisce il refresh

# ---------------------------------------------------------------- helpers


def run(script: str, *args: str, check: bool = True) -> int:
    """Esegue uno script del toolkit col medesimo interprete Python."""
    path = SCRIPTS / script
    if not path.exists():
        print(f"[dm] ✗ script mancante: {path}", file=sys.stderr)
        return 1
    if script.endswith(".sh"):
        cmd = ["bash", str(path), *args]
    else:
        cmd = [sys.executable, str(path), *args]
    # Su stderr: stdout e' dello script, e chi legge dati (JSON, lotto 4f-4 e
    # il menu del piano CICLO-DI-SESSIONE) non deve trovarci righe del tramite.
    print(f"[dm] → {' '.join(cmd[1:] if cmd[0] != 'bash' else cmd)}", file=sys.stderr)
    rc = subprocess.call(cmd, cwd=REPO)
    if check and rc != 0:
        print(f"[dm] ✗ {script} è uscito con codice {rc}", file=sys.stderr)
    return rc


def catalog_age_days() -> float | None:
    if not CATALOG.exists():
        return None
    return (time.time() - CATALOG.stat().st_mtime) / 86400.0


def ensure_catalog(refresh: bool) -> None:
    age = catalog_age_days()
    if refresh or age is None:
        run("build_monster_catalog.py")
    elif age > CATALOG_STALE_DAYS:
        print(f"[dm] ⚠ catalogo mostri vecchio di {age:.0f} giorni — "
              f"rigenera con `dm.py prep --refresh` se hai aggiunto statblock")


# ------------------------------------------------------------ subcommands


def cmd_prep(args: argparse.Namespace, extra: list[str]) -> int:
    ensure_catalog(args.refresh)
    enc = []
    if args.el is not None:
        enc += ["--el", str(args.el)]
    if args.env:
        enc += ["--env", args.env]
    rc = run("suggest_encounter.py", *enc, *extra)
    if args.env:
        rc |= run("suggest_map.py", "--env", args.env)
    else:
        rc |= run("suggest_map.py", "--list")
    if args.el is not None:
        rc |= run("suggest_loot.py", "--el", str(args.el))
    print("[dm] ✓ prep: rivedi le proposte sopra; niente è stato scritto nel canone")
    return rc


def cmd_maps(args: argparse.Namespace, extra: list[str]) -> int:
    if args.action == "validate":
        return run("validate_maps.py", "--repo-root", str(REPO))
    if args.action == "texture":
        # il tema texture di tutte le mappe (D14 di RESA-ASSET): prima le texture CC0
        rc = run("build_texture_cc0.py", "--check") or run("build_oggetti_cc0.py", "--check")
        return rc or run("render_map_svg.py", "--tutti-i-master", "--tema", "texture")
    if args.action == "misura":
        # la resa misurata (ADR-0086): senza argomenti, il cancello della CI
        return run("misura_resa.py", *(args.files or ["--check"]), *extra)
    if args.action == "pianta":
        # il tema delle piante (ADR-0102): i master indicati, o le cartelle che l'hanno adottato
        return run("render_map_svg.py", "--tema", "pianta", *(args.files or ["--tutti-i-master"]), *extra)
    if args.action == "citta":
        # le piante delle città del repo (ADR-0102), o l'URL di una scheda Watabou
        if len(args.files) == 1 and args.files[0].endswith(".watabou.json"):
            return run("watabou_citta.py", *args.files, *extra)
        if len(args.files) > 1:
            print("[dm] uso: dm.py maps citta [rethmar|dauth|channathgate] [--check] "
                  "oppure dm.py maps citta <scheda>.watabou.json [--export svg]")
            return 2
        return run("genera_pianta_citta.py", *(args.files or ["--tutte"]), *extra)
    if not args.files:
        print("[dm] uso: dm.py maps render <file.md ...> — file con griglie emoji "
              "(gli SVG finiscono in rendered/ accanto al sorgente)")
        return 2
    return run("render_map_svg.py", *args.files, *extra)


#: `dm.py bestiario <azione>` → lo script delle creature che la fa. Gli script
#: restano invocabili per nome, perché la CI e il manifest li chiamano così
#: (`PIANO-QUALITA-DEL-CODICE` §8, E9).
BESTIARIO = {
    "estrai": "extract_statblocks.py",
    "deriva": "derive_statblocks.py",
    "attributi": "genera_attributi.py",
    "creatura": "genera_creatura.py",
    "conformita": "conformita_statblocchi.py",
}


#: `dm.py prosa <azione>` → lo script della catena della prosa (ADR-0101), nell'ordine
#: in cui si usano: prima si misura, poi si controllano fatti e domande, poi si
#: riscrive e decide il DM al cieco. Gli ultimi due sono il banco delle skill di
#: scrittura e del modello locale (ADR-0089).
PROSA = {
    "misura": "misura_craft.py",
    "ciclo": "ciclo_prosa.py",
    "mqm": "punteggio_mqm.py",
    "sintassi": "misura_sintassi.py",
    "coerenza": "coerenza_campagna.py",
    "domande": "domande_developer.py",
    "migliora": "migliora_prosa.py",
    "cieco": "cieco_versioni.py",
    "banco": "banco_prosa_locale.py",
    "voto": "voto_scrittura.py",
}


#: `dm.py regole <azione>` → lo strumento del lavoro sulle regole (GUIDA-AGGIUNGERE-REGOLE).
#: I due estrattori restano in `plans/esperimenti/` (ADR-0099, nessuna promozione):
#: i percorsi sono assoluti, `run()` li usa così come sono.
REGOLE = {
    "verifica": "verifica_scheda.py",
    "estrai-classi": str(REPO / "plans/esperimenti/classi-manuali-35-2026-11-12/estrai_classi.py"),
    "estrai-liste": str(REPO / "plans/esperimenti/incantesimi-35-2026-11-12/estrai_liste_dndtools.py"),
}


def cmd_asset(args: argparse.Namespace, extra: list[str]) -> int:
    if args.action == "texture":
        return run("build_texture_cc0.py", *extra)
    if args.action == "oggetti":
        # gli oggetti di scena del tema texture, dai modelli 3D CC0 (R4-ter, D17)
        return run("build_oggetti_cc0.py", *extra)
    return run("asset_2mtt.py", args.action, *extra)


def cmd_ambiente(args: argparse.Namespace, extra: list[str]) -> int:
    # l'ambiente completo col registro e il rollback (AMBIENTE A5c-A5d, D1)
    return run("ambiente.py", args.action, *extra)


#: `dm.py mappa-dipinta <azione>` → `mappa_dipinta.py <azione>` (ADR-0186, R-288).
MAPPA_DIPINTA = {
    "piano": "i passi in ordine, i parametri e ciò che il comando non fa",
    "prepara": "pianta → ritaglio e Canny, e confronto col Canny dei kernel",
    "pittura": "il comando Kaggle; spinge solo con --lancia e a regola delle 4 ore rispettata",
    "cpu": "colore, muri, contrasto, strati sulla CPU",
    "misure": "contro gli AP, gate sugli oggetti, muri e pavimento",
}


def cmd_bestiario(args: argparse.Namespace, extra: list[str]) -> int:
    if not args.action and "--json" in extra:
        # R-235: le azioni come dato, per chi non vuole leggere l'elenco a righe
        print(json.dumps({"versione": 1, "azioni": BESTIARIO}, ensure_ascii=False, indent=1))
        return 0
    if not args.action:
        print("[dm] uso: dm.py bestiario <azione> [flag dello script]")
        for azione, script in BESTIARIO.items():
            print(f"      {azione:11} → {script}")
        print("[dm] i flag passano allo script: `dm.py bestiario <azione> --help`")
        return 2
    return run(BESTIARIO[args.action], *extra)


def cmd_prosa(args: argparse.Namespace, extra: list[str]) -> int:
    if not args.action:
        print("[dm] uso: dm.py prosa <azione> [flag dello script]")
        for azione, script in PROSA.items():
            print(f"      {azione:9} → {script}")
        print("[dm] i flag passano allo script: `dm.py prosa <azione> --help`")
        return 2
    return run(PROSA[args.action], *extra)


def cmd_mappa_dipinta(args: argparse.Namespace, extra: list[str]) -> int:
    if not args.action:
        print("[dm] uso: dm.py mappa-dipinta <azione> [flag dello script]")
        for azione, cosa in MAPPA_DIPINTA.items():
            print(f"      {azione:9} {cosa}")
        print("[dm] i flag passano allo script: `dm.py mappa-dipinta <azione> --help`")
        return 2
    return run("mappa_dipinta.py", args.action, *extra)


def cmd_regole(args: argparse.Namespace, extra: list[str]) -> int:
    if not args.action:
        print("[dm] uso: dm.py regole <azione> [flag dello script]")
        for azione, script in REGOLE.items():
            print(f"      {azione:14} → {Path(script).name}")
        print("[dm] i flag passano allo script: `dm.py regole verifica --help`")
        return 2
    if args.action != "verifica" and {"-h", "--help"} & set(extra):
        # gli estrattori leggono il primo argomento come percorso: con `--help`
        # riscriverebbero il file di dati del plugin. Non si lanciano.
        print(f"[dm] {args.action}: lo script non ha --help e scrive i dati; "
              "uso: <cartella delle pagine> [--pcgen <clone>] [--check] (vedi GUIDA-AGGIUNGERE-REGOLE)")
        return 2
    return run(REGOLE[args.action], *extra)


def cmd_regola(args: argparse.Namespace, extra: list[str]) -> int:
    """R-297: consulta in sola lettura le regole nei dati dei plugin di sistema.

    Passa dall'esecutore unico di R-235 (allowlist, schema, busta): qui si traducono
    solo gli argomenti e si riportano uscita e codice dello strumento `regola_consulta`.
    """
    from dmcore import esecutore
    if args.chiave is not None and not args.chiave.strip():
        print("[dm] regola: la chiave e' vuota (senza chiave si elencano le voci)", file=sys.stderr)
        return 2
    argomenti: dict = {k: v for k, v in (("capacita", args.capacita), ("chiave", args.chiave),
                                         ("sistema", args.sistema)) if v}
    if args.json:
        argomenti["json"] = True
    if extra:
        print(f"[dm] regola: argomenti non previsti: {' '.join(extra)}", file=sys.stderr)
        return 2
    busta = esecutore.chiama(esecutore.carica(), "regola_consulta", argomenti)
    if busta["errore"]:
        print(f"[dm] regola: {busta['messaggio']}", file=sys.stderr)
        return 2
    sys.stdout.write(busta["stdout"])
    sys.stderr.write(busta["stderr"])
    return busta["codice"]


def cmd_sistemi(args: argparse.Namespace, extra: list[str]) -> int:
    # nessuna azione: i flag (--di, --check, --json, --skill, …) sono di
    # sistemi.py, e `dm.py sistemi --help` stampa il suo aiuto (ADR-0111)
    return run("sistemi.py", *extra)


def cmd_post(args: argparse.Namespace, extra: list[str]) -> int:
    rc = run("update_xp.py", *extra)
    sync = ["--session", args.session] if args.session else []
    rc |= run("state_sync.py", *sync)
    print(
        "\n[dm] ✓ post-sessione: XP aggiornati, diff state.md PROPOSTO sopra "
        "(applicalo a mano).\n"
        "[dm] Checklist Playbook §4 rimanente:\n"
        "      1. rinomina il draft in campaign/sessions/YYYY-MM-DD_session-N.md\n"
        "      2. applica il diff a campaign/state.md (§0 dashboard incluso)\n"
        "      3. aggiorna i PNG cambiati (campaign/npcs/ · PNG/)\n"
        "      4. commit & push\n"
        "      5. 1-2 giorni prima della prossima: `dm.py recap --hype`"
    )
    return rc


def cmd_recap(args: argparse.Namespace, extra: list[str]) -> int:
    rec = []
    if args.last_n != 1:
        rec += ["--last-n", str(args.last_n)]
    if args.pdf:
        rec += ["--pdf"]
    rc = run("session_recap.py", *rec, *extra)
    if args.hype and rc == 0:
        rc = run("hype_homebrew.py")
    return rc


def cmd_handout(args: argparse.Namespace, extra: list[str]) -> int:
    ho = ["--handout", args.tipo]
    if args.da:
        ho += ["--da", args.da]
    if args.out:
        ho += ["--out", args.out]
    return run("hype_homebrew.py", *ho, *extra)


def cmd_hype(args: argparse.Namespace, extra: list[str]) -> int:
    # Homebrewery self-hosted (K-B4/K-B5, K-D5): wrapper sui comandi ufficiali
    # Gli script sono tool del plugin «homebrewery» (R-236): spento il plugin, non parte niente.
    tool, script = {"setup": ("homebrewery_setup", "setup.sh"), "start": ("homebrewery_start", "start.sh"),
                    "docker": ("homebrewery_docker", "setup-docker.sh"),
                    "docker-stop": ("homebrewery_docker_stop", "stop-docker.sh")}[args.action]
    from dmcore import integrazioni as ig
    plugin, acceso = ig.appartenenza().get(tool, ("", True))
    if not acceso:
        print(f"[dm] ✗ hype {args.action}: il plugin «{plugin}» è spento ({ig.FILE}). Per riaccenderlo: "
              f"python3 scripts/dm.py integrazioni abilita {plugin}", file=sys.stderr)
        return 2
    return run(f"homebrew-local/{script}", *extra)


def cmd_dossier(args: argparse.Namespace, extra: list[str]) -> int:
    # Dossier DM (K-B7): fotografia di state.md in veste Homebrewery, SOLO DM
    return run("dm_dossier.py", *extra)


def cmd_prompts(args: argparse.Namespace, extra: list[str]) -> int:
    # Prompt immagine dell'arco (ADR-0015): lo script estrae le scene,
    # i prompt li scrive l'agente/DM nelle schede generate
    po = [args.arc]
    if args.out:
        po += ["-o", args.out]
    if args.list:
        po += ["--list"]
    return run("extract_scene_prompts.py", *po, *extra)


def cmd_booklet(args: argparse.Namespace, extra: list[str]) -> int:
    # Booklet HTML «pergamena» (stile canonico del Palio) da manifest JSON
    bo = [args.manifest]
    if args.out:
        bo += ["--out", args.out]
    if args.format:
        bo += ["--format", args.format]
    rc = run("build_booklet_html.py", *bo, *extra)
    if rc == 0 and (args.pdf or args.pdf_all):
        # ADR-0013 §5-bis: PDF A4 via Chromium headless — --pdf = pagine ✉
        # player (da inviare), --pdf-all = TUTTE le schede (anche ⚠ DM)
        ex = ["--all"] if args.pdf_all else []
        rc = run("export_booklet_pdf.py", args.manifest, *ex)
    return rc


# ---------------------------------------------------------- volume (G3)

#: I mestieri, **nell'ordine in cui si chiamano**. E' la cosa che la ricerca sul
#: colophon Paizo ha trovato mancante (§C, «la combinazione»): le skill c'erano
#: tutte, nessun documento diceva in che ordine si usano per fare un volume. Chi
#: ne salta uno se ne accorge in copisteria.
#:
#: `stampa` assorbe il `dm.py stampa` promesso dall'audit di agosto e mai fatto.
PASSI_VOLUME = ("prosa", "lingua", "manifest", "colophon", "schermo", "stampa", "struttura", "imposizione")


def _colophon_del_manifest(mp: Path) -> tuple[bool, str]:
    """Il volume ha un colophon, e la sua data e' scritta invece che dedotta?

    ADR-0023. Non e' un controllo di schema — quello lo fa `validate_booklets` —
    e' la domanda dell'editore: **questo volume dice di chi e', che versione e'
    e cosa se ne puo' fare?** Un volume anonimo si stampa lo stesso.
    """
    try:
        man = json.loads(mp.read_text(encoding="utf-8"))
    except Exception as e:
        return False, f"manifest illeggibile: {e}"
    col = man.get("colophon")
    if not col:
        return False, ("nessun colophon: il volume esce anonimo, senza versione "
                       "ne' regime d'uso (ADR-0023)")
    mancanti = [k for k in ("versione", "data", "autori", "licenza") if not col.get(k)]
    if mancanti:
        return False, "colophon incompleto, mancano: " + ", ".join(mancanti)
    return True, (f"{col.get('edizione', 'edizione')} {col['versione']} · "
                  f"{col['data']} · {col['autori']}")


def cmd_volume(args: argparse.Namespace, extra: list[str]) -> int:
    """La catena dei mestieri in ordine, da un manifest a un volume."""
    mp = Path(args.manifest)
    if not mp.is_absolute():
        mp = REPO / mp
    if not mp.is_file():
        print(f"[dm] \u2717 manifest inesistente: {args.manifest}", file=sys.stderr)
        return 2

    salta = set(args.salta or [])
    solo = set(args.solo or [])
    passi = [x for x in PASSI_VOLUME
             if (not solo or x in solo) and x not in salta]
    if not args.stampa and not solo:
        passi = [x for x in passi if x not in ("stampa", "struttura", "imposizione")]
    if args.imposto and "imposizione" not in passi and not salta:
        passi.append("imposizione")

    capitoli = []
    try:
        man = json.loads(mp.read_text(encoding="utf-8"))
        capitoli = [str((mp.parent / c["file"]).resolve().relative_to(REPO))
                    for c in man.get("chapters", [])
                    if (mp.parent / c["file"]).is_file()]
    except Exception:
        pass

    print(f"[dm] volume \u2014 {mp.name}")
    print("[dm] passi: " + " \u2192 ".join(passi) + "\n")
    esiti: list[tuple[str, str, str]] = []
    duro = 0

    for passo in passi:
        print(f"\u2500\u2500 {passo} " + "\u2500" * max(0, 60 - len(passo)))
        if passo == "prosa":
            # Misura, non blocca: la norma e' `italiano-nativo.md`, questo la
            # conta (ADR-0025). Un gate rumoroso che blocca viene disattivato.
            rc = run("validate_prosa.py", *capitoli, check=False) if capitoli else 0
            esiti.append((passo, "\u26a0" if rc else "\u2713",
                          "rilievi di prosa: guardali" if rc else "nessun calco, nessun tic"))
        elif passo == "lingua":
            rc = run("validate_lingua.py", *capitoli, check=False) if capitoli else 0
            esiti.append((passo, "\u26a0" if rc else "\u2713",
                          "refusi meccanici" if rc else "nessun refuso"))
        elif passo == "manifest":
            rc = run("validate_booklets.py", check=False)
            if rc:
                duro = rc
            esiti.append((passo, "\u2717" if rc else "\u2713",
                          "schema o parita' fra le catene" if rc else "schema e parita' ok"))
            if rc:
                break
        elif passo == "colophon":
            ok, dettaglio = _colophon_del_manifest(mp)
            print(("  \u2713 " if ok else "  \u26a0 ") + dettaglio)
            esiti.append((passo, "\u2713" if ok else "\u26a0", dettaglio))
        elif passo == "schermo":
            rc = run("build_booklet_html.py", str(mp), check=False)
            if rc:
                duro = rc
            esiti.append((passo, "\u2717" if rc else "\u2713",
                          "compilazione HTML fallita" if rc else "HTML costruito"))
            if rc:
                break
        elif passo == "stampa":
            rc = run("export_booklet_typst.py", str(mp), "--all", check=False)
            if rc == 2:
                esiti.append((passo, "\u25cb", "typst assente: il volume da stampa "
                                                "si fa quando c'e' (ADR-0027)"))
                continue
            if rc:
                duro = rc
            esiti.append((passo, "\u2717" if rc else "\u2713",
                          "compilazione Typst fallita" if rc else "PDF con segnalibri"))
            if rc:
                break
        elif passo == "struttura":
            # Lo standard del volume (ADR-0122): S1-S5 contro le soglie dei
            # riferimenti. Canale testing: avvisa, non ferma il volume.
            rc = run("misura_distanza_pagine.py", "--volume", "--check",
                     "--manifest", str(mp), check=False)
            esiti.append((passo, "\u26a0" if rc else "\u2713",
                          "sotto le soglie degli AP di riferimento: guardale" if rc
                          else "introduzioni, chiavi, mappe, appendice e PNG come gli AP"))
        elif passo == "imposizione":
            esiti.append(_imponi(mp))

    print("\n[dm] volume \u2014 riepilogo")
    for nome, segno, dettaglio in esiti:
        print(f"  {segno} {nome:12} {dettaglio}")

    # Il cancello d'uscita. Non e' automatizzabile e non si finge che lo sia: si
    # DICE, qui, perche' questo e' il momento in cui un volume sta per uscire ed
    # e' esattamente il punto in cui il lotto E aveva trovato il buco — una
    # regola scritta che nessuno carica non e' una regola.
    print("\n  \u26a0 Prima che questo volume esca dal repo: il cancello \u00a77 di "
          "docs/how-to/GUIDA-CONDIVISIONE-IP.md.\n"
          "    Uso privato al tavolo: nessun cancello. Fuori di li', quelle cinque "
          "domande vengono prima — e se c'\u00e8 di mezzo del denaro, ci si ferma "
          "(ADR-0005).")
    return duro


def cmd_corredo(args: argparse.Namespace, extra: list[str]) -> int:
    """«Genera il booklet» vuol dire il corredo intero della serata.

    La norma e' `rumblingstone-automation`, «Il corredo della serata». Prima si
    controlla che il corredo sia completo, poi si fa ogni volume con la catena
    di `volume`, poi si misurano i PDF. Un corredo con un pezzo mancante non si
    compila: un volume fatto senza i suoi fogli e' un volume sbagliato con
    l'aria di essere andato bene.
    """
    cp = Path(args.corredo)
    if not cp.is_absolute():
        cp = REPO / cp
    if not cp.is_file():
        print(f"[dm] \u2717 corredo inesistente: {args.corredo}", file=sys.stderr)
        return 2
    print(f"[dm] corredo \u2014 {cp.name}: prima i pezzi")
    if run("validate_corredo.py", str(cp), check=False):
        print("[dm] \u2717 corredo incompleto: nessun volume compilato", file=sys.stderr)
        return 1
    dato = json.loads(cp.read_text(encoding="utf-8"))
    manifest = [dato["booklet_dm"], dato["fogli_giocatori"], *dato.get("approfondimento", [])]
    duro = 0
    for m in manifest:
        ns = argparse.Namespace(manifest=str(cp.parent / m), stampa=args.stampa,
                                imposto=False, solo=None, salta=None)
        rc = cmd_volume(ns, [])
        # La catena Homebrewery legge lo stesso manifest: si rifà insieme, o il
        # .hb.md racconta la versione di prima (ADR-0003).
        rc = rc or run("build_booklet_html.py", str(cp.parent / m), "--format", "hb",
                       check=False)
        duro = duro or rc
        print()
    if duro:
        return duro
    if args.stampa:
        print(f"[dm] corredo \u2014 {cp.name}: i PDF, misurati")
        return run("validate_corredo.py", str(cp), "--pdf", check=False)
    return 0


#: A5 in punti tipografici: il formato della pagina del libretto.
A5_PT = (419.53, 595.28)


def _in_a5(pdf: Path, dest: Path) -> Path:
    """Il PDF con le pagine A5. Un volume A4 si riduce al 71%, come faceva pdfcpu.

    pdfimpose mette le pagine affiancate senza scalarle: un A4 darebbe un foglio
    A3. Il volume A5 (`--formato a5`) passa com'è, ed è quello da preferire,
    perché tiene il corpo del testo a 9,6 pt (tema-rumblingstone.typ).
    """
    import pymupdf  # arriva con pdfimpose
    doc = pymupdf.open(pdf)
    r = doc[0].rect
    if r.width <= A5_PT[0] * 1.02 and r.height <= A5_PT[1] * 1.02:
        return pdf
    ridotto = pymupdf.open()
    for i in range(len(doc)):
        pg = ridotto.new_page(width=A5_PT[0], height=A5_PT[1])
        pg.show_pdf_page(pg.rect, doc, i)
    ridotto.save(dest, garbage=3, deflate=True)
    return dest


def _imponi(mp: Path) -> tuple[str, str, str]:
    """Il libretto da piegare (ADR-0027, motore pdfimpose da ADR-0116). Degrada pulito."""
    sys.path.insert(0, str(SCRIPTS))
    import binari
    lib = binari.per_nome("pdfimpose")
    pdf = mp.parent / f"{mp.stem.replace('.manifest', '')}-STAMPA.pdf"
    if not binari.disponibile("pdfimpose"):
        return ("imposizione", "\u25cb", "pdfimpose assente: " + lib.ripiego)
    if not pdf.is_file():
        return ("imposizione", "\u25cb", "nessun PDF da imporre (serve il passo «stampa»)")
    fuori = pdf.with_name(pdf.stem + "-LIBRETTO.pdf")
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        sorgente = _in_a5(pdf, Path(tmp) / "a5.pdf")
        # Segnatura 2x1: due pagine A5 affiancate su un foglio A4 orizzontale.
        # Con --format A4 pdfimpose ingrandirebbe di poco le pagine (ADR-0116).
        esito = subprocess.run(
            [sys.executable, "-m", "pdfimpose", "saddle", "--signature", "2x1",
             "--output", str(fuori), str(sorgente)],
            capture_output=True, text=True)
    if esito.returncode != 0:
        return ("imposizione", "\u2717", (esito.stderr or "pdfimpose fallito").strip()[-120:])
    return ("imposizione", "\u2713",
            f"{fuori.name} \u2014 da piegare. Non si versiona: l'output di pdfimpose "
            f"non e' byte-identico (ADR-0027)")


def cmd_session(args: argparse.Namespace, extra: list[str]) -> int:
    # Ciclo di vita sessione su branch-per-gruppo (ADR-0007) — solo orchestrazione
    if args.action == "status":
        return run("campaign_branch.py", "status", check=False)
    if args.action == "branch":
        ens = ["--group", args.group] if args.group else []
        return run("campaign_branch.py", "ensure", *ens)
    if args.action == "next":
        nx = []
        if args.last_n != 1:
            nx += ["--last-n", str(args.last_n)]
        if args.hype:
            nx += ["--hype"]
        return run("next_session.py", *nx, *extra)
    if args.action == "recap":
        # recap per-PG (Lotto D): policy in session_recap/dmcore.visibility,
        # veste in hype_homebrew --pg; senza --pg equivale a `dm.py recap`
        rec = ["--pg", args.pg] if args.pg else []
        if args.last_n != 1:
            rec += ["--last-n", str(args.last_n)]
        rc = run("session_recap.py", *rec, *extra)
        if args.hype and rc == 0:
            rc = run("hype_homebrew.py", *(["--pg", args.pg] if args.pg else []))
        return rc
    # action == "end": guardia → (wizard se serve) → ledger XP → apply → residuo
    rc = run("campaign_branch.py", "guard")
    if rc != 0:
        return rc
    if not args.session:
        # nessun log indicato: il wizard lo crea ora (Lotto B); state_apply
        # senza --session prenderà poi proprio l'ultimo file scritto
        rc = run("session_wizard.py")
        if rc != 0:
            return rc
    rc = run("update_xp.py")
    ses = ["--session", args.session] if args.session else []
    if args.yes:
        ses += ["--yes"]
    rc |= run("state_apply.py", *ses, "--commit", *extra)
    if rc != 0:
        # prima stampava «✓ … committate» anche con state_apply uscito a 2
        print(
            "\n[dm] ✗ session end incompleto: un passo sopra è fallito, e "
            "niente è stato committato da lui. Controlla il messaggio, "
            "correggi e rilancia.",
            file=sys.stderr,
        )
        return rc
    print(
        "\n[dm] ✓ session end: ledger XP aggiornato, regioni marcate di "
        "state.md applicate (su conferma) e committate.\n"
        "[dm] Residuo manuale (Playbook §4): prosa/PNG di state.md dalle "
        "proposte sopra, poi `dm.py session next --hype` quando vuoi il "
        "brief della prossima sessione."
    )
    return rc


def cmd_gruppo(args: argparse.Namespace, extra: list[str]) -> int:
    # Playbook §7, lotto 4f-4: il DM risponde a un modulo, lo script scrive
    opts = []
    if args.answers:
        opts += ["--answers", args.answers]
    if args.domande:
        opts += ["--domande"]
    if args.dry_run:
        opts += ["--dry-run"]
    return run("gruppo_nuovo.py", *opts, *extra, check=False)


def cmd_skills(args: argparse.Namespace, extra: list[str]) -> int:
    if args.action == "sync":
        return run("sync-skills.sh", *extra)
    return run("build-skills.sh", "--no-deploy" if args.no_deploy else "", *extra)


def cmd_doctor(args: argparse.Namespace, extra: list[str]) -> int:
    """`doctor` a righe per chi legge; con `--json` (R-235) un solo oggetto JSON su stdout.

    I controlli sono le righe che il doctor gia' stampa (`✓` ok, `⚠` avviso, `○`
    nota): con `--json` si raccolgono invece di scriversi, e il codice di uscita
    resta quello di sempre.
    """
    from dmcore import doctor_plugin as dp
    if args.plugin:
        rapporto = dp.raccogli(solo=args.plugin)
        if args.json:
            print(json.dumps(rapporto, ensure_ascii=False, indent=1))
        else:
            print("\n".join(dp.testo(rapporto)))
        return 0 if rapporto["ok"] else 1
    if not args.json:
        return _doctor_testo(args, extra, dp.raccogli())
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = _doctor_testo(args, extra)
    stati = {"✓": "ok", "⚠": "avviso", "○": "nota"}
    controlli = [{"stato": stati[r.strip()[0]], "testo": r.strip()[1:].strip()}
                 for r in buf.getvalue().splitlines() if r.strip()[:1] in stati]
    rapporto = dp.raccogli()
    rc = rc or (0 if rapporto["ok"] else 1)
    print(json.dumps({"versione": 1, "ok": rc == 0,
                      "avvisi": sum(c["stato"] == "avviso" for c in controlli),
                      "controlli": controlli, "plugin": rapporto["plugin"]}, ensure_ascii=False, indent=1))
    return rc


def _doctor_testo(args: argparse.Namespace, extra: list[str], plugin: dict | None = None) -> int:
    problems = 0

    def ok(label: str) -> None:
        print(f"  ✓ {label}")

    def warn(label: str) -> None:
        nonlocal problems
        problems += 1
        print(f"  ⚠ {label}")

    print(f"[dm] doctor — repo: {REPO}")
    try:
        import binari as _binari
        _minimo = ".".join(str(n) for n in _binari.PYTHON_MINIMO)
        if _binari.python_ok():
            ok(f"python {sys.version.split()[0]}")
        else:
            warn(f"python {sys.version.split()[0]} — serve ≥ {_minimo}")
    except Exception as exc:  # doctor non deve mai crashare
        warn(f"check versione di Python fallito: {exc}")

    for rel in ("campaign/state.md", "campaign/sessions", "campaign/templates",
                "scripts/map_templates", "plans/INDEX.md"):
        (ok if (REPO / rel).exists() else warn)(rel)

    age = catalog_age_days()
    if age is None:
        warn("monster_catalog.yaml assente — lancia `dm.py prep --refresh`")
    elif age > CATALOG_STALE_DAYS:
        warn(f"monster_catalog.yaml vecchio di {age:.0f} giorni")
    else:
        ok(f"monster_catalog.yaml fresco ({age:.1f} giorni)")

    # sessione su branch-per-gruppo (ADR-0007): check informativi, mai fatali
    try:
        sys.path.insert(0, str(SCRIPTS))
        from dmcore import config as _cfg, gitio as _gitio
        from dmcore.regions import find_regions as _find_regions
        _group = _cfg.load_group(REPO)
        _branch = _gitio.current_branch(REPO)
        if _group:
            ok(f"gruppo '{_group}' (campaign/group.yaml)")
            if _branch == _cfg.group_branch(_group):
                ok(f"branch gruppo attivo: {_branch}")
            else:
                print(f"  ○ branch corrente '{_branch}' ≠ branch gruppo "
                      f"'{_cfg.group_branch(_group)}' — ok per la prep, ma "
                      f"`session end` rifiuterà di scrivere canone qui")
        else:
            print("  ○ campaign/group.yaml assente — `dm.py session branch "
                  "--group <nome>` per attivare il flusso ADR-0007")
        # Le due regioni vivono in due file dal 2026-09-16 (lotto 4d-2): lo
        # storico ha il suo, e cercarle entrambe in state.md darebbe sempre
        # «assenti» anche col changelog marcato correttamente.
        _state = REPO / "campaign" / "state.md"
        _clog = REPO / "campaign" / "state-changelog.md"
        _regs = set()
        if _state.exists():
            _regs |= set(_find_regions(_state.read_text(encoding="utf-8")))
        if _clog.exists():
            _regs |= set(_find_regions(_clog.read_text(encoding="utf-8")))
        if _state.exists():
            # ⚠️ `march-clock` non e' piu' qui: con D14 (2026-09-16) il March Day
            # e' un campo di state.yaml e la sua riga si RIGENERA come le altre
            # tabelle. Quel che il doctor deve cercare in state.md sono i
            # marcatori `gen:state:`, che `render_state --check` gia' verifica.
            mancanti = {"changelog"} - _regs
            if not mancanti:
                ok("marker auto: changelog presente in state-changelog.md")
            else:
                print(f"  ○ marker auto: manca {', '.join(sorted(mancanti))} — "
                      "`state_apply.py --migrate` sul branch gruppo")
    except Exception as exc:  # doctor non deve mai crashare
        warn(f"check sessione ADR-0007 falliti: {exc}")

    # Tutte le dipendenze esterne, lette da `binari.py` (lotto D di
    # PIANO-QUALITA-DEL-CODICE). Prima `doctor` aveva la propria lista di
    # pandoc e xelatex accanto a quella del registro, e le due divergevano.
    # Sono opzionali: qui si dice cosa manca e cosa resta possibile senza, mai
    # un avviso — `doctor` non deve trasformare un ripiego dichiarato in un
    # difetto. L'unica eccezione e' una libreria obbligatoria che manca, che
    # ferma un gate della CI ed e' quindi un problema vero.
    try:
        import binari as _binari
        _bpy = _binari.disponibile("bpy")
        for _b, _p in (*_binari.stato(), *_binari.stato_opzionali()):
            if _p:
                ok(f"{_b.nome} presente ({_b.a_cosa_serve})")
            elif _b.nome == "blender" and _bpy:
                # il modulo fa le tessere degli oggetti; il binario serve solo
                # al render 3D delle mappe (`render_map_blender.py`)
                print("  ○ blender assente come programma, ma c'è il modulo bpy: le "
                      "tessere degli oggetti si fanno; manca solo il PNG di "
                      "`render_map_blender.py`")
            else:
                print(f"  ○ {_b.nome} assente — {_b.ripiego}")
        for _lib, _c_e in _binari.stato_librerie():
            if _c_e:
                ok(f"{_lib.nome} presente ({_lib.a_cosa_serve})")
            elif _lib.obbligatoria:
                warn(f"{_lib.nome} assente — {_lib.ripiego}")
            else:
                print(f"  ○ {_lib.nome} assente — {_lib.ripiego}")
        _non_pronte = [
            (_catena, [_n for _n in _servono
                       if not _binari.disponibile(_n)])
            for _catena, _servono in _binari.CATENE.items()
        ]
        for _catena, _mancano in _non_pronte:
            if _mancano:
                print(f"  ○ catena «{_catena}»: manca {', '.join(_mancano)}")
    except Exception as exc:  # doctor non deve mai crashare
        warn(f"check dipendenze esterne fallito: {exc}")

    # le texture CC0 del tema texture (D13-D15): informative, mai un avviso
    try:
        import render_map_svg as _rms
        _tex = _rms._texture_cc0()
        if _tex:
            ok(f"texture CC0 per il tema texture ({len(_tex[1])} tessere)")
        else:
            print("  ○ texture CC0 assenti — il tema texture non c'è, la pergamena sì "
                  "(`dm.py asset texture`)")
    except Exception as exc:  # doctor non deve mai crashare
        warn(f"check texture CC0 fallito: {exc}")

    # gli oggetti di scena del tema texture (R4-ter, D17): informativi, mai un avviso
    try:
        import render_map_svg as _rms
        _ogg = _rms._oggetti_cc0()
        if _ogg:
            ok(f"oggetti CC0 per il tema texture ({len(_ogg[1])} tessere, "
               f"{len(_ogg[0])} simboli; gli altri restano glifi)")
        else:
            print("  ○ oggetti CC0 assenti — nel tema texture gli oggetti restano glifi "
                  "(`dm.py asset oggetti`)")
    except Exception as exc:  # doctor non deve mai crashare
        warn(f"check oggetti CC0 fallito: {exc}")

    # la scheda della resa (ADR-0086): informativa; il cancello è in CI
    try:
        _scheda = REPO / "scripts" / "scheda-resa.json"
        if _scheda.exists():
            import json as _json
            _sr = _json.loads(_scheda.read_text(encoding="utf-8"))
            ok(f"scheda della resa: {len(_sr.get('preferenze_dm', {}))} simboli giudicati dal DM, "
               f"{len(_sr.get('candidati', {}))} candidati misurati")
        else:
            print("  ○ scheda della resa assente (`dm.py maps misura --aggiorna`)")
    except Exception as exc:  # doctor non deve mai crashare
        warn(f"check scheda della resa fallito: {exc}")

    # gli asset di terzi del tema dipinto: informativi, mai un avviso (R4)
    try:
        import asset_2mtt as _a2
        _inst = _a2.pacchetti()
        if _inst:
            for _n, _p in _inst.items():
                ok(f"2-Minute Tabletop «{_n}» ({_p['categoria']}, {len(_p['file'])} file)")
        else:
            print("  ○ 2-Minute Tabletop: nessun pacchetto — il tema dipinto non c'è, "
                  "la pergamena sì (`dm.py asset installa`)")
    except Exception as exc:  # doctor non deve mai crashare
        warn(f"check asset di terzi fallito: {exc}")

    if plugin is not None and plugin["plugin"]:
        from dmcore import doctor_plugin as dp
        print("  (il doctor esegue il codice dei plugin accesi)")
        print("\n".join(dp.testo(plugin)))
    if plugin is not None and not plugin["ok"]:
        print(f"[dm] doctor: {plugin['errori']} errori di plugin")
        return 1
    if problems:
        print(f"[dm] doctor: {problems} avvisi")
        return 0 if args.ci else 1
    print("[dm] doctor: tutto ok")
    return 0


# ------------------------------------------------------------------ main


def _versione() -> str:
    """La versione del progetto (ADR-0100), senza importare dmcore all'avvio."""
    import re
    testo = (Path(__file__).parent / "dmcore" / "__init__.py").read_text(encoding="utf-8")
    m = re.search(r'^__version__ = "([^"]+)"', testo, re.MULTILINE)
    return m.group(1) if m else "?"


def costruisci_parser() -> argparse.ArgumentParser:
    """Il parser di `dm.py`: lo legge anche il registro dei comandi (R-311)."""
    ap = argparse.ArgumentParser(
        prog="dm.py",
        description="CLI unica del DM RumblingStone — orchestra gli script di scripts/ "
                    "per fase del Playbook (prep / post / recap / handout).",
    )
    ap.add_argument("--version", action="version", version=f"%(prog)s {_versione()}")
    ap.add_argument("--sola-lettura", action="store_true",
                    help="rifiuta ogni sottocomando che scrive o che non dichiara se scrive "
                         "(R-314, dmcore/permessi.py); vale anche se messo dopo il sottocomando")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("prep", help="Playbook §2: proposte incontro+mappa+loot")
    p.add_argument("--el", type=int, help="EL bersaglio (→ suggest_encounter/loot)")
    p.add_argument("--env", help="ambiente: forest, cave, urban, swamp, ruins, ...")
    p.add_argument("--refresh", action="store_true", help="rigenera il catalogo mostri")

    p = sub.add_parser("maps", help="render SVG / validazione griglie emoji")
    p.add_argument("action", choices=["render", "validate", "citta", "texture", "pianta", "misura"])
    p.add_argument("files", nargs="*", help="file markdown con griglie (per render e pianta), "
                                            "la città (rethmar, dauth, channathgate; nessuna = tutte) "
                                            "o la scheda *.watabou.json (per citta)")

    # add_help=False: `dm.py asset installa --help` stampa l'aiuto dello script
    p = sub.add_parser("asset", add_help=False,
                       help="texture CC0 (texture: scarica e costruisce), oggetti CC0 del "
                            "tema texture (oggetti: scarica, rende con Blender, --check) e asset di "
                            "2-Minute Tabletop (installa <zip> --categoria base|premium / "
                            "stato / controlla)")
    p.add_argument("action", choices=["texture", "oggetti", "installa", "stato", "controlla"])

    # add_help=False: `--help` non lo prende dm.py ma lo script, così
    # `dm.py bestiario creatura --help` stampa l'aiuto di genera_creatura.
    p = sub.add_parser("bestiario", add_help=False,
                       help="le creature: estrai / deriva / attributi / creatura / "
                            "conformita (i flag passano allo script)")
    p.add_argument("action", nargs="?", choices=list(BESTIARIO))

    p = sub.add_parser("mappa-dipinta", add_help=False,
                       help="la pipeline ibrida delle mappe dipinte (ADR-0186): piano / prepara / "
                            "pittura / cpu / misure (i flag passano allo script)")
    p.add_argument("action", nargs="?", choices=list(MAPPA_DIPINTA))

    p = sub.add_parser("regole", add_help=False,
                       help="il lavoro sulle regole: verifica / estrai-classi / estrai-liste "
                            "(i flag passano allo script)")
    p.add_argument("action", nargs="?", choices=list(REGOLE))

    p = sub.add_parser("prosa", add_help=False,
                       help="la catena della prosa (ADR-0101): misura / ciclo / mqm / sintassi / "
                            "coerenza / domande / migliora / cieco / banco / voto")
    p.add_argument("action", nargs="?", choices=list(PROSA))

    p = sub.add_parser("regola",
                       help="consulta le regole nei dati dei sistemi, in sola lettura (R-297): "
                            "regola <capacità> [chiave] [--sistema S] [--json]; senza argomenti l'elenco")
    p.add_argument("capacita", nargs="?", help="condizioni, trappole, veleni-malattie, ambienti, archetipi, "
                                              "tratti, domini, epico, mitico, varianti-classe, tabelle-gioco, abilita-usi, png-livelli")
    p.add_argument("chiave", nargs="?", help="il nome, senza maiuscole; parziale se univoco")
    p.add_argument("--sistema", help="dnd35, pf1e, dnd5e o pf2e (predefinito: quello di sistemi.toml)")
    p.add_argument("--json", action="store_true", help="uscita JSON")

    sub.add_parser("sistemi", add_help=False,
                   help="i sistemi di gioco (ADR-0111): attivi, il sistema di un file "
                        "(--di FILE), la matrice strumenti × sistemi, --check (i flag "
                        "passano a sistemi.py)")

    p = sub.add_parser("ambiente", add_help=False,
                       help="l'ambiente di sviluppo completo col registro: piano / installa "
                            "[--con blender,comfyui,typst] / stato / rimuovi [--venv] / "
                            "adotta --apt-dal DATA")
    p.add_argument("action", choices=["piano", "installa", "stato", "rimuovi", "adotta"])

    p = sub.add_parser("post", help="Playbook §4: XP ledger + diff state.md proposto")
    p.add_argument("--session", help="scansiona solo questo file di sessione")

    p = sub.add_parser("recap", help="Playbook §4.6: recap spoiler-safe per i player")
    p.add_argument("--last-n", type=int, default=1)
    p.add_argument("--pdf", action="store_true", help="anche PDF A4 (pandoc)")
    p.add_argument("--hype", action="store_true",
                   help="anche versione Homebrewery V3 (campaign/recaps/homebrew/)")

    p = sub.add_parser("handout", help="handout giocatori in Homebrewery V3")
    p.add_argument("--tipo", required=True,
                   choices=["lettera", "profezia", "avviso-torneo", "scheda-artefatto"])
    p.add_argument("--da", help="file markdown sorgente col contenuto")
    p.add_argument("--out", help="file di output (default: accanto al sorgente)")

    p = sub.add_parser("hype", help="Homebrewery self-hosted locale (editor 2 pannelli su localhost:8000)")
    p.add_argument("action", choices=["setup", "start", "docker", "docker-stop"],
                   help="setup/start = via nativa (node+mongo); docker = container "
                        "chiavi-in-mano col compose ufficiale; docker-stop = ferma i container")

    sub.add_parser("dossier", help="⚠️ SOLO DM: dossier di tutte le trame (da state.md) in Homebrewery V3")

    p = sub.add_parser("prompts", help="scene illustrabili di un arco → scheletro dei "
                                      "prompt immagine (ADR-0015)")
    p.add_argument("arc", help="cartella dell'arco (es. \"07_il Portale Della Forgia Eterna\")")
    p.add_argument("-o", "--out", help="file di output (default: <arco>/Immagini/PROMPT-IMMAGINI-*.md)")
    p.add_argument("--list", action="store_true", help="elenca soltanto le scene trovate")

    p = sub.add_parser("booklet", help="booklet in stile pergamena da manifest JSON "
                                       "(ADR-0013): HTML autonomo e/o sorgente Homebrewery V3")
    p.add_argument("manifest", help="manifest *.manifest.json del booklet")
    p.add_argument("--out", help="file di output (default: dal manifest)")
    p.add_argument("--format", choices=["html", "hb", "both"], default=None,
                   help="html = pagina autonoma · hb = .hb.md per il self-hosted/Docker "
                        "(dm.py hype) · both = entrambi")
    p.add_argument("--pdf", action="store_true",
                   help="dopo la build: PDF A4 delle pagine ✉ player "
                        "(export_booklet_pdf.py, serve Chromium/Chrome)")
    p.add_argument("--pdf-all", action="store_true", dest="pdf_all",
                   help="dopo la build: PDF A4 di TUTTE le schede "
                        "(copertina e capitoli ⚠ DM inclusi, prefissi pg-/dm-)")

    p = sub.add_parser("volume",
                       help="la catena dei mestieri in ordine: da un manifest a un "
                            "volume (assorbe il «dm.py stampa» mai fatto)")
    p.add_argument("manifest", help="il manifest del volume (.manifest.json)")
    p.add_argument("--stampa", action="store_true",
                   help="fai anche l'edizione da stampa (Typst, un volume con segnalibri)")
    p.add_argument("--imposto", action="store_true",
                   help="e imponilo in libretto da piegare (pdfimpose, ADR-0027 e ADR-0116)")
    p.add_argument("--solo", action="append", choices=PASSI_VOLUME,
                   help="esegui solo questi passi (ripetibile)")
    p.add_argument("--salta", action="append", choices=PASSI_VOLUME,
                   help="salta questi passi (ripetibile)")

    p = sub.add_parser("corredo",
                       help="il corredo intero della serata da un *.corredo.json: "
                            "controlla i pezzi, fa ogni volume, misura i PDF")
    p.add_argument("corredo", help="il file del corredo (.corredo.json)")
    p.add_argument("--stampa", action="store_true",
                   help="fai anche i PDF da stampa e misurali (sovrapposizioni, margini)")

    p = sub.add_parser("session",
                       help="ciclo sessione su branch-per-gruppo (ADR-0007): "
                            "end / next / status / branch",
                       formatter_class=argparse.RawDescriptionHelpFormatter,
                       epilog="azioni:\n"
                              "  end     chiude la serata: wizard guidato, log canonico in campaign/sessions/\n"
                              "  next    prepara la serata dopo: brief solo-DM (finestre quest, clock, hook aperti)\n"
                              "          e teaser per i giocatori, senza spoiler (--hype: anche Homebrewery)\n"
                              "  recap   recap di gruppo o, con --pg, personale di un PG\n"
                              "  status  stato del ramo e delle guardie\n"
                              "  branch  crea il ramo di gruppo (--group NOME la prima volta)\n"
                              "La checklist di una serata: campaign/DM-CAMPAIGN-PLAYBOOK.md, sezione 2.")
    p.add_argument("action", choices=["end", "next", "recap", "status", "branch"])
    p.add_argument("--session", help="(end) file di sessione sotto campaign/sessions/; "
                                     "se assente parte il wizard guidato")
    p.add_argument("--yes", action="store_true", help="(end) applica senza conferme")
    p.add_argument("--last-n", type=int, default=1, help="(next/recap) sessioni da scandire")
    p.add_argument("--hype", action="store_true", help="(next/recap) anche vesti Homebrewery")
    p.add_argument("--pg", help="(recap) recap personale per questo PG (blocchi Split)")
    p.add_argument("--group", help="(branch) nome gruppo la prima volta")

    p = sub.add_parser("gruppo",
                       help="gruppo nuovo da un modulo a domande: ramo, reset della "
                            "partita, stato derivato da quello di oggi (Playbook §7)")
    p.add_argument("action", choices=["nuovo"])
    p.add_argument("--answers", help="risposte in JSON invece del modulo in terminale")
    p.add_argument("--domande", action="store_true",
                   help="stampa il modulo come JSON (per un'interfaccia) ed esce")
    p.add_argument("--dry-run", action="store_true", dest="dry_run",
                   help="dice cosa farebbe, non scrive")

    p = sub.add_parser("skills", help="pipeline skill multi-agente")
    p.add_argument("action", choices=["build", "sync"])
    p.add_argument("--no-deploy", action="store_true")

    p = sub.add_parser("doctor", help="diagnosi ambiente")
    p.add_argument("--ci", action="store_true", help="in CI: gli avvisi non falliscono")
    p.add_argument("--json", action="store_true",
                   help="un solo oggetto JSON su stdout (versione, ok, avvisi, controlli, plugin)")
    p.add_argument("--plugin", metavar="NOME",
                   help="solo i controlli di questo plugin (R-313): esce 1 se trova un errore. Il doctor esegue il codice dei plugin accesi")

    p = sub.add_parser("registro", help="il registro unico dei comandi (R-311, ADR-0193)")
    p.add_argument("--json", action="store_true", help="un solo oggetto JSON su stdout")
    p.add_argument("--check", action="store_true",
                   help="esce 1 se il registro non coincide col manifest e col parser")
    p.add_argument("--check-interfacce", action="store_true",
                   help="esce 1 se registro, catalogo MCP, openapi.json e sottocomandi non coincidono (R-315)")
    p.add_argument("--emit-openapi", action="store_true",
                   help="scrive docs/tools/openapi.json dal registro (R-315); non parte con --sola-lettura")

    p = sub.add_parser("api", help="l'API REST locale del motore: 127.0.0.1, token, sola lettura per difetto (R-237)")
    p.add_argument("--porta", type=int, default=8765, help="porta su 127.0.0.1 (0: la sceglie il sistema)")
    p.add_argument("--allow-write", action="store_true",
                   help="lascia partire anche i tool che scrivono canone (come il server MCP); non con --sola-lettura")
    p.add_argument("--timeout", type=int, default=120, help="secondi massimi per un tool (S-6)")
    p.add_argument("--verbose", action="store_true", help="una riga per richiesta su stderr")
    p.add_argument("--check", action="store_true",
                   help="esce 1 se il contratto OpenAPI non coincide col registro o con le rotte del server")

    p = sub.add_parser("integrazioni",
                       help="i plugin di dm.py: elenco, accensione e controllo di integrazioni.toml (R-236, ADR-0193)")
    p.add_argument("azione", nargs="?", choices=["elenca", "abilita", "disabilita"], default="elenca",
                   help="elenca (predefinito), abilita NOME o disabilita NOME (riscrivono integrazioni.toml)")
    p.add_argument("nome", nargs="?", help="il plugin, per abilita e disabilita")
    p.add_argument("--check", action="store_true",
                   help="esce 1 se integrazioni.toml o un plugin elencato non rispetta il contratto")
    p.add_argument("--check-commenti", action="store_true",
                   help="esce 1 se una chiave di integrazioni.toml non ha un commento con un esempio (R-318)")
    p.add_argument("--json", action="store_true", help="un solo oggetto JSON su stdout")

    p = sub.add_parser("plugin", help="il contratto di plugin.toml: lo schema e il validatore (R-312, ADR-0193)")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--schema", action="store_true", help="stampa lo schema JSON di plugin.toml")
    g.add_argument("--check", metavar="CARTELLA",
                   help="valida CARTELLA/plugin.toml: ogni difetto con file e riga; esce 1 se ce ne sono")
    p.add_argument("--json", action="store_true", help="con --check: un solo oggetto JSON su stdout")
    return ap


def cmd_registro(args, extra) -> int:
    """Il registro unico: elenco, `--json`, `--check` (R-311)."""
    from dmcore import registro as reg
    ap = costruisci_parser()
    if args.emit_openapi and (args.check or args.check_interfacce or args.json):
        print("[dm] registro: --emit-openapi non si combina con --check, --check-interfacce o --json",
              file=sys.stderr)
        return 2
    if args.emit_openapi and getattr(args, "sola_lettura", False):
        print("[dm] «registro --emit-openapi» scrive docs/tools/openapi.json: in sola lettura non parte.",
              file=sys.stderr)
        return 2
    from dmcore import integrazioni
    try:
        r = reg.costruisci(ap, voci_plugin=integrazioni.voci_di_plugin())
    except (integrazioni.ErroreCaricamento, reg.VoceNonValida) as e:
        print(f"[dm] registro: i plugin accesi non entrano: {e}", file=sys.stderr)
        return 1
    if args.check and args.check_interfacce:
        # due controlli chiesti insieme partono entrambi: nessuno resta «non eseguito» in silenzio
        from dmcore import interfacce
        errori = reg.verifica(r, ap)["errori"] + interfacce.controlla(r, ap)
        for riga in errori:
            print(f"  ✗ {riga}")
        if not errori:
            print("✓ registro e interfacce coincidono")
        return 1 if errori else 0
    if args.emit_openapi or args.check_interfacce:
        from dmcore import interfacce
        if args.emit_openapi:
            interfacce.OPENAPI_FILE.write_text(interfacce.openapi_testo(r), encoding="utf-8")
            print(f"✓ scritto {interfacce.OPENAPI_FILE.relative_to(REPO)} "
                  f"({len(interfacce.openapi(r)['paths'])} rotte)")
            return 0
        errori = interfacce.controlla(r, ap)
        if args.json:
            print(json.dumps({"versione": 1, "ok": not errori, "errori": errori,
                              "mcp": len(interfacce.catalogo_mcp(r)),
                              "rotte": len(interfacce.openapi(r)["paths"]),
                              "rotte_tool": sum(p.startswith("/v1/tool/") for p in interfacce.openapi(r)["paths"]),
                              "sottocomandi": sum(v["tipo"] == "comando" for v in r.voci())},
                             ensure_ascii=False, indent=2))
        else:
            for riga in errori:
                print(f"  ✗ {riga}")
            if not errori:
                print(f"✓ interfacce: {len(interfacce.catalogo_mcp(r))} tool MCP, "
                      f"{len(interfacce.openapi(r)['paths'])} rotte REST e "
                      f"{sum(v['tipo'] == 'comando' for v in r.voci())} sottocomandi coincidono col registro")
        return 1 if errori else 0
    esito = reg.verifica(r, ap) if args.check else None
    if args.json:
        dati = reg.come_dati(r)
        if esito is not None:
            dati = {"versione": reg.VERSIONE_REGISTRO, "ok": not esito["errori"],
                    "n_voci": len(r), **esito}
        print(json.dumps(dati, ensure_ascii=False, indent=2))
    else:
        tool = sum(1 for v in r.voci() if v["tipo"] == "tool")
        print(f"registro: {len(r)} voci ({tool} tool del manifest, {len(r) - tool} comandi di dm.py)")
        for riga in (esito["errori"] if esito else []):
            print(f"  ✗ {riga}")
        for riga in (esito["avvisi"] if esito else []):
            print(f"  ⚠ {riga}")
        if esito is not None and not esito["errori"]:
            print("  ✓ il registro coincide col manifest e col parser")
    return 1 if esito is not None and esito["errori"] else 0


def cmd_api(args, extra) -> int:
    """`dm.py api`: il server REST locale, o `--check` del contratto (R-237)."""
    import api_rotte
    from dmcore import integrazioni, interfacce
    from dmcore import registro as reg
    if args.check:
        ap = costruisci_parser()
        r = reg.costruisci(ap, voci_plugin=integrazioni.voci_di_plugin())
        errori = interfacce.controlla(r, ap) + api_rotte.controlla_rotte()
        for riga in errori:
            print(f"  ✗ {riga}")
        if not errori:
            print(f"✓ api: il contratto ({len(interfacce.openapi(r)['paths'])} rotte) coincide col registro "
                  f"e con le rotte di {Path(api_rotte.__file__).name}")
        return 1 if errori else 0
    if args.allow_write and getattr(args, "sola_lettura", False):
        print("[dm] «api --allow-write» abilita i tool che scrivono: con --sola-lettura non parte.", file=sys.stderr)
        return 2
    return api_rotte.serve(args.porta, args.allow_write, os.environ.get("DM_API_TOKEN"), args.timeout, args.verbose)


def cmd_plugin(args, extra) -> int:
    """Lo schema di `plugin.toml` e il suo validatore (R-312)."""
    from dmcore import plugin_manifest as pm
    if args.schema:
        print(json.dumps(pm.schema(), ensure_ascii=False, indent=2))
        return 0
    difetti = pm.controlla(args.check)
    if args.json:
        print(json.dumps({"versione": 1, "cartella": args.check, "ok": not difetti,
                          "difetti": difetti}, ensure_ascii=False, indent=2))
    elif difetti:
        for x in difetti:
            print(f"{x['file']}:{x['riga']}: {x['messaggio']}")
    else:
        print(f"✓ {args.check}: plugin.toml rispetta il contratto")
    return 1 if difetti else 0


def cmd_integrazioni(args, extra) -> int:
    """`dm.py integrazioni`: elenca, abilita, disabilita, `--check` (R-236)."""
    from dmcore import integrazioni as ig
    try:
        return _integrazioni(args, ig)
    except ig.ErroreCaricamento as e:
        print(f"[dm] {e}", file=sys.stderr)
        return 1


def _integrazioni(args, ig) -> int:
    if args.check_commenti:
        difetti = ig.controlla_commenti()
        if args.json:
            print(json.dumps({"versione": 1, "ok": not difetti, "difetti": difetti}, ensure_ascii=False, indent=2))
        elif difetti:
            for x in difetti:
                print(f"{x['file']}:{x['riga']}: {x['messaggio']}")
        else:
            print(f"✓ {ig.FILE}: ogni chiave ({', '.join(ig.chiavi_dello_schema())}) ha un commento con un esempio")
        return 1 if difetti else 0
    if args.check:
        difetti = ig.controlla()
        if args.json:
            print(json.dumps({"versione": 1, "ok": not difetti, "difetti": difetti}, ensure_ascii=False, indent=2))
        elif difetti:
            for x in difetti:
                print(f"{x['file']}:{x['riga']}: {x['messaggio']}")
        else:
            print(f"✓ {ig.FILE}: {len(ig.leggi())} plugin elencati, tutti rispettano il contratto")
        return 1 if difetti else 0
    if args.azione in ("abilita", "disabilita"):
        if getattr(args, "sola_lettura", False):
            print(f"[dm] «integrazioni {args.azione}» riscrive {ig.FILE}: in sola lettura non parte.",
                  file=sys.stderr)
            return 2
        if not args.nome:
            print(f"[dm] integrazioni {args.azione}: serve il nome del plugin", file=sys.stderr)
            return 2
        accende = args.azione == "abilita"
        avvisi = []
        if not accende:                     # il plugin è ancora acceso: può chiudere ciò che ha aperto (R-317)
            avvisi.append(ig.al_cambio_di_stato(ig.ROOT, args.nome, "dm_su_spegnimento"))
        print(ig.imposta(ig.ROOT, args.nome, accende))
        if accende:                         # ora è acceso: può ripartire da zero
            avvisi.append(ig.al_cambio_di_stato(ig.ROOT, args.nome, "dm_su_accensione"))
        for a in filter(None, avvisi):
            print(f"[dm] avviso: {a}", file=sys.stderr)
        return 0
    if args.nome:
        print("[dm] integrazioni elenca: il nome si usa solo con abilita e disabilita", file=sys.stderr)
        return 2
    elenco = ig.leggi()
    if args.json:
        print(json.dumps({"versione": 1, "plugin": elenco}, ensure_ascii=False, indent=2))
    else:
        for n, v in sorted(elenco.items()):
            print(f"{'●' if v['attivo'] else '○'} {n:<14} {v['cartella']}")
        if not elenco:
            print(f"nessun plugin in {ig.FILE}")
    return 0


def main(argv: list[str] | None = None) -> int:
    args, extra = costruisci_parser().parse_known_args(argv)
    def _sola(x: str) -> bool:
        return x.startswith("--so") and "--sola-lettura".startswith(x.split("=")[0])

    if any(_sola(x) for x in extra):
        # messo dopo il sottocomando il flag non è del parser radice: vale lo stesso
        # (un guard che si spegne sbagliando posizione non è un guard)
        args.sola_lettura = True
        extra = [x for x in extra if not _sola(x)]
    if args.sola_lettura:
        from dmcore import permessi
        rifiuto = permessi.rifiuto_di_sottocomando(args.cmd)
        if rifiuto:
            print(f"[dm] {rifiuto}", file=sys.stderr)
            return 2
    return {
        "prep": cmd_prep, "maps": cmd_maps, "post": cmd_post, "recap": cmd_recap,
        "handout": cmd_handout, "hype": cmd_hype, "dossier": cmd_dossier,
        "booklet": cmd_booklet, "prompts": cmd_prompts, "bestiario": cmd_bestiario, "prosa": cmd_prosa, "regole": cmd_regole, "regola": cmd_regola, "ambiente": cmd_ambiente,
        "sistemi": cmd_sistemi, "mappa-dipinta": cmd_mappa_dipinta,
        "session": cmd_session, "asset": cmd_asset, "volume": cmd_volume, "corredo": cmd_corredo, "skills": cmd_skills, "doctor": cmd_doctor,
        "gruppo": cmd_gruppo, "registro": cmd_registro, "api": cmd_api, "plugin": cmd_plugin, "integrazioni": cmd_integrazioni,
    }[args.cmd](args, extra)


if __name__ == "__main__":
    raise SystemExit(main())
