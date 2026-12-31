#!/usr/bin/env python3
"""R-292 lotto 8: incantesimi mitici di PF1e e livello epico del 3.5 come nomi e numeri.

Uso: estrai_mitico_epico.py SRD35_DIR PRD_DIR [--scrivi] [--check]
  SRD35_DIR  la cache di olimot/srd-v3.5-md (epic/epic-spells.md, epic/epic-classes.md)
  PRD_DIR    la cache di devonjones/PSRD-Data (book-ma.db, mythic_spell_details)
Senza --scrivi stampa i conti; con --scrivi riscrive i due toml; con --check esce 1 se i toml su disco
non sono quelli che l'estrattore produce.

3.5 epico (`sistemi/dnd35/dati/epico.toml`): gli incantesimi epici (CD di Spellcraft, costo di
sviluppo in mo, giorni e PE, semi con la loro CD, fattori come variazioni di CD), i semi e le
classi epiche (dado vita, punti abilita', ogni quanti livelli il talento bonus, la sua lista, la
tabella dal 21 al 30).
PF1e mitico (`sistemi/pf1e/dati/incantesimi_mitici.toml`): l'elenco delle versioni mitiche degli
incantesimi di Mythic Adventures con i moltiplicatori di tier che il testo cita e i usi extra di
potere mitico. Nessuna descrizione (ADR-0126).
"""
from __future__ import annotations

import html
import json
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRD = "olimot/srd-v3.5-md@c7f30a0c"
PRD = "devonjones/PSRD-Data@76ea4784"


