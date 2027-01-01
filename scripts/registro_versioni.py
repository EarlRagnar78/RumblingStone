#!/usr/bin/env python3
"""registro_versioni.py — ogni versione ha un codice e una riga (R-446).

Il 2027-01-01 il DM cercava una scheda dell'eroe e non c'era un nome con cui
indicarla; cose approvate non erano su `main`. `lavoro_in_corso.py` (ADR-0157)
guarda i filoni: questo modulo, accanto a lui, guarda le singole versioni.

* il registro curato `plans/registro-versioni.json`, una riga per versione;
* la pagina generata `plans/REGISTRO-VERSIONI.md`, con in testa tre conteggi;
* la coda `/mnt/project-files/registro-versioni-coda/`, un file JSON per thread
  (nome dal titolo, come in `memoria_coda.py`), che `--porta-coda` porta nel
  registro;
* `--senza-riga`: ciò che esiste (PR in bozza, rami, bundle, cartelle
  condivise) e non ha una riga.

Un file di coda è `{"voci": [...]}`. Una voce è una riga intera, oppure un
aggiornamento di una riga che c'è: `{"codice", "aggiorna": true, "quando":
"AAAA-MM-GG", campi cambiati}`. `codice`, `che_cosa` e `data` non cambiano.

Il rapporto settimanale è SPENTO finché il DM non dice di sì: si accende con
`"rapporto_settimanale": true` nel registro (`--forza` lo stampa una volta).

⚠️ Limiti dichiarati:
  * non vede i contenitori degli altri thread: i rami locali sono solo di questo;
  * nella cartella condivisa guarda le cartelle di primo livello e i `*.bundle`
    fino a tre livelli (circa 40 s su quella vera); la finestra `--giorni` usa
    la data della cartella, che può non cambiare quando cambia ciò che contiene;
  * «ha una riga» vuol dire che il nome compare in `percorso`, `nota`,
    `a_rischio` o `pr`: non prova che la riga parli di quella versione;
  * le card senza risposta non le legge nessuno script;
  * controlla la forma di un id `cmsg_`, non che il messaggio sia un sì del DM.

Uso:
    python3 scripts/registro_versioni.py                  # rigenera la pagina
    python3 scripts/registro_versioni.py --check          # CI: registro e pagina
    python3 scripts/registro_versioni.py --check-coda     # la forma della coda
    python3 scripts/registro_versioni.py --porta-coda     # coda → registro e pagina
    python3 scripts/registro_versioni.py --senza-riga     # cosa non ha una riga
    python3 scripts/registro_versioni.py --rapporto       # routine del lunedì

Exit code: 0 = ok · 1 = registro o coda malformati, pagina vecchia · 2 = uso errato.

Solo stdlib.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lavoro_in_corso as L  # noqa: E402
from memoria_coda import nome_file  # noqa: E402

RADICE = Path(__file__).resolve().parent.parent
REGISTRO = RADICE / "plans" / "registro-versioni.json"
USCITA = RADICE / "plans" / "REGISTRO-VERSIONI.md"
CODA = Path("/mnt/project-files/registro-versioni-coda")
DATI = "docs/reference/dati-obbligatori"

STATI = ("bozza", "mostrata", "bocciata", "superata", "approvata")
TESTI = ("codice", "che_cosa", "data", "stato", "percorso", "thread", "prossimo")
BOOLEANI = ("approvata_da_jfs", "su_main")
FACOLTATIVI = ("link", "pr", "thread_id", "aspetta_jfs", "a_rischio", "nota", "aggiornata")
IDENTITA = ("codice", "che_cosa", "data")
CODICE = re.compile(r"^(S[1-9]\d*|[A-Z0-9]+(-[A-Z0-9]+)* v\d+)$")
MESSAGGIO = re.compile(r"^cmsg_[A-Za-z0-9]+$")
PR = re.compile(r"#\d+")
SERVIZIO = {"memoria-storica-coda", CODA.name}
PRIMA_CON_FORMA = 26    # dalle schede S26 si pretende anche la forma (verifica_dati_scheda --forma)
LIVELLI = 3     # fin dove si cercano i bundle nella cartella condivisa


def leggi(percorso: "Path | None" = None) -> dict:
    return json.loads((percorso or REGISTRO).read_text(encoding="utf-8"))


def _liste(v: dict) -> "list[str]":
    """Le liste dei dati obbligatori di una riga: un percorso o una lista di percorsi."""
    d = v.get("dati_obbligatori")
    d = [d] if isinstance(d, str) else d
    return d if isinstance(d, list) and all(isinstance(x, str) and x for x in d) else []


def valida(dati: object, radice: Path = RADICE) -> "list[str]":
    """Gli errori del registro: offline e deterministico."""
    if not isinstance(dati, dict) or not isinstance(dati.get("voci"), list):
        return ["il registro non è un oggetto con la lista «voci»"]
    errori: "list[str]" = []
    if not isinstance(dati.get("rapporto_settimanale", False), bool):
        errori.append("«rapporto_settimanale» deve essere true o false")
    visti: "set[str]" = set()
    for i, v in enumerate(dati["voci"]):
        if not isinstance(v, dict):
            errori.append(f"voce {i}: non è un oggetto")
            continue
        nome = v.get("codice") or f"#{i}"
        for c in TESTI:
            if not (isinstance(v.get(c), str) and v[c].strip()):
                errori.append(f"{nome}: manca «{c}» (testo non vuoto)")
        for c in BOOLEANI:
            if not isinstance(v.get(c), bool):
                errori.append(f"{nome}: «{c}» deve essere true o false")
        for c in FACOLTATIVI:
            if c in v and not isinstance(v[c], str):
                errori.append(f"{nome}: «{c}» deve essere una stringa")
        ignoti = set(v) - set(TESTI) - set(BOOLEANI) - set(FACOLTATIVI) - {"alias", "dati_obbligatori", "forma"}
        if ignoti:
            errori.append(f"{nome}: campi non previsti: {', '.join(sorted(ignoti))}")
        alias = v.get("alias", [])
        if not isinstance(alias, list):
            errori.append(f"{nome}: «alias» deve essere una lista")
            alias = []
        for c in [v.get("codice"), *alias]:
            if not isinstance(c, str) or not c:
                continue
            if not CODICE.match(c):
                errori.append(f"{nome}: codice «{c}» non è «NOME vN» né «S<n>»")
            if c in visti:
                errori.append(f"{nome}: codice «{c}» ripetuto")
            visti.add(c)
        stato, data = v.get("stato"), v.get("data")
        if stato and stato not in STATI:
            errori.append(f"{nome}: stato «{stato}» ignoto ({', '.join(STATI)})")
        if isinstance(data, str) and data != "ignota" and L._data_iso(data) is None:
            errori.append(f"{nome}: data «{data}» non è AAAA-MM-GG né «ignota»")
        if "aggiornata" in v and L._data_iso(v["aggiornata"]) is None:
            errori.append(f"{nome}: aggiornata «{v['aggiornata']}» non è AAAA-MM-GG")
        link = v.get("link")
        if v.get("approvata_da_jfs") is True and not link:
            errori.append(f"{nome}: approvata_da_jfs sì senza «link» al messaggio o alla card")
        if link and not MESSAGGIO.match(str(link)):
            errori.append(f"{nome}: link «{link}» non è un id cmsg_…")
        if stato == "approvata" and v.get("approvata_da_jfs") is not True:
            errori.append(f"{nome}: stato «approvata» senza approvata_da_jfs")
        if v.get("su_main") is True and not PR.search(str(v.get("pr", ""))):
            errori.append(f"{nome}: su_main sì senza la PR (#NNN)")
        if "dati_obbligatori" in v and not _liste(v):
            errori.append(f"{nome}: dati_obbligatori vuoto o non è un percorso né una lista di percorsi")
        for dati_obb in _liste(v):
            p = Path(dati_obb)
            if p.parent.as_posix() != DATI or p.suffix != ".toml":
                errori.append(f"{nome}: dati_obbligatori «{dati_obb}» non è un .toml di {DATI}/")
            elif not (radice / p).is_file():
                errori.append(f"{nome}: dati_obbligatori «{dati_obb}» non esiste nel repo")
        if "forma" in v and not isinstance(v["forma"], bool):
            errori.append(f"{nome}: «forma» deve essere true o false")
        scheda = re.match(r"S(\d+)$", str(nome))
        if scheda and _liste(v) and (int(scheda[1]) >= PRIMA_CON_FORMA) != (v.get("forma") is True):
            errori.append(f"{nome}: «forma» va a true dalle schede S{PRIMA_CON_FORMA} in poi, e solo lì")
        if L.EMAIL.search(json.dumps(v, ensure_ascii=False)):
            errori.append(f"{nome}: contiene un indirizzo email (niente dati personali)")
    return errori


# --- la pagina ----------------------------------------------------------------

def conteggi(voci: "list[dict]") -> "tuple[list, list, list]":
    """(approvate e non su main, aspettano Jfs, rischiano di perdersi)."""
    return ([v for v in voci if v["approvata_da_jfs"] and not v["su_main"]
             and v["stato"] not in ("superata", "bocciata")],
            [v for v in voci if v.get("aspetta_jfs")],
            [v for v in voci if v.get("a_rischio")])


def _testa(voci: "list[dict]") -> "list[str]":
    a, b, c = conteggi(voci)
    return [f"- **{len(a)}** approvate e non su main",
            f"- **{len(b)}** aspettano Jfs",
            f"- **{len(c)}** rischiano di perdersi"]


def _tabella(voci: "list[dict]") -> "list[str]":
    if not voci:
        return ["Nessuna."]
    out = ["| Codice | Che cos'è | Data | Stato | Sì di Jfs | Su main | Percorso | Thread | Prossimo passo |",
           "|---|---|---|---|---|---|---|---|---|"]
    for v in voci:
        codice = " = ".join([v["codice"], *v.get("alias", [])])
        si = f"sì (`{v['link']}`)" if v["approvata_da_jfs"] else "no"
        main_ = ("sì" if v["su_main"] else "no") + (f" ({v['pr']})" if v.get("pr") else "")
        che = v["che_cosa"] + (f". {v['nota']}" if v.get("nota") else "")
        dati = "".join(f"<br>dati: `{x}`" for x in _liste(v))
        if v.get("forma"):
            dati += "<br>con la forma (`--forma`)"
        out.append("| " + " | ".join([
            f"**{codice}**", L._cella(che, 300) + dati, v["data"], v["stato"], si, main_,
            L._cella(v["percorso"]), L._cella(v["thread"]), L._cella(v["prossimo"])]) + " |")
    return out


def pagina(dati: dict) -> str:
    voci = dati["voci"]
    a, b, c = conteggi(voci)
    scheda = re.compile(r"^S\d+$")
    resto = [v for v in voci if v not in a]
    schede = sorted((v for v in resto if scheda.match(v["codice"])), key=lambda v: int(v["codice"][1:]))
    out = ["<!-- generata da scripts/registro_versioni.py: non si scrive a mano.",
           "     Fonte curata: plans/registro-versioni.json. Rigenera: python3 scripts/registro_versioni.py -->",
           "", "# Registro delle versioni", "", *_testa(voci), "",
           "Per indicare una versione si scrive il suo codice. Le schede dell'eroe sono `S1`,",
           "`S2`, …; il resto è `NOME vN`. I percorsi che non cominciano per `plans/`,",
           "`scripts/` o `docs/` sono relativi a `/mnt/project-files/`, che sul PC del DM",
           "non c'è.", "",
           "## Approvate e non su main", "", *_tabella(a), "",
           "## Aspettano Jfs", ""]
    out += ([f"- **{v['codice']}** ({v['thread']}): {v['aspetta_jfs']}" for v in b] or ["Nessuna."])
    out += ["", "## Rischiano di perdersi", ""]
    out += ([f"- **{v['codice']}** ({v['thread']}): {v['a_rischio']}" for v in c] or ["Nessuna."])
    out += ["", "## Tutte le altre", "", *_tabella([v for v in resto if v not in schede]), "",
            "## Le schede dell'eroe non in testa", "", *_tabella(schede), ""]
    return "\n".join(out)


# --- la coda ------------------------------------------------------------------

def leggi_coda(cartella: Path) -> "tuple[list[tuple[str, str, dict]], list[str]]":
    """Le voci in coda come (quando, file, voce), nell'ordine di applicazione, e i difetti."""
    voci, errori = [], []
    if not cartella.is_dir():
        return voci, errori
    for f in sorted(cartella.iterdir()):
        if not f.is_file() or f.name.startswith(".") or f.name == "README.md":
            continue
        if f.suffix != ".json":
            errori.append(f"{f.name}: un file di coda è <thread>.json")
            continue
        if f.stem != nome_file(f.stem):
            errori.append(f"{f.name}: il nome non è nella forma dei titoli (atteso {nome_file(f.stem)}.json)")
        try:
            lette = json.loads(f.read_text(encoding="utf-8"))["voci"]
            assert isinstance(lette, list) and all(isinstance(v, dict) and v.get("codice") for v in lette)
        except (OSError, ValueError, KeyError, TypeError, AssertionError):
            errori.append(f"{f.name}: non è {{\"voci\": [...]}} con un «codice» per voce")
            continue
        for v in lette:
            quando = ""
            if v.get("aggiorna"):
                quando = str(v.get("quando", ""))
                if L._data_iso(quando) is None:
                    errori.append(f"{f.name}: {v['codice']}: un aggiornamento vuole «quando» AAAA-MM-GG")
                fissi = [c for c in ("che_cosa", "data") if c in v]
                if fissi:
                    errori.append(f"{f.name}: {v['codice']}: {', '.join(fissi)} non si aggiorna")
            voci.append((quando, f.name, v))
    # prima le righe nuove, poi gli aggiornamenti per data; il sort è stabile
    voci.sort(key=lambda x: x[0])
    return voci, errori


