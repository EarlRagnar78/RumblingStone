#!/usr/bin/env python3
"""R-292 lotto 12: audit di completezza e di usabilita' dei plugin di sistema, per chi gioca e per chi masterizza.

Uso: audit_usabilita.py [--scrivi] [--check]
Senza opzioni stampa il quadro; con --scrivi riscrive AUDIT-USABILITA.md accanto allo script; con
--check esce 1 se il file su disco non e' quello che la misura produce oggi.

Che cosa misura. Per ogni capacita' del catalogo (`sistemi/catalogo.toml`):
  - COMPLETEZZA: come la dichiara ciascun plugin (dati, codice, eredita, non_supportato);
  - USABILITA': quanti strumenti del manifest (`scripts/tools.manifest.json`, campo `sistema.capacita`)
    la leggono, e quali moduli di `scripts/` la nominano fra virgolette (un lettore diretto nel codice,
    senza dichiarazione nel manifest; sono esclusi test, `sistemi.py` e `dmcore/sistemi.py`, che la
    gestiscono per tutte). Un dato che nessuno strumento legge e' completo sulla carta e inutilizzabile al tavolo:
    il DM o il giocatore non lo raggiungono se non aprendo il file;
  - PUBBLICO: chi ne trae vantaggio, secondo la tabella PUBBLICO qui sotto (PG, DM, entrambi, motore).
Il giudizio e' un conto, non un'opinione: lo ripete chiunque lanci lo script.
"""
from __future__ import annotations

import json
import sys
import tomllib
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SISTEMI = ("dnd35", "pf1e")
# pubblico di ogni capacita': chi la usa al tavolo. «motore» = serve agli strumenti, non a una persona.
PUBBLICO = {
    "termini.vietati": "motore", "lessico.abilita": "motore", "lessico.entita": "motore", "lessico.italiano": "motore",
    "fonti.regole": "motore", "pe.soglie": "DM", "tesoro.per_livello": "DM", "incontri.livello": "DM",
    "creature.costruzione": "DM", "creature.statistiche_per_gs": "DM", "creature.incantesimi": "entrambi",
    "creature.regole_di_tipo": "DM", "creature.conformita": "motore", "creature.talenti": "entrambi",
    "creature.gradi": "entrambi", "creature.liste_incantesimi": "entrambi", "statblocco.campi": "DM",
    "statblocco.taglie": "DM", "formule.regole": "motore", "creature.armi": "entrambi", "creature.incantatori": "entrambi",
    "creature.prestigio": "entrambi", "creature.base": "DM", "creature.png_livelli": "DM", "creature.invocazioni": "entrambi",
    "creature.psionici": "entrambi", "bonus.cumulo": "entrambi", "stampa.etichette": "motore",
    "regole.condizioni": "entrambi", "regole.modelli": "DM", "regole.trappole": "DM", "regole.veleni_malattie": "DM",
    "regole.ambienti": "DM", "regole.archetipi": "PG", "regole.tratti": "PG", "regole.domini": "PG",
    "regole.epico": "entrambi", "regole.mitico": "entrambi", "regole.varianti_classe": "PG", "regole.tabelle_gioco": "entrambi",
    "regole.abilita_usi": "entrambi",
}


# lacune che il nodo R-292 ha dichiarato e che nessun conto di capacita' vede (fonte: piano R-292 e MS-0482..MS-0499)
LACUNE = [
    "PNG con livelli di classe del PRD: 655 voci nei dati (lotto 17), ma 25 senza punti ferita e 5 senza GS; circa 13 creature senza voce.",
    "Regole in prosa di combattimento e di magia (manovre, azioni speciali, durata, portata e bersagli degli incantesimi): le tabelle ci sono (lotto 9), le regole scritte no.",
    "Il 3.5 oltre l'SRD si misura per manuale (91, 47 con dati, lotto 18) e non ancora per nome: le liste per nome del sito arkalseif sono raggiungibili con `index.html%3Fpage=N` e non sono ancora lette.",
    "PF1e: abilità e CD dei soli libri base per `regole.abilita_usi`; archetipi, tratti e domini sì di tutti i libri.",
    "Epico 3.5: mancano i mostri epici; PF1e: manca il livello epico, mancano le creature mitiche.",
    "Varianti di classe del 3.5 (Unearthed Arcana) senza una capacità propria.",
    "Consultazione: `dm.py regola` legge tutte le capacità (R-297), ma 0 schede e 0 moduli rimandano al comando (553 file letti); i nomi delle regole nei testi sono in italiano o troppo comuni per un abbinamento automatico senza inventare, e il rimando si aggiunge dove serve. La prova con un giocatore e un DM veri resta a Jfs.",
]


