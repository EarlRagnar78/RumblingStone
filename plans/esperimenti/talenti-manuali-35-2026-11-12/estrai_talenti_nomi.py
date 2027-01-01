#!/usr/bin/env python3
"""estrai_talenti_nomi.py — i talenti 3.5 che mancavano per nome (R-404–R-406).

Chi manca lo dice il conto di R-292 (`conta_per_nome.py`): le voci 3.5 della lista dei
talenti di dnd.arkalseif.info il cui nome non sta fra i talenti dell'SRD o di
`talenti_manuali.toml`, per le edizioni di `EDIZIONI`. Si prendono solo nome, manuale,
pagina e i requisiti fatti di numeri e nomi (caratteristiche, BAB, livelli, gradi,
talenti, capacità note). Il requisito a parole si **conta** (`altri`), non si copia; la
pagina che non scrive requisiti dà `non_scritti`, che non vuol dire «nessun requisito».
Di Unearthed Arcana entra il solo nome (`solo_nome`).
Ogni riga porta `fonti` e `stato`: la sola copia del sito è «da confermare»
(`riscontri.py`, con l'indice di Crystal Keep, e PCGen se gli si dà il clone).

Uso:
  python3 -I estrai_talenti_nomi.py scarica LISTE_DIR PAGINE_DIR
  python3 -I estrai_talenti_nomi.py LISTE_DIR PAGINE_DIR [--pcgen CLONE] [--check]
  python3 -I estrai_talenti_nomi.py riconferma --pcgen CLONE [--check]

`confermati_pcgen` elenca i requisiti che i tag PRE di PCGen scrivono uguali: solo
quelli possono fare una violazione. `riconferma` lo rifà sul file che c'è.
"""
from __future__ import annotations

import html
import importlib.util
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

QUI = Path(__file__).resolve().parent
ROOT = QUI.parents[2]
DATI = ROOT / "sistemi" / "dnd35" / "dati"
ESCE = DATI / "talenti_nomi.toml"
SITO = "https://dnd.arkalseif.info/feats/"
#: i gruppi di manuali già entrati, un nodo per volta
EDIZIONI = ("forgotten-realms-35--4", "dragonlance--9", "eberron-35--3", "supplementals-35--5")
#: manuali di cui entra il solo nome (R-406)
SOLO_NOME = {"Unearthed Arcana"}
CLASSI = {"barbarian", "bard", "cleric", "druid", "fighter", "monk", "paladin", "ranger", "rogue",
          "sorcerer", "wizard", "character"}


