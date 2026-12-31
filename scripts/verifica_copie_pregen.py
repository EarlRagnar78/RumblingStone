#!/usr/bin/env python3
"""
verifica_copie_pregen.py — i numeri delle sette schede di ARC-08 sono gli stessi
in ogni copia.

I pregen di Hammerfist sono scritti più volte: `ARC08-02` §3 (per Dana il §2),
gli handout e le carte di `ARC08-15`, le schede di `ARC08-01`, e la scheda di
`Bestiario/png/` quando scrive numeri. Il riferimento è `ARC08-02`; ogni altra
copia si confronta con quello. Si leggono solo le righe etichettate delle
schede, le tabelle dei numeri (riga d'intestazione, riga dei valori) e la tabella
«Attacchi» (Tiro e Danni della prima arma, mai la colonna «Contro orchi»): pf, CA, contatto, sprovvista, tiri salvezza, velocità, attacco e danni
dell'arma principale, Attacco Poderoso, usi al giorno dei poteri, danni di scacciare. La storia
(`storico`, «Boost log», «Benchmark») non conta.

    python3 scripts/verifica_copie_pregen.py            # elenca le divergenze
    python3 scripts/verifica_copie_pregen.py --radice DIR

Exit: 0 le copie coincidono · 1 almeno una diverge o una scheda manca.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dmcore.testo import senza_storia  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
ARCO = "08_La Battaglia Di Hammerfist"
RIFERIMENTO = "ARC08-02-SCHEDE-PERSONAGGI-REGOLAMENTO.md"
COPIE = ("ARC08-15-HANDOUTS-GIOCATORE.md", "ARC08-01-GUIDA-DM.md")

# nome: (intestazione nelle schede, file del Bestiario, arma a distanza o None)
PREGEN = {
    "Borin": ("BORIN GIURAFERRO", "Borin_Giuraferro.md", None),
    "Dara": ("DARA OCCHIOLESTO", "Dara_Occhiolesto.md", "Arco"),
    "Harbek": ("HARBEK RUNAFORTE", "Harbek_Runaforte.md", None),
    "Nala": ("NALA CANTAPIETRE", "Nala_Cantapietre.md", None),
    "Ragnhild": ("RAGNHILD MANTOFERRO", "Ragnhild_Mantoferro.md", None),
    "Yrsa": ("YRSA PORTASTENDARDO", "Yrsa_Portastendardo.md", None),
    "Dana": ("MADRE SUPERIORA DAGMAR", "Dana_Forgiapietra.md", None),
}
# Dana non è un eroe giocabile: non ha un handout
SENZA_HANDOUT = {"Dana"}

POTERI = ("Colpo Devastante", "Postura Difensiva", "Scacciare Non Morti", "Rune di Potere",
          "Musica Bardica", "Sfida", "Tattico", "Canto di Battaglia")

_ATTACCO = re.compile(r"\*\*(Attacco(?: Melee| a [Dd]istanza| Completo| base)?|Mischia):?\*\*")
# le colonne delle tabelle dei numeri: intestazione -> campo
COLONNE = {"PF": "pf", "CA": "CA", "CA di contatto": "contatto", "CA alla sprovvista": "sprovvista",
           "Velocità": "velocità", "Tempra": "Tempra", "Riflessi": "Riflessi", "Volontà": "Volontà"}
# una nota sotto le tabelle, non l'attacco della scheda
_BASE_IN_PROSA = re.compile(r"(?<!\*)\bAttacco base \+\d+(?![\d/])")

_TOKEN = re.compile(r"(?<![\w(])(\+\d+(?:/\+\d+)*)|\b(\d+d\d+(?:\s?[+−-]\d+)?)")


def file_controllati(radice: Path) -> list[Path]:
    arco = radice / ARCO
    out = [arco / RIFERIMENTO] + [arco / n for n in COPIE]
    out += [radice / "Bestiario" / "png" / s[1] for s in PREGEN.values()]
    return [f for f in out if f.is_file()]


def sezioni(righe: list[str], nome: str) -> list[tuple[int, str]]:
    """Le righe (numero, testo) delle schede di un pregen: §3, handout, carta, template."""
    titolo = re.compile(rf"{PREGEN[nome][0]}|(?i:carta di {nome}\b)")
    out, livello = [], 0
    for n, riga in enumerate(righe, 1):
        m = re.match(r"(#{1,6}) ", riga)
        if m:
            if livello and len(m.group(1)) <= livello:
                livello = 0
            # un titolo di scheda, non una scena che nomina il nano
            if not livello and titolo.search(riga):
                livello = len(m.group(1))
        if livello:
            out.append((n, riga))
    return out


def _pulisci(riga: str) -> str:
    """Via grassetti e corsivi: di un nome d'arma resta la prima parola, senza il «+2»."""
    riga = riga.replace("**", "")
    return re.sub(r"\*([^*\n]+)\*", lambda m: m.group(1).split()[0], riga)