def unisci(dati: dict, coda: "list[tuple[str, str, dict]]") -> "tuple[dict, list[str], int]":
    """Il registro con la coda dentro (copia), i difetti e quante voci sono cambiate."""
    nuovo = json.loads(json.dumps(dati))
    indice = {v.get("codice"): v for v in nuovo["voci"]}
    errori, cambiate = [], 0
    for quando, file, voce in coda:
        v = {k: x for k, x in voce.items() if k not in ("aggiorna", "quando")}
        c = v["codice"]
        esistente = indice.get(c)
        if voce.get("aggiorna"):
            if esistente is None:
                errori.append(f"{file}: {c}: aggiornamento di una riga che non c'è")
            elif quando >= esistente.get("aggiornata", ""):
                dopo = {**esistente, **v, "aggiornata": quando}
                if dopo != esistente:
                    esistente.update(dopo)
                    cambiate += 1
        elif esistente is None:
            nuovo["voci"].append(v)
            indice[c] = v
            cambiate += 1
        elif any(esistente.get(k) != v.get(k) for k in IDENTITA):
            errori.append(f"{file}: {c}: il codice c'è già per un'altra versione, non si riusa")
    return nuovo, errori, cambiate


# --- ciò che non ha una riga --------------------------------------------------

def cartella_condivisa(mnt: Path, giorni: int, ora: datetime,
                       livelli: int = LIVELLI) -> "tuple[list[str], list[str]]":
    """Le cartelle di primo livello toccate e tutti i `*.bundle` fino a `livelli`.

    Un solo giro a profondità fissa: la cartella è un mount lento e non si
    percorre per intero. La data è quella della cartella, non del contenuto.
    """
    soglia = ora.timestamp() - giorni * 86400 if giorni else 0
    cartelle, bundle = [], []

    def giro(base: Path, livello: int) -> None:
        try:
            voci = list(os.scandir(base))
        except OSError:
            return
        for v in voci:
            if v.name.startswith("."):
                continue
            if v.is_dir(follow_symlinks=False):
                if livello == 1 and v.stat().st_mtime >= soglia:
                    cartelle.append(v.name)
                if livello < livelli:
                    giro(Path(v.path), livello + 1)
            elif v.name.endswith(".bundle"):
                bundle.append(Path(v.path).relative_to(mnt).as_posix())

    giro(mnt, 1)
    return sorted(cartelle), sorted(bundle)


