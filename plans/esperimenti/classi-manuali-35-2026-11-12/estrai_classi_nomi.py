#!/usr/bin/env python3
"""estrai_classi_nomi.py — le classi 3.5 che mancavano per nome (R-403).

Chi manca lo dice il conto di R-292 (`conta_per_nome.py`): le voci 3.5 della lista delle
classi di dnd.arkalseif.info il cui nome non sta fra le classi dell'SRD, di
`classi_manuali.toml` e di `prestigio.toml`. Si prendono solo nome, manuale, pagina e i
numeri che la pagina della classe scrive (dado vita, punti abilità, tabella BAB e tiri
salvezza, abilità di classe); mai il testo. Ciò che la pagina non scrive resta assente.
Ogni riga porta `fonti` e `stato`: la sola copia del sito è «da confermare» (`riscontri.py`).

Uso:
  python3 -I estrai_classi_nomi.py scarica LISTE_DIR PAGINE_DIR
  python3 -I estrai_classi_nomi.py LISTE_DIR PAGINE_DIR [--check]
"""
from __future__ import annotations

import html
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

QUI = Path(__file__).resolve().parent
ROOT = QUI.parents[2]
DATI = ROOT / "sistemi" / "dnd35" / "dati"
ESCE = DATI / "classi_nomi.toml"
SITO = "https://dnd.arkalseif.info/classes/"
TS = ("temp", "rifl", "vol")


