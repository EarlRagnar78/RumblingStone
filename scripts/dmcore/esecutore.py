"""esecutore.py — la porta del motore: dal nome di un tool a una busta JSON.

Era dentro `mcp_server.py` (ADR-0012). Dal 20/12/2026 sta qui (R-235, ADR-0181
§1): il server MCP, l'API locale di R-237 e ogni interfaccia futura passano
dallo stesso punto, e le sei difese valgono per tutti e non per uno.

    S-1  solo allowlist   — gli unici eseguibili sono quelli del manifest
    S-2  niente shell     — argv come lista, shell=False, mai interpolazione
    S-3  schema           — tipo, enum, nessuna chiave sconosciuta; prima di partire
    S-4  percorsi         — ogni `path` risolto e confinato sotto la radice del repo
    S-5  read-only        — chi scrive canone o committa non parte senza il permesso
    S-6  tempo e taglia   — timeout 120 s, output al massimo 256 KiB

**Fermare un tool vuol dire fermare il suo albero.** Su POSIX ogni tool parte in un
gruppo di processi suo (`start_new_session`) e al timeout `os.killpg` prende anche i
nipoti; su Windows, dove `killpg` non c'è, `taskkill /T /F`. Col gruppo nuovo il
Ctrl+C del terminale non arriva più ai figli: lo inoltra l'esecutore, e chi esegue
i tool in un thread chiama `ferma_tutti()`. I tre server chiamano `ferma_ai_segnali()`,
perché anche SIGTERM e SIGHUP fermino i tool. Restano fuori un processo che apre a sua
volta una sessione nuova e un SIGKILL a chi chiama.

`esegui()` restituisce la **busta**: un dizionario JSON con `versione`. Chi la
legge controlla `versione` prima di fidarsi dei campi: un campo nuovo non cambia
la versione, un campo tolto o cambiato di senso la alza (ADR-0181 §8).

Solo stdlib.
"""
from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
import json
import tomllib
from functools import lru_cache
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent.parent
MANIFEST = ROOT / "scripts" / "tools.manifest.json"
AMMESSI = Path(__file__).resolve().parent.parent / "sola_lettura.toml"
#: nell'ambiente di ogni tool: `git status` non riscrive l'indice per comodità sua
AMBIENTE_SOLA_LETTURA = {"GIT_OPTIONAL_LOCKS": "0"}

if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))
from tools_manifest import args_mcp, mcp_eseguibile, mcp_key, mcp_nome  # noqa: E402  (le regole, condivise)

VERSIONE_BUSTA = 1
TIMEOUT = 120          # S-6
TETTO_OUTPUT = 256 * 1024
GRAZIA_CTRL_C = 0.5    #: secondi lasciati a un tool per chiudersi da sé, prima di ucciderlo
_GRUPPI = os.name == "posix"
_attivi: set[subprocess.Popen] = set()


# --------------------------------------------------------------------------
# Il catalogo
# --------------------------------------------------------------------------
def carica(manifest: Path = MANIFEST) -> dict[str, dict]:
    """I tool esponibili, indicizzati per nome MCP. **S-1: questa e' l'allowlist.**"""
    dati = json.loads(manifest.read_text(encoding="utf-8"))
    fuori = {}
    spenti: set[str] = set()
    if manifest == MANIFEST:                     # R-317: il tool di un plugin spento non è nel catalogo
        from . import integrazioni
        spenti = integrazioni.tool_spenti()
    for t in dati["tools"]:
        if not mcp_eseguibile(t) or t["id"] in spenti:
            continue
        fuori[mcp_nome(t["id"])] = t
    return fuori


@lru_cache(maxsize=1)
def ammessi() -> dict[str, dict]:
    """La sola fonte di ciò che parte senza `--allow-write`. Chi non è elencato è negato."""
    return tomllib.loads(AMMESSI.read_text(encoding="utf-8"))


def _scrive(t: dict) -> bool:
    se = t.get("side_effects", {})
    return bool(se.get("writes_canon") or se.get("git_commit"))