def _norm(s: str | None) -> str:
    s = re.sub(r"<[^>]+>", " ", s or "")
    s = html.unescape(s).replace("\u2013", "-").replace("\u2212", "-").replace("\u2014", "-").replace("\u2019", "'")
    s = re.sub(r"[_*\\]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def _int(s: str) -> int:
    return int(s.replace(",", ""))


# ---------------------------------------------------------------- 3.5: incantesimi epici e semi
def _blocchi(testo: str, livello: str) -> list[tuple[str, list[str]]]:
    out, cur = [], None
    for r in testo.split("\n"):
        m = re.match(rf"^{livello} (.+?)\s*$", r)
        if m:
            cur = (m.group(1), [])
            out.append(cur)
        elif cur is not None:
            cur[1].append(r)
    return out


def _sviluppo(d: str):
    """Semi con la loro CD, variazioni di CD dei fattori e moltiplicatori («x5 DC») dalla riga To Develop."""
    m = re.search(r"Seeds?:\s*(.+?)(?:\.\s*(?:Mitigating )?[Ff]actors?:|$)", d)
    semi = []
    if m:
        pezzi = re.split(r"\(DC (\d+)\)", m.group(1))
        for pre, cd in zip(pezzi[0::2], pezzi[1::2]):
            nome = pre
            while re.search(r"\([^()]*\)", nome):
                nome = re.sub(r"\([^()]*\)", "", nome)
            nome = re.sub(r"^[\s,]*(?:and\s+)?", "", nome.replace("_", "")).strip(" ,.")
            semi.append({"nome": nome, "cd": int(cd)})
    f = re.search(r"[Ff]actors?:\s*(.+)$", d)
    testo = f.group(1) if f else ""
    delta = [int(a or b) for a, b in re.findall(r"([+-]\d+) DC|DC ([+-]\d+)", testo)]
    molt = [int(x) for x in re.findall(r"x(\d+) DC", testo)]
    return semi, delta, molt


def _clausole_scuola(riga: str) -> list:
    """«Necromancy (Death, Evil), Illusion (Figment)» e «Enchantment (Compulsion) [A] [B, C]» in
    [(scuola, sottoscuola, [descrittori])], una per scuola: le virgole dentro (...) e [...] non separano."""
    pezzi, prof, cur = [], 0, ""
    for ch in riga:
        if ch in "([":
            prof += 1
        elif ch in ")]":
            prof -= 1
        if ch == "," and prof == 0:
            pezzi.append(cur)
            cur = ""
        else:
            cur += ch
    pezzi.append(cur)
    out = []
    for p in pezzi:
        m = re.match(r"^\s*([A-Za-z]+)\s*(?:\(([^)]*)\))?\s*((?:\[[^\]]*\]\s*)*)$", p)
        if not m:
            continue
        ds = [d for blocco in re.findall(r"\[([^\]]*)\]", m.group(3)) for d in blocco.split(",") if d.strip()]
        out.append((m.group(1), (m.group(2) or "").strip(), ds))
    return out


def _scheda(nome: str, righe: list[str]) -> dict:
    nome = re.sub(r"\s*<small>\((.+?)\)</small>", "", nome)
    rituale = "<small>(Ritual)</small>" in nome or False
    v = {"nome": re.sub(r"^Seed:\s*", "", _norm(nome))}
    righe = [r for r in righe if r.strip()]
    scuola = _norm(righe[0]) if righe and not righe[0].startswith("**") else ""
    clausole = _clausole_scuola(scuola)
    if clausole:
        v["scuola"] = clausole[0][0]
        if clausole[0][1]:
            v["sottoscuola"] = clausole[0][1]
        if len(clausole) > 1:
            v["scuole_in_piu"] = [s + (f" ({sub})" if sub else "") for s, sub, _ in clausole[1:]]
        desc = [d.strip() for _, _, ds in clausole for d in ds]
        if desc:
            v["descrittori"] = desc
    campi = {}
    for r in righe:
        mm = re.match(r"^\*\*(.+?):\*\*\s*(.*)$", r)
        if mm:
            campi[mm.group(1)] = _norm(mm.group(2))
    if "Spellcraft DC" in campi:
        v["cd_spellcraft"] = _int(re.match(r"\d[\d,]*", campi["Spellcraft DC"]).group(0))
    if "Saving Throw" in campi:
        v["tiro_salvezza"] = campi["Saving Throw"][:40]
    if "Spell Resistance" in campi:
        v["ri"] = campi["Spell Resistance"].lower().startswith("yes")
    if "To Develop" in campi:
        d = campi["To Develop"]
        m = re.match(r"([\d,]+) gp; (\d+) days?; ([\d,]+) XP", d)
        if m:
            v["sviluppo_mo"], v["sviluppo_giorni"], v["sviluppo_xp"] = _int(m.group(1)), _int(m.group(2)), _int(m.group(3))
        v["semi"], v["fattori_cd"], v["moltiplicatori_cd"] = _sviluppo(d)
    return v, rituale


def epici(srd_dir: Path):
    t = (srd_dir / "epic" / "epic-spells.md").read_text(encoding="utf-8")
    a = t.index("## Epic Spell Descriptions")
    b = t.index("## Developing Epic Spells")
    c = t.index("## Seed Descriptions")
    inc = []
    for nome, righe in _blocchi(t[a:b], "##"):
        if nome == "Epic Spell Descriptions":
            continue
        s, rit = _scheda(nome, righe)
        s["rituale"] = "(Ritual)" in nome
        inc.append(s)
    semi = [_scheda(n, r)[0] for n, r in _blocchi(t[c:], "###") if re.match(r"Seed", n)]
    return inc, semi


# ---------------------------------------------------------------- 3.5: classi epiche
def classi_epiche(srd_dir: Path) -> list[dict]:
    t = (srd_dir / "epic" / "epic-classes.md").read_text(encoding="utf-8")
    out = []
    for nome, righe in _blocchi(t, "##"):
        if not nome.startswith("Epic ") or nome.startswith("Epic Psionic Class"):
            continue
        blocco = "\n".join(righe)
        v = {"nome": nome}
        if m := re.search(r"\*\*Hit Die:\*\* d(\d+)", blocco):
            v["dado_vita"] = int(m.group(1))
        if m := re.search(r"\*\*Skill Points at Each Additional Level:\*\* (\d+)", blocco):
            v["punti_abilita"] = int(m.group(1))
        if m := re.search(r"\*\*Bonus Feats?:\*\*.*?every (\w+) levels? (?:higher than|after) (\d+)(?:st|nd|rd|th)", blocco):
            n = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6}.get(m.group(1))
            v["talento_bonus_ogni"], v["talento_bonus_oltre"] = n if n else int(m.group(1)), int(m.group(2))
            v["talento_bonus_primo"] = v["talento_bonus_oltre"] + v["talento_bonus_ogni"]
        elif m := re.search(r"\*\*Bonus Feats?:\*\*.*?at (\d+)(?:st|nd|rd|th) level and every (\w+) levels? thereafter", blocco):
            v["talento_bonus_ogni"] = {"two": 2, "three": 3, "four": 4, "five": 5}[m.group(2)]
            v["talento_bonus_primo"] = int(m.group(1))
        if m := re.search(r"Bonus Feat List:?\*?\*?_?\s*(.+?)\.(?:\s|$)", blocco):
            v["talenti_bonus"] = [x.strip() for x in _norm(m.group(1)).split(",") if x.strip()]
        tab = re.search(r"<table.*?</table>", blocco, re.S)
        if tab:
            righe_t = [[_norm(x) for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)] for tr in re.findall(r"<tr>(.*?)</tr>", tab.group(0), re.S)]
            v["colonne"], v["righe"] = righe_t[0], righe_t[1:]
        out.append(v)
    return _spezza_fusi(out)


# Refusi della fonte: due talenti uniti senza virgola. Tabella chiusa: una regola generale
# («nome + nome noto») scambierebbe per fusioni voci vere come «Epic Spell Focus».
FUSI = {"Spell Penetration Spell Stowaway": ["Spell Penetration", "Spell Stowaway"]}


def _spezza_fusi(classi: list[dict]) -> list[dict]:
    for c in classi:
        if "talenti_bonus" in c:
            c["talenti_bonus"] = [x for t in c["talenti_bonus"] for x in FUSI.get(t, [t])]
    return classi


