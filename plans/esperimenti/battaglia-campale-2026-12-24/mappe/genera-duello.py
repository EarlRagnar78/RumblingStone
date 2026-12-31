#!/usr/bin/env python3
"""Mappa «Il duello» (battaglia media), A4 orizzontale 297 x 210, griglia 18 x 10 da 15 mm.

Caselle, numeri e etichette da sorgenti-mappe/RICHIESTA-MAPPA.md §2. Ogni elemento sta nella sua
casella: fune (1,6), eroi (2,5) e (2,6), carico (colonne 3-4, righe 4-7), canale (colonna 9),
pedana (colonna 8, righe 4-6), carro (colonna 15, righe 4-5), capitano (16,5).
Riusa le primitive del generatore di riferimento (sola lettura). Uso: python3 genera-duello.py
"""
import importlib.util
import math
import os

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape

REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'genera-ponte.py')
spec = importlib.util.spec_from_file_location('ref_scaramuccia', REF)
ref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ref)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PDF = os.path.join(ref.USCITA, 'mappa-duello-A4.pdf')
OUT_PNG = os.path.join(ref.USCITA, 'mappa-duello-A4.png')
L, INK, PAPER, WHITE = ref.L, ref.INK, ref.PAPER, ref.WHITE
X0, Y0, Q = 13.5, 40.0, 15.0   # angolo in basso a sinistra della griglia, lato del quadretto (mm)
CARICO = (0.86, 0.86, 0.86)


def cx(col):
    return X0 + (col - 0.5) * Q


def cy(riga):
    return Y0 + (riga - 0.5) * Q


def esagono(c, x, y, r, fill, tratt=True):
    pts = [(x + r * math.cos(math.radians(30 + 60 * j)), y + r * math.sin(math.radians(30 + 60 * j))) for j in range(6)]
    c.saveState()
    c.setStrokeColorRGB(*INK)
    c.setFillColorRGB(*fill)
    c.setLineWidth(0.9)
    if tratt:
        c.setDash([2.2, 1.6])
    p = c.beginPath()
    p.moveTo(L(pts[0][0]), L(pts[0][1]))
    for a, b in pts[1:]:
        p.lineTo(L(a), L(b))
    p.close()
    c.drawPath(p, stroke=1, fill=1)
    c.restoreState()


def ghiaccio(c):
    """Canale ghiacciato, colonna 9: lastra chiara con crepe, niente onde d'acqua."""
    import random
    rnd = random.Random(91)
    c.saveState()
    c.setFillColorRGB(0.90, 0.95, 0.99)
    c.rect(L(X0 + 8 * Q), L(Y0), L(Q), L(10 * Q), stroke=0, fill=1)
    c.setStrokeColorRGB(0.42, 0.56, 0.68)
    c.setLineCap(1)
    for _ in range(16):
        x = X0 + 8 * Q + rnd.uniform(1.5, Q - 1.5)
        y = Y0 + rnd.uniform(0.5, 10 * Q - 0.5)
        p = c.beginPath()
        p.moveTo(L(x), L(y))
        for _ in range(rnd.randint(3, 6)):
            x = min(max(x + rnd.uniform(-2.0, 2.0), X0 + 8 * Q + 0.6), X0 + 9 * Q - 0.6)
            y += rnd.uniform(3.0, 7.0)
            p.lineTo(L(x), L(min(y, Y0 + 10 * Q - 0.3)))
        c.setLineWidth(0.5)
        c.drawPath(p, stroke=1, fill=0)
    c.restoreState()
    ref.rettangolo(c, X0 + 8 * Q, Y0, Q, 10 * Q, lw=1.4)


