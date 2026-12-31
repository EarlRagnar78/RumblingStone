#!/usr/bin/env python3
"""R-292 lotto 8: incantesimi mitici di PF1e e livello epico del 3.5 come nomi e numeri.

Uso: estrai_mitico_epico.py SRD35_DIR PRD_DIR [--scrivi] [--check]
  SRD35_DIR  la cache di olimot/srd-v3.5-md (epic/: epic-spells, epic-classes, epic-prestige-classes,
             epic-magic-items-1 e -2)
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
import math
import re
import sqlite3
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRD = "olimot/srd-v3.5-md@c7f30a0c"
PRD = "devonjones/PSRD-Data@76ea4784"
sys.path.insert(0, str(ROOT / "scripts"))
import errata_srd  # noqa: E402  le errata ufficiali stanno sopra la copia SRD (ADR-0206)


def _norm(s: str | None) -> str:
    s = re.sub(r"<[^>]+>", " ", s or "")
    # tutti i trattini che la copia SRD usa come meno, compreso quello non separabile (U+2011)
    s = re.sub("[\u2010-\u2015\u2212]", "-", html.unescape(s)).replace("\u2019", "'")
    # la copia SRD scrive due volte «(x» con un glifo del font Symbol (U+F028, area privata): senza, il «x5» si perde
    s = s.replace("\uf028", "(x")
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
    delta = [_int(a or b) for a, b in re.findall(r"([+-]\d[\d,]*) DC|DC ([+-]\d+)", testo)]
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


def _conti_che_non_tornano(x: dict) -> list[str]:
    """Le regole di «Developing Epic Spells»: CD = (semi + fattori) x moltiplicatori - mitiganti,
    costo 9.000 mo per punto di CD, PE = costo/25. Dove la voce scritta non torna, si dice."""
    note = []
    su = sum(s["cd"] for s in x["semi"]) + sum(f for f in x["fattori_cd"] if f > 0)
    cd = su * math.prod(x["moltiplicatori_cd"]) + sum(f for f in x["fattori_cd"] if f < 0)
    if cd != x["cd_spellcraft"]:
        note.append(f"CD di Spellcraft: scritta {x['cd_spellcraft']}, semi e fattori danno {cd}")
    mo = 9000 * x["cd_spellcraft"]
    if x["sviluppo_mo"] != mo:
        note.append(f"costo: scritto {x['sviluppo_mo']} mo, 9.000 mo per punto di CD danno {mo}")
    if x["sviluppo_xp"] != x["sviluppo_mo"] // 25:
        note.append(f"PE: scritti {x['sviluppo_xp']}, costo/25 dà {x['sviluppo_mo'] // 25}")
    return note


def annota_conti(testo: str) -> str:
    """Scrive `discorde` sugli incantesimi dopo le errata, così il conto si fa sui numeri corretti."""
    for x in tomllib.loads(testo)["incantesimi"]:
        if note := _conti_che_non_tornano(x):
            inizio = testo.index(f'[[incantesimi]]\nnome = {_val(x["nome"])}\n')
            fine = testo.index("\n\n", inizio)
            testo = testo[:fine] + f"\ndiscorde = {_val('; '.join(note))}" + testo[fine:]
    return testo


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
FUSI = {"Spell Penetration Spell Stowaway": ["Spell Penetration", "Spell Stowaway"],
        "Automatic Silent Spell Automatic Still Spell": ["Automatic Silent Spell", "Automatic Still Spell"]}


def _spezza_fusi(classi: list[dict]) -> list[dict]:
    for c in classi:
        if "talenti_bonus" in c:
            c["talenti_bonus"] = [x for t in c["talenti_bonus"] for x in FUSI.get(t, [t])]
    return classi


# ---------------------------------------------------------------- 3.5: oggetti magici epici (R-398)
# (file, titolo sotto cui stanno le voci in grassetto, categoria)
SEZIONI = [(1, "Epic Armor and Shield Special Ability Descriptions", "abilita_armatura"),
           (1, "Specific Armors and Shields", "armatura"),
           (1, "Epic Weapon Special Ability Descriptions", "abilita_arma"),
           (1, "Specific Weapons", "arma"),
           (1, "Nonepic Magic Item", "anello"),
           (1, "Epic Ring Descriptions", "anello"),
           (1, "Epic Rod Descriptions", "verga"),
           (2, "Epic Staff Descriptions", "bastone"),
           (2, "Epic Wondrous Item Descriptions", "meraviglioso"),
           (2, "Minor Artifacts", "artefatto_minore"),
           (2, "Major Artifacts", "artefatto_maggiore")]
# tabelle dei prezzi base: didascalia → colonne (la prima colonna della fonte è il d%, che non serve)
TABELLE_BASE = [(1, "Armor and Shields"), (1, "Epic Armor and Shields"), (1, "Weapons"), (1, "Epic Weapons"),
                (2, "Epic Scroll Spell Levels")]
# tabelle casuali che ripetono il prezzo dei singoli oggetti: servono a scoprire i refusi
TABELLE_PREZZI = [(1, "Specific Epic Magic Armor and Shields", "armatura"), (1, "Specific Weapons", "arma"),
                  (1, "Epic Rings", "anello"), (1, "Epic Rods", "verga"), (2, "Epic Staffs", "bastone"),
                  (2, "Epic Wondrous Items", "meraviglioso")]
_NUM = r"(\d[\d,]*)"


def _sezione(testo: str, titolo: str) -> str:
    m = re.search(rf"^(#+) {re.escape(titolo)}\s*$", testo, re.M)
    fine = re.compile(r"^#{1,%d} " % len(m.group(1)), re.M).search(testo, m.end())
    return testo[m.end():fine.start() if fine else len(testo)]


def _voci_grassetto(sezione: str) -> list[tuple[str, str]]:
    pezzi = re.split(r"^\*\*([^*\n]+?):\*\*", sezione, flags=re.M)
    return [(n.strip(), re.split(r"^#+ ", c, flags=re.M)[0]) for n, c in zip(pezzi[1::2], pezzi[2::2])]


def _campo(blocco: str, nome: str) -> "str | None":
    """Il testo dopo l'ultima etichetta `nome:`, fino al campo seguente («;» o punto di fine frase)."""
    trovati = list(re.finditer(rf"{nome}:", blocco))
    if not trovati:
        return None
    resto = blocco[trovati[-1].end():].split("\n")[0]
    return re.split(r";|\.(?!\d)|Cost to Create|Weight", resto)[0].strip()


