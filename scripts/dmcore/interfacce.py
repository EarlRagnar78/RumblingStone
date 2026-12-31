"""dmcore.interfacce — MCP, REST e riga di comando nascono dal registro (R-315, ADR-0193).

Nessun tool e nessuna rotta si scrive a mano: una voce del registro (R-311) basta
perché compaia nel catalogo MCP e nel contratto OpenAPI. La riga di comando di
`dm.py` è già generata dal parser, e il registro la legge: `controlla()` dice se
i tre elenchi coincidono ancora.

    catalogo_mcp(registro)     la lista `tools/list` del server MCP
    openapi(registro)          il contratto OpenAPI 3.1 della futura API REST (R-237)
    controlla(registro, ap)    registro, catalogo MCP vivo, `openapi.json` e parser coincidono?

Il server REST non c'è ancora: R-237 lo scriverà leggendo `openapi()`, non il
manifest. Qui si genera e si verifica solo il contratto.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from . import esecutore as e
from . import registro as reg

ROOT = Path(__file__).resolve().parents[2]
OPENAPI_FILE = ROOT / "docs" / "tools" / "openapi.json"


def nome_mcp(voce: dict) -> str:
    return voce.get("nome_mcp") or e.mcp_nome(voce["chiave"])


def _descrizione(voce: dict) -> str:
    if voce.get("descrizione"):
        return voce["descrizione"]
    d = voce.get("riassunto") or voce["chiave"]
    if voce["scrive"]:
        d += "  ⚠️ Scrive contenuto del repo: parte solo se il server è stato avviato con --allow-write."
    return d


def _annotazioni(voce: dict) -> dict[str, Any]:
    if voce.get("annotazioni"):
        return voce["annotazioni"]
    return {"title": voce["chiave"], "readOnlyHint": not voce["scrive"], "destructiveHint": False,
            "idempotentHint": False, "openWorldHint": False}


def esposte(r: reg.Registro) -> list[dict]:
    """Le voci che MCP e REST mostrano: quelle esponibili, in ordine di nome."""
    return sorted((v for v in r.voci() if v.get("esponibile_mcp")), key=nome_mcp)


def catalogo_mcp(r: reg.Registro) -> list[dict]:
    """La lista `tools/list`: un descrittore per voce esponibile."""
    return [{"name": nome_mcp(v), "description": _descrizione(v),
             "inputSchema": v["schema_ingresso"], "annotations": _annotazioni(v)}
            for v in esposte(r)]


def registro_di_catalogo(catalogo: dict[str, dict]) -> reg.Registro:
    """Il registro dei soli tool di un catalogo (come lo tiene il server MCP)."""
    r = reg.Registro()
    for chiave, t in sorted(catalogo.items()):
        # il nome che `tools/call` cerca è la chiave del catalogo: l'elenco mostra lo stesso
        r.aggiungi({**reg.voce_di_tool(t), "nome_mcp": chiave})
    return r


def motori(r: reg.Registro) -> list[str]:
    """I motori di regole (R-239): l'`enum` del parametro `motore` dei tool che lo vincolano.

    Il manifest è l'unica fonte. Un `motore` senza `enum` (gpu_orchestra) è un'altra cosa."""
    trovate = {tuple(s["enum"]) for v in esposte(r)
               if "enum" in (s := v["schema_ingresso"].get("properties", {}).get("motore", {}))}
    if len(trovate) > 1:
        raise reg.VoceNonValida(f"il parametro «motore» ha elenchi diversi fra i tool: {sorted(trovate)}")
    return list(trovate.pop()) if trovate else []


def _risposta(descrizione: str) -> dict[str, Any]:
    return {"description": descrizione, "content": {"application/json": {"schema": {
        "type": "object", "properties": {"errore": {"type": "string"}}, "required": ["errore"]}}}}


#: Risposte comuni dell'API (R-237), dichiarate una volta in `components.responses`.
RISPOSTE_COMUNI: dict[str, dict[str, Any]] = {
    "NonAutorizzato": _risposta("Manca il token, o non è valido (Authorization: Bearer)."),
    "Vietato": _risposta("Il tool scrive e il server è in sola lettura (S-5), o l'Host non è ammesso."),
    "NonTrovato": _risposta("Rotta o tool sconosciuto."),
    "NonElaborabile": _risposta("Gli argomenti non rispettano lo schema del tool (S-3, S-4)."),
    "Accettato": {
        "description": "Con `Prefer: respond-async` (RFC 7240): il lavoro è avviato; `Location` dice dove "
                       "interrogarlo (`/v1/lavori/{id}`).",
        "headers": {"Location": {"schema": {"type": "string"}}},
        "content": {"application/json": {"schema": {"type": "object", "properties": {
            "id": {"type": "string"}, "tool": {"type": "string"}, "stato": {"type": "string"}}}}}},
}

PARAMETRI_COMUNI: dict[str, dict[str, Any]] = {
    "Prefer": {"name": "Prefer", "in": "header", "required": False,
               "schema": {"type": "string", "enum": ["respond-async"]},
               "description": "`respond-async` (RFC 7240): risponde 202 e si interroga il lavoro."},
}


def _rif(nome: str) -> dict[str, str]:
    return {"$ref": f"#/components/responses/{nome}"}


#: Le rotte fisse dell'API oltre a una per tool: metodo → operazione, per percorso (R-237).
PERCORSI_FISSI: dict[str, dict[str, Any]] = {
    "/v1/salute": {"get": {
        "operationId": "salute", "summary": "Stato del server: versione, sola lettura, numero dei tool.",
        "tags": ["api"], "responses": {"200": {"description": "Il server risponde.", "content": {
            "application/json": {"schema": {"type": "object", "properties": {
                "versione": {"type": "integer"}, "sola_lettura": {"type": "boolean"},
                "tool": {"type": "integer"}}, "required": ["versione", "sola_lettura", "tool"]}}}},
            "401": _rif("NonAutorizzato"), "403": _rif("Vietato")}}},
    "/v1/tool": {"get": {
        "operationId": "elenco_tool", "summary": "I tool esposti, con lo schema d'ingresso di ciascuno.",
        "tags": ["api"], "responses": {"200": {"description": "L'elenco (stesso formato di `tools/list` di MCP).",
                                                "content": {"application/json": {"schema": {"type": "object"}}}},
                                       "401": _rif("NonAutorizzato"), "403": _rif("Vietato")}}},
    "/v1/motori": {"get": {
        "operationId": "motori", "summary": "I sistemi attivi di sistemi.toml e i motori di regole.",
        "tags": ["api"], "responses": {"200": {"description": "`motori` è l'elenco di `motore` nei tool che lo vincolano con "
                                                              "un `enum`, e lì ogni altro valore è rifiutato (422). Un `motore` "
                                                              "senza `enum` (gpu_orchestra) è un altro parametro.",
            "content": {"application/json": {"schema": {"type": "object", "properties": {
                "versione": {"type": "integer"},
                "sistemi_attivi": {"type": "array", "items": {"type": "string"}},
                "motori": {"type": "array", "items": {"$ref": "#/components/schemas/Motore"}}},
                "required": ["versione", "sistemi_attivi", "motori"]}}}},
            "401": _rif("NonAutorizzato"), "403": _rif("Vietato")}}},
    "/v1/lavori/{id}": {"get": {
        "operationId": "lavoro", "summary": "Lo stato di un lavoro avviato con `Prefer: respond-async`.",
        "tags": ["api"],
        "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "string"}}],
        "responses": {"200": {"description": "`stato` è `in_corso` o `finito`; la busta c'è solo a lavoro finito.",
                              "content": {"application/json": {"schema": {"type": "object", "properties": {
                                  "id": {"type": "string"}, "tool": {"type": "string"},
                                  "stato": {"type": "string", "enum": ["in_corso", "finito"]},
                                  "busta": {"type": ["object", "null"]}},
                                  "required": ["id", "tool", "stato", "busta"]}}}},
                      "401": _rif("NonAutorizzato"), "403": _rif("Vietato"), "404": _rif("NonTrovato")}}},
}


def openapi(r: reg.Registro) -> dict[str, Any]:
    """Il contratto OpenAPI 3.1 dell'API REST: una rotta POST per voce esponibile."""
    paths: dict[str, Any] = {}
    for v in esposte(r):
        n = nome_mcp(v)
        if f"/v1/tool/{n}" in paths:
            raise reg.VoceNonValida(f"due voci con lo stesso nome MCP «{n}»: «{v['chiave']}» e un'altra")
        risposte: dict[str, Any] = {
            "200": {"description": "La busta dell'esecutore (versione 1): l'esito è nei campi `ok`, `codice` ed `errore`.",
                    "content": {"application/json": {"schema": v["schema_uscita"]}}},
            "202": _rif("Accettato"),
            "401": _rif("NonAutorizzato"), "403": _rif("Vietato"),
            "404": _rif("NonTrovato"), "422": _rif("NonElaborabile")}
        paths[f"/v1/tool/{n}"] = {"post": {
            "operationId": n, "summary": v.get("riassunto") or v["chiave"], "tags": [v["plugin"]],
            "x-scrive": v["scrive"],
            "parameters": [{"$ref": "#/components/parameters/Prefer"}],
            "requestBody": {"required": True,
                            "content": {"application/json": {"schema": v["schema_ingresso"]}}},
            "responses": risposte}}
    return {"openapi": "3.1.0",
            "info": {"title": "dm.py: API locale del motore del DM",
                     "version": str(reg.VERSIONE_REGISTRO),
                     "description": "Generata dal registro dei comandi (R-315): non si scrive a mano. "
                                    "Il server che la serve è `scripts/api_rotte.py` (R-237), solo su 127.0.0.1 e con token."},
            "security": [{"bearer": []}],
            "components": {"securitySchemes": {"bearer": {"type": "http", "scheme": "bearer"}},
                           # senza tool che lo vincolino non c'è `enum`: un elenco vuoto non è uno schema
                           "schemas": {"Motore": {"type": "string", **({"enum": m} if (m := motori(r)) else {})}},
                           "responses": RISPOSTE_COMUNI,
                           "parameters": PARAMETRI_COMUNI},
            "paths": dict(sorted({**PERCORSI_FISSI, **paths}.items()))}


