#!/usr/bin/env python3
"""Mappa di prova 2 della scaramuccia al ponte (ARC08-05 / ARC08-06), stile «simboli», rev. 2.

Scrive solo nella cartella di questo file. Non tocca il repo.

Standard preso dal renderer del repo (scripts/render_map_svg.py, direttiva «@stile simboli»,
ADR-0201) e dal foglio dei segnalini (simboli-mappe/scaramuccia/segnalini.pdf, in sola lettura):
terreni con trama propria; sulla mappa reparti, briganti ed eroi sono caselle VUOTE (contorno
tratteggiato, tinta leggera, nome piccolo); i segnalini pieni stanno solo in legenda; le figure
restano dentro la loro forma. Font dei volumi (EB Garamond, Cinzel) da scripts/fonts/ in sola
lettura.

Regole e numeri: ARC08-05 e ARC08-06. Nessuna regola nuova. Campo in mm, A4 orizzontale
297 x 210. Cornice a 9 mm (margine di stampa >= 8 mm). Quadrati e cerchi 30 mm, esagoni 20 mm
(vertice a vertice), testo >= 9 pt, legenda con figure da 9 mm e testo da 10 pt.

Uso: python3 genera-ponte.py  ->  uscita/mappa-ponte-A4.pdf / .png (200 dpi)
"""
import math
import os
import random

from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import fitz  # PyMuPDF, solo per il PNG

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', 'scripts', 'fonts'))
USCITA = os.environ.get('RS_MAPPE_USCITA', os.path.join(HERE, 'uscita'))
os.makedirs(USCITA, exist_ok=True)
pdfmetrics.registerFont(TTFont('EBG', os.path.join(FONTS, 'EBGaramond[wght].ttf')))
pdfmetrics.registerFont(TTFont('CIN', os.path.join(FONTS, 'Cinzel[wght].ttf')))

W_MM, H_MM = 297.0, 210.0
OUT_PDF = os.path.join(USCITA, 'mappa-ponte-A4.pdf')
OUT_PNG = os.path.join(USCITA, 'mappa-ponte-A4.png')
DPI = 200

INK = (0.12, 0.10, 0.08)
PAPER = (0.985, 0.975, 0.945)
WHITE = (1, 1, 1)
# terreni: (base, inchiostro della trama). La trama dice il terreno anche in bianco e nero.
TERRENI = {
    'acqua': ((0.56, 0.72, 0.84), (0.16, 0.34, 0.50)),
    'strada': ((0.91, 0.87, 0.76), (0.42, 0.33, 0.18)),
    'erba': ((0.66, 0.79, 0.48), (0.28, 0.40, 0.17)),
    'assi': ((0.76, 0.56, 0.34), (0.33, 0.21, 0.10)),
    'tegole': ((0.56, 0.29, 0.19), (0.17, 0.09, 0.05)),
    'canne': ((0.58, 0.68, 0.38), (0.22, 0.32, 0.12)),
    'telo': ((0.93, 0.90, 0.81), (0.45, 0.40, 0.29)),
    'riva': ((0.875, 0.905, 0.775), (0.62, 0.70, 0.47)),
    'terra': ((0.925, 0.885, 0.790), (0.72, 0.63, 0.46)),
}
# segnalini pieni (solo legenda) e caselle vuote (mappa): tinta leggera
NANI, BRIGANTI, EROI = (0.80, 0.86, 0.93), (0.96, 0.84, 0.78), (0.97, 0.90, 0.64)
T_NANI, T_BRIGANTI, T_EROI = (0.93, 0.96, 0.99), (0.995, 0.955, 0.93), (0.995, 0.985, 0.92)

_S = [1.0]  # scala del segnalino in disegno: gli spessori restano in pt reali


def L(v):
    return v * mm


def larg(s, font, pt):
    return pdfmetrics.stringWidth(s, font, pt) * 25.4 / 72


