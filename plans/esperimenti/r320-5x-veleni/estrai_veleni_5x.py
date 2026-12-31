#!/usr/bin/env python3
"""estrai_veleni_5x.py: i veleni dell'SRD 5.2.1 di D&D 5e come nomi e numeri (R-320, lotto 2).

Fonte: API dnd5eapi.co/api/2024/poisons (SRD 5.2.1, CC-BY-4.0; la frase di attribuzione sta in LICENSES.md).
ADR-0126: solo nome, via, prezzo, CD, tiro salvezza e danni come dadi; nessuna descrizione.
`--scrivi` scrive `sistemi/dnd5e/dati/veleni_malattie.toml`, `--check` confronta.
Con RS_5X_CACHE=cartella i dati si leggono da lì (poisons.json e poisons-<indice>.json);
senza, dalla rete (14 richieste). L'SRD 5.1 (API 2014) non ha veleni: la capacità è 5.2.1.
Malattie: l'SRD 5.2.1 non le dà come voci, quindi qui non ce ne sono.
"""
from __future__ import annotations
import json, os, re, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = "https://www.dnd5eapi.co"
UA = {"User-Agent": "Mozilla/5.0"}
SAVE = {"strength", "dexterity", "constitution", "intelligence", "wisdom", "charisma"}


def leggi(nome: str, percorso: str) -> dict:
    d = os.environ.get("RS_5X_CACHE")
    if d:  # con la cache dichiarata non si va in rete di nascosto
        f = Path(d) / nome
        if not f.exists():
            raise SystemExit(f"RS_5X_CACHE={d}: manca {nome}")
        return json.loads(f.read_text(encoding="utf-8"))
    try:
        req = urllib.request.Request(BASE + percorso, headers=UA)
        return json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
    except OSError as e:
        raise SystemExit(f"dnd5eapi.co {percorso}: {e}")


def veleno(j: dict) -> dict:
    """Un record: nome, via, prezzo e, dove il testo li ha, CD, tiro salvezza, danni come dadi e durata."""
    for k in ("name", "type", "cost", "description"):
        if k not in j:
            raise SystemExit(f"veleno 5e: campo «{k}» assente in {j.get('index', j)!r}: l'API ha cambiato forma")
    if not isinstance(j["cost"], int):
        raise SystemExit(f"veleno 5e {j['name']}: prezzo non numerico {j['cost']!r}")
    t = j["description"]
    r = {"nome": j["name"].strip(), "via": j["type"], "prezzo_mo": j["cost"]}
    m = re.search(r"\bDC (\d+) (\w+) saving throw", t)
    if m and m.group(2).lower() in SAVE:
        r["cd"], r["ts"] = int(m.group(1)), m.group(2).lower()
    m = re.search(r"\((\d+d\d+)\) (\w+) damage", t)
    if m:
        r["danni"], r["tipo_danni"] = m.group(1), m.group(2).lower()
        r["meta_danni_se_riesce"] = "half as much damage" in t
        m = re.search(r"successive failed save[^.]*?\((\d+d\d+)\) \w+ damage", t)
        if m:
            r["danni_successivi"] = m.group(1)
        m = re.search(r"repeats the save every (\d+) hours?, taking \d+ \((\d+d\d+)\) \w+ damage", t)
        if m:
            r["ogni_ore"], r["danni_successivi"] = int(m.group(1)), m.group(2)
    m = re.search(r"Poisoned condition for (\d+d\d+|\d+) (hour|minute)s?\b", t)
    if m:
        r["durata"], r["unita_durata"] = m.group(1), m.group(2)
    return r


def veleni() -> list[dict]:
    elenco = leggi("poisons.json", "/api/2024/poisons")
    if "results" not in elenco or "count" not in elenco:
        raise SystemExit("veleni 5e: l'elenco dell'API non ha results e count")
    out = [veleno(leggi(f"poisons-{x['index']}.json", x["url"])) for x in elenco["results"]]
    if len(out) != elenco["count"]:
        raise SystemExit(f"veleni 5e: attesi {elenco['count']}, letti {len(out)}")
    return sorted(out, key=lambda r: r["nome"])


def testo(vv: list[dict]) -> str:
    righe = ["# sistemi/dnd5e/dati/veleni_malattie.toml: i veleni dell'SRD 5.2.1 (R-320, lotto 2)", "#",
             "# GENERATO da plans/esperimenti/r320-5x-veleni/estrai_veleni_5x.py da dnd5eapi.co (SRD 5.2.1,",
             "# CC-BY-4.0). Non si corregge a mano. Solo nome, via, prezzo, CD, tiro salvezza e danni come dadi;",
             "# nessuna descrizione. Le malattie non sono voci dell'SRD 5.2.1.",
             "# Attribuzione richiesta da CC-BY-4.0: vedi LICENSES.md.", ""]
    for v in vv:
        righe.append("[[veleni]]")
        for k, x in v.items():
            righe.append(f'{k} = {json.dumps(x, ensure_ascii=False)}')
        righe.append("")
    return "\n".join(righe)


def main() -> int:
    if "--scrivi" in sys.argv and "--check" in sys.argv:
        print("usa --scrivi oppure --check", file=sys.stderr); return 2
    t = testo(veleni())
    p = ROOT / "sistemi" / "dnd5e" / "dati" / "veleni_malattie.toml"
    if "--scrivi" in sys.argv:
        p.write_text(t, encoding="utf-8"); print(f"dnd5e: {t.count('[[veleni]]')} veleni")
    elif "--check" in sys.argv:
        if not p.exists() or p.read_text(encoding="utf-8") != t:
            print("dnd5e: veleni_malattie.toml non coincide", file=sys.stderr); return 1
    else:
        print(t)
    return 0


if __name__ == "__main__":
    sys.exit(main())
