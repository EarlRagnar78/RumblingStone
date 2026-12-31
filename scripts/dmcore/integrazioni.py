"""dmcore.integrazioni — i plugin di dm.py si accendono da `integrazioni.toml` (R-236, ADR-0193).

Tre cose, e nessuna di più:

1. **L'elenco.** `integrazioni.toml` ha una tabella `[plugin.NOME]` con `attivo` e `cartella`.
   Si valida con `scripts/schemas/integrazioni.schema.json` e ogni difetto esce con file e riga.
2. **Il caricamento.** `importlib.util.spec_from_file_location`, solo per un plugin elencato, acceso,
   la cui cartella sta sotto `plugins/` o `plugin-esempio/` e il cui modulo è un file vero
   (niente collegamenti simbolici, niente `..`). Gli entry point non si usano: in un clone senza
   installazione ne trovano 0 su 10 e accettano `os:system` (misura in
   `plans/esperimenti/plugin-dm-2026-12-21/`).
3. **Gli hook.** pluggy (portato in `_vendor/`, sha256 in `LIBRERIE.toml`) gestisce solo gli hook
   `dm_registra`, `dm_verifica` e `dm_su_sessione_chiusa`; non serve alla scoperta.

Un plugin spento non esegue una riga del suo codice: i suoi comandi entrano nel registro solo da
`plugin.toml` (dati), e solo se è acceso.
"""
from __future__ import annotations

import importlib.util
import inspect
import json
import re
import sys
from pathlib import Path
from typing import Any

from . import plugin_manifest as pm

ROOT = Path(__file__).resolve().parents[2]
FILE = "integrazioni.toml"
SCHEMA = ROOT / "scripts" / "schemas" / "integrazioni.schema.json"
CARTELLE_AMMESSE = ("plugins", "plugin-esempio")
_FORMATO_CARTELLA = r"(plugins|plugin-esempio)(/[A-Za-z0-9_-]+)?"  # come lo schema

from ._vendor import pluggy  # noqa: E402  (portato in _vendor, versione e sha256 in LIBRERIE.toml)

hookspec = pluggy.HookspecMarker("dm")
hookimpl = pluggy.HookimplMarker("dm")


class ErroreCaricamento(Exception):
    """Il plugin non si carica: il messaggio dice quale e perché."""


class Specifiche:
    """Gli hook che un plugin può implementare. Uno che manca non è un errore."""

    @hookspec
    def dm_registra(self, registro):
        """Aggiunge i comandi del plugin al registro (R-311)."""

    @hookspec
    def dm_verifica(self):
        """Il controllo di salute: un elenco di {controllo, stato, motivo, luogo} (R-313)."""

    @hookspec
    def dm_su_sessione_chiusa(self, esito):
        """Chiamato a fine sessione."""

    @hookspec
    def dm_su_spegnimento(self):
        """Chiamato da `dm.py integrazioni disabilita`, mentre il plugin è ancora acceso (R-317):
        chiude ciò che il plugin ha aperto (un processo, un file di blocco). Come `deactivate` di VS Code."""

    @hookspec
    def dm_su_accensione(self):
        """Chiamato da `dm.py integrazioni abilita`, dopo che il plugin è acceso (R-317): rifà ciò che
        serve a ripartire da zero (la configurazione resta nei file, non in memoria)."""


def schema() -> dict[str, Any]:
    return json.loads(SCHEMA.read_text(encoding="utf-8"))