def scritta(c, x, y, s, font='EBG', pt=10, anchor='l', fondo=None):
    """Testo in mm (y = linea di base). `fondo`: rettangolo pulito dietro la scritta."""
    w = larg(s, font, pt)
    x0 = x - (w / 2 if anchor == 'm' else w if anchor == 'r' else 0)
    if fondo is not None:
        c.saveState()
        c.setFillColorRGB(*fondo)
        c.rect(L(x0 - 0.9), L(y - 1.0), L(w + 1.8), L(pt * 0.36 / 2.54 + 1.9), stroke=0, fill=1)
        c.restoreState()
    c.saveState()
    c.setFillColorRGB(*INK)
    c.setFont(font, pt)
    c.drawString(L(x0), L(y), s)
    c.restoreState()
    return w


def sigla(c, x, y, s, pt=9, anchor='m', fondo=None):
    return scritta(c, x, y, s, 'CIN', pt, anchor, fondo)


def rettangolo(c, x, y, w, h, fill=None, lw=0.8, tratteggio=None):
    c.saveState()
    if fill is not None:
        c.setFillColorRGB(*fill)
    c.setStrokeColorRGB(*INK)
    c.setLineWidth(lw)
    if tratteggio:
        c.setDash(tratteggio)
    c.rect(L(x), L(y), L(w), L(h), stroke=1, fill=1 if fill is not None else 0)
    c.restoreState()


def linea(c, pts, lw=0.8, tratteggio=None, colore=INK, chiudi=False, fill=None):
    c.saveState()
    c.setStrokeColorRGB(*colore)
    c.setLineWidth(lw / _S[0])
    if tratteggio:
        c.setDash(tratteggio)
    p = c.beginPath()
    p.moveTo(L(pts[0][0]), L(pts[0][1]))
    for q in pts[1:]:
        p.lineTo(L(q[0]), L(q[1]))
    if chiudi:
        p.close()
    if fill is not None:
        c.setFillColorRGB(*fill)
    c.drawPath(p, stroke=1, fill=1 if fill is not None else 0)
    c.restoreState()


