#!/usr/bin/env python3
"""Foto delle uscite dei tool del manifest, per il banco prima/dopo di R-235.

`--scrivi` rifa la foto; senza argomenti confronta lo stato di oggi con quella
scritta. La foto ha due parti: per ogni tool il descrittore MCP e la riga di
comando che il costruttore ne ricava con argomenti di prova; e, per i tool di
sola lettura senza argomenti obbligatori, l'uscita vera (codice e testo) quando
due lanci di fila danno lo stesso testo in meno di PRESTO secondi.
Passa sempre dalle funzioni pubbliche di `mcp_server`: prima del refactoring
sono la definizione, dopo sono il rimando all'esecutore di `dmcore`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import mcp_server as m  # noqa: E402

FOTO = ROOT / "scripts" / "tests" / "dati" / "uscite-tool-prima.json"
PRESTO = 3.0
DIPENDONO_DALLO_STATO = {"check_plans_discipline", "copertura_ci"}   # l'uscita cambia col ramo e coi file del giorno
TETTO_TESTO = 20_000          # un'uscita piu' lunga non entra nella foto: il repo non cresce


def _porcellana() -> str:
    return subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout


def _prova(a: dict):
    t = a["type"]
    if a.get("choices"):
        return a["choices"][0]
    return {"int": 1, "float": 1.0, "bool": True, "path": "README.md"}.get(t, "x")


def argomenti_di_prova(t: dict) -> dict:
    out = {}
    for a in t.get("args", []):
        if a.get("required"):
            out[m.mcp_key(a["name"])] = _prova(a)
    return out


def _sha(t: dict) -> str:
    return hashlib.sha256(json.dumps(t, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def _rel(argv: list[str]) -> list[str]:
    return [("<python>" if x == sys.executable else x.replace(str(ROOT), "<radice>")) for x in argv]


def foto(esegui_vero: bool) -> dict:
    cat = m.carica()
    fuori: dict = {"versione": 1, "tool": {}}
    for nome, t in sorted(cat.items()):
        voce: dict = {"descrittore": m.descrittore(nome, t), "manifest_sha": _sha(t)}
        try:
            voce["argv"] = _rel(m.costruisci(t, argomenti_di_prova(t)))
        except m.Rifiuto as e:
            voce["rifiuto"] = str(e)
        if esegui_vero and nome not in DIPENDONO_DALLO_STATO and not m._scrive(t) and not any(a.get("required") for a in t.get("args", [])):
            try:
                argv = m.costruisci(t, {})
                prima = _porcellana()
                r1 = m.a_mcp(m.esegui(t, argv, timeout=20))
                r2 = m.a_mcp(m.esegui(t, argv, timeout=20))
                nuove = set(_porcellana().splitlines()) - set(prima.splitlines())
                if nuove:
                    # un tool «di lettura» che scrive file non e' un buon testimone:
                    # si rimettono a posto solo i file che ha toccato e non entra nella foto
                    for riga in nuove:
                        stato, percorso = riga[:2], riga[3:].strip()
                        if stato == "??":
                            subprocess.run(["rm", "-rf", "--", percorso], cwd=ROOT)
                        else:
                            subprocess.run(["git", "checkout", "-q", "--", percorso], cwd=ROOT)
                    print(f"  (scarto {nome}: ha scritto file)", file=sys.stderr)
                    r1 = r2 = None
            except m.Rifiuto:
                r1 = r2 = None
            if r1 and r2 and r1["content"] == r2["content"] and r1.get("_codice") == r2.get("_codice") \
                    and max(r1.get("_durata", 99), r2.get("_durata", 99)) < PRESTO \
                    and len(r1["content"][0]["text"]) <= TETTO_TESTO:
                voce["uscita"] = {"codice": r1.get("_codice"), "isError": r1["isError"],
                                  "testo": r1["content"][0]["text"]}
        fuori["tool"][nome] = voce
    return fuori


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--scrivi", action="store_true", help="rifa la foto di riferimento")
    ap.add_argument("--senza-esecuzione", action="store_true")
    a = ap.parse_args(argv)
    if a.scrivi:
        sporco = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        if sporco:
            # il lancio di prova di un tool «di lettura» rimette a posto i file che il tool tocca: con modifiche
            # non committate nell'albero le cancellerebbe (R-317, visto in pratica). Si parte da un albero pulito.
            print("[cattura] l'albero di lavoro ha modifiche non committate: --scrivi le rischierebbe. "
                  "Fai commit o stash, poi rilancia.", file=sys.stderr)
            return 2
        d = foto(esegui_vero=not a.senza_esecuzione)
        FOTO.write_text(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        n = sum(1 for v in d["tool"].values() if "uscita" in v)
        print(f"scritta {FOTO.relative_to(ROOT)}: {len(d['tool'])} tool, {n} con uscita vera")
        return 0
    prima = json.loads(FOTO.read_text(encoding="utf-8"))
    dopo = foto(esegui_vero=False)
    diversi = []
    cambiati = []
    for nome, v in prima["tool"].items():
        w = dopo["tool"].get(nome)
        if w is None:
            cambiati.append(nome + " (sparito)")
        elif w["manifest_sha"] != v.get("manifest_sha"):
            # la voce del manifest e' cambiata dopo la foto: l'evoluzione del manifest
            # non e' una regressione dell'esecutore, e non si confronta
            cambiati.append(nome)
        elif w["descrittore"] != v["descrittore"] or w.get("argv") != v.get("argv") \
                or w.get("rifiuto") != v.get("rifiuto"):
            diversi.append(nome)
    if cambiati:
        print("voce del manifest cambiata dopo la foto (non confrontata): " + ", ".join(cambiati))
    print("uguali" if not diversi else "diversi: " + ", ".join(diversi))
    return 1 if diversi else 0


if __name__ == "__main__":
    sys.exit(main())