def _oggetto(nome: str, categoria: str, blocco: str) -> dict:
    v: dict = {"nome": nome, "categoria": categoria}
    pulito = blocco.replace("\\", "").replace("_", "").replace("*", "")
    if categoria == "artefatto_maggiore":
        return v
    li = _campo(pulito, "Caster Level")
    if not li and (li := _campo(pulito, "Manifester Level")):
        v["li_tipo"] = "manifestatore"
    if li:
        coppie = re.findall(r"(\d+)(?:st|nd|rd|th)(?:\s*\(([^)]*)\))?", li)
        if len(coppie) == 1:
            v["li"] = int(coppie[0][0])
        else:
            v["li_varianti"] = [{"variante": _norm(x), "li": int(n)} for n, x in coppie]
    prezzo = _campo(pulito, "Market Price")
    if prezzo and "bonus" in prezzo:
        v["bonus_prezzo"] = [{"variante": _norm(x), "bonus": int(n)}
                             for n, x in re.findall(r"\+\s*(\d+) bonus(?:\s*\(([^)]*)\))?", prezzo)]
    elif prezzo:
        coppie = re.findall(rf"{_NUM}(?:\s*gp)?(?:\s*\(([^)]*)\))?", prezzo)
        if len(coppie) == 1:
            v["prezzo_mo"] = _int(coppie[0][0])
        else:
            v["prezzi"] = [{"variante": _norm(x), "mo": _int(n)} for n, x in coppie]
    if (inizio := pulito.rfind("Cost to Create:")) >= 0:
        costi = re.findall(rf"{_NUM} gp \+ {_NUM} XP(?:\s*\(([^)]*)\))?", pulito[inizio:].split("\n")[0])
        if len(costi) == 1:
            v["creare_mo"], v["creare_pe"] = _int(costi[0][0]), _int(costi[0][1])
        elif costi:
            v["creare"] = [{"variante": _norm(x), "mo": _int(mo), "pe": _int(pe)} for mo, pe, x in costi]
    peso = re.search(r"Weight: ([\d/]+) lb", pulito)
    if peso:
        v["peso_lb"] = peso.group(1)
    return v


