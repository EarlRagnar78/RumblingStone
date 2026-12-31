#!/usr/bin/env python3
"""stato_compito.py — la percentuale di un nodo del piano si calcola, non si dichiara (R-160).

Regola di Jfs del 5/12/2026: ogni thread aperto dice la percentuale di completamento del
suo compito, cosa resta e cosa è in lavorazione, prima di ogni sospensione o interruzione e
alla fine di ogni sottocompito. La percentuale viene dai criteri «fatto quando» del nodo in
`plans/PIANO-RIPRESA-ORCHESTRATA.md`, scritti come task list di GitHub sotto il nodo:

    - [~] **R-160** Titolo
      - Resp: … · Dip: … · Dal: …
      - Criteri:
        - [x] il blocco Stato si scrive solo da qui · `python3 -m pytest -q scripts/tests/test_stato_compito.py`
        - [ ] la CI lo controlla sui corpi delle PR

Un criterio con un comando fra apici inversi vale fatto solo se il comando esce 0 (con
`--esegui`; senza, vale la casella). Un criterio senza comando vale la sua casella e conta
fra i «dichiarati»: la misura li tiene separati.

    python3 scripts/stato_compito.py calcola R-160 [--esegui] [--json]
    python3 scripts/stato_compito.py dichiara R-160 --fatto "…" --in-corso "…" --resta "…" \
        [--bloccato "…"] [--momento subtask|sospensione|fine] [--percento N] [--esegui]
    python3 scripts/stato_compito.py verifica FILE|-  [--esegui]     # il blocco Stato di un testo (CI, SubagentStop)
    python3 scripts/stato_compito.py hook-stop       # evento Stop su stdin
    python3 scripts/stato_compito.py hook-subagent   # evento SubagentStop su stdin
    python3 scripts/stato_compito.py registro [--ore 2] [--json]     # chi non ha uno Stato recente, chi l'ha eluso
    python3 scripts/stato_compito.py hook-push       # PreToolUse su Bash: gli «eluso» entrano nel ramo prima del push
    python3 scripts/stato_compito.py elusi [--base origin/main]      # CI: esce 1 se il ramo porta un eluso non sanato
    python3 scripts/stato_compito.py sana ID --motivo "…"            # la sanatoria, visibile nel diff

`dichiara` è l'unico modo di scrivere il blocco: rifiuta campi vuoti o segnaposto (anche «Bloccato su»), un
nodo che non esiste (ammessi R-nnn del piano, «nuovo», «nessuno»), «Resta: niente» sotto il 100% e una `--percento` diversa da quella
calcolata; stampa il blocco e aggiunge una riga al registro condiviso (variabile
`STATO_COMPITO_REGISTRO`, poi `/mnt/project-files/consumi/stato-compito.jsonl` se la cartella
c'è, poi `.claude/.stato-compito.jsonl`, ignorato da git).

Il blocco:

    Stato: R-160 · 40% (2/5 criteri)
    - Fatto: …
    - In lavorazione: …
    - Resta: …
    - Bloccato su: niente

L'hook Stop ferma la fine di un turno che ha lavorato (commit, push, modifiche, messaggi
alla persona o al coordinatore) senza un `stato_compito.py dichiara` riuscito nello stesso
turno. Ferma fino a tre volte di fila; alla quarta lascia passare (valvola contro i blocchi
senza uscita) ma l'uscita non è gratis: scrive «eluso» nel registro, con un id, e un file
`plans/stato-compito/elusi/<id>.json` nel repo. L'hook sul push (`hook-push`) scrive il file
se manca e ferma il `git push` finché il file non è committato; nella PR il passo CI
`elusi` fallisce finché il file non ha la sua sanatoria (`sana`, con un motivo vero), che resta
nel diff; il giro dei 20 minuti lo mostra come azione `eluso`. Exit: 0 passa o integro,
1 rifiutato, 2 hook che blocca o errore d'uso. Solo stdlib.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import uuid
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
PIANO = Path("plans") / "PIANO-RIPRESA-ORCHESTRATA.md"
CONDIVISO = Path("/mnt/project-files/consumi")
LOCALE = Path(".claude") / ".stato-compito.jsonl"
TETTO_BLOCCHI = 3
TIMEOUT_CRITERIO = 120
ELUSI = Path("plans") / "stato-compito" / "elusi"
MOTIVO_MIN = 20
RE_ID = re.compile(r"^\d{8}T\d{6}-[A-Za-z0-9]{1,8}(?:-[0-9a-f]{6})?$")  # il suffisso esadecimale rende unico l'id

RE_PUNTO = re.compile(r"^- \[(.)\] \*\*(R-\d+)\*\* (.+)$")
RE_CRITERI = re.compile(r"^  - Criteri:\s*$")
RE_CRITERIO = re.compile(r"^    - \[( |x|X)\] (.+?)\s*$")
RE_COMANDO = re.compile(r"·\s*`([^`]+)`\s*$")
RE_STATO = re.compile(r"^Stato:\s*(R-\d+|nuovo|nessuno\b[^·]*?)\s*·\s*(\d{1,3}%|non calcolabile)(?:\s*\((\d+)/(\d+) criteri\))?\s*$",
                      re.M)
CAMPI = (("Fatto", "fatto"), ("In lavorazione", "in_corso"), ("Resta", "resta"), ("Bloccato su", "bloccato"))
SEGNAPOSTO = {"", "-", "—", "...", "…", "tbd", "todo", "n/a", "na", "boh", "vari", "varie", "lavoro", "cose", "da fare",
              "x", "?", "nessuno", "niente"}
NIENTE = {"niente", "nulla", "nessuno", "nessuna", "-", "—"}
SENZA_BLOCCO = {"niente", "nulla", "nessuno", "nessuna"}  # le sole risposte valide a «Bloccato su» quando non c'è
NODI_FUORI_PIANO = re.compile(r"nuovo|nessuno\b[^·]*")
MOMENTI = ("subtask", "sospensione", "fine")
RE_NODO = re.compile(r"^[ \t]*Nodo:\s*(R-\d+|nuovo|nessuno\b.*)\s*$", re.M)


# --- criteri e percentuale ---------------------------------------------------------------

def criteri(testo: str, nodo: str) -> list[dict] | None:
    """I criteri del nodo, o None se il nodo non c'è. Lista vuota: il nodo non ha «Criteri:»."""
    dentro, sotto = False, False
    out: list[dict] = []
    for riga in testo.splitlines():
        m = RE_PUNTO.match(riga)
        if m:
            if dentro:
                break
            dentro = m.group(2) == nodo
            continue
        if not dentro:
            continue
        if riga.strip() and not riga.startswith("  "):
            break
        if RE_CRITERI.match(riga):
            sotto = True
            continue
        if sotto:
            mc = RE_CRITERIO.match(riga)
            if mc:
                corpo = mc.group(2)
                cm = RE_COMANDO.search(corpo)
                out.append({"spunta": mc.group(1).lower() == "x", "testo": RE_COMANDO.sub("", corpo).strip(),
                            "comando": cm.group(1) if cm else None})
            elif riga.startswith("  - "):
                sotto = False
    return out if dentro else None


