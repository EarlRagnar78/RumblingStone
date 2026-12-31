#!/usr/bin/env python3
"""misura_documentazione.py — un solo comando misura la documentazione (R-081).

Scopo
  Prima e dopo la revisione di un rilascio (`docs/how-to/RILASCIO.md`, R-080) si
  vuole una riga di misura sola, non cinque comandi da ricordare. Lo script non
  rifà i controlli che esistono: li richiama e aggiunge solo ciò che mancava.

Che cosa misura
  riusato   link rotti dei tre documenti d'ingresso (`validate_docs.check_doc`),
            «N ADR» e numeri di diagrammi e skill nel README
            (`validate_docs.adr_nel_readme`, `fatti_nel_readme`), debito di
            struttura contro il tetto (`documentazione_allineata.debito`),
            leggibilità (`misura_craft.gulpease`, sulla prosa di `docs/`).
  aggiunto  pagine di `docs/` che né `docs/INDEX.md` né il README nominano;
            età di ogni pagina di `docs/` dalla data dell'ultimo commit che la
            tocca; diagrammi Mermaid per cartella (`docs/`, `plans/`, README);
            righe del README contro il tetto, rimandi del README a roadmap e
            milestone, badge del README.

Uso
  python3 scripts/misura_documentazione.py [--json]
  python3 scripts/misura_documentazione.py --check

  --check  esce 1 se: un link dei tre documenti è rotto, il README supera il
           tetto di righe di `plans/misura-documentazione.json` (cricchetto: si
           abbassa a mano quando il README scende, mai si alza), il README non
           rimanda a roadmap o a milestone, il debito di struttura supera il suo
           tetto. Le pagine non raggiunte, l'età e la leggibilità si riportano
           e non bloccano: non hanno ancora una soglia misurata.

Limiti
  L'età viene dalla storia di git: in un clone superficiale ogni pagina ha la
  data del commit più vecchio che il clone contiene. Gulpease è un indicatore
  per l'italiano corrente, non un giudizio sulla guida. Le pagine che il README o
  l'indice citano con un nome diverso dal percorso o dal nome del file non si
  vedono.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import statistics
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import documentazione_allineata as da  # noqa: E402
import misura_craft as mc  # noqa: E402
import validate_docs as vd  # noqa: E402

TETTI = "plans/misura-documentazione.json"
DOCUMENTI_INGRESSO = ("AGENTS.md", "README.md", "docs/INDEX.md")
INDICI = ("docs/INDEX.md", "README.md")
GIORNI_VECCHIA = 90
# Il README rimanda alla roadmap con uno di questi, ai traguardi con l'altro.
RIMANDI_ROADMAP = ("plans/INDEX.md", "plans/PIANO-RIPRESA-ORCHESTRATA.md")
RIMANDI_MILESTONE = ("milestone", "plans/milestone.json", "milestone_pronte")
_BADGE = re.compile(r"^\[!\[", re.MULTILINE)


class ErroreUso(Exception):
    pass


def _git(radice: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(radice), *args], capture_output=True,
                          text=True, check=False).stdout


def pagine_docs(radice: Path) -> "list[str]":
    """I `.md` tracciati sotto `docs/`, meno i generati."""
    elenco = _git(radice, "ls-files", "-z", "docs/*.md").split("\0")
    return sorted(f for f in elenco if f and not vd._e_generato(f))


def non_raggiunte(radice: Path, pagine: "list[str]") -> "list[str]":
    """Pagine che nessuno degli indici nomina, né per percorso né per nome di file."""
    testo = "\n".join((radice / i).read_text(encoding="utf-8")
                      for i in INDICI if (radice / i).is_file())
    fuori = []
    for p in pagine:
        if p in INDICI or p.endswith("/README.md"):
            continue
        nome = Path(p).name
        resto = p[len("docs/"):]
        if p not in testo and resto not in testo and nome not in testo:
            fuori.append(p)
    return fuori


def eta_pagine(radice: Path, pagine: "list[str]", oggi: dt.date) -> dict:
    giorni = {}
    for p in pagine:
        d = _git(radice, "log", "-1", "--format=%cs", "--", p).strip()
        if d:
            giorni[p] = (oggi - dt.date.fromisoformat(d)).days
    if not giorni:
        return {"pagine": 0, "mediana": None, "massima": None, "vecchie": []}
    vecchie = sorted((p for p, g in giorni.items() if g > GIORNI_VECCHIA),
                     key=lambda p: -giorni[p])
    return {"pagine": len(giorni), "mediana": int(statistics.median(giorni.values())),
            "massima": max(giorni.values()), "soglia_giorni": GIORNI_VECCHIA,
            "vecchie": [{"pagina": p, "giorni": giorni[p]} for p in vecchie]}


def _prosa_del_documento(testo: str) -> str:
    righe = []
    for _, riga in vd._prosa(testo):
        r = riga.strip()
        if not r or r.startswith(("#", "|", ">", "---")):
            continue
        righe.append(re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", r))
    return " ".join(righe)


def leggibilita(radice: Path, pagine: "list[str]") -> dict:
    punti = {}
    for p in pagine:
        prosa = _prosa_del_documento((radice / p).read_text(encoding="utf-8"))
        if len(prosa.split()) >= 200:  # sotto, Gulpease oscilla troppo
            punti[p] = round(mc.gulpease(prosa), 1)
    if not punti:
        return {"pagine": 0, "mediana": None, "minime": []}
    bassi = sorted(punti.items(), key=lambda kv: kv[1])[:5]
    return {"pagine": len(punti), "mediana": round(statistics.median(punti.values()), 1),
            "minime": [{"pagina": p, "gulpease": g} for p, g in bassi]}


def diagrammi(radice: Path) -> dict:
    """Recinti ```mermaid per cartella: `docs/`, `plans/` e il README."""
    per = {"docs": 0, "plans": 0, "README.md": 0}
    elenco = _git(radice, "ls-files", "-z", "docs/*.md", "plans/*.md", "README.md").split("\0")
    for f in elenco:
        if not f or vd._e_generato(f):
            continue
        t = (radice / f).read_text(encoding="utf-8")
        n = sum(1 for _, _, _, info in vd._recinti(t) if info and info.lower().startswith("mermaid"))
        if n:
            per["README.md" if f == "README.md" else f.split("/")[0]] += n
    per["totale"] = sum(per.values())
    return per


def readme(radice: Path) -> dict:
    t = (radice / "README.md").read_text(encoding="utf-8")
    return {"righe": len(t.splitlines()), "byte": len(t.encode("utf-8")),
            "badge": len(_BADGE.findall(t)),
            "rimanda_a_roadmap": any(r in t for r in RIMANDI_ROADMAP),
            "rimanda_a_milestone": any(r in t.lower() for r in RIMANDI_MILESTONE)}


def tetti(radice: Path) -> dict:
    try:
        d = json.loads((radice / TETTI).read_text(encoding="utf-8"))
        int(d["readme_righe"])
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise ErroreUso(f"{TETTI} illeggibile: {e}") from e
    return d


def misura(radice: Path, oggi: dt.date) -> dict:
    pagine = pagine_docs(radice)
    rotti = []
    if radice.resolve() == ROOT:  # check_doc legge il ROOT di validate_docs
        tops = vd._toplevel_dirs()
        for d in DOCUMENTI_INGRESSO:
            rotti += [{"documento": d, **x} for x in vd.check_doc(d, tops, solo_link=True)]
    r = readme(radice)
    adr = vd.adr_nel_readme(radice)
    debito = da.debito(radice)
    return {
        "data": oggi.isoformat(),
        "link_rotti": rotti,
        "readme": r,
        "readme_adr_sbagliato": adr,
        "diagrammi": diagrammi(radice),
        "docs": {"pagine": len(pagine), "non_raggiunte": non_raggiunte(radice, pagine),
                 "eta": eta_pagine(radice, pagine, oggi),
                 "leggibilita": leggibilita(radice, pagine)},
        "debito_struttura": {"totale": debito["totale"], "tetto": da.tetto(radice)["tetto"]},
    }


def problemi(m: dict, tetto_righe: int) -> "list[str]":
    p = []
    if m["link_rotti"]:
        p.append(f"{len(m['link_rotti'])} link rotti nei documenti d'ingresso")
    if m["readme"]["righe"] > tetto_righe:
        p.append(f"README di {m['readme']['righe']} righe, il tetto è {tetto_righe}")
    if not m["readme"]["rimanda_a_roadmap"]:
        p.append("il README non rimanda alla roadmap")
    if not m["readme"]["rimanda_a_milestone"]:
        p.append("il README non rimanda alle milestone")
    if m["readme_adr_sbagliato"]:
        p.append("il «N ADR» del README non torna con i file")
    if m["debito_struttura"]["totale"] > m["debito_struttura"]["tetto"]:
        p.append("il debito di struttura supera il tetto")
    return p


def stampa(m: dict, tetto_righe: int) -> None:
    r, d = m["readme"], m["docs"]
    print(f"Documentazione al {m['data']}")
    print(f"  README: {r['righe']} righe (tetto {tetto_righe}), {r['byte']} byte, "
          f"{r['badge']} badge; roadmap {'sì' if r['rimanda_a_roadmap'] else 'NO'}, "
          f"milestone {'sì' if r['rimanda_a_milestone'] else 'NO'}")
    print(f"  link rotti nei tre documenti d'ingresso: {len(m['link_rotti'])}")
    g = m["diagrammi"]
    print(f"  diagrammi Mermaid: docs {g['docs']}, plans {g['plans']}, README {g['README.md']} (totale {g['totale']})")
    print(f"  docs/: {d['pagine']} pagine, {len(d['non_raggiunte'])} non nominate dagli indici")
    e = d["eta"]
    if e["pagine"]:
        print(f"  età: mediana {e['mediana']} giorni, massima {e['massima']}, "
              f"{len(e['vecchie'])} oltre {e['soglia_giorni']} giorni")
    lg = d["leggibilita"]
    if lg["pagine"]:
        print(f"  Gulpease: mediana {lg['mediana']} su {lg['pagine']} pagine (indicatore)")
    ds = m["debito_struttura"]
    print(f"  debito di struttura: {ds['totale']} (tetto {ds['tetto']})")


def main(argv: "list[str] | None" = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--json", action="store_true", help="uscita JSON")
    ap.add_argument("--check", action="store_true", help="esce 1 se un controllo bloccante è rosso")
    ap.add_argument("--radice", type=Path, default=ROOT, help=argparse.SUPPRESS)
    ap.add_argument("--oggi", type=dt.date.fromisoformat, default=None, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    radice = a.radice.resolve()
    try:
        t = tetti(radice)
        m = misura(radice, a.oggi or dt.date.today())
    except (ErroreUso, da.ErroreUso) as e:
        print(f"errore: {e}", file=sys.stderr)
        return 2
    p = problemi(m, int(t["readme_righe"]))
    if a.json:
        print(json.dumps({**m, "tetto_readme_righe": int(t["readme_righe"]), "problemi": p},
                         ensure_ascii=False, indent=2))
    else:
        stampa(m, int(t["readme_righe"]))
        for x in p:
            print(f"  ✗ {x}")
    return 1 if (a.check and p) else 0


if __name__ == "__main__":
    sys.exit(main())