# ---------------------------------------------------------------- PF1e: incantesimi mitici
MOLT = [("twice your tier", 2), ("three times your tier", 3), ("half your tier", 0.5), ("your tier", 1)]
ORDINALI = {"second": 2, "third": 3, "fourth": 4, "two": 2, "three": 3, "four": 4}


def mitici(prd_dir: Path) -> list[dict]:
    c = sqlite3.connect(str(prd_dir / "book-ma.db"))
    out = []
    for nome, body in c.execute("select s.name, s.body from sections s join mythic_spell_details m on m.section_id=s.section_id order by s.lft"):
        testo = _norm(body).lower()
        v = {"nome": re.sub(r",? mythic$", "", nome, flags=re.I)}
        mult = sorted({n for frase, n in MOLT if frase in testo})
        if mult:
            v["moltiplicatori_tier"] = mult
        usi = [ORDINALI[m] for m in re.findall(r"expend(?:ing)? (?:a |an |one |another )?(second|third|fourth|two|three|four)(?: additional)? uses?", testo)]
        usi += [ORDINALI[m] for m in re.findall(r"(?:by )?expending (two|three|four) uses", testo)]
        if usi:
            v["usi_di_potere_mitico_max"] = max(usi)
        if "augmented" in testo:
            v["aumentato"] = True
        out.append(v)
    return out


# ---------------------------------------------------------------- scrittura
def _val(x) -> str:
    if isinstance(x, bool):
        return "true" if x else "false"
    if isinstance(x, (int, float)):
        return repr(x)
    if isinstance(x, list):
        return "[" + ", ".join(_val(i) for i in x) + "]"
    if isinstance(x, dict):
        return "{ " + ", ".join(f"{k} = {_val(v)}" for k, v in x.items()) + " }"
    return json.dumps(x, ensure_ascii=False)


def blocchi(tab: str, voci: list[dict]) -> list[str]:
    out = []
    for v in voci:
        out.append(f"[[{tab}]]")
        for k, x in v.items():
            if k == "righe":
                out.append("righe = [")
                out += [f"  {_val(r)}," for r in x]
                out.append("]")
            else:
                out.append(f"{k} = {_val(x)}")
        out.append("")
    return out


def costruisci(srd_dir: Path, prd_dir: Path):
    inc, semi = epici(srd_dir)
    cl = classi_epiche(srd_dir)
    mit = mitici(prd_dir)
    t35 = (f"# sistemi/dnd35/dati/epico.toml — il livello epico del 3.5\n#\n"
           f"# GENERATO da plans/esperimenti/r292-mitico-epico/estrai_mitico_epico.py da SRD 3.5, Epic Spells e Epic Class\n"
           f"# Progressions ({SRD}, Open Game Content, OGL 1.0a). Non si corregge a mano.\n"
           f"# Solo nome e numeri: CD di Spellcraft, costo di sviluppo, semi, fattori, dadi vita e tabelle (R-292, lotto 8).\n\n")
    t35 += "\n".join(blocchi("incantesimi", inc) + blocchi("semi", semi) + blocchi("classi", cl))
    t1e = (f"# sistemi/pf1e/dati/incantesimi_mitici.toml — le versioni mitiche degli incantesimi\n#\n"
           f"# GENERATO da plans/esperimenti/r292-mitico-epico/estrai_mitico_epico.py da PRD PF1e, Mythic Adventures,\n"
           f"# mythic_spell_details ({PRD}, Open Game Content, OGL 1.0a). Non si corregge a mano.\n"
           f"# Solo il nome dell'incantesimo di base, i moltiplicatori di tier citati dal testo e gli usi di potere mitico\n"
           f"# in piu'; nessuna descrizione (R-292, lotto 8).\n\n")
    t1e += "\n".join(blocchi("incantesimi_mitici", mit))
    return inc, semi, cl, mit, {ROOT / "sistemi/dnd35/dati/epico.toml": t35, ROOT / "sistemi/pf1e/dati/incantesimi_mitici.toml": t1e}


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 2:
        print(__doc__)
        return 2
    inc, semi, cl, mit, testi = costruisci(Path(args[0]), Path(args[1]))
    print(f"3.5: {len(inc)} incantesimi epici, {len(semi)} semi, {len(cl)} classi epiche · PF1e: {len(mit)} incantesimi mitici")
    if "--scrivi" in argv:
        for p, t in testi.items():
            p.write_text(t, encoding="utf-8")
        print("scritti:", ", ".join(str(p.relative_to(ROOT)) for p in testi))
    if "--check" in argv:
        err = [str(p.relative_to(ROOT)) for p, t in testi.items() if not p.exists() or p.read_text(encoding="utf-8") != t]
        if err:
            print("ERRORE: diversi da quelli dell'estrattore:", err)
            return 1
        print("ok: i toml sono quelli che l'estrattore produce")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