def _integro(nome: str, t: dict) -> bool:
    """Ammesso per intero: nessun argomento e nessun valore che in sola lettura sarebbe negato."""
    voce = ammessi().get(nome)
    if voce is None or voce.get("richiesti"):
        return False
    scelte = voce.get("scelte", {})
    for a in args_mcp(t):
        n = a["name"].lstrip("-")
        if n in scelte:
            if scelte[n] != "*" and set(a.get("choices", [])) - set(scelte[n]):
                return False
        elif n not in voce.get("argomenti", []):
            return False
    return True


def visibile(catalogo: dict[str, dict], scrittura: bool) -> dict[str, dict]:
    """Il catalogo da elencare. `readonly` è vero solo per ciò che la prova ha verificato: in sola
    lettura i tool ammessi mostrano i soli argomenti ammessi, gli altri restano elencati e
    dichiarano che non partono (S-5: nasconderli li farebbe lanciare di nascosto)."""
    if scrittura:
        return {nome: {**t, "readonly": _integro(nome, t)} for nome, t in catalogo.items()}
    fuori = {}
    for nome, t in catalogo.items():
        voce = ammessi().get(nome)
        if voce is None:
            fuori[nome] = {**t, "readonly": False, "negato": True}
            continue
        scelte = voce.get("scelte", {})
        args = []
        for a in t.get("args", []):
            n = a["name"].lstrip("-")
            if n in scelte:
                args.append(a if scelte[n] == "*" else {**a, "choices": scelte[n]})
            elif n in voce.get("argomenti", []):
                args.append({**a, "required": True} if n in voce.get("richiesti", []) else a)
        fuori[nome] = {**t, "args": args, "readonly": True,
                       "side_effects": {"writes_canon": False, "git_commit": False, "network": False}}
    return fuori


def descrittore(nome: str, t: dict) -> dict:
    """La voce `tools/list`: schema + **annotazioni**.

    Le annotazioni sono il pezzo che `docs/tools/mcp-tools.json` non aveva, ed e'
    quello che un client legge per sapere cosa sta per succedere: senza,
    `validate_prosa` e `state_apply` si assomigliano.
    """
    _T = {"int": "integer", "float": "number", "bool": "boolean",
          "path": "string", "str": "string", "choice": "string",
          "subcommand": "string"}
    props, obblig = {}, []
    for a in args_mcp(t):
        s: dict[str, Any] = {"type": _T.get(a["type"], "string"), "description": a["desc"]}
        if a.get("choices"):
            s["enum"] = a["choices"]
        if a.get("repeatable"):
            s = {"oneOf": [s, {"type": "array", "items": s}],
                 "description": a["desc"]}
        props[mcp_key(a["name"])] = s
        if a.get("required"):
            obblig.append(mcp_key(a["name"]))
    se = t.get("side_effects", {})
    descr = t["summary"]
    if _scrive(t):
        descr += ("  ⚠️ Scrive contenuto del repo" +
                  (" e fa commit git" if se.get("git_commit") else "") +
                  ": parte solo se il server è stato avviato con --allow-write.")
    if se.get("mcp_a_secco"):
        descr += f"  ⚠️ Senza {' o '.join(se['mcp_a_secco'])} scrive file, e vuole --allow-write."
    if se.get("mcp_scrittura"):
        descr += ("  ⚠️ " + ", ".join(se["mcp_scrittura"]) +
                  ": scrivono, e partono solo con --allow-write.")
    if t.get("negato"):
        descr += "  ⚠️ In sola lettura non parte: vuole --allow-write."
    return {
        "name": nome,
        "description": descr,
        "inputSchema": {"type": "object", "properties": props,
                        "required": obblig, "additionalProperties": False},
        "annotations": {
            "title": t["id"],
            # `readonly` lo mette `visibile`; senza (registro e documenti generati) vale il manifest
            "readOnlyHint": t["readonly"] if "readonly" in t else
                            not (_scrive(t) or se.get("mcp_scrittura") or se.get("mcp_a_secco")),
            "destructiveHint": bool(se.get("git_commit")),
            "idempotentHint": bool(t.get("idempotent")),
            "openWorldHint": bool(se.get("network")),
        },
    }


scrive = _scrive