def _nominato(nome: str, testo: str) -> bool:
    return re.search(rf"(?<![\w.-]){re.escape(nome)}(?![\w-])", testo) is not None


def senza_riga(dati: dict, radice: Path, mnt: "Path | None", prs: "list | None",
               giorni: int, ora: datetime) -> dict:
    testo = "\n".join(str(v.get(c, "")) for v in dati["voci"]
                      for c in ("percorso", "nota", "a_rischio", "pr"))
    prs = L.normalizza_pr(prs) if prs is not None else None
    teste = {p["ramo"] for p in prs or []}
    remoti = [r["nome"] for r in L.rami_remoti(radice)]
    locali = []
    try:
        for b in L._git(radice, "for-each-ref", "--format=%(refname:short)", "refs/heads").split():
            n = int(L._git(radice, "rev-list", "--count", b, "--not", "--remotes").strip())
            if n and not _nominato(b, testo):
                locali.append({"nome": b, "commit": n})
    except RuntimeError:
        pass
    cart, bundle = None, None
    if mnt is not None and mnt.is_dir():
        try:
            servizio = {s["cartella"] for s in L.leggi_registro(
                radice / "plans" / "lavoro-in-corso.json").get("servizio", [])}
        except (OSError, ValueError):
            servizio = set()
        cart, bundle = cartella_condivisa(mnt, giorni, ora)
        cart = [c for c in cart if c not in servizio | SERVIZIO and not _nominato(c, testo)]
        bundle = [b for b in bundle if not _nominato(Path(b).name, testo)]
    return {
        "pr_bozza": None if prs is None else [
            {"numero": p["numero"], "titolo": p["titolo"]} for p in prs
            if p["bozza"] and not _nominato(f"#{p['numero']}", testo)],
        "rami_senza_pr": [r for r in remoti if r != "main"
                          and not r.startswith(("dependabot/", "campaign-group-"))
                          and r not in teste and not _nominato(r, testo)],
        "rami_locali": locali,
        "cartelle": cart,
        "bundle": bundle,
    }


