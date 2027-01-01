#!/usr/bin/env python3
"""Libreria di stile delle mappe di battaglia campale (ex genera-v11.py, generalizzata).

Tutto ciò che è uguale su ogni mappa sta qui: icone game-icons.net (CC BY 3.0) da icons.json,
ritratti tondi da ../volti/, cerchi dei briganti, blocchi dei reparti, targhe soglie coi due dadi,
caselle «restano» (solo sulla mappa), testata VINCETE / PERDETE / ROUND, legenda e credito.
Le mappe diverse stanno in genera-mappe.py come dati; i fondi (strada, scala, guado, ponte) sono
qui come funzioni di sfondo.

Regole: ogni testo su mappa resta una regola del fascicolo, nessun consiglio tattico, pronomi neutri.
Uscita per mappa: PNG colore, PNG grigio, PDF A4 orizzontale (vedi esporta()).
"""
import base64
import io
import json
import math
import os
import random

import pymupdf
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
# Solo le icone usate, dal pacchetto npm @iconify-json/game-icons 1.2.4 (vedi ATTRIBUZIONE.md).
with open(os.path.join(HERE, "icone.json"), encoding="utf-8") as _f:
    ICONS = json.load(_f)
REPO = os.path.abspath(os.path.join(HERE, *[os.pardir] * 5))
RITRATTI = os.path.join(REPO, "08_La Battaglia Di Hammerfist", "immagini", "ritratti")
# Testa di ogni ritratto approvato: x, y, lato in pixel sul file 1800x1005.
TESTE = {"dara": ("dara-occhiolesto", 559, 109, 438), "harbek": ("harbek-runaforte", 750, 62, 438),
         "nala": ("nala-cantapietre", 602, 57, 535), "yrsa": ("yrsa-portastendardo", 750, 55, 437)}
USCITA = os.environ.get("RS_MAPPE_USCITA") or os.path.join(os.path.dirname(HERE), "uscita", "stile-v11")
W, H = 1188, 840
INK, LIGHT, PAPER = "#2a1d12", "#f6eccd", "#efe4c4"
RED, BLUE, GREEN, PURP = "#9b2f22", "#2f5577", "#3f6b2e", "#4b2d5c"
WATER, WOOD, BANK, ROAD, TREE = "#6f97b0", "#b58b55", "#cdbf96", "#d8cfb2", "#3f5f2c"
GUADO, CIOTTOLO, ROCCIA, PEDATA = "#b8d6e8", "#cfc6b4", "#b9a77e", "#e9e2c8"
CREDITO = "Icone: Lorc, Delapouite, sbed, Skoll, Carl Olsen, Caro Asercion · game-icons.net, CC BY 3.0 · ricolorate"


# ---------- primitive SVG ----------

def dati(img, fmt="PNG"):
    b = io.BytesIO()
    img.save(b, fmt)
    return f"data:image/{fmt.lower()};base64," + base64.b64encode(b.getvalue()).decode()


_TONDI = {}


def tondo(nome):
    """Ritratto ritagliato tondo davvero: il renderer SVG ignora clipPath."""
    if nome not in _TONDI:
        file, x, y, lato = TESTE[nome]
        im = Image.open(os.path.join(RITRATTI, file + ".jpg")).convert("RGBA")
        im = im.crop((x, y, x + lato, y + lato)).resize((360, 360), Image.LANCZOS)
        m = Image.new("L", (1440, 1440), 0)
        ImageDraw.Draw(m).ellipse((0, 0, 1439, 1439), fill=255)
        im.putalpha(m.resize((360, 360), Image.LANCZOS))
        _TONDI[nome] = dati(im)
    return _TONDI[nome]


def ic(nome, x, y, s, col=LIGHT):
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s / 512:.4f})" fill="{col}">'
            f'{ICONS[nome]["body"].replace("currentColor", col)}</g>')


def t(x, y, s, size=20, col=INK, anchor="middle", bold=True):
    return (f'<text x="{x}" y="{y}" font-family="DejaVu Sans, sans-serif" font-size="{size}" '
            f'font-weight="{"bold" if bold else "normal"}" fill="{col}" text-anchor="{anchor}">{s}</text>')


def rett(x, y, w, h, fill, stroke=INK, sw=3, r=10, tratteggio=False):
    dash = ' stroke-dasharray="8,6"' if tratteggio else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"{dash}/>')


