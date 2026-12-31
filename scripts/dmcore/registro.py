"""R-311: il registro unico dei comandi di `dm.py` (ADR-0193).

Una voce per ogni sottocomando di `dm.py` e per ogni tool del manifest: nome,
schema di ingresso, schema di uscita, se scrive, a quale plugin appartiene. È il
posto da cui nasceranno le tre interfacce (riga di comando, MCP, REST: R-315) e
a cui un plugin aggiungerà le sue voci (R-312). Qui non si esegue niente: si
descrive. L'esecuzione resta di `dmcore.esecutore` (R-235).

Il registro parte dal manifest e dal parser di `dm.py`: non ripete a mano quello
che già dicono, lo legge. `verifica()` dice se i due coincidono ancora.

Il campo `scrive` dei sottocomandi di `dm.py` viene da `dmcore.permessi` (R-314):
dichiarato per ognuno, applicato da `dm.py --sola-lettura` e provato dal test di
contratto sui comandi che dichiarano di non scrivere.
"""
from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Iterable

from . import esecutore as e
from . import permessi

VERSIONE_REGISTRO = 1
PLUGIN_NUCLEO = "nucleo"
TIPI = ("tool", "comando")

# I campi della busta di R-235 (`esecutore.esegui`, versione 1). `verifica()` li
# confronta con una busta vera, così uno schema che si sfasa dal codice cade qui.
SCHEMA_USCITA_BUSTA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "versione": {"type": "integer"}, "tool": {"type": "string"},
        "ok": {"type": "boolean"}, "codice": {"type": ["integer", "null"]},
        "stdout": {"type": "string"}, "stderr": {"type": "string"},
        "durata_s": {"type": "number"}, "troncato": {"type": "boolean"},
        "senso_codice": {"type": ["string", "null"]},
        "errore": {"type": ["string", "null"],
                   "enum": [None, "timeout", "eseguibile_mancante", "rifiuto"]},
        "messaggio": {"type": ["string", "null"]},
        "timeout_s": {"type": "integer"},
    },
    "required": ["versione", "tool", "ok", "codice", "stdout", "stderr", "durata_s",
                 "troncato", "senso_codice", "errore", "messaggio"],
}


def e_del_manifest(v: dict, id_del_manifest: Iterable[str]) -> bool:
    """La voce nasce da un tool del manifest (anche se ne è proprietario un plugin, R-317), non da un comando di plugin."""
    return v["plugin"] == PLUGIN_NUCLEO or v["chiave"] in set(id_del_manifest)


class VoceNonValida(ValueError):
    """La voce non entra nel registro: il messaggio dice quale e perché."""


class Registro:
    """L'elenco delle voci. Una chiave, una voce: due nomi uguali non si accettano."""

    def __init__(self) -> None:
        self._voci: dict[str, dict] = {}

    def aggiungi(self, voce: dict) -> dict:
        _controlla_voce(voce)
        chiave = voce["chiave"]
        if chiave in self._voci:
            raise VoceNonValida(f"«{chiave}» è già nel registro (plugin «{self._voci[chiave]['plugin']}»): "
                                f"una chiave ha una voce sola")
        self._voci[chiave] = voce
        return voce

    def voci(self) -> list[dict]:
        return [self._voci[k] for k in sorted(self._voci)]

    def get(self, chiave: str) -> dict | None:
        return self._voci.get(chiave)

    def __len__(self) -> int:
        return len(self._voci)

    def __contains__(self, chiave: str) -> bool:
        return chiave in self._voci


def _controlla_voce(voce: dict) -> None:
    chiave = voce.get("chiave")
    if not isinstance(chiave, str) or not chiave.strip():
        raise VoceNonValida("voce senza «chiave»")
    for campo in ("tipo", "plugin", "schema_ingresso", "schema_uscita", "scrive"):
        if campo not in voce:
            raise VoceNonValida(f"«{chiave}»: manca il campo «{campo}»")
    if voce["tipo"] not in TIPI:
        raise VoceNonValida(f"«{chiave}»: tipo «{voce['tipo']}» non previsto ({', '.join(TIPI)})")
    if not isinstance(voce["plugin"], str) or not voce["plugin"]:
        raise VoceNonValida(f"«{chiave}»: «plugin» deve essere un nome")
    for campo in ("schema_ingresso", "schema_uscita"):
        s = voce[campo]
        if not isinstance(s, dict) or s.get("type") != "object" or not isinstance(s.get("properties"), dict):
            raise VoceNonValida(f"«{chiave}»: «{campo}» deve essere uno schema JSON di tipo object "
                                f"con «properties»")
    if voce["scrive"] not in (True, False, None):
        raise VoceNonValida(f"«{chiave}»: «scrive» è vero, falso o None (non dichiarato)")