def righe_senza(r: dict) -> "list[str]":
    def sezione(titolo: str, voci: "list | None", una) -> "list[str]":
        if voci is None:
            return [f"### {titolo}: non misurate su questa macchina o senza rete"]
        return [f"### {titolo}: {len(voci)}", *[f"- {una(x)}" for x in voci]]

    ramo = "Rami di origin senza PR aperta" if r["pr_bozza"] is not None else "Rami di origin (PR non lette)"
    return ["## Senza riga",
            *sezione("PR in bozza", r["pr_bozza"], lambda p: f"#{p['numero']} {p['titolo']}"),
            *sezione(ramo, r["rami_senza_pr"], str),
            *sezione("Rami locali di questo contenitore, non spinti", r["rami_locali"],
                     lambda x: f"{x['nome']} ({x['commit']} commit)"),
            *sezione("Cartelle condivise", r["cartelle"], str),
            *sezione("Bundle", r["bundle"], str)]


def _prs(args) -> "list | None":
    if args.pr_json:
        return json.loads(args.pr_json.read_text(encoding="utf-8"))
    if args.offline:
        return None
    try:
        coppia = L.owner_repo_da_url(L._git(args.radice, "remote", "get-url", "origin"))
    except RuntimeError:
        return None
    return L.pr_dalla_rete(*coppia)[0] if coppia else None