def cerchio(cx, cy, r, fill, stroke=INK, sw=4):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def linea(x1, y1, x2, y2, col=INK, sw=5):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="{sw}"/>'


def dado(x, y, s, bianco):
    """Dado da venti col suo colore: rosso per colpire, bianco per difendersi."""
    pt = [(x + s / 2 + s / 2 * math.sin(k * math.pi / 3), y + s / 2 - s / 2 * math.cos(k * math.pi / 3))
          for k in range(6)]
    fill, segno = ("#ffffff", INK) if bianco else (RED, "#ffffff")
    return (f'<polygon points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pt)}" fill="{fill}" '
            f'stroke="{LIGHT if not bianco else INK}" stroke-width="2"/>' + t(x + s / 2, y + s * 0.66, "20", s * 0.42, segno))


# ---------- pezzi della regola ----------

def soglie(x, y, difesa, assalto):
    """Targa 196x46: dado rosso e scudo (difesa), dado bianco e spade (assalto)."""
    return (rett(x, y, 196, 46, INK, LIGHT, 2)
            + dado(x + 5, y + 8, 30, False) + ic("shield", x + 37, y + 10, 26)
            + t(x + 80, y + 34, difesa, 28, LIGHT)
            + dado(x + 102, y + 8, 30, True) + ic("crossed-swords", x + 134, y + 10, 26)
            + t(x + 177, y + 34, assalto, 28, LIGHT))


def restano(x, y, w=124):
    """Casella «restano» di un reparto: solo sulla mappa, si scrive a matita."""
    return (rett(x, y, w, 60, "#fffaf0") + t(x + w / 2, y + 18, "restano", 15, INK, bold=False)
            + linea(x + 16, y + 48, x + w - 16, y + 48, INK, 2))


def briganti(cx, cy, r, col, icona, n, attesa=False):
    """Cerchio dei briganti: icona, numero di briganti; tratteggiato se in posto d'attesa."""
    s = cerchio(cx, cy, r, col, LIGHT, 5)
    if attesa:
        for k in range(20):
            a = k * math.pi / 10
            s += cerchio(cx + (r + 11) * math.cos(a), cy + (r + 11) * math.sin(a), 3.4, INK, INK, 1)
    return s + ic(icona, cx - r * 0.5, cy - r * 0.86, r, LIGHT) + t(cx, cy + r * 0.68, n, r * 0.66, LIGHT)


def reparto(x, y, col, icona, n, lato=128):
    """Quadrato di un reparto di nani: icona, numero di soldati (lato 128 sulle mappe grandi, 100 sulla media)."""
    k = lato / 128
    s = rett(x + 6 * k, y + 6 * k, lato, lato, INK, INK, 1, 12 * k) + rett(x, y, lato, lato, col, LIGHT, 5, 12 * k)
    return s + ic(icona, x + 26 * k, y + 6 * k, 76 * k) + t(x + lato / 2, y + lato - 10 * k, n, 36 * k, LIGHT)


def eroe(cx, cy, nome, ruolo):
    """Eroe: ritratto tondo, poi la cartella con il nome e il ruolo («guida» o «gesto»)."""
    s = cerchio(cx, cy, 43, INK, INK, 1)
    s += f'<image x="{cx - 40}" y="{cy - 40}" width="80" height="80" href="{tondo(nome)}" xlink:href="{tondo(nome)}"/>'
    s += rett(cx - 50, cy + 40, 100, 44, "#fffaf0", INK, 2, 8)
    misura = 14 if len(ruolo) <= 10 else 12   # «portastendardo» non esce dalla cartella
    return s + t(cx, cy + 60, nome.capitalize(), 20) + t(cx, cy + 78, ruolo, misura, INK, bold=False)


def gettone(cx, cy, testo, r=24):
    """Segnalino di un eroe senza ritratto (quando la fonte non dice chi è): tondo con la scritta."""
    return cerchio(cx, cy, r, "#fffaf0", INK, 2) + t(cx, cy + 5, testo, 13, INK)


def capitano(cx, cy, r):
    """Capitano dei mercenari: doppio bordo, spada al centro, senza numero (si affronta in duello)."""
    s = cerchio(cx, cy, r, "#fffaf0", INK, 3) + cerchio(cx, cy, r - 3, "none", INK, 1)
    return s + ic("broadsword", cx - r * 0.55, cy - r * 0.55, r * 1.1, INK)