def _carica(nome: str, file: Path):
    spec = importlib.util.spec_from_file_location(nome, file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


RS = _carica("riscontri", QUI.parent / "incantesimi-35-2026-11-12" / "riscontri.py")
E = _carica("estrai_talenti", QUI.parent / "regole-complete-2026-11-10" / "estrai_talenti.py")
D = _carica("estrai_dndtools", QUI / "estrai_dndtools.py")


def _conta():
    return _carica("conta_per_nome", QUI.parent / "r292-oltre-srd-nomi" / "conta_per_nome.py")


def leggi_pagina(t: str, noti: "dict[str, str]") -> dict:
    """La pagina del manuale e i requisiti fatti di numeri e nomi."""
    out: dict = {}
    m = re.search(r'rulebooks/[^"]*"[^>]*>[^<]*</a>,\s*p\.\s*(\d+)', t)
    if m:
        out["pagina"] = int(m.group(1))
    blocco = re.search(r"<h4>Prerequisites?</h4>\s*<p>(.*?)</p>", t, re.S)
    testo = blocco.group(1) if blocco else ""
    abilita = {html.unescape(x).strip().lower() for x in re.findall(r'/skills/[^"]*">([^<]*)</a>', testo)}
    testo = re.sub(r"\(\s*<abbr[^>]*>.*?</abbr>\s*\)", "", testo, flags=re.S)
    testo = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", testo)))
    testo = re.sub(r"\s+,", ",", testo).strip(" .,")
    if not testo:
        return {**out, "non_scritti": True}
    for da, a in D.ALIAS:
        testo = re.sub(da, a, testo, flags=re.I)
    p = E.prerequisiti(testo, noti)
    altri = len(p.pop("altro"))
    for chiave, ammessi in (("classe", CLASSI), ("gradi", abilita)):
        altri += sum(k not in ammessi for k in p[chiave])
        p[chiave] = {k: v for k, v in p[chiave].items() if k in ammessi}
    p["talenti"] = list(dict.fromkeys(p["talenti"]))
    out.update({k: v for k, v in p.items() if v})
    if altri:
        out["altri"] = altri
    return out


def indice(cartella: Path) -> "dict[tuple[str, str, str], str]":
    """(nome, edizione, manuale) → percorso della pagina del talento, dalle pagine della lista."""
    out: dict = {}
    for f in sorted(cartella.glob("feats.*.html")):
        for riga in re.findall(r"<tr>\s*(.*?)</tr>", f.read_text(encoding="utf-8", errors="replace"), re.S):
            celle = re.findall(r"<td[^>]*>(.*?)</td>", riga, re.S)
            if len(celle) < 2:
                continue
            nome = html.unescape(re.sub(r"<[^>]+>", "", celle[0])).strip()
            pagina = re.search(r'href="([^"]+)"', celle[0])
            libro = re.search(r'href="[^"]*rulebooks/([^/"]+)/[^/"]+/[^"]*"[^>]*>([^<]*)', riga)
            if pagina and libro:
                nome = _conta().REFUSI.get(nome, nome)
                out.setdefault((nome, libro.group(1), html.unescape(libro.group(2)).strip()), pagina.group(1))
    return out


def repo() -> "dict[str, str]":
    """{chiave: nome} dei talenti che il repo ha già, senza il file che si genera qui."""
    c = _conta()
    return {c.norm(n): n for f, t in (("talenti.toml", "talenti"), ("talenti_manuali.toml", "talenti_manuali"))
            for n in c._toml(f)[t]}


def mancanti(cartella: Path) -> "list[tuple[str, str, str]]":
    """(nome, manuale, percorso) di ogni voce dei gruppi entrati che il repo non nomina."""
    c, gia, dove = _conta(), repo(), indice(cartella)
    return [(nome, libro, dove[(nome, ed, libro)]) for nome, ed, libro in c.voci(cartella, "feats")
            if ed in EDIZIONI and c.norm(nome) not in gia]


def _file(pagine: Path, percorso: str) -> Path:
    return pagine / (percorso.removesuffix("/index.html").replace("/", "__") + ".html")


def da_pcgen(clone: Path) -> "dict[str, list]":
    """Nome normalizzato → [(manuale, pagina o None)] dai file *feat*.lst dei manuali Wizards di PCGen."""
    norm = _conta().norm
    out: dict = {}
    for f in sorted((clone / "data" / "35e" / "wizards_of_the_coast").rglob("*.lst")):
        if "feat" not in f.name.lower():
            continue
        libro = f.parent.name.replace("_", " ").title()
        for riga in f.read_text(encoding="utf-8", errors="replace").splitlines():
            if not riga.strip() or riga.startswith(("#", "SOURCE")):
                continue
            nome = re.sub(r"\.(MOD|COPY=.*)$", "", riga.split("\t")[0].strip()).split("|")[-1]
            p = re.search(r"\tSOURCEPAGE:(?:[Pp]+\.?\s*)?(\d+)", riga)
            voce = out.setdefault(norm(nome), {})
            voce[libro] = voce.get(libro) or (int(p.group(1)) if p else None)
    return {k: sorted(v.items()) for k, v in out.items()}


def pre_pcgen(clone: Path) -> "dict[str, set]":
    """Nome normalizzato → i tag PRE che PCGen scrive sul talento."""
    norm = _conta().norm
    out: dict = {}
    for f in sorted((clone / "data" / "35e" / "wizards_of_the_coast").rglob("*.lst")):
        if "feat" not in f.name.lower():
            continue
        for riga in f.read_text(encoding="utf-8", errors="replace").splitlines():
            if not riga.strip() or riga.startswith(("#", "SOURCE")):
                continue
            nome = re.sub(r"\.(MOD|COPY=.*)$", "", riga.split("\t")[0].strip()).split("|")[-1]
            out.setdefault(norm(nome), set()).update(c.strip() for c in riga.split("\t") if c.startswith("PRE"))
    return out


_CAR_PCGEN = {"For": "STR", "Des": "DEX", "Cos": "CON", "Int": "INT", "Sag": "WIS", "Car": "CHA"}


def confermati(numeri: dict, pre: "set[str]") -> "list[str]":
    """Le chiavi dei requisiti che PCGen scrive uguali, voce per voce: solo quelle
    possono fare una violazione (le altre vengono dal solo sito)."""
    tag = {x.lower() for x in pre}

    def c_e(*forme: str) -> bool:
        return any(f.lower() in tag for f in forme)
    prove = {
        "car": lambda v: all(c_e(f"PRESTAT:1,{_CAR_PCGEN.get(c, c)}={n}") for c, n in v.items()),
        "bab": lambda v: c_e(f"PREATT:{v}"),
        "lic": lambda v: c_e(*(f"PRECLASS:1,SPELLCASTER{t}={v}" for t in ("", ".Arcane", ".Divine"))),
        "classe": lambda v: all(c_e(f"PRECLASS:1,{c}={n}") for c, n in v.items()),
        "gradi": lambda v: all(c_e(f"PRESKILL:1,{a}={n}") for a, n in v.items()),
        "talenti": lambda v: all(c_e(f"PREABILITY:1,CATEGORY=FEAT,{t}") for t in v),
    }
    return [k for k, prova in prove.items() if numeri.get(k) and prova(numeri[k])]


def riconferma(clone: Path) -> str:
    """Il file che c'è, con `confermati_pcgen` rifatto dal clone: non servono le pagine del sito."""
    voci = tomllib.loads(ESCE.read_text(encoding="utf-8"))["talenti_nomi"]
    pre, norm = pre_pcgen(clone), _conta().norm
    if not pre:
        raise SystemExit(f"{clone}: nessun file dei talenti di PCGen, non riscrivo le conferme")
    for nome, v in voci.items():
        v["libro"] = v["libro"].removeprefix("3.5 ")
        v["confermati_pcgen"] = confermati(v, pre.get(norm(nome), set()))
    return scrivi(voci)


def raccogli(cartella: Path, pagine: Path, clone: "Path | None") -> "dict[str, dict]":
    norm = _conta().norm
    mancano = mancanti(cartella)
    noti = {E._k(n): n for n in list(repo().values()) + [n.replace("’", "'") for n, _, _ in indice_nomi(cartella)]}
    pc = da_pcgen(clone) if clone else {}
    pre = pre_pcgen(clone) if clone else {}
    riscontri = RS.carica().get("talenti", {})
    out: dict = {}
    for nome, libro, percorso in mancano:
        f = _file(pagine, percorso)
        if not f.exists() or not f.stat().st_size:
            raise SystemExit(f"manca la pagina del talento: {f.name} (lancia «scarica»)")
        numeri = leggi_pagina(f.read_text(encoding="utf-8", errors="replace"), noti)
        stampata = numeri.pop("pagina", None)
        if libro in SOLO_NOME:
            numeri = {"solo_nome": True}
        pulito = nome.replace("’", "'")
        v = out.setdefault(norm(nome), {"nome": pulito, "libro": libro, "fonti": [],
                                        **{k: x for k, x in numeri.items()}})
        if v.get("talenti"):
            v["talenti"] = [x for x in v["talenti"] if x != pulito]
        v["fonti"].append(RS.fonte("arkalseif", libro, stampata))
    for k, v in out.items():
        v["fonti"] += [RS.fonte("pcgen", m, p) for m, p in pc.get(k, [])]
        v["fonti"] += riscontri.get(v["nome"], [])
        v["confermati_pcgen"] = confermati(v, pre.get(k, set()))
    return {v.pop("nome"): v for v in out.values()}


def indice_nomi(cartella: Path) -> "list[tuple[str, str, str]]":
    """Tutte le voci 3.5 della lista: servono a riconoscere i talenti dentro i requisiti."""
    c = _conta()
    return [v for v in c.voci(cartella, "feats") if v[1] in c.EDIZIONI_35]


ORDINE = ("car", "bab", "lic", "classe", "gradi", "talenti", "capacita", "altri", "non_scritti", "solo_nome",
          "confermati_pcgen")


def _toml(x) -> str:
    if isinstance(x, dict):
        return "{ " + ", ".join(f"{json.dumps(k, ensure_ascii=False)} = {_toml(v)}" for k, v in sorted(x.items())) + " }"
    return json.dumps(x, ensure_ascii=False)


def pulisci(voci: dict) -> dict:
    """Nomi senza caratteri di controllo (li porta la lista del sito) e talenti richiesti scritti
    come la voce che li dichiara: il confronto con la scheda è alla lettera."""
    voci = {re.sub(r"[\x00-\x1f\x7f]", "", n): v for n, v in voci.items()}
    c = _conta()
    norm, gia = c.norm, repo()
    for sbagliato, giusto in c.REFUSI.items():
        v = voci.pop(sbagliato, None)
        if v is None or norm(giusto) in gia:
            continue
        if giusto in voci:
            voci[giusto]["fonti"] += [f for f in v["fonti"] if f not in voci[giusto]["fonti"]]
        else:
            voci[giusto] = v
    nomi = {norm(n): n for n in [*gia.values(), *voci]}
    for v in voci.values():
        if v.get("talenti"):
            v["talenti"] = list(dict.fromkeys(nomi.get(norm(t), t) for t in v["talenti"]))
    return voci


def scrivi(voci: dict) -> str:
    voci = pulisci(voci)
    dubbi = sum(RS.stato(v["fonti"]) == RS.DA_CONFERMARE for v in voci.values())
    righe = ["# sistemi/dnd35/dati/talenti_nomi.toml — talenti 3.5 che mancavano per nome (R-404–R-406)",
             "# Generato da plans/esperimenti/talenti-manuali-35-2026-11-12/estrai_talenti_nomi.py. Non si scrive a mano.",
             "# Solo nome, manuale, pagina e requisiti fatti di numeri e nomi; mai il testo (ADR-0126).",
             "# `altri` = quanti requisiti a parole restano sul manuale; `non_scritti` = la fonte non ne scrive.",
             f"# {len(voci)} talenti: {len(voci) - dubbi} confermati da due fonti, {dubbi} solo da "
             f"dnd.arkalseif.info (fonte secondaria, da confermare)."]
    for nome in sorted(voci):
        v = voci[nome]
        righe += ["", f"[talenti_nomi.{json.dumps(nome, ensure_ascii=False)}]",
                  f"libro = {_toml('3.5 ' + v['libro'])}"]
        righe += [f"{k} = {_toml(v[k])}" for k in ORDINE if v.get(k)]
        righe += [f"stato = {_toml(RS.stato(v['fonti']))}", f"fonti = {RS.toml_fonti(v['fonti'])}"]
    return "\n".join(righe) + "\n"


def _pubblica(dest: Path, testo: str) -> None:
    """Scrittura atomica: un'interruzione non lascia il file a metà."""
    temp = dest.with_name(dest.name + ".tmp")
    temp.write_text(testo, encoding="utf-8")
    temp.replace(dest)


def scarica(cartella: Path, pagine: Path) -> None:
    pagine.mkdir(parents=True, exist_ok=True)
    for _, _, percorso in mancanti(cartella):
        dest = _file(pagine, percorso)
        if "\\" in percorso or dest.resolve().parent != pagine.resolve():
            raise SystemExit(f"percorso fuori dalla cartella delle pagine: {percorso}")
        if not dest.exists() or not dest.stat().st_size:
            temp = dest.with_name(dest.name + ".parte")
            esito = subprocess.run(["curl", "-sSf", "--retry", "3", "-m", "60", "-o", str(temp), SITO + percorso],
                                   check=False)
            if esito.returncode:
                temp.unlink(missing_ok=True)
            else:
                temp.replace(dest)


def main(argv: "list[str]") -> int:
    argv = list(argv)
    clone = None
    if "--pcgen" in argv:
        i = argv.index("--pcgen")
        clone = Path(argv[i + 1])
        del argv[i:i + 2]
    args = [a for a in argv if not a.startswith("--")]
    if args == ["riconferma"] and clone:
        sys.path.insert(0, str(ROOT / "scripts"))
        import errata_srd  # ADR-0206: le errata sopra il testo generato
        testo = errata_srd.applica(riconferma(clone), "sistemi/dnd35/dati/talenti_nomi.toml")
        if "--check" in argv:
            return 0 if ESCE.read_text(encoding="utf-8") == testo else 1
        _pubblica(ESCE, testo)
        return 0
    if len(args) == 3 and args[0] == "scarica":
        scarica(Path(args[1]), Path(args[2]))
        return 0
    if len(args) != 2:
        print(__doc__)
        return 2
    sys.path.insert(0, str(ROOT / "scripts"))
    import errata_srd  # ADR-0206: le errata sopra il testo generato
    testo = errata_srd.applica(scrivi(raccogli(Path(args[0]), Path(args[1]), clone)),
                               "sistemi/dnd35/dati/talenti_nomi.toml")
    if "--check" in argv:
        ok = ESCE.exists() and ESCE.read_text(encoding="utf-8") == testo
        print("✓ aggiornato" if ok else "✗ da rigenerare")
        return 0 if ok else 1
    _pubblica(ESCE, testo)
    print(testo.splitlines()[4])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
