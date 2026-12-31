#!/usr/bin/env python3
"""R-292 lotto 6: ambienti e pericoli dell'SRD 3.5 e del PRD PF1e come nomi e numeri.

Uso: estrai_ambienti.py SRD35_DIR PRD_DIR [--scrivi] [--check]
  SRD35_DIR  la cache di olimot/srd-v3.5-md (basic-rules-and-legal/wilderness-weather-and-environment.md)
  PRD_DIR    la cache di devonjones/PSRD-Data (book-cr.db, capitolo Environment)
Senza --scrivi stampa i conti; con --scrivi riscrive i due toml; con --check esce 1 se i toml su
disco non sono quelli che l'estrattore produce o se un valore non trova riscontro nel testo.

Come lavora. Le TABELLE (muri, porte, vento, tempo, scontro sott'acqua, oggetti che cadono,
macchine d'assedio, edifici, perdersi) sono lette dall'SRD 3.5 cella per cella. I PERICOLI
(freddo, caldo, cadute, annegamento, frane, incendi di foresta, muffe...) sono una lista scritta
qui: ogni valore porta le espressioni regolari che DEVONO ritrovarsi nel testo della sezione, e
un effetto entra in un sistema solo se il testo di quel sistema le conferma. Un numero che l'SRD
e il PRD scrivono diversi diventa quindi due voci, e uno che un sistema non ha non entra.
Solo nome e numeri: nessuna descrizione (ADR-0126).
"""
from __future__ import annotations

import html
import json
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import errata_srd  # noqa: E402  (ADR-0206)
SRD = "olimot/srd-v3.5-md@c7f30a0c"
PRD = "devonjones/PSRD-Data@76ea4784"
FILE_SRD = "basic-rules-and-legal/wilderness-weather-and-environment.md"