def _toml(p: Path) -> dict:
    with open(p, "rb") as f:
        return tomllib.load(f)


def lettori_nel_codice(root: Path, cat: list[str]) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {c: [] for c in cat}
    esclusi = {"sistemi.py", "dmcore/sistemi.py"}
    for f in sorted((root / "scripts").rglob("*.py")):
        rel = f.relative_to(root / "scripts").as_posix()
        if rel.startswith("tests/") or rel in esclusi:
            continue
        t = f.read_text(encoding="utf-8", errors="replace")
        for c in cat:
            if f'"{c}"' in t or f"'{c}'" in t:
                out[c].append(rel)
    return out


def quadro(root: Path = ROOT, sistemi: tuple = SISTEMI) -> dict:
    cat = _toml(root / "sistemi" / "catalogo.toml")["capacita"]
    sist = {s: _toml(root / "sistemi" / s / "sistema.toml")["capacita"] for s in sistemi}
    uso: dict[str, list[str]] = defaultdict(list)
    for t in json.loads((root / "scripts" / "tools.manifest.json").read_text(encoding="utf-8"))["tools"]:
        for c in (t.get("sistema") or {}).get("capacita", []):
            uso[c].append(t["id"])
    nel_codice = lettori_nel_codice(root, list(cat))
    righe = []
    for c in cat:
        modi = {s: (next(iter(sist[s][c])) if c in sist[s] else "assente") for s in sistemi}
        righe.append({"capacita": c, "pubblico": PUBBLICO.get(c, "?"), "modi": modi, "strumenti": sorted(uso.get(c, [])), "moduli": nel_codice[c]})
    return {"righe": righe, "sistemi": tuple(sistemi)}


def sintesi(q: dict) -> dict:
    r = q["righe"]
    con_dati = [x for x in r if any(m in ("dati", "codice", "eredita") for m in x["modi"].values())]
    senza_lettore = [x for x in con_dati if not x["strumenti"] and not x["moduli"]]
    asimm = [x for x in r if len(set(x["modi"].values()) & {"non_supportato"}) and len(set(x["modi"].values())) > 1]
    return {"capacita": len(r), "con_dati": len(con_dati), "con_lettore": len(con_dati) - len(senza_lettore),
            "senza_lettore": [x["capacita"] for x in senza_lettore],
            "asimmetriche": [x["capacita"] for x in asimm],
            "non_classificate": [x["capacita"] for x in r if x["pubblico"] == "?"]}


def per_pubblico(q: dict) -> dict:
    out = {}
    for p in ("PG", "DM", "entrambi", "motore"):
        r = [x for x in q["righe"] if x["pubblico"] == p]
        out[p] = {"capacita": len(r), "senza_lettore": sum(1 for x in r if not x["strumenti"] and not x["moduli"])}
    return out


