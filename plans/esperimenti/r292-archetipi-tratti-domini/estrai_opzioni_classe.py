#!/usr/bin/env python3
"""R-292 lotto 7: archetipi di classe, tratti, domini e sottodomini di PF1e come nomi e numeri.

Uso: estrai_opzioni_classe.py PRD_DIR [--scrivi] [--check]
  PRD_DIR    la cache di devonjones/PSRD-Data (book-*.db)
Senza --scrivi stampa i conti; con --scrivi riscrive i tre toml (archetipi, tratti, domini); con
--check esce 1 se i toml su disco non sono quelli che l'estrattore produce.

Solo nomi e numeri, nessuna descrizione (ADR-0126). Degli archetipi: classe, libro, le capacita'
con il livello a cui arrivano e i nomi di cio' che sostituiscono o modificano (le frasi del PRD
«replaces X and Y», tagliate al nome, non una descrizione). Dei tratti: categoria, libro e il
bonus numerico quando il testo ne dichiara uno («+1 trait bonus»); senza bonus, il motivo e il numero che il
PRD scrive (R-397). Dei domini: libro, dominio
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


_ORDINALE = r"\d+(?:st|nd|rd|th)(?:-(?:level\b)?|\s+level\b)?"
_ELENCO_LIVELLI = re.compile(rf"{_ORDINALE}(?:(?:,\s*(?:and\s+|or\s+)?|\s+(?:and|or)\s+){_ORDINALE})+(?:[\s-]levels?\b)?")


def _compatta_livelli(frase: str) -> str:
    """Un elenco di livelli resta dentro il nome della capacita', senza essere spezzato alle virgole.

    «gained at 1st, 3rd, and 7th levels» diventa «gained at lv 1/3/7»: i numeri sono quelli del PRD.
    """
    frase = re.sub(r"\s+with the following\b.*", "", frase)  # segue la lista nuova, non cio' che si sostituisce
    frase = _ELENCO_LIVELLI.sub(lambda m: "lv " + "/".join(re.findall(r"\d+", m.group(0))), frase)
    frase = re.sub(r",?\s+and every (\w+) levels thereafter", r" (+every \1)", frase)
    return re.sub(r"\b(first|second|third|fourth) and (second|third|fourth)\b", r"\1/\2", frase)


def _frasi(testo: str, verbo: str) -> list[str]:
    out = []
    for m in re.finditer(rf"\b(?:{verbo})\s+(?:the\s+)?(.+?)(?:\.|;|$)", testo, re.I):
        for p in re.split(r",\s*(?:and\s+|or\s+)?|\s+(?:as well as|and|or)\s+", _compatta_livelli(m.group(1))):
            p = re.sub(r"^(?:as well as\s+)?(?:(?:the|a|an|her|his|its|their|your)\s+)?", "", p.strip(), flags=re.I).strip(" .")
            p = re.sub(r"\s+[+-]\d+$", "", p)  # «poison resistance +2» e' il nome con il valore; «+4», «+6» soli non sono nomi
            if 2 <= len(p) <= 60 and not re.match(r"^[+-]\d", p):
                out.append(p)
    return out


# ---------------------------------------------------------------- archetipi
def _lista_nuova(testo: str) -> list[dict]:
    """La lista che segue «replaces X with the following:»: non e' cio' che si sostituisce, ma e' un dato.

    Solo nomi e livelli, nei due modi in cui il PRD li scrive: «4th- nome , 6th- nome» per gli
    incantesimi, «nome, nome. At 6th level, ...: nome, nome» per i talenti.
    """
    m = re.search(r"\breplaces\b[^.:]*?\bwith the following:\s*(.+)", testo)
    if not m:
        return []
    if re.match(r"\d+(?:st|nd|rd|th)-", m.group(1)):
        coda = m.group(1).split(".")[0]
        return [{"nome": n.strip(" ,"), "livello": int(lv)}
                for lv, n in re.findall(r"(\d+)(?:st|nd|rd|th)-\s*([^,]+)", coda)]
    out = []
    for i, periodo in enumerate(re.split(r"\.(?:\s+|$)", m.group(1))):
        livello = None
        if i:  # dopo il primo periodo entrano solo quelli che aggiungono una lista a un livello
            if not (piu := re.match(r"At (\d+)(?:st|nd|rd|th) level, [^:]*:\s*(.+)", periodo)):
                continue
            livello, periodo = int(piu.group(1)), piu.group(2)
        for n in re.split(r",\s*(?:and\s+)?|\s+and\s+", periodo):
            out.append({"nome": n.strip(), **({"livello": livello} if livello else {})})
    return out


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
                if (nuova := _lista_nuova(testo)):
                    voce["lista_nuova"] = nuova
                capacita.append(voce)
            out.append({"nome": nome, "classe": classe, "libro": _libro(f), "capacita": capacita})
    return sorted(out, key=lambda a: (a["classe"], a["nome"].lower(), a["libro"]))


# ---------------------------------------------------------------- tratti
# Un tratto senza bonus dichiara perche', e il numero che il PRD scrive (`valore`). Il motivo e' nostro,
# il numero si legge dal testo con l'espressione accanto: se il testo non la soddisfa, l'estrattore si ferma.
_SENZA_BONUS = {
    "Adopted": ("concede un tratto di razza: nessun numero", None),
    "Air-Touched": ("riduzione del danno, non un bonus", r"DR (\d+)/"),
    "Alchemical Intuition": ("bonus variabile, pari al modificatore di Carisma", None),
    "Arcane Revitalization": ("punti arcani recuperati", r"regain (\d+) arcane"),
    "Armor Expert": ("riduzione della penalita' di armatura alle prove", r"check penalty by (\d+)"),
    "Ascendant Recollection": ("aumento del livello effettivo", r"(\d+) level higher"),
    "Beacon of Faith": ("aumento del livello dell'incantatore", r"(\d+) levels higher"),
    "Black Powder Bravado": ("concede di ritirare il dado: nessun numero", None),
    "Black Powder Interjection": ("punti grinta recuperati", r"regain (\d+) grit"),
    "Bruising Intellect": ("cambia la caratteristica di un'abilita': nessun numero", None),
    "Cross-Disciplined": ("aumento del livello dell'incantatore", r"(\d+) level higher"),
    "Cross-Knowledge": ("aumento del livello dell'incantatore", r"(\d+) level higher"),
    "Easy Way or the Hard Way": ("penalita' ridotta: e' il valore nuovo", r"only a -(\d+) penalty"),
    "Enduring Mutagen": ("minuti di durata in piu' per livello", r"(\d+) additional minute"),
    "Faith's Hunter": ("round di durata in piu'", r"by (\d+) round"),
    "Fate's Favored": ("aumento di un bonus di fortuna gia' presente", r"increases by (\d+)"),
    "Flame of the Dawnflower": ("danni da fuoco in piu' sui critici", r"(\d+) (?:additional )?points of fire"),
    "Focused Burn": ("danni da fuoco in piu' ogni 2d6", r"deal (\d+) additional point"),
    "Gifted Adept": ("aumento del livello dell'incantatore di un incantesimo", r"\+(\d+) caster level"),
    "Greater Link": ("metri di separazione dell'eidolon (in piedi)", r"separated by (\d+) feet"),
    "Hedge Magician": ("sconto percentuale sul costo di creazione", r"by (\d+)%"),
    "Inspired": ("concede di tirare due volte: nessun numero", None),
    "Just Like New": ("costo in mo ridotto", r"costs (\d+) gp"),
    "Killer": ("danno variabile, pari al moltiplicatore del critico", None),
    "Larger Than Life": ("aumento di taglia per Intimidire: nessun numero in cifre", None),
    "Linked Surge": ("usa il punteggio dell'eidolon: nessun bonus", None),
    "Magical Lineage": ("riduzione del livello effettivo per il metamagico", r"as (\d+) lower"),
    "Magical Talent": ("concede un trucchetto: nessun numero", None),
    "Malleable Magic": ("punti arcani recuperati", r"regain (\d+) arcane"),
    "Martial Performer": ("concede di scegliere un talento: nessun numero", None),
    "Never Stop Shooting": ("concede di agire sotto 0 pf: nessun bonus", None),
    "Oathbound": ("concede di ritirare il dado: nessun numero", None),
    "Outlander": ("il bonus dipende dall'opzione scelta: sta in `opzioni`", None),
    "Planar Savant": ("cambia la caratteristica di un'abilita': nessun numero", None),
    "Pragmatic Activator": ("cambia la caratteristica di un'abilita': nessun numero", None),
    "Resilient Caster": ("aumento del livello dell'incantatore contro il dissolvere", r"(\d+) level higher"),
    "Rich Parents": ("oro iniziale in mo", r"to (\d+) gp"),
    "Sacred Touch": ("concede un'azione: nessun numero", None),
    "Shrouded Casting": ("concede l'effetto di un talento: nessun numero", None),
    "Storm-Touched": ("riduzione del danno, non un bonus", r"DR (\d+)/"),
    "Earth-Touched": ("riduzione del danno, non un bonus", r"DR (\d+)/"),
    "Flame-Touched": ("riduzione del danno, non un bonus", r"DR (\d+)/"),
    "Water-Touched": ("riduzione del danno, non un bonus", r"DR (\d+)/"),
    "Surface Stranger": ("riduzione percentuale della probabilita' di mancare", r"by (\d+)%"),
    "Tenacious Shifting": ("round di durata in piu'", r"by (\d+) rounds"),
    "Tireless Avenger": ("CD base della marcia forzata", r"is (\d+) \+"),
    "Tireless Logic": ("concede di tirare due volte: nessun numero", None),
    "Unscathed": ("aumento delle resistenze all'energia", r"by (\d+) points"),
    "Unseen but Not Undone": ("concede l'effetto di un talento: nessun numero", None),
    "Unstable Mutagen": ("effetto a tabella su un d6: nessun bonus fisso", None),
    "Voice of Monsters": ("concede un incantesimo: nessun numero", None),
    "Volatile Conduit": ("danni extra a dado", r"(\d+d\d+) points of extra damage"),
    "Wisdom in the Flesh": ("cambia la caratteristica di un'abilita': nessun numero", None),
    "Worldly": ("concede di tirare due volte: nessun numero", None),
    "Wrecking Wrath": ("aggiunge il modificatore di Forza: variabile", None),
}


def _bonus(testo: str) -> dict:
    """Il bonus che il PRD scrive: «+N trait bonus», «+N [tipo] bonus», o un numero detto «trait bonus»."""
    if m := re.search(r"\+(\d+) trait bonus", testo):
        return {"bonus": int(m.group(1))}
    if m := re.search(r"\+(\d+)(?:-foot)? (?:(dodge|enhancement) )?bonus", testo):
        return {"bonus": int(m.group(1)), **({"tipo_bonus": m.group(2)} if m.group(2) else {})}
    if re.search(r"\bis (?:a )?trait bonus", testo):
        if m := re.search(r"additional (\d+) point|\b(\d+) additional point|increase the bonus by (\d+)", testo):
            return {"bonus": int(next(g for g in m.groups() if g))}
    return {}


def _sugli_incantesimi(testo: str) -> dict:
    """Il secondo effetto di un'opzione: N incantesimi scelti, con livello dell'incantatore e CD aumentati."""
    m = re.search(r"pick (\w+) spells.*?\+(\d+) caster level.*?save DCs.*?\+(\d+) bonus", testo)
    if not m:
        return {}
    quanti = {"two": 2, "three": 3, "four": 4}[m.group(1)]
    return {"incantesimi_scelti": quanti, "livello_incantatore": int(m.group(2)), "cd": int(m.group(3))}


def _senza_bonus(nome: str, testo: str, opzioni: list[tuple[str, str]]) -> dict:
    motivo, espressione = _SENZA_BONUS[nome]  # un tratto nuovo senza motivo ferma l'estrattore
    voce = {"motivo": motivo}
    if espressione:
        m = re.search(espressione, testo)
        if not m:
            raise ValueError(f"tratto {nome}: il testo del PRD non porta il numero atteso")
        v = m.group(1)
        voce["valore"] = int(v) if v.isdigit() else v
    if nome == "Outlander":
        voce["opzioni"] = [{"nome": n, **_bonus(t), **_sugli_incantesimi(t)} for n, t in opzioni]
    return voce


def tratti(prd_dir: Path) -> list[dict]:
    out, visti = [], set()
    for f in sorted(glob.glob(str(prd_dir / "book-*.db"))):
        c = sqlite3.connect(f)
        for sid, nome, cat, body in c.execute("select section_id, name, subtype, body from sections where type='trait' order by lft"):
            chiave = (nome.lower(), cat or "", _libro(f))
            if chiave in visti:
                continue
            visti.add(chiave)
            testo = _norm(body)
            voce = {"nome": nome, "categoria": cat or "", "libro": _libro(f)}
            opzioni = [(n, _norm(b)) for n, t, _, b in _discendenti(c, sid) if t == "section"]
            voce.update(_bonus(testo) or _senza_bonus(nome, testo, opzioni))
            out.append(voce)
    return sorted(out, key=lambda a: (a["categoria"], a["nome"].lower(), a["libro"]))


# ---------------------------------------------------------------- domini
def _incantesimi(testo: str) -> dict[str, str]:
    out = {}
    for m in re.finditer(r"(\d+)(?:st|nd|rd|th)(?:\s+level\b)?\s*-?\s*(.+?)(?=,\s*\d+(?:st|nd|rd|th)(?:\s+level\b)?\s*-|\.\*?\s*$|$)", testo):
        nome = re.sub(r"\s*\(.*?\)", "", m.group(2)).replace("*", "").strip(" .,")  # «*» e' il richiamo a una nota
        if nome:
            out[m.group(1)] = nome
    return out


def domini(prd_dir: Path) -> list[dict]:
    out, visti = [], set()
    for f in sorted(glob.glob(str(prd_dir / "book-*.db"))):
        c = sqlite3.connect(f)
        # i domini etichettati, piu' le sezioni con incantesimi di dominio che il PRD non etichetta (Bestiary 4)
        for sid, nome, st in c.execute(
                "select section_id, name, subtype from sections where subtype in ('cleric_domain','cleric_subdomain','druid_domain') "
                "or (subtype is null and section_id in (select parent_id from sections where name in ('Domain Spells','Replacement Domain Spells'))) "
                "order by lft"):
            associato = None
            if st not in TIPO_DOMINIO:
                m = re.match(r"(.+) \((.+) Subdomain\)$", nome)
                nome, associato, st = (m.group(1), m.group(2), "cleric_subdomain") if m else (nome, None, "cleric_domain")
            base = re.sub(r" (?:Sub)?[Dd]omain$", "", nome)
            chiave = (base.lower(), st, _libro(f))
            if chiave in visti:
                continue
            visti.add(chiave)
            voce = {"nome": base, "tipo": TIPO_DOMINIO[st], "libro": _libro(f)}
            if associato:
                voce["dominio_associato"] = associato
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
                    # il corsivo spezza i nomi a meta' parola («telepor</i><i>t»): via senza spazio
                    spells = _incantesimi(_norm(re.sub(r"</?i>", "", body or "")))
                elif n == "Replacement Power" and (m := re.search(r"replaces the (.+?) (?:power|ability)", testo)):
                    voce["sostituisce_potere"] = m.group(1)
            voce["poteri"], voce["incantesimi"] = poteri, spells
            out.append(voce)
    return sorted(out, key=lambda a: (a["tipo"], a["nome"].lower(), a["libro"]))


# ---------------------------------------------------------------- scrittura
def _val(v) -> str:
    if isinstance(v, dict):
        return "{ " + ", ".join(f"{k} = {_val(x)}" for k, x in v.items()) + " }"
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
             ROOT / "sistemi/pf1e/dati/tratti.toml": testo_toml("tratti", "tratti", t, {"opzioni": "opzioni"}),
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