def banda(x, y, w, h, testo, fill, col=LIGHT, size=20, anchor="middle"):
    """Targhetta piena con un testo (titoli dei reparti, «TAGLIABORSE», «MAZZIERI»)."""
    tx = x + w / 2 if anchor == "middle" else x + 10
    return rett(x, y, w, h, fill, LIGHT if fill != "#fffaf0" else INK, 2, 8) + t(tx, y + h * 0.66, testo, size, col, anchor)


def nota(x, y, w, h, righe, freccia=None):
    """Riquadro di testo con una o più righe (y relativa alla cima del riquadro)."""
    s = rett(x, y, w, h, "#fffaf0", INK, 2, 8)
    for dy, testo, size in righe:
        s += t(x + w / 2, y + dy, testo, size, INK, "middle", True)
    if freccia:
        s += linea(*freccia, INK, 4)
    return s


def tacche(x, y):
    """Tre caselle vuote di un settore: si annerisce una tacca per volta (si scrive a matita)."""
    return "".join(rett(x + i * 28, y, 24, 24, "#fffaf0", INK, 2, 4) for i in range(3))


def morale(x, y):
    """Contatore del morale: da -5 a +4, la partenza (+2) con il bordo doppio."""
    s = t(x, y - 6, "MORALE: si parte da +2", 14, INK, "start")
    for i in range(10):
        v = i - 5
        cxx = x + i * 40
        etich = f"+{v}" if v > 0 else ("\u2212" + str(-v) if v < 0 else "0")
        s += rett(cxx, y, 36, 28, "#fffaf0", INK, 3 if v == 2 else 1, 4) + t(cxx + 18, y + 20, etich, 14, INK)
    return s


DU_X0, DU_YB, DU_Q = 90, 700, 56   # duello: angolo in basso a sinistra della griglia 18 x 10, quadretto 56 px


def cella_x(col):
    return DU_X0 + (col - 0.5) * DU_Q


def cella_y(riga):
    return DU_YB - (riga - 0.5) * DU_Q


# ---------- testata, legenda, credito ----------

def testata(vince=None, perde=None, caduti=False, rounds=4, etichetta="ROUND"):
    """Testata uguale su ogni mappa: VINCETE, PERDETE, ROUND 1-4 nello stesso posto.

    Sul ponte (caduti=True) VINCETE è la fila dei 18 caduti; sulle altre mappe è il testo della vittoria.
    """
    # righe spostate in giù: la cima del testo sta a 5 mm dal bordo del foglio (20 unità; VINCETE a baseline 48)
    s = f'<rect x="0" y="0" width="{W}" height="96" fill="{INK}"/>'
    s += t(20, 48, "VINCETE", 26, LIGHT, "start")
    if caduti:
        for i in range(18):
            x = 180 + i * 46
            ult = i == 17
            s += rett(x, 23, 40, 36, "#f0b429" if ult else "#fffaf0", LIGHT, 2, 6)
            s += ic("death-skull", x + 7, 28, 26, INK if ult else "#8b7f68")
        s += t(1020, 48, "briganti caduti", 17, LIGHT, "start", False)
    elif vince:
        s += t(180, 48, vince, 19, LIGHT, "start", False)
    s += t(20, 85, "PERDETE", 26, "#f0a090", "start")
    if perde:
        s += t(180, 84, perde, 19, LIGHT, "start", False)
    passo = 42 if rounds <= 4 else 36
    primo = 1150 - (rounds - 1) * passo
    s += t(primo - 24, 84, etichetta, 18, LIGHT, "end")
    for i in range(rounds):
        cx = primo + i * passo
        s += cerchio(cx, 75, 17, "#f0a090" if i == rounds - 1 else LIGHT, LIGHT, 2) + t(cx, 82, str(i + 1), 19, INK)
    return s