# --------------------------------------------------------------------------
# Dal manifest
# --------------------------------------------------------------------------
def tool_del_manifest() -> list[dict]:
    """Tutti i tool del manifest, anche quelli che MCP non espone."""
    return json.loads(e.MANIFEST.read_text(encoding="utf-8"))["tools"]


def voce_di_tool(t: dict, plugin: str = PLUGIN_NUCLEO) -> dict:
    d = e.descrittore(t["id"], t)
    return {
        "chiave": t["id"], "tipo": "tool", "plugin": plugin,
        "riassunto": t["summary"],
        "schema_ingresso": d["inputSchema"], "schema_uscita": SCHEMA_USCITA_BUSTA,
        "scrive": e._scrive(t), "esponibile_mcp": e.mcp_eseguibile(t),
        # quello che MCP e REST mostrano di un tool: le interfacce lo leggono da qui (R-315)
        "nome_mcp": e.mcp_nome(t["id"]),
        "descrizione": d["description"], "annotazioni": d["annotations"],
    }


# --------------------------------------------------------------------------
# Dal parser di dm.py
# --------------------------------------------------------------------------
def _sottoparser(ap: argparse.ArgumentParser) -> tuple[dict[str, argparse.ArgumentParser], dict[str, str]]:
    azione = next(a for a in ap._actions if isinstance(a, argparse._SubParsersAction))
    aiuti = {a.dest: (a.help or "") for a in azione._choices_actions}
    return dict(azione.choices), aiuti


def _proprieta(a: argparse.Action) -> dict[str, Any]:
    if isinstance(a, (argparse._StoreTrueAction, argparse._StoreFalseAction)):
        s: dict[str, Any] = {"type": "boolean"}
    elif isinstance(a, argparse._CountAction):
        s = {"type": "integer"}
    elif isinstance(a, argparse._StoreConstAction):
        s = {"type": "boolean"}
    elif a.type is int:
        s = {"type": "integer"}
    elif a.type is float:
        s = {"type": "number"}
    else:
        s = {"type": "string"}
    if a.choices:
        s["enum"] = list(a.choices)
    if (a.nargs in ("*", "+", argparse.REMAINDER) or isinstance(a.nargs, int) and a.nargs > 1
            or isinstance(a, argparse._AppendAction)):
        s = {"type": "array", "items": s}
    if a.option_strings:
        s["x-flag"] = list(a.option_strings)
    if a.help:
        s["description"] = a.help
    return s


def schema_di_sottoparser(p: argparse.ArgumentParser) -> dict[str, Any]:
    """Lo schema di ingresso di un sottocomando, letto dal suo parser.

    Un sottocomando con `add_help=False` lascia `--help` e i flag che non conosce
    allo script sottostante: oltre alle opzioni sue accetta altri argomenti, e lo
    dice `x-inoltra`.
    """
    props: dict[str, Any] = {}
    obblig: list[str] = []
    for a in p._actions:
        if isinstance(a, argparse._HelpAction):
            continue
        props[a.dest] = _proprieta(a)
        if a.required or (not a.option_strings and a.nargs not in ("?", "*")):
            obblig.append(a.dest)
    schema: dict[str, Any] = {"type": "object", "properties": props, "required": obblig,
                              "additionalProperties": False}
    if not p.add_help:
        schema["additionalProperties"] = True
        schema["x-inoltra"] = True
    return schema


def voci_di_comandi(ap: argparse.ArgumentParser, plugin: str = PLUGIN_NUCLEO) -> list[dict]:
    parser, aiuti = _sottoparser(ap)
    return [{
        "chiave": f"dm {nome}", "tipo": "comando", "plugin": plugin,
        "riassunto": aiuti.get(nome) or f"sottocomando «{nome}» di dm.py",
        "schema_ingresso": schema_di_sottoparser(p), "schema_uscita": SCHEMA_USCITA_BUSTA,
        "scrive": permessi.scrive_di(nome),
    } for nome, p in sorted(parser.items())]


# --------------------------------------------------------------------------
# Il registro del nucleo e il suo controllo
# --------------------------------------------------------------------------
def appartenenza_dei_tool() -> dict[str, tuple[str, bool]]:
    """`{tool: (plugin, acceso)}` letta da `integrazioni.toml` e dai `plugin.toml` (R-317)."""
    from . import integrazioni
    return integrazioni.appartenenza()


