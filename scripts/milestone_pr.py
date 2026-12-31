#!/usr/bin/env python3
"""milestone_pr.py — a quale milestone di GitHub va una PR? (ADR-0190)

Regola, nell'ordine; una PR che ha già una milestone non si tocca mai:

1. Unita prima del 2026-10-23 (tag v1.0.0): `v1.0.0`.
2. Unita dal 2026-10-23 al 2026-12-05 compreso (tag v1.1.0): `v1.1.0`.
3. Unita dopo il 5/12, o ancora aperta: la milestone del suo nodo, letta dal
   campo `Milestone:` di `plans/PIANO-RIPRESA-ORCHESTRATA.md`. Il nodo si
   legge da `Nodo: R-nnn` nel corpo della PR, e in mancanza dal prefisso
   `R-nnn:` del titolo.
4. Una PR senza nodo, con un nodo `continuo` o `da-collocare`, o con un
   nodo che il piano non ha, prende la versione in cui entra, come fa la
   community (la milestone è il rilascio che la contiene): unita fino al
   7/12 (tag v1.1.2, ultimo della linea 1.1) `v1.1.0`, dopo o ancora aperta la
   prossima versione non rilasciata, e fra le non rilasciate la sceglie il
   contenuto, cioè i file toccati (esclusi i registri di servizio: MEMORIA,
   CHANGELOG, MEMORIA-STORICA, INDEX, piano): regole e plugin di sistema
   `v1.2.0`; arco, volume, booklet e stampa `v1.3.0`; piattaforma, CI, piano e
   documentazione (e le PR di soli registri) `v1.5.0`. Per una PR aperta il
   nodo si cerca anche nel piano del suo ramo, dove un nodo nuovo c'è già.
5. Solo nodi su versioni diverse restano nell'elenco: nessuna regola sceglie.

La barra di GitHub misura il lavoro fatto. La prontezza di un rilascio resta
`piano_ripresa.py --milestone`.

    python3 scripts/milestone_pr.py --prova [--tsv FILE]    # prova a secco su tutte le PR
    python3 scripts/milestone_pr.py --scrivi [--da N --a M]  # PATCH a lotti, solo le PR con una regola
    python3 scripts/milestone_pr.py --pr N                   # una PR sola (il workflow al merge)
    python3 scripts/milestone_pr.py --descrizioni [--stati FILE] [--prova]
                                                             # scrive l'avanzamento del piano nella descrizione di ogni milestone

`--descrizioni` mette in fondo alla descrizione di ogni milestone un blocco fra
`<!-- piano:inizio -->` e `<!-- piano:fine -->` con i nodi fatti su nodi della
milestone (la percentuale di completamento del piano, calcolata da
`piano_ripresa.py`) e, con `--stati` (l'uscita di `milestone_pronte.py --json`),
i criteri d'uscita veri. Il testo fuori dal blocco non si tocca; senza
cambiamenti non scrive.

Legge e scrive solo con `gh api`. Esce 0 se ha finito, 2 se `gh` o il piano
non si leggono. `--prova` non scrive mai.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dmcore import gh as _gh  # noqa: E402

RADICE = Path(__file__).resolve().parent.parent
PIANO = RADICE / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md"
FINE_V100 = "2026-10-23"  # tag v1.0.0: prima di questo giorno, v1.0.0
FINE_V110 = "2026-12-05"  # tag v1.1.0: fino a questo giorno compreso, v1.1.0
FINE_LINEA_V11 = "2026-12-07"  # tag v1.1.2: l'ultimo rilascio della linea 1.1
SERVIZIO = re.compile(r"^(MEMORIA\.md|README\.md|plans/(CHANGELOG|MEMORIA-STORICA|INDEX|PIANO-RIPRESA-ORCHESTRATA|LAVORO-IN-CORSO)\.md|docs/INDEX\.md|plans/colloca-esiti\.jsonl)$")
CLASSI = (  # (versione, regex sul percorso), in ordine: vince la prima che combacia
    ("v1.2.0", re.compile(r"^(sistemi/|scripts/(verifica_|riscontro_|misura_plugin|lessico_regole|dnd|dm_regole)|scripts/tests/test_(sottosistemi|plugin|regole|verifica|riscontro|condizioni)|docs/reference/(REGOLE|COPERTURA)|plans/esperimenti/(r2[0-9][0-9]|regole))")),
    ("v1.3.0", re.compile(r"^(\d\d_|10-stand-alone/|Bestiario/|campaign/|skills/rumblingstone-(editoria|module-standard|narrative-style|indagine|art-direction)|scripts/[^/]*(booklet|stampa|fregio|carattere|typst|mappa|mappe|map_|render_|statblock)|scripts/tests/test_[^/]*(booklet|stampa|fregio|mappe|statblock)|docs/(reference/RIFERIMENTO-(BOOKLET|MAPPE|BESTIARIO)|how-to/GUIDA-BOOKLET))")),
)
CLASSE_PIATTAFORMA = "v1.5.0"


def versione_dal_contenuto(file: list[str]) -> tuple[str, str]:
    """La milestone non rilasciata che i file toccati sostengono, e perché."""
    veri = [f for f in file if not SERVIZIO.match(f)]
    conti = {}
    for f in veri:
        for v, rx in CLASSI:
            if rx.match(f):
                conti[v] = conti.get(v, 0) + 1
                break
    if conti:
        v = max(conti, key=lambda k: (conti[k], k == "v1.2.0"))
        return v, f"contenuto: {conti[v]} file su {len(veri)} di " + ("regole" if v == "v1.2.0" else "volume e booklet")
    return CLASSE_PIATTAFORMA, "contenuto: piattaforma, piano o documentazione" if veri else "contenuto: solo registri di servizio (piattaforma)"
TITOLO_V100 = "v1.0.0 · Base iniziale"
RE_NODO_CORPO = re.compile(r"^\s*Nodo:\s*(R-\d{3,4})\s*$", re.MULTILINE)
RE_NODO_TITOLO = re.compile(r"^\s*(R-\d{3,4})\b")
RE_VERSIONE = re.compile(r"^v\d+\.\d+\.\d+$")


def gh(*args: str, ingresso: str | None = None) -> str:
    try:
        return _gh.esegui(*args, ingresso=ingresso, timeout=120)
    except _gh.GhError as e:
        raise SystemExit(f"gh {' '.join(args[:2])}: {e}") from e


def milestone_dei_nodi(testo: str) -> dict[str, str]:
    """id nodo → primo token del campo `Milestone:` (versione, continuo, da-collocare)."""
    sys.path.insert(0, str(RADICE / "scripts"))
    import piano_ripresa as pr  # noqa: PLC0415

    out: dict[str, str] = {}
    for p in pr.leggi(testo):
        v = p["campi"].get("Milestone", "").split("·")[0].strip()
        if v:
            out[p["id"]] = v
    return out


def nodi_della_pr(titolo: str, corpo: str) -> list[str]:
    trovati = list(dict.fromkeys(RE_NODO_CORPO.findall(corpo or "")))
    if not trovati:
        m = RE_NODO_TITOLO.match(titolo or "")
        if m:
            trovati = [m.group(1)]
    return trovati


def decidi(pr: dict, nodi: dict[str, str]) -> tuple[str | None, str]:
    """(versione o None, regola o motivo). `versione` è il prefisso della milestone, es. v1.2.0."""
    if pr.get("milestone"):
        return None, "già assegnata"
    unita = (pr.get("merged_at") or "")[:10]
    if pr.get("state") == "closed" and not unita:
        return None, "chiusa senza unire"
    if unita and unita < FINE_V100:
        return "v1.0.0", "unita prima del 23/10"
    if unita and unita <= FINE_V110:
        return "v1.1.0", "unita tra il 23/10 e il 5/12"
    ids = nodi_della_pr(pr.get("title", ""), pr.get("body", ""))
    noti = dict(pr.get("nodi_testa") or {})
    noti.update(nodi)
    versioni = {noti[i] for i in ids if RE_VERSIONE.match(noti.get(i) or "")}
    if len(versioni) > 1:
        return None, f"elenco: nodi su versioni diverse ({', '.join(sorted(versioni))})"
    if versioni:
        return versioni.pop(), f"nodo {','.join(ids)}"
    # Nessuna versione dal nodo: la milestone è il rilascio che contiene la PR.
    if unita and unita <= FINE_LINEA_V11:
        return "v1.1.0", "unita il 6-7/12, nella linea 1.1 (tag v1.1.1 e v1.1.2): senza versione dal nodo"
    motivo = ("senza nodo" if not ids else
              f"nodo {','.join(ids)} è {'/'.join(sorted({noti.get(i) or 'non nel piano' for i in ids}))}")
    v, perche = versione_dal_contenuto(pr.get("file") or [])
    return v, f"{'unita dopo il 7/12' if unita else 'aperta'}: {motivo}; {perche}"


def titoli_milestone() -> dict[str, tuple[int, str]]:
    """prefisso versione → (numero, titolo completo)."""
    out = {}
    for m in [m for blocco in json.loads(gh("api", "--paginate", "--slurp", "repos/{owner}/{repo}/milestones?state=all&per_page=100")) for m in blocco]:
        out[m["title"].split(" ")[0]] = (m["number"], m["title"])
    return out


def tutte_le_pr() -> list[dict]:
    pr = []
    for s in ("closed", "open"):
        for blocco in json.loads(gh("api", "--paginate", "--slurp", f"repos/{{owner}}/{{repo}}/pulls?state={s}&per_page=100")):
            pr += blocco
    return [{"number": p["number"], "state": p["state"], "merged_at": p["merged_at"], "draft": p["draft"],
             "milestone": (p["milestone"] or {}).get("title", ""), "title": p["title"], "body": p["body"] or ""} for p in pr]


RE_BLOCCO = re.compile(r"\n*<!-- piano:inizio -->.*?<!-- piano:fine -->", re.DOTALL)


def blocco_avanzamento(voce: dict) -> str:
    righe = []
    if voce["nodi"]:
        righe.append(f"Piano di ripresa: {voce['fatti']} nodi fatti su {voce['nodi']} ({str(voce['avanzamento']).replace('.', ',')}%).")
    else:
        righe.append("Piano di ripresa: nessun nodo dichiarato per questa milestone.")
    if voce.get("criteri_veri") is not None:
        righe.append(f"Prontezza al rilascio: {voce['criteri_veri']} criteri d'uscita veri su {voce['criteri']} ({voce['stato']}).")
    righe.append("Misure: `python3 scripts/piano_ripresa.py --milestone --stati FILE` (ADR-0190).")
    return "<!-- piano:inizio -->\n" + "\n".join(righe) + "\n<!-- piano:fine -->"


def descrizioni(stati_file: str | None, scrivi: bool) -> int:
    sys.path.insert(0, str(RADICE / "scripts"))
    import piano_ripresa as pr  # noqa: PLC0415

    punti = pr.leggi(PIANO.read_text(encoding="utf-8"))
    versioni = pr.versioni_milestone(RADICE)
    if versioni is None:
        print("manca plans/milestone.json", file=sys.stderr)
        return 2
    stati = None
    if stati_file:
        dati = json.loads(Path(stati_file).read_text(encoding="utf-8"))
        stati = {f"v{x['versione']}": {"stato": x["stato"], "criteri": len(x["criteri"]),
                                       "criteri_veri": sum(1 for c in x["criteri"] if c["vero"])} for x in dati["milestone"]}
    voci = pr.riepilogo_milestone(punti, versioni, stati)["milestone"]
    cambiate = 0
    for m in json.loads(gh("api", "--paginate", "--slurp", "repos/{owner}/{repo}/milestones?state=all&per_page=100")):
        for x in m:
            v = x["title"].split(" ")[0]
            if v not in voci:
                continue
            vecchia = x.get("description") or ""
            nuova = RE_BLOCCO.sub("", vecchia).rstrip() + "\n\n" + blocco_avanzamento(voci[v])
            if nuova == vecchia:
                continue
            cambiate += 1
            print(f"{v}: {voci[v]['fatti']}/{voci[v]['nodi']} nodi" + ("" if scrivi else " (prova)"))
            if scrivi:
                gh("api", "-X", "PATCH", f"repos/{{owner}}/{{repo}}/milestones/{x['number']}", "-f", f"description={nuova}")
    print(f"descrizioni cambiate: {cambiate}")
    return 0


def assicura_v100(ms: dict[str, tuple[int, str]], scrivi: bool) -> None:
    if "v1.0.0" in ms or not scrivi:
        return
    out = gh("api", "-X", "POST", "repos/{owner}/{repo}/milestones", "-f", f"title={TITOLO_V100}", "-f", "state=closed",
             "-f", "description=Le PR unite prima del tag v1.0.0 (2026-10-23). Chiusa: il lavoro è fatto e non cresce (ADR-0190).")
    n = json.loads(out)
    ms["v1.0.0"] = (n["number"], n["title"])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--prova", action="store_true", help="prova a secco, non scrive")
    ap.add_argument("--scrivi", action="store_true", help="PATCH delle milestone, a lotti")
    ap.add_argument("--tsv", help="dove scrivere il TSV della prova")
    ap.add_argument("--da", type=int, default=0)
    ap.add_argument("--a", type=int, default=10**9)
    ap.add_argument("--pr", type=int, help="una PR sola")
    ap.add_argument("--descrizioni", action="store_true", help="avanzamento del piano nella descrizione delle milestone")
    ap.add_argument("--stati", help="uscita di milestone_pronte.py --json, per --descrizioni")
    a = ap.parse_args()
    if a.descrizioni:
        return descrizioni(a.stati, scrivi=not a.prova)
    if not (a.prova or a.scrivi or a.pr):
        ap.error("serve --prova, --scrivi, --pr N o --descrizioni")
    try:
        nodi = milestone_dei_nodi(PIANO.read_text(encoding="utf-8"))
    except OSError as e:
        print(f"piano illeggibile: {e}", file=sys.stderr)
        return 2
    ms = titoli_milestone()
    if a.pr:
        p = json.loads(gh("api", f"repos/{{owner}}/{{repo}}/pulls/{a.pr}"))
        lista = [{"number": p["number"], "state": p["state"], "merged_at": p["merged_at"], "draft": p["draft"],
                  "milestone": (p["milestone"] or {}).get("title", ""), "title": p["title"], "body": p["body"] or ""}]
        a.scrivi = True
    else:
        lista = tutte_le_pr()
    for p in lista:
        if p["state"] == "open" and not p["milestone"]:
            ids = nodi_della_pr(p["title"], p["body"])
            if any(i not in nodi for i in ids):
                try:
                    sha = json.loads(gh("api", f"repos/{{owner}}/{{repo}}/pulls/{p['number']}"))["head"]["sha"]
                    testa = gh("api", f"repos/{{owner}}/{{repo}}/contents/plans/PIANO-RIPRESA-ORCHESTRATA.md?ref={sha}", "-H", "Accept: application/vnd.github.raw")
                    p["nodi_testa"] = milestone_dei_nodi(testa)
                except (SystemExit, OSError):
                    pass
    for p in lista:  # i file servono solo a chi non ha una versione dal nodo
        regola = decidi(p, nodi)[1]
        if regola.startswith(("unita dopo il 7/12", "aperta")):
            blocchi = json.loads(gh("api", "--paginate", "--slurp", f"repos/{{owner}}/{{repo}}/pulls/{p['number']}/files?per_page=100"))
            p["file"] = [f["filename"] for blocco in blocchi for f in blocco]
    righe, da_scrivere = [], []
    for p in sorted(lista, key=lambda x: x["number"]):
        v, regola = decidi(p, nodi)
        titolo = ms[v][1] if v and v in ms else ("" if not v else f"{v} · (manca la milestone)")
        righe.append((p["number"], "unita" if p["merged_at"] else p["state"], titolo or "-", regola))
        if v and (v in ms or v == "v1.0.0") and a.da <= p["number"] <= a.a:
            da_scrivere.append((p["number"], v))
    if a.tsv:
        Path(a.tsv).write_text("numero\tstato\tmilestone\tregola\n" + "".join("\t".join(map(str, r)) + "\n" for r in righe), encoding="utf-8")
    elenco = [r for r in righe if r[3].startswith("elenco")]
    print(f"PR lette: {len(lista)}; da assegnare: {len(da_scrivere)}; per Jfs (elenco): {len(elenco)}")
    for r in elenco if a.pr else []:
        print(f"#{r[0]}: {r[3]}")
    if a.scrivi:
        assicura_v100(ms, True)
        for numero, v in da_scrivere:
            gh("api", "-X", "PATCH", f"repos/{{owner}}/{{repo}}/issues/{numero}", "-F", f"milestone={ms[v][0]}")
            print(f"#{numero} → {ms[v][1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
