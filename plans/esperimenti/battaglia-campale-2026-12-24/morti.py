#!/usr/bin/env python3
"""Quanti pregen muoiono nei duelli coi due generali (Gorthak, Grimjaw).

Riusa il duello di scontri-epici-pregen-2026-11-25 (punti ferita veri, colpi
d'opportunita', critici) e legge i punti ferita a fine duello. Regola SRD 3.5,
«Injury and Death»: a -10 o meno si e' morti; fra -1 e -9 morenti.
Anche Yrsa muore come gli altri (DM, 2026-12-25: supera la card del 25/11,
per cui non scendeva sotto -9).

    python3 morti.py [PROVE]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scontri-epici-pregen-2026-11-25"))
import simula_scontri_epici as s  # noqa: E402

_eroe, _creati = s.eroe, []


def _ricordato(nome):
    e = _eroe(nome)
    _creati.append(e)
    return e


s.eroe = _ricordato

# Tattica con cure e incantesimi (numeri dalle schede, ARC08-02 §3):
# - Harbek: se un compagno vivo (piu' di -10 pf) e' sotto meta', lo cura: una volta
#   *guarigione* (120 pf), poi fino a 4 *cura ferite critiche* (4d8+12, anche dalla
#   conversione spontanea del chierico, SRD); lancia in difensiva (Concentrazione +20
#   contro 15 + livello). Se nessuno ha bisogno, fino a 2 *colpo infuocato*
#   (12d6, Riflessi CD 21) sul generale; poi combatte.
# - Nala: al primo turno Ispirare Coraggio col Canto di Guerra Nanico (+3 a colpire
#   e ai danni a tutti, per tutto il duello); poi combatte. Nessuna cura: la scheda
#   non ne elenca fra gli incantesimi chiave.
TATTICA = True


def _bonus(e, n):
    e["melee"] = [(b + n, dadi, f + n, mn, ml) for b, dadi, f, mn, ml in e["melee"]] if "melee" in e else None
    if e["melee"] is None:
        del e["melee"]


def aiuto(e, eroi, vivi, boss):
    if not TATTICA:
        return False
    if e["nome"] == "Nala" and not e.get("_canta"):
        e["_canta"] = True
        for x in eroi:
            if "melee" in x:
                _bonus(x, 3)
        return True
    if e["nome"] != "Harbek":
        return False
    feriti = [x for x in eroi if -10 < x["pfcur"] <= x["pf"] / 2]
    if feriti:
        x = min(feriti, key=lambda y: y["pfcur"])
        livello = 6 if not e.get("_guarigione") else 4
        if livello == 6 or e.get("_critiche", 0) < 4:
            if livello == 6:
                e["_guarigione"] = True
                cura = 120
            else:
                e["_critiche"] = e.get("_critiche", 0) + 1
                cura = s.d(4, 8) + 12
            if s.R.randint(1, 20) + 20 >= 15 + livello:
                x["pfcur"] = min(x["pf"], x["pfcur"] + cura)
            return True
    if e.get("_colpo", 0) < 2 and not boss.giu:
        e["_colpo"] = e.get("_colpo", 0) + 1
        boss.danno(s.riflessi(s.d(12, 6), boss.rifl, 21, getattr(boss, "eludere", False)))
        return True
    return False


s.AIUTO = aiuto

SQUADRE = (["Yrsa", "Harbek"], ["Yrsa", "Nala"], ["Borin", "Yrsa"], ["Yrsa", "Dara"],
           ["Harbek", "Nala"], ["Borin", "Harbek"])


YRSA_MUORE = True


def duello(fn, nomi):
    """(morti sul colpo, morenti, esito del comandante)"""
    _creati.clear()
    r = s.duello(fn, list(nomi))
    for e in _creati:
        if e["nome"] == "Yrsa" and not YRSA_MUORE:
            e["pfcur"] = max(e["pfcur"], -9)
    return (sum(e["pfcur"] <= -10 for e in _creati),
            sum(-10 < e["pfcur"] < 0 for e in _creati), r["esito"])


def misura(fn, nomi, prove, seme=1372):
    s.R.seed(seme)
    m = [duello(fn, nomi) for _ in range(prove)]
    pct = lambda cond: round(100 * sum(map(cond, m)) / prove, 1)
    return {"un morto sul colpo": pct(lambda x: x[0] >= 1), "due o piu'": pct(lambda x: x[0] >= 2),
            "almeno un morente": pct(lambda x: x[1] >= 1),
            "morto o morente": pct(lambda x: x[0] + x[1] >= 1),
            "generale battuto o in fuga": pct(lambda x: x[2] is not None)}


PIANI = {"Borin e Yrsa due volte": (["Borin", "Yrsa"], ["Borin", "Yrsa"]),
         "Yrsa e Dara due volte": (["Yrsa", "Dara"], ["Yrsa", "Dara"]),
         "Yrsa e Dara, poi Yrsa e Harbek": (["Yrsa", "Dara"], ["Yrsa", "Harbek"]),
         "Yrsa e Harbek, poi Yrsa e Nala": (["Yrsa", "Harbek"], ["Yrsa", "Nala"])}


def assedio(prima, seconda, prove, seme=1372):
    """Percentuale di assedi con N morti definitivi (morti sul colpo; i morenti li
    trascina via un compagno), secondo quanti diamanti ci sono per tutto l'assedio.
    Semplificazione: chi muore contro Gorthak e' di nuovo in piedi contro Grimjaw."""
    s.R.seed(seme)
    g, gr = s.gorthak(), s.grimjaw()
    coppie = [(duello(g, prima), duello(gr, seconda)) for _ in range(prove)]
    morti = [a[0] + b[0] for a, b in coppie]
    vinti = round(100 * sum(a[2] is not None and b[2] is not None for a, b in coppie) / prove, 1)
    out = {"tutti e due i generali battuti o in fuga %": vinti}
    for diamanti in (0, 1, 2):
        d = [max(0, m - diamanti) for m in morti]
        out[diamanti] = (round(100 * sum(x >= 1 for x in d) / prove, 1),
                         round(100 * sum(x >= 2 for x in d) / prove, 1),
                         round(sum(d) / prove, 2))
    return out


if __name__ == "__main__":
    prove = next((int(a) for a in sys.argv[1:] if a.isdigit()), 20000)
    TATTICA = "--senza" not in sys.argv
    print("con cure e incantesimi" if TATTICA else "senza cure ne' incantesimi", "-", prove, "prove, seme 1372")
    for titolo, fn in (("Gorthak", s.gorthak()), ("Grimjaw", s.grimjaw())):
        for nomi in SQUADRE:
            print(titolo, "+".join(nomi), misura(fn, nomi, prove))
    print("assedio: diamanti -> (almeno un morto %, almeno due %, morti in media)")
    for nome, (prima, seconda) in PIANI.items():
        print(nome, assedio(prima, seconda, prove))
