#!/usr/bin/env python3
"""estrai_liste_dndtools.py — gli incantesimi 3.5 che PCGen e l'SRD non hanno, da srd.dndtools.org.

PCGen (`estrai_liste_manuali.py`) e l'SRD (`estrai_liste.py`) non coprono tutti gli
incantesimi dei manuali: la misura del 9/12/2026 (R-214) ne ha trovati 176 sul sito che
nessun dato del repo nomina. Qui si leggono le pagine degli incantesimi di dndtools e,
per ogni incantesimo che i dati non hanno già, si tengono **solo nome, scuola e livello
per classe** (decisione del DM, 2026-11-12: fonti non OGL nel repo solo come nomi e numeri).
Una sola fonte: PCGen non li ha, quindi non c'è il riscontro a due fonti di ADR-0126 D-D.

Uso:
  python3 -I estrai_liste_dndtools.py scarica CARTELLA        # le pagine degli incantesimi
  python3 -I estrai_liste_dndtools.py CARTELLA                # scrive il toml
  python3 -I estrai_liste_dndtools.py CARTELLA --check        # esce 1 se non aggiornato
"""
from __future__ import annotations

import html
import json
import re
import subprocess
import sys
import tomllib
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATI = ROOT / "sistemi" / "dnd35" / "dati"
ESCE = DATI / "liste_incantesimi_dndtools.toml"
BASE = "https://srd.dndtools.org/srd/magic/spells/spells/spells{}.html"
# Le pagine che il menu del sito dà ai manuali; la sitemap ne elenca solo undici.
# Manca `AllCore` di proposito: sono gli incantesimi dell'SRD, già nei dati, e le sue intestazioni
# («Evil», «Good», «Law») sono i gruppi di *Detect*, *Dispel* e *Protection from*, non incantesimi.
PAGINE = ("boed", "storm", "hob", "tom", "rotw", "drac", "mh", "phb2", "ph", "hoh",
          "frost", "sand", "dragonmagic", "city", "moi", "dotu", "lm", "lom", "rod", "ros", "rotd", "wol",
          "mm4", "mm5")

# Le nove pagine che il menu del sito dà ai manuali e che rispondono 404 (riprovate il 2026-12-18: tutte 404,
# nessuna nella sitemap). Per ciascuna: il libro e la seconda fonte. PCGen ha gli incantesimi di sette libri su
# nove (`estrai_liste_manuali.py`, già nei dati: 548 voci con lista di classe o dominio, 0 senza lista nei dati);
# non ha nessun file del Fiendish Codex I (`fc1`), che resta non misurato. `fc2` è il Fiendish Codex II (18 voci).
# Chiave: la sigla di dndtools; valore: (libro, voci di PCGen con lista, None se PCGen non ha il libro).
MANUALI_NON_RAGGIUNGIBILI = {
    "spellsca": ("Complete Arcane", 99), "cadv": ("Complete Adventurer", 70),
    "cc": ("Complete Champion", 52), "cdiv": ("Complete Divine", 131),
    "cmage": ("Complete Mage", 160), "cscou": ("Complete Scoundrel", 28),
    "cwar": ("Complete Warrior", 8), "fc1": ("Fiendish Codex I", None),
    "fc2": ("Fiendish Codex II", 18),
}

# Domini che i manuali 3.5 hanno e i dati no; le pagine li scrivono anche in prima posizione.
DOMINI_DEI_MANUALI = frozenset({"blackwater", "seafolk", "sky", "oneiromancy", "corrupt"})

# Come le pagine abbreviano le classi → il nome che i dati usano.
SIGLE = {
    "sorcerer/wizard": ("sorcerer", "wizard"), "sor/wiz": ("sorcerer", "wizard"),
    "wizard/sorcerer": ("sorcerer", "wizard"), "wiz/sor": ("sorcerer", "wizard"),
    "wiz": ("wizard",), "sor": ("sorcerer",), "clr": ("cleric",), "drd": ("druid",),
    "pal": ("paladin",), "rgr": ("ranger",), "wmg": ("warmage",),
}