def _righe_tabella(testo: str, didascalia: str) -> list[list[str]]:
    m = re.search(rf"<table[^>]*><caption>Table: {re.escape(didascalia)}</caption>(.*?)</table>", testo, re.S)
    return [[_norm(re.sub(r"<sup>.*?</sup>", "", c)) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
            for tr in re.findall(r"<tr>(.*?)</tr>", m.group(1), re.S)]


def tabelle_oggetti(testi: dict) -> list[dict]:
    out = []
    for f, didascalia in TABELLE_BASE:
        righe = _righe_tabella(testi[f], didascalia)
        if didascalia == "Epic Scroll Spell Levels":
            colonne, dati = righe[0][1:], [r[1:] for r in righe[1:] if len(r) == 5 and r[1].endswith("th")]
        else:
            colonne = righe[0][1:3]
            dati = [r[1:3] for r in righe[1:] if len(r) == 3 and re.match(r"\+\d", r[1])]
        out.append({"nome": didascalia, "colonne": colonne, "righe": dati})
    return out


def _chiave(nome: str) -> str:
    return re.sub(r"^the ", "", nome.lower().replace("\u2019", "'"))


def _trova(indice: dict, categoria: str, nome: str) -> "tuple[dict | None, str]":
    """La voce di tabella nella descrizione: «+6», «(acid)» e «V» sono varianti; «Epic protection» è «Protection»."""
    m = re.match(r"^(.*?)(?: (\+\d+)| \((.+)\)| ([ivx]+))$", nome)
    candidati = [(nome, "")] + ([(m.group(1), next(x for x in m.groups()[1:] if x))] if m else [])
    for base, variante in candidati:
        for k in (base, re.sub(r"^epic ", "", base)):
            if o := indice.get((categoria, k)):
                return o, variante
    return None, ""


def confronta_prezzi(oggetti: list[dict], testi: dict) -> None:
    """La tabella casuale ripete il prezzo: se non torna con la descrizione restano tutti e due, dichiarati."""
    indice = {(o["categoria"], _chiave(o["nome"])): o for o in oggetti}
    for f, didascalia, categoria in TABELLE_PREZZI:
        for r in _righe_tabella(testi[f], didascalia)[1:]:
            if len(r) != 3:
                continue
            nome, mo = _chiave(r[1]), _int(re.match(_NUM, r[2]).group(1))
            o, variante = _trova(indice, categoria, nome)
            if not o:
                raise ValueError(f"tabella «{didascalia}»: nessuna descrizione per «{r[1]}»")
            if "prezzo_mo" in o:
                if o["prezzo_mo"] != mo:
                    o["prezzo_tabella_mo"] = mo
                    o["discorde"] = f"la descrizione scrive {o['prezzo_mo']} mo, la tabella casuale {mo} mo"
                continue
            scritti = {x["mo"] for x in o["prezzi"] if not variante or variante in x["variante"].lower().split()}
            if mo not in scritti:
                o["discorde"] = f"la tabella casuale scrive {mo} mo per «{r[1]}», la descrizione no"


# oltre questo scarto non basta il materiale comune, che il prezzo della formula esclude
SCARTO_PE = 50


def confronta_pe(oggetti: list[dict]) -> None:
    """La fonte scrive la formula (PE = prezzo/100 + 10.000) e i PE di ogni oggetto: dove non tornano, si dice."""
    for o in oggetti:
        if "creare_pe" in o and "prezzo_mo" in o:
            attesi = o["prezzo_mo"] // 100 + 10000
            if abs(attesi - o["creare_pe"]) > SCARTO_PE:
                nota = f"PE di creazione: scritti {o['creare_pe']}, la formula prezzo/100 + 10.000 dà {attesi}"
                o["discorde"] = f"{o['discorde']}; {nota}" if "discorde" in o else nota


def oggetti_epici(srd_dir: Path) -> tuple[list[dict], list[dict]]:
    testi = {f: (srd_dir / "epic" / f"epic-magic-items-{f}.md").read_text(encoding="utf-8") for f in (1, 2)}
    out = []
    for f, titolo, categoria in SEZIONI:
        for nome, blocco in _voci_grassetto(_sezione(testi[f], titolo)):
            v = _oggetto(nome, categoria, blocco)
            if titolo == "Nonepic Magic Item":
                v["epico"] = False
            out.append(v)
    confronta_prezzi(out, testi)
    confronta_pe(out)
    return out, tabelle_oggetti(testi)


# ---------------------------------------------------------------- 3.5: classi di prestigio epiche (R-398)
PAROLE = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "ten": 10}
# «gains a bonus feat ... every N levels after X» (oltre il 10°) e «at Xth level and ... every N thereafter»
_OLTRE = r"every (\w+) levels (?:after|higher than) (\d+)"
_PRIMO = r"bonus feat at (\d+)(?:st|nd|rd|th) level and an additional bonus feat every (\w+) levels? thereafter"