# --------------------------------------------------------------------------
# Dagli argomenti alla riga di comando
# --------------------------------------------------------------------------
# Una sola voce per MCP, SDK, API e interfaccia locale: i rifiuti della sola lettura
# finiscono con queste righe.
COME_ACCENDERE = (
    "Per accendere il permesso si riavvia il server con --allow-write: "
    "MCP «python3 scripts/mcp_server.py --allow-write» (con l'SDK "
    "«python3 scripts/mcp_server_sdk.py --allow-write»; da un client, \"--allow-write\" "
    "in coda agli args di .mcp.json); API «python3 scripts/dm.py api --allow-write» "
    "(con DM_API_TOKEN); l'interfaccia locale segue l'API: riavviata l'API, va "
    "riavviata anche lei («python3 -m interfacce.locale»). Il permesso vale per tutta "
    "la sessione del server e per tutti i tool, non solo per questa chiamata.")


def istruzioni(scrittura: bool) -> str:
    """Le istruzioni di `initialize`, uguali per il server a mano e per quello con l'SDK."""
    testa = ("I tool di RumblingStone, dal manifest di ADR-0012. "
             "Girano dalla radice del repo. ")
    if scrittura:
        return testa + ("Il server è avviato con --allow-write: partono anche i tool che "
                        "scrivono file, canone e commit, per tutta la sessione.")
    return testa + ("Il server è in sola lettura: parte solo ciò che elenca "
                    "scripts/sola_lettura.toml, tool per tool e argomento per argomento; "
                    "il resto è elencato ma rifiutato, e il rifiuto dice come accendere il "
                    "permesso (--allow-write).")


class Rifiuto(ValueError):
    """La chiamata non parte. Il messaggio va all'utente: dice **cosa** e **perche'**."""


def _path_sicuro(valore: str, chiave: str) -> str:
    """**S-4**: un percorso resta dentro il repo. Risolto, non solo guardato."""
    radice = os.path.realpath(ROOT)
    completo = os.path.realpath(os.path.join(radice, valore))
    if completo != radice and not completo.startswith(radice + os.sep):
        raise Rifiuto(f"«{chiave}»: il percorso «{valore}» esce dalla radice del "
                      f"repo. I tool girano solo su file di questo repo.")
    relativo = os.path.relpath(completo, radice)
    # `.git/` è dove git tiene ciò che poi esegue (gli hook) e la storia: nessun tool ci passa,
    # nemmeno con la scrittura. Senza maiuscole, per i dischi che non le distinguono.
    if ".git" in relativo.lower().split(os.sep):
        raise Rifiuto(f"«{chiave}»: il percorso «{valore}» sta dentro .git/")
    # chi riceve il percorso può passarlo a `expanduser`, che porta «~/x» nella HOME
    if relativo.startswith("~"):
        raise Rifiuto(f"«{chiave}»: il percorso «{valore}» comincia per «~»")
    return relativo


def _valida(valore: Any, a: dict, chiave: str) -> list[str]:
    """**S-3**: tipo ed `enum`. Restituisce i pezzi gia' pronti come stringa."""
    tipo = a["type"]
    if tipo == "bool":
        if not isinstance(valore, bool):
            raise Rifiuto(f"«{chiave}» vuole vero/falso, non {type(valore).__name__}")
        return []
    valori = valore if isinstance(valore, list) else [valore]
    if len(valori) > 1 and not a.get("repeatable"):
        raise Rifiuto(f"«{chiave}» non è ripetibile")
    fuori = []
    for v in valori:
        # `True`/`False` è un int per Python: passerebbe per numero o diventerebbe il file «False»
        if isinstance(v, bool):
            raise Rifiuto(f"«{chiave}» non vuole vero/falso")
        if tipo == "int":
            if not isinstance(v, int):
                raise Rifiuto(f"«{chiave}» vuole un intero")
        elif tipo == "float":
            if not isinstance(v, (int, float)):
                raise Rifiuto(f"«{chiave}» vuole un numero")
        elif not isinstance(v, (str, int, float)):
            raise Rifiuto(f"«{chiave}» vuole una stringa")
        s = str(v)
        if a["type"] == "subcommand" and not a.get("choices"):
            raise Rifiuto(f"«{chiave}»: il manifest non dà l'elenco dei sottocomandi, non parte")
        # nessun testo che comincia per «-», di un flag o di un posizionale: lo script lo può passare
        # a git, a gh o a un altro programma, che lo legge come un'opzione. I negativi sono int/float.
        if tipo not in ("int", "float") and s.startswith("-"):
            raise Rifiuto(f"«{chiave}»: un valore non comincia per «-»")
        if a.get("nome") and (s in ("", ".", "..") or "/" in s or "\\" in s):
            raise Rifiuto(f"«{chiave}» vuole un nome semplice, senza cartelle")
        if a.get("choices") and s not in a["choices"]:
            raise Rifiuto(f"«{chiave}»: «{s}» non è fra {', '.join(a['choices'])}")
        fuori.append(_path_sicuro(s, chiave) if tipo == "path" else s)
    return fuori


