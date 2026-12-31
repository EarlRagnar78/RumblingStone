"""dmcore.plugin_manifest — il contratto di `plugin.toml` (R-312, ADR-0193).

Un plugin di `dm.py` è una cartella con un file `plugin.toml`. Questo modulo
lo legge, lo confronta con lo schema `scripts/schemas/plugin.schema.json` e
dice per ogni difetto il file e la riga. Non importa il modulo del plugin e non
scrive niente: stesso albero, stesso risultato.

Il validatore implementa il sottoinsieme di JSON Schema 2020-12 che lo schema
usa (`type`, `required`, `properties`, `additionalProperties`, `enum`,
`pattern`, `items`, `minLength`, `minProperties`, `propertyNames`) perché serve
la riga del difetto, che `jsonschema` e `fastjsonschema` non danno per un file
TOML. Un test confronta l'esito con `jsonschema` quando c'è.
"""
from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = ROOT / "scripts" / "schemas" / "plugin.schema.json"
FILE = "plugin.toml"

_TIPI = {"object": dict, "array": list, "string": str, "boolean": bool,
         "integer": int, "number": (int, float)}


def schema() -> dict[str, Any]:
    return json.loads(SCHEMA.read_text(encoding="utf-8"))


def _tipo_ok(v: Any, nome: str) -> bool:
    if nome in ("integer", "number") and isinstance(v, bool):
        return False
    return isinstance(v, _TIPI[nome])


_PARTE = r"""(?:"[^"]*"|'[^']*'|[A-Za-z0-9_-]+)"""
_CHIAVE = rf"{_PARTE}(?:\s*\.\s*{_PARTE})*"
_INTESTAZIONE = re.compile(rf"^\[(\[)?\s*({_CHIAVE})\s*\]\]?\s*(#.*)?$")
_ASSEGNAZIONE = re.compile(rf"^({_CHIAVE})\s*=")


def _parti(chiave: str) -> tuple[str, ...]:
    return tuple(p.strip("\"'") for p in re.findall(_PARTE, chiave))


def _senza_stringhe(riga: str) -> str:
    """La riga senza stringhe e commento, per contare parentesi e virgolette triple."""
    riga = re.sub(r'"(?:[^"\\]|\\.)*"|\'[^\']*\'', '""', riga)
    return riga.split("#", 1)[0]


def righe_del_toml(testo: str) -> dict[tuple, int]:
    """Il numero di riga (da 1) di ogni tabella e di ogni chiave, per percorso.

    Il percorso porta l'indice (da 0) per gli elementi di `[[tabella]]`. Il
    localizzatore è euristico: salta le stringhe su più righe e le parentesi
    ancora aperte, ma non capisce tutto il TOML; dove sbaglia, il difetto cade
    sulla riga dell'antenato più vicino, mai fuori dal file."""
    righe: dict[tuple, int] = {}
    conta: dict[tuple, int] = {}
    tab: tuple = ()
    profondita = 0
    multi = ""

    def risolvi(parti: tuple[str, ...]) -> tuple:
        out: tuple = ()
        for x in parti:
            out += (x,)
            if out in conta:
                out += (conta[out] - 1,)
        return out

    for n, riga in enumerate(testo.splitlines(), 1):
        if multi:
            if riga.count(multi) % 2:
                multi = ""
            continue
        t = riga.strip()
        if profondita == 0:
            m = _INTESTAZIONE.match(t)
            if m:
                parti = _parti(m.group(2))
                if m.group(1):
                    base = risolvi(parti[:-1]) + (parti[-1],)
                    conta[base] = conta.get(base, 0) + 1
                    tab = base + (conta[base] - 1,)
                else:
                    tab = risolvi(parti)
                righe.setdefault(tab, n)
                continue
            m = _ASSEGNAZIONE.match(t)
            if m:
                kp = _parti(m.group(1))
                for k in range(1, len(kp) + 1):
                    righe.setdefault(tab + kp[:k], n)
        for tripla in ('"""', "'''"):
            if t.count(tripla) % 2:
                multi = tripla
        pulita = _senza_stringhe(t)
        profondita = max(0, profondita + pulita.count("[") + pulita.count("{")
                         - pulita.count("]") - pulita.count("}"))
    return righe