def esegui_criterio(cmd: str, cwd: Path) -> bool:
    try:
        return subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, timeout=TIMEOUT_CRITERIO).returncode == 0
    except (subprocess.TimeoutExpired, OSError):
        return False


def calcola(testo: str, nodo: str, esegui: bool = False, cwd: Path | None = None) -> dict:
    """{nodo, esiste, totale, fatti, percento (None se non calcolabile), dichiarati, falliti}."""
    if not re.fullmatch(r"R-\d+", nodo):
        return {"nodo": nodo, "esiste": False, "totale": 0, "fatti": 0, "percento": None, "dichiarati": 0, "falliti": [],
                "motivo": "nodo fuori dal piano: percentuale non calcolabile"}
    cs = criteri(testo, nodo)
    if cs is None:
        return {"nodo": nodo, "esiste": False, "totale": 0, "fatti": 0, "percento": None, "dichiarati": 0, "falliti": [],
                "motivo": f"{nodo} non esiste nel piano"}
    fatti, dichiarati, falliti = 0, 0, []
    for c in cs:
        if c["comando"] and esegui:
            ok = esegui_criterio(c["comando"], cwd or RADICE)
            if not ok:
                falliti.append(c["testo"])
        else:
            ok = c["spunta"]
            if ok and not c["comando"]:
                dichiarati += 1
        fatti += ok
    tot = len(cs)
    return {"nodo": nodo, "esiste": True, "totale": tot, "fatti": fatti,
            "percento": round(100 * fatti / tot) if tot else None, "dichiarati": dichiarati, "falliti": falliti,
            "motivo": "" if tot else f"{nodo} non ha «Criteri:» nel piano: aggiungili sotto il nodo"}


# --- il blocco Stato ----------------------------------------------------------------------

def _vuoto(v: str | None) -> bool:
    return v is None or v.strip().lower().strip(".!") in SEGNAPOSTO or len(v.strip()) < 4


