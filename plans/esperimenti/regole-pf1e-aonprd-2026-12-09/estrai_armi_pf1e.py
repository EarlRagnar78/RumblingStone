#!/usr/bin/env python3
"""Scrive `sistemi/pf1e/dati/armi_manuali.toml`: le armi PF1e dei libri oltre il Core (R-177).

Uso: python3 -I estrai_armi_pf1e.py [<cartella di PSRD-Data>]            # scrive il file
     python3 -I estrai_armi_pf1e.py --check [<cartella di PSRD-Data>]    # 1 se il file non è aggiornato

Dal PRD PF1e (PSRD-Data@76ea4784, OGL; stesso testo di aonprd.com): ogni tabella di armi con le colonne
«Dmg (S)» e «Dmg (M)» dei libri apg, arg, uc, ue e tech. Le armi del Core (72, Tabella 6-4) sono già
nell'SRD 3.5 e il plugin le eredita da lì (riscontro 72 su 72); qui entrano solo i nomi che il Core
non ha. Per arma: nome, prezzo in mo, dado per taglia Piccola e Media, minaccia e moltiplicatore del
critico, gittata, tipo di danno. Un dado «Special» (armi con regole proprie) resta fuori dal dado e
la voce lo dichiara in `speciale`. Se due libri danno la stessa arma con numeri diversi vince il
primo di LIBRI e la voce finisce in `[conflitti]`. Deterministico: stesso ingresso, stessi byte.
"""
from __future__ import annotations

import html
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEST = ROOT / "sistemi" / "pf1e" / "dati" / "armi_manuali.toml"
CACHE = Path.home() / ".cache" / "rumblingstone" / "srd" / "PSRD-Data-76ea47846041"
LIBRI = ("apg", "uc", "ue", "arg", "tech")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import estrai_prezzi_pf1e as P  # noqa: E402

_DADO = re.compile(r"^\d+d\d+(?:[+-]\d+)?(?:\s*/\s*\d+d\d+(?:[+-]\d+)?)?$")  # «1d6/1d6» arma doppia, «1d6+6» tecnologica
_CRITICO = re.compile(r"^(?:(\d+)(?:-20)?/)?[x×](\d+)$")


def critico(testo: str) -> "tuple[int, int] | None":
    """«19-20/x2» → (19, 2); «x3» → (20, 3)."""
    m = re.match(r"^(?:(\d+)-20/)?x(\d+)$", testo.strip())
    return (int(m.group(1) or 20), int(m.group(2))) if m else None


def impugnatura(sezione: str) -> "str | None":
    """«Light Melee Weapons» → leggera, «One-Handed …» → una mano, «Two-Handed …» → due mani, a distanza → distanza."""
    t = sezione.lower()
    # R-250: «Two-Handed Ranged Weapons (Heavy Weaponry)» della Technology Guide è a distanza, non «due mani»
    if re.search(r"ranged|firearm|thrown|projectile|ammunition", t) and "melee" not in t:
        return "distanza"
    if "firearm" in t:
        return "distanza"
    for chiave, valore in (("light", "leggera"), ("one-handed", "una mano"), ("two-handed", "due mani")):
        if chiave in t:
            return valore
    return None


def nome_arma(testo: str) -> str:
    return P._chiave(re.sub(r"\s*\(\d+\)$", "", html.unescape(testo).replace("\xa0", " ")))


def armi_del_libro(db: sqlite3.Connection) -> "list[dict]":
    out = []
    for nome_tab, corpo in db.execute("SELECT name, body FROM sections WHERE type = 'table' "
                                      "AND body LIKE '%Dmg (M)%' ORDER BY section_id"):
        righe = [P.celle(r) for r in re.findall(r"<tr[^>]*>(.*?)</tr>", corpo, re.S)]
        testa = next((r for r in righe if "Dmg (M)" in r), None)
        if not testa:
            continue
        ix = {n: testa.index(n) for n in ("Dmg (S)", "Dmg (M)", "Critical", "Range") if n in testa}
        prezzo_ix = next((i for i, n in enumerate(testa) if n in ("Cost", "Price")), None)
        tipo_ix = next((i for i, n in enumerate(testa) if n.startswith("Type")), None)
        # R-250: il primo gruppo di armi della tabella sta nella cella di testa («Light Melee Weapons», «One-Handed
        # Ranged Weapons (Early Firearms)»), non in una riga a una cella: «Simple Weapons» e «Martial Weapons» non
        # sono un gruppo d'impugnatura e `impugnatura` dà None
        sezione = testa[0]
        for r in righe:
            if len(r) == 1:
                sezione = r[0]                      # «Light Melee Weapons», «Ranged Weapons», «One-Handed Firearms»
                continue
            if len(r) != len(testa) or r == testa or "Critical" not in ix:
                continue
            c = critico(r[ix["Critical"]])
            if not c:
                continue
            speciale = not (_DADO.match(r[ix["Dmg (M)"]]) and _DADO.match(r[ix["Dmg (S)"]]))
            v = {"nome": nome_arma(r[0]), "tabella": nome_tab.removeprefix("Table: ").strip() or "—",
                 "minaccia": c[0], "moltiplicatore": c[1]}
            if not speciale:
                v["dado_piccola"], v["dado"] = (re.sub(r"\s+", "", r[ix["Dmg (S)"]]), re.sub(r"\s+", "", r[ix["Dmg (M)"]]))
            else:
                v["speciale"] = True
            if prezzo_ix is not None and P.prezzo(r[prezzo_ix])[0] == "uno":
                v["mo"] = P.prezzo(r[prezzo_ix])[1]
            if r[ix["Range"]] not in ("—", ""):
                m = re.match(r"(\d+) ft", r[ix["Range"]])
                if m:
                    v["gittata"] = int(m.group(1))
            if tipo_ix is not None:
                v["danno"] = r[tipo_ix]
            imp = impugnatura(sezione)
            if imp:
                v["impugnatura"] = imp
            out.append(v)
    return out


