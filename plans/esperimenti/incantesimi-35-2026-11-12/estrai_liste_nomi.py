#!/usr/bin/env python3
"""estrai_liste_nomi.py — gli incantesimi 3.5 che mancavano per nome (R-402).

Chi manca lo dice il conto di R-292 (`conta_per_nome.py`): le voci 3.5 della lista di
dnd.arkalseif.info (copia statica di D&D Tools, aperta dal DM, ADR-0126 addendum del
19/11/2026) il cui nome non sta nelle liste dell'SRD, di PCGen o di srd.dndtools.org.
Per ognuna si tengono **solo** nome, manuale, scuola e livello per classe o dominio:
mai il testo. Il livello di classe di PCGen, dove c'è senza condizioni, vince su quello
del sito; `fonte` dice se PCGen ha l'incantesimo (`pcgen+arkalseif`) o se la fonte è una sola.

Restano fuori dalle liste, ma dichiarati in `voci_nomi`: gli incantesimi senza livello, i
livelli dati da un talento iniziatico («Initiate of …»: è una condizione, come in
`estrai_liste_manuali.py`) e le classi che nessun altro dato ha con una lista, perché una
lista di uno o due nomi farebbe risultare sbagliato tutto il resto.

Ogni riga porta le sue `fonti` (chi, manuale, pagina o `pagina_assente`) e lo `stato`:
con la sola copia del sito è «fonte secondaria, da confermare» (`riscontri.py`).

Uso:
  python3 -I estrai_liste_nomi.py scarica LISTE_DIR            # le liste e le pagine che servono
  python3 -I estrai_liste_nomi.py CLONE_PCGEN LISTE_DIR        # scrive il toml
  python3 -I estrai_liste_nomi.py CLONE_PCGEN LISTE_DIR --check
"""
from __future__ import annotations

import html
import importlib.util
import json
import os
import re
import subprocess
import tempfile
import sys
import tomllib
from pathlib import Path

QUI = Path(__file__).resolve().parent
ROOT = QUI.parents[2]
DATI = ROOT / "sistemi" / "dnd35" / "dati"
ESCE = DATI / "liste_incantesimi_nomi.toml"
ALTRE = ("liste_incantesimi.toml", "liste_incantesimi_manuali.toml", "liste_incantesimi_dndtools.toml")
SITO = "https://dnd.arkalseif.info/spells/"
SCUOLE = ("abjuration", "conjuration", "divination", "enchantment", "evocation", "illusion", "necromancy",
          "transmutation")