def testo(q: dict) -> str:
    s, p = sintesi(q), per_pubblico(q)
    out = ["# Audit di completezza e usabilità dei plugin di sistema (R-292, lotto 12)", "",
           "GENERATO da `plans/esperimenti/r292-audit-usabilita/audit_usabilita.py`. Non si corregge a mano: si cambia la fonte (catalogo, plugin o manifest) e si rigenera.", "",
           "## Sintesi", "",
           f"- Capacità nel catalogo: {s['capacita']}. Con dati, codice o eredità in almeno un sistema: {s['con_dati']}.",
           f"- Con almeno uno strumento del manifest o un modulo del codice che la legge: {s['con_lettore']}. Senza nessuno: {len(s['senza_lettore'])}"
           + (f" ({', '.join('`' + x + '`' for x in s['senza_lettore'])})." if s["senza_lettore"] else "."),
           f"- Dichiarate «non supportato» in un sistema e con dati nell'altro: {len(s['asimmetriche'])} ({', '.join('`' + x + '`' for x in s['asimmetriche'])}).",
           "", "## Per chi serve", "", "| Pubblico | Capacità | Senza lettore |", "|---|---|---|"]
    out += [f"| {k} | {v['capacita']} | {v['senza_lettore']} |" for k, v in p.items()]
    if s["senza_lettore"]:
        solo_regole = all(c.startswith("regole.") for c in s["senza_lettore"])
        lettura = ("Lettura: un dato senza lettore è completo sulla carta ma al tavolo non si raggiunge se non aprendo il file. "
                   f"Le {len(s['senza_lettore'])} capacità senza lettore sono "
                   + ("tutte `regole.*`, aggiunte dal nodo R-292" if solo_regole else "di più famiglie")
                   + ": nessuno strumento del manifest le chiede e nessun modulo le nomina. Mancano tre cose per usarle al tavolo: "
                   "un comando di consultazione per il DM e per il giocatore, i riferimenti dalle schede e dai moduli, "
                   "e la misura che ogni capacità con dati abbia un lettore.")
    else:
        lettura = ("Lettura: ogni capacità con dati ha un lettore. Le dodici che prima non ne avevano (le undici `regole.*` e "
                   "`creature.png_livelli`) si consultano con `python3 scripts/dm.py regola <capacità> [chiave] [--sistema S]` "
                   "(R-297, strumento `regola_consulta` del manifest, in sola lettura, dall'esecutore di R-235); "
                   "il test `test_audit_usabilita.py -k senza_lettore_zero` tiene il conto a zero.")
    out += ["", lettura, "",
            "## Quadro per capacità", "", "| Capacità | Pubblico | 3.5 | PF1e | Strumenti che la leggono | Moduli che la nominano |", "|---|---|---|---|---|---|"]
    for x in q["righe"]:
        st = ", ".join(f"`{t}`" for t in x["strumenti"]) or "**nessuno**"
        mo = ", ".join(f"`{m}`" for m in x["moduli"]) or "—"
        out.append(f"| `{x['capacita']}` | {x['pubblico']} | {x['modi']['dnd35']} | {x['modi']['pf1e']} | {st} | {mo} |")
    out += ["", "## Lacune di contenuto note (non misurabili con questo script)", ""]
    out += [f"- {x}" for x in LACUNE]
    out.append("")
    return "\n".join(out)


NOMI_COLONNA = {"dnd35": "3.5", "pf1e": "PF1e"}


def tabella(q: dict) -> str:
    """Il quadro per capacità con una colonna per sistema: serve a chi aggiunge un sistema (guida R-298)."""
    sis = q["sistemi"]
    out = ["| Capacità | " + " | ".join(NOMI_COLONNA.get(s, s) for s in sis) + " | Strumenti | Moduli |",
           "|---|" + "---|" * (len(sis) + 2)]
    for x in q["righe"]:
        out.append(f"| `{x['capacita']}` | " + " | ".join(x["modi"][s] for s in sis) + " | "
                   + (", ".join(x["strumenti"]) or "nessuno") + " | " + (", ".join(x["moduli"]) or "-") + " |")
    return "\n".join(out)


def _sistemi_da_argv(argv: list[str]) -> tuple:
    for a in argv:
        if a.startswith("--sistemi="):
            ids = tuple(x for x in a.split("=", 1)[1].split(",") if x)
            if not ids:
                raise SystemExit("--sistemi= senza nomi: indica almeno un sistema (es. --sistemi=dnd35,pf1e,dnd5e)")
            for i in ids:
                if not (ROOT / "sistemi" / i / "sistema.toml").is_file():
                    raise SystemExit(f"sistema sconosciuto: {i} (manca sistemi/{i}/sistema.toml)")
            return ids
    return SISTEMI


def main(argv: list[str]) -> int:
    sis = _sistemi_da_argv(argv)
    if sis != SISTEMI:
        if "--check" in argv or "--scrivi" in argv:
            print("--check e --scrivi valgono per il rapporto dei due sistemi: con --sistemi= diverso si stampa soltanto", file=sys.stderr)
            return 2
        # un sistema nuovo (dnd5e, pf2e): il quadro si stampa e non tocca il rapporto su disco, che resta quello dei due sistemi
        print(tabella(quadro(sistemi=sis)))
        return 0
    q = quadro()
    s = sintesi(q)
    print(f"capacità {s['capacita']} · con dati {s['con_dati']} · con lettore {s['con_lettore']} · senza lettore {len(s['senza_lettore'])}")
    for c in s["senza_lettore"]:
        print("  senza lettore:", c)
    for c in s["non_classificate"]:
        print("  NON CLASSIFICATA:", c)
    dest = Path(__file__).parent / "AUDIT-USABILITA.md"
    t = testo(q)
    if "--scrivi" in argv:
        dest.write_text(t, encoding="utf-8")
        print("scritto:", dest.relative_to(ROOT))
    if "--check" in argv:
        if s["non_classificate"] or not dest.exists() or dest.read_text(encoding="utf-8") != t:
            print("ERRORE: l'audit su disco non e' quello che la misura produce, o c'e' una capacita' non classificata")
            return 1
        print("ok: l'audit su disco e' quello che la misura produce")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
