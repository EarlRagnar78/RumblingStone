"""Dallo schema d'ingresso di un tool a un modulo HTML, e dal modulo inviato agli argomenti (R-238).

Funzioni pure: nessuna rete, nessun file. Lo schema è quello del contratto (`inputSchema` di
`GET /v1/tool`); la validazione vera resta all'API (S-3), qui si converte soltanto il testo del
modulo nel tipo che lo schema dichiara, così un numero arriva come numero.
"""
from __future__ import annotations

import html
import json
from typing import Any


class ModuloNonValido(ValueError):
    """Un campo del modulo non si lascia convertire nel tipo dello schema."""


def _tipo(s: dict) -> str:
    if "oneOf" in s and "type" not in s:  # un parametro ripetibile: il primo ramo è il valore singolo
        s = {**s["oneOf"][0], "description": s.get("description", "")}
    t = s.get("type")
    if isinstance(t, list):
        t = next((x for x in t if x != "null"), "string")
    if "enum" in s:
        return "enum"
    return t or "string"


def _ripetibile(s: dict) -> bool:
    """Lo schema di un parametro ripetibile: `oneOf` fra il valore singolo e la lista."""
    return any(r.get("type") == "array" for r in s.get("oneOf", []))


def _attr(nome: str, **kw: str) -> str:
    return " ".join([f'name="{html.escape(nome, quote=True)}"'] +
                    [f'{k}="{html.escape(v, quote=True)}"' for k, v in kw.items() if v != ""])


def campo(nome: str, s: dict, richiesto: bool, scelto: str = "") -> str:
    """Il controllo HTML di un parametro, con etichetta e descrizione."""
    molti = _ripetibile(s)
    if "oneOf" in s and "type" not in s:
        s = {**s["oneOf"][0], "description": s.get("description", "")}
    t = _tipo(s)
    req = "required" if richiesto else ""
    desc = html.escape(str(s.get("description", "")))
    if t == "boolean":
        ctrl = f'<input type="checkbox" {_attr(nome, value="1")}>'
    elif t == "enum":
        ops = "".join(f'<option value="{html.escape(str(v), quote=True)}"{" selected" if str(v) == scelto else ""}>'
                      f'{html.escape(str(v))}</option>' for v in s["enum"])
        vuota = "" if richiesto or molti else '<option value="">(nessuno)</option>'
        ctrl = f'<select {_attr(nome)}{" multiple" if molti else ""} {req}>{vuota}{ops}</select>'
    elif t == "array" or molti:
        ctrl = f'<textarea rows="3" {_attr(nome, placeholder="uno per riga")} {req}></textarea>'
    elif t in ("integer", "number"):
        passo = "1" if t == "integer" else "any"
        ctrl = f'<input type="number" step="{passo}" {_attr(nome)} {req}>'
    elif t == "object":
        ctrl = f'<textarea rows="4" {_attr(nome, placeholder="JSON")} {req}></textarea>'
    elif t == "json":
        ctrl = f'<textarea rows="4" {_attr(nome, placeholder="JSON")} {req}></textarea>'
    elif s.get("format") == "textarea":
        ctrl = f'<textarea rows="4" {_attr(nome)} {req}></textarea>'
    else:
        ctrl = f'<input type="text" {_attr(nome)} {req}>'
    segno = " *" if richiesto else ""
    etichetta = html.escape(str(s.get("title") or nome))
    return (f'<label><span class="nome">{etichetta}{segno}</span> {ctrl}'
            f'<small>{desc}</small></label>')


def modulo(schema: dict, azione: str, predefiniti: dict[str, str] | None = None) -> str:
    """Il `<form>` completo di un tool: un controllo per ogni proprietà dello schema."""
    props = schema.get("properties", {})
    req = set(schema.get("required", []))
    scelti = predefiniti or {}  # vale solo su un `enum` che contiene il valore
    righe = [campo(n, s if isinstance(s, dict) else {}, n in req, scelti.get(n, "")) for n, s in props.items()]
    corpo = "\n".join(righe) or "<p>Questo tool non ha parametri.</p>"
    return (f'<form method="post" action="{html.escape(azione, quote=True)}" '
            f'hx-post="{html.escape(azione, quote=True)}" hx-target="#esito" hx-swap="innerHTML" '
            f'hx-disabled-elt="find button">\n'
            f'{corpo}\n<button type="submit">Esegui</button>\n</form>')


def _converti(nome: str, grezzo: str, s: dict) -> Any:
    if _ripetibile(s):  # una riga (o una scelta) per valore, ognuno del tipo del ramo singolo
        return [_converti(nome, r.strip(), s["oneOf"][0]) for r in grezzo.splitlines() if r.strip()]
    if "oneOf" in s and "type" not in s:
        s = {**s["oneOf"][0]}
    t = _tipo(s)
    try:
        if t == "integer":
            return int(grezzo)
        if t == "number":
            return float(grezzo)
        if t == "array":
            return [r.strip() for r in grezzo.splitlines() if r.strip()]
        if t == "json":
            return json.loads(grezzo)
        if t == "object":
            v = json.loads(grezzo)
            if not isinstance(v, dict):
                raise ValueError("serve un oggetto JSON")
            return v
    except ValueError as exc:
        raise ModuloNonValido(f"{nome}: {exc}") from None
    return grezzo


def argomenti(schema: dict, inviato: dict[str, str]) -> dict[str, Any]:
    """Gli argomenti del tool dal modulo inviato. Un campo vuoto non facoltativo non si invia."""
    out: dict[str, Any] = {}
    for nome, s in schema.get("properties", {}).items():
        s = s if isinstance(s, dict) else {}
        if _tipo(s) == "boolean":
            if inviato.get(nome):
                out[nome] = True
            continue
        grezzo = inviato.get(nome, "")
        if grezzo.strip() == "":
            continue
        out[nome] = _converti(nome, grezzo, s)
    return out
