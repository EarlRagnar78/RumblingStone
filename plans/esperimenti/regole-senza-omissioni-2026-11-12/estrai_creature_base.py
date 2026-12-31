#!/usr/bin/env python3
"""estrai_creature_base.py — le creature base dell'SRD 3.5 per il plugin (ADR-0126, lotto 5).

Legge i blocchi di statistiche di `monsters/*.md` dell'SRD in cache (tabelle
HTML, una colonna per creatura), o la tabella `creature_details` dei Bestiary di
PSRD-Data, e scrive `sistemi/<sistema>/dati/creature_base.toml`: taglia, tipo,
sottotipi, dadi vita razziali, armatura naturale, caratteristiche, attacchi
naturali col dado, modificatore di livello (solo 3.5) e grado di sfida.

Uso:  python3 -I estrai_creature_base.py srd <cartella monsters dell'SRD> > sistemi/dnd35/dati/creature_base.toml
      python3 -I estrai_creature_base.py prd <cartella di PSRD-Data>      > sistemi/pf1e/dati/creature_base.toml
      python3 -I estrai_creature_base.py epic <cartella epic dell'SRD>    > sistemi/dnd35/dati/creature_base_epiche.toml

Il modo `epic` (R-400) legge i blocchi di epic-monsters-*.md, e scrive anche le intestazioni escluse col
motivo e i numeri che la fonte non dà o dà in modo contraddittorio.

Solo numeri e nomi: nessun testo descrittivo. Le colonne «N°-Level Classe» sono
personaggi d'esempio con livelli di classe, non creature base, e si saltano.
"""
from __future__ import annotations

import contextlib
import io
import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import errata_srd  # noqa: E402  (ADR-0206)

TAGLIE = ("Fine", "Diminutive", "Tiny", "Small", "Medium", "Large", "Huge", "Gargantuan", "Colossal")
TIPI = ("aberration", "animal", "construct", "dragon", "elemental", "fey", "giant", "humanoid",
        "magical beast", "monstrous humanoid", "ooze", "outsider", "plant", "undead", "vermin")
#: i nomi degli attacchi naturali dell'SRD (singolare); il resto sono armi
NATURALI = ("bite", "claw", "slam", "gore", "tail slap", "tail", "sting", "wing", "tentacle", "hoof", "talon",
            "slap", "pincer", "butt", "ram", "rake", "tongue", "arm", "tendril", "stamp", "snake bite",
            "tail sweep", "crush", "kick", "horn", "antler", "beak", "foreclaw", "vine")
_PLURALI = {"claws": "claw", "slams": "slam", "tentacles": "tentacle", "hooves": "hoof", "talons": "talon",
            "wings": "wing", "pincers": "pincer", "bites": "bite", "stings": "sting", "arms": "arm",
            "tendrils": "tendril", "tails": "tail", "tail slaps": "tail slap", "gores": "gore", "slaps": "slap",
            "snake bites": "snake bite", "kicks": "kick", "horns": "horn", "antlers": "antler",
            "foreclaws": "foreclaw", "vines": "vine", "snakes": "snake"}
CAR = (("Str", "for"), ("Dex", "des"), ("Con", "cos"), ("Int", "int"), ("Wis", "sag"), ("Cha", "car"))