def legenda(mercenari=False, credito=None):
    """Legenda uguale su ogni mappa, e il credito in basso a sinistra (fuori dalla riga della matita)."""
    # cima e fondo della legenda a 5 mm dal bordo (20 unità): righe e credito più in alto
    s = f'<rect x="0" y="754" width="{W}" height="86" fill="{PAPER}"/>' + linea(0, 754, W, 754, INK, 3)
    s += cerchio(30, 784, 17, RED) + ("" if mercenari else cerchio(68, 784, 17, PURP)) + t(102, 778, "mercenari" if mercenari else "briganti", 17, INK, "start")
    s += t(102, 798, "il numero: quanti sono", 16, INK, "start", False)
    s += dado(286, 764, 38, False) + ic("shield", 330, 768, 30, INK)
    s += t(368, 778, "rosso: colpite" if mercenari else "difesa: col dado rosso", 17, INK, "start")
    s += t(368, 798, "la loro difesa (scudo)" if mercenari else "se ci arrivate, ne cadono", 16, INK, "start", False)
    s += dado(618, 764, 38, True) + ic("crossed-swords", 662, 768, 30, INK)
    s += t(700, 778, "bianco: vi difendete" if mercenari else "assalto: col dado bianco", 17, INK, "start")
    s += t(700, 798, "dal loro assalto (spade)" if mercenari else "sotto: cadono soldati vostri", 16, INK, "start", False)
    s += rett(950, 764, 48, 38, "#fffaf0") + linea(958, 792, 990, 792, INK, 2)
    s += t(1008, 778, "restano", 17, INK, "start")
    s += t(1008, 798, "scrivete a matita", 15, INK, "start", False)
    s += t(24, 816, credito or CREDITO, 13, INK, "start", False)
    return s


def legenda_duello():
    """Legenda del duello: solo le cose che stanno su questa mappa."""
    s = f'<rect x="0" y="754" width="{W}" height="86" fill="{PAPER}"/>' + linea(0, 754, W, 754, INK, 3)
    voci = ((24, "sacco", "il carico: 8 quadretti", "sotto: 24 danni"),
            (300, "pedana", "la pedana", "in alto: +2"),
            (540, "ghiaccio", "il ghiaccio", "conta due"),
            (780, "carro", "il carro", "non ci si passa"),
            (1010, "capitano", "Scorzanera", "il capitano"))
    for x, tipo, a, b in voci:
        if tipo == "sacco":
            s += _sacco(x + 20, 782)
        elif tipo == "pedana":
            s += rett(x, 766, 40, 34, "#e9dcc0", INK, 3, 2) + linea(x, 778, x + 40, 778, "#8a6638", 2) + linea(x, 789, x + 40, 789, "#8a6638", 2)
        elif tipo == "ghiaccio":
            s += rett(x, 766, 40, 34, "#d6ecf7", INK, 2, 2) + linea(x + 6, 776, x + 20, 788, "#8fbcd4", 2) + linea(x + 20, 788, x + 34, 782, "#8fbcd4", 2)
        elif tipo == "carro":
            s += rett(x, 768, 40, 20, "#8a6f4a", INK, 2, 2) + _ruota_carro(x + 8, 791, 9) + _ruota_carro(x + 32, 791, 9)
        else:
            s += capitano(x + 20, 783, 18)
        s += t(x + 52, 778, a, 17, INK, "start") + t(x + 52, 798, b, 16, INK, "start", False)
    s += t(24, 824, CREDITO, 12, INK, "start", False)
    return s


# ---------- sfondi ----------

def sfondo_ponte():
    """Il ponte del Salice (v11): strada, fiume, ponte di assi, salici, posto di guardia, carro."""
    s = f'<rect x="0" y="96" width="{W}" height="150" fill="{ROAD}"/>'
    s += f'<rect x="0" y="240" width="{W}" height="196" fill="{WATER}"/>'
    s += f'<rect x="0" y="236" width="{W}" height="10" fill="#e9e2c8"/><rect x="0" y="432" width="{W}" height="10" fill="#e9e2c8"/>'
    for y in (268, 310, 352, 394):
        for x0 in (24, 118, 212, 920, 1014, 1108):
            s += f'<path d="M{x0},{y} q15,-10 30,0 q15,10 30,0" fill="none" stroke="#dbe8ee" stroke-width="3"/>'
    s += f'<rect x="0" y="442" width="{W}" height="310" fill="{BANK}"/>'
    s += rett(318, 224, 552, 230, WOOD, INK, 4, 4)
    for y in range(244, 452, 20):
        s += linea(322, y, 866, y, "#8a6638", 2)
    s += rett(866, 218, 16, 242, INK, INK, 1, 3)
    s += rett(306, 218, 16, 66, INK, INK, 1, 3) + rett(306, 390, 16, 70, INK, INK, 1, 3)
    s += linea(314, 284, 292, 312, INK, 8) + linea(314, 390, 296, 368, INK, 8)
    s += linea(324, 320, 342, 328, INK, 4) + linea(316, 346, 298, 352, INK, 4)
    for y in (224, 330, 446):
        s += rett(860, y - 8, 28, 18, "#5a4226", INK, 2, 3)
    for x, y, d in ((24, 446, 84), (1080, 446, 84), (20, 112, 100), (210, 116, 92)):
        s += ic("willow-tree", x, y, d, TREE)
    s += ic("house", 40, 616, 84, "#8a6f4a") + t(84, 720, "posto di guardia", 15, INK)
    s += rett(1078, 640, 84, 30, "#8a6f4a", INK, 2, 3) + linea(1054, 628, 1078, 650, "#8a6f4a", 6)
    for cx in (1096, 1146):
        s += cerchio(cx, 678, 18, "none", "#5a4226", 4)
        for k in range(3):
            a = k * math.pi / 3
            s += linea(cx - 17 * math.cos(a), 678 - 17 * math.sin(a), cx + 17 * math.cos(a), 678 + 17 * math.sin(a), "#5a4226", 2)
    s += t(1120, 720, "carro", 15, INK)
    return s