class _Testo(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.pezzi: "list[str]" = []

    def handle_data(self, data: str) -> None:
        self.pezzi.append(data)


def _testo(h: str) -> str:
    p = _Testo()
    p.feed(h)
    return re.sub(r"\s+", " ", " ".join(p.pezzi)).strip()


def _chiave(nome: str) -> str:
    n = html.unescape(nome).lower().replace("’", "'")
    return re.sub(r"[^a-z0-9]+", " ", n).strip()


PICCOLE = {"of", "the", "and", "to", "in", "from", "for", "with", "on", "a", "an", "at", "by"}


def _titolo(maiuscolo: str) -> str:
    """«JUSTICE OF THE WYRM KING» → «Justice of the Wyrm King»."""
    parole = maiuscolo.lower().split()
    return " ".join(w if (i and w in PICCOLE) else w[:1].upper() + w[1:] for i, w in enumerate(parole))


def leggi_pagina(file: Path) -> "list[dict]":
    """Gli incantesimi di una pagina: nome, scuola, testo dei livelli."""
    t = file.read_text(encoding="utf-8", errors="replace")
    propri = {}
    for m in re.finditer(r'<a [^>]*href="#([^"]+)"[^>]*>([^<]+)</a>', t):
        propri.setdefault(_chiave(m.group(1)), _testo(m.group(2)))
    voci = []
    # due forme: `<h6><a id=… name=…>Nome</a></h6>` e `<h6><a name="NOME"></a>NOME</h6>`
    teste = list(re.finditer(r"<h6>\s*(<a [^>]*>.*?</h6>)", t, re.I | re.S))
    for k, m in enumerate(teste):
        fine = teste[k + 1].start() if k + 1 < len(teste) else len(t)
        corpo = t[m.end():fine]
        titolo = _testo(m.group(1))
        if not titolo:
            continue
        nome = propri.get(_chiave(titolo), "")
        if _chiave(nome) != _chiave(titolo):    # il sommario ha un refuso («Abj Justice of…»)
            nome = _titolo(titolo) if titolo.isupper() else titolo
        sc = re.search(r"<i>([^<]*)</i>", corpo)
        liv = re.search(r"Level\s*</b>\s*:?\s*(.*?)</span>", corpo, re.S)
        if not (sc and liv):
            continue
        scuola = re.match(r"\s*([A-Za-z]+)", sc.group(1))
        voci.append({"nome": nome, "scuola": scuola.group(1).lower() if scuola else "",
                     "livelli": _testo(liv.group(1))})
    return voci


def livelli_per_classe(testo: str, domini_noti: "set[str]" = frozenset()) -> "tuple[dict, dict]":
    """«Cleric 4, Incarnum 4, sorcerer/wizard 4» → ({cleric: 4, sorcerer: 4, wizard: 4},
    {incarnum: 4}). Le pagine scrivono i domini con l'iniziale maiuscola in mezzo all'elenco
    e le classi in minuscolo: un'etichetta non in prima posizione e maiuscola è un dominio;
    in prima posizione vale se un dominio noto."""
    classi: dict = {}
    domini: dict = {}
    voci = re.findall(r"([A-Za-z][A-Za-z/' -]*?)\s+(\d)(?=\s*(?:[,.;]|$))", testo)
    for k, (etichetta, liv) in enumerate(voci):
        e = etichetta.strip()
        chiave = e.lower()
        n = int(liv)
        if chiave in domini_noti or (k > 0 and e[:1].isupper() and chiave not in SIGLE):
            domini[chiave] = min(n, domini.get(chiave, 9))
            continue
        for classe in SIGLE.get(chiave, (chiave,)):
            classi[classe] = min(n, classi.get(classe, 9))
    return classi, domini


def domini_noti() -> "set[str]":
    out: set = set()
    for f in ("liste_incantesimi.toml", "liste_incantesimi_manuali.toml"):
        d = tomllib.loads((DATI / f).read_text(encoding="utf-8"))
        out.update(d.get("domini", {}))
        out.update(d.get("domini_manuali", {}))
    return out


def nomi_noti() -> "set[str]":
    noti: set = set()
    for f in ("liste_incantesimi.toml", "liste_incantesimi_manuali.toml"):
        d = tomllib.loads((DATI / f).read_text(encoding="utf-8"))
        for gruppo in ("liste", "liste_manuali", "domini", "domini_manuali"):
            for livelli in d.get(gruppo, {}).values():
                for voci in livelli.values():
                    noti.update(_chiave(n) for n in voci)
        noti.update(_chiave(n) for n in d.get("scuole", {}))
    return noti


def raccogli(cartella: Path) -> "tuple[dict, dict]":
    noti = nomi_noti()
    dom = domini_noti() | DOMINI_DEI_MANUALI
    nuovi: dict = {}
    conto = {"pagine": 0, "incantesimi": 0, "gia_noti": 0, "mancanti": 0, "senza_livello": 0}
    for p in PAGINE:
        f = cartella / f"spells{p}.html"
        if not f.exists():
            continue
        conto["pagine"] += 1
        for v in leggi_pagina(f):
            conto["incantesimi"] += 1
            k = _chiave(v["nome"])
            if k in noti:
                conto["gia_noti"] += 1
                continue
            classi, domini = livelli_per_classe(v["livelli"], dom)
            if k not in nuovi:
                conto["mancanti"] += 1
                nuovi[k] = {"nome": v["nome"], "scuola": v["scuola"], "classi": {}, "domini": {}}
            if not classi and not domini:
                conto["senza_livello"] += 1
            for gruppo, dati in (("classi", classi), ("domini", domini)):
                for c, n in dati.items():
                    nuovi[k][gruppo][c] = min(n, nuovi[k][gruppo].get(c, 9))
    return nuovi, conto


def scrivi(nuovi: dict, conto: dict) -> str:
    gruppi: dict = {"liste_dndtools": {}, "domini_dndtools": {}}
    scuole: dict = {}
    for v in nuovi.values():
        scuole[v["nome"]] = v["scuola"]
        for titolo, chiave in (("liste_dndtools", "classi"), ("domini_dndtools", "domini")):
            for c, n in v[chiave].items():
                gruppi[titolo].setdefault(c, {}).setdefault(str(n), []).append(v["nome"])
    righe = ["# sistemi/dnd35/dati/liste_incantesimi_dndtools.toml — incantesimi 3.5 che PCGen e l'SRD non hanno (R-214)",
             "# Generato da plans/esperimenti/incantesimi-35-2026-11-12/estrai_liste_dndtools.py dalle pagine degli",
             "# incantesimi di srd.dndtools.org. Solo nome, scuola e livello per classe o dominio. Non si scrive a mano.",
             "# Una sola fonte: PCGen non ha questi incantesimi, quindi manca il riscontro a due fonti (ADR-0126 D-D).",
             f"# {len(nuovi)} incantesimi, {len(gruppi['liste_dndtools'])} classi, {len(gruppi['domini_dndtools'])} domini; "
             f"{conto['senza_livello']} senza un livello per classe o dominio."]
    for titolo, gruppo in gruppi.items():
        for classe in sorted(gruppo):
            righe += ["", f"[{titolo}.{json.dumps(classe, ensure_ascii=False)}]"]
            for liv in sorted(gruppo[classe]):
                voci = ", ".join(json.dumps(n, ensure_ascii=False) for n in sorted(gruppo[classe][liv]))
                righe.append(f'"{liv}" = [{voci}]')
    righe += ["", "[scuole_dndtools]"]
    for nome in sorted(scuole):
        if scuole[nome]:
            righe.append(f"{json.dumps(nome, ensure_ascii=False)} = {json.dumps(scuole[nome])}")
    return "\n".join(righe) + "\n"


def scarica(cartella: Path) -> None:
    cartella.mkdir(parents=True, exist_ok=True)
    for p in PAGINE:
        dest = cartella / f"spells{p}.html"
        if not dest.exists() or not dest.stat().st_size:
            subprocess.run(["curl", "-sS", "-m", "60", "-o", str(dest), BASE.format(p)], check=False)


def main(argv: "list[str]") -> int:
    if not argv:
        print(__doc__)
        return 2
    if argv[0] == "scarica":
        scarica(Path(argv[1]))
        return 0
    nuovi, conto = raccogli(Path(argv[0]))
    testo = scrivi(nuovi, conto)
    if "--check" in argv:
        ok = ESCE.exists() and ESCE.read_text(encoding="utf-8") == testo
        print("liste_incantesimi_dndtools.toml", "aggiornato" if ok else "DA RIGENERARE")
        return 0 if ok else 1
    ESCE.write_text(testo, encoding="utf-8")
    print(json.dumps(conto, ensure_ascii=False))
    print(f"{len(nuovi)} incantesimi → {ESCE.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