def costruisci(t: dict, argomenti: dict[str, Any]) -> list[str]:
    """La riga di comando, come **lista** (S-2: mai una stringa, mai una shell)."""
    per_chiave = {mcp_key(a["name"]): a for a in t.get("args", [])}
    sconosciute = set(argomenti) - set(per_chiave)
    if sconosciute:
        raise Rifiuto("argomenti non previsti: " + ", ".join(sorted(sconosciute)))
    for chiave, a in per_chiave.items():
        if a.get("required") and chiave not in argomenti:
            raise Rifiuto(f"manca l'argomento obbligatorio «{chiave}»")

    # ⚠️ **Non** da `invocation`: quella e' una riga d'esempio per gli umani, e
    # mescola il comando con segnaposto e flag di comodo — `MANIFEST.json`,
    # `<cartella>`, `--all`, `--check`. Nove tool su quarantasei ne hanno uno, e
    # passarla verbatim vorrebbe dire lanciare `--all` che nessuno ha chiesto.
    # Il fatto a macchina sono `path` e `language`.
    argv = ([sys.executable] if t["language"] == "python" else []) + [str(ROOT / t["path"])]
    # Con argparse le opzioni del parser principale vanno PRIMA del sottocomando
    # e quelle del sottocomando DOPO («coerenza_campagna fatti --state»): prima
    # del nome il parser principale le rifiuta. Il manifest lo dice con l'ordine
    # degli argomenti: un'opzione elencata prima del sottocomando e' del parser
    # principale (riscontro_srd --cache), una elencata dopo e' sua (ADR-0125).
    sotto_visto = not any(a["type"] == "subcommand" for a in per_chiave.values())
    prima: list[str] = []
    sotto: list[str] = []
    opzioni: list[str] = []
    posizionali: list[str] = []
    for chiave, a in per_chiave.items():          # l'ordine e' quello del manifest
        if a["type"] == "subcommand":
            sotto_visto = True
        if chiave not in argomenti:
            continue
        pezzi = _valida(argomenti[chiave], a, chiave)
        flag = a["name"].split("/")[0]
        if a["type"] == "subcommand":
            sotto.extend(pezzi)
            continue
        dove = opzioni if sotto_visto else prima
        if not flag.startswith("-"):
            posizionali.extend(pezzi)
            continue
        if a["type"] == "bool":
            if argomenti[chiave]:
                dove.append(flag)
            continue
        # `--flag=valore` e non `--flag valore`: un valore che comincia per «-»
        # verrebbe letto come un'altra opzione, ed e' il modo in cui un argomento
        # si trasforma in un comando.
        dove.extend(f"{flag}={p}" for p in pezzi)
    argv += prima + sotto + opzioni
    if posizionali:
        # `--` chiude le opzioni: da qui in poi sono valori, anche se cominciano
        # per «-». argparse lo capisce, ed e' la stessa difesa di sopra.
        argv.append("--")
        argv.extend(posizionali)
    return argv


# --------------------------------------------------------------------------
# L'esecuzione e la busta
# --------------------------------------------------------------------------
def _tronca(s: str, tetto: int) -> tuple[str, int]:
    if len(s) <= tetto:
        return s, 0
    return s[:tetto] + f"\n… [troncato: {len(s) - tetto} byte in più]", len(s) - tetto