def sfondo_scala():
    """La scala scavata nella roccia: piazzale in alto, pareti di roccia ai due lati, gradini che salgono
    (pedata chiara, alzata in ombra), la fila dei briganti su terra sotto la scala."""
    ROCCIA_D, ROCCIA_S, ALZATA = "#7a6849", "#9a8762", "#c2b28c"
    s = f'<rect x="0" y="96" width="{W}" height="284" fill="{ROAD}"/>'
    # pareti: roccia scura con bordo frastagliato verso la scala
    s += f'<rect x="0" y="380" width="500" height="256" fill="{ROCCIA_D}"/>'
    s += f'<rect x="760" y="380" width="428" height="256" fill="{ROCCIA_D}"/>'
    for x0, x1 in ((0, 500), (760, W)):
        s += f'<rect x="{x0}" y="380" width="{x1 - x0}" height="12" fill="{ROCCIA_S}"/>'
    rnd = random.Random(21)
    for _ in range(300):
        px = rnd.choice((rnd.uniform(14, 486), rnd.uniform(774, W - 14)))
        py = rnd.uniform(392, 630)
        dx = 10 * rnd.uniform(0.6, 1.0) * rnd.choice((-1, 1))
        s += linea(px, py, px + dx, py + rnd.uniform(-3, 3), "#4e4330", 1.6)
    for y in (430, 500, 570):
        s += linea(0, y, 500, y + 4, "#5b4c36", 2) + linea(760, y, W, y - 3, "#5b4c36", 2)
    # la scala: incavo nella roccia, poi i gradini (pedata chiara, alzata in ombra, ombra sotto la pedata)
    s += rett(500, 380, 260, 256, "#5b4c36", INK, 0, 0)
    for k, y in enumerate((398, 454, 510, 566)):
        s += rett(500, y + 14, 260, 42, ALZATA, INK, 0, 0)        # alzata: il salto del gradino
        s += rett(500, y, 260, 14, PEDATA, INK, 0, 0)              # pedata: la parte calpestabile
        s += rett(500, y + 14, 260, 5, "#4a3d2a", "none", 0, 0)    # ombra sotto la pedata
        s += linea(500, y, 760, y, INK, 3)
    s += linea(500, 398, 500, 636, INK, 6) + linea(760, 398, 760, 636, INK, 6)
    s += linea(500, 636, 760, 636, INK, 6)
    # terra sotto la scala: la fila dei briganti sta qui
    s += f'<rect x="0" y="636" width="{W}" height="118" fill="{BANK}"/>'
    s += linea(0, 636, W, 636, INK, 3)
    return s


