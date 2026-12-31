#!/usr/bin/env python3
"""estrai_condizioni_minime.py: i nomi delle condizioni di D&D 5e e PF2e (prova della guida R-298).

5e: SRD 5.1 via dnd5eapi.co (CC-BY-4.0). PF2e: indice di Archives of Nethys (categoria `condition`).
Solo nomi (ADR-0126): nessuna descrizione. `--scrivi` scrive i due file, `--check` confronta.
Con RS_PROVA_CACHE=cartella i dati si leggono da lì (conditions-5e.json, conditions-pf2e.json);
senza, dalla rete.

PF2e, lotto 1 (21/12): la prima prova leggeva i link della pagina HTML e prendeva 57 stringhe, di cui
15 in minuscolo o con valore («clumsy 1», «wounded 1»): rimandi nel testo, non condizioni. L'indice
ne dà 98 voci: 42 di Core Rulebook (legacy), 42 di Player Core (Remaster) e 14 di Kingmaker (condizioni
dell'esercito, d'avventura). I nomi veri sono i 42 di Player Core; «Flat-Footed» è solo legacy (nel
Remaster è «Off-Guard») e le 14 dell'avventura non entrano come nomi: il Product Identity di Paizo comprende anche i nomi propri
e il repo è pubblico, quindi resta solo il conto per fonte.
"""
from __future__ import annotations
import json, os, re, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
UA = {"User-Agent": "Mozilla/5.0"}


def leggi(nome: str, url: str) -> str:
    d = os.environ.get("RS_PROVA_CACHE")
    if d and (Path(d) / nome).exists():
        return (Path(d) / nome).read_text(encoding="utf-8")
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode()


def nomi_5e() -> list[str]:
    d = json.loads(leggi("conditions-5e.json", "https://www.dnd5eapi.co/api/2014/conditions"))
    return sorted(r["name"] for r in d["results"])


FONTI_AVVENTURA = {"Kingmaker Adventure Path"}
AON = "https://elasticsearch.aonprd.com/aon/_search"
CORPO = json.dumps({"size": 200, "_source": ["name", "source"], "query": {"term": {"category": "condition"}}})


def voci_pf2e() -> list[dict]:
    d = os.environ.get("RS_PROVA_CACHE")
    if d and (Path(d) / "conditions-pf2e.json").exists():
        t = (Path(d) / "conditions-pf2e.json").read_text(encoding="utf-8")
    else:
        rich = urllib.request.Request(AON, data=CORPO.encode(), headers={**UA, "Content-Type": "application/json"})
        t = urllib.request.urlopen(rich, timeout=60).read().decode()
    r = json.loads(t)["hits"]
    if r["total"]["value"] > len(r["hits"]):  # `size` troncherebbe in silenzio
        raise SystemExit(f"indice PF2e: {r['total']['value']} condizioni, lette {len(r['hits'])}: alzare `size`")
    return [h["_source"] for h in r["hits"]]


FONTI_ATTESE = {"Player Core", "Core Rulebook"} | FONTI_AVVENTURA


def nomi_pf2e(voci: list[dict] | None = None) -> dict[str, list[str]]:
    """Due liste di nomi (Player Core attuali, solo legacy) e il conto per fonte delle condizioni d'avventura."""
    per: dict[str, set[str]] = {}
    for v in (voci if voci is not None else voci_pf2e()):
        fonti = v.get("source") or []
        for f in ([fonti] if isinstance(fonti, str) else fonti):
            per.setdefault(f, set()).add(v["name"].strip())
    nuove = set(per) - {"Player Core", "Core Rulebook"} - FONTI_AVVENTURA
    if nuove:  # una fonte mai vista non finisce in silenzio fra le condizioni d'avventura
        raise SystemExit(f"fonti PF2e nuove da classificare: {sorted(nuove)}")
    perse = FONTI_ATTESE - set(per)
    if perse:  # un gruppo che sparisce o cambia nome darebbe liste vuote o conti mancanti, e `--scrivi` li scriverebbe
        raise SystemExit(f"indice PF2e: mancano le fonti attese {sorted(perse)}, la fonte è cambiata")
    attuali = per["Player Core"]
    legacy = per.get("Core Rulebook", set()) - attuali
    avventura = {f: len(n - attuali - legacy) for f, n in sorted(per.items()) if f not in ("Player Core", "Core Rulebook")}
    return {"condizioni": sorted(attuali), "legacy": sorted(legacy), "avventura_per_fonte": avventura}


def testo(sistema: str, fonte: str, nomi: dict[str, list[str]] | list[str]) -> str:
    if isinstance(nomi, list):
        nomi = {"condizioni": nomi}
    righe = [f"# sistemi/{sistema}/dati/condizioni.toml: i nomi delle condizioni (prova R-298, solo nomi)",
             f"# Fonte: {fonte}. Generato da plans/esperimenti/r298-prova-guida/estrai_condizioni_minime.py.", ""]
    for chiave, lista in nomi.items():
        if isinstance(lista, dict):
            righe += [f"[{chiave}]"] + [f"{json.dumps(k, ensure_ascii=False)} = {n}" for k, n in lista.items()] + [""]
        else:
            righe += [f"{chiave} = ["] + [f'  "{n}",' for n in lista] + ["]", ""]
    return "\n".join(righe)


def main() -> int:
    lavori = [("dnd5e", "SRD 5.1 (dnd5eapi.co, CC-BY-4.0)", nomi_5e()),
              ("pf2e", "Archives of Nethys, indice (categoria condition)", nomi_pf2e())]
    rc = 0
    for s, f, n in lavori:
        p = ROOT / "sistemi" / s / "dati" / "condizioni.toml"
        t = testo(s, f, n)
        if "--scrivi" in sys.argv:
            p.write_text(t, encoding="utf-8"); print(f"{s}: {len(n['condizioni'] if isinstance(n, dict) else n)} condizioni")
        elif "--check" in sys.argv:
            if not p.exists() or p.read_text(encoding="utf-8") != t:
                print(f"{s}: non coincide", file=sys.stderr); rc = 1
        else:
            print(s, len(n), n)
    return rc


if __name__ == "__main__":
    sys.exit(main())