def trama(c, tipo, x, y, w, h, seme=1):
    """Un terreno con la sua trama, ritagliato sul rettangolo (mm)."""
    base, ink = TERRENI[tipo]
    rnd = random.Random(seme * 1000 + int(x * 7) + int(y * 13))
    c.saveState()
    p = c.beginPath()
    p.rect(L(x), L(y), L(w), L(h))
    c.clipPath(p, stroke=0, fill=0)
    c.setFillColorRGB(*base)
    c.rect(L(x), L(y), L(w), L(h), stroke=0, fill=1)
    c.setStrokeColorRGB(*ink)
    c.setFillColorRGB(*ink)
    if tipo == 'acqua':
        k, yy = 0, y + 2.2
        while yy < y + h + 2:
            q = c.beginPath()
            xx = x - 2
            primo = True
            while xx <= x + w + 2:
                py = yy + 0.55 * math.sin(2 * math.pi * (xx - x) / 8.5 + k)
                if primo:
                    q.moveTo(L(xx), L(py))
                else:
                    q.lineTo(L(xx), L(py))
                primo = False
                xx += 0.5
            c.setLineWidth(0.45)
            c.drawPath(q, stroke=1, fill=0)
            yy += 4.2
            k += 1.3
    elif tipo == 'riva':
        gx = x + 3.0
        while gx < x + w:
            gy = y + 3.0
            while gy < y + h:
                jx, jy = gx + rnd.uniform(-1.5, 1.5), gy + rnd.uniform(-1.5, 1.5)
                c.setLineWidth(0.4)
                for ang in (-0.5, 0.0, 0.5):
                    q = c.beginPath()
                    q.moveTo(L(jx), L(jy))
                    q.lineTo(L(jx + 1.0 * math.sin(ang)), L(jy + 1.4))
                    c.drawPath(q, stroke=1, fill=0)
                gy += 8.0
            gx += 8.0
    elif tipo == 'terra':
        for _ in range(int(w * h / 22.0)):
            c.circle(L(x + rnd.random() * w), L(y + rnd.random() * h), L(0.3), stroke=0, fill=1)
    elif tipo == 'strada':
        for _ in range(int(w * h / 5.0)):
            c.circle(L(x + rnd.random() * w), L(y + rnd.random() * h), L(0.28), stroke=0, fill=1)
    elif tipo == 'erba':
        gx = x + 1.5
        while gx < x + w:
            gy = y + 1.5
            while gy < y + h:
                jx, jy = gx + rnd.uniform(-0.8, 0.8), gy + rnd.uniform(-0.8, 0.8)
                c.setLineWidth(0.5)
                for ang in (-0.5, 0.0, 0.5):
                    q = c.beginPath()
                    q.moveTo(L(jx), L(jy))
                    q.lineTo(L(jx + 1.1 * math.sin(ang)), L(jy + 1.6))
                    c.drawPath(q, stroke=1, fill=0)
                gy += 5.0
            gx += 5.0
    elif tipo == 'assi':
        yy = y + 5.4
        while yy < y + h - 1:
            c.setLineWidth(0.7)
            q = c.beginPath()
            q.moveTo(L(x), L(yy))
            q.lineTo(L(x + w), L(yy))
            c.drawPath(q, stroke=1, fill=0)
            for xx in (x + 3.0, x + w - 3.0):
                c.circle(L(xx), L(yy - 2.7), L(0.5), stroke=0, fill=1)
            yy += 5.4
    elif tipo == 'tegole':
        yy, riga = y, 0
        while yy < y + h:
            xx = x - 2 + (0 if riga % 2 == 0 else 2.0)
            while xx < x + w:
                q = c.beginPath()
                q.moveTo(L(xx), L(yy + 3.8))
                q.arc(L(xx), L(yy - 0.2), L(xx + 4.0), L(yy + 3.8), 0, -180)
                c.setLineWidth(0.5)
                c.drawPath(q, stroke=1, fill=0)
                xx += 4.0
            yy += 3.0
            riga += 1
    elif tipo == 'canne':
        xx = x + 0.8
        while xx < x + w:
            top = y + h - rnd.uniform(0, 1.2)
            c.setLineWidth(0.55)
            q = c.beginPath()
            q.moveTo(L(xx), L(y + 0.4))
            q.lineTo(L(xx + rnd.uniform(-0.3, 0.3)), L(top))
            c.drawPath(q, stroke=1, fill=0)
            xx += 1.7
    elif tipo == 'telo':
        xx = x - h
        while xx < x + w:
            c.setLineWidth(0.3)
            q = c.beginPath()
            q.moveTo(L(xx), L(y))
            q.lineTo(L(xx + h), L(y + h))
            c.drawPath(q, stroke=1, fill=0)
            xx += 5.0
    c.restoreState()