def sfondo_guado():
    """Il carro al guado: riva asciutta in alto e in basso, acqua in mezzo, un sentiero di pietre
    nel guado con le sue sponde, la corrente segnata a tratti."""
    s = f'<rect x="0" y="96" width="{W}" height="100" fill="{ROAD}"/>'
    s += f'<rect x="0" y="196" width="{W}" height="494" fill="{GUADO}"/>'
    s += f'<rect x="0" y="690" width="{W}" height="64" fill="{BANK}"/>'
    rnd = random.Random(33)
    for _ in range(170):
        px, py = rnd.uniform(20, W - 20), rnd.uniform(200, 686)
        if 500 < px < 690:
            continue
        s += cerchio(px, py, rnd.uniform(2, 5), CIOTTOLO, CIOTTOLO, 1)
    for y in (240, 300, 360, 420, 480, 540, 600, 660):
        for x0 in (24, 130, 960, 1066):
            s += f'<path d="M{x0},{y} q15,-10 30,0 q15,10 30,0" fill="none" stroke="#ffffff" stroke-width="2" opacity="0.7"/>'
    # corrente: tratti bianchi che scendono lungo il guado, fuori dal sentiero
    for y in (230, 330, 430, 530, 630):
        for x in (470, 700):
            s += linea(x, y, x + 22, y + 9, "#ffffff", 2)
    # il sentiero nell'acqua: fondo di ghiaia fra due sponde
    s += rett(516, 196, 156, 494, "#d8cdb2", "none", 0, 0)
    s += linea(516, 196, 516, 690, INK, 3) + linea(672, 196, 672, 690, INK, 3)
    s += linea(522, 196, 522, 690, "#8a7a5c", 1.5) + linea(666, 196, 666, 690, "#8a7a5c", 1.5)
    # pietre del guado: a zigzag, una ogni 44 unità
    for i, y in enumerate(range(230, 686, 44)):
        x = 548 if i % 2 == 0 else 646
        s += cerchio(x, y, 6, "#9c9078", "#9c9078", 1)
    s += linea(0, 196, W, 196, INK, 3) + linea(0, 690, W, 690, INK, 3)
    return s


def _ruota(cx, cy, r, col="#6b4a2a"):
    """La ruota del mulino: cerchio, raggi e pale."""
    import math
    s = cerchio(cx, cy, r, "none", col, 7) + cerchio(cx, cy, 7, col, col, 0)
    for k in range(8):
        a = math.pi * k / 4
        s += linea(cx, cy, cx + r * math.cos(a), cy + r * math.sin(a), col, 4)
        s += linea(cx + (r - 2) * math.cos(a), cy + (r - 2) * math.sin(a),
                   cx + (r + 11) * math.cos(a), cy + (r + 11) * math.sin(a), col, 9)
    return s


def _ruota_carro(cx, cy, r):
    """La ruota del carro: cerchione, mozzo e raggi, senza pale."""
    import math
    s = cerchio(cx, cy, r, "#f7f0dc", INK, 4)
    for k in range(3):
        a = math.pi * k / 3
        s += linea(cx - r * math.cos(a), cy - r * math.sin(a), cx + r * math.cos(a), cy + r * math.sin(a), INK, 2)
    return s + cerchio(cx, cy, 3, INK, INK, 0)


def _sacco(x, y, k=1.0, col="#e6d5a8"):
    return (f'<path d="M{x - 6 * k},{y - 16 * k} L{x + 6 * k},{y - 16 * k} L{x + 3 * k},{y - 9 * k} '
            f'C{x + 20 * k},{y - 4 * k} {x + 22 * k},{y + 18 * k} {x},{y + 18 * k} '
            f'C{x - 22 * k},{y + 18 * k} {x - 20 * k},{y - 4 * k} {x - 3 * k},{y - 9 * k} Z" '
            f'fill="{col}" stroke="{INK}" stroke-width="2"/>')


def sfondo_mulino():
    """Battaglia media: a sinistra il mulino (tetto, ruota, canale, pietra), a destra il granaio
    (tetto, sacchi, assi di legno), in mezzo l'aia."""
    ICE = "#d6ecf7"
    s = f'<rect x="0" y="96" width="{W}" height="658" fill="{BANK}"/>'
    # il canale che muove la ruota
    s += f'<rect x="0" y="96" width="30" height="658" fill="{ICE}"/>' + linea(30, 96, 30, 754, INK, 2)
    for y in range(190, 750, 40):
        s += linea(4, y, 26, y + 8, "#8fbcd4", 2)
    # pavimenti e muri: mulino in pietra, granaio in assi
    s += rett(36, 178, 466, 572, "#cfc9bd", INK, 6, 4)
    for r, y in enumerate(range(230, 740, 52)):
        s += linea(40, y, 498, y, "#b3ab9b", 1.5)
        for x in range(80 + 45 * (r % 2), 470, 90):
            s += linea(x, y - 52, x, y, "#b3ab9b", 1.5)
    s += rett(692, 178, 466, 572, "#d9bd8b", INK, 6, 4)
    for x in range(734, 1150, 38):
        s += linea(x, 182, x, 746, "#b8965f", 1.5)
    # tetti
    s += f'<polygon points="96,180 250,104 404,180" fill="#7d6b5d" stroke="{INK}" stroke-width="4"/>'
    s += f'<polygon points="772,180 924,104 1076,180" fill="#9c4f33" stroke="{INK}" stroke-width="4"/>'
    for y in (132, 156):
        d = (y - 104) * 2
        s += linea(250 - d + 6, y, 250 + d - 6, y, "#5e4e42", 2) + linea(924 - d + 6, y, 924 + d - 6, y, "#6e3420", 2)
    # la ruota accanto al mulino, i sacchi accanto al granaio
    s += _ruota(66, 140, 32)
    s += _sacco(1104, 158) + _sacco(1142, 158) + _sacco(1123, 126)
    return s