def leggi(radice: Path = ROOT) -> dict[str, dict]:
    """Le voci `[plugin.NOME]` di `integrazioni.toml`, per nome. Senza file: nessun plugin."""
    import tomllib
    f = Path(radice) / FILE
    if not f.is_file():
        return {}
    try:
        dati = tomllib.loads(f.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as e:
        raise ErroreCaricamento(f"{FILE} non si legge: {e}") from e
    voci = dati.get("plugin", {})
    if not isinstance(voci, dict) or not all(isinstance(v, dict) for v in voci.values()):
        raise ErroreCaricamento(f"{FILE}: «plugin» deve essere una tabella di tabelle")
    return dict(voci)


def acceso(voce: dict) -> bool:
    """Acceso solo con `attivo = true` booleano: una stringa come «no» non accende niente."""
    return voce.get("attivo") is True


def _difetto(file: str, riga: int, perc: str, msg: str) -> dict:
    return {"file": file, "riga": riga, "percorso": perc, "messaggio": msg}


def cartella_del_plugin(radice: Path, cartella: str) -> Path:
    """La cartella risolta, o `ErroreCaricamento` se esce dalle cartelle ammesse del repo."""
    if not isinstance(cartella, str) or not re.fullmatch(_FORMATO_CARTELLA, cartella):
        raise ErroreCaricamento(f"«{cartella}»: formato non ammesso (plugins/NOME o plugin-esempio)")
    radice = Path(radice).resolve()
    grezzo = Path(radice) / cartella
    if any(p == ".." for p in Path(cartella).parts) or Path(cartella).is_absolute():
        raise ErroreCaricamento(f"«{cartella}»: percorso non ammesso (assoluto o con «..»)")
    cursore = radice
    for parte in Path(cartella).parts:
        cursore = cursore / parte
        if cursore.is_symlink():
            raise ErroreCaricamento(f"«{cartella}»: «{parte}» è un collegamento simbolico")
    ris = grezzo.resolve()
    ammesse = [(radice / c).resolve() for c in CARTELLE_AMMESSE]
    if not any(ris == a or a in ris.parents for a in ammesse):
        raise ErroreCaricamento(f"«{cartella}» non sta sotto {' o '.join(c + '/' for c in CARTELLE_AMMESSE)}")
    if not ris.is_dir():
        raise ErroreCaricamento(f"la cartella «{cartella}» non c'è")
    return ris


def controlla(radice: Path = ROOT) -> list[dict]:
    """I difetti di `integrazioni.toml`: schema, cartelle, `plugin.toml` e nome coerente."""
    radice = Path(radice)
    f = radice / FILE
    if not f.is_file():
        return [_difetto(str(f), 1, "", f"manca {FILE} nella radice del repo")]
    testo = f.read_text(encoding="utf-8")
    difetti = pm.controlla_testo(testo, FILE, schema_dato=schema())
    if difetti:
        return difetti
    righe = pm.righe_del_toml(testo)
    for nome, voce in leggi(radice).items():
        riga = pm.riga_di(righe, ("plugin", nome, "cartella"))
        try:
            cart = cartella_del_plugin(radice, voce["cartella"])
        except ErroreCaricamento as e:
            difetti.append(_difetto(FILE, riga, f"plugin.{nome}.cartella", str(e)))
            continue
        for d in pm.controlla(cart):
            difetti.append({**d, "percorso": f"plugin.{nome}: {d['percorso']}".rstrip(": ")})
        dati = _manifest(cart)
        if dati and dati.get("nome") != nome:
            difetti.append(_difetto(FILE, pm.riga_di(righe, ("plugin", nome)), f"plugin.{nome}",
                                    f"il «nome» di {voce['cartella']}/plugin.toml è «{dati.get('nome')}», "
                                    f"non «{nome}»"))
    if not difetti:
        for msg in controlla_divisione(radice)["errori"]:
            difetti.append(_difetto(FILE, 1, "divisione", msg))
    return sorted(difetti, key=lambda x: (x["file"], x["riga"], x["percorso"]))


def chiavi_dello_schema() -> list[str]:
    """Le chiavi di una tabella [plugin.NOME], dallo schema: l'elenco che i commenti devono spiegare."""
    voce = schema()["properties"]["plugin"]["additionalProperties"]
    return sorted(voce["properties"])


def controlla_commenti(radice: Path = ROOT) -> list[dict]:
    """Ogni chiave di una tabella [plugin.NOME] ha nel file un commento con un esempio (R-318).

    L'esempio è una riga di commento «Esempio: chiave = valore». Una chiave nuova nello schema senza
    commento fa uscire il difetto: la spiegazione sta nel file che si modifica, non in una guida
    che invecchia.
    """
    f = Path(radice) / FILE
    if not f.is_file():
        return [_difetto(str(f), 1, "", f"manca {FILE} nella radice del repo")]
    commenti = [r.lstrip()[1:].strip() for r in f.read_text(encoding="utf-8").splitlines() if r.lstrip().startswith("#")]
    difetti = []
    for chiave in chiavi_dello_schema():
        if not any(re.match(rf"Esempio:?\s+{re.escape(chiave)}\s*=\s*\S", c) for c in commenti):
            difetti.append(_difetto(FILE, 1, chiave,
                                    f"la chiave «{chiave}» non ha un commento con un esempio "
                                    f"(una riga «# Esempio: {chiave} = …» sopra le tabelle)"))
    return difetti


def _manifest(cart: Path) -> dict | None:
    import tomllib
    try:
        return tomllib.loads((cart / pm.FILE).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError):
        return None


def carica_modulo(radice: Path, nome: str, voce: dict) -> Any:
    """Importa il modulo del plugin `nome`. Solo se è elencato, acceso e dentro le cartelle ammesse."""
    if not acceso(voce):
        raise ErroreCaricamento(f"il plugin «{nome}» è spento")
    cart = cartella_del_plugin(radice, voce["cartella"])
    dati = _manifest(cart)
    if dati is None or not isinstance(dati.get("modulo"), str):
        raise ErroreCaricamento(f"«{nome}»: plugin.toml manca o non si legge")
    if dati.get("nome") != nome:
        raise ErroreCaricamento(f"«{nome}»: il plugin.toml dichiara il nome «{dati.get('nome')}»")
    if not re.fullmatch(r"[A-Za-z0-9_]+\.py", dati["modulo"]):
        raise ErroreCaricamento(f"«{nome}»: nome di modulo non ammesso «{dati['modulo']}»")
    mod = cart / dati["modulo"]
    if mod.is_symlink() or not mod.is_file() or mod.resolve().parent != cart:
        raise ErroreCaricamento(f"«{nome}»: il modulo «{dati['modulo']}» deve essere un file nella cartella")
    nome_mod = f"dm_plugin_{nome}"
    spec = importlib.util.spec_from_file_location(nome_mod, mod)
    if spec is None or spec.loader is None:
        raise ErroreCaricamento(f"«{nome}»: il modulo non si può caricare")
    m = importlib.util.module_from_spec(spec)
    # nome proprio per plugin (`dm_plugin_NOME`): non sostituisce un modulo vero e due plugin non
    # collidono. In sys.modules serve a chi usa @dataclass con annotazioni rinviate.
    sys.modules[nome_mod] = m
    try:
        spec.loader.exec_module(m)
    except Exception as e:
        sys.modules.pop(nome_mod, None)
        raise ErroreCaricamento(f"«{nome}»: il modulo non si carica: {type(e).__name__}: {e}") from e
    return m


def gestore(radice: Path = ROOT) -> pluggy.PluginManager:
    """Il gestore di hook con i soli plugin accesi. Un plugin che non si carica salta l'intero gestore."""
    pm_ = pluggy.PluginManager("dm")
    pm_.add_hookspecs(Specifiche)
    for nome, voce in sorted(leggi(radice).items()):
        if not acceso(voce):
            continue
        pm_.register(_come_oggetto(carica_modulo(radice, nome, voce)), name=nome)
    pm_.check_pending()
    return pm_


def difetto_degli_hook(nome: str, modulo: Any) -> str | None:
    """Il primo difetto di nome o di firma degli hook di `modulo`, detto da pluggy; `None` se non ce n'è.

    Registra il modulo in un gestore a perdere: la firma la controlla `register`, il nome
    sconosciuto `check_pending`. Non chiama nessun hook.
    """
    pm_ = pluggy.PluginManager("dm")
    pm_.add_hookspecs(Specifiche)
    try:
        pm_.register(_come_oggetto(modulo), name=nome)
        pm_.check_pending()
    except pluggy.PluginValidationError as e:
        return " ".join(str(e).split())
    return None


def _come_oggetto(modulo: Any) -> Any:
    """Le funzioni `dm_*` del modulo, marcate come hook senza toccare il file del plugin.

    I nomi di `Specifiche` si prendono comunque siano definiti (anche importati). Ogni altra
    funzione `dm_*` scritta nel modulo si marca anch'essa, così pluggy la vede e `check_pending`
    boccia il nome sbagliato (R-309).
    """
    class _P:
        def __repr__(self) -> str:
            return getattr(modulo, "__name__", "plugin")
    p = _P()
    noti = {n for n in vars(Specifiche) if n.startswith("dm_")}
    for h, f in list(vars(modulo).items()):
        if not h.startswith("dm_") or not callable(f):
            continue
        if h in noti or (inspect.isfunction(f) and f.__module__ == modulo.__name__):
            setattr(p, h, hookimpl(f))
    return p


def voci_di_plugin(radice: Path = ROOT) -> list[dict]:
    """Le voci di registro dei plugin accesi, lette da `plugin.toml` (dati): nessun codice parte."""
    from . import registro as reg
    voci: list[dict] = []
    for nome, voce in sorted(leggi(radice).items()):
        if not acceso(voce):
            continue
        dati = _manifest(cartella_del_plugin(radice, voce["cartella"])) or {}
        for cmd, c in sorted(dati.get("comandi", {}).items()):
            voci.append({
                "chiave": f"{nome}/{cmd}", "tipo": "tool", "plugin": nome,
                "riassunto": c.get("riassunto", ""),
                "schema_ingresso": c.get("ingresso", {"type": "object", "properties": {}}),
                "schema_uscita": c.get("uscita", reg.SCHEMA_USCITA_BUSTA),
                "scrive": bool(c.get("scrive")), "esponibile_mcp": False,
            })
    return voci


def appartenenza(radice: Path = ROOT) -> dict[str, tuple[str, bool]]:
    """`{tool: (plugin, acceso)}` per i tool del manifest che un plugin dichiara in `strumenti` (R-317).

    Si legge solo `plugin.toml` (dati): nessun codice parte. Un plugin che non si legge non
    reclama nessun tool, e il verificatore (`dm.py integrazioni --check`) ne dice il motivo.
    """
    out: dict[str, tuple[str, bool]] = {}
    try:
        elenco = leggi(radice)
    except Exception:  # noqa: BLE001  (un integrazioni.toml rotto lo dice --check, qui non si ferma tutto)
        return out
    for nome, voce in sorted(elenco.items()):
        try:
            dati = _manifest(cartella_del_plugin(radice, voce["cartella"])) or {}
        except ErroreCaricamento:
            continue
        for t in dati.get("strumenti", []):
            out.setdefault(t, (nome, acceso(voce)))
    return out


def tool_spenti(radice: Path = ROOT) -> set[str]:
    """I tool del manifest di un plugin spento: non entrano in registro, MCP e REST."""
    return {t for t, (_, on) in appartenenza(radice).items() if not on}


# Gli eseguibili di sistema che ogni tool usa: non dicono a quale plugin appartiene un tool.
_BINARI_COMUNI = {"git", "python3", "bash"}


def _import_fra_tool(tools: list[dict], radice: Path) -> dict[str, set[str]]:
    """`{tool: {tool importati}}` fra gli script del manifest, letti con `ast` (niente si esegue)."""
    import ast
    per_modulo = {Path(t["path"]).stem: t["id"] for t in tools if t["path"].endswith(".py")}
    grafo: dict[str, set[str]] = {}
    for t in tools:
        f = radice / t["path"]
        if not t["path"].endswith(".py") or not f.is_file():
            continue
        try:
            albero = ast.parse(f.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeDecodeError, OSError):
            continue
        usati: set[str] = set()
        for n in ast.walk(albero):
            if isinstance(n, ast.Import):
                nomi = [a.name.split(".")[0] for a in n.names]
            elif isinstance(n, ast.ImportFrom) and n.module and n.level == 0:
                nomi = [n.module.split(".")[0]]
            else:
                continue
            usati |= {per_modulo[x] for x in nomi if x in per_modulo and per_modulo[x] != t["id"]}
        grafo[t["id"]] = usati
    return grafo


def controlla_divisione(radice: Path = ROOT) -> dict[str, list[str]]:
    """Il criterio con cui i tool stanno in un plugin (R-317), verificato, non creduto.

    1. **Esistenza**: ogni tool di «strumenti» è nel manifest, e in un plugin solo.
    2. **Chiusura** (Common Closure / forbidden contract): un tool che sta in un plugin non è importato
       da uno script che sta fuori da quel plugin; spento il plugin non si rompe nessun altro tool.
    3. **Coesione** (Common Reuse): ogni tool del plugin ha una ragione dichiarata nel manifest per
       stare lì, cioè usa la rete o un eseguibile esterno che non sia git, python3 o bash. Il plugin
       raggruppa chi condivide un servizio, non chi ha un nome simile.
    Restituisce `errori` (il criterio è violato) e `candidati` (tool con la stessa ragione ancora nel nucleo).
    """
    manifest = Path(radice) / "scripts" / "tools.manifest.json"
    if not manifest.is_file():
        return {"errori": [], "candidati": []}
    tools = json.loads(manifest.read_text(encoding="utf-8"))["tools"]
    per_id = {t["id"]: t for t in tools}
    errori: list[str] = []
    proprietario: dict[str, str] = {}
    for tool, (plugin, _) in sorted(appartenenza(radice).items()):
        if tool not in per_id:
            errori.append(f"«{plugin}»: il tool «{tool}» di «strumenti» non è nel manifest")
            continue
        proprietario[tool] = plugin
    # un tool in due plugin: appartenenza() tiene il primo, qui si guarda il file
    visti: dict[str, str] = {}
    for nome, voce in sorted(leggi(radice).items()):
        try:
            dati = _manifest(cartella_del_plugin(radice, voce["cartella"])) or {}
        except ErroreCaricamento:
            continue
        for t in dati.get("strumenti", []):
            if t in visti and visti[t] != nome:
                errori.append(f"il tool «{t}» è in due plugin: «{visti[t]}» e «{nome}»")
            visti.setdefault(t, nome)
    grafo = _import_fra_tool(tools, Path(radice))
    for da, usati in sorted(grafo.items()):
        for a in sorted(usati):
            if a in proprietario and proprietario.get(da) != proprietario[a]:
                errori.append(f"«{da}» importa «{a}», che è del plugin «{proprietario[a]}»: spento il plugin "
                              f"si rompe «{da}». Metti i due tool nello stesso plugin o togli l'import")
    for tool, plugin in sorted(proprietario.items()):
        t = per_id[tool]
        ragioni = bool(t["side_effects"].get("network")) or bool(set(t["external_bins"]) - _BINARI_COMUNI)
        if not ragioni:
            errori.append(f"«{plugin}»: il tool «{tool}» non usa la rete né un eseguibile esterno: nel manifest non c'è "
                          f"una ragione per stare in un plugin di servizio")
    candidati = sorted(t["id"] for t in tools
                       if t["id"] not in proprietario and t["side_effects"].get("network"))
    return {"errori": errori, "candidati": candidati}


def al_cambio_di_stato(radice: Path, nome: str, hook: str) -> str | None:
    """Chiama `dm_su_spegnimento` o `dm_su_accensione` del plugin `nome` (acceso in quel momento).

    Un plugin che non ha l'hook non è un errore. Un hook che fallisce non ferma l'interruttore: il
    messaggio torna a chi chiama, che lo mostra come avviso (come `deactivate` di VS Code, che non
    può impedire lo spegnimento).
    """
    voce = leggi(radice).get(nome)
    if voce is None or not acceso(voce):
        return None
    try:
        f = getattr(carica_modulo(radice, nome, voce), hook, None)
        if callable(f):
            f()
    except Exception as e:  # noqa: BLE001  (il plugin è codice di terzi: qualunque guasto è un avviso)
        return f"«{nome}»: {hook} non è riuscito: {type(e).__name__}: {e}"
    return None


_RIGA_TABELLA = re.compile(r"^\[plugin\.([A-Za-z0-9_-]+)\]\s*(#.*)?$")
_RIGA_ATTIVO = re.compile(r"^(\s*attivo\s*=\s*)(true|false)(\s*(#.*)?)$")


def imposta(radice: Path, nome: str, acceso_: bool) -> str:
    """Riscrive solo la riga `attivo` del plugin `nome`, lasciando commenti e resto del file.

    Accetta la forma `[plugin.NOME]` con `attivo = true|false` su una riga. Il testo nuovo si
    ricontrolla con lo schema prima di scriverlo, e la scrittura passa da un file temporaneo e
    `os.replace`: un'interruzione non lascia il file a metà.
    """
    import os
    import tempfile
    f = Path(radice) / FILE
    try:
        testo = f.read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError) as e:
        raise ErroreCaricamento(f"{FILE} non si legge: {e}") from e
    righe = testo.split("\n")
    dentro, trovato = False, False
    for i, r in enumerate(righe):
        fine = "\r" if r.endswith("\r") else ""
        corpo = r[:-1] if fine else r
        m = _RIGA_TABELLA.match(corpo)
        if m:
            dentro = m.group(1) == nome
            trovato = trovato or dentro
            continue
        if corpo.startswith("["):
            dentro = False
        if dentro:
            a = _RIGA_ATTIVO.match(corpo)
            if a:
                righe[i] = f"{a.group(1)}{'true' if acceso_ else 'false'}{a.group(3)}{fine}"
                nuovo = "\n".join(righe)
                difetti = pm.controlla_testo(nuovo, FILE, schema_dato=schema())
                if difetti:
                    raise ErroreCaricamento(f"{FILE} non resterebbe valido: {difetti[0]['messaggio']}")
                fd, tmp = tempfile.mkstemp(dir=f.parent, prefix=".integrazioni-", suffix=".tmp")
                try:
                    with os.fdopen(fd, "wb") as out:
                        out.write(nuovo.encode("utf-8"))
                    os.replace(tmp, f)
                except OSError as e:
                    Path(tmp).unlink(missing_ok=True)
                    raise ErroreCaricamento(f"{FILE} non si scrive: {e}") from e
                return f"{FILE}:{i + 1}: plugin «{nome}» {'acceso' if acceso_ else 'spento'}"
    if trovato:
        raise ErroreCaricamento(f"il plugin «{nome}» è in {FILE} ma senza una riga `attivo = true|false` a sé")
    raise ErroreCaricamento(f"il plugin «{nome}» non è in {FILE} nella forma [plugin.{nome}]")