# ---------------------------------------------------------------- figure (dentro la loro forma)
def figura(c, tipo):
    """Figura in mm locali, centrata in 0,0, entro circa ±6 mm (dentro il quadrato, il cerchio
    e l'esagono da 20 mm)."""
    if tipo == 'scudo':                                    # Veterani
        linea(c, [(-4.5, 4.5), (4.5, 4.5), (4.5, 0), (0, -5.5), (-4.5, 0)], lw=1.2, chiudi=True, fill=WHITE)
        linea(c, [(0, 4.5), (0, -5.0)], lw=0.8)
        linea(c, [(-4.0, 1.2), (4.0, 1.2)], lw=0.8)
    elif tipo == 'balestra':                               # Balestrieri
        linea(c, [(0, -6), (0, 2)], lw=1.6)
        linea(c, [(-6, 4.5), (0, 0.5), (6, 4.5)], lw=1.4)
    elif tipo == 'coltello':                               # Tagliaborse
        linea(c, [(-2.2, -1), (2.2, -1), (0, 7.5)], lw=1.0, chiudi=True, fill=WHITE)
        linea(c, [(-3.8, -1), (3.8, -1)], lw=1.8)
        linea(c, [(0, -1), (0, -6.5)], lw=2.0)
    elif tipo == 'mazza':                                  # Mazzieri: manico e testa chiodata
        linea(c, [(0, -6.5), (0, 2.5)], lw=2.0)
        c.saveState()
        c.setStrokeColorRGB(*INK)
        c.setFillColorRGB(*WHITE)
        c.setLineWidth(1.0 / _S[0])
        c.circle(L(0), L(4.8), L(2.9), stroke=1, fill=1)
        c.restoreState()
        linea(c, [(-2.9, 4.8), (2.9, 4.8)], lw=0.8)
        linea(c, [(0, 7.7), (0, 1.9)], lw=0.8)
    elif tipo == 'stendardo':                              # Yrsa
        linea(c, [(-3.5, -6.0), (-3.5, 6.0)], lw=1.8)
        linea(c, [(-3.5, 6.0), (3.8, 6.0), (2.2, 3.0), (3.8, 0.0), (-3.5, 0.0)], lw=1.2, chiudi=True, fill=WHITE)
    elif tipo == 'simbolo':                                # Harbek
        c.saveState()
        c.setStrokeColorRGB(*INK)
        c.setFillColorRGB(*WHITE)
        c.setLineWidth(1.4 / _S[0])
        c.circle(L(0), L(0), L(4.6), stroke=1, fill=1)
        c.restoreState()
        linea(c, [(0, -3.4), (0, 3.4)], lw=1.6)
        linea(c, [(-3.4, 0), (3.4, 0)], lw=1.6)
    elif tipo == 'arco':                                   # Dara
        linea(c, [(2.5, 6.0), (-3.5, 0), (2.5, -6.0)], lw=1.5)
        linea(c, [(2.5, 6.0), (2.5, -6.0)], lw=0.5)
        linea(c, [(-5.5, 0), (4.0, 0)], lw=0.9)
        linea(c, [(4.0, 0), (2.2, 1.1), (2.2, -1.1)], lw=0.6, chiudi=True, fill=INK)
    elif tipo == 'liuto':                                  # Nala: liuto, corpo tondo e manico
        c.saveState()
        c.setStrokeColorRGB(*INK)
        c.setFillColorRGB(*WHITE)
        c.setLineWidth(1.3 / _S[0])
        c.circle(L(-1.6), L(-1.6), L(3.6), stroke=1, fill=1)
        c.restoreState()
        linea(c, [(0.7, 0.7), (5.4, 5.4)], lw=2.0)
        c.saveState()
        c.setStrokeColorRGB(*INK)
        c.setFillColorRGB(*INK)
        c.circle(L(-1.6), L(-1.6), L(0.8), stroke=0, fill=1)
        c.restoreState()


def figura_in(c, tipo, x, y, k):
    """La figura centrata in (x, y) del segnalino, scala k (dentro la forma)."""
    c.saveState()
    c.translate(L(x), L(y))
    c.scale(k, k)
    figura(c, tipo)
    c.restoreState()


# ---------------------------------------------------------------- segnalini pieni (solo legenda)
def segnalino(c, forma, figurino, cx, cy, s):
    """Segnalino pieno, usato SOLO in legenda. nano = quadrato 30 mm, brigante = cerchio 30 mm,
    eroe = tondo da 20 mm di diametro; `s` porta la misura a 9 mm."""
    c.saveState()
    c.translate(L(cx), L(cy))
    c.scale(s, s)
    _S[0] = s
    if forma == 'nano':
        c.setFillColorRGB(*NANI)
        c.setStrokeColorRGB(*INK)
        c.setLineWidth(2.0 / s)
        c.rect(L(-15), L(-15), L(30), L(30), stroke=1, fill=1)
        c.setLineWidth(0.5 / s)
        c.rect(L(-13.4), L(-13.4), L(26.8), L(26.8), stroke=1, fill=0)
        k = 0.50
    elif forma == 'brigante':
        c.setFillColorRGB(*BRIGANTI)
        c.setStrokeColorRGB(*INK)
        c.setLineWidth(1.7 / s)
        c.setDash([3.2 / s, 2.0 / s])
        c.circle(0, 0, L(15), stroke=1, fill=1)
        c.setDash([])
        k = 0.50
    else:
        c.setFillColorRGB(*EROI)
        c.setStrokeColorRGB(*INK)
        c.setLineWidth(1.0 / s)
        c.circle(0, 0, L(10), stroke=1, fill=1)
        k = 0.42
    c.restoreState()
    _S[0] = 1.0
    # la figura sta dentro la forma: k è in mm reali (la forma della legenda è già a 9 mm)
    figura_in(c, figurino, cx, cy, k)


