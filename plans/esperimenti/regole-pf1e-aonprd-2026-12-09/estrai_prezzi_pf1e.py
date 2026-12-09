#!/usr/bin/env python3
"""Scrive `sistemi/pf1e/dati/prezzi.toml`: i prezzi degli oggetti PF1e di tutti i libri del PRD (R-177).

Uso: python3 -I estrai_prezzi_pf1e.py [<cartella di PSRD-Data>]            # scrive il file
     python3 -I estrai_prezzi_pf1e.py --check [<cartella di PSRD-Data>]    # 1 se il file non è aggiornato

Dal PRD PF1e (PSRD-Data@76ea4784, OGL; è lo stesso testo di aonprd.com), tabella `item_details`
di ogni `book-*.db`: il nome dell'oggetto e il suo prezzo di mercato in mo. Solo nome e numero.
  - «2,000 gp», «5 sp», «10 cp» → un numero in mo.
  - «1 gp/20» e «1 gp (20)» su munizioni sono il prezzo di un lotto di 20: `mo` è il prezzo del pezzo
    (1/20) e `lotto = [1, 20]` conserva il dato del PRD. «5 sp/per lb.», «1 gp/50 ft.»: `mo` è il prezzo
    PER quell'unità e `unita` la dice. «(for a pair)»: `coppia = true`, `mo` è il prezzo della coppia.
    «7 GP/20 gp» e un «(N)» su un oggetto che non è una munizione sono ambigui: la voce va in
    `[prezzi_prd.senza_prezzo]`, non si indovina.
  - «10,000 gp (+2), 40,000 gp (+4)» → una voce per bonus: «belt of physical might +2».
  - «3,000 gp (lesser), 11,000 gp (normal)» → «nome, lesser» e «nome»; «(for a pair)» si ignora.
  - «Varies», «—», prezzi in funzione di altro → `[senza_prezzo]`, dichiarati e non inventati.
Se due libri danno lo stesso nome con prezzi diversi, vince il primo nell'ordine di LIBRI
(il Core Rulebook per primo) e la voce finisce in `[prezzi_prd.conflitti]` con tutti i valori.
Deterministico: stesso ingresso, stessi byte.
"""
from __future__ import annotations

import html
import re
import sqlite3
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEST = ROOT / "sistemi" / "pf1e" / "dati" / "prezzi.toml"
CACHE = Path.home() / ".cache" / "rumblingstone" / "srd" / "PSRD-Data-76ea47846041"
#: ordine di precedenza: il Core Rulebook, poi i manuali di regole, poi gli altri
LIBRI = ("cr", "apg", "um", "uc", "ue", "acg", "arg", "ma", "mc", "tech", "b1", "b2", "b3", "b4", "npc", "gmg", "ucampaign")
MONETE = {"gp": Fraction(1), "sp": Fraction(1, 10), "cp": Fraction(1, 100)}
_UNO = re.compile(r"^\s*([\d,]+(?:\.\d+)?)\s*(gp|sp|cp)\b(?:\s*/\s*([\w .']+))?\s*(?:\(\s*(\d+)\s*\))?\s*$", re.I)
_MUNIZIONI = re.compile(r"arrow|bolt|dart|bullet|shuriken|needle|shot|pellet|stone|cartridge|quarrel", re.I)
_SCALA = re.compile(r"([\d,]+)\s*gp\s*\(\s*\+(\d+)\s*\)", re.I)
_GRADI = re.compile(r"([\d,]+)\s*gp\s*\(\s*(lesser|normal|greater|minor|major|least|moderate|[a-z]+)\s*\)", re.I)


def _mo(valore: Fraction) -> "int | float":
    return int(valore) if valore.denominator == 1 else float(valore)


def prezzo(testo: "str | None") -> "tuple[str, object]":
    """('uno', mo) · ('scala', {bonus: mo}) · ('gradi', {grado: mo}) · ('nessuno', motivo)."""
    if not testo or not testo.strip():
        return "nessuno", "vuoto"
    t = testo.replace("&mdash;", "—").replace("&mdash", "—").replace("\xa0", " ")
    scala = _SCALA.findall(t)
    if len(scala) >= 2:
        return "scala", {int(b): _mo(Fraction(int(n.replace(",", "")))) for n, b in scala}
    gradi = _GRADI.findall(t)
    if len(gradi) >= 2 and not any(w.lower() in ("for", "per") for _, w in gradi):
        return "gradi", {w.lower(): _mo(Fraction(int(n.replace(",", "")))) for n, w in gradi}
    t = re.sub(r"\s*\((?:for|per)\s[^)]*\)", "", t)
    t = re.sub(r"\s+for a pair\s*$", "", t, flags=re.I)
    m = _UNO.match(t)
    if m and m.group(3) and re.fullmatch(r"\d+\s*(?:gp|sp|cp)", m.group(3).strip(), re.I):
        return "nessuno", "due prezzi: " + re.sub(r"\s+", " ", t.strip())[:50]
    if m:
        v = Fraction(m.group(1).replace(",", "")) * MONETE[m.group(2).lower()]
        return "uno", _mo(v)
    return "nessuno", re.sub(r"\s+", " ", t.strip())[:60]


