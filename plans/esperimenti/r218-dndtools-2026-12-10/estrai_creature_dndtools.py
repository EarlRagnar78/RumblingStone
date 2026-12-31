#!/usr/bin/env python3
"""R-218: le creature base di new.dndtools.org che l'SRD del repo non ha, solo nomi e numeri.

Scarica le pagine /monsters/<nome> elencate qui sotto e scrive il TOML con le voci nel formato di
creature_base.toml. A UNA fonte sola: la pagina dice taglia, tipo, GS, dadi vita, caratteristiche,
modificatore di livello e, dove sono scritti fra parentesi, i dadi degli attacchi; non dice
l'armatura naturale, che quindi manca dalla voce. Uso: estrai_creature_dndtools.py > file.toml
"""
from __future__ import annotations

import html
import re
import sys
import urllib.request

#: chiave della tabella → pagina di new.dndtools.org/monsters/
PAGINE = {
    "abishai, blue": "abishai-blue",
    "myconid sovereign": "myconid-sovereign",
    "myconid guard": "myconid-guard",
    "myconid circle leader": "myconid-circle-leader",
    "myconid average worker": "myconid-average-worker",
    "myconid elder worker": "myconid-elder-worker",
    "loxo": "loxo",
}


def pagina(nome: str) -> str:
    r = urllib.request.urlopen(f"https://new.dndtools.org/monsters/{nome}", timeout=40)
    h = r.read().decode("utf-8", "ignore")
    t = re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", h, flags=re.S)
    return html.unescape(re.sub(r"\s+", " ", t))


def voce(chiave: str, nome: str) -> str:
    t = pagina(nome)
    t = t[t.index("Back to Monsters"):]
    m = re.search(r"Save (Fine|Diminutive|Tiny|Small|Medium|Large|Huge|Gargantuan|Colossal) ([A-Za-z ]+?)"
                  r"(?: \(([^)]*)\))? — CR (\d+)", t)
    taglia, tipo, sotto, _ = m.groups()
    dv = re.search(r"Hit Dice (\d+)d(\d+)", t)
    car = dict(zip(("for", "des", "cos", "int", "sag", "car"),
                   map(int, re.search(r"STR (\d+) DEX (\d+) CON (\d+) INT (\d+) WIS (\d+) CHA (\d+)", t).groups())))
    gs = int(re.search(r"Challenge Rating (\d+)", t).group(1))
    la = re.search(r"Level Adjustment \+(\d+)", t)
    attacchi: dict[str, dict] = {}
    for n, nome_att, d in re.findall(r"(?:(\d+) )?(slam|claw|bite|tentacle|sting|gore)s? \+\d+ melee \((\d+d\d+)", t):
        attacchi[nome_att] = {"dado": d, "n": int(n or 1)}
    campi = [f'taglia = "{taglia}"', f'tipo = "{tipo.strip().lower()}"']
    if sotto:
        campi.append("sottotipi = [" + ", ".join(f'"{s.strip().lower()}"' for s in sotto.split(",")) + "]")
    campi += [f"dv = {dv.group(1)}", f"dado = {dv.group(2)}",
              "car = { " + ", ".join(f"{k} = {v}" for k, v in car.items()) + " }"]
    if attacchi:
        campi.append("attacchi = { " + ", ".join(f'{k} = {{ dado = "{v["dado"]}", n = {v["n"]} }}'
                                                 for k, v in attacchi.items()) + " }")
    if la:
        campi.append(f"mdl = {la.group(1)}")
    campi += [f"gs = {gs}", f'fonte = "new.dndtools.org/monsters/{nome}"']
    return f'"{chiave}" = {{ ' + ", ".join(campi) + " }"


if __name__ == "__main__":
    for k, n in PAGINE.items():
        print(voce(k, n))
        sys.stderr.write(f"{k}\n")