def problemi_campi(c: dict, percento: int | None) -> list[str]:
    out = []
    for etichetta, k in CAMPI[:3]:
        v = c.get(k)
        if k == "resta" and v and v.strip().lower().strip(".") in NIENTE:
            if percento != 100:
                out.append(f"«Resta: {v.strip()}» con il nodo al {percento if percento is not None else '?'}%: "
                           "scrivi cosa manca, o spunta i criteri che lo provano")
            continue
        if k == "in_corso" and v and v.strip().lower().strip(".") in NIENTE:
            continue
        if _vuoto(v):
            out.append(f"«{etichetta}» vuoto o segnaposto: scrivi che cosa, in una frase")
    b = c.get("bloccato")
    if b is None or not b.strip():
        out.append("«Bloccato su» manca: scrivi su che cosa, o «niente»")
    elif b.strip().lower().strip(".!") not in SENZA_BLOCCO and _vuoto(b):
        out.append("«Bloccato su» è un segnaposto: scrivi su che cosa, o «niente»")
    return out


def blocco(calc: dict, c: dict) -> str:
    if calc["percento"] is None:
        testa = f"Stato: {calc['nodo']} · non calcolabile"
    else:
        testa = f"Stato: {calc['nodo']} · {calc['percento']}% ({calc['fatti']}/{calc['totale']} criteri)"
    righe = [testa] + [f"- {e}: {c.get(k, '').strip()}" for e, k in CAMPI]
    return "\n".join(righe)


def leggi_blocco(testo: str) -> dict | None:
    """L'ultimo blocco Stato del testo, con i campi; None se non c'è."""
    ms = list(RE_STATO.finditer(testo))
    if not ms:
        return None
    m = ms[-1]
    resto = testo[m.end():].splitlines()[1:8]
    campi: dict = {}
    for riga in resto:
        for e, k in CAMPI:
            pre = f"- {e}:"
            if riga.strip().startswith(pre) and k not in campi:
                campi[k] = riga.strip()[len(pre):].strip()
    p = m.group(2)
    return {"nodo": m.group(1).strip(), "percento": None if p == "non calcolabile" else int(p.rstrip("%")),
            "fatti": int(m.group(3)) if m.group(3) else None, "totale": int(m.group(4)) if m.group(4) else None,
            "campi": campi}


def verifica_testo(testo: str, piano: str, esegui: bool = False, cwd: Path | None = None,
                   esigi_criteri: bool = True) -> list[str]:
    """I problemi del blocco Stato di un testo (corpo di PR, ultimo messaggio di un subagente)."""
    b = leggi_blocco(testo)
    if b is None:
        return ["manca il blocco «Stato: R-nnn · N% (k/n criteri)»: generalo con `python3 scripts/stato_compito.py dichiara`"]
    err = []
    m = RE_NODO.search(testo)
    if m and m.group(1).strip().split()[0] != b["nodo"].split()[0]:
        err.append(f"il blocco parla di {b['nodo']}, il testo dichiara «Nodo: {m.group(1).strip()}»")
    calc = calcola(piano, b["nodo"], esegui, cwd)
    if not re.fullmatch(r"R-\d+", b["nodo"]) and not NODI_FUORI_PIANO.fullmatch(b["nodo"]):
        err.append(f"il nodo «{b['nodo']}» non è R-nnn, «nuovo» o «nessuno»")
    if re.fullmatch(r"R-\d+", b["nodo"]):
        if not calc["esiste"]:
            err.append(calc["motivo"])
        elif calc["percento"] is None:
            if esigi_criteri:
                err.append(calc["motivo"])
        elif b["percento"] != calc["percento"]:
            err.append(f"percentuale dichiarata {b['percento']}%, calcolata {calc['percento']}% "
                       f"({calc['fatti']}/{calc['totale']} criteri): la percentuale non si scrive a mano")
        elif (b["fatti"], b["totale"]) != (calc["fatti"], calc["totale"]):
            letti = f"{b['fatti']}/{b['totale']}" if b["fatti"] is not None else "nessun conteggio"
            err.append(f"criteri dichiarati: {letti}; calcolati {calc['fatti']}/{calc['totale']}: il conteggio "
                       "«(k/n criteri)» non si scrive a mano")
    err += problemi_campi(b["campi"], b["percento"])
    return err


# --- registro -----------------------------------------------------------------------------

def percorso_registro() -> Path:
    e = os.environ.get("STATO_COMPITO_REGISTRO")
    if e:
        return Path(e)
    if CONDIVISO.is_dir() and os.access(CONDIVISO, os.W_OK):
        return CONDIVISO / "stato-compito.jsonl"
    return RADICE / LOCALE