# ---------------------------------------------------------------- caselle vuote (la mappa)
def casella(c, forma, cx, cy, nome):
    """Casella VUOTA: contorno tratteggiato, tinta leggera, nome piccolo (9 pt). Niente segnalino."""
    c.saveState()
    c.setStrokeColorRGB(*INK)
    c.setLineWidth(0.9)
    if forma == 'nano':
        c.setFillColorRGB(*T_NANI)
        c.setDash([2.2, 1.6])
        c.rect(L(cx - 15), L(cy - 15), L(30), L(30), stroke=1, fill=1)
        c.setDash([])
        c.restoreState()
        sigla(c, cx, cy - 11.0, nome, 9, 'm')
    elif forma == 'brigante':
        c.setFillColorRGB(*T_BRIGANTI)
        c.setDash([3.2, 2.0])
        c.circle(L(cx), L(cy), L(15), stroke=1, fill=1)
        c.setDash([])
        c.restoreState()
        sigla(c, cx, cy - 8.4, nome, 9, 'm')
    else:
        pts = [(cx + 10 * math.cos(math.radians(30 + 60 * j)), cy + 10 * math.sin(math.radians(30 + 60 * j))) for j in range(6)]
        c.setFillColorRGB(*T_EROI)
        c.setDash([2.2, 1.6])
        p = c.beginPath()
        p.moveTo(L(pts[0][0]), L(pts[0][1]))
        for a, b in pts[1:]:
            p.lineTo(L(a), L(b))
        p.close()
        c.drawPath(p, stroke=1, fill=1)
        c.restoreState()
        sigla(c, cx, cy - 3.8, nome, 9, 'm')