def _numero(s: str) -> int:
    return PAROLE[s] if s in PAROLE else int(s)


def _talenti(elenco: str) -> list[str]:
    pulito = _norm(elenco.replace("\\", "")).replace("†", "")
    nomi = [re.sub(r"^and ", "", x.strip()) for x in pulito.split(",")]
    return [y for x in nomi if x for y in FUSI.get(x, [x])]


def _classe_prestigio(nome: str, blocco: str) -> dict:
    epica = not nome.startswith("Epic ") or "### Requirements" in blocco
    v: dict = {"nome": nome, "tipo": "epica" if epica else "progressione",
               "dado_vita": int(re.search(r"\*\*Hit Die:\*\* d(\d+)", blocco).group(1)),
               "punti_abilita": int(re.search(r"\*\*Skill Points at Each (?:Additional )?Level:\*\* (\d+)", blocco).group(1))}
    tab = re.search(r"<table class.*?</table>|<table data-debug.*?</table>", blocco, re.S).group(0)
    righe = [[_norm(x) for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
             for tr in re.findall(r"<tr>(.*?)</tr>", tab, re.S)]
    talento = re.search(r"\*\*Bonus Feats?:\*\*(.*)", blocco)
    if talento:
        frase = talento.group(1).replace("everyfive", "every five")   # refuso del Dwarven Defender
        if m := re.search(_PRIMO, frase):
            primo, ogni, oltre = int(m.group(1)), _numero(m.group(2)), None
        else:
            m = re.search(_OLTRE, frase)
            ogni, oltre = _numero(m.group(1)), int(m.group(2))
            primo = oltre + ogni
        livelli_tabella = [int(re.match(r"\d+", r[0]).group(0)) for r in righe[1:] if "bonus feat" in r[1].lower()]
        fine = int(re.match(r"\d+", righe[-1][0]).group(0))
        attesi = list(range(primo, fine + 1, ogni))
        v["talento_bonus_ogni"] = ogni
        if oltre is not None:
            v["talento_bonus_oltre"] = oltre
        if attesi == livelli_tabella:
            v["talento_bonus_primo"] = primo
        else:
            testo = f"ogni {ogni} livelli oltre il {oltre}°" if oltre is not None else f"dal {primo}° ogni {ogni} livelli"
            in_tabella = ", ".join(f"{n}°" for n in livelli_tabella) or "nessun livello"
            v["discorde"] = f"talento bonus: il testo dice {testo}; la tabella lo segna a: {in_tabella}"
    lista = re.search(r"Bonus Feat List:?[_*]*\s*(.+?)\.(?:\s|$)", blocco) or re.search(r"following list: (.+?)\.(?:\s|$)", blocco)
    if lista:
        v["talenti_bonus"] = _talenti(lista.group(1))
    v["colonne"], v["righe"] = righe[0], righe[1:]
    return v


def classi_prestigio(srd_dir: Path) -> list[dict]:
    t = (srd_dir / "epic" / "epic-prestige-classes.md").read_text(encoding="utf-8")
    # «## Epic Prestige Classes» apre la sezione delle nove classi solo epiche, non è una classe
    return [_classe_prestigio(n, "\n".join(r)) for n, r in _blocchi(t, "##") if n != "Epic Prestige Classes"]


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
    ogg, tab = oggetti_epici(srd_dir)
    pre = classi_prestigio(srd_dir)
    t35 = (f"# sistemi/dnd35/dati/epico.toml — il livello epico del 3.5\n#\n"
           f"# GENERATO da plans/esperimenti/r292-mitico-epico/estrai_mitico_epico.py da SRD 3.5, Epic Spells, Epic Class\n"
           f"# Progressions, Epic Prestige Class Progressions e Epic Magic Items ({SRD}, Open Game Content, OGL 1.0a). Non si corregge a mano.\n"
           f"# Solo nome e numeri: CD di Spellcraft, costo di sviluppo, semi, fattori, dadi vita e tabelle (R-292, lotto 8),\n"
           f"# prezzi, livelli d'incantatore e progressioni di prestigio (R-398). `discorde` = la fonte si contraddice.\n\n")
    t35 += "\n".join(blocchi("incantesimi", inc) + blocchi("semi", semi) + blocchi("classi", cl)
                     + blocchi("oggetti", ogg) + blocchi("tabelle_oggetti", tab) + blocchi("classi_prestigio", pre))
    rel = "sistemi/dnd35/dati/epico.toml"
    t35 = annota_conti(errata_srd.applica(t35, rel))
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