def _celle(riga: str) -> "list[str]":
    return [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", c))).strip().replace("–", "-").replace("—", "-")
            for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", riga, flags=re.S)]


def _attacchi(testo: str) -> "dict[str, dict]":
    out: dict[str, dict] = {}
    for n, nome, dado in re.findall(r"(?:(\d+) )?([A-Za-z][A-Za-z ]*?) [+-]\d+(?:/[+-]\d+)* (?:melee|ranged)(?: touch)? "
                                    r"\((\d+d\d+)", testo):
        k = re.sub(r"^(?:and|or|plus) ", "", nome.strip().lower())
        k = _PLURALI.get(k, k)
        if k in NATURALI and k not in out:
            out[k] = {"dado": dado, "n": int(n) if n else 1}
    return out


def creature(cartella: Path) -> "dict[str, dict]":
    out: dict[str, dict] = {}
    for f in sorted(cartella.glob("*.md")):
        testo = f.read_text(encoding="utf-8")
        for m_tab in re.finditer(r"<table.*?</table>", testo, flags=re.S):
            tab = m_tab.group(0)
            if "Hit Dice" not in tab:
                continue
            righe = [_celle(r) for r in re.findall(r"<tr>(.*?)</tr>", tab, flags=re.S)]
            righe = [r for r in righe if r]
            if len(righe) < 3 or righe[0][0] != "":
                continue
            if any(re.match(t + r"\b", c) for c in righe[0][1:] for t in TAGLIE):
                # una creatura sola: la tabella parte dalla riga del tipo, il nome è il titolo sopra
                titoli = re.findall(r"^#{1,6} +(.+?) *$", testo[:m_tab.start()], flags=re.M)
                if not titoli or len(righe[0]) != 2:
                    continue
                righe.insert(0, ["", titoli[-1]])
            per = {r[0].rstrip(":").lower(): r[1:] for r in righe[2:] if r[0]}
            for i, nome in enumerate(righe[0][1:]):
                if not nome or re.search(r"\d+(?:st|nd|rd|th)-Level", nome):
                    continue

                def v(chiave: str) -> str:
                    c = per.get(chiave, [])
                    return c[i] if i < len(c) else ""
                tipo_riga = righe[1][i + 1] if i + 1 < len(righe[1]) else ""
                taglia = next((t for t in TAGLIE if re.match(t + r"\b", tipo_riga)), None)
                tipo = next((t for t in sorted(TIPI, key=len, reverse=True) if t in tipo_riga.lower()), None)
                dv = re.match(r"(\d+|1/2|1/4)d(\d+)", v("hit dice"))
                if not (taglia and tipo and dv):
                    continue
                voce: dict = {"taglia": taglia, "tipo": tipo}
                sotto = re.search(r"\(([^)]*)\)", tipo_riga)
                if sotto:
                    voce["sottotipi"] = [s.strip().lower() for s in sotto.group(1).split(",")]
                voce["dv"] = dv.group(1) if "/" in dv.group(1) else int(dv.group(1))
                voce["dado"] = int(dv.group(2))
                nat = re.search(r"\+(\d+) natural", v("armor class"))
                voce["naturale"] = int(nat.group(1)) if nat else 0
                car = {it: int(m.group(1)) for en, it in CAR
                       if (m := re.search(en + r" (\d+)", v("abilities")))}
                if car:
                    voce["car"] = car
                att = _attacchi(v("full attack") or v("attack"))
                if att:
                    voce["attacchi"] = att
                # velocità a terra in piedi: «base speed 40 ft.» se la riga parte da quella in armatura
                vel = re.search(r"base (?:land )?speed (\d+) ft", v("speed")) or re.match(r"(\d+) ft", v("speed"))
                if vel:
                    voce["vel"] = int(vel.group(1))
                mdl = re.match(r"\+(\d+)", v("level adjustment"))
                if mdl:
                    voce["mdl"] = int(mdl.group(1))
                if "character class" in v("advancement").lower():
                    voce["avanza"] = "classe"
                gs = re.match(r"(\d+(?:/\d+)?)", v("challenge rating"))
                if gs:
                    voce["gs"] = gs.group(1) if "/" in gs.group(1) else int(gs.group(1))
                voce["fonte"] = f.name
                out.setdefault(nome.lower(), voce)
    return out


def draghi(cartella: Path) -> "dict[str, dict]":
    """La tabella «Dragon Space/Reach, Attacks, and Damage»: il dado per taglia dei draghi veri."""
    out: dict[str, dict] = {}
    for f in sorted(cartella.glob("*.md")):
        m = re.search(r"<table[^>]*>(?:(?!</table>).)*Dragon Space/Reach, Attacks, and Damage.*?</table>",
                      f.read_text(encoding="utf-8"), flags=re.S)
        if not m:
            continue
        righe = [_celle(r) for r in re.findall(r"<tr>(.*?)</tr>", m.group(0), flags=re.S)]
        colonne = [re.sub(r"^\d+ ?", "", c).lower() for c in righe[1][2:]]
        colonne = [_PLURALI.get(c, c) for c in colonne]
        for r in righe[2:]:
            if r and r[0] in TAGLIE:
                out[r[0]] = {c: {"dado": d, "n": 2 if c in ("claw", "wing") else 1}
                             for c, d in zip(colonne, r[2:]) if re.fullmatch(r"\d+d\d+", d)}
    return out


_TAGLIA_SIGLA = {"T": "Tiny", "S": "Small", "M": "Medium", "L": "Large", "H": "Huge", "G": "Gargantuan", "C": "Colossal"}


def draghi_per_eta(cartella: Path) -> "dict[str, dict]":
    """I draghi veri per colore e categoria d'età: taglia, dadi vita, caratteristiche, armatura
    naturale e grado di sfida, dalle tabelle «X Dragons by Age» e «X Dragon Abilities by Age»
    e dalla riga «Challenge Ratings» di ogni drago."""
    out: dict[str, dict] = {}
    for f in sorted(cartella.glob("*.md")):
        testo = f.read_text(encoding="utf-8")
        for m in re.finditer(r"^### (\w+) Dragon\n(.*?)(?=^### |^## |\Z)", testo, flags=re.S | re.M):
            colore, corpo = m.group(1).lower(), m.group(2)
            gs = re.search(r"\*\*Challenge Ratings?:\*\*([^\n]+)", corpo)
            per_eta = re.search(r"<table[^>]*>(?:(?!</table>).)*Dragons by Age</th>.*?</table>", corpo, flags=re.S)
            capacita = re.search(r"<table[^>]*>(?:(?!</table>).)*Abilities by Age</th>.*?</table>", corpo, flags=re.S)
            if not (gs and per_eta and capacita):
                continue
            gradi = {e.strip().lower(): int(n) for e, n in re.findall(r"([A-Za-z ]+?) (\d+)(?:;|$)", gs.group(1).strip())}
            naturale = {}
            for r in (_celle(x) for x in re.findall(r"<tr>(.*?)</tr>", capacita.group(0), flags=re.S)):
                n = re.search(r"\+(\d+) natural", r[3]) if len(r) > 3 else None
                if n:
                    naturale[r[0].lower()] = int(n.group(1))
            voci = {}
            for r in (_celle(x) for x in re.findall(r"<tr>(.*?)</tr>", per_eta.group(0), flags=re.S)):
                dv = re.match(r"(\d+)d12", r[2]) if len(r) > 8 else None
                eta = r[0].lower() if r else ""
                if not dv or r[1] not in _TAGLIA_SIGLA or eta not in gradi or eta not in naturale:
                    continue
                voci[eta] = {"taglia": _TAGLIA_SIGLA[r[1]], "dv": int(dv.group(1)), "naturale": naturale[eta],
                             "car": dict(zip(("for", "des", "cos", "int", "sag", "car"), map(int, r[3:9]))),
                             "gs": gradi[eta]}
            if voci:
                out[colore] = voci
    return out


def creature_prd(cartella: Path) -> "dict[str, dict]":
    """Le creature dei Bestiary PF1e (PSRD-Data, tabella `creature_details` di tutti i book-*.db: Bestiary, Mythic Adventures, Monster Codex, Ultimate Magic)."""
    import sqlite3
    out: dict[str, dict] = {}
    for f in sorted(cartella.glob("book-*.db")):
        con = sqlite3.connect(f"file:{f}?mode=ro", uri=True)
        con.row_factory = sqlite3.Row
        for r in con.execute("select s.name as nome, d.* from creature_details d "
                             "join sections s on s.section_id = d.section_id"):
            taglia = next((t for t in TAGLIE if (r["size"] or "").strip() == t), None)
            tipo = (r["creature_type"] or "").strip().lower()
            dv = re.search(r"\((\d+)d(\d+)", r["hp"] or "")
            if not (taglia and tipo in TIPI and dv) or r["level"] or r["super_race"]:
                continue               # con livelli di classe non è una creatura base
            voce: dict = {"taglia": taglia, "tipo": tipo}
            if r["creature_subtype"]:
                voce["sottotipi"] = [s.strip().lower() for s in r["creature_subtype"].split(",")]
            voce["dv"], voce["dado"] = int(dv.group(1)), int(dv.group(2))
            nat = re.search(r"\+(\d+) natural", r["ac"] or "")
            voce["naturale"] = int(nat.group(1)) if nat else 0
            car = {it: int(r[col]) for col, it in (("strength", "for"), ("dexterity", "des"), ("constitution", "cos"),
                                                   ("intelligence", "int"), ("wisdom", "sag"), ("charisma", "car"))
                   if (r[col] or "").strip().isdigit()}
            # Un libro scrive «13, Cha 14» nel campo Sag e lascia vuoto Car (Mythic Adventures, drago rosso giovane):
            # si leggono i due numeri; il testo che non è «N» o «N, Car M» resta scartato come prima.
            m_sag = re.fullmatch(r"(\d+), Cha (\d+)", (r["wisdom"] or "").strip())
            if m_sag and "car" not in car:
                car["sag"], car["car"] = int(m_sag.group(1)), int(m_sag.group(2))
            if car:
                voce["car"] = car
            att = _attacchi(re.sub(r" ([+-]\d+(?:/[+-]\d+)*) \(", r" \1 melee (", (r["melee"] or "").replace("–", "-")))
            if att:
                voce["attacchi"] = att
            gs = re.match(r"(\d+(?:/\d+)?)", r["cr"] or "")
            if gs:
                voce["gs"] = gs.group(1) if "/" in gs.group(1) else int(gs.group(1))
            # R-223: la velocità a terra senza armatura. «30 ft. (40 ft. base)», «30 ft. (40 ft. without armor)» e
            # «40 ft., fly 40 ft.; 60 ft., fly 60 ft. without armor» danno il numero senza armatura; altrimenti il primo
            sp = (r["speed"] or "").strip()
            vel = (re.search(r"\((\d+) ft\.? (?:base|without armor)\)", sp)
                   or re.search(r";\s*(\d+) ft\.[^;]*without armor", sp) or re.match(r"(\d+) ft", sp))
            if vel:
                voce["vel"] = int(vel.group(1))
            voce["fonte"] = f.name
            out.setdefault(r["nome"].strip().lower(), voce)
        con.close()
    return out


#: le intestazioni «## » di epic-monsters-*.md che non danno una creatura base, col motivo (R-400)
_EPICHE_ESCLUSE = {
    "Abomination": "regole del gruppo: tabella di medie per taglia, nessun blocco",
    "Dragon, Advanced": "regole di avanzamento dei draghi, nessun blocco",
    "Demilich": "modello del lich: il blocco è un mago di 21° livello",
    "Paragon Creature": "modello, nessun blocco",
    "Creating a Pseudonatural Creature": "modello; l'esempio è «Pseudonatural Troll»",
    "Worm That Walks": "modello: il blocco è un mago di 23° livello",
    "Creating a Worm That Walks": "modello, nessun blocco",
}
#: numeri che la fonte non scrive, o scrive in due modi (riletti sulla fonte il 31/12)
_EPICHE_INCERTE = {
    "chichimec": "ali primarie 2d6 e secondarie 1d6: entrano le primarie",
    "flesh colossus": "Int, Sag, Car e una variante dei dv dipendono dallo spirito: fuori",
    "force dragon, adult": "dalle tabelle per età entra solo l'esempio adulto",
    "infernal": "secondo sottotipo «Chaotic or Lawful»: fuori",
    "prismatic dragon, old": "morso senza dado nell'attacco completo (dall'attacco singolo); famiglia (Light), blocco senza sottotipo; dalle tabelle per età entra solo l'esempio anziano",
    "three-headed sirrush": "attacco completo senza dadi: entra solo quello dell'attacco singolo",
    "thorciasid": "arti e antenne con danno 0: nessun attacco naturale",
}
#: come la fonte epica chiama un attacco naturale → il nome di NATURALI
_EPICI_NOMI = {"primary wing buffets": "wing", "tail slam": "tail slap", "skull butt": "butt",
               "head-tentacles": "tentacle", "tentacle rakes": "tentacle", "pseudopod slams": "slam",
               "touches": ""}
_VOCE_ATTACCO = re.compile(r"(?:(\d+) )?([A-Za-z][A-Za-z -]*?) [+-]\d+(?:/[+-]\d+)*"
                           r"(?: (?:melee|ranged)(?: touch)?)?(?: \((\d+d\d+))?")


def _naturale_epico(nome: str) -> "str | None":
    k = re.sub(r"^(?:and|or) ", "", nome.strip().lower())
    k = _EPICI_NOMI.get(k, _PLURALI.get(k, k))
    return k if k in NATURALI else None


def _attacchi_epici(completo: str, singolo: str, danni: str) -> "dict[str, dict]":
    """Gli attacchi naturali: il conto dall'attacco completo, il dado da lì, o dalla riga «Damage», o
    dall'attacco singolo. Un attacco senza dado scritto non entra."""
    per_nome = {_naturale_epico(n): d for n, d in re.findall(r"([A-Za-z]+) (\d+d\d+)", danni)}
    for _, nome, dado in _VOCE_ATTACCO.findall(singolo):
        if dado:
            per_nome.setdefault(_naturale_epico(nome), dado)
    out: dict[str, dict] = {}
    for n, nome, dado in _VOCE_ATTACCO.findall(completo or singolo):
        k = _naturale_epico(nome)
        dado = dado or per_nome.get(k)
        if k and dado and k not in out:
            out[k] = {"dado": dado, "n": int(n) if n else 1}
    return out


def _voce_epica(tipo_riga: str, per: "dict[str, str]", fonte: str, intestazione: str) -> dict:
    taglia = next(t for t in TAGLIE if re.match(t + r"\b", tipo_riga))
    tipo = next(t for t in sorted(TIPI, key=len, reverse=True) if t in tipo_riga.lower())
    voce: dict = {"taglia": taglia, "tipo": tipo}
    sotto = re.search(r"\(([^)]*)\)", tipo_riga)
    if sotto:
        voce["sottotipi"] = [s.strip().lower() for s in sotto.group(1).split(",")]
    dv = re.search(r"(\d+)d(\d+)", per["hit dice"])
    voce["dv"], voce["dado"] = int(dv.group(1)), int(dv.group(2))
    nat = re.search(r"\+(\d+) natural", per.get("ac") or per.get("armor class", ""))
    voce["naturale"] = int(nat.group(1)) if nat else 0
    car = {it: int(m.group(1)) for en, it in CAR
           if (m := re.search(en + r" (\d+)\b(?! or as)", per.get("abilities", "")))}
    if car:
        voce["car"] = car
    att = _attacchi_epici(per.get("full attack", ""), per.get("attack") or per.get("attacks", ""),
                          per.get("damage", ""))
    if att:
        voce["attacchi"] = att
    vel = re.match(r"(\d+) ft", per.get("speed", ""))
    if vel:
        voce["vel"] = int(vel.group(1))
    if "character class" in per.get("advancement", "").lower():
        voce["avanza"] = "classe"
    voce["gs"] = int(re.match(r"\d+", per["challenge rating"]).group(0))
    voce["fonte"], voce["voce"] = fonte, intestazione
    return voce


def _nome_epico(testo: str) -> str:
    return re.sub(r"\s*,\s*", ", ", re.sub(r"\s*\([^)]*\)", "", testo)).strip().lower()


def creature_epiche(cartella: Path) -> "dict[str, dict]":
    """Le creature di epic-monsters-*.md: le tabelle (una colonna per creatura) e i due draghi di
    esempio, scritti a righe «**Campo:** valore»."""
    out: dict[str, dict] = {}
    for f in sorted(cartella.glob("epic-monsters-*.md")):
        testo = f.read_text(encoding="utf-8")

        def intestazione(fino: int) -> str:
            return re.findall(r"^## +(.+?) *$", testo[:fino], flags=re.M)[-1]
        for m_tab in re.finditer(r"<table.*?</table>", testo, flags=re.S):
            righe = [_celle(r) for r in re.findall(r"<tr[^>]*>(.*?)</tr>", m_tab.group(0), flags=re.S)]
            righe = [r for r in righe if r]
            if not righe or righe[0][0] != "" or not any(r[0] == "Hit Dice:" for r in righe):
                continue
            sopra = intestazione(m_tab.start())
            if sopra in _EPICHE_ESCLUSE:
                continue
            if len(righe[0]) == 2 and any(re.match(t + r"\b", righe[0][1]) for t in TAGLIE):
                righe.insert(0, ["", sopra])
            nomi = righe[0][1:]
            tipi = righe[1][-len(nomi):]      # con «rowspan» la riga dei tipi non ha la cella vuota
            for i, nome in enumerate(nomi):
                per = {r[0].rstrip(":").lower(): r[1 + i] for r in righe[2:] if len(r) > 1 + i}
                out[_nome_epico(nome)] = _voce_epica(tipi[i], per, f.name, sopra)
        for m in re.finditer(r"^### Sample (.+?) *\n+(.+?) *\n(.*?)(?=^##|\Z)", testo, flags=re.S | re.M):
            per = {k.lower(): html.unescape(v).replace("–", "-").replace("—", "-").strip()
                   for k, v in re.findall(r"^\*\*([^*]+?):\*\* *(.+)$", m.group(3), flags=re.M)}
            out[_nome_epico(m.group(1))] = _voce_epica(m.group(2), per, f.name, intestazione(m.start()))
    return out


def _scrivi_epiche(cartella: Path) -> str:
    cr = creature_epiche(cartella)
    righe = ["# sistemi/dnd35/dati/creature_base_epiche.toml — i mostri epici dell'SRD 3.5 (R-400)",
             "#", "# GENERATO da plans/esperimenti/regole-senza-omissioni-2026-11-12/estrai_creature_base.py (modo epic)",
             "# sui blocchi di epic/epic-monsters-*.md dell'SRD 3.5 (OGL). Non si corregge a mano.",
             "# Campi come in creature_base.toml; voce = l'intestazione «## » da cui viene la creatura.",
             "# escluse = intestazioni senza creatura base; incerti = numeri non scritti o contraddittori.",
             "# In molti blocchi il totale della CA non è la somma delle voci fra parentesi: la CA non entra,",
             "# e naturale è il numero scritto accanto a «natural» (0 se la riga non lo nomina).",
             f"# {len(cr)} creature.", "", "[creature_base_epiche]"]
    righe += [f'"{nome}" = {_toml(cr[nome])}' for nome in sorted(cr)]
    righe += ["", "[escluse]"] + [f'"{k}" = {_toml(v)}' for k, v in _EPICHE_ESCLUSE.items()]
    righe += ["", "[incerti]"] + [f'"{k}" = {_toml(v)}' for k, v in _EPICHE_INCERTE.items() if v]
    return "\n".join(righe) + "\n"


def _toml(v) -> str:
    if isinstance(v, dict):
        return "{ " + ", ".join(f"{k if re.fullmatch(r'[a-z_]+', k) else chr(34) + k + chr(34)} = {_toml(x)}"
                                for k, x in v.items()) + " }"
    if isinstance(v, list):
        return "[" + ", ".join(_toml(x) for x in v) + "]"
    return str(v) if isinstance(v, int) else '"' + str(v).replace('"', "'") + '"'


def main(argv: "list[str]") -> int:
    if len(argv) == 3 and argv[1] == "epic":
        sys.stdout.write(errata_srd.applica(_scrivi_epiche(Path(argv[2])),
                                            "sistemi/dnd35/dati/creature_base_epiche.toml"))
        return 0
    if len(argv) == 3 and argv[1] == "srd":
        uscita = io.StringIO()
        with contextlib.redirect_stdout(uscita):
            esito = _main(argv)
        sys.stdout.write(errata_srd.applica(uscita.getvalue(), "sistemi/dnd35/dati/creature_base.toml"))
        return esito
    return _main(argv)


def _main(argv: "list[str]") -> int:
    if len(argv) != 3 or argv[1] not in ("srd", "prd"):
        print(__doc__, file=sys.stderr)
        return 2
    srd = argv[1] == "srd"
    cr = creature(Path(argv[2])) if srd else creature_prd(Path(argv[2]))
    dove = "sistemi/dnd35" if srd else "sistemi/pf1e"
    print(f"# {dove}/dati/creature_base.toml — le creature base "
          + ("dell'SRD 3.5" if srd else "dei Bestiary PF1e") + " (ADR-0126, lotto 5)")
    print("#\n# GENERATO da plans/esperimenti/regole-senza-omissioni-2026-11-12/estrai_creature_base.py")
    print("# sui blocchi di statistiche di monsters/*.md dell'SRD 3.5 (OGL). Non si corregge a mano." if srd else
          "# sulla tabella creature_details di tutti i book-*.db di PSRD-Data (PRD PF1e, OGL). Non si corregge a mano.")
    print("# dv/dado = dadi vita razziali; naturale = bonus di armatura naturale; attacchi = attacchi")
    print("# naturali col dado della creatura e quanti; mdl = modificatore di livello; gs = grado di sfida.")
    if not srd:
        print("# vel = velocità a terra in piedi (riga «Speed»: quella senza armatura se la riga la dà, altrimenti il primo numero; 0 se non cammina; manca a chi parte da volare o nuotare: R-223).")
    if srd:
        print("# vel = velocità a terra in piedi, senza armatura (riga «Speed»; manca a chi non cammina).")
        print("# avanza = \"classe\": la riga «Advancement» dice «By character class» (SRD, «Improving Monsters»:")
        print("# solo queste creature hanno l'equipaggiamento di un PNG; le altre hanno un tesoro).")
    print(f"# {len(cr)} creature.\n\n[creature_base]")
    for nome in sorted(cr):
        print(f'"{nome}" = {_toml(cr[nome])}')
    if srd:
        print("\n# I draghi veri (cromatici e metallici): il dado degli attacchi naturali viene dalla taglia,")
        print("# tabella «Dragon Space/Reach, Attacks, and Damage» di monsters-dr-dw.md.\n[draghi]")
        for taglia, att in draghi(Path(argv[2])).items():
            print(f'{taglia} = {_toml(att)}')
        print("\n# I draghi veri per colore e categoria d'età: taglia, dadi vita (d12), armatura naturale,")
        print("# caratteristiche e grado di sfida, dalle tabelle «Dragons by Age» e «Dragon Abilities by Age».")
        for colore, voci in sorted(draghi_per_eta(Path(argv[2])).items()):
            print(f"\n[draghi_eta.{colore}]")
            for eta, voce in voci.items():
                print(f'"{eta}" = {_toml(voce)}')
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