def _segnala_albero(p: subprocess.Popen, segnale: int | None = None) -> None:
    """Il segnale (difetto: uccidi) al tool e a tutto ciò che ha lanciato."""
    if _GRUPPI:
        try:
            os.killpg(p.pid, signal.SIGKILL if segnale is None else segnale)
        except (ProcessLookupError, PermissionError):
            pass                          # il gruppo è già finito
        return
    subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
    p.kill()


def ferma_tutti() -> None:
    """Uccide i tool in corso, con i loro figli: per chi li esegue in un thread."""
    for p in list(_attivi):
        _segnala_albero(p)


#: i segnali con cui si chiude un server: senza gestore i tool in corso gli sopravvivono
CHIUSURA = tuple(getattr(signal, n) for n in ("SIGTERM", "SIGHUP") if hasattr(signal, n))


def ferma_ai_segnali(*segnali: int) -> None:
    """A questi segnali (difetto: SIGTERM, SIGHUP) ferma i tool in corso e poi fa quello che si
    faceva prima. Solo dal filo principale; un segnale ignorato (`nohup`) resta ignorato."""
    for numero in segnali or CHIUSURA:
        prima = signal.getsignal(numero)
        if prima == signal.SIG_IGN:
            continue

        def gestore(n, cornice, prima=prima):
            ferma_tutti()
            if callable(prima):
                prima(n, cornice)
            else:                         # il difetto: morire di quel segnale
                signal.signal(n, signal.SIG_DFL)
                os.kill(os.getpid(), n)

        signal.signal(numero, gestore)


def _lancia(argv: list[str], timeout: int) -> subprocess.CompletedProcess:
    """Come `subprocess.run`, ma quando si arrende ferma l'albero e non il solo figlio."""
    with subprocess.Popen(                            # S-2: shell=False (difetto)
            argv, cwd=ROOT, stdin=subprocess.DEVNULL,          # lo stdin è del client, non del tool
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            start_new_session=_GRUPPI,
            env={**os.environ, "PYTHONIOENCODING": "utf-8", **AMBIENTE_SOLA_LETTURA}) as p:
        _attivi.add(p)
        try:
            out, err = p.communicate(timeout=timeout)
        except KeyboardInterrupt:
            if _GRUPPI:                   # il Ctrl+C non gli è arrivato: lo si inoltra
                _segnala_albero(p, signal.SIGINT)
                try:
                    p.wait(timeout=GRAZIA_CTRL_C)
                except subprocess.TimeoutExpired:
                    pass
            _segnala_albero(p)
            raise
        except BaseException:
            _segnala_albero(p)
            raise
        finally:
            _attivi.discard(p)
    return subprocess.CompletedProcess(argv, p.returncode, out, err)


