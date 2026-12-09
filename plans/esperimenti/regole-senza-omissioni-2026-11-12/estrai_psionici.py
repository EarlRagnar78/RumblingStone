#!/usr/bin/env python3
"""Scrive `sistemi/dnd35/dati/psionici.toml` dalle tabelle dell'SRD 3.5 psionico.

Uso: python3 estrai_psionici.py <cartella srd-v3.5-md> > sistemi/dnd35/dati/psionici.toml

Legge «Table: The Psion / The Wilder / The Psychic Warrior» (punti potere al
giorno, poteri conosciuti, livello massimo conosciuto) e «Table: Ability
Modifiers and Bonus Power Points». Solo numeri: nessun testo dell'SRD entra nel
file. La tabella dei bonus si riscontra contro la formula dell'SRD («modificatore
× livello di manifestatore × 1/2», per difetto) e lo script si ferma se non torna.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

CLASSI = {  # didascalia → (chiave, caratteristica, nomi con cui una scheda la scrive)
    "The Psion": ("psion", "Int", ["psion", "psionico"]),
    "The Wilder": ("wilder", "Car", ["wilder"]),
    "The Psychic Warrior": ("psychic_warrior", "Sag", ["psychic warrior", "guerriero psichico", "guerriera psichica"]),
}


def tabelle(testo: str):
    for m in re.finditer(r"<table[^>]*><caption>Table: ([^<]+)</caption>(.*?)</table>", testo, re.S):
        righe = []
        for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", m.group(2), re.S):
            righe.append([html.unescape(re.sub(r"<sup>.*?</sup>|<[^>]+>", "", c)).strip()
                          for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)])
        yield m.group(1), righe


def ordinale(s: str) -> int:
    return int(re.match(r"\d+", s).group(0))


def main(cartella: Path) -> int:
    testo = (cartella / "psionics" / "psionic-classes.md").read_text(encoding="utf-8")
    tab = dict(tabelle(testo))
    out = ["# Scritto da plans/esperimenti/regole-senza-omissioni-2026-11-12/estrai_psionici.py:",
           "# non si modifica a mano. Fonte: SRD 3.5 psionico, tabelle delle classi (solo numeri).", "",
           "[bonus]",
           '# «Table: Ability Modifiers and Bonus Power Points»: i punti potere in più per il punteggio della',
           '# caratteristica chiave e il livello di classe; riscontrata contro mod × livello / 2 (per difetto)',
           'formula = "(punteggio // 2 - 5) * livello // 2, minimo 0"',
           'minimo_per_manifestare = "10 + livello del potere"', ""]
    bonus = tab["Ability Modifiers and Bonus Power Points"]
    righe_bonus = [r for r in bonus if r and re.match(r"\d+[–-]\d+$", r[0])]
    for r in righe_bonus:
        a, b = (int(x) for x in re.split(r"[–-]", r[0]))
        for punteggio in (a, b):
            for liv in range(1, 21):
                atteso = max(0, (punteggio // 2 - 5) * liv // 2)
                if int(r[liv]) != atteso:
                    sys.exit(f"la formula non torna: punteggio {punteggio}, livello {liv}: {r[liv]} contro {atteso}")
    out.append("[bonus.tabella]")
    for r in righe_bonus:
        out.append(f'"{r[0].replace("–", "-")}" = [{", ".join(r[1:21])}]')
    for didascalia, (chiave, car, nomi) in CLASSI.items():
        t = tab[didascalia]
        testa = t[0]
        i_pp = next(i for i, c in enumerate(testa) if c.startswith("Power Points") or c.startswith("Points"))
        corpo = [r for r in t[1:] if r and re.match(r"\d+(st|nd|rd|th)$", r[0])]
        assert len(corpo) == 20, (didascalia, len(corpo))
        out += ["", f"[classi.{chiave}]", f'fonte = "SRD 3.5 psionico, Table: {didascalia}"', f'caratteristica = "{car}"',
                "nomi = [" + ", ".join(f'"{n}"' for n in nomi) + "]"]
        for nome, i in (("punti_al_giorno", i_pp), ("poteri_conosciuti", i_pp + 1), ("livello_massimo", i_pp + 2)):
            out.append(f"{nome} = [" + ", ".join(str(ordinale(r[i])) for r in corpo) + "]")
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