def _chiave(nome: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(nome).replace("\xa0", " ").strip().lower().replace("’", "'"))


def dettaglio(testo: "str | None", nome: str = "") -> dict:
    """Ciò che il prezzo dice oltre al numero: lotto, unità, coppia. Vuoto se il prezzo è semplice."""
    if not testo:
        return {}
    t = testo.replace("&mdash;", "—").replace("\xa0", " ")
    out: dict = {}
    if re.search(r"for a pair|\(for a pair\)", t, re.I):
        out["coppia"] = True
    m = _UNO.match(re.sub(r"\s*\((?:for|per)\s[^)]*\)", "", re.sub(r"\s+for a pair\s*$", "", t.strip(), flags=re.I)))
    if m:
        den, par = (m.group(3) or "").strip(), m.group(4)
        if den.isdigit():
            out["quantita"] = int(den)
        elif den and not re.fullmatch(r"\d+\s*(?:gp|sp|cp)", den, re.I):
            out["unita"] = den
        if par:
            out["quantita_tra_parentesi"] = int(par)
    return out


#: tabelle «Market Price» del Core Rulebook → prefisso del nome nella tabella (le voci degli oggetti
#: del PRD hanno «Ring of», «Rod of»; le righe delle tabelle no)
TABELLE_CORE = {"Specific Armors": "", "Specific Shields": "", "Specific Weapons": "", "Rings": "ring of ",
                "Rods": "rod of ", "Staves": "staff of ", "Minor Wondrous Items": "",
                "Medium Wondrous Items": "", "Major Wondrous Items": ""}


