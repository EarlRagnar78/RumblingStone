#!/usr/bin/env python3
"""estrai_abilita_5x_pf2e.py: le abilità di D&D 5e e di Pathfinder 2e come nomi e numeri (R-320, lotto 4).

Capacità `regole.abilita_usi`, la stessa di 3.5 e PF1e: nome e caratteristica chiave. Non è `lessico.abilita`,
che in 3.5 e PF1e è il lessico italiano dei termini ufficiali (ADR-0110) letto da `validate_prosa`: un elenco
inglese di 5e e PF2e lo falserebbe. Nessuna descrizione (ADR-0126).

Fonti:
- 5e: API dnd5eapi.co/api/2024/skills (SRD 5.2.1, CC-BY-4.0, attribuzione in LICENSES.md). 18 abilità.
- PF2e: indice di Archives of Nethys, categoria `skill` (Community Use Policy di Paizo, OGL 1.0a). Player Core
  è la regola; Core Rulebook, a parità di nome, è `legacy`; le abilità d'avventura (Kingmaker) sono Product
  Identity e restano solo come conto per fonte (`avventura_per_fonte`), senza nomi.
Né 5e né PF2e danno nei dati «solo addestrate» o «penalità di armatura» per abilità: restano fuori.

`--scrivi` scrive `sistemi/dnd5e/dati/abilita_usi.toml` e `sistemi/pf2e/dati/abilita_usi.toml`, `--check` confronta.
Con RS_5X_CACHE=cartella (skills.json e skills-<indice>.json) e RS_PF2E_CACHE=cartella (skill.json) si legge da lì
e non si va mai in rete; senza, dalla rete.
"""
from __future__ import annotations
import json, os, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = "https://www.dnd5eapi.co"
AON = "https://elasticsearch.aonprd.com/aon/_search"
UA = {"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}
CARATT5 = {"str": "Str", "dex": "Dex", "con": "Con", "int": "Int", "wis": "Wis", "cha": "Cha"}
CARATT2 = {"Strength": "Str", "Dexterity": "Dex", "Constitution": "Con", "Intelligence": "Int", "Wisdom": "Wis", "Charisma": "Cha"}
ATTESE_PF2E = {"Player Core", "Core Rulebook"}
FONTI_AVVENTURA = {"Kingmaker Adventure Path"}
ATTESE_5E = 18  # il conteggio dell'API 2024 il 21/12/2026: un numero diverso va guardato, non scritto in silenzio


def rete(url: str, corpo: bytes | None = None) -> dict:
    try:
        req = urllib.request.Request(url, data=corpo, headers=UA)
        return json.loads(urllib.request.urlopen(req, timeout=60).read().decode())
    except (OSError, ValueError) as e:
        raise SystemExit(f"{url}: rete, risposta HTTP o JSON non riusciti ({e})")


def da_cache(variabile: str, nome: str, url: str, corpo: bytes | None = None) -> dict:
    d = os.environ.get(variabile)
    if d:  # cache dichiarata: un file mancante è un errore, mai un ripiego sulla rete
        f = Path(d) / nome
        if not f.exists():
            raise SystemExit(f"{variabile}={d}: manca {nome}")
        try:
            return json.loads(f.read_text(encoding="utf-8"))
        except ValueError:
            raise SystemExit(f"{variabile}={d}: {nome} non è JSON")
    return rete(url, corpo)


def abilita_5e() -> list[dict]:
    elenco = da_cache("RS_5X_CACHE", "skills.json", BASE + "/api/2024/skills")
    if "results" not in elenco or "count" not in elenco:
        raise SystemExit("abilità 5e: l'elenco dell'API non ha results e count: l'API ha cambiato forma")
    if elenco["count"] != len(elenco["results"]):
        raise SystemExit(f"abilità 5e: l'API dichiara {elenco['count']} voci e ne dà {len(elenco['results'])}")
    if len(elenco["results"]) != ATTESE_5E:
        raise SystemExit(f"abilità 5e: {len(elenco['results'])} voci invece di {ATTESE_5E}: l'SRD è cambiato, da guardare")
    out = []
    for r in elenco["results"]:
        j = da_cache("RS_5X_CACHE", f"skills-{r['index']}.json", BASE + r["url"])
        for k in ("name", "ability_score"):
            if k not in j or (k == "ability_score" and not isinstance(j[k], dict)):
                raise SystemExit(f"abilità 5e: campo «{k}» assente in {r['index']!r}: l'API ha cambiato forma")
        ab = CARATT5.get(str(j["ability_score"].get("index")))
        if not ab:
            raise SystemExit(f"abilità 5e {j['name']}: caratteristica sconosciuta {j['ability_score']!r}")
        out.append({"nome": j["name"].strip(), "caratteristica": ab})
    return sorted(out, key=lambda x: x["nome"])


def abilita_pf2e(voci: list[dict] | None = None) -> dict:
    if voci is None:
        corpo = json.dumps({"size": 1000, "query": {"term": {"category": "skill"}}}).encode()
        r = da_cache("RS_PF2E_CACHE", "skill.json", AON, corpo)
        try:
            totale, hits = r["hits"]["total"]["value"], r["hits"]["hits"]
        except (KeyError, TypeError):
            raise SystemExit("abilità PF2e: la risposta non ha la forma attesa (hits, total): l'indice ha cambiato forma")
        if totale > len(hits):
            raise SystemExit(f"abilità PF2e: {totale} voci, lette {len(hits)}: alzare `size`")
        voci = [h["_source"] for h in hits]
    fonti = {(v.get("primary_source") or "").strip() for v in voci}
    mancano = sorted((ATTESE_PF2E | FONTI_AVVENTURA) - fonti)
    if mancano:
        raise SystemExit(f"abilità PF2e: indice monco, mancano le fonti attese {mancano}")
    out: dict = {"abilita": [], "legacy": [], "avventura": {}}
    for v in voci:
        f = (v.get("primary_source") or "").strip()
        if f in FONTI_AVVENTURA:
            out["avventura"][f] = out["avventura"].get(f, 0) + 1
        elif f == "Player Core" or f == "Core Rulebook":
            att = v.get("attribute") or []
            ab = CARATT2.get(att[0]) if len(att) == 1 else None
            if not ab:
                raise SystemExit(f"abilità PF2e {v['name']}: caratteristica non leggibile {att!r}")
            out["abilita" if f == "Player Core" else "legacy"].append({"nome": v["name"].strip(), "caratteristica": ab, "fonte": f})
        else:
            raise SystemExit(f"abilità PF2e: fonte nuova da classificare: {f!r} ({v['name']})")
    for k in ("abilita", "legacy"):
        out[k].sort(key=lambda r: (r["nome"], r["fonte"]))
    attuali = {r["nome"] for r in out["abilita"]}
    orfane = sorted(r["nome"] for r in out["legacy"] if r["nome"] not in attuali)
    if orfane:  # «legacy» vuol dire: stesso nome in un manuale più recente
        raise SystemExit(f"abilità PF2e: in Core Rulebook ma non in Player Core, non sono legacy: {orfane}")
    return out


def testo(sistema: str, fonte: str, nota_licenza: str, gruppi: dict) -> str:
    righe = [f"# sistemi/{sistema}/dati/abilita_usi.toml: le abilità di {fonte} come nome e caratteristica chiave (R-320, lotto 4)", "#",
             "# GENERATO da plans/esperimenti/r320-abilita-5x-pf2e/estrai_abilita_5x_pf2e.py. Non si corregge a mano.",
             f"# {nota_licenza}",
             "# Solo nome e numeri; nessuna descrizione. Non è `lessico.abilita`: quello è il lessico italiano (ADR-0110).", ""]
    for chiave, voci in gruppi.items():
        if isinstance(voci, dict):
            righe += [f"[{chiave}]"] + [f"{json.dumps(k, ensure_ascii=False)} = {n}" for k, n in voci.items()] + [""]
            continue
        for r in voci:
            righe.append(f"[[{chiave}]]")
            righe += [f"{k} = {json.dumps(x, ensure_ascii=False)}" for k, x in r.items()]
            righe.append("")
    return "\n".join(righe)


def lavori() -> dict[str, str]:
    p = abilita_pf2e()
    return {
        "dnd5e": testo("dnd5e", "D&D 5e (SRD 5.2.1, CC-BY-4.0)",
                       "Attribuzione richiesta da CC-BY-4.0: vedi LICENSES.md, sezione sull'SRD 5.2.1.", {"abilita": abilita_5e()}),
        "pf2e": testo("pf2e", "Pathfinder 2e (Archives of Nethys)",
                      "Fonte: indice di Archives of Nethys (Community Use Policy di Paizo, OGL 1.0a); la voce in LICENSES.md è una questione aperta.",
                      {"abilita": p["abilita"], "abilita_legacy": p["legacy"], "abilita_avventura_per_fonte": p["avventura"]}),
    }


def main() -> int:
    if "--scrivi" in sys.argv and "--check" in sys.argv:
        print("usa --scrivi oppure --check, non insieme", file=sys.stderr)
        return 2
    rc = 0
    for sid, t in lavori().items():
        p = ROOT / "sistemi" / sid / "dati" / "abilita_usi.toml"
        n = t.count("\n[[")
        if "--scrivi" in sys.argv:
            p.write_text(t, encoding="utf-8")
            print(f"{sid}/abilita_usi.toml: {n} voci")
        elif "--check" in sys.argv:
            if not p.exists() or p.read_text(encoding="utf-8") != t:
                print(f"{sid}/abilita_usi.toml: non coincide", file=sys.stderr)
                rc = 1
        else:
            print(sid, n)
    return rc


if __name__ == "__main__":
    sys.exit(main())