# --- main ---------------------------------------------------------------------

def main(argv: "list[str] | None" = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    modo = ap.add_mutually_exclusive_group()
    modo.add_argument("--check", action="store_true", help="registro valido e pagina allineata; esce 1")
    modo.add_argument("--check-coda", action="store_true", help="la forma della coda; esce 1")
    modo.add_argument("--porta-coda", action="store_true", help="porta la coda nel registro e rigenera")
    modo.add_argument("--senza-riga", action="store_true", help="elenca ciò che non ha una riga")
    modo.add_argument("--rapporto", action="store_true", help="il rapporto settimanale, se è acceso")
    ap.add_argument("--forza", action="store_true", help="con --rapporto: stampalo anche se è spento")
    ap.add_argument("--coda", type=Path, default=CODA, help=f"la coda (default {CODA})")
    ap.add_argument("--mnt", type=Path, default=L.MNT, help="la cartella condivisa dei thread")
    ap.add_argument("--giorni", type=int, default=L.GIORNI,
                    help=f"cartelle toccate negli ultimi N giorni (default {L.GIORNI}, 0 = tutte)")
    ap.add_argument("--pr-json", type=Path, metavar="FILE", help="PR aperte da file invece della rete")
    ap.add_argument("--offline", action="store_true", help="niente rete: le PR non si leggono")
    ap.add_argument("--fetch", action="store_true", help="prima scarica i rami di origin")
    ap.add_argument("--json", action="store_true", help="con --senza-riga: uscita JSON")
    ap.add_argument("--registro", type=Path, default=REGISTRO, help=argparse.SUPPRESS)
    ap.add_argument("--uscita", type=Path, default=USCITA, help=argparse.SUPPRESS)
    ap.add_argument("--radice", type=Path, default=RADICE, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)

    def fallito(titolo: str, errori: "list[str]") -> int:
        print(f"✗ registro_versioni: {titolo}:\n  · " + "\n  · ".join(errori), file=sys.stderr)
        return 1

    try:
        dati = leggi(args.registro)
    except (OSError, ValueError) as exc:
        return fallito("registro illeggibile", [str(exc)])
    errori = valida(dati, args.radice)
    if errori:
        return fallito("registro malformato", errori)

    if args.check:
        vecchia = not args.uscita.is_file() or args.uscita.read_text(encoding="utf-8") != pagina(dati)
        if vecchia:
            return fallito("pagina vecchia", [f"rigenera {args.uscita.name}: "
                                               "python3 scripts/registro_versioni.py"])
        print(f"✓ registro_versioni: {len(dati['voci'])} righe, pagina allineata")
        return 0

    coda, errori_coda = leggi_coda(args.coda)
    unito, errori_unione, cambiate = unisci(dati, coda)
    errori_coda += errori_unione + (valida(unito, args.radice) if not errori_unione else [])
    if args.check_coda:
        if errori_coda:
            return fallito("coda malformata", errori_coda)
        print(f"✓ registro_versioni: coda valida, {len(coda)} voci, {cambiate} da portare")
        return 0
    if args.porta_coda:
        if errori_coda:
            return fallito("coda malformata, non porto niente", errori_coda)
        args.registro.write_text(json.dumps(unito, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        args.uscita.write_text(pagina(unito), encoding="utf-8")
        print(f"✓ registro_versioni: {cambiate} righe nuove o cambiate, pagina rigenerata")
        return 0

    if args.rapporto and not (dati.get("rapporto_settimanale") or args.forza):
        print("○ rapporto settimanale delle versioni: spento. Si accende con "
              f"\"rapporto_settimanale\": true in {args.registro.name} "
              "(plans/), oppure una volta sola con --forza.")
        return 0

    if args.senza_riga or args.rapporto:
        if args.fetch:
            try:
                L.fetch(args.radice)
            except RuntimeError as exc:
                print(f"○ fetch non riuscito ({exc})", file=sys.stderr)
        ora = datetime.now(timezone.utc)
        try:
            prs = _prs(args)
        except (OSError, ValueError) as exc:
            print(f"--pr-json illeggibile: {exc}", file=sys.stderr)
            return 2
        buono = dati if errori_coda else unito      # la coda in memoria, senza scrivere
        r = senza_riga(buono, args.radice, args.mnt, prs, args.giorni, ora)
        if args.json:
            print(json.dumps(r, ensure_ascii=False, indent=2))
            return 0
        if args.rapporto:
            a, b, c = conteggi(buono["voci"])
            print("\n".join(["# Rapporto delle versioni", "", *_testa(buono["voci"]), ""]))
            for titolo, voci, campo in (("Approvate e non su main", a, "che_cosa"),
                                        ("Aspettano Jfs", b, "aspetta_jfs"),
                                        ("Rischiano di perdersi", c, "a_rischio")):
                print("\n".join([f"## {titolo}", *[f"- {v['codice']}: {v[campo]}" for v in voci], ""]))
            if errori_coda:
                print("⚠ Coda malformata, non contata: " + "; ".join(errori_coda) + "\n")
            elif cambiate:
                print(f"○ {cambiate} righe stanno solo in coda: --porta-coda e una PR.\n")
        print("\n".join(righe_senza(r)))
        return 0

    args.uscita.write_text(pagina(dati), encoding="utf-8")
    print(f"✓ registro_versioni: {args.uscita.name} · {len(dati['voci'])} righe")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