def scrivi_registro(voce: dict) -> bool:
    voce = {"ora": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "sessione": os.environ.get("CLAUDE_CODE_SESSION_ID", ""), **voce}
    # la lista dei thread conosce il cse_ della sessione remota, non l'uuid locale: la sveglia abbina su questo
    if (remota := os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID", "").strip()):
        voce.setdefault("sessione_remota", remota)
    p = percorso_registro()
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as f:
            f.write(json.dumps(voce, ensure_ascii=False) + "\n")
        return True
    except OSError as e:
        print(f"stato_compito: registro non scritto ({e})", file=sys.stderr)
        return False


def leggi_registro(p: Path | None = None) -> list[dict]:
    p = p or percorso_registro()
    out = []
    try:
        for riga in p.read_text(encoding="utf-8").splitlines():
            try:
                out.append(json.loads(riga))
            except ValueError:
                continue
    except OSError:
        pass
    return out


def riassunto_registro(voci: list[dict], ora: dt.datetime, ore: float) -> dict:
    """Per sessione: ultimo Stato, quante volte eluso, e se manca uno Stato nelle ultime `ore`."""
    per: dict[str, dict] = {}
    for v in voci:
        s = v.get("sessione") or "?"
        d = per.setdefault(s, {"ultimo_stato": None, "elusi": 0, "blocchi": 0, "scarti": 0, "nodo": None})
        if v.get("evento") == "stato":
            d["ultimo_stato"], d["nodo"] = v.get("ora"), v.get("nodo")
        elif v.get("evento") == "eluso":
            d["elusi"] += 1
        elif v.get("evento") == "blocco":
            d["blocchi"] += 1
        elif v.get("evento") == "scarto":
            d["scarti"] += 1
    soglia = ora - dt.timedelta(hours=ore)
    for d in per.values():
        u = d["ultimo_stato"]
        d["recente"] = bool(u) and dt.datetime.strptime(u, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc) >= soglia
    return per


# --- hook ---------------------------------------------------------------------------------

MUTANTI_STRUMENTI = re.compile(r"(^Edit$|^MultiEdit$|^Write$|^NotebookEdit$|post_message$|request_decision$|update_progress_checklist$"
                               r"|message_coordinator$|message_thread$)")
MUTANTI_BASH = re.compile(r"(^|[;&|(\n]\s*)(git(\s+-[cC]\s+\S+)*\s+(commit|push|merge)\b"
                          r"|gh\s+api\b[^\n]*(-X|--method)[\s=]*(POST|PUT|PATCH|DELETE))")
RE_DICHIARA = re.compile(r"stato_compito\.py[\"']?\s+dichiara\b")


def _messaggi(trascrizione: Path) -> list[dict]:
    out = []
    for riga in trascrizione.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            out.append(json.loads(riga))
        except ValueError:
            continue
    return out


def _contenuto(m: dict) -> list:
    c = (m.get("message") or {}).get("content")
    return c if isinstance(c, list) else []


def turno(trascrizione: Path) -> tuple[list[dict], dict[str, bool]]:
    """Gli strumenti usati dall'ultimo messaggio vero della persona in poi, e l'esito per id."""
    usi: list[dict] = []
    esiti: dict[str, bool] = {}
    for m in _messaggi(trascrizione):
        if m.get("type") == "user":
            c = (m.get("message") or {}).get("content")
            if isinstance(c, str) or not any(isinstance(x, dict) and x.get("type") == "tool_result" for x in (c or [])):
                usi, esiti = [], {}
                continue
            for x in c:
                if isinstance(x, dict) and x.get("type") == "tool_result":
                    esiti[x.get("tool_use_id", "")] = not x.get("is_error", False)
        elif m.get("type") == "assistant":
            for x in _contenuto(m):
                if isinstance(x, dict) and x.get("type") == "tool_use":
                    usi.append(x)
    return usi, esiti


def _bash(u: dict) -> str:
    return (u.get("input") or {}).get("command", "") if u.get("name") == "Bash" else ""


def ha_lavorato(usi: list[dict]) -> bool:
    return any(MUTANTI_STRUMENTI.search(u.get("name", "")) or MUTANTI_BASH.search(_bash(u)) for u in usi)


def ha_dichiarato(usi: list[dict], esiti: dict[str, bool]) -> bool:
    return any(RE_DICHIARA.search(_bash(u)) and esiti.get(u.get("id", ""), False) for u in usi)


def blocchi_di_fila(voci: list[dict], sessione: str) -> int:
    n = 0
    for v in voci:
        if v.get("sessione") != sessione:
            continue
        if v.get("evento") == "blocco":
            n += 1
        elif v.get("evento") in ("stato", "eluso"):
            n = 0
    return n


# --- gli «eluso» come file nel ramo -----------------------------------------------------

def _git(args: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=60)


def radice_git(cwd: str | Path | None) -> Path | None:
    """La radice del repo git che contiene `cwd`, se è questo progetto (ha scripts/stato_compito.py)."""
    if not cwd or not Path(cwd).is_dir():
        return None
    try:
        r = _git(["rev-parse", "--show-toplevel"], Path(cwd))
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0:
        return None
    top = Path(r.stdout.strip())
    return top if (top / "scripts" / "stato_compito.py").is_file() else None


def nuovo_id(sessione: str, ora: dt.datetime) -> str:
    coda = re.sub(r"[^A-Za-z0-9]", "", sessione)[-8:] or "anonimo"
    return f"{ora.strftime('%Y%m%dT%H%M%S')}-{coda[:8]}-{uuid.uuid4().hex[:6]}"


def ultimo_nodo(voci: list[dict], sessione: str) -> str | None:
    nodi = [v.get("nodo") for v in voci if v.get("sessione") == sessione and v.get("evento") == "stato" and v.get("nodo")]
    return nodi[-1] if nodi else None


def nodo_del_ramo(top: Path) -> str | None:
    """Il «Nodo: R-nnn» dei commit del ramo fuori da origin/main, il più recente."""
    try:
        r = _git(["log", "origin/main..HEAD", "--format=%B"], top)
    except (OSError, subprocess.TimeoutExpired):
        return None
    m = RE_NODO.search(r.stdout) if r.returncode == 0 else None
    return m.group(1).strip().split()[0] if m else None


def scrivi_file_eluso(top: Path, voce: dict) -> Path:
    f = top / ELUSI / f"{voce['id']}.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    dati = {k: voce.get(k) for k in ("evento", "id", "nodo", "ora", "sessione")}
    f.write_text(json.dumps(dati, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return f


def esegui_hook_stop(grezzo: str) -> int:
    try:
        ev = json.loads(grezzo or "{}")
        t = ev.get("transcript_path")
        sessione = ev.get("session_id") or os.environ.get("CLAUDE_CODE_SESSION_ID", "")
        if not t or not Path(t).is_file():
            return 0
        usi, esiti = turno(Path(t))
        if not ha_lavorato(usi) or ha_dichiarato(usi, esiti):
            return 0
        voci = leggi_registro()
        if blocchi_di_fila(voci, sessione) >= TETTO_BLOCCHI:
            # La valvola resta (un blocco senza uscita non deve fermare la sessione), ma l'uscita lascia
            # una traccia che non si toglie da soli: il file va nel ramo, e la CI lo boccia finché non è sanato.
            ora = dt.datetime.now(dt.timezone.utc)
            voce = {"evento": "eluso", "sessione": sessione, "id": nuovo_id(sessione, ora),
                    "nodo": ultimo_nodo(voci, sessione), "ora": ora.strftime("%Y-%m-%dT%H:%M:%SZ")}
            scrivi_registro(voce)
            top = radice_git(ev.get("cwd"))
            if top:
                scrivi_file_eluso(top, voce)
            print(f"stato_compito: turno chiuso senza Stato dopo tre richiami, «eluso» {voce['id']}: il file in "
                  f"{ELUSI}/ entra col prossimo push e la CI della PR resta rossa finché non è sanato", file=sys.stderr)
            return 0
        if not scrivi_registro({"evento": "blocco", "sessione": sessione}):
            # Senza registro i richiami non si contano e il hook non arriverebbe mai alla valvola: si esce
            # subito, e l'uscita lascia comunque il suo file «eluso» nel ramo.
            ora = dt.datetime.now(dt.timezone.utc)
            voce = {"evento": "eluso", "sessione": sessione, "id": nuovo_id(sessione, ora),
                    "nodo": ultimo_nodo(voci, sessione), "ora": ora.strftime("%Y-%m-%dT%H:%M:%SZ")}
            top = radice_git(ev.get("cwd"))
            if top:
                scrivi_file_eluso(top, voce)
            print(f"stato_compito: registro non scrivibile, i richiami non si possono contare: turno chiuso senza "
                  f"Stato, «eluso» {voce['id']}", file=sys.stderr)
            return 0
        print("stato_compito (R-160): questo turno ha lavorato e si chiude senza lo stato del compito. Prima di fermarti "
              "esegui `python3 scripts/stato_compito.py dichiara R-nnn --fatto \"…\" --in-corso \"…\" --resta \"…\" "
              "--bloccato \"…\" --momento sospensione` e riporta il blocco nel messaggio alla persona o al "
              "coordinatore. La percentuale la calcola lo script dai «Criteri:» del nodo.", file=sys.stderr)
        return 2
    except Exception as e:  # noqa: BLE001 — un hook rotto non ferma il lavoro, ma resta scritto
        scrivi_registro({"evento": "errore", "dove": "hook-stop", "errore": str(e)[:200]})
        return 0


RE_PUSH = re.compile(r"(^|[;&|(\n]\s*)git\s+(-C\s+\S+\s+)?push\b")


def repo_del_comando(cmd: str, cwd: str | None) -> Path | None:
    """La cartella su cui agisce il `git push` del comando: `git -C X push`, poi l'ultimo `cd X` prima del push."""
    base = Path(cwd) if cwd else Path.cwd()
    m = re.search(r"git\s+-C\s+(\S+)\s+push\b", cmd)
    cartella = m.group(1) if m else None
    if not cartella:
        pos = RE_PUSH.search(cmd)
        cds = re.findall(r"(?:^|[;&|(\n]\s*)cd\s+(\S+)", cmd[:pos.start() if pos else len(cmd)])
        cartella = cds[-1] if cds else None
    if not cartella:
        return base
    p = Path(os.path.expanduser(cartella.strip("'\"")))
    return p if p.is_absolute() else base / p


def esegui_hook_push(grezzo: str) -> int:
    """PreToolUse su Bash: prima di un `git push`, gli «eluso» di questa sessione entrano nel ramo.

    Scrive i file che mancano (né nel working tree né nella storia del ramo che si pusha, HEAD) e ferma il push
    finché un file in plans/stato-compito/elusi/ non è committato."""
    try:
        ev = json.loads(grezzo or "{}")
        if ev.get("tool_name") != "Bash":
            return 0
        cmd = (ev.get("tool_input") or {}).get("command", "")
        if not RE_PUSH.search(cmd):
            return 0
        top = radice_git(repo_del_comando(cmd, ev.get("cwd")))
        if not top:
            return 0
        sessione = ev.get("session_id") or os.environ.get("CLAUDE_CODE_SESSION_ID", "")
        for v in leggi_registro():
            if v.get("evento") != "eluso" or v.get("sessione") != sessione or not RE_ID.match(str(v.get("id", ""))):
                continue
            rel = ELUSI / f"{v['id']}.json"
            if (top / rel).exists() or _git(["log", "HEAD", "--format=%H", "-1", "--", str(rel)], top).stdout.strip():
                continue
            scrivi_file_eluso(top, {**v, "nodo": v.get("nodo") or nodo_del_ramo(top)})
        sporchi = _git(["status", "--porcelain", "--untracked-files=all", "--", str(ELUSI)], top).stdout.strip()
        if not sporchi:
            return 0
        scrivi_registro({"evento": "blocco", "dove": "push", "sessione": sessione})
        print(f"stato_compito (R-160): prima del push committa i file «eluso» di questa sessione:\n{sporchi}\n"
              f"`git -C {top} add {ELUSI} && git -C {top} commit -m \"R-160: eluso del hook dello Stato\"`. "
              "La CI della PR resterà rossa finché non è sanato (`stato_compito.py sana ID --motivo ...`).",
              file=sys.stderr)
        return 2
    except Exception as e:  # noqa: BLE001 — un hook rotto non ferma il lavoro, ma resta scritto
        scrivi_registro({"evento": "errore", "dove": "hook-push", "errore": str(e)[:200]})
        return 0


def elusi_aperti(top: Path, base: str) -> tuple[list[str], list[dict]]:
    """Gli «eluso» aggiunti dai commit di BASE..HEAD (anche se poi cancellati) senza sanatoria in HEAD,
    e le sanatorie che li chiudono."""
    r = _git(["log", "--diff-filter=A", "--name-only", "--format=", "--end-of-options", f"{base}..HEAD",
              "--", str(ELUSI)], top)
    if r.returncode != 0:
        raise RuntimeError(f"git log {base}..HEAD: {r.stderr.strip()[:200]}")
    ids = sorted({Path(x).name[:-5] for x in r.stdout.split() if x.endswith(".json") and not x.endswith(".sanato.json")})
    aperti, sanati = [], []
    for i in ids:
        f = top / ELUSI / f"{i}.sanato.json"
        d = None
        if f.is_file() and not f.is_symlink():
            try:
                d = json.loads(f.read_text(encoding="utf-8"))
            except ValueError:
                d = None
        if isinstance(d, dict) and d.get("id") == i and motivo_valido(d.get("motivo")):
            sanati.append({**d, "id": i})
        else:
            aperti.append(i)
    return aperti, sanati


def motivo_valido(motivo: object) -> bool:
    """Il motivo di una sanatoria: lo stesso requisito per scriverla (`sana`) e per accettarla (`elusi`)."""
    m = motivo.strip() if isinstance(motivo, str) else ""
    return not _vuoto(m) and len(m) >= MOTIVO_MIN


def sana(top: Path, ident: str, motivo: str) -> list[str]:
    err = []
    if not RE_ID.match(ident):
        err.append(f"«{ident}» non è un id di eluso (AAAAMMGGTHHMMSS-sessione)")
    elif not (top / ELUSI / f"{ident}.json").is_file():
        err.append(f"{ELUSI / (ident + '.json')} non c'è nel ramo: si sana solo un eluso committato")
    m = (motivo or "").strip()
    if not motivo_valido(m):
        err.append(f"il motivo è vuoto o troppo corto (almeno {MOTIVO_MIN} caratteri): scrivi perché il turno "
                   "non poteva dichiarare lo Stato")
    if err:
        return err
    f = top / ELUSI / f"{ident}.sanato.json"
    try:
        dentro = f.parent.resolve().is_relative_to(top.resolve())
    except OSError:
        dentro = False
    if f.is_symlink() or f.parent.is_symlink() or not dentro or f.parent.resolve() != (top.resolve() / ELUSI):
        return [f"{ELUSI / (ident + '.sanato.json')} è un collegamento simbolico o esce dal repo: non si scrive"]
    f.write_text(json.dumps({"id": ident, "motivo": m, "ora": dt.datetime.now(dt.timezone.utc)
                             .strftime("%Y-%m-%dT%H:%M:%SZ")}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return []


def esegui_hook_subagente(grezzo: str) -> int:
    """SubagentStop: un subagente che ha lavorato chiude con un blocco Stato valido nell'ultimo testo."""
    try:
        ev = json.loads(grezzo or "{}")
        t = ev.get("agent_transcript_path") or ev.get("transcript_path")
        if not t or not Path(t).is_file() or ev.get("stop_hook_active"):
            return 0
        msgs = _messaggi(Path(t))
        usi = [x for m in msgs if m.get("type") == "assistant" for x in _contenuto(m)
               if isinstance(x, dict) and x.get("type") == "tool_use"]
        if not ha_lavorato(usi):
            return 0
        testi = [x.get("text", "") for m in msgs if m.get("type") == "assistant" for x in _contenuto(m)
                 if isinstance(x, dict) and x.get("type") == "text"]
        ultimo = testi[-1] if testi else ""
        f = RADICE / PIANO
        err = verifica_testo(ultimo, f.read_text(encoding="utf-8") if f.is_file() else "", esigi_criteri=False)
        if not err:
            return 0
        scrivi_registro({"evento": "blocco", "dove": "subagente", "problemi": err[:3]})
        print("stato_compito (R-160): il subagente ha lavorato e chiude senza uno Stato valido: " + "; ".join(err),
              file=sys.stderr)
        return 2
    except Exception as e:  # noqa: BLE001
        scrivi_registro({"evento": "errore", "dove": "hook-subagent", "errore": str(e)[:200]})
        return 0


# --- comandi ------------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--piano", default=None)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("calcola")
    c.add_argument("nodo")
    c.add_argument("--esegui", action="store_true")
    c.add_argument("--json", action="store_true")
    d = sub.add_parser("dichiara")
    d.add_argument("nodo")
    d.add_argument("--fatto", required=True)
    d.add_argument("--in-corso", required=True)
    d.add_argument("--resta", required=True)
    d.add_argument("--bloccato", default="niente")
    d.add_argument("--momento", choices=MOMENTI, default="sospensione")
    d.add_argument("--percento", type=int, default=None, help="se la scrivi, deve essere quella calcolata")
    d.add_argument("--esegui", action="store_true")
    v = sub.add_parser("verifica")
    v.add_argument("file")
    v.add_argument("--esegui", action="store_true")
    v.add_argument("--senza-criteri", action="store_true", help="accetta un nodo che non ha ancora «Criteri:»")
    sub.add_parser("hook-stop")
    sub.add_parser("hook-subagent")
    sub.add_parser("hook-push")
    sa = sub.add_parser("sana")
    sa.add_argument("id")
    sa.add_argument("--motivo", required=True)
    el = sub.add_parser("elusi")
    el.add_argument("--base", default="origin/main")
    r = sub.add_parser("registro")
    r.add_argument("--ore", type=float, default=2.0)
    r.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    if a.cmd == "hook-stop":
        return esegui_hook_stop(sys.stdin.read())
    if a.cmd == "hook-subagent":
        return esegui_hook_subagente(sys.stdin.read())
    if a.cmd == "hook-push":
        return esegui_hook_push(sys.stdin.read())
    if a.cmd == "sana":
        err = sana(RADICE, a.id, a.motivo)
        if err:
            print("stato_compito: sanatoria rifiutata\n" + "\n".join(f"- {e}" for e in err), file=sys.stderr)
            return 1
        print(f"{ELUSI / (a.id + '.sanato.json')} scritto: committalo; resta visibile nel diff e nella CI")
        return 0
    if a.cmd == "elusi":
        try:
            aperti, sanati = elusi_aperti(RADICE, a.base)
        except RuntimeError as e:
            print(f"stato_compito: {e}", file=sys.stderr)
            return 2
        for x in sanati:
            print(f"::warning title=R-160 eluso sanato::{x['id']}: {x.get('motivo', '')}")
        for i in aperti:
            print(f"::error title=R-160 eluso senza sanatoria::{ELUSI / (i + '.json')}: un turno si è chiuso senza "
                  "Stato del compito dopo tre richiami. Si sana con `stato_compito.py sana ID --motivo ...`")
        if not aperti:
            print(f"nessun eluso aperto fra {a.base} e HEAD ({len(sanati)} sanati)")
        return 1 if aperti else 0
    if a.cmd == "registro":
        per = riassunto_registro(leggi_registro(), dt.datetime.now(dt.timezone.utc), a.ore)
        if a.json:
            print(json.dumps(per, ensure_ascii=False, indent=2))
        else:
            for s, x in sorted(per.items()):
                print(f"{s}: ultimo Stato {x['ultimo_stato'] or 'mai'} ({x['nodo'] or '-'})"
                      f"{'' if x['recente'] else ' · NON RECENTE'} · elusi {x['elusi']} · blocchi {x['blocchi']}")
        return 0

    f = Path(a.piano) if a.piano else RADICE / PIANO
    if not f.is_file():
        print(f"stato_compito: {f} non esiste", file=sys.stderr)
        return 2
    piano = f.read_text(encoding="utf-8")

    if a.cmd == "calcola":
        x = calcola(piano, a.nodo, a.esegui)
        if a.json:
            print(json.dumps(x, ensure_ascii=False, indent=2))
        elif x["percento"] is None:
            print(f"{a.nodo}: non calcolabile · {x['motivo']}")
        else:
            print(f"{a.nodo}: {x['percento']}% ({x['fatti']}/{x['totale']} criteri"
                  + (f", {x['dichiarati']} senza comando" if x["dichiarati"] else "")
                  + (f"; falliti: {'; '.join(x['falliti'])}" if x["falliti"] else "") + ")")
        return 0 if x["esiste"] or not re.fullmatch(r"R-\d+", a.nodo) else 1

    if a.cmd == "dichiara":
        x = calcola(piano, a.nodo, a.esegui)
        campi = {"fatto": a.fatto, "in_corso": a.in_corso, "resta": a.resta, "bloccato": a.bloccato}
        err = []
        if re.fullmatch(r"R-\d+", a.nodo):
            if not x["esiste"]:
                err.append(x["motivo"])
        elif not NODI_FUORI_PIANO.fullmatch(a.nodo):
            err.append(f"nodo «{a.nodo}» sconosciuto: usa un R-nnn del piano, «nuovo» o «nessuno»")
        if a.percento is not None and a.percento != x["percento"]:
            err.append(f"--percento {a.percento} ma il calcolo dà {x['percento']}%: la percentuale non si scrive a mano")
        err += problemi_campi(campi, x["percento"])
        if err:
            scrivi_registro({"evento": "scarto", "nodo": a.nodo, "problemi": err[:3]})
            print("stato_compito: Stato rifiutato\n" + "\n".join(f"- {e}" for e in err), file=sys.stderr)
            return 1
        scrivi_registro({"evento": "stato", "nodo": a.nodo, "momento": a.momento, "percento": x["percento"],
                         "fatti": x["fatti"], "totale": x["totale"], "dichiarati": x["dichiarati"],
                         "percento_dichiarata": a.percento})
        print(blocco(x, campi))
        if x["percento"] is None:
            print(f"(nota: {x['motivo']})", file=sys.stderr)
        return 0

    if a.cmd == "verifica":
        testo = sys.stdin.read() if a.file == "-" else Path(a.file).read_text(encoding="utf-8")
        err = verifica_testo(testo, piano, a.esegui, esigi_criteri=not a.senza_criteri)
        if err:
            print("\n".join(f"- {e}" for e in err))
            return 1
        print("blocco Stato valido")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