def carico(c):
    """Carico appeso: colonne 3-4, righe 4-7. Caselle grigie tratteggiate (contabili),
    rete sopra, quattro sacchi visti dall'alto con la loro ombra."""
    import random
    x0, y0, w, h = X0 + 2 * Q, Y0 + 3 * Q, 2 * Q, 4 * Q
    for col in (3, 4):
        for riga in (4, 5, 6, 7):
            c.saveState()
            c.setFillColorRGB(*CARICO)
            c.setStrokeColorRGB(*INK)
            c.setLineWidth(0.9)
            c.setDash([2.0, 1.4])
            c.rect(L(X0 + (col - 1) * Q), L(Y0 + (riga - 1) * Q), L(Q), L(Q), stroke=1, fill=1)
            c.restoreState()
    # sacchi: ombra spostata in basso a destra, poi sacco con legaccio
    centri = [(cx(3), cy(5)), (cx(4), cy(5)), (cx(3), cy(6)), (cx(4), cy(6))]
    for (x, y) in centri:
        c.saveState()
        c.setFillColorRGB(0.45, 0.45, 0.45)
        c.circle(L(x + 1.4), L(y - 1.4), L(5.6), stroke=0, fill=1)
        c.restoreState()
    for (x, y) in centri:
        c.saveState()
        c.setStrokeColorRGB(*INK)
        c.setFillColorRGB(0.97, 0.94, 0.86)
        c.setLineWidth(1.0)
        c.circle(L(x), L(y), L(5.6), stroke=1, fill=1)
        c.setLineWidth(0.6)
        c.circle(L(x), L(y), L(1.4), stroke=1, fill=1)
        c.restoreState()
        ref.linea(c, [(x - 0.8, y + 1.2), (x - 2.2, y + 3.4)], lw=0.6)
        ref.linea(c, [(x + 0.8, y + 1.2), (x + 2.2, y + 3.4)], lw=0.6)
    # rete: maglia di linee sottili, ritagliata sul rettangolo del carico
    c.saveState()
    p = c.beginPath()
    p.rect(L(x0), L(y0), L(w), L(h))
    c.clipPath(p, stroke=0, fill=0)
    c.setStrokeColorRGB(*INK)
    c.setLineWidth(0.35)
    passo = 3.0
    k = -h
    while k < w + h:
        q = c.beginPath()
        q.moveTo(L(x0 + k), L(y0))
        q.lineTo(L(x0 + k + h), L(y0 + h))
        c.drawPath(q, stroke=1, fill=0)
        q = c.beginPath()
        q.moveTo(L(x0 + k), L(y0 + h))
        q.lineTo(L(x0 + k + h), L(y0))
        c.drawPath(q, stroke=1, fill=0)
        k += passo
    c.restoreState()
    c.saveState()
    c.setStrokeColorRGB(*INK)
    c.setLineWidth(1.2)
    c.setDash([])
    c.rect(L(x0), L(y0), L(w), L(h), stroke=1, fill=0)
    c.restoreState()


def fune_gancio(c, x, y):
    """Gancio dove la fune si lega al carico: piccolo cerchio pieno."""
    c.saveState()
    c.setStrokeColorRGB(*INK)
    c.setFillColorRGB(*WHITE)
    c.setLineWidth(1.0)
    c.circle(L(x), L(y), L(1.6), stroke=1, fill=1)
    c.restoreState()


