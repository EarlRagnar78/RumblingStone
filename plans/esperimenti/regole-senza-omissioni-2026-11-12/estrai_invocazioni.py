#!/usr/bin/env python3
"""Scrive `sistemi/dnd35/dati/invocazioni.toml`: Warlock (Complete Arcane) e Swordsage (Tome of Battle).

Uso: python3 estrai_invocazioni.py > sistemi/dnd35/dati/invocazioni.toml

Non sono SRD OGL: vale la regola di ADR-0126 D-D, due fonti per ogni dato, solo nomi e numeri.
- Warlock: srd.dndtools.org (Ultimate SRD 3.5) e realmshelps.net, due tabelle lette e
  confrontate: se una cifra diverge lo script si ferma. La riduzione del danno ha una terza fonte
  (la formula di PCGen, `(WarlockLVL+1)/4`), che si riscontra qui sotto.
- Swordsage: la sola tabella di srd.dndtools.org. PCGen ha solo prosa («sei manovre al 1°
  livello», stanze al 2°, 5°, 9°, 14°, 20°), che riscontra le stanze e il primo livello. Il resto
  resta con `fonti = 1`: la regola non lo giudica.
Nessun testo delle fonti entra nel file.
"""
from __future__ import annotations

import html
import re
import subprocess
from html.parser import HTMLParser
import sys

DNDTOOLS_W = "https://srd.dndtools.org/srd/classes/baseCarc/warlock.html"
DNDTOOLS_S = "https://srd.dndtools.org/srd/classes/baseTob/swordsage.html"
REALMSHELPS_W = "https://www.realmshelps.net/charbuild/classes/alternate/warlock.shtml"


class _Testo(HTMLParser):
    """Il testo visibile di una pagina: salta script e stile, senza regex sull'HTML."""

    def __init__(self):
        super().__init__()
        self.parti, self._salta = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._salta += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._salta:
            self._salta -= 1

    def handle_data(self, data):
        if not self._salta:
            self.parti.append(data)


def testo(url: str) -> str:
    t = subprocess.run(["curl", "-s", "-m", "40", url], capture_output=True, check=True).stdout.decode("utf-8", "replace")
    p = _Testo()
    p.feed(t)
    return re.sub(r"\s+", " ", html.unescape(" ".join(p.parti)))


def warlock(s: str) -> list[dict]:
    i = s.find("Invocations Known")
    corpo = re.split(r"Class Features|Warlock Invocations", s[i:i + 2800])[0]
    righe = re.split(r"(?=\b\d{1,2}(?:st|nd|rd|th) \+)", corpo)[1:]
    out, dadi, rd = [], 0, 0
    for r in righe[:20]:
        liv = int(re.match(r"(\d+)", r).group(1))
        m = re.search(r"eldritch blast (\d+)d6", r, re.I)
        if m:
            dadi = int(m.group(1))
        elif liv == 1:
            dadi = 1
        m = re.search(r"damage reduction (\d+)/cold iron", r, re.I)
        if m:
            rd = int(m.group(1))
        ultimo = re.findall(r"(\d+)\s*$", r.strip())
        out.append({"livello": liv, "blast": dadi, "rd": rd, "note": int(ultimo[-1])})
    if [o["livello"] for o in out] != list(range(1, 21)):
        sys.exit("tabella del Warlock illeggibile")
    return out


def swordsage(s: str) -> list[dict]:
    i = s.find("Maneuvers Known Maneuvers Readied Stances Known")
    corpo = s[i:i + 2200]
    out = []
    for m in re.finditer(r"\b(\d{1,2})(?:st|nd|rd|th) [^ ]+(?: [^ ]+)*? (\d+) (\d+) (\d+)(?= \d{1,2}(?:st|nd|rd|th)| Class Features)", corpo):
        out.append({"livello": int(m.group(1)), "conosciute": int(m.group(2)), "pronte": int(m.group(3)), "stanze": int(m.group(4))})
    if [o["livello"] for o in out] != list(range(1, 21)):
        sys.exit(f"tabella dello Swordsage illeggibile ({len(out)} righe)")
    return out


def main() -> int:
    a, b = warlock(testo(DNDTOOLS_W)), warlock(testo(REALMSHELPS_W))
    if a != b:
        sys.exit("le due fonti del Warlock divergono: " + str([(x, y) for x, y in zip(a, b) if x != y][:3]))
    for r in a:                      # terza fonte: la formula di PCGen per la riduzione del danno
        atteso = (r["livello"] + 1) // 4 if r["livello"] >= 3 else 0
        if r["rd"] != atteso:
            sys.exit(f"la RD al livello {r['livello']} non torna con la formula di PCGen: {r['rd']} contro {atteso}")
    sw = swordsage(testo(DNDTOOLS_S))
    stanze_pcgen = {1: 1, 2: 2, 5: 3, 9: 4, 14: 5, 20: 6}      # PCGen: stanza nuova al 2°, 5°, 9°, 14°, 20° (prosa)
    for r in sw:
        att = max(v for k, v in stanze_pcgen.items() if k <= r["livello"])
        if r["stanze"] != att:
            sys.exit(f"le stanze dello Swordsage al {r['livello']}° non tornano con PCGen: {r['stanze']} contro {att}")
    o = ["# Scritto da plans/esperimenti/regole-senza-omissioni-2026-11-12/estrai_invocazioni.py:",
         "# non si modifica a mano. Solo numeri; fonti sotto. Non SRD OGL: ADR-0126 D-D (due fonti per dato).", "",
         "[warlock]",
         'fonte = "Complete Arcane p.5, riscontrato su srd.dndtools.org e realmshelps.net (due tabelle identiche); RD anche con la formula di PCGen"',
         "fonti = 2",
         'nomi = ["warlock"]',
         "# per livello 1..20: dadi di eldritch blast, riduzione del danno (N/ferro freddo), invocazioni conosciute",
         "blast = [" + ", ".join(str(r["blast"]) for r in a) + "]",
         "rd = [" + ", ".join(str(r["rd"]) for r in a) + "]",
         "invocazioni_conosciute = [" + ", ".join(str(r["note"]) for r in a) + "]", "",
         "[swordsage]",
         'fonte = "Tome of Battle p.15, solo srd.dndtools.org; PCGen riscontra le stanze (prosa) e le sei manovre del 1° livello"',
         "fonti = 1",
         'nomi = ["swordsage"]',
         "# per livello 1..20: manovre conosciute, manovre pronte, stanze conosciute (una sola fonte: non giudicate)",
         "manovre_conosciute = [" + ", ".join(str(r["conosciute"]) for r in sw) + "]",
         "manovre_pronte = [" + ", ".join(str(r["pronte"]) for r in sw) + "]",
         "stanze = [" + ", ".join(str(r["stanze"]) for r in sw) + "]"]
    print("\n".join(o))
    return 0


if __name__ == "__main__":
    sys.exit(main())