def openapi_testo(r: reg.Registro) -> str:
    return json.dumps(openapi(r), ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def _nome(f: Path) -> str:
    try:
        return str(f.relative_to(ROOT))
    except ValueError:
        return str(f)


def controlla(r: reg.Registro, ap: argparse.ArgumentParser, file_openapi: Path = OPENAPI_FILE) -> list[str]:
    """I disallineamenti fra registro, MCP, REST e riga di comando: vuoto se coincidono."""
    errori: list[str] = []
    # MCP: il catalogo generato = quello che il server costruisce dal manifest, voce per voce
    # solo le voci del nucleo: quelle dei plugin non sono nel manifest (R-236)
    nucleo = reg.Registro()
    ids = {t["id"] for t in reg.tool_del_manifest()}
    for v in r.voci():
        if reg.e_del_manifest(v, ids):
            nucleo.aggiungi(v)
    vivo = [e.descrittore(n, t) for n, t in sorted(e.carica().items())]
    gen = catalogo_mcp(nucleo)
    nomi = [nome_mcp(v) for v in esposte(r)]
    for dup in sorted({n for n in nomi if nomi.count(n) > 1}):
        errori.append(f"due voci esponibili con lo stesso nome MCP «{dup}»")
    if gen != vivo:
        nomi_g, nomi_v = {d["name"] for d in gen}, {d["name"] for d in vivo}
        errori.append("il catalogo MCP generato dal registro non coincide con quello del manifest: "
                      f"{len(gen)} contro {len(vivo)} tool"
                      + (f"; solo nel registro: {sorted(nomi_g - nomi_v)[:5]}" if nomi_g - nomi_v else "")
                      + (f"; solo nel manifest: {sorted(nomi_v - nomi_g)[:5]}" if nomi_v - nomi_g else "")
                      + ("" if nomi_g != nomi_v else "; stessi nomi, descrittori diversi"))
    # REST: openapi.json deve essere quello che il registro genera, e coprire le stesse voci di MCP
    try:
        atteso = openapi_testo(r)
        if not file_openapi.is_file():
            errori.append(f"manca {_nome(file_openapi)}: `dm.py registro --emit-openapi` lo scrive")
        elif file_openapi.read_text(encoding="utf-8") != atteso:
            errori.append(f"{_nome(file_openapi)} non coincide col registro: "
                          "`dm.py registro --emit-openapi` lo rigenera")
        rotte = {p.rsplit("/", 1)[1] for p in openapi(r)["paths"] if p.startswith("/v1/tool/")}
        if rotte != set(nomi):
            errori.append("le rotte REST e i tool MCP non sono le stesse voci")
    except reg.VoceNonValida:
        pass  # già detto sopra: il duplicato
    # CLI: ogni sottocomando del parser ha la sua voce e viceversa
    parser, _ = reg._sottoparser(ap)
    voci_cli = {v["chiave"].removeprefix("dm ") for v in r.voci() if v["tipo"] == "comando"}
    if voci_cli != set(parser):
        errori.append("i sottocomandi di dm.py e le voci «comando» del registro non coincidono: "
                      f"{sorted(voci_cli ^ set(parser))}")
    return errori