def _carica(nome: str, file: Path):
    spec = importlib.util.spec_from_file_location(nome, file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _conta():
    return _carica("conta_per_nome", QUI.parent / "r292-oltre-srd-nomi" / "conta_per_nome.py")


RS = _carica("riscontri", QUI / "riscontri.py")


def pagina_stampata(t: str) -> "int | None":
    """La pagina del manuale in testa alla pagina dell'incantesimo, se il sito la scrive."""
    m = re.search(r'rulebooks/[^"]*"[^>]*>[^<]*</a>,\s*p\.\s*(\d+)', t)
    return int(m.group(1)) if m else None


def nomi_altri() -> "tuple[set[str], set[str]]":
    """(nomi, classi con una lista) delle altre tre liste 3.5, senza il file che si genera qui."""
    norm = _conta().norm
    nomi: set = set()
    classi: set = set()
    for f in ALTRE:
        d = tomllib.loads((DATI / f).read_text(encoding="utf-8"))
        for chiave, gruppo in d.items():
            if chiave.startswith("scuole"):
                nomi |= set(gruppo)
            elif chiave != "liste_prese":
                if chiave.startswith("liste"):
                    classi |= set(gruppo)
                # come conta_per_nome: i nomi delle liste per classe di dndtools stanno in `scuole_dndtools`
                if chiave.endswith(("manuali",)):
                    for livelli in gruppo.values():
                        for voci in livelli.values():
                            nomi |= set(voci)
    return {norm(n) for n in nomi}, classi


def indice(cartella: Path) -> "dict[tuple[str, str, str], str]":
    """(nome, edizione, manuale) → percorso della pagina dell'incantesimo, dalle pagine della lista."""
    out: dict = {}
    for f in sorted(cartella.glob("spells.*.html")):
        for riga in re.findall(r"<tr>\s*(.*?)</tr>", f.read_text(encoding="utf-8", errors="replace"), re.S):
            celle = re.findall(r"<td[^>]*>(.*?)</td>", riga, re.S)
            if len(celle) < 2:
                continue
            nome = html.unescape(re.sub(r"<[^>]+>", "", celle[0])).strip()
            pagina_ = re.search(r'href="([^"]+)"', celle[0])
            libro = re.search(r'href="[^"]*rulebooks/([^/"]+)/[^/"]+/[^"]*"[^>]*>([^<]*)', riga)
            if pagina_ and libro:
                out[(nome, libro.group(1), html.unescape(libro.group(2)).strip())] = pagina_.group(1)
    return out


def mancanti(cartella: Path) -> "list[tuple[str, str, str]]":
    """(nome, manuale, percorso) di ogni voce 3.5 che le altre liste non nominano."""
    c = _conta()
    noti = nomi_altri()[0]
    dove = indice(cartella)
    return [(nome, libro, dove[(nome, ed, libro)]) for nome, ed, libro in c.voci(cartella, "spells")
            if ed in c.EDIZIONI_35 and c.norm(nome) not in noti]


def _slug(percorso: str) -> str:
    s = percorso.split("/")[-2]
    if "\\" in s or s in ("", ".", ".."):        # diventa un nome di file nella cache
        raise SystemExit(f"percorso inatteso nella lista: {percorso!r}")
    return s


def pagina(cartella: Path, slug: str) -> str:
    f = cartella / "pagine" / f"{slug}.html"
    if not f.exists() or not f.stat().st_size:
        raise SystemExit(f"manca la pagina dell'incantesimo: {f.name} (lancia «scarica»)")
    return f.read_text(encoding="utf-8", errors="replace")


def leggi_dettaglio(t: str) -> "tuple[str, dict, dict]":
    """(scuola, livelli per classe, livelli per dominio) di una pagina di incantesimo."""
    sc = re.search(r'href="[./]*/schools/([^/"]+)/index\.html"', t)
    blocco = re.search(r"<strong>Level:</strong>(.*?)<strong>", t, re.S)
    classi: dict = {}
    domini: dict = {}
    voci = re.findall(r'<a href="([^"]*)"[^>]*>([^<]*)</a>\s*(\d)?', blocco.group(1)) if blocco else []
    for url, testo, dopo in voci:
        nome = html.unescape(testo).strip()
        k = re.fullmatch(r"(.*?)\s+(\d)", nome)      # le classi hanno il livello dentro il link
        nome, liv = (k.group(1), k.group(2)) if k else (nome, dopo)
        nome = re.sub(r"\s*\([^)]*\)$", "", nome).strip().lower()
        if not liv or re.search(r"/(?:initiate-|gatekeeper-initiate)", url):
            continue
        gruppo = domini if "/domains/" in url and nome != "sanctified" else classi
        gruppo[nome] = min(int(liv), gruppo.get(nome, 9))
    return (sc.group(1) if sc else ""), classi, domini


def da_pcgen(clone: Path) -> "dict[str, dict]":
    """Nome normalizzato → {scuola, classi} dai file *spells*.lst dei manuali Wizards di PCGen."""
    norm = _conta().norm
    m = _carica("estrai_manuali", QUI / "estrai_liste_manuali.py")
    out: dict = {}
    for f in sorted((clone / m.RADICE).rglob("*.lst")):
        if "spells" not in f.name.lower():
            continue
        testo = f.read_text(encoding="utf-8", errors="replace")
        libro = f.parent.name.replace("_", " ").title()   # come estrai_classi: la cartella è il manuale
        for riga in testo.splitlines():
            if not riga.strip() or riga.startswith(("#", "SOURCE")):
                continue
            campi = [c for c in riga.split("\t") if c.strip()]
            nome = re.sub(r"\.(MOD|COPY=.*)$", "", campi[0].strip()).strip()
            voce = out.setdefault(norm(nome), {"scuola": "", "classi": {}, "pagine": {}, "libri": set()})
            voce["libri"].add(libro)
            for c in campi[1:]:
                p = re.match(r"SOURCEPAGE:(?:[Pp]+\.?\s*)?(\d+)", c)
                if p:
                    voce["pagine"].setdefault(libro, int(p.group(1)))
                if c.startswith("SCHOOL:"):
                    voce["scuola"] = c[7:].strip().lower()
                elif c.startswith("CLASSES:"):
                    for classe, liv in m._voci(c[8:]):
                        voce["classi"][classe] = min(int(liv), voce["classi"].get(classe, 9))
    return out


def raccogli(clone: Path, cartella: Path) -> "dict[str, dict]":
    norm = _conta().norm
    pc = da_pcgen(clone)
    riscontri = RS.carica().get("incantesimi", {})
    out: dict = {}
    for nome, libro, percorso in mancanti(cartella):
        t = pagina(cartella, _slug(percorso))
        scuola, classi, domini = leggi_dettaglio(t)
        p = pc.get(norm(nome))
        pulito = nome.replace("’", "'")
        v = out.setdefault(norm(nome), {"nome": pulito, "manuali": set(), "scuola": "", "classi": {}, "domini": {},
                                        "fonti": []})
        v["manuali"].add(libro)
        v["fonti"].append(RS.fonte("arkalseif", libro, pagina_stampata(t)))
        v["scuola"] = v["scuola"] or (p["scuola"] if p and p["scuola"] in SCUOLE else scuola)
        for gruppo, dati in (("classi", classi), ("domini", domini)):
            for c, n in dati.items():
                v[gruppo][c] = min(n, v[gruppo].get(c, 9))
        for c, n in (p["classi"] if p else {}).items():
            v["classi"][c] = n                        # PCGen vince sul sito
    for k, v in out.items():
        p = pc.get(k)
        if p:
            v["fonti"] += [RS.fonte("pcgen", m, p["pagine"].get(m)) for m in sorted(p["libri"])]
        v["fonti"] += riscontri.get(v["nome"], [])
    return out


def scrivi(voci: dict, classi_note: "set[str]") -> str:
    gruppi: dict = {"liste_nomi": {}, "domini_nomi": {}}
    for v in voci.values():
        for titolo, chiave in (("liste_nomi", "classi"), ("domini_nomi", "domini")):
            for c, n in v[chiave].items():
                if titolo == "liste_nomi" and c not in classi_note:
                    continue
                gruppi[titolo].setdefault(c, {}).setdefault(str(n), []).append(v["nome"])
    dubbi = sum(RS.stato(v["fonti"]) == RS.DA_CONFERMARE for v in voci.values())
    senza = sum(not (v["classi"] or v["domini"]) for v in voci.values())
    righe = ["# sistemi/dnd35/dati/liste_incantesimi_nomi.toml — incantesimi 3.5 che mancavano per nome (R-402)",
             "# Generato da plans/esperimenti/incantesimi-35-2026-11-12/estrai_liste_nomi.py. Non si scrive a mano.",
             "# Solo nome, manuale, scuola e livello per classe o dominio; mai il testo (ADR-0126).",
             f"# {len(voci)} incantesimi: {len(voci) - dubbi} confermati da due fonti, {dubbi} solo da "
             f"dnd.arkalseif.info (fonte secondaria, da confermare); {senza} senza livello."]
    for titolo, gruppo in gruppi.items():
        for classe in sorted(gruppo):
            righe += ["", f"[{titolo}.{json.dumps(classe, ensure_ascii=False)}]"]
            for liv in sorted(gruppo[classe]):
                righe.append(f'"{liv}" = {json.dumps(sorted(gruppo[classe][liv]), ensure_ascii=False)}')
    righe += ["", "[scuole_nomi]"]
    righe += [f"{json.dumps(v['nome'], ensure_ascii=False)} = {json.dumps(v['scuola'])}"
              for v in sorted(voci.values(), key=lambda v: v["nome"]) if v["scuola"] in SCUOLE]
    righe += ["", "[voci_nomi]"]
    for v in sorted(voci.values(), key=lambda v: v["nome"]):
        manuali = json.dumps(sorted(v["manuali"]), ensure_ascii=False)
        righe.append(f"{json.dumps(v['nome'], ensure_ascii=False)} = {{ manuali = {manuali}, "
                     f"stato = {json.dumps(RS.stato(v['fonti']), ensure_ascii=False)}, "
                     f"fonti = {RS.toml_fonti(v['fonti'])} }}")
    return "\n".join(righe) + "\n"


def scarica(cartella: Path) -> None:
    def prendi(url: str, dest: Path) -> None:
        if not dest.exists() or not dest.stat().st_size:
            r = subprocess.run(["curl", "-sS", "-f", "--retry", "3", "-m", "60", "-o", str(dest), url], check=False)
            if r.returncode:
                dest.unlink(missing_ok=True)          # niente pagine a metà nella cache
                raise SystemExit(f"download fallito ({r.returncode}): {url}")
    (cartella / "pagine").mkdir(parents=True, exist_ok=True)
    prendi(SITO + "index.html", cartella / "spells.1.html")
    prima = (cartella / "spells.1.html").read_text(encoding="utf-8", errors="replace")
    for p in range(2, max([1] + [int(x) for x in re.findall(r"page=(\d+)", prima)]) + 1):
        prendi(f"{SITO}index.html%3Fpage={p}", cartella / f"spells.{p}.html")
    for _, _, percorso in mancanti(cartella):
        prendi(SITO + percorso, cartella / "pagine" / f"{_slug(percorso)}.html")


def main(argv: "list[str]") -> int:
    args = [a for a in argv if not a.startswith("--")]
    if len(args) == 2 and args[0] == "scarica":
        scarica(Path(args[1]))
        return 0
    if len(args) != 2:
        print(__doc__)
        return 2
    sys.path.insert(0, str(ROOT / "scripts"))
    import errata_srd  # ADR-0206: le errata sopra il testo generato
    testo = errata_srd.applica(scrivi(raccogli(Path(args[0]), Path(args[1])), nomi_altri()[1]),
                               "sistemi/dnd35/dati/liste_incantesimi_nomi.toml")
    if "--check" in argv:
        ok = ESCE.exists() and ESCE.read_text(encoding="utf-8") == testo
        print("✓ aggiornato" if ok else "✗ da rigenerare")
        return 0 if ok else 1
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=ESCE.parent, suffix=".bozza",
                                     delete=False) as bozza:       # il file pubblicato si cambia in un colpo
        bozza.write(testo)
    os.chmod(bozza.name, 0o644)
    Path(bozza.name).replace(ESCE)
    print(testo.splitlines()[3])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
