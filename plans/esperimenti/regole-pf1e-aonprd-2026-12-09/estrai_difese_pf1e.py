#!/usr/bin/env python3
"""Scrive `sistemi/pf1e/dati/difese.toml`: resistenza agli incantesimi, riduzione del danno e immunità (R-231).

Uso: python3 -I estrai_difese_pf1e.py [<cartella di PSRD-Data>]            # scrive il file
     python3 -I estrai_difese_pf1e.py --check [<cartella di PSRD-Data>]    # 1 se il file non è aggiornato

Dal PRD PF1e (PSRD-Data@76ea4784, OGL), solo nomi e numeri, stessa forma di sistemi/dnd35/dati/difese.toml:
  ri.razze   «Spell Resistance» dei «<Razza> Racial Traits» di book-arg.db: «6 plus their class levels» (drow),
             «11 + their class levels» (svirfneblin)
  ri.classi  «Diamond Soul» del monaco in book-cr.db: livello di monaco + 10, dal 13°
  rd.classi  «Damage Reduction» del barbaro in book-cr.db: 1 dal 7°, +1 al 10°, 13°, 16°, 19°
  immunita.tipi  le righe «Immunity to …» dei «Traits» di ogni tipo del Bestiary (book-b1.db), dei tipi che la
             scheda può nominare (costrutto, drago, melma, vegetale, non morto, parassita)
I nomi con cui una scheda scrive razza, tipo e immunità non vengono dal PRD. Deterministico.
"""
from __future__ import annotations

import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEST = ROOT / "sistemi" / "pf1e" / "dati" / "difese.toml"
CACHE = Path.home() / ".cache" / "rumblingstone" / "srd" / "PSRD-Data-76ea47846041"
NOMI = {"drow": ["drow"], "svirfneblin": ["svirfneblin", "gnom[oi] delle profondità", "deep gnomes?"]}
TIPI = {"construct": "costrutt[oi]", "dragon": "dragh?[oi]", "ooze": "melm[ae]", "plant": "vegetal[ei]",
        "undead": "non[ -]mort[oi]", "vermin": "parassit[ai]"}
#: immunità: come la scrive il PRD e come la scrive una scheda (la seconda non viene dal PRD)
IMMUNITA = {
    "influenza mentale": (r"mind-affecting", r"mental|mind-affecting|\bmente\b"),
    "veleno": (r"poison", r"velen|poison"),
    "sonno": (r"sleep", r"sonno|sleep"),
    "paralisi": (r"paralysis", r"paralisi|paraly"),
    "stordimento": (r"stunning", r"stordi|stun"),
    "malattia": (r"disease", r"malatti|disease"),
    "effetti di morte": (r"death effects", r"morte|death"),
    "necromanzia": (r"necromancy", r"necromanzi|necromanc"),
    "metamorfosi": (r"polymorph", r"metamorf|polimorf|polymorph"),
    "sanguinamento": (r"bleed", r"sanguin|bleed"),
}