def celle(riga: str) -> "list[str]":
    return [re.sub(r"<[^>]+>", "", re.sub(r"<sup>.*?</sup>", "", c, flags=re.S)).replace("&mdash;", "—").replace("&ndash;", "-").replace("&times;", "x").strip()
            for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", riga, re.S)]


def righe_tabella(db: sqlite3.Connection, nome: str) -> "list[list[str]]":
    r = db.execute("SELECT body FROM sections WHERE name = ? AND type = 'table' ORDER BY section_id",
                   (f"Table: {nome}",)).fetchone()
    return [celle(x) for x in re.findall(r"<tr[^>]*>(.*?)</tr>", r[0], re.S)] if r else []


def nome_di_tabella(nome: str) -> str:
    """Il nome di una riga di tabella (le note a piè di pagina sono già tolte con i <sup>)."""
    return _chiave(nome)


def dalle_tabelle(db: sqlite3.Connection) -> "dict[str, int | float]":
    out = {}
    for tabella, prefisso in TABELLE_CORE.items():
        for r in righe_tabella(db, tabella):
            if len(r) < 2:
                continue
            esito, v = prezzo(r[-1])
            if esito == "uno":
                out.setdefault(prefisso + nome_di_tabella(r[-2]), v)
    return out


def _tabelle_con_testa(db: sqlite3.Connection, nome: str) -> "list[list[list[str]]]":
    """Tutte le tabelle chiamate così (il Core ha due «Table: Armor and Shields» e due «Table: Weapons»)."""
    out = []
    for (corpo,) in db.execute("SELECT body FROM sections WHERE name = ? AND type = 'table' ORDER BY section_id",
                               (f"Table: {nome}",)):
        out.append([celle(x) for x in re.findall(r"<tr[^>]*>(.*?)</tr>", corpo, re.S)])
    return out


def comuni(db: sqlite3.Connection) -> dict:
    """Prezzi base e capacità del Core: armi e armature non magiche (Tab. 6-4, 6-5), potenziamento
    «+N» di armi, armature e scudi, capacità speciali (bonus equivalente o prezzo fisso)."""
    out: dict = {"armi": {}, "armature": {}, "potenziamento": {}, "capacita": {"arma": {}, "armatura": {}, "scudo": {}}}
    for t in _tabelle_con_testa(db, "Weapons"):
        if t[0][1] == "Cost":
            for r in t[1:]:
                if len(r) == 9 and prezzo(r[1])[0] == "uno":
                    out["armi"][_chiave(r[0])] = prezzo(r[1])[1]
        elif t[0][-1].startswith("Bonus Base Price"):
            for r in t[1:]:
                if len(r) == 5 and prezzo(r[4])[0] == "uno":
                    out["potenziamento"]["arma " + r[3]] = prezzo(r[4])[1]
    for t in _tabelle_con_testa(db, "Armor and Shields"):
        if t[0][:2] == ["Armor", "Cost"]:
            for r in t[1:]:
                # «+50 gp» (armor spikes, shield spikes) è il costo in più: sta qui con quel nome
                if len(r) == 9 and prezzo(r[1].lstrip("+"))[0] == "uno":
                    out["armature"][_chiave(r[0])] = prezzo(r[1].lstrip("+"))[1]
        elif t[0][-1] == "Base Price":
            for r in t[1:]:
                if len(r) == 5 and prezzo(r[4])[0] == "uno":
                    out["potenziamento"]["armatura o scudo " + _chiave(r[3])] = prezzo(r[4])[1]
    for tabella, dove in (("Armor Special Abilities", "armatura"), ("Shield Special Abilities", "scudo"),
                          ("Melee Weapon Special Abilities", "arma"), ("Ranged Weapon Special Abilities", "arma")):
        for r in righe_tabella(db, tabella)[1:]:
            if len(r) != 5:
                continue
            m = re.match(r"^\+(\d+) bonus", r[4])
            if m:
                out["capacita"][dove][nome_di_tabella(r[3])] = {"bonus": int(m.group(1))}
            elif prezzo(r[4].lstrip("+"))[0] == "uno":
                out["capacita"][dove][nome_di_tabella(r[3])] = {"mo": prezzo(r[4].lstrip("+"))[1]}
    return out


def leggi(cartella: Path) -> dict:
    voci: dict[str, dict] = {}
    conflitti: dict[str, dict] = {}
    senza: dict[str, str] = {}
    righe = 0
    for libro in LIBRI:
        f = cartella / f"book-{libro}.db"
        if not f.is_file():
            continue
        c = sqlite3.connect(f)
        for nome, p in c.execute("SELECT s.name, i.price FROM item_details i JOIN sections s USING(section_id) "
                                 "ORDER BY s.section_id"):
            righe += 1
            esito, v = prezzo(p)
            if esito == "nessuno":
                senza.setdefault(_chiave(nome), v)
                continue
            extra: dict = {}
            if esito == "scala":
                voci_riga = [(f"{_chiave(nome)} +{b}", x) for b, x in v.items()]
            elif esito == "gradi":
                # «3,000 gp (lesser), 11,000 gp (normal)»: «nome, lesser» e «nome» (il normale)
                voci_riga = [(_chiave(nome) if g == "normal" else f"{_chiave(nome)}, {g}", x) for g, x in v.items()]
            else:
                det = dettaglio(p, nome)
                extra = {}
                if "quantita" in det:
                    extra["lotto"] = [v, det["quantita"]]
                    v = _mo(Fraction(v) / det["quantita"])
                elif "quantita_tra_parentesi" in det:
                    if _MUNIZIONI.search(nome):
                        extra["lotto"] = [v, det["quantita_tra_parentesi"]]
                        v = _mo(Fraction(v) / det["quantita_tra_parentesi"])
                    else:
                        senza.setdefault(_chiave(nome), f"{p.strip()}: «({det['quantita_tra_parentesi']})» non è chiaro")
                        continue
                for chiave_ex in ("unita", "coppia"):
                    if chiave_ex in det:
                        extra[chiave_ex] = det[chiave_ex]
                voci_riga = [(_chiave(nome), v)]
            for k, mo in voci_riga:
                if k in voci and voci[k]["mo"] != mo:
                    conflitti.setdefault(k, {voci[k]["libro"]: voci[k]["mo"]})[libro] = mo
                elif k not in voci:
                    voci[k] = {"mo": mo, "libro": libro, **extra}
    # le tabelle del Core hanno il prezzo di ogni variante che la voce dell'oggetto riassume in «varies»
    # (pearl of power, ioun stone, figurine, bag of holding): ciò che la voce non ha, si aggiunge
    core = sqlite3.connect(cartella / "book-cr.db")
    for k, mo in dalle_tabelle(core).items():
        alt = k.split(" of ", 1)[-1] if k.split(" ", 1)[0] in ("ring", "rod", "staff") else k
        if k not in voci and alt not in voci:
            voci[k] = {"mo": mo, "libro": "cr"}
        elif voci.get(k, voci.get(alt))["mo"] != mo:
            conflitti.setdefault(k, {voci.get(k, voci.get(alt))["libro"]: voci.get(k, voci.get(alt))["mo"]})["cr-tabella"] = mo
    senza = {k: v for k, v in senza.items() if k not in voci and not any(x.startswith((k + " +", k + ", ")) for x in voci)}
    return {"voci": voci, "conflitti": conflitti, "senza": senza, "righe": righe, "comuni": comuni(core)}


def _q(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def testo(cartella: Path) -> str:
    d = leggi(cartella)
    out = [
        "# sistemi/pf1e/dati/prezzi.toml — i prezzi degli oggetti PF1e di tutti i libri del PRD (R-177)",
        "#",
        "# GENERATO da plans/esperimenti/regole-pf1e-aonprd-2026-12-09/estrai_prezzi_pf1e.py",
        "# dalla tabella `item_details` di ogni book-*.db di PSRD-Data@76ea4784 (PRD PF1e, OGL 1.0a;",
        "# lo stesso testo di aonprd.com). Non si corregge a mano. Prezzi in mo; solo nome e numero.",
        f"# {len(d['voci'])} voci con prezzo, {len(d['conflitti'])} nomi con prezzi diversi fra libri",
        f"# (vince il primo libro di LIBRI), {len(d['senza'])} nomi senza prezzo certo ([prezzi_prd.senza_prezzo]).",
        "",
        "[prezzi_prd.prezzi]",
        "# nome inglese minuscolo → mo e libro (sigla di book-<sigla>.db). «nome +N» = prezzo del bonus N.\n# `lotto = [prezzo, quantità]`: mo è il prezzo del pezzo; `unita`: mo è il prezzo per quell'unità;\n# `coppia`: mo è il prezzo della coppia.",
    ]
    for k in sorted(d["voci"]):
        v = d["voci"][k]
        campi = f'mo = {v["mo"]}, libro = "{v["libro"]}"'
        if "lotto" in v:
            campi += f', lotto = [{v["lotto"][0]}, {v["lotto"][1]}]'
        if "unita" in v:
            campi += f', unita = {_q(v["unita"])}'
        if v.get("coppia"):
            campi += ", coppia = true"
        out.append(f'{_q(k)} = {{ {campi} }}')
    c = d["comuni"]
    out += ["", "[prezzi_prd.comuni.armi]", "# Core Rulebook, Tabella 6-4 «Weapons»: costo dell'arma non magica (mo)"]
    out += [f"{_q(k)} = {v}" for k, v in sorted(c["armi"].items())]
    out += ["", "[prezzi_prd.comuni.armature]", "# Core Rulebook, Tabella 6-5 «Armor and Shields»: costo (mo); le punte («spikes») sono il costo in più"]
    out += [f"{_q(k)} = {v}" for k, v in sorted(c["armature"].items())]
    out += ["", "[prezzi_prd.potenziamento]", "# Core Rulebook, Cap. 15: prezzo base del bonus di potenziamento (mo)"]
    out += [f"{_q(k)} = {v}" for k, v in sorted(c["potenziamento"].items())]
    for dove in ("arma", "armatura", "scudo"):
        out += ["", f"[prezzi_prd.capacita.{dove}]",
                "# Core Rulebook, Cap. 15: bonus equivalente (+N) o prezzo fisso in mo della capacità speciale"]
        for k, v in sorted(c["capacita"][dove].items()):
            out.append(f"{_q(k)} = {{ " + ", ".join(f"{a} = {b}" for a, b in v.items()) + " }")
    out += ["", "[prezzi_prd.conflitti]", "# stesso nome, prezzi diversi: libro → mo (in [prezzi] c'è il primo)"]
    for k in sorted(d["conflitti"]):
        out.append(f'{_q(k)} = {{ ' + ", ".join(f'{b} = {x}' for b, x in d["conflitti"][k].items()) + " }")
    out += ["", "[prezzi_prd.senza_prezzo]", "# il PRD non dà un prezzo fisso: la scheda con questi oggetti non si giudica sul valore"]
    for k in sorted(d["senza"]):
        out.append(f"{_q(k)} = {_q(d['senza'][k])}")
    return "\n".join(out) + "\n"


def main(argv: "list[str]") -> int:
    check = "--check" in argv
    resto = [a for a in argv if a != "--check"]
    cartella = Path(resto[0]) if resto else CACHE
    if not (cartella / "book-cr.db").is_file():
        print(f"estrai_prezzi_pf1e: manca {cartella}/book-cr.db", file=sys.stderr)
        return 2
    nuovo = testo(cartella)
    if check:
        if not DEST.is_file() or DEST.read_text(encoding="utf-8") != nuovo:
            print(f"estrai_prezzi_pf1e: {DEST.relative_to(ROOT)} non è aggiornato", file=sys.stderr)
            return 1
        return 0
    DEST.write_text(nuovo, encoding="utf-8")
    print(f"estrai_prezzi_pf1e: scritto {DEST.relative_to(ROOT)} ({nuovo.splitlines()[5]})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