def sfondo_duello():
    """Il duello: griglia 18 x 10, canale ghiacciato in colonna 9, pedana in colonna 8, carico in colonne 3-4,
    carro in colonna 15, palo e fune in colonna 1. Le cellette vuote restano bianche; le caselle prese sono piene."""
    ICE, CARICO, PEDATA_D = "#e4f1f9", "#d9d4c8", "#e9dcc0"
    x0, yb, q = DU_X0, DU_YB, DU_Q
    s = ""
    s += rett(x0 + 8 * q, yb - 10 * q, q, 10 * q, ICE, INK, 0, 0)
    s += rett(x0 + 7 * q, yb - 6 * q, q, 3 * q, PEDATA_D, INK, 0, 0)
    s += rett(x0 + 2 * q, yb - 7 * q, 2 * q, 4 * q, CARICO, INK, 0, 0)
    s += rett(x0 + 14 * q, yb - 5 * q, q, 2 * q, "#8a6f4a", INK, 0, 0)
    # l'aia battuta sotto la griglia: il tondo di pietra dove si batte il grano
    cx, cy = x0 + 9 * q, yb - 5 * q
    s += cerchio(cx, cy, 5 * q - 4, "none", "#c7a86f", 14)
    s += cerchio(cx, cy, 4 * q, "none", "#d8bd8a", 4)
    s += t(cx, yb - 1.2 * q, "aia", 15, "#8a6d3b")
    # a sinistra il mulino, a destra la strada
    s += rett(6, yb - 6.2 * q, 60, 3.4 * q, "#cfc9bd", INK, 3, 2)
    s += f'<polygon points="1,{yb - 6.2 * q} 36,{yb - 7 * q} 71,{yb - 6.2 * q}" fill="#7d6b5d" stroke="{INK}" stroke-width="3"/>'
    s += rett(24, yb - 3.6 * q, 24, 0.8 * q, "#6b4a2a", INK, 2, 6)
    s += _ruota(36, yb - 4.9 * q, 20) + t(36, yb - 2.4 * q, "mulino", 13, INK)
    xs = x0 + 18 * q + 4
    s += f'<rect x="{xs}" y="{yb - 10 * q}" width="{W - xs}" height="{10 * q}" fill="{ROAD}"/>'
    s += linea(xs + 8, yb - 10 * q, xs + 8, yb, "#a58f66", 3) + linea(W - 10, yb - 10 * q, W - 10, yb, "#a58f66", 3)
    s += (f'<text x="{(xs + W) / 2}" y="{yb - 5 * q}" font-family="DejaVu Sans, sans-serif" font-size="14" font-weight="bold" '
          f'fill="{INK}" text-anchor="middle" transform="rotate(-90 {(xs + W) / 2} {yb - 5 * q})">strada</text>')
    for i in range(19):
        s += linea(x0 + i * q, yb - 10 * q, x0 + i * q, yb, INK, 1)
    for j in range(11):
        s += linea(x0, yb - j * q, x0 + 18 * q, yb - j * q, INK, 1)
    # ghiaccio: il testo sta nella sua colonna, ruotato
    s += (f'<text x="{x0 + 8.5 * q}" y="{yb - 5 * q}" font-family="DejaVu Sans, sans-serif" font-size="13" '
          f'font-weight="bold" fill="{INK}" text-anchor="middle" transform="rotate(-90 {x0 + 8.5 * q} {yb - 5 * q})">'
          'ghiaccio: conta due, non si carica attraverso</text>')
    # pedana: tavolato
    for k in range(1, 3):
        s += linea(x0 + 7 * q, yb - (3 + k) * q, x0 + 8 * q, yb - (3 + k) * q, "#8a6638", 2)
    s += rett(x0 + 7 * q, yb - 6 * q, q, 3 * q, "none", INK, 3, 0)
    # carico: sacchi visti dall'alto, rete a maglia
    for k in range(1, 4):
        s += linea(x0 + 2 * q + k * q / 2, yb - 7 * q, x0 + 2 * q + k * q / 2, yb - 3 * q, INK, 0.5)
    for k in range(1, 4):
        s += linea(x0 + 2 * q, yb - (3 + k) * q, x0 + 4 * q, yb - (3 + k) * q, INK, 0.5)
    for (col, riga) in [(c, r) for c in (3, 4) for r in (4, 5, 6, 7)]:
        xx, yy = cella_x(col), cella_y(riga)
        s += _sacco(xx, yy, 1.15)
    s += rett(x0 + 2 * q, yb - 7 * q, 2 * q, 4 * q, "none", INK, 3, 0)
    # carro: non ci si passa
    # il carro visto di fianco: cassone, sacchi, due ruote e la stanga
    cxa, cya = x0 + 14 * q, yb - 5 * q
    s += linea(cxa + 2, cya + q, cxa - q * 0.7, cya + q * 1.5, "#6b4a2a", 6)
    for k in (0.5, 1.5):
        s += _sacco(cxa + q / 2, cya + q * k, 0.9)
    s += _ruota_carro(cxa, cya + q, 17) + _ruota_carro(cxa + q, cya + q, 17)
    s += t(cella_x(15), cella_y(3) + 4, "carro", 13, INK)
    # palo e fune: il palo in colonna 1 riga 6, la fune al gancio del carico
    px, py = cella_x(1), cella_y(6)
    s += linea(px + 3, py - 3, x0 + 2 * q, yb - 7 * q, INK, 4)
    s += cerchio(px, py, 10, "#f7f0dc", INK, 3) + cerchio(px, py, 2.5, INK, INK, 0)
    s += t(px, py - 34, "palo", 11, INK) + t(px, py + 38, "e fune", 11, INK)
    # note nelle caselle libere
    s += nota(x0 + 4 * q + 4, yb - 2 * q + 4, 4 * q - 8, 52,
              [(22, "pedana: salirci conta due,", 13), (42, "+2 contro chi sta sotto", 13)])
    s += linea(x0 + 3 * q, yb - 7.7 * q, x0 + 3 * q, yb - 7 * q, INK, 3)
    s += nota(x0 + 3 * q - 110, yb - 8.6 * q, 220, 52, [(21, "sotto il carico: 24 danni,", 13), (42, "a terra; poi +4 a chi colpisce", 12)])
    # numeri di colonna e di riga
    for col in range(1, 19):
        s += t(cella_x(col), yb + 14, str(col), 11, INK, "middle", False)
    for riga in range(1, 11):
        s += t(x0 - 12, cella_y(riga) + 4, str(riga), 11, INK, "middle", False)
    s += t(x0, 736, "In diagonale un quadretto vale uno.", 13, INK, "start", False)
    return s


SFONDI = {"ponte": sfondo_ponte, "scala": sfondo_scala, "guado": sfondo_guado,
          "mulino": sfondo_mulino, "duello": sfondo_duello}


# ---------- pagina, uscite ----------

def pagina(corpo):
    """Il foglio A4 orizzontale: viewBox 1188x840, come la v11."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="842pt" height="595pt" viewBox="0 0 {W} {H}">'
            f'<rect width="{W}" height="{H}" fill="{PAPER}"/>{corpo}</svg>')


def esporta(svg, base, dpi=150):
    """Scrive base.png (colore), base-grigio.png e base.pdf (A4 orizzontale). Svg resta in memoria."""
    os.makedirs(os.path.dirname(base), exist_ok=True)
    tmp = base + ".svg"
    open(tmp, "w", encoding="utf-8").write(svg)
    doc = pymupdf.open(tmp)
    open(base + ".pdf", "wb").write(doc.convert_to_pdf())
    doc[0].get_pixmap(dpi=dpi).save(base + ".png")
    Image.open(base + ".png").convert("L").save(base + "-grigio.png")
    doc.close()
    os.remove(tmp)
    return base
