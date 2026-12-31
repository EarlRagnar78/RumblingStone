#!/usr/bin/env python3
"""R-292 lotto 7: archetipi di classe, tratti, domini e sottodomini di PF1e come nomi e numeri.

Uso: estrai_opzioni_classe.py PRD_DIR [--scrivi] [--check]
  PRD_DIR    la cache di devonjones/PSRD-Data (book-*.db)
Senza --scrivi stampa i conti; con --scrivi riscrive i tre toml (archetipi, tratti, domini); con
--check esce 1 se i toml su disco non sono quelli che l'estrattore produce.

Solo nomi e numeri, nessuna descrizione (ADR-0126). Degli archetipi: classe, libro, le capacita'
con il livello a cui arrivano e i nomi di cio' che sostituiscono o modificano (le frasi del PRD
«replaces X and Y», tagliate al nome, non una descrizione). Dei tratti: categoria, libro e il
bonus numerico quando il testo ne dichiara uno («+1 trait bonus»). Dei domini: libro, dominio
associato (sottodomini), poteri con livello e incantesimi del dominio per livello.
"""
from __future__ import annotations

import glob
import html
import json
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PRD = "devonjones/PSRD-Data@76ea4784"
TIPO_DOMINIO = {"cleric_domain": "dominio", "cleric_subdomain": "sottodominio", "druid_domain": "dominio del druido"}


def _norm(s: str | None) -> str:
    s = re.sub(r"<[^>]+>", " ", s or "")
    s = html.unescape(s).replace("\u2013", "-").replace("\u2014", "-").replace("\u2019", "'")
    return re.sub(r"\s+", " ", s).strip()


def _libro(f: str) -> str:
    return Path(f).stem.removeprefix("book-")


def _discendenti(c, sid):
    lft, rgt = c.execute("select lft, rgt from sections where section_id=?", (sid,)).fetchone()
    return c.execute("select name, type, subtype, body from sections where lft>? and rgt<? order by lft", (lft, rgt)).fetchall()


def _livello(testo: str):
    m = re.search(r"\b(?:at|starting at|beginning at|upon reaching)\s+(\d+)(?:st|nd|rd|th)\s+level", testo, re.I)
    return int(m.group(1)) if m else None


def _frasi(testo: str, verbo: str) -> list[str]:
    out = []
    for m in re.finditer(rf"\b(?:{verbo})\s+(?:the\s+)?(.+?)(?:\.|;|$)", testo, re.I):
        for p in re.split(r",\s*(?:and\s+|or\s+)?|\s+(?:as well as|and|or)\s+", m.group(1)):
            p = re.sub(r"^(?:as well as\s+)?(?:(?:the|a|an|her|his|its|their|your)\s+)?", "", p.strip(), flags=re.I).strip(" .")
            p = re.sub(r"\s+[+-]\d+$", "", p)  # «poison resistance +2» e' il nome con il valore; «+4», «+6» soli non sono nomi
            if 2 <= len(p) <= 60 and not re.match(r"^[+-]\d", p):
                out.append(p)
    return out


# ---------------------------------------------------------------- archetipi
def archetipi(prd_dir: Path) -> list[dict]:
    out, visti = [], set()
    for f in sorted(glob.glob(str(prd_dir / "book-*.db"))):
        c = sqlite3.connect(f)
        for sid, nome, classe in c.execute("select section_id, name, subtype from sections where type='class_archetype' order by lft"):
            chiave = (classe, nome.lower(), _libro(f))
            if chiave in visti:
                continue
            visti.add(chiave)
            capacita = []
            for n, t, _, body in _discendenti(c, sid):
                testo = _norm(body)
                # le capacita' sono «ability» o, in alcuni libri, «section»; l'elenco delle opzioni che
                # «complement» l'archetipo (scoperte, poteri dell'ira, talenti) non e' una capacita'
                if not n or t not in ("ability", "section") or re.search(r"\bcomplement the\b", testo):
                    continue
                voce = {"nome": n}
                if (lv := _livello(testo)) is not None:
                    voce["livello"] = lv
                if (s := _frasi(testo, "replaces")):
                    voce["sostituisce"] = s
                if (m := _frasi(testo, "modifies|alters")):
                    voce["modifica"] = m
                capacita.append(voce)
            out.append({"nome": nome, "classe": classe, "libro": _libro(f), "capacita": capacita})
    return sorted(out, key=lambda a: (a["classe"], a["nome"].lower(), a["libro"]))


# ---------------------------------------------------------------- tratti
def tratti(prd_dir: Path) -> list[dict]:
    out, visti = [], set()
    for f in sorted(glob.glob(str(prd_dir / "book-*.db"))):
        c = sqlite3.connect(f)
        for nome, cat, body in c.execute("select name, subtype, body from sections where type='trait' order by lft"):
            chiave = (nome.lower(), cat or "", _libro(f))
            if chiave in visti:
                continue
            visti.add(chiave)
            voce = {"nome": nome, "categoria": cat or "", "libro": _libro(f)}
            m = re.search(r"\+(\d+) trait bonus", _norm(body))
            if m:
                voce["bonus"] = int(m.group(1))
            out.append(voce)
    return sorted(out, key=lambda a: (a["categoria"], a["nome"].lower(), a["libro"]))