def _t(x: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", x or "")).strip()


def _righe(db: Path, sql: str, par: tuple = ()) -> list:
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        return c.execute(sql, par).fetchall()
    finally:
        c.close()


def testo(cartella: Path) -> str:
    ri = {}
    for padre, corpo in _righe(cartella / "book-arg.db",
                               "SELECT p.name, s.body FROM sections s JOIN sections p ON s.parent_id=p.section_id "
                               "WHERE s.name='Spell Resistance' AND p.name LIKE '%Racial Traits' ORDER BY p.name"):
        m = re.search(r"(?:spell resistance|SR) (?:equal to |of )?(\d+)(?: \+| plus) (?:their |its )?class levels", _t(corpo), re.I)
        if m:
            ri[padre.split(" Racial")[0].lower()] = int(m.group(1))
    assert ri == {"drow": 6, "svirfneblin": 11}, ri
    diamante = _righe(cartella / "book-cr.db", "SELECT body FROM sections WHERE name='Diamond Soul'")
    m = re.search(r"At (\d+)\w\w level, a monk gains spell resistance equal to his current monk level \+ (\d+)",
                  _t(diamante[0][0]))
    assert m, "Diamond Soul"
    dal, piu = int(m.group(1)), int(m.group(2))
    rd = [b for (b,) in _righe(cartella / "book-cr.db", "SELECT body FROM sections WHERE name='Damage Reduction'")
          if "barbarian gains damage reduction" in b]
    m = re.search(r"At (\d+)\w\w level, a barbarian gains damage reduction.*?At (\d+)\w\w level, and every (three) barbarian",
                  _t(rd[0]))
    assert m, "Damage Reduction del barbaro"
    primo, secondo = int(m.group(1)), int(m.group(2))
    per_livello = [0 if n < primo else 1 + (n - primo) // (secondo - primo) for n in range(1, 21)]
    assert per_livello[-1] == 5 and per_livello[9] == 2 and per_livello[18] == 5
    tipi = {}
    for tipo in TIPI:
        corpo = _righe(cartella / "book-b1.db",
                       "SELECT s.body FROM sections s JOIN sections p ON s.parent_id=p.section_id "
                       "WHERE s.name='Traits' AND p.name=? AND s.body LIKE '%mmunity%'", (tipo.capitalize(),))
        assert len(corpo) == 1, tipo
        frasi = re.findall(r"[Ii]mmunity to ([^.]+)\.", _t(corpo[0][0]))
        riga = " ".join(frasi)
        tipi[tipo] = [k for k, (pr, _) in IMMUNITA.items() if re.search(pr, riga)]
        assert tipi[tipo], tipo
    out = ["# sistemi/pf1e/dati/difese.toml — resistenza agli incantesimi, riduzione del danno e immunità PF1e (R-231)",
           "#",
           "# GENERATO da plans/esperimenti/regole-pf1e-aonprd-2026-12-09/estrai_difese_pf1e.py",
           "# dal PRD PF1e (PSRD-Data@76ea4784, OGL; stesso testo di aonprd.com). Non si corregge a mano.",
           "# Stessa forma di sistemi/dnd35/dati/difese.toml. La resistenza di razza e le immunità del tipo dei",
           "# mostri non entrano: il PRD le dà una per una nelle schede, non come regola di razza.",
           "# Delle immunità dei tipi entrano solo quelle che una parola della scheda esprime: restano fuori l'immunità",
           "# a ciò che chiede un tiro salvezza sulla Tempra (costrutti, non morti), ai danni alle caratteristiche fisiche",
           "# e a fatica ed esaurimento (non morti), a sguardi e illusioni (melme). «Sonno» del drago è «magic sleep",
           "# effects» nel PRD.",
           "",
           "[difese.ri.razze]",
           "# PRD, Advanced Race Guide, «<Razza> Racial Traits», «Spell Resistance»: N + livelli di classe"]
    out += [f'"{k}" = {v}' for k, v in sorted(ri.items())]
    out += ["", "[difese.ri.nomi]", "# come una scheda chiama la razza (espressioni regolari; non vengono dal PRD)"]
    out += ["\"%s\" = [%s]" % (k, ", ".join('"%s"' % x for x in NOMI[k])) for k in sorted(ri)]
    out += ["", "[difese.ri.classi]", "# monaco, «Diamond Soul»: livello di monaco + `piu`, dal livello `dal`",
            f"monk = {{ dal = {dal}, piu = {piu} }}", "", "[difese.rd.classi]",
            "# barbaro, «Damage Reduction»: N/— per livello (dal 1° al 20°)",
            "barbarian = { per_livello = [%s] }" % ", ".join(map(str, per_livello)), "",
            "[difese.immunita]",
            "# i tipi «mindless» che perdono l'immunità all'influenza mentale se hanno Intelligenza: nel PRD melme e",
            "# parassiti («Mindless:»), non i costrutti (immunità senza condizione, book-b1.db «Construct» Traits)",
            'senza_mente = ["ooze", "vermin"]', "",
            "[difese.immunita.tipi]", "# PRD, Bestiary, «Traits» dei tipi: le righe «Immunity to …»"]
    out += ["\"%s\" = [%s]" % (k, ", ".join('"%s"' % x for x in v)) for k, v in sorted(tipi.items())]
    out += ["", "[difese.immunita.nomi]",
            "# come una scheda chiama il tipo in italiano, per la formula «tratti dei …» (non viene dal PRD)"]
    out += ["\"%s\" = \"%s\"" % (k, v) for k, v in sorted(TIPI.items())]
    out += ["", "[difese.immunita.parole]",
            "# come una scheda scrive ogni immunità (espressioni regolari; non vengono dal PRD)"]
    usate = sorted({x for v in tipi.values() for x in v})
    out += ["\"%s\" = '%s'" % (k, IMMUNITA[k][1]) for k in usate]
    return "\n".join(out) + "\n"


def main(argv: "list[str]") -> int:
    check = "--check" in argv
    resto = [a for a in argv if a != "--check"]
    cartella = Path(resto[0]) if resto else CACHE
    if not (cartella / "book-b1.db").is_file():
        print(f"estrai_difese_pf1e: manca {cartella}/book-b1.db", file=sys.stderr)
        return 2
    nuovo = testo(cartella)
    if check:
        if not DEST.is_file() or DEST.read_text(encoding="utf-8") != nuovo:
            print(f"estrai_difese_pf1e: {DEST.relative_to(ROOT)} non è aggiornato", file=sys.stderr)
            return 1
        return 0
    DEST.write_text(nuovo, encoding="utf-8")
    print(f"estrai_difese_pf1e: scritto {DEST.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