# ---------------------------------------------------------------- la mappa
def mappa(path):
    c = canvas.Canvas(path, pagesize=landscape(A4))
    c.setTitle('La scaramuccia al ponte del Salice - mappa di prova 2')
    c.setAuthor('RumblingStone - prova mappa-scaramuccia-nuova')
    c.saveState()
    c.setFillColorRGB(*PAPER)
    c.rect(0, 0, L(W_MM), L(H_MM), stroke=0, fill=1)
    c.restoreState()
    rettangolo(c, 9, 9, W_MM - 18, H_MM - 18, lw=1.2)           # cornice a 9 mm

    # --- intestazione
    sigla(c, 12, 192.0, 'La scaramuccia al ponte del Salice', pt=15, anchor='l')
    scritta(c, 12, 186.6, 'Campo astratto, non in scala', 'EBG', 10)

    # --- legenda in alto a destra: segnalini pieni, figure dentro la forma, 9 mm; testo 10 pt
    voci = [
        ('nano', 'scudo', 'Veterani'), ('nano', 'balestra', 'Balestrieri'),
        ('brigante', 'coltello', 'Tagliaborse'), ('brigante', 'mazza', 'Mazzieri'),
        ('eroe', 'stendardo', 'Yrsa'), ('eroe', 'simbolo', 'Harbek'),
        ('eroe', 'arco', 'Dara'), ('eroe', 'liuto', 'Nala'),
    ]
    for i, (forma, fig, nome) in enumerate(voci):
        riga, col = divmod(i, 4)
        x = 137 + col * 38.0
        y = 192.8 - riga * 11.6
        segnalino(c, forma, fig, x + 5.5, y, s=(0.53 if forma == 'eroe' else 0.36))
        scritta(c, x + 13.0, y - 1.5, nome, 'EBG', 11)

    c.translate(0, L(-6))

    # --- strada: banda 149.5..180.6, il cerchio dei Mazzieri ci sta tutto dentro
    trama(c, 'strada', 12, 149.5, W_MM - 24, 31.1, seme=2)
    rettangolo(c, 12, 149.5, W_MM - 24, 31.1, lw=0.9)
    linea(c, [(12, 165.5), (W_MM - 12, 165.5)], lw=0.5, tratteggio=[6, 4])
    sigla(c, 12.5, 151.8, 'STRADA', 10, anchor='l', fondo=TERRENI['strada'][0])
    sigla(c, 128, 176.6, 'riva lontana: i briganti', 9, anchor='l', fondo=TERRENI['strada'][0])
    casella(c, 'brigante', 62, 165.5, 'Mazzieri')
    rettangolo(c, 82, 162.2, 14, 6.5, fill=WHITE, lw=0.8)       # casella del numero
    scritta(c, 98.0, 163.6, 'briganti', 'EBG', 10, fondo=TERRENI['strada'][0])
    scritta(c, 98.0, 172.0, 'aspettano qui', 'EBG', 10, fondo=TERRENI['strada'][0])

    # --- riva con le canne (solo disegno; nessuna scritta sul tratteggio)
    trama(c, 'erba', 12, 141.5, 220, 8, seme=3)
    trama(c, 'canne', 232, 141.5, W_MM - 12 - 232, 8, seme=4)
    rettangolo(c, 232, 141.5, W_MM - 12 - 232, 8, lw=0.6)
    scritta(c, 229.0, 143.2, 'canneto', 'EBG', 10, anchor='r', fondo=PAPER)

    # --- riva vicina: erba e terra battuta, tenui
    trama(c, 'riva', 12, 47, W_MM - 24, 65, seme=11)
    trama(c, 'terra', 82, 47, 110, 65, seme=12)

    # --- fiume (corrente): onde tenui; sull'acqua solo la corrente
    trama(c, 'acqua', 12, 112, W_MM - 24, 29.5, seme=5)
    linea(c, [(12, 141.5), (W_MM - 12, 141.5)], lw=0.9)
    linea(c, [(12, 112), (W_MM - 12, 112)], lw=1.2)
    linea(c, [(14, 119.0), (58, 119.0)], lw=1.4)
    linea(c, [(58, 119.0), (53, 121.3), (53, 116.7)], lw=0.9, chiudi=True, fill=WHITE)
    sigla(c, 14, 123.4, 'CORRENTE: verso valle', 9, anchor='l', fondo=PAPER)

    # --- ponte: assi, parapetti, rottura a sinistra
    trama(c, 'assi', 88, 112, 94, 37.5, seme=6)
    rettangolo(c, 88, 112, 94, 37.5, lw=1.0)
    linea(c, [(182, 112), (182, 149.5)], lw=2.4)
    linea(c, [(88, 112), (88, 118)], lw=2.4)
    linea(c, [(88, 118), (85.2, 120), (89.0, 122), (88, 124)], lw=0.9)
    linea(c, [(88, 143), (88, 149.5)], lw=2.4)
    scritta(c, 83.0, 137.0, 'parapetto di sinistra', 'EBG', 10, anchor='r', fondo=PAPER)
    scritta(c, 83.0, 132.2, 'rotto', 'EBG', 10, anchor='r', fondo=PAPER)
    sigla(c, 186.0, 137.0, 'PONTE', 10, anchor='l', fondo=PAPER)
    scritta(c, 186.0, 132.2, 'largo quanto un carro', 'EBG', 10, anchor='l', fondo=PAPER)

    # --- caselle VUOTE dei briganti sul ponte; sotto il ponte, il numero a matita con la parola
    casella(c, 'brigante', 106, 131, 'Tagliaborse')
    casella(c, 'brigante', 164, 131, 'Tagliaborse')
    for x0b in (122.0, 136.0):                      # il numero sta accanto al suo cerchio
        rettangolo(c, x0b, 127.5, 12, 7.0, fill=WHITE, lw=0.8)
    scritta(c, 135.0, 138.0, 'briganti', 'EBG', 10, anchor='m', fondo=PAPER)

    # --- caselle VUOTE dei reparti di nani e degli eroi
    casella(c, 'nano', 106, 84, 'Veterani')
    casella(c, 'nano', 164, 84, 'Balestrieri')
    for x, nome, ruolo in ((94, 'Harbek', 'guida'), (118, 'Yrsa', 'gesto'),
                           (152, 'Dara', 'guida'), (176, 'Nala', 'gesto')):
        casella(c, 'eroe', x, 58.5, '')
        scritta(c, x, 45.5, ruolo, 'EBG', 10, anchor='m', fondo=PAPER)

    # --- posto di guardia
    rettangolo(c, 12, 52, 68, 48, fill=PAPER, lw=1.0)
    sigla(c, 46, 95.0, 'POSTO DI GUARDIA', 10, anchor='m', fondo=PAPER)

    # --- riva vicina e tettoia col carro
    scritta(c, 190.0, 104.5, 'riva vicina: la vostra', 'CIN', 9, fondo=PAPER)
    rettangolo(c, 196, 52, 89, 48, fill=PAPER, lw=1.0)
    trama(c, 'tegole', 196, 92, 89, 8, seme=7)
    rettangolo(c, 196, 92, 89, 8, lw=1.0)
    sigla(c, 240.5, 88.3, 'TETTOIA', 10, anchor='m', fondo=PAPER)   # sotto le tegole, su fondo pulito
    trama(c, 'telo', 206, 70, 60, 14, seme=9)
    rettangolo(c, 206, 70, 60, 14, lw=1.0)
    scritta(c, 236.0, 74.6, 'carro sotto il telo', 'EBG', 10, anchor='m', fondo=WHITE)
    c.saveState()
    c.setFillColorRGB(*TERRENI['assi'][1])
    c.setStrokeColorRGB(*INK)
    c.setLineWidth(1.0)
    c.circle(L(218), L(57), L(6), stroke=1, fill=0)
    c.restoreState()
    linea(c, [(215.2, 51.5), (218.2, 57.0), (216.0, 59.6), (220.6, 62.6)], lw=1.0)
    scritta(c, 228.5, 55.6, 'ruota spaccata', 'EBG', 10, fondo=PAPER)

    # --- sequenza del round, pista dei round, come si vince e si perde
    sigla(c, 12, 40.5, 'SEQUENZA DEL ROUND (ogni round, in quest\'ordine)', 10, anchor='l', fondo=PAPER)
    passi = ['1 · Il DM parla', '2 · Parlatene', '3 · Dite e scrivete', '4 · I gesti',
             '5 · Dadi rossi', '6 · Dadi bianchi', '7 · Scambio guida-gesto']
    for i, t in enumerate(passi):
        x = 12 + i * 39.3
        rettangolo(c, x, 31.0, 37.5, 6.6, fill=WHITE, lw=0.6)
        scritta(c, x + 2.0, 32.6, t, 'EBG', 10)
    sigla(c, 12, 26.0, 'PISTA DEI ROUND', 9, anchor='l', fondo=PAPER)
    for i in range(4):
        x = 12 + i * 25
        rettangolo(c, x, 17.8, 22, 5.6, fill=WHITE, lw=0.6, tratteggio=[2.2, 1.6])
        c.saveState()
        c.setStrokeColorRGB(*INK)
        c.setLineWidth(0.6)
        c.setDash([1.2, 1.0])
        c.circle(L(x + 3.4), L(20.6), L(1.9), stroke=1, fill=0)
        c.restoreState()
        scritta(c, x + 7.2, 19.0, 'round %d' % (i + 1), 'EBG', 10)

    x0 = 118.0

    def vince(y, lead, rest):
        w = sigla(c, x0, y, lead, 9, anchor='l')
        scritta(c, x0 + w + 1.2, y, rest, 'EBG', 10)

    vince(27.0, 'Vincete:', ' 18 briganti caduti. Appena cade il diciottesimo, il round si ferma lì.')
    vince(22.4, 'Perdete:', ' dopo il 4° round sono caduti meno di 18.')
    vince(17.8, 'Perdete anche:', ' se alla fine di un round non resta un soldato in nessun reparto.')

    c.showPage()
    c.save()


def png_da_pdf(pdf, png, dpi=DPI):
    doc = fitz.open(pdf)
    doc[0].get_pixmap(dpi=dpi).save(png)


if __name__ == '__main__':
    mappa(OUT_PDF)
    png_da_pdf(OUT_PDF, OUT_PNG)
    print('ok', OUT_PDF, OUT_PNG)