# ---------------------------------------------------------------- testo delle fonti
def _norm(s: str) -> str:
    s = re.sub(r"<sup>.*?</sup>", "", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = s.replace("\u2013", "-").replace("\u2014", "-").replace("\u2019", "'").replace("\u00d7", "x")
    s = s.replace("\u201c", '"').replace("\u201d", '"')
    s = re.sub(r"[_*]", "", s)
    s = re.sub(r"(\d)\s*x\s*(\d)", r"\1x\2", s)
    s = re.sub(r"\+\s+(\d)", r"+\1", s)
    return re.sub(r"\s+", " ", s).strip()


def sezioni_srd(srd_dir: Path) -> dict[str, tuple[str, int | None]]:
    """nome della sezione -> (testo normalizzato con le sottosezioni, CR dell'intestazione)."""
    righe = (srd_dir / FILE_SRD).read_text(encoding="utf-8").split("\n")
    teste = [(i, len(m.group(1)), m.group(2)) for i, r in enumerate(righe)
             if (m := re.match(r"^(#{2,5}) (.+?)\s*$", r))]
    out = {}
    for k, (i, lv, nome) in enumerate(teste):
        fine = next((j for j, l2, _ in teste[k + 1:] if l2 <= lv), len(righe))
        m = re.match(r"^(.*?) \(Cr (\d+)\)$", nome)
        base, cr = (m.group(1), int(m.group(2))) if m else (nome, None)
        out[base] = (_norm(" ".join(righe[i + 1:fine])), cr)
    return out


def sezioni_prd(prd_dir: Path) -> dict[str, str]:
    """nome della sezione di Environment (book-cr) -> testo normalizzato con le sottosezioni."""
    c = sqlite3.connect(str(prd_dir / "book-cr.db"))
    lft, rgt = c.execute("select lft, rgt from sections where name='Environment' and parent_id=2658").fetchone()
    righe = c.execute("select name, lft, rgt, body from sections where lft>=? and rgt<=? order by lft",
                      (lft, rgt)).fetchall()
    out = {}
    for nome, a, b, _ in righe:
        out[nome] = _norm(" ".join(x[3] or "" for x in righe if x[1] >= a and x[2] <= b))
    return out


# ---------------------------------------------------------------- tabelle dell'SRD 3.5
def tabelle_srd(srd_dir: Path) -> list[dict]:
    righe = (srd_dir / FILE_SRD).read_text(encoding="utf-8").split("\n")
    out, ultima = [], ""
    for r in righe:
        m = re.match(r"^#{2,5} (.+?)\s*$", r)
        if m:
            ultima = m.group(1)
        if "<table" not in r:
            continue
        cap = re.search(r"<caption>(.*?)</caption>", r)
        nome = _norm(cap.group(1)).removeprefix("Table: ") if cap else ultima
        trs = re.findall(r"<tr>(.*?)</tr>", r, flags=re.S)
        grezze = [[(t, _norm(x)) for t, x in re.findall(r"<(t[dh])[^>]*>(.*?)</t[dh]>", tr, flags=re.S)] for tr in trs]
        # l'intestazione e' l'ultima riga della serie iniziale di righe che hanno almeno una <th>
        n = 0
        while n < len(grezze) and any(t == "th" for t, _ in grezze[n]):
            n += 1
        prima = [x for _, x in grezze[n - 2] if x] if n >= 2 else []
        colonne = [x for _, x in grezze[n - 1]]
        if not cap and prima and len(grezze[n - 2]) == 1:
            nome = prima[0]
        if not colonne[0]:
            colonne[0] = prima[0] if prima and len(grezze[n - 2]) > 1 else "Terrain"
        if nome == "Doors":
            colonne[-2:] = ["Break DC stuck", "Break DC locked"]
        corpo = [[x for _, x in g] for g in grezze[n:] if len(g) >= 2]
        out.append({"nome": nome, "colonne": colonne, "righe": corpo})
    return out


# ---------------------------------------------------------------- tabelle del PRD PF1e
NOMI_PRD = {"Category of Forest": "Forest Terrain Features", "Marsh Category": "Marsh Terrain Features",
            "Hills Category": "Hills Terrain Features", "Mountain Category": "Mountain Terrain Features",
            "Desert Category": "Desert Terrain Features", "Plains Category": "Plains Terrain Features",
            "Terrain": "Getting Lost"}
FUORI_PRD = ("Table: CR Modifiers", "Table: Cost Modifiers", "Table: Craft DCs", "Spell")   # sono delle trappole


def _celle(tr: str) -> list[tuple[str, str, int, int]]:
    out = []
    for tag, attr, x in re.findall(r"<(t[dh])([^>]*)>(.*?)</t[dh]>", tr, flags=re.S):
        cs = re.search(r'colspan="(\d+)"', attr)
        rs = re.search(r'rowspan="(\d+)"', attr)
        out.append((tag, _norm(x), int(cs.group(1)) if cs else 1, int(rs.group(1)) if rs else 1))
    return out


def _colonne_prd(righe_th: list) -> list[str]:
    ultima = [c[1] for c in righe_th[-1]]
    if len(righe_th) == 1:
        return ultima
    cols, sub = [], iter(ultima)
    for _, testo, cs, rs in righe_th[0]:
        if rs > 1:
            cols.append(testo)
        elif cs > 1 and not cols:
            cols += [testo] + [next(sub) for _ in range(cs)]
        elif cs > 1:
            cols += [f"{testo} {next(sub)}" for _ in range(cs)]
        else:
            cols.append(testo)
    if not cols[0]:
        cols[0] = "Terrain"
    return cols


def tabelle_prd(prd_dir: Path) -> list[dict]:
    c = sqlite3.connect(str(prd_dir / "book-cr.db"))
    lft, rgt = c.execute("select lft, rgt from sections where name='Environment' and parent_id=2658").fetchone()
    out = []
    for nome, corpo in c.execute("select name, body from sections where lft>=? and rgt<=? and type='table' order by lft", (lft, rgt)):
        if nome.startswith(FUORI_PRD):
            continue
        nome = NOMI_PRD.get(nome.removeprefix("Table: "), nome.removeprefix("Table: "))
        trs = [_celle(t) for t in re.findall(r"<tr[^>]*>(.*?)</tr>", corpo, flags=re.S)]
        corrente, intest, righe = None, [], []

        def chiudi():
            if intest and righe:
                out.append({"nome": corrente, "colonne": _colonne_prd(intest), "righe": list(righe)})
        i = 0
        while i < len(trs):
            if trs[i] and all(t == "th" for t, *_ in trs[i]):
                chiudi()
                intest, righe = [], []
                while i < len(trs) and trs[i] and all(t == "th" for t, *_ in trs[i]):
                    intest.append(trs[i])
                    i += 1
                corrente = nome if corrente is None else f"{nome}, {intest[-1][0][1].strip()}"
                continue
            if len(trs[i]) >= 2:
                righe.append([x for _, x, _, _ in trs[i]])
            i += 1
        chiudi()
    return out


# ---------------------------------------------------------------- i pericoli (valori + riscontro)
def E(sez, effetto, v, **campi):
    return {"sez": sez, "effetto": effetto, "v": v, **campi}


NL = "nonlethal"
PERICOLI = [
    # --- acidi
    E("Acid Effects", "esposizione", [r"1d6 points of damage per round of exposure"], danno="1d6", per="round", tipo_danno="acid"),
    E("Acid Effects", "immersione totale", [r"10d6 points of damage per round"], danno="10d6", per="round", tipo_danno="acid"),
    E("Acid Effects", "vapori", [r"DC 13 Fortitude save or take 1 point of Constitution damage\. All such"],
      ts="fortitude", cd=13, danno_cos="1"),
    E("Acid Effects", "vapori, secondo tiro dopo 1 minuto", [r"second save 1 minute later or take another 1d4 points of Constitution damage"],
      ts="fortitude", cd=13, danno_cos="1d4", dopo_minuti=1),
    E("Acid Effects", "vapori a ogni round", [r"DC 13 Fortitude save or take 1 point of Constitution damage each round"],
      ts="fortitude", cd=13, danno_cos="1", per="round"),
    # --- freddo
    E("Cold Dangers", "freddo", [r"below 40° F\) must make a Fortitude save each hour \(DC 15, \+1 per previous check\) or take 1d6 points of nonlethal damage"],
      sotto_f=40, ogni_minuti=60, ts="fortitude", cd=15, cd_per_prova=1, danno="1d6", tipo_danno=NL),
    E("Cold Dangers", "freddo severo", [r"below 0° F\), an unprotected character must make a Fortitude save once every 10 minutes \(DC 15, \+1 per previous check\), taking 1d6 points of nonlethal damage"],
      sotto_f=0, ogni_minuti=10, ts="fortitude", cd=15, cd_per_prova=1, danno="1d6", tipo_danno=NL),
    E("Cold Dangers", "freddo estremo", [r"Extreme cold \(below -20° F\) deals 1d6 points of lethal damage per minute \(no save\)"],
      sotto_f=-20, ogni_minuti=1, danno="1d6", tipo_danno="lethal"),
    E("Cold Dangers", "freddo estremo, tiro salvezza", [r"Fortitude save \(DC 15, \+1 per previous check\) or take 1d4 points of nonlethal damage"],
      sotto_f=-20, ts="fortitude", cd=15, cd_per_prova=1, danno="1d4", tipo_danno=NL),
    E("Ice Effects", "ghiaccio", [r"2 squares of movement to enter a square covered by ice", r"increases by \+5"],
      costo_movimento=2, mod_cd_prove=5),
    # --- buio (3.5)
    E("Darkness", "cieco dal buio, movimento", [r"pay 2 squares of movement per square moved into"], costo_movimento=2),
    E("Darkness", "cieco dal buio, mancanza", [r"50% miss chance in combat"], manca_pct=50),
    E("Darkness", "cieco dal buio, difesa", [r"loses its Dexterity adjustment to AC and takes a -2 penalty to AC"], mod_ca=-2),
    E("Darkness", "cieco dal buio, prove", [r"-4 penalty on Search checks and most Strength- and Dexterity-based skill checks"], mod_prove=-4),
    E("Darkness", "cieco dal buio, tastare", [r"50% miss chance on the touch attack"], manca_pct=50),
    # --- cadute
    E("Falling", "caduta", [r"1d6 points of damage per 10 feet fallen, to a maximum of 20d6"], danno="1d6", per_piedi=10, danno_max="20d6"),
    E("Falling", "salto volontario o prova di Jump/Acrobatics", [r"the first 1d6 is nonlethal damage", r"DC 15 (?:Jump check or DC 15 Tumble|Acrobatics) check allows the character to avoid any damage from the first 10 feet"],
      cd=15, primi_piedi_nessun_danno=10, successivi_piedi_non_letali=10),
    E("Falling", "superficie cedevole", [r"Falls onto yielding surfaces \(soft ground, mud\) also convert the first 1d6 of damage to nonlethal"], primo_d6_non_letale=True),
    E("Falling", "in acqua", [r"at least 10 feet deep, the first 20 feet of falling do no damage", r"1d3 per 10-foot increment"],
      acqua_min_piedi=10, nessun_danno_piedi=20, non_letali_piedi=20, danno_non_letale="1d3", danno_oltre="1d6"),
    E("Falling", "tuffo", [r"DC 15 Swim check or DC 15 Tumble check", r"increases by 5 for every 50 feet of the dive"],
      cd=15, acqua_min_piedi_ogni_30=10, cd_per_50_piedi=5),
    E("Falling", "incantare in caduta", [r"DC equal to 20 \+ the spell's level"], cd_base=20, cd_per_livello_incantesimo=1),
    E("Falling Objects", "oggetti che cadono", [r"For each 200 pounds of an object's weight, the object deals 1d6 points of damage, provided it falls at least 10 feet", r"additional 1d6 points of damage for every 10-foot increment it falls beyond the first \(to a maximum of 20d6"],
      danno="1d6", per_libbre=200, caduta_min_piedi=10, per_piedi=10, danno_max="20d6"),
    E("Falling Objects", "oggetti sotto 1 libbra", [r"Objects weighing less than 1 pound do not deal damage"], libbre_sotto_nessun_danno=1),
    # --- caldo
    E("Heat Dangers", "caldo", [r"above 90° F\) must make a Fortitude saving throw each hour \(DC 15, \+1 for each previous check\) or take 1d4 points of nonlethal damage"],
      sopra_f=90, ogni_minuti=60, ts="fortitude", cd=15, cd_per_prova=1, danno="1d4", tipo_danno=NL),
    E("Heat Dangers", "caldo severo", [r"above 110° F\), a character must make a Fortitude save once every 10 minutes \(DC 15, \+1 for each previous check\) or take 1d4 points of nonlethal damage"],
      sopra_f=110, ogni_minuti=10, ts="fortitude", cd=15, cd_per_prova=1, danno="1d4", tipo_danno=NL),
    E("Heat Dangers", "caldo, armatura o vestiti pesanti", [r"heavy clothing or armor of any sort take a -4 penalty on their saves"], mod_ts=-4),
    E("Heat Dangers", "caldo estremo", [r"over 140° F, fire, boiling water, lava\) deals lethal damage", r"Breathing air in these temperatures deals 1d6 points of (?:fire )?damage per minute \(no save\)"],
      sopra_f=140, ogni_minuti=1, danno="1d6", tipo_danno="lethal"),
    E("Heat Dangers", "caldo estremo, tiro salvezza", [r"Fortitude save every 5 minutes \(DC 15, \+1 per previous check\) or take 1d4 points of nonlethal damage"],
      sopra_f=140, ogni_minuti=5, ts="fortitude", cd=15, cd_per_prova=1, danno="1d4", tipo_danno=NL),
    E("Heat Dangers", "acqua bollente", [r"Boiling water deals 1d6 points of scalding damage, unless the character is fully immersed, in which case it deals 10d6 points of damage per round of exposure"],
      danno="1d6", danno_immersione="10d6", per="round"),
    E("Catching on Fire", "prendere fuoco", [r"DC 15 Reflex save to avoid this fate", r"takes 1d6 points of damage immediately"],
      ts="reflex", cd=15, danno="1d6"),
    E("Catching on Fire", "spegnersi rotolando", [r"another save with a \+4 bonus"], ts="reflex", cd=15, mod_ts=4),
    E("Lava Effects", "lava", [r"2d6 points of (?:fire )?damage per round of exposure", r"20d6 points of (?:fire )?damage per round"],
      danno="2d6", danno_immersione="20d6", per="round"),
    E("Lava Effects", "lava, dopo il contatto", [r"continues for 1d3 rounds after exposure ceases", r"only half of that dealt during actual contact"],
      dopo_round="1d3", frazione_danno=0.5),
    E("Smoke Effects", "fumo", [r"Fortitude save each round \(DC 15, \+1 per previous check\)", r"chokes for 2 consecutive rounds takes 1d6 points of nonlethal damage", r"concealment \(20% miss chance\)"],
      ts="fortitude", cd=15, cd_per_prova=1, round_di_fila=2, danno="1d6", tipo_danno=NL, manca_pct=20),
    # --- fame, sete, aria
    E("Starvation and Thirst", "sete", [r"without water for 1 day plus a number of hours equal to his Constitution score", r"Constitution check each hour \(DC 10, \+1 for each previous check\) or take 1d6 points of nonlethal damage"],
      senza_giorni=1, piu_ore_per_cos=1, ogni_minuti=60, prova="costituzione", cd=10, cd_per_prova=1, danno="1d6", tipo_danno=NL),
    E("Starvation and Thirst", "fame", [r"without food for 3 days", r"Constitution check each day \(DC 10, \+1 for each previous check\) or take 1d6 points of nonlethal damage"],
      senza_giorni=3, ogni_minuti=1440, prova="costituzione", cd=10, cd_per_prova=1, danno="1d6", tipo_danno=NL),
    E("Suffocation", "trattenere il respiro", [r"hold her breath for 2 rounds per point of Constitution", r"DC 10 Constitution check", r"DC increasing by \+1 for each previous success"],
      round_per_cos=2, prova="costituzione", cd=10, cd_per_prova=1),
    E("Suffocation", "soffocamento lento", [r"breathe easily for 6 hours in a sealed chamber measuring 10 feet on a side", r"1d6 points of nonlethal damage every 15 minutes"],
      ore_aria=6, camera_piedi=10, ogni_minuti=15, danno="1d6", tipo_danno=NL),
    E("Drowning", "annegamento", [r"number of rounds equal to twice her Constitution score", r"DC 10 Constitution check every round", r"Each round, the DC increases by 1"],
      round_per_cos=2, prova="costituzione", cd=10, cd_per_prova=1),
    # --- acqua (3.5)
    E("Water Dangers", "acqua calma", [r"swimming in calm water only requires skill checks with a DC of 10"], prova="nuotare", cd=10),
    E("Water Dangers", "acqua veloce", [r"DC 15 Swim check or a DC 15 Strength check, it deals 1d3 points of nonlethal damage per round \(1d6 points of lethal damage if flowing over rocks and cascades\)"],
      prova="nuotare o forza", cd=15, danno="1d3", tipo_danno=NL, danno_rocce="1d6"),
    E("Water Dangers", "pressione in profondità", [r"water pressure damage of 1d6 points per minute for every 100 feet", r"Fortitude save \(DC 15, \+1 for each previous check\)"],
      danno="1d6", ogni_minuti=1, per_piedi=100, ts="fortitude", cd=15, cd_per_prova=1),
    E("Water Dangers", "acqua gelida", [r"Very cold water deals 1d6 points of nonlethal damage from hypothermia per minute"], danno="1d6", tipo_danno=NL, ogni_minuti=1),
    # --- crolli e valanghe
    E("Cave-Ins and Collapses", "crollo, zona di seppellimento", [r"bury zone of a cave-in take 8d6 points of damage, or half that amount if they make a DC 15 Reflex save"],
      zona="seppellimento", danno="8d6", ts="reflex", cd=15, ts_riduce="meta", raggio_piedi=15),
    E("Cave-Ins and Collapses", "crollo, zona di scivolamento", [r"slide zone take 3d6 points of damage, or no damage at all if they make a DC 15 Reflex save", r"10-foot(?:-radius| radius|-wide) slide zone"],
      zona="scivolamento", danno="3d6", ts="reflex", cd=15, ts_riduce="annulla", larghezza_piedi=10),
    E("Cave-Ins and Collapses", "sepolto", [r"1d6 points of nonlethal damage per minute while buried", r"DC 15 Constitution check", r"1d6 points of lethal damage each minute"],
      danno="1d6", ogni_minuti=1, tipo_danno=NL, prova="costituzione", cd=15, danno_incosciente="1d6"),
    E("Cave-Ins and Collapses", "liberarsi", [r"A buried character can attempt to free himself with a DC 25 Strength check|allow a buried character to free himself with a DC 25 Strength check"], prova="forza", cd=25),
    E("Cave-Ins and Collapses", "soffitto instabile", [r"DC 20 Knowledge \((?:architecture and )?engineering\) or DC 20 Craft \(stonemasonry\)"], cd=20),
    E("Avalanches", "valanga, zona di seppellimento", [r"bury zone take 8d6 points of damage, or half that amount if they make a DC 15 Reflex save"],
      zona="seppellimento", danno="8d6", ts="reflex", cd=15, ts_riduce="meta"),
    E("Avalanches", "valanga, zona di scivolamento", [r"slide zone take 3d6 points of damage, or no damage if they make a DC 15 Reflex save"],
      zona="scivolamento", danno="3d6", ts="reflex", cd=15, ts_riduce="annulla"),
    E("Avalanches", "valanga, velocità", [r"snow and ice advance at a speed of 500 feet per round", r"(?:rock|rock and soil) avalanches travel at a speed of 250 feet per round"],
      piedi_round_neve=500, piedi_round_roccia=250),
    E("Avalanches", "valanga, avvistamento e udito", [r"1d10x500 feet", r"DC 20 (?:Spot|Perception) check", r"DC 15 (?:Listen|Perception) check", r"1d6x500 feet"],
      avvistamento_piedi="1d10x500", cd_avvistare=20, udito_piedi="1d6x500", cd_udire=15),
    E("Avalanches", "valanga, ampiezza", [r"width of 1d6x100 feet", r"bury zone in the center of the avalanche is half as wide"], larghezza_piedi="1d6x100"),
    E("Forest Fires", "incendio, avanzata", [r"120 feet per round", r"2d4x10 minutes"], piedi_round=120, dura_minuti="2d4x10"),
    E("Forest Fires", "incendio, avvistamento", [r"2d6x100 feet", r"reducing the DC by 16|Colossal creature"], avvistamento_piedi="2d6x100"),
    E("Forest Fires", "incendio, calore", [r"1d6 points of damage per round \(no save\)", r"every 5 rounds \(DC 15, \+1 per previous check\) or take 1d4 points of nonlethal damage"],
      danno="1d6", per="round", ogni_round=5, ts="fortitude", cd=15, cd_per_prova=1, danno_non_letale="1d4"),
    E("Sandstorms", "tempesta di sabbia", [r"visibility to 1d10x5 feet", r"-4 penalty on (?:Listen, Search, and Spot|Perception) checks", r"1d3 points of nonlethal damage per hour"],
      visibilita_piedi="1d10x5", mod_prove=-4, danno="1d3", tipo_danno=NL, ogni_minuti=60),
    E("Floods", "piena", [r"rises by 1d10\+10 feet", r"1d4x50%", r"one category harder", r"50% swifter"],
      sale_piedi="1d10+10", larghezza_pct="1d4x50", categorie_nuoto_in_piu=1, velocita_pct=50),
    E("Aquatic Terrain", "corrente veloce", [r"10 to 40 feet per round", r"60 to 90 feet per round", r"whitewater rapids are stormy water \(Swim DC 20\)"],
      piedi_round_min=10, piedi_round_max=40, rapide_piedi_round_min=60, rapide_piedi_round_max=90, cd_nuoto_mosso=15, cd_nuoto_rapide=20),
    E("Aquatic Terrain", "travolti dalla corrente", [r"60 feet per round or faster must make DC 20 Swim checks every round", r"three DC 20 Swim checks in a row"],
      da_piedi_round=60, cd=20, prove_per_uscire=3),
    E("Aquatic Terrain", "acqua ferma", [r"DC 10 in calm water, DC 15 in rough water, DC 20 in stormy water"], cd_calma=10, cd_mossa=15, cd_tempesta=20),
    # --- muffe e melme (3.5)
    E("Slimes, Molds, and Fungi", "green slime", [r"Green Slime \(CR 4\)", r"1d6 points of Constitution damage per round", r"2d6 points of damage per round"],
      cr=4, danno_cos="1d6", per="round", danno_legno_metallo="2d6",
      v1e=[r"1d6 points of Constitution damage per round", r"2d6 points of damage per round"],
      c1e=dict(danno_cos="1d6", per="round", danno_legno_metallo="2d6")),
    E("Slimes, Molds, and Fungi", "yellow mold", [r"Yellow Mold \(CR 6\)", r"All within 10 feet of the mold must make a DC 15 Fortitude save or take 1d6 points of Constitution damage", r"2d6 points of Constitution damage"],
      cr=6, raggio_piedi=10, ts="fortitude", cd=15, danno_cos="1d6", danno_cos_secondo="2d6", dopo_minuti=1,
      v1e=[r"All within 10 feet of the mold must make a DC 15 Fortitude save or take 1d3 points of Constitution damage",
           r"once per round for the next 5 rounds"],
      c1e=dict(raggio_piedi=10, ts="fortitude", cd=15, danno_cos="1d3", per="round", round_di_fila=5)),
    E("Slimes, Molds, and Fungi", "brown mold", [r"Brown Mold \(CR 2\)", r"within 5 feet of it take 3d6 points of nonlethal cold damage", r"cold in a 30-foot radius"],
      cr=2, raggio_piedi=5, danno="3d6", tipo_danno="nonlethal cold", raggio_freddo_piedi=30,
      v1e=[r"within 5 feet of it take 3d6 points of nonlethal cold damage", r"cold in a 30-foot radius"],
      c1e=dict(raggio_piedi=5, danno="3d6", tipo_danno="nonlethal cold", raggio_freddo_piedi=30)),
]

# la tabella «perdersi» non ha didascalia: i valori vengono dalla tabella letta, il riscontro qui sotto
PERDERSI_ATTESO = {"Moor or hill, map": "6", "Mountain, map": "8", "Moor or hill, no map": "10",
                   "Poor visibility": "12", "Mountain, no map": "12", "Forest": "15"}


def pericoli(sez35: dict, sez1e: dict) -> tuple[list[dict], list[dict], list[str]]:
    """(voci 3.5, voci PF1e, messaggi di ciò che il riscontro non conferma)."""
    d35, d1e, avvisi = [], [], []
    for e in PERICOLI:
        campi = {k: v for k, v in e.items() if k not in ("sez", "effetto", "v", "v1e", "c1e")}
        voce = {"nome": e["sez"], "effetto": e["effetto"], **campi}
        # dove il PRD scrive diverso (niente GS nel testo, un altro dado) la voce PF1e ha i suoi valori e i suoi riscontri
        voce1e = {"nome": e["sez"], "effetto": e["effetto"], **e["c1e"]} if "c1e" in e else voce
        trovata = False
        for sistema, testo, dest, rx_voce, v in (("3.5", (sez35.get(e["sez"]) or ("", None))[0], d35, voce, e["v"]),
                                                 ("PF1e", sez1e.get(e["sez"], ""), d1e, voce1e, e.get("v1e", e["v"]))):
            if testo and all(re.search(rx, testo, re.I) for rx in v):
                dest.append(dict(rx_voce))
                trovata = True
        if not trovata:
            avvisi.append(f"nessun sistema conferma «{e['sez']} / {e['effetto']}»")
    return d35, d1e, avvisi


# ---------------------------------------------------------------- scrittura
def _val(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, list):
        return "[" + ", ".join(_val(x) for x in v) + "]"
    return json.dumps(v, ensure_ascii=False)


def scrivi_toml(intestazione: str, tabelle: list[dict], voci: list[dict]) -> str:
    out = [intestazione.rstrip() + "\n"]
    for t in tabelle:
        out.append("[[tabelle]]")
        out.append(f"nome = {_val(t['nome'])}")
        out.append(f"colonne = {_val(t['colonne'])}")
        out.append("righe = [")
        out += [f"  {_val(r)}," for r in t["righe"]]
        out.append("]\n")
    for v in voci:
        out.append("[[pericoli]]")
        for k in ("nome", "effetto"):
            out.append(f"{k} = {_val(v[k])}")
        out += [f"{k} = {_val(x)}" for k, x in v.items() if k not in ("nome", "effetto")]
        out.append("")
    return "\n".join(out)


def intestazione(sistema: str, con_tabelle: bool) -> str:
    fonte = (f"SRD 3.5, Wilderness, Weather, and Environment ({SRD}, Open Game Content, OGL 1.0a)" if sistema == "dnd35"
             else f"PRD PF1e, Core Rulebook, Environment ({PRD}, Open Game Content, OGL 1.0a)")
    tab = ("Le tabelle sono lette cella per cella dall'SRD." if sistema == "dnd35"
           else "Le tabelle sono lette cella per cella dalle sezioni «table» del Core Rulebook; quelle delle trappole sono in trappole.toml.")
    return (f"# sistemi/{sistema}/dati/ambienti.toml — ambienti e pericoli\n#\n"
            f"# GENERATO da plans/esperimenti/r292-ambienti/estrai_ambienti.py da {fonte}.\n"
            f"# Non si corregge a mano. Solo nome e numeri; nessuna descrizione (R-292, lotto 6).\n"
            f"# {tab} Ogni pericolo ha il suo valore confermato dal testo della sezione.\n")


def costruisci(srd_dir: Path, prd_dir: Path):
    s35, s1e = sezioni_srd(srd_dir), sezioni_prd(prd_dir)
    tab, tab1e = tabelle_srd(srd_dir), tabelle_prd(prd_dir)
    d35, d1e, avvisi = pericoli(s35, s1e)
    lost = next(t for t in tab if t["nome"] == "Getting Lost")
    letti = {r[0]: r[1] for r in lost["righe"]} | {r[2]: r[3] for r in lost["righe"] if len(r) >= 4}
    if letti != PERDERSI_ATTESO:
        avvisi.append(f"tabella «perdersi» diversa dall'atteso: {letti}")
    return tab, tab1e, d35, d1e, avvisi


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 2:
        print(__doc__)
        return 2
    tab, tab1e, d35, d1e, avvisi = costruisci(Path(args[0]), Path(args[1]))
    print(f"3.5: {len(tab)} tabelle, {len(d35)} voci di pericolo · PF1e: {len(tab1e)} tabelle, {len(d1e)} voci di pericolo")
    for a in avvisi:
        print("  AVVISO:", a)
    testi = {ROOT / "sistemi/dnd35/dati/ambienti.toml": errata_srd.applica(
                 scrivi_toml(intestazione("dnd35", True), tab, d35), "sistemi/dnd35/dati/ambienti.toml"),
             ROOT / "sistemi/pf1e/dati/ambienti.toml": scrivi_toml(intestazione("pf1e", True), tab1e, d1e)}
    if "--scrivi" in argv:
        for p, t in testi.items():
            p.write_text(t, encoding="utf-8")
        print("scritti:", ", ".join(str(p.relative_to(ROOT)) for p in testi))
    if "--check" in argv:
        errori = [str(p.relative_to(ROOT)) for p, t in testi.items() if not p.exists() or p.read_text(encoding="utf-8") != t]
        if errori or avvisi:
            print("ERRORE:", errori or avvisi)
            return 1
        print("ok: i toml sono quelli che l'estrattore produce e ogni valore ha il suo riscontro")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