def numeri(nome: str, riga: str) -> list[tuple[str, str]]:
    """Le coppie (campo, valore) che una riga di scheda dichiara."""
    out: list[tuple[str, str]] = []
    if "**PF" in riga and (m := re.search(r"\*\*PF:?\*\*:?[\s|*]*(\d+)", riga)):
        out.append(("pf", m.group(1)))
    if "**CA" in riga and (m := re.search(r"\*\*CA:?\*\*:?[\s|*]*(\d+)", riga)):
        out.append(("CA", m.group(1)))
        if c := re.search(r"(?i)\bcontatto (\d+)", riga):
            out.append(("contatto", c.group(1)))
        if s := re.search(r"(?i)alla sprovvista (\d+)", riga):
            out.append(("sprovvista", s.group(1)))
    if "**TS" in riga:
        for campo, rx in (("Tempra", r"Temp(?:ra)?"), ("Riflessi", r"Rifl(?:essi)?"), ("Volontà", r"Vol(?:ontà)?")):
            if m := re.search(rf"\b{rx}[\s*]*\+(\d+)", riga):
                out.append((campo, m.group(1)))
    # «6 m senza gli Stivali» è la velocità di riserva, non quella della scheda
    if "**Velocità" in riga and (m := re.search(r"\*\*Velocità:?\*\*:?[\s|*]*(\d+)(?!\d| ?m senza\b)", riga)):
        out.append(("velocità", m.group(1)))
    out += _attacco(nome, riga)
    if "Attacco Poderoso" in riga:
        coda = _pulisci(riga[riga.index("Attacco Poderoso"):]).replace("−", "-")
        if coppie := re.findall(r"(\+\d+(?:/\+\d+)+)[^+\n]{0,12}?(\d+d\d+\+\d+)", coda):
            out.append(("Attacco Poderoso", "; ".join(f"{a} {d}" for a, d in coppie)))
    for potere in POTERI:
        rx = rf"{potere}\**(?:\s*\(Sop\))?:?\**\s*(?:\(|\|\s*)?(\d+)\s*(?:/giorno|volte al giorno)"
        out += [(potere, m.group(1)) for m in re.finditer(rx, riga)]
    out += [("Musica Bardica", m.group(1)) for m in re.finditer(r"(\d+) usi di musica al giorno", riga)]
    if re.search(r"(?i)scacciare", riga):
        out += [("scacciare", f"2d6+{m.group(1)}") for m in re.finditer(r"\b2d6\+(\d+)", riga)]
    return out


def _celle(riga: str) -> list[str]:
    return [c.replace("**", "").strip() for c in riga.strip().strip("|").split("|")]


def _colonne(intestazione: list[str], valori: list[str]) -> list[tuple[str, str]]:
    """Le coppie (campo, valore) di una tabella dei numeri."""
    return [(COLONNE[titolo], m.group(1)) for titolo, cella in zip(intestazione, valori)
            if titolo in COLONNE and (m := re.match(r"\+?(\d+)", cella))]


def _arma(nome: str, intestazione: list[str], valori: list[str],
          sotto_distanza: bool = False) -> list[tuple[str, str]]:
    """Le coppie di una riga della tabella «Attacchi»: solo le colonne Tiro e Danni.

    Una tabella sotto il titolo «A distanza» è a distanza, anche se il nome
    dell'arma non la dice (le righe Tiro Rapido o Tiro Multiplo dell'arco)."""
    celle = dict(zip(intestazione, valori))
    distanza = PREGEN[nome][2]
    a_distanza = sotto_distanza or bool(distanza and distanza in celle["Arma"])
    arma = "distanza" if a_distanza else "mischia"
    out = []
    for campo, titolo, rx in (("attacco", "Tiro", r"\+\d+(?:/\+\d+)*"), ("danni", "Danni", r"\d+d\d+(?:[+-]\d+)?")):
        if m := re.match(rx, celle.get(titolo, "").replace("−", "-").replace(" ", "")):
            out.append((f"{campo} ({arma})", m.group(0)))
    return out