def riga_di(righe: dict[tuple, int], perc: tuple) -> int:
    """La riga del percorso, o del suo antenato più vicino, o 1."""
    p = tuple(perc)
    while p:
        if p in righe:
            return righe[p]
        p = p[:-1]
    return 1


def _valida(v: Any, s: dict, perc: tuple, out: list[tuple[tuple, str]]) -> None:
    t = s.get("type")
    if t and not _tipo_ok(v, t):
        out.append((perc, f"deve essere di tipo {t}, è {type(v).__name__}"))
        return
    if "enum" in s and v not in s["enum"]:
        out.append((perc, f"deve essere uno di {', '.join(map(str, s['enum']))}, è «{v}»"))
    if isinstance(v, str):
        if "minLength" in s and len(v) < s["minLength"]:
            out.append((perc, f"troppo corto: almeno {s['minLength']} caratteri"))
        if "pattern" in s and not re.fullmatch(s["pattern"], v):
            out.append((perc, f"«{v}» non rispetta il formato {s['pattern']}"))
    if isinstance(v, list) and "items" in s:
        for i, x in enumerate(v):
            _valida(x, s["items"], perc + (i,), out)
    if isinstance(v, dict):
        if "minProperties" in s and len(v) < s["minProperties"]:
            out.append((perc, f"deve avere almeno {s['minProperties']} voce"))
        for k in s.get("required", []):
            if k not in v:
                out.append((perc, f"manca la chiave obbligatoria «{k}»"))
        props = s.get("properties", {})
        extra = s.get("additionalProperties", True)
        for k, x in v.items():
            if "propertyNames" in s and not re.fullmatch(s["propertyNames"]["pattern"], k):
                out.append((perc + (k,), f"il nome «{k}» non rispetta il formato "
                                         f"{s['propertyNames']['pattern']}"))
            if k in props:
                _valida(x, props[k], perc + (k,), out)
            elif extra is False:
                out.append((perc + (k,), f"chiave sconosciuta «{k}»"))
            elif isinstance(extra, dict):
                _valida(x, extra, perc + (k,), out)


def controlla_testo(testo: str, nome_file: str = FILE, cartella: Path | None = None,
                    schema_dato: dict | None = None) -> list[dict]:
    """I difetti di un `plugin.toml` come testo: `[{file, riga, percorso, messaggio}]`."""
    def d(riga: int, perc: str, msg: str) -> dict:
        return {"file": nome_file, "riga": riga, "percorso": perc, "messaggio": msg}

    try:
        dati = tomllib.loads(testo)
    except tomllib.TOMLDecodeError as e:
        m = re.search(r"line (\d+)", str(e))
        return [d(int(m.group(1)) if m else 1, "", f"TOML non valido: {e}")]
    righe = righe_del_toml(testo)
    brutti: list[tuple[tuple, str]] = []
    _valida(dati, schema_dato if schema_dato is not None else schema(), (), brutti)
    out = [d(riga_di(righe, p), ".".join(str(x) for x in p), m) for p, m in brutti]
    if isinstance(dati.get("nome"), str) and not dati.get("comandi") and not dati.get("strumenti"):
        out.append(d(1, "comandi", "un plugin ha almeno un comando in [comandi.NOME] o un tool del manifest in «strumenti»"))
    if cartella is not None and isinstance(dati.get("modulo"), str):
        mod = cartella / dati["modulo"]
        if mod.is_symlink():
            out.append(d(riga_di(righe, ("modulo",)), "modulo",
                         f"«{dati['modulo']}» è un collegamento simbolico: il modulo deve stare nella cartella"))
        elif not mod.is_file():
            out.append(d(riga_di(righe, ("modulo",)), "modulo",
                         f"il file «{dati['modulo']}» non c'è nella cartella del plugin"))
    return sorted(out, key=lambda x: (x["riga"], x["percorso"]))


def controlla(cartella: str | Path) -> list[dict]:
    """I difetti del plugin in una cartella; una cartella senza `plugin.toml` è un difetto."""
    c = Path(cartella)
    f = c / FILE
    if not f.is_file():
        return [{"file": str(f), "riga": 1, "percorso": "",
                 "messaggio": f"manca {FILE} nella cartella «{c}»"}]
    try:
        testo = f.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        return [{"file": str(f), "riga": 1, "percorso": "", "messaggio": f"non si legge: {e}"}]
    return controlla_testo(testo, str(f), c)


_riga = riga_di  # nome vecchio, per chi lo importava