def esegui(t: dict, argv: list[str], timeout: int = TIMEOUT,
           tetto: int = TETTO_OUTPUT) -> dict:
    """Lancia e restituisce la **busta**. Un'uscita ≠ 0 e' un risultato, non un guasto.

    Campi (versione 1): `versione`, `tool`, `ok`, `codice` (None se non e' partito
    o non ha finito), `stdout`, `stderr`, `durata_s`, `troncato`, `senso_codice`
    (cosa vuole dire quel codice secondo il manifest), `errore` (None, «timeout»,
    «eseguibile_mancante» o «rifiuto»), `messaggio`.
    """
    busta: dict[str, Any] = {
        "versione": VERSIONE_BUSTA, "tool": t["id"], "ok": False, "codice": None,
        "stdout": "", "stderr": "", "durata_s": 0.0, "troncato": False,
        "senso_codice": None, "errore": None, "messaggio": None,
    }
    inizio = time.monotonic()
    try:
        esito = _lancia(argv, timeout)
    except subprocess.TimeoutExpired:
        busta.update(errore="timeout", timeout_s=timeout, durata_s=round(time.monotonic() - inizio, 2),
                     messaggio=f"⏱ «{t['id']}» non ha finito entro {timeout} s ed è stato fermato.")
        return busta
    except FileNotFoundError:
        busta.update(errore="eseguibile_mancante",
                     messaggio=f"✗ eseguibile non trovato per «{t['id']}»: {argv[0]}")
        return busta
    except (OSError, ValueError) as exc:  # argv troppo lungo (E2BIG) o con un byte nullo
        busta.update(errore="rifiuto",
                     messaggio=f"✗ «{t['id']}» non si lancia: {getattr(exc, 'strerror', None) or exc}")
        return busta
    corpo, tagliato = _tronca(esito.stdout or "", tetto)
    errore, tagliato_e = _tronca(esito.stderr or "", tetto // 4)
    busta.update(
        ok=esito.returncode == 0, codice=esito.returncode, stdout=corpo, stderr=errore,
        durata_s=round(time.monotonic() - inizio, 2), troncato=bool(tagliato or tagliato_e),
        senso_codice=t.get("exit_codes", {}).get(str(esito.returncode)),
    )
    return busta


def a_mcp(busta: dict, id_tool: str | None = None) -> dict:
    """La busta nella forma che il protocollo MCP si aspetta (testo, `isError`)."""
    if busta["errore"]:
        return {"isError": True, "content": [{"type": "text", "text": busta["messaggio"]}]}
    testo = busta["stdout"]
    if busta["stderr"].strip():
        testo += ("\n" if testo else "") + "— stderr —\n" + busta["stderr"]
    if busta["codice"] != 0:
        # Il manifest sa gia' cosa vuol dire il codice 3 di suggest_encounter.
        # Tradurlo e' la differenza fra un agente che ritenta a caso e uno che
        # cambia parametri.
        senso = busta["senso_codice"]
        testa = f"uscita {busta['codice']}" + (f" — {senso}" if senso else "")
        testo = f"[{busta['tool']}: {testa}]\n" + testo
    return {
        "isError": busta["codice"] != 0,
        "content": [{"type": "text", "text": testo or f"[{busta['tool']}: nessun output]"}],
        "_durata": busta["durata_s"], "_codice": busta["codice"],
    }


# --------------------------------------------------------------------------
# Le difese S-1, S-5, S-7 e la chiamata per nome
# --------------------------------------------------------------------------
def controlla(catalogo: dict[str, dict], nome: str | None, argomenti: dict[str, Any] | None,
              scrittura: bool = False) -> dict:
    """S-1, S-5 e S-7 (ADR-0148): restituisce il tool, o solleva `Rifiuto` col perche'."""
    t = catalogo.get(nome)
    if t is None:                                           # S-1
        raise Rifiuto(f"tool sconosciuto: «{nome}». Sono esposti solo i tool "
                      f"dichiarati in scripts/tools.manifest.json.")
    if _scrive(t) and not scrittura:                        # S-5
        raise Rifiuto(
            f"«{nome}» scrive contenuto del repo"
            + (" e fa commit git" if t["side_effects"].get("git_commit") else "")
            + ". Il server è avviato in sola lettura: il canone si scrive su "
              "un branch di gruppo con l'occhio del DM sopra (ADR-0007). "
            + COME_ACCENDERE)
    _controlla_argomenti(nome, t, argomenti or {}, scrittura)
    if not scrittura:
        _controlla_ammessi(nome, t, argomenti or {})
    return t


def _controlla_ammessi(nome: str, t: dict, argomenti: dict[str, Any]) -> None:
    """In sola lettura è negato tutto ciò che `scripts/sola_lettura.toml` non elenca."""
    coda = " In sola lettura parte solo ciò che è in scripts/sola_lettura.toml. " + COME_ACCENDERE
    voce = ammessi().get(nome)
    if voce is None:
        raise Rifiuto(f"«{nome}» non è fra i tool ammessi." + coda)
    per_chiave = {mcp_key(a["name"]): a for a in t.get("args", [])}
    for chiave, valore in argomenti.items():
        a = per_chiave.get(chiave)
        if a is None:
            continue                                     # lo rifiuta `costruisci`
        n = a["name"].lstrip("-")
        scelte = voce.get("scelte", {}).get(n)
        if scelte is None:
            if n not in voce.get("argomenti", []) or a["type"] == "subcommand" or a.get("choices"):
                raise Rifiuto(f"«{nome}»: l'argomento «{chiave}» non è fra gli ammessi." + coda)
            continue
        ok = a.get("choices", []) if scelte == "*" else scelte
        for v in valore if isinstance(valore, list) else [valore]:
            # un valore che non esiste lo rifiuta `costruisci`, con l'elenco di quelli veri
            if v in a.get("choices", []) and v not in ok:
                raise Rifiuto(f"«{nome}»: «{chiave}={v}» non è fra i valori ammessi." + coda)
    # il sottocomando si dice: se manca (o è `[]`) argparse lo prende dal primo posizionale
    for chiave, a in per_chiave.items():
        if a["type"] != "subcommand":
            continue
        ok = voce.get("scelte", {}).get(a["name"].lstrip("-"), [])
        pezzi = _valida(argomenti[chiave], a, chiave) if chiave in argomenti else []
        if len(pezzi) != 1 or (ok != "*" and pezzi[0] not in ok):
            raise Rifiuto(f"«{nome}»: serve un solo «{chiave}» fra gli ammessi"
                          f" ({', '.join(a['choices'] if ok == '*' else ok)})." + coda)
    for n in voce.get("richiesti", []):
        if not any(a["name"].lstrip("-") == n and argomenti.get(c) is True for c, a in per_chiave.items()):
            raise Rifiuto(f"«{nome}»: senza «{n}» non è ammesso." + coda)


def _controlla_argomenti(nome: str, t: dict, argomenti: dict[str, Any], scrittura: bool) -> None:
    """S-7: flag e sottocomandi vietati al server, e quelli che scrivono e vogliono il permesso."""
    se = t["side_effects"]
    vietati = set(se.get("mcp_vietati", []))                    # ADR-0148
    per_chiave = {mcp_key(a["name"]): a for a in t.get("args", [])}
    chiesti: set[str] = set()
    flag: set[str] = set()
    for chiave, valore in argomenti.items():
        a = per_chiave.get(chiave)
        if a is None or valore is False or valore is None:     # lo sconosciuto lo rifiuta `costruisci`
            continue
        if a["type"] == "subcommand" or not a["name"].startswith("-"):
            # anche dentro una lista: `["installa"]` è `installa`
            chiesti |= {v for v in (valore if isinstance(valore, list) else [valore]) if isinstance(v, str)}
            if a["type"] == "path":
                chiesti |= set(_valida(valore, a, chiave))      # e `./installa` pure
        else:
            flag.add(a["name"].split("/")[0])
    fuori = (chiesti | flag) & vietati
    if fuori:
        # il motivo è quello del manifest del tool: il server non lo indovina
        note = str(se.get("notes") or "").strip()
        raise Rifiuto(
            f"«{nome} {' '.join(sorted(fuori))}» è fuori dalla sola lettura "
            "del server (mcp_vietati nel manifest)"
            + (f". Dal manifest: {note.rstrip('.')}." if note else
               ": ha effetti che il server non lascia partire.")
            + " Dal server MCP non parte, nemmeno con --allow-write: si lancia a mano "
              "dalla shell.")
    if not scrittura:
        # chi scrive se non gli si dice di provare soltanto
        a_secco = se.get("mcp_a_secco", [])
        if a_secco and not flag & set(a_secco):
            raise Rifiuto(f"«{nome}» scrive file: in sola lettura parte solo con "
                          f"{' o '.join(a_secco)}. " + COME_ACCENDERE)
    da_permesso = (chiesti | flag) & set(se.get("mcp_scrittura", []))
    if da_permesso and not scrittura:
        raise Rifiuto(f"«{nome} {' '.join(sorted(da_permesso))}» scrive file: il server è avviato in sola "
                      "lettura. " + COME_ACCENDERE)


def chiama(catalogo: dict[str, dict], nome: str, argomenti: dict[str, Any] | None = None,
           scrittura: bool = False, timeout: int = TIMEOUT) -> dict:
    """Dal nome alla busta, con tutte le difese. Un rifiuto e' una busta con `errore: rifiuto`."""
    try:
        t = controlla(catalogo, nome, argomenti, scrittura)
        argv = costruisci(t, argomenti or {})
    except Rifiuto as e:
        return {"versione": VERSIONE_BUSTA, "tool": nome, "ok": False, "codice": None,
                "stdout": "", "stderr": "", "durata_s": 0.0, "troncato": False,
                "senso_codice": None, "errore": "rifiuto", "messaggio": str(e)}
    return esegui(t, argv, timeout)
