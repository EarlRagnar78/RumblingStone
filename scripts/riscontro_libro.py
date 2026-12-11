#!/usr/bin/env python3
"""riscontro_libro.py — confronta le schede RHoD del Bestiario col libro acquistato (R-228).

Scopo
  Il libro di Jfs (copia personale, con filigrana) ha il livello di testo: si legge
  senza OCR. Questo strumento lo apre **in memoria**, prende i blocchi delle
  appendici (nome, GS, razza e classi, CA, pf, TS, velocità, caratteristiche) e li
  confronta con la scheda indicata da `sistemi/dnd35/dati/libro_rhod.toml`.

Che cosa esce, e che cosa mai
  Il libro NON entra nel repo: né file, né testo, né immagini, né estratti. Nel
  repo vanno solo l'esito (`torna`, `potenziato`, `scarto`), la pagina e la
  ricetta («libro: hobgoblin warrior 2 → scheda: warrior 3»). I numeri del libro non
  si stampano, salvo `--mostra` (solo in locale, mai in un log di CI). Il testo
  estratto non si scrive su disco.

  Esiti per campo
    torna       scheda e libro dicono la stessa cosa
    potenziato  la scheda ha più livelli del libro: il numero cambia per regola, la
                scheda è la versione potenziata di quel blocco (regola del Bestiario:
                base + livelli, mai un'eccezione)
    regola      la CA diversa dal libro a parità di Destrezza, con le voci elencate nella scheda
                (armatura, scudo, oggetti, classe): `verifica_scheda` ne controlla la somma
    scarto      stesso numero di livelli, numero diverso: va guardato

Uso
  python3 scripts/riscontro_libro.py                 # confronta tutte le schede registrate
  python3 scripts/riscontro_libro.py --mostra        # con i numeri (solo in locale)
  python3 scripts/riscontro_libro.py --scrivi        # aggiorna esiti e ricetta nel registro
  python3 scripts/riscontro_libro.py --elenco        # i blocchi trovati nel libro, senza numeri
  RHOD_PDF=/percorso/al.pdf python3 scripts/riscontro_libro.py

  Senza il PDF (CI) lo strumento esce 0 e dice che non c'è: la CI legge solo il registro.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import tomllib
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRO = ROOT / "sistemi" / "dnd35" / "dati" / "libro_rhod.toml"
PDF_PREDEFINITO = Path("/mnt/project-files/WotC-RedHandDoom.pdf")
#: pagina stampata = indice del PDF − 5 (il libro conta dalla copertina; verificato sui
#: rimandi «(see page N)» dei blocchi: i Goblin Worg Riders a p. 119, i Doom Fist Monks a p. 118)
SCARTO_PAGINE = 5

CARATTERISTICHE = (("str", "For"), ("dex", "Des"), ("con", "Cos"), ("int", "Int"), ("wis", "Sag"), ("cha", "Car"))
#: classi nei due nomi: l'inglese del libro, l'italiano delle schede
CLASSI = {
    "barbarian": "barbaro", "bard": "bardo", "cleric": "chierico", "druid": "druido", "fighter": "guerriero",
    "monk": "monaco", "paladin": "paladino", "ranger": "ranger", "rogue": "ladro", "sorcerer": "stregone",
    "wizard": "mago", "warrior": "combattente", "commoner": "popolano", "expert": "esperto", "adept": "adepto",
    "aristocrat": "aristocratico",
}
#: le sinonimie che le schede usano per la stessa classe
SINONIMI_IT = {"guerriero": "fighter", "warrior": "warrior", "combattente": "warrior", "popolano": "commoner",
               "esperto": "expert", "stregone": "sorcerer", "ladro": "rogue", "barbaro": "barbarian",
               "bardo": "bard", "chierico": "cleric", "druido": "druid", "monaco": "monk", "mago": "wizard",
               "adepto": "adept", "aristocratico": "aristocrat"}


# ───────────────────────── il libro, in memoria ─────────────────────────

def blocchi(pdf: Path) -> "dict[str, dict]":
    """I blocchi «Nome / CR n / …» delle appendici. Solo in memoria: niente va su disco."""
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        import pymupdf
    out: "dict[str, dict]" = {}
    with pymupdf.open(str(pdf)) as d:
        for i, p in enumerate(d):
            t = "\n".join(b[4] for b in p.get_text("blocks") if b[6] == 0)
            ms = list(re.finditer(r"^([A-Z][^\n]{2,60}?) ?\nCR (\d+(?:/\d+)?) ?\n", t, re.M))
            for k, m in enumerate(ms):
                fine = ms[k + 1].start() if k + 1 < len(ms) else len(t)
                out[m.group(1).strip()] = {"pagina": i - SCARTO_PAGINE, "gs": m.group(2),
                                            "campi": _campi(t[m.end():fine])}
    return out


def _campi(corpo: str) -> dict:
    c = re.sub(r"\s*\n\s*", " ", corpo)

    def g(p: str):
        m = re.search(p, c)
        return m.group(1) if m else None
    d = {"ca": g(r"\bAC (\d+)"), "pf": g(r"\bhp (\d+)"), "velocita": g(r"Speed (\d+) ft"), "dv": g(r"\((\d+) HD\)"),
         "tipo": g(r"^(.{0,120}?) (?:LE|LG|NE|NG|CE|CG|LN|CN|N) (?:Tiny|Small|Medium|Large|Huge|Gargantuan)")}
    for k, _ in CARATTERISTICHE:
        d[k] = g(rf"\b{k.capitalize()} (\d+)")
    d["taglia"] = g(r"\b(Tiny|Small|Medium|Large|Huge|Gargantuan|Colossal)\b")
    d["categoria"] = g(r"\b(?:Tiny|Small|Medium|Large|Huge|Gargantuan|Colossal) ([a-z]+(?: [a-z]+)?)(?: \(|\s+Init\b)")
    mischia = re.search(r"Melee (.*?) Base Atk", c)
    d["dadi"] = re.findall(r"\((\d+d\d+)", mischia.group(1)) if mischia else []
    return d


def classi_del_libro(tipo: "str | None") -> "dict[str, int]":
    """«Hobgoblin warrior 2», «Hobgoblin cleric 7/warpriest* 1» → {warrior: 2} / {cleric: 7, warpriest: 1}."""
    if not tipo:
        return {}
    out: "dict[str, int]" = {}
    tipo = re.split(r"\*+\s*See\b", tipo)[0]  # le note «*See Complete Divine page 74» non sono livelli
    for nome, n in re.findall(r"\b([a-z][a-z\- ]*?)\*{0,2} (\d+)(?:\b|\*)", tipo):
        out[nome.split()[-1]] = int(n)
    return out


# ───────────────────────── la scheda ─────────────────────────

def _statblocco(p: Path) -> str:
    m = re.search(r"```statblocco\n(.*?)```", p.read_text(encoding="utf-8"), re.S)
    return m.group(1) if m else ""


def campi_scheda(p: Path) -> dict:
    sb = _statblocco(p)

    def g(k: str):
        m = re.search(rf"^{k}:\s*(.*)$", sb, re.M)
        return m.group(1).strip() if m else None
    titolo = re.search(r"^# .*?\(([^)]*)\)", p.read_text(encoding="utf-8"), re.M)
    d = {"gs": g("gs"), "ca": g("ca"), "pf": g("pf"), "tipo": g("tipo") or (titolo.group(1) if titolo else None),
         "taglia": g("taglia"),
         "ca_dettaglio": g("ca-dettaglio")}
    att = re.search(r"^attacchi:\n((?:[ \t]+- .*\n?)+)", sb, re.M)
    d["dadi"] = re.findall(r"\((\d+d\d+)", att.group(1)) if att else []
    dadi = re.findall(r"(\d+)d\d+", g("pf-dado") or "")
    d["dv"] = str(sum(int(n) for n in dadi)) if dadi else None
    vel = g("velocita") or ""
    m = re.match(r"(\d+(?:[.,]\d+)?)\s*m\b", vel)
    d["velocita"] = str(round(float(m.group(1).replace(",", ".")) * 10 / 3)) if m else None
    attr = g("attributi") or ""
    for k, it in CARATTERISTICHE:
        m = re.search(rf"\b{it} (\d+)", attr)
        d[k] = m.group(1) if m else None
    return d


def classi_della_scheda(tipo: "str | None") -> "dict[str, int]":
    out: "dict[str, int]" = {}
    for nome, n in re.findall(r"\b([A-Za-zàèéìòù]+) (\d+)\b", tipo or ""):
        en = SINONIMI_IT.get(nome.lower()) or (nome.lower() if nome.lower() in CLASSI else None)
        if en:
            out[en] = out.get(en, 0) + int(n)
    return out


# ───────────────────────── danno e GS per ricetta ─────────────────────────

#: il grado di sfida che un modello aggiunge (SRD: mezzo-drago +2)
MODELLI_GS = {"half-dragon": 2}
_TAGLIE_EN = {"tiny": "tiny", "small": "small", "medium": "medium", "large": "large", "huge": "huge",
              "gargantuan": "gargantuan", "colossal": "colossal",
              "grande": "large", "enorme": "huge", "media": "medium", "piccola": "small"}


def _passi(taglia: "str | None") -> "int | None":
    from dmcore import danno as D
    return D.tabella("dnd35")["taglie"].get(_TAGLIE_EN.get((taglia or "").lower(), (taglia or "").lower()))


def _modello(tipo: "str | None") -> "str | None":
    return next((m for m in MODELLI_GS if m in (tipo or "").lower()), None)


#: la classe del libro che la scheda sostituisce con una più forte a pari livelli (SRD: popolano → combattente)
CLASSI_PIU_FORTI = {("commoner", "warrior")}


def _classe_piu_forte(lc: "dict[str, int]", sc: "dict[str, int]") -> bool:
    return bool(lc and sc) and sum(lc.values()) == sum(sc.values()) and any(
        (a, b) in CLASSI_PIU_FORTI for a in lc for b in sc if a not in sc and b not in lc)


def _voci_della_ca(dettaglio: "str | None") -> int:
    """Quanti bonus la parentesi del `ca-dettaglio` elenca («+2 Des, +7 corazza di bande +1»)."""
    m = re.search(r"\(([^)]*)\)", dettaglio or "")
    return len(re.findall(r"[+−-]\d+ ", m.group(1) + " ")) if m else 0


def gs_da_ricetta(libro: dict, scheda: dict) -> "float | None":
    """Il GS che la ricetta dà: GS del libro, +1 ogni 3 DV aggiunti (bestia magica), +1 se la taglia cresce
    oltre Grande, + il modello (SRD, «Improving Monsters»). None se non si può dire."""
    try:
        base = float(Fraction(libro["gs"]))
        dv_l, dv_s = int(libro["campi"]["dv"]), int(scheda["dv"])
    except (TypeError, ValueError):
        return None
    tipo_l = (libro["campi"].get("categoria") or "").lower()
    if "magical beast" not in tipo_l:
        return None
    p_l, p_s = _passi(libro["campi"].get("taglia")), _passi(scheda.get("taglia"))
    if p_l is None or p_s is None:
        return None
    gs = base + (dv_s - dv_l) // 3 + (1 if p_s > p_l and p_s >= 1 else 0)
    m = _modello(scheda.get("tipo"))
    return gs + (MODELLI_GS[m] if m else 0)


def danno_da_ricetta(libro: dict, scheda: dict) -> "str | None":
    """«torna» se i dadi dei colpi della scheda sono quelli del libro portati alla taglia della scheda
    (tabella «Increased Damage By Size»), più gli artigli del modello mezzo-drago (1d4 Media, scalati)."""
    from dmcore import danno as D
    p_l, p_s = _passi(libro["campi"].get("taglia")), _passi(scheda.get("taglia"))
    if p_l is None or p_s is None or not libro["campi"].get("dadi") or not scheda.get("dadi"):
        return None
    attesi = set()
    for d in libro["campi"]["dadi"]:
        x = D.dado_per_taglia(d, p_s - p_l)
        if x is None:
            return "scarto"
        attesi.add(x)
    if _modello(scheda.get("tipo")) == "half-dragon":
        artiglio = D.dado_per_taglia("1d4", p_s)
        if artiglio is None:
            return None
        attesi.add(artiglio)
    return "torna" if set(scheda["dadi"]) == attesi else "scarto"


# ───────────────────────── il confronto ─────────────────────────

def confronta(libro: dict, scheda: dict) -> "tuple[dict[str, str], str]":
    """(esiti per campo, ricetta). Gli esiti dicono solo torna/potenziato/scarto."""
    lc, sc = classi_del_libro(libro["campi"]["tipo"]), classi_della_scheda(scheda["tipo"])
    # livelli di classe dove ci sono, altrimenti i dadi vita (creature senza classe)
    if lc and sc:
        lib_liv, sch_liv = sum(lc.values()), sum(sc.values())
    else:
        lib_liv, sch_liv = int(libro["campi"]["dv"] or 0), int(scheda["dv"] or 0)
    potenziata = ((bool(lib_liv) and sch_liv > lib_liv) or _modello(scheda.get("tipo")) is not None
                  or _classe_piu_forte(lc, sc))
    esiti: "dict[str, str]" = {}

    def uno(campo: str, vero: "str | None", scritto: "str | None") -> None:
        if vero is None or scritto is None:
            esiti[campo] = "non_letto"
        elif vero == scritto:
            esiti[campo] = "torna"
        else:
            esiti[campo] = "potenziato" if potenziata else "scarto"
    for k, it in CARATTERISTICHE:
        uno(it.lower(), libro["campi"][k], scheda[k])
    uno("velocita", libro["campi"]["velocita"], scheda["velocita"])
    # la CA non cresce coi livelli: con la stessa Destrezza una CA diversa viene da armatura, scudo o
    # talenti e va guardata (scarto), non spiegata dal potenziamento
    ca_l, ca_s = libro["campi"]["ca"], scheda["ca"]
    if ca_l is None or ca_s is None:
        esiti["ca"] = "non_letto"
    elif ca_l == ca_s:
        esiti["ca"] = "torna"
    else:
        esiti["ca"] = ("potenziato" if (libro["campi"]["dex"] != scheda["dex"] or _modello(scheda.get("tipo")))
                       and potenziata else "scarto")
        # una CA diversa dal libro a parità di Destrezza va spiegata: se la scheda ne elenca le voci
        # (bonus per bonus, che `verifica_scheda` somma) la differenza viene da armatura, scudo, oggetti o
        # classe e l'esito è «regola», non «scarto»
        if esiti["ca"] == "scarto" and _voci_della_ca(scheda.get("ca_dettaglio")) >= 2:
            esiti["ca"] = "regola"
    if lib_liv and sch_liv:
        esiti["livelli"] = "torna" if (lc == sc if lc and sc else lib_liv == sch_liv) else (
            "potenziato" if potenziata else "scarto")
    gs_l, gs_s = libro["gs"], scheda["gs"]
    esiti["gs"] = "non_letto" if gs_s is None else ("torna" if gs_l == gs_s else "potenziato" if potenziata else "scarto")
    ricetta_gs = gs_da_ricetta(libro, scheda)
    if ricetta_gs is not None and gs_s is not None:
        esiti["gs"] = "torna" if float(ricetta_gs) == float(gs_s) else "scarto"
    esiti["danno"] = danno_da_ricetta(libro, scheda) or "non_letto"
    if lc and sc:
        ricetta = ("libro: " + ", ".join(f"{n} {v}" for n, v in lc.items())
                   + " → scheda: " + ", ".join(f"{n} {v}" for n, v in sc.items()))
        um = "livelli"
    else:
        ricetta = f"libro: {lib_liv or '?'} DV → scheda: {sch_liv or '?'} DV"
        um = "DV"
    if potenziata and sch_liv > lib_liv:
        ricetta += f" (+{sch_liv - lib_liv} {um})"
    return esiti, ricetta


def leggi_registro() -> dict:
    with REGISTRO.open("rb") as f:
        return tomllib.load(f).get("scheda", {})


def _scrivi_registro(voci: dict, testa: str) -> None:
    righe = [testa.rstrip(), ""]
    for file, v in voci.items():
        righe.append(f'[scheda."{file}"]')
        righe.append(f'libro = "{v["libro"]}"')
        righe.append(f'pagina = {v["pagina"]}')
        righe.append(f'ricetta = "{v["ricetta"]}"')
        righe.append("esito = { " + ", ".join(f'{k} = "{e}"' for k, e in v["esito"].items()) + " }")
        righe.append("")
    REGISTRO.write_text("\n".join(righe), encoding="utf-8")


def _testa_del_registro() -> str:
    t = REGISTRO.read_text(encoding="utf-8")
    return t.split("[scheda.", 1)[0]


def main(argv: "list[str] | None" = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf", type=Path, default=Path(os.environ.get("RHOD_PDF", PDF_PREDEFINITO)))
    ap.add_argument("--mostra", action="store_true", help="stampa anche i numeri del libro (solo in locale)")
    ap.add_argument("--scrivi", action="store_true", help="aggiorna esiti, pagina e ricetta nel registro")
    ap.add_argument("--elenco", action="store_true", help="i blocchi del libro (nome, GS, pagina), senza altri numeri")
    a = ap.parse_args(argv)
    if not a.pdf.exists():
        print(f"riscontro_libro: {a.pdf} non c'è: niente da confrontare (la CI legge solo il registro)")
        return 0
    libro = blocchi(a.pdf)
    if a.elenco:
        for n, b in libro.items():
            print(f"p.{b['pagina']:>3}  GS {b['gs']:<4} {n}")
        return 0
    voci, rc = {}, 0
    for file, v in leggi_registro().items():
        p = ROOT / file
        if v["libro"] not in libro or not p.exists():
            print(f"✗ {file}: blocco «{v['libro']}» o scheda non trovati")
            rc = 1
            continue
        b = libro[v["libro"]]
        esiti, ricetta = confronta(b, campi_scheda(p))
        voci[file] = {"libro": v["libro"], "pagina": b["pagina"], "ricetta": ricetta, "esito": esiti}
        riassunto = " ".join(f"{k}={e}" for k, e in esiti.items() if e != "torna")
        print(f"{Path(file).name:<46} p.{b['pagina']} {ricetta}  | non tornano: {riassunto or 'nessuno'}")
        if a.mostra:
            print(f"    libro {b['campi']}  GS {b['gs']}")
    if a.scrivi:
        _scrivi_registro(voci, _testa_del_registro())
        print(f"scritti {len(voci)} esiti in {REGISTRO.relative_to(ROOT)}")
    return rc


if __name__ == "__main__":
    sys.exit(main())
