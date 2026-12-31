"""Le pagine HTML dell'interfaccia locale (R-238). Ogni testo che viene dall'API passa da `esc`."""
from __future__ import annotations

import html
import json

from . import moduli

# htmx 2 per difetto non sostituisce il riquadro su 4xx/5xx: senza `responseHandling` un errore resta muto.
CONFIG = ('{"includeIndicatorStyles":false,"allowEval":false,"allowScriptTags":false,"responseHandling":['
          '{"code":"204","swap":false},{"code":"[23]..","swap":true},{"code":"[45]..","swap":true,"error":true}]}')


def esc(x: object) -> str:
    return html.escape(str(x), quote=True)


def pagina(titolo: str, corpo: str, sola_lettura: bool = True) -> str:
    stato = "sola lettura" if sola_lettura else "scrive canone: il DM ha l'occhio sopra"
    return (f'<!doctype html><html lang="it"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="htmx-config" content=\'{CONFIG}\'><title>{esc(titolo)} · RumblingStone</title>'
            f'<link rel="stylesheet" href="/static/locale.css"><script src="/static/htmx.min.js" defer>'
            f'</script></head><body><header><a href="/">Tool</a><small>{esc(stato)}</small></header>'
            f'<main><h1>{esc(titolo)}</h1>{corpo}</main></body></html>')


def elenco(tool: list[dict], filtro: str = "") -> str:
    f = filtro.strip().lower()
    giusti = [t for t in tool if not f or f in t["name"].lower() or f in t.get("description", "").lower()]
    voci = "".join(f'<li><a href="/tool/{esc(t["name"])}"><code>{esc(t["name"])}</code></a> '
                   f'<small>{esc(t.get("description", "").split(chr(10))[0][:160])}</small></li>'
                   for t in sorted(giusti, key=lambda t: t["name"]))
    cerca = (f'<form method="get" action="/"><input type="text" name="q" value="{esc(filtro)}" '
             f'placeholder="cerca un tool">  <button>Cerca</button></form>')
    return f'{cerca}<p>{len(giusti)} di {len(tool)} tool.</p><ul>{voci}</ul>'


def selettore(motori: list[str], sistemi_attivi: list[str], scelto: str) -> str:
    """Il selettore del motore di regole (R-239): preseleziona il campo nei tool che lo accettano."""
    if not motori:
        return ""
    schema = {"type": "string", "enum": motori, "title": "Motore di regole",
              "description": f"Sistemi attivi: {', '.join(sistemi_attivi)}. (nessuno): decide il file."}
    return (f'<form method="post" action="/motore">{moduli.campo("motore", schema, False, scelto)} '
            f'<button type="submit">Usa questo motore</button></form>')


def scheda_tool(t: dict, predefiniti: dict[str, str] | None = None) -> str:
    return (f'<p>{esc(t.get("description", ""))}</p>'
            f'{moduli.modulo(t.get("inputSchema", {}), "/tool/" + t["name"], predefiniti)}'
            f'<div id="esito" aria-live="polite"></div>')


def esito(busta: dict) -> str:
    """La busta dell'esecutore: stato, tempi, uscita e messaggi di errore."""
    ok = busta.get("ok")
    sigla = (f'<p class="ok">ok</p>' if ok else
             f'<p class="errore">non riuscito: {esc(busta.get("errore") or busta.get("senso_codice") or busta.get("codice"))}'
             f'{" · " + esc(busta["messaggio"]) if busta.get("messaggio") else ""}</p>')
    tempo = f'<small>{esc(busta.get("durata_s", ""))} s · codice {esc(busta.get("codice"))}</small>'
    out = busta.get("stdout", "")
    try:
        out = json.dumps(json.loads(out), ensure_ascii=False, indent=2)
    except ValueError:
        pass
    err = busta.get("stderr", "")
    return (f'{sigla}{tempo}<pre>{esc(out)}</pre>'
            + (f'<details><summary>stderr</summary><pre>{esc(err)}</pre></details>' if err else ""))


def errore(messaggio: str) -> str:
    return f'<p class="errore">{esc(messaggio)}</p>'