# ---------------------------------------------------------------- domini
def _incantesimi(testo: str) -> dict[str, str]:
    out = {}
    for m in re.finditer(r"(\d+)(?:st|nd|rd|th)\s*-?\s*(.+?)(?=,\s*\d+(?:st|nd|rd|th)\s*-|\.\s*$|$)", testo):
        nome = re.sub(r"\s*\(.*?\)", "", m.group(2)).strip(" .,")
        if nome:
            out[m.group(1)] = nome
    return out


def domini(prd_dir: Path) -> list[dict]:
    out, visti = [], set()
    for f in sorted(glob.glob(str(prd_dir / "book-*.db"))):
        c = sqlite3.connect(f)
        for sid, nome, st in c.execute("select section_id, name, subtype from sections where subtype in ('cleric_domain','cleric_subdomain','druid_domain') order by lft"):
            base = re.sub(r" (?:Sub)?[Dd]omain$", "", nome)
            chiave = (base.lower(), st, _libro(f))
            if chiave in visti:
                continue
            visti.add(chiave)
            voce = {"nome": base, "tipo": TIPO_DOMINIO[st], "libro": _libro(f)}
            poteri, spells = [], {}
            for n, t, _, body in _discendenti(c, sid):
                testo = _norm(body)
                if t == "ability":
                    p = {"nome": n}
                    if (lv := _livello(testo)) is not None:
                        p["livello"] = lv
                    poteri.append(p)
                elif n == "Associated Domain":
                    voce["dominio_associato"] = testo.strip(" .")
                elif n in ("Domain Spells", "Replacement Domain Spells"):
                    spells = _incantesimi(testo)
                elif n == "Replacement Power" and (m := re.search(r"replaces the (.+?) (?:power|ability)", testo)):
                    voce["sostituisce_potere"] = m.group(1)
            voce["poteri"], voce["incantesimi"] = poteri, spells
            out.append(voce)
    return sorted(out, key=lambda a: (a["tipo"], a["nome"].lower(), a["libro"]))


# ---------------------------------------------------------------- scrittura
def _val(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, list):
        return "[" + ", ".join(_val(x) for x in v) + "]"
    return json.dumps(v, ensure_ascii=False)


def _blocco(tab: str, voce: dict, sub: dict[str, str]) -> list[str]:
    righe = [f"[[{tab}]]"]
    righe += [f"{k} = {_val(v)}" for k, v in voce.items() if k not in sub]
    for k, nome_sub in sub.items():
        v = voce.get(k)
        if k == "incantesimi" and v:
            righe += ["", f"[{tab}.incantesimi]"] + [f"{lv} = {_val(n)}" for lv, n in v.items()]
        elif isinstance(v, list):
            for s in v:
                righe += ["", f"[[{tab}.{nome_sub}]]"] + [f"{k2} = {_val(v2)}" for k2, v2 in s.items()]
    return righe + [""]


def testo_toml(titolo: str, tab: str, voci: list[dict], sub: dict[str, str]) -> str:
    testa = (f"# sistemi/pf1e/dati/{titolo}.toml — generato da plans/esperimenti/r292-archetipi-tratti-domini/estrai_opzioni_classe.py\n"
             f"# da PRD PF1e, {PRD} (Open Game Content, OGL 1.0a). Non si corregge a mano.\n"
             f"# Solo nomi e numeri; nessuna descrizione (R-292, lotto 7).\n")
    out = [testa]
    for v in voci:
        out += _blocco(tab, v, sub)
    return "\n".join(out)


def costruisci(prd_dir: Path):
    a, t, d = archetipi(prd_dir), tratti(prd_dir), domini(prd_dir)
    testi = {ROOT / "sistemi/pf1e/dati/archetipi.toml": testo_toml("archetipi", "archetipi", a, {"capacita": "capacita"}),
             ROOT / "sistemi/pf1e/dati/tratti.toml": testo_toml("tratti", "tratti", t, {}),
             ROOT / "sistemi/pf1e/dati/domini.toml": testo_toml("domini", "domini", d, {"poteri": "poteri", "incantesimi": "incantesimi"})}
    return a, t, d, testi


def main(argv: list[str]) -> int:
    args = [x for x in argv if not x.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    a, t, d, testi = costruisci(Path(args[0]))
    print(f"archetipi {len(a)} · tratti {len(t)} · domini {len(d)}")
    if "--scrivi" in argv:
        for p, x in testi.items():
            p.write_text(x, encoding="utf-8")
        print("scritti:", ", ".join(str(p.relative_to(ROOT)) for p in testi))
    if "--check" in argv:
        err = [str(p.relative_to(ROOT)) for p, x in testi.items() if not p.exists() or p.read_text(encoding="utf-8") != x]
        if err:
            print("ERRORE: diversi da quelli dell'estrattore:", err)
            return 1
        print("ok: i toml sono quelli che l'estrattore produce")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