def mappa(path):
    c = canvas.Canvas(path, pagesize=landscape(A4))
    c.setTitle('Il duello - mappa della battaglia media')
    c.setAuthor('RumblingStone - libro battaglia media')
    c.saveState()
    c.setFillColorRGB(*PAPER)
    c.rect(0, 0, L(297), L(210), stroke=0, fill=1)
    c.restoreState()

    ref.sigla(c, X0, 200, 'Il duello: l\u2019aia fra il mulino e la strada', 16, 'l')
    ref.scritta(c, X0, 194.2, 'Griglia 18 \u00d7 10 quadretti da 15 mm. Un quadretto vale 1,5 m.', 'EBG', 10)

    carico(c)

    # --- griglia
    for i in range(19):
        ref.linea(c, [(X0 + i * Q, Y0), (X0 + i * Q, Y0 + 10 * Q)], lw=0.5)
    for j in range(11):
        ref.linea(c, [(X0, Y0 + j * Q), (X0 + 18 * Q, Y0 + j * Q)], lw=0.5)
    for col in range(1, 19):
        ref.scritta(c, cx(col), Y0 - 4.2, str(col), 'EBG', 10, 'm')
    for riga in range(1, 11):
        ref.scritta(c, X0 - 4.0, cy(riga) - 1.4, str(riga), 'EBG', 10, 'm')

    # --- canale ghiacciato: colonna 9, da bordo a bordo
    ghiaccio(c)
    ref.rettangolo(c, X0 + 8 * Q, Y0, Q, 10 * Q, lw=1.4)
    c.saveState()
    c.translate(L(X0 + 8.5 * Q), L(Y0 + 5 * Q))
    c.rotate(90)
    ref.scritta(c, 0, -1.2, 'ghiaccio: conta due, non si carica attraverso', 'EBG', 10, 'm', fondo=PAPER)
    c.restoreState()

    # --- pedana: colonna 8, righe 4-6, tavolato
    ref.trama(c, 'assi', X0 + 7 * Q, Y0 + 3 * Q, Q, 3 * Q, seme=42)
    ref.rettangolo(c, X0 + 7 * Q, Y0 + 3 * Q, Q, 3 * Q, lw=1.4)
    ref.scritta(c, X0 + 7 * Q + Q - 1.5, Y0 + 2 * Q + 4.8,
                'pedana: salirci conta due, +2 contro chi sta sotto', 'EBG', 10, 'r', fondo=PAPER)

    # --- carro: colonna 15, righe 4-5, non ci si passa
    ref.trama(c, 'telo', X0 + 14 * Q, Y0 + 3 * Q, Q, 2 * Q, seme=43)
    ref.rettangolo(c, X0 + 14 * Q, Y0 + 3 * Q, Q, 2 * Q, lw=1.2)
    ref.sigla(c, cx(15), cy(4) + Q / 2 - 1.2, 'carro', 10, 'm', fondo=PAPER)

    # --- palo della fune, colonna 1 riga 6, e la sua linea verso il carico
    fx, fy = cx(1), cy(6)
    ref.linea(c, [(fx + 3.2, fy + 3.2), (X0 + 2 * Q, Y0 + 7 * Q)], lw=1.8)
    fune_gancio(c, X0 + 2 * Q, Y0 + 7 * Q)
    c.saveState()
    c.setStrokeColorRGB(*INK)
    c.setFillColorRGB(*WHITE)
    c.setLineWidth(2.0)
    c.circle(L(fx), L(fy), L(4.6), stroke=1, fill=1)
    c.setFillColorRGB(*INK)
    c.circle(L(fx), L(fy), L(1.0), stroke=0, fill=1)
    c.restoreState()
    ref.sigla(c, fx, fy - 8.6, 'palo e fune', 9, 'm', fondo=PAPER)

    # --- etichetta del carico, nella riga 8, con la sua linea
    ref.scritta(c, X0 + 0.3 * Q, Y0 + 7.5 * Q + 1.5, 'sotto il carico: 24 danni, a terra', 'EBG', 10, 'l', fondo=PAPER)

    # --- eroi (esagoni 14 mm) nelle colonne 2, righe 5 e 6
    esagono(c, cx(2), cy(6), 7.0, WHITE)
    esagono(c, cx(2), cy(5), 7.0, WHITE)
    ref.scritta(c, cx(2), cy(6) - 1.3, 'eroe', 'EBG', 9, 'm')
    ref.scritta(c, cx(2), cy(5) - 1.3, 'eroe', 'EBG', 9, 'm')

    # --- capitano (cerchio 14 mm, doppio bordo) in colonna 16, riga 5
    c.saveState()
    c.setStrokeColorRGB(*INK)
    c.setFillColorRGB(*WHITE)
    c.setLineWidth(0.9)
    c.setDash([2.2, 1.6])
    c.circle(L(cx(16)), L(cy(5)), L(7.0), stroke=1, fill=1)
    c.setDash([])
    c.circle(L(cx(16)), L(cy(5)), L(5.6), stroke=1, fill=0)
    c.restoreState()
    ref.scritta(c, cx(16) + 8.5, cy(5) - 1.3, 'capitano', 'EBG', 10, 'l')

    # --- giri e nota sotto la griglia
    for i in range(4):
        x = 13.5 + i * 45
        ref.rettangolo(c, x, 22, 8, 8, fill=WHITE, lw=0.9)
        ref.scritta(c, x + 11, 24.2, 'giro %d' % (i + 1), 'EBG', 10)
    ref.scritta(c, 13.5, 12.0, 'In diagonale un quadretto vale uno.', 'EBG', 10)

    c.showPage()
    c.save()


if __name__ == '__main__':
    mappa(OUT_PDF)
    ref.png_da_pdf(OUT_PDF, OUT_PNG)
    print('ok', OUT_PDF, OUT_PNG)