def _carica(nome: str, file: Path):
    spec = importlib.util.spec_from_file_location(nome, file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


RS = _carica("riscontri", QUI.parent / "incantesimi-35-2026-11-12" / "riscontri.py")


def _conta():
    return _carica("conta_per_nome", QUI.parent / "r292-oltre-srd-nomi" / "conta_per_nome.py")


def _celle(riga: str) -> "list[str]":
    return [html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", riga, re.S)]


def _tabelle(t: str) -> "list[list[list[str]]]":
    return [[_celle(r) for r in re.findall(r"<tr[^>]*>(.*?)</tr>", tab, re.S)]
            for tab in re.findall(r"<table[^>]*>(.*?)</table>", t, re.S)]


def leggi_pagina(t: str) -> dict:
    """I soli numeri che la pagina di una classe scrive."""
    out: dict = {}
    m = re.search(r'<p>\(<a href="[^"]*">[^<]*</a>[^)<]*?p\.\s*(\d+)\)', t)
    if m:
        out["pagina"] = int(m.group(1))
    m = re.search(r"<h4>Hit die</h4>\s*<p>\s*d(\d+)", t)
    if m and int(m.group(1)):          # «d0» (varianti e classi razziali): il dado non c'è
        out["dv"] = int(m.group(1))
    m = re.search(r"<h4>Skill points</h4>\s*<p>\s*(\d+)\s*\+\s*Int", t)
    if m:
        out["punti"] = int(m.group(1))
    abilita: list = []
    for tab in _tabelle(t):
        testa = [c.lower() for c in tab[0]] if tab else []
        if testa[:5] == ["level", "bab", "fort", "ref", "will"]:
            liv = {}
            for r in tab[1:]:
                n = re.match(r"(\d+)(?:st|nd|rd|th)$", r[0]) if len(r) >= 5 else None
                numeri = [re.match(r"\+?(-?\d+)", c) for c in r[1:5]] if n else []
                if n and all(numeri):
                    liv[int(n.group(1))] = [int(x.group(1)) for x in numeri]
            if 1 not in liv:
                continue
            ultimo = max(k for k in liv if all(j in liv for j in range(1, k + 1)))
            out["livelli"] = ultimo
            bab = [liv[k][0] for k in range(1, ultimo + 1)]
            regola = next((p for p in (1.0, 0.75, 0.5) if bab == [int(p * k) for k in range(1, ultimo + 1)]), None)
            out.update({"bab": regola} if regola else {"bab_irregolare": bab})
            out["ts_buoni"] = [TS[j] for j in range(3) if liv[1][j + 1] >= 2]
            medi = [TS[j] for j in range(3) if liv[1][j + 1] == 1]
            if medi:
                out["ts_medi"] = medi
        elif testa[:1] == ["skill name"]:
            abilita = sorted({r[0].lower() for r in tab[1:] if r and r[0]})
    if abilita:
        out["abilita"] = abilita
    return out


def indice(cartella: Path) -> "dict[tuple[str, str], tuple[str, bool]]":
    """(nome, manuale) → (percorso della pagina, di prestigio), dalle pagine della lista."""
    out: dict = {}
    for f in sorted(cartella.glob("classes.*.html")):
        for riga in re.findall(r"<tr>\s*(.*?)</tr>", f.read_text(encoding="utf-8", errors="replace"), re.S):
            celle = re.findall(r"<td[^>]*>(.*?)</td>", riga, re.S)
            if len(celle) < 3:
                continue
            nome = html.unescape(re.sub(r"<[^>]+>", "", celle[0])).strip()
            pagina = re.search(r'href="([^"]+)"', celle[0])
            libro = re.search(r'href="[^"]*rulebooks/[^/"]+/[^/"]+/[^"]*"[^>]*>([^<]*)', celle[2])
            if pagina and libro:
                out[(nome, html.unescape(libro.group(1)).strip())] = (pagina.group(1), "icon-yes" in celle[1])
    return out


def noti() -> "set[str]":
    """I nomi di classe che il repo ha già, senza il file che si genera qui."""
    c = _conta()
    def chiavi(file: str, tabella: str) -> set:
        return set(tomllib.loads((DATI / file).read_text(encoding="utf-8"))[tabella])
    return {c.norm(n) for n in chiavi("classi_manuali.toml", "classi_manuali")
            | chiavi("prestigio.toml", "prestigio") | set(c.BASE)}


def mancanti(cartella: Path) -> "list[tuple[str, str, str, bool]]":
    """(nome, manuale, percorso, di prestigio) di ogni voce 3.5 che il repo non nomina."""
    c, gia, dove = _conta(), noti(), indice(cartella)
    return [(nome, libro, *dove[(nome, libro)]) for nome, ed, libro in c.voci(cartella, "classes")
            if ed in c.EDIZIONI_35 and c.norm(nome) not in gia]


def _file(pagine: Path, percorso: str) -> Path:
    nome = percorso.removesuffix("/index.html").replace("/", "__") + ".html"
    if "\\" in nome:                                # diventa un nome di file nella cache
        raise SystemExit(f"percorso inatteso nella lista: {percorso!r}")
    return pagine / nome


def raccogli(cartella: Path, pagine: Path) -> "dict[str, dict]":
    riscontri = RS.carica().get("classi", {})
    out: dict = {}
    for nome, libro, percorso, prestigio in mancanti(cartella):
        f = _file(pagine, percorso)
        if not f.exists() or not f.stat().st_size:
            raise SystemExit(f"manca la pagina della classe: {f.name} (lancia «scarica»)")
        numeri = leggi_pagina(f.read_text(encoding="utf-8", errors="replace"))
        stampata = numeri.pop("pagina", None)
        chiave = nome.replace("’", "'").lower()
        v = out.setdefault(chiave, {**numeri, "prestigio": prestigio, "libro": libro, "fonti": []})
        v["fonti"].append(RS.fonte("arkalseif", libro, stampata))
    for chiave, v in out.items():
        v["fonti"] += next((f for n, f in riscontri.items() if n == chiave), [])
    return out


ORDINE = ("dv", "bab", "bab_irregolare", "ts_buoni", "ts_medi", "punti", "livelli", "prestigio", "libro", "abilita")


def scrivi(voci: dict) -> str:
    dubbi = sum(RS.stato(v["fonti"]) == RS.DA_CONFERMARE for v in voci.values())
    righe = ["# sistemi/dnd35/dati/classi_nomi.toml — classi 3.5 che mancavano per nome (R-403)",
             "# Generato da plans/esperimenti/classi-manuali-35-2026-11-12/estrai_classi_nomi.py. Non si scrive a mano.",
             "# Solo nome, manuale, pagina e numeri che la fonte scrive; mai il testo (ADR-0126).",
             f"# {len(voci)} classi: {len(voci) - dubbi} confermate da due fonti, {dubbi} solo da dnd.arkalseif.info "
             f"(fonte secondaria, da confermare); {sum('dv' not in v for v in voci.values())} senza numeri.",
             "", "[classi_nomi]"]
    for nome in sorted(voci):
        v = voci[nome]
        campi = [f"{k} = {json.dumps(v[k], ensure_ascii=False)}" for k in ORDINE if k in v]
        campi += [f"stato = {json.dumps(RS.stato(v['fonti']), ensure_ascii=False)}",
                  f"fonti = {RS.toml_fonti(v['fonti'])}"]
        righe.append(f"{json.dumps(nome, ensure_ascii=False)} = {{ {', '.join(campi)} }}")
    return "\n".join(righe) + "\n"


def scarica(cartella: Path, pagine: Path) -> None:
    pagine.mkdir(parents=True, exist_ok=True)
    for _, _, percorso, _ in mancanti(cartella):
        dest = _file(pagine, percorso)
        if not dest.exists() or not dest.stat().st_size:
            r = subprocess.run(["curl", "-sS", "-f", "--retry", "3", "-m", "60", "-o", str(dest), SITO + percorso],
                               check=False)
            if r.returncode:
                dest.unlink(missing_ok=True)          # niente pagine a metà nella cache
                raise SystemExit(f"download fallito ({r.returncode}): {percorso}")


def main(argv: "list[str]") -> int:
    args = [a for a in argv if not a.startswith("--")]
    if len(args) == 3 and args[0] == "scarica":
        scarica(Path(args[1]), Path(args[2]))
        return 0
    if len(args) != 2:
        print(__doc__)
        return 2
    sys.path.insert(0, str(ROOT / "scripts"))
    import errata_srd  # ADR-0206: le errata sopra il testo generato
    testo = errata_srd.applica(scrivi(raccogli(Path(args[0]), Path(args[1]))), "sistemi/dnd35/dati/classi_nomi.toml")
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