def costruisci(ap: argparse.ArgumentParser, tools: Iterable[dict] | None = None,
               voci_plugin: Iterable[dict] | None = None,
               appartenenza: dict[str, tuple[str, bool]] | None = None) -> Registro:
    """Il registro: tool del manifest, comandi di dm.py e, se date, le voci dei plugin accesi (R-236).

    Un tool che un plugin dichiara in `strumenti` ha quel plugin come proprietario; se il plugin
    è spento il tool non c'è (R-317). Con `tools` dato a mano non si applica nessuna appartenenza,
    a meno che non la si passi.
    """
    r = Registro()
    if appartenenza is None:
        appartenenza = appartenenza_dei_tool() if tools is None else {}
    for t in (tool_del_manifest() if tools is None else tools):
        plugin, on = appartenenza.get(t["id"], (PLUGIN_NUCLEO, True))
        if on:
            r.aggiungi(voce_di_tool(t, plugin))
    for v in voci_di_comandi(ap):
        r.aggiungi(v)
    for v in (voci_plugin or ()):
        r.aggiungi(v)
    return r


def verifica(r: Registro, ap: argparse.ArgumentParser,
             tools: Iterable[dict] | None = None) -> dict[str, list[str]]:
    """Il registro coincide col manifest e col parser? Restituisce `errori` e `avvisi`."""
    tools_del_repo = tools is None
    tools = list(tool_del_manifest() if tools is None else tools)
    errori: list[str] = []
    avvisi: list[str] = []
    attesi = {t["id"]: t for t in tools}
    comandi, _ = _sottoparser(ap)
    spenti = {t for t, (_, on) in (appartenenza_dei_tool() if tools_del_repo else {}).items() if not on}
    attese_chiavi = (set(attesi) - spenti) | {f"dm {n}" for n in comandi}
    # le voci dei plugin accesi non sono nel manifest né nel parser: le controlla il plugin (R-313);
    # i tool del manifest che un plugin ha in «strumenti» ci sono lo stesso, con il suo nome (R-317)
    presenti = {v["chiave"] for v in r.voci() if e_del_manifest(v, attesi)}
    for k in sorted(attese_chiavi - presenti):
        errori.append(f"manca nel registro: «{k}»")
    for k in sorted(presenti - attese_chiavi):
        errori.append(f"nel registro ma non nel manifest né in dm.py: «{k}»")
    for k, t in attesi.items():
        v = r.get(k)
        if v is None:
            continue
        d = e.descrittore(t["id"], t)
        if v["schema_ingresso"] != d["inputSchema"]:
            errori.append(f"«{k}»: lo schema di ingresso non coincide col manifest")
        if v["scrive"] is not e._scrive(t):
            errori.append(f"«{k}»: «scrive» è {v['scrive']}, il manifest dice {e._scrive(t)}")
    # lo schema di uscita deve descrivere la busta vera
    busta = e.esegui({"id": "_verifica_registro"}, [sys.executable, "-c", "pass"])
    obbligatori = set(SCHEMA_USCITA_BUSTA["required"])
    if not obbligatori <= set(busta):
        errori.append("lo schema di uscita chiede campi che la busta non ha: "
                      + ", ".join(sorted(obbligatori - set(busta))))
    if set(busta) - set(SCHEMA_USCITA_BUSTA["properties"]):
        errori.append("la busta ha campi che lo schema di uscita non descrive: "
                      + ", ".join(sorted(set(busta) - set(SCHEMA_USCITA_BUSTA["properties"]))))
    senza = sorted(v["chiave"] for v in r.voci() if v["tipo"] == "comando" and v["scrive"] is None)
    if senza:
        errori.append(f"{len(senza)} comandi di dm.py senza «scrive» dichiarato (dmcore/permessi.py): "
                      + ", ".join(k.removeprefix("dm ") for k in senza))
    esistenti = {v["chiave"].removeprefix("dm ") for v in r.voci() if v["tipo"] == "comando"}
    for nome in sorted(set(permessi.SCRIVE_COMANDI) - esistenti):
        errori.append(f"dmcore/permessi.py dichiara «{nome}», che non è un sottocomando di dm.py")
    return {"errori": errori, "avvisi": avvisi}


def come_dati(r: Registro) -> dict[str, Any]:
    return {"versione": VERSIONE_REGISTRO, "voci": r.voci()}
