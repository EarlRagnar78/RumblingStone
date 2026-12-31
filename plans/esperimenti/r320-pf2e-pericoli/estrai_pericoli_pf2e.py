#!/usr/bin/env python3
"""estrai_pericoli_pf2e.py: pericoli, malattie e maledizioni di Pathfinder 2e come nomi e numeri (R-320, lotto 3).

Fonte: indice di Archives of Nethys (categorie `hazard`, `disease`, `curse`), sotto la Community Use Policy
di Paizo e l'OGL 1.0a. ADR-0126: nessuna descrizione, nessun testo di regola. Il Product Identity delle
avventure comprende anche i nomi propri e il repo è pubblico: i pericoli, le malattie e le maledizioni
d'avventura NON entrano come nomi, resta solo il conto per fonte (tabelle `*_avventura_per_fonte`).

Ogni voce va in una di tre liste per capacità: `regola` (manuali di regole e Lost Omens, edizione attuale),
`legacy` (stesso nome presente in un manuale più recente: vale il più recente per data di uscita) e
`avventura` (Adventure Paths, Adventures, post di blog). Lo spareggio per data è una deduzione dichiarata:
l'indice lega con `remaster_id`/`legacy_id` solo una parte dei doppioni.

`--scrivi` scrive `sistemi/pf2e/dati/trappole.toml` e `veleni_malattie.toml`, `--check` confronta.
Con RS_PF2E_CACHE=cartella si leggono hazard.json, disease.json, curse.json (la risposta dell'indice);
senza, dalla rete. I veleni di PF2e sono oggetti (tratto Poison), non voci di questa capacità.
"""
from __future__ import annotations
import json, os, re, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
AON = "https://elasticsearch.aonprd.com/aon/_search"
UA = {"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}
REGOLA = {"Rulebooks", "Lost Omens"}
AVVENTURA = {"Adventure Paths", "Adventures", "Blog Posts"}
# Fonti che l'indice deve avere per ogni categoria: se una manca, l'indice è monco e `--scrivi` non scrive.
ATTESE = {"hazard": {"Core Rulebook", "GM Core"}, "disease": {"Gamemastery Guide", "GM Core"},
          "curse": {"Gamemastery Guide", "GM Core"}}


def indice(categoria: str) -> list[dict]:
    d = os.environ.get("RS_PF2E_CACHE")
    if d:  # cache dichiarata: mai in rete, e un file mancante è un errore, non un ripiego
        f = Path(d) / f"{categoria}.json"
        if not f.exists():
            raise SystemExit(f"RS_PF2E_CACHE={d}: manca {f.name}")
        t = f.read_text(encoding="utf-8")
    else:
        corpo = json.dumps({"size": 1000, "query": {"term": {"category": categoria}}})
        try:
            t = urllib.request.urlopen(urllib.request.Request(AON, data=corpo.encode(), headers=UA), timeout=90).read().decode()
        except OSError as e:
            raise SystemExit(f"indice PF2e {categoria}: rete o risposta HTTP non riuscita ({e})")
    try:
        r = json.loads(t)["hits"]
        totale = r["total"]["value"]
        hits = r["hits"]
    except (KeyError, TypeError, ValueError):
        raise SystemExit(f"indice PF2e {categoria}: la risposta non ha la forma attesa (hits, total): l'indice ha cambiato forma")
    if totale > len(hits):
        raise SystemExit(f"indice PF2e {categoria}: {totale} voci, lette {len(hits)}: alzare `size`")
    return [h["_source"] for h in hits]


def numero(x: object) -> int | None:
    m = re.match(r"-?\d+$", str(x).strip()) if x not in (None, "") else None
    return int(m.group()) if m else None


def record(v: dict) -> dict:
    r = {"nome": v["name"].strip(), "fonte": v.get("primary_source", "").strip(), "rarita": v.get("rarity", "")}
    for k, d in (("level", "livello"),):
        n = numero(v.get(k))
        if n is not None:
            r[d] = n
    for k, d in (("hazard_type", "tipo"), ("complexity", "complessita")):
        if v.get(k):
            r[d] = v[k]
    m = re.search(r"DC (\d+)", str(v.get("stealth") or ""))
    if m:
        r["cd_furtivita"] = int(m.group(1))
    m = re.search(r"DC (\d+) (\w+)", str(v.get("saving_throw") or ""))
    if m:
        r["cd"], r["ts"] = int(m.group(1)), m.group(2).lower()
    t = v.get("trait")
    if isinstance(t, list) and t:
        r["tratti"] = sorted(t)
    return r


def classifica(voci: list[dict], attese: set[str] = frozenset()) -> dict[str, list[dict]]:
    """regola / legacy / avventura. Fra i manuali di regole, a parità di nome vale l'uscita più recente."""
    mancano = sorted(attese - {(v.get("primary_source") or "").strip() for v in voci})
    if mancano:
        raise SystemExit(f"indice PF2e monco: mancano le fonti attese {mancano}")
    per_nome: dict[str, list[dict]] = {}
    for v in voci:
        if v.get("primary_source_category") in REGOLA:
            per_nome.setdefault(v["name"].strip(), []).append(v)
    attuale = {n: max(vs, key=lambda x: (x.get("release_date") or "", x["id"])) ["id"] for n, vs in per_nome.items()}
    out: dict = {"regola": [], "legacy": [], "avventura": {}}
    for v in voci:
        c = v.get("primary_source_category")
        if c in REGOLA:
            out["regola" if attuale[v["name"].strip()] == v["id"] else "legacy"].append(record(v))
        elif c in AVVENTURA:
            f = (v.get("primary_source") or "").strip() or "(senza fonte)"  # alcune fonti hanno \r\n nell'indice
            out["avventura"][f] = out["avventura"].get(f, 0) + 1
        else:
            raise SystemExit(f"categoria di fonte nuova da classificare: {c!r} ({v['name']})")
    for k in ("regola", "legacy"):
        out[k].sort(key=lambda r: (r["nome"], r["fonte"]))
    out["avventura"] = dict(sorted(out["avventura"].items()))
    return out


def _val(x: object) -> str:
    return json.dumps(x, ensure_ascii=False)


def testo(titolo: str, gruppi: dict[str, list[dict]]) -> str:
    righe = [f"# sistemi/pf2e/dati/{titolo}: {gruppi.pop('_desc')[0]['d']} (R-320, lotto 3)", "#",
             "# GENERATO da plans/esperimenti/r320-pf2e-pericoli/estrai_pericoli_pf2e.py dall'indice di Archives of",
             "# Nethys (Community Use Policy di Paizo, OGL 1.0a). Non si corregge a mano. Solo nomi e numeri.",
             "# `legacy`: stesso nome in un manuale più recente (deduzione per data di uscita). `*_avventura_per_fonte`:",
             "# Product Identity di Paizo: solo il conto per titolo di prodotto, nessun nome di pericolo, malattia o maledizione.", ""]
    for chiave, voci in gruppi.items():
        if isinstance(voci, dict):
            righe += [f"[{chiave}]"] + [f"{json.dumps(k, ensure_ascii=False)} = {n}" for k, n in voci.items()] + [""]
            continue
        for r in voci:
            righe.append(f"[[{chiave}]]")
            righe += [f"{k} = {_val(x)}" for k, x in r.items()]
            righe.append("")
    return "\n".join(righe)


def lavori() -> dict[str, str]:
    h = classifica(indice("hazard"), ATTESE["hazard"])
    d = classifica(indice("disease"), ATTESE["disease"])
    c = classifica(indice("curse"), ATTESE["curse"])
    trappole = {"_desc": [{"d": "i pericoli (trappole, infestazioni, ambientali)"}],
                "pericoli": h["regola"], "pericoli_legacy": h["legacy"], "pericoli_avventura_per_fonte": h["avventura"]}
    afflizioni = {"_desc": [{"d": "malattie e maledizioni (i veleni sono oggetti)"}],
                  "malattie": d["regola"], "malattie_legacy": d["legacy"], "malattie_avventura_per_fonte": d["avventura"],
                  "maledizioni": c["regola"], "maledizioni_legacy": c["legacy"], "maledizioni_avventura_per_fonte": c["avventura"]}
    return {"trappole.toml": testo("trappole.toml", trappole), "veleni_malattie.toml": testo("veleni_malattie.toml", afflizioni)}


def main() -> int:
    if "--scrivi" in sys.argv and "--check" in sys.argv:
        print("usa --scrivi oppure --check, non insieme", file=sys.stderr)
        return 2
    rc = 0
    for nome, t in lavori().items():
        p = ROOT / "sistemi" / "pf2e" / "dati" / nome
        n = len(re.findall(r"^\[\[", t, re.M)) + len(re.findall(r"^\[\w+_avventura_per_fonte\]", t, re.M))
        if "--scrivi" in sys.argv:
            p.write_text(t, encoding="utf-8"); print(f"pf2e/{nome}: {n} voci")
        elif "--check" in sys.argv:
            if not p.exists() or p.read_text(encoding="utf-8") != t:
                print(f"pf2e/{nome}: non coincide", file=sys.stderr); rc = 1
        else:
            print(nome, n)
    return rc


if __name__ == "__main__":
    sys.exit(main())