def leggi(cartella: Path) -> dict:
    nucleo = {nome_arma(r[0]) for t in P.righe_tabella(sqlite3.connect(cartella / "book-cr.db"), "Weapons")
              for r in [t] if len(r) == 9}
    voci, conflitti = {}, {}
    for libro in LIBRI:
        for v in armi_del_libro(sqlite3.connect(cartella / f"book-{libro}.db")):
            if v["nome"] in nucleo:
                continue
            v["libro"] = libro
            if v["nome"] not in voci:
                voci[v["nome"]] = v
                continue
            vecchia = voci[v["nome"]]
            chiavi = ("dado", "minaccia", "moltiplicatore")
            if any(vecchia.get(k) != v.get(k) for k in chiavi):
                conflitti.setdefault(v["nome"], {vecchia["libro"]: [vecchia.get(k) for k in chiavi]})[libro] = \
                    [v.get(k) for k in chiavi]
    return {"voci": voci, "conflitti": conflitti, "nucleo": len(nucleo)}


def testo(cartella: Path) -> str:
    d = leggi(cartella)
    out = ["# sistemi/pf1e/dati/armi_manuali.toml — le armi PF1e dei libri oltre il Core (R-177)", "#",
           "# GENERATO da plans/esperimenti/regole-pf1e-aonprd-2026-12-09/estrai_armi_pf1e.py dalle tabelle",
           "# di armi di apg, uc, ue, arg e tech di PSRD-Data@76ea4784 (PRD PF1e, OGL 1.0a; lo stesso testo di",
           "# aonprd.com). Non si corregge a mano. Solo nomi e numeri. Le 72 armi del Core stanno nell'SRD 3.5 e il",
           f"# plugin le eredita (creature.armi). {len(d['voci'])} armi, {len(d['conflitti'])} nomi con numeri diversi",
           "# fra libri ([conflitti]; vince il primo libro). `speciale` = dado «Special» nel PRD, non inventato.", ""]
    for k in sorted(d["voci"]):
        v = d["voci"][k]
        out.append("[[armi_manuali]]")
        for campo in ("nome", "libro", "tabella", "dado_piccola", "dado"):
            if campo in v:
                out.append(f'{campo} = "{v[campo]}"')
        out.append(f'minaccia = {v["minaccia"]}')
        out.append(f'moltiplicatore = {v["moltiplicatore"]}')
        for campo in ("mo", "gittata"):
            if campo in v:
                out.append(f"{campo} = {v[campo]}")
        if "impugnatura" in v:
            out.append(f'impugnatura = "{v["impugnatura"]}"')
        if "danno" in v:
            out.append(f'danno = "{v["danno"]}"')
        if v.get("speciale"):
            out.append("speciale = true")
        out.append("")
    out.append("[conflitti]")
    out.append("# nome → libro = [dado, minaccia, moltiplicatore]")
    for k in sorted(d["conflitti"]):
        out.append(f'"{k}" = {{ ' + ", ".join(f'{b} = {x}'.replace("None", '"—"') for b, x in d["conflitti"][k].items()) + " }")
    return "\n".join(out).replace('"—"', '"—"') + "\n"


def main(argv: "list[str]") -> int:
    check = "--check" in argv
    resto = [a for a in argv if a != "--check"]
    cartella = Path(resto[0]) if resto else CACHE
    if not (cartella / "book-cr.db").is_file():
        print(f"estrai_armi_pf1e: manca {cartella}/book-cr.db", file=sys.stderr)
        return 2
    nuovo = testo(cartella)
    if check:
        if not DEST.is_file() or DEST.read_text(encoding="utf-8") != nuovo:
            print(f"estrai_armi_pf1e: {DEST.relative_to(ROOT)} non è aggiornato", file=sys.stderr)
            return 1
        return 0
    DEST.write_text(nuovo, encoding="utf-8")
    print(f"estrai_armi_pf1e: scritto {DEST.relative_to(ROOT)} ({nuovo.count('[[armi_manuali]]')} armi)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