def dichiarati(nome: str, righe: list[tuple[int, str]]) -> list[tuple[int, str, str]]:
    """Le terne (riga, campo, valore) di una scheda: righe etichettate e tabelle."""
    out: list[tuple[int, str, str]] = []
    intestazione: list[str] = []  # della tabella aperta, se è dei numeri o degli attacchi
    armi: set[str] = set()  # i campi già letti in questa tabella: conta la prima arma
    sotto_distanza = False  # l'ultimo titolo della scheda dice «A distanza»
    for i, (n, riga) in enumerate(righe):
        if riga.startswith("#"):
            sotto_distanza = "distanza" in riga.lower()
        if not riga.startswith("|"):
            intestazione = []
        elif intestazione:
            if riga.startswith("|-"):
                pass
            elif "Arma" in intestazione:
                nuove = [(c, v) for c, v in _arma(nome, intestazione, _celle(riga), sotto_distanza)
                         if c not in armi]
                armi.update(c for c, _ in nuove)
                out += [(n, c, v) for c, v in nuove]
            else:
                out += [(n, c, v) for c, v in _colonne(intestazione, _celle(riga))]
        elif i + 1 < len(righe) and righe[i + 1][1].startswith("|-"):
            celle = _celle(riga)
            if {"PF", "Tempra", "Velocità"} & set(celle) or {"Arma", "Tiro", "Danni"} <= set(celle):
                intestazione, armi = celle, set()
        out += [(n, c, v) for c, v in numeri(nome, riga)]
    return out


def _attacco(nome: str, riga: str) -> list[tuple[str, str]]:
    riga = _BASE_IN_PROSA.sub("", riga)
    m = _ATTACCO.search(riga)
    if not m:
        return []
    etichetta, distanza = m.group(1), PREGEN[nome][2]
    coda = _pulisci(riga[m.start():])
    if distanza and re.search(r"(?i)distanza", etichetta):
        arma = "distanza"
    elif distanza and etichetta != "Mischia" and distanza in coda:
        arma = "distanza"  # «Attacco Completo: Arco …, o Asce …»: conta la prima
    else:
        arma = "mischia"
    bonus = danni = None
    for t in _TOKEN.finditer(coda):
        bonus = bonus or t.group(1)
        danni = danni or (t.group(2) or "").replace(" ", "").replace("−", "-") or None
        if bonus and danni:
            break
    out = []
    if bonus:
        # «Attacco:» della guida DM scrive il solo primo attacco
        campo = "primo attacco" if etichetta == "Attacco" and "/" not in bonus else "attacco"
        out.append((f"{campo} ({arma})", bonus))
    if danni:
        out.append((f"danni ({arma})", danni))
    return out


def _leggi(percorso: Path) -> list[str]:
    return senza_storia(percorso.read_text(encoding="utf-8")).split("\n")


def confronta(radice: Path = REPO) -> list[str]:
    arco = radice / ARCO
    difetti: list[str] = []
    testi = {f: _leggi(f) for f in file_controllati(radice)}
    for nome, (_, scheda, _d) in PREGEN.items():
        attesi: dict[str, tuple[str, int]] = {}
        sorgenti = [arco / RIFERIMENTO] + [arco / n for n in COPIE if not (n.startswith("ARC08-15") and nome in SENZA_HANDOUT)]
        for f in sorgenti + [radice / "Bestiario" / "png" / scheda]:
            bestiario = f.parent.name == "png"
            if f not in testi:
                difetti.append(f"{f.name}: {nome}: file mancante")
                continue
            righe = list(enumerate(testi[f], 1)) if bestiario else sezioni(testi[f], nome)
            # una scheda è tale se dice i pf: la sola carta dei poteri non basta
            letti = dichiarati(nome, righe)
            if not bestiario and not any(c == "pf" for _, c, _v in letti):
                difetti.append(f"{f.name}: {nome}: scheda non trovata")
                continue
            for n, campo, valore in letti:
                chiave, visto = campo, valore
                if campo.startswith("primo attacco"):
                    chiave = campo.replace("primo attacco", "attacco")
                if chiave not in attesi:
                    if f.name == RIFERIMENTO:
                        attesi[chiave] = (valore, n)
                    else:
                        attesi.setdefault(chiave, (valore, -n))
                    continue
                atteso, dove = attesi[chiave]
                if chiave != campo:
                    atteso = atteso.split("/")[0]
                if visto != atteso:
                    fonte = f"{RIFERIMENTO}:{dove}" if dove > 0 else f"la prima copia (riga {-dove})"
                    etichetta = f"{campo} {visto}" if campo in POTERI else f"{chiave} {visto}"
                    difetti.append(f"{f.name}:{n}: {nome}: {etichetta}, ma {fonte} scrive {atteso}")
    return difetti


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--radice", type=Path, default=REPO, help="la radice del repo da controllare")
    ap.add_argument("--check", action="store_true", help="è il comportamento di sempre: esce 1 se diverge")
    args = ap.parse_args(argv)
    difetti = confronta(args.radice)
    for d in difetti:
        print(d)
    if difetti:
        print(f"{len(difetti)} divergenze fra le copie delle schede dei pregen.")
        return 1
    print(f"Schede dei pregen: le copie coincidono ({len(PREGEN)} personaggi).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
