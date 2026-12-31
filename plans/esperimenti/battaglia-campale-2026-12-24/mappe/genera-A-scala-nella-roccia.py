#!/usr/bin/env python3
"""Mappa A «La scala nella roccia», A4 VERTICALE, stesso impianto della mappa B.

In alto il piazzale con la famiglia e il mulo; sotto, DIETRO e DAVANTI; al centro la scala vista
dall'alto, stretta fra due pareti di roccia: FONDO in basso, poi 1, 2, 3, CIMA in alto, con un
cerchio da 30 mm per livello. In basso a sinistra i due posti d'attesa. Esagoni ai lati della scala.
Riusa le primitive del generatore approvato (sola lettura). Non tocca il repo.
Regole: A-giocatori.md. Ogni testo su fondo pulito (PAPER).
"""
import importlib.util
import os
import random

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'genera-ponte.py')
spec = importlib.util.spec_from_file_location('ref_scaramuccia', REF)
ref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ref)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PDF = os.path.join(ref.USCITA, 'mappa-A-scala-nella-roccia.pdf')
OUT_PNG = os.path.join(ref.USCITA, 'mappa-A-scala-nella-roccia.png')
L, INK, PAPER, WHITE = ref.L, ref.INK, ref.PAPER, ref.WHITE
ROCCIA = (0.80, 0.76, 0.70)
ROCCIA_SCURA = (0.62, 0.57, 0.50)
INK_ROCCIA = (0.40, 0.36, 0.31)
PEDATA = (0.90, 0.87, 0.81)
X0, X1 = 72.0, 138.0                       # le due pareti del corridoio
BASSO, ALTO = 56.6, 208.0                  # fondo e cima della scala
CX = (X0 + X1) / 2.0
# livelli dal basso: centro del cerchio e nome; le pedate vanno dal ciglio fra un livello e il successivo
LIVELLI = [(72.0, 'FONDO'), (102.0, 'GRADINO 1'), (132.0, 'GRADINO 2'), (162.0, 'GRADINO 3'),
           (192.0, 'CIMA: perdete')]
ALZATE = [87.0, 117.0, 147.0, 177.0]       # le linee delle alzate fra una pedata e la successiva


def segmento(c, a, b, lw=0.8):
    c.saveState()
    c.setStrokeColorRGB(*INK)
    c.setLineWidth(lw)
    q = c.beginPath()
    q.moveTo(L(a[0]), L(a[1]))
    q.lineTo(L(b[0]), L(b[1]))
    c.drawPath(q, stroke=1, fill=0)
    c.restoreState()


def poligono(c, pts, fill=None, lw=0.9):
    c.saveState()
    p = c.beginPath()
    p.moveTo(L(pts[0][0]), L(pts[0][1]))
    for x, y in pts[1:]:
        p.lineTo(L(x), L(y))
    p.close()
    c.setStrokeColorRGB(*INK)
    c.setLineWidth(lw)
    if fill is not None:
        c.setFillColorRGB(*fill)
    c.drawPath(p, stroke=1, fill=1 if fill is not None else 0)
    c.restoreState()


def roccia(c, x, y, w, h, seme):
    rnd = random.Random(seme)
    c.saveState()
    p = c.beginPath()
    p.rect(L(x), L(y), L(w), L(h))
    c.clipPath(p, stroke=0, fill=0)
    c.setFillColorRGB(*ROCCIA)
    c.rect(L(x), L(y), L(w), L(h), stroke=0, fill=1)
    c.setStrokeColorRGB(*INK_ROCCIA)
    c.setLineWidth(0.4)
    for _ in range(int(w * h / 14)):
        px, py = x + rnd.random() * w, y + rnd.random() * h
        dx = 2.4 * rnd.uniform(0.6, 1.0) * rnd.choice((-1, 1))
        q = c.beginPath()
        q.moveTo(L(px), L(py))
        q.lineTo(L(px + dx), L(py + rnd.uniform(-1.0, 1.0)))
        c.drawPath(q, stroke=1, fill=0)
    c.restoreState()


def persona(c, x, base, h):
    c.saveState()
    c.setStrokeColorRGB(*INK)
    c.setFillColorRGB(*WHITE)
    c.setLineWidth(0.8)
    c.circle(L(x), L(base + h * 0.82), L(h * 0.13), stroke=1, fill=1)
    c.restoreState()
    for a, b in (((x, base + h * 0.66), (x, base + h * 0.30)),
                 ((x - h * 0.16, base + h * 0.56), (x + h * 0.16, base + h * 0.56)),
                 ((x, base + h * 0.30), (x - h * 0.12, base)),
                 ((x, base + h * 0.30), (x + h * 0.12, base))):
        segmento(c, a, b)


def mulo(c, x, base):
    c.saveState()
    c.setStrokeColorRGB(*INK)
    c.setFillColorRGB(*WHITE)
    c.setLineWidth(0.8)
    c.ellipse(L(x - 6.0), L(base + 2.6), L(x + 3.0), L(base + 6.4), stroke=1, fill=1)
    c.ellipse(L(x + 2.0), L(base + 4.6), L(x + 6.0), L(base + 8.4), stroke=1, fill=1)
    c.setFillColorRGB(*ref.TERRENI['assi'][0])
    c.rect(L(x - 4.5), L(base + 6.4), L(3.2), L(2.4), stroke=1, fill=1)
    c.rect(L(x - 1.0), L(base + 6.4), L(3.0), L(2.4), stroke=1, fill=1)
    c.restoreState()
    for a, b in (((x - 4.5, base + 2.8), (x - 4.5, base)), ((x - 2.0, base + 2.8), (x - 2.0, base)),
                 ((x + 1.0, base + 2.8), (x + 1.2, base)), ((x + 2.8, base + 3.0), (x + 3.0, base))):
        segmento(c, a, b)


def cerchio_rimasti(c, x, y, nome=None):
    """Cerchio di briganti con «briganti rimasti» e il riquadro a matita, dentro il cerchio."""
    ref.casella(c, 'brigante', x, y, '')
    ref.scritta(c, x, y + 4.2, 'briganti', 'EBG', 9, anchor='m', fondo=None)
    ref.scritta(c, x, y - 0.4, 'rimasti', 'EBG', 9, anchor='m', fondo=None)
    ref.rettangolo(c, x - 7.0, y - 8.6, 14.0, 5.0, fill=WHITE, lw=0.6)
    if nome:
        ref.sigla(c, x, y + 19.0, nome, 9, 'm', fondo=PAPER)


def mappa(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('La scala nella roccia - mappa A')
    c.setAuthor('RumblingStone - prova scaramucce-AB')
    c.saveState()
    c.setFillColorRGB(*PAPER)
    c.rect(0, 0, L(210), L(297), stroke=0, fill=1)
    c.restoreState()

    # --- le pareti di roccia, a sinistra e a destra del corridoio
    roccia(c, 9.6, BASSO, 190.8, ALTO - BASSO + 2.0, seme=21)

    # --- il corridoio: pedate in colonna, con le alzate disegnate
    poligono(c, [(X0, BASSO), (X1, BASSO), (X1, ALTO), (X0, ALTO)], fill=PEDATA, lw=1.2)
    y = BASSO + 5.0
    while y < ALTO - 2.0:                             # le pedate in pianta: righe fitte, si legge scala
        segmento(c, (X0, y), (X1, y), lw=0.7)
        y += 5.0
    for y in ALZATE:
        segmento(c, (X0, y), (X1, y), lw=2.4)          # il ciglio della pedata
        segmento(c, (X0, y - 1.3), (X1, y - 1.3), lw=0.5)   # l'ombra dell'alzata
    # spigoli rotti: cocci mancanti dal ciglio delle pedate
    for x, y in ((X0 + 9.0, ALZATE[0]), (X1 - 12.0, ALZATE[1]), (X0 + 14.0, ALZATE[2]), (X1 - 8.0, ALZATE[3])):
        poligono(c, [(x - 4.5, y + 0.8), (x - 3.0, y - 1.6), (x - 1.2, y - 0.9), (x, y - 2.8), (x + 1.8, y - 1.1), (x + 3.2, y - 2.0), (x + 4.5, y + 0.8)], fill=PEDATA, lw=0.7)
    rnd = random.Random(7)
    for _ in range(9):
        x = X0 + 4.0 + rnd.random() * 42.0
        y = BASSO + 1.5 + rnd.random() * 4.0
        c.saveState()
        c.setFillColorRGB(*ROCCIA_SCURA)
        c.setStrokeColorRGB(*INK)
        c.setLineWidth(0.4)
        c.ellipse(L(x - 1.1), L(y - 0.7), L(x + 1.1), L(y + 0.7), stroke=1, fill=1)
        c.restoreState()

    # --- i cerchi dei livelli e le etichette a destra del corridoio
    for y, nome in LIVELLI:
        ref.casella(c, 'brigante', CX, y, '')
    ref.sigla(c, X1 + 3.0, 70.6, 'FONDO', 9, anchor='l', fondo=PAPER)
    ref.sigla(c, X1 + 3.0, 100.6, 'GRADINO 1', 9, anchor='l', fondo=PAPER)
    ref.sigla(c, X1 + 3.0, 130.6, 'GRADINO 2', 9, anchor='l', fondo=PAPER)
    ref.sigla(c, X1 + 3.0, 160.6, 'GRADINO 3', 9, anchor='l', fondo=PAPER)
    ref.sigla(c, X1 + 3.0, 190.6, 'CIMA: perdete', 9, anchor='l', fondo=PAPER)
    # il cerchio in gioco, sul FONDO: conteggio a matita
    ref.scritta(c, CX, 77.2, 'briganti', 'EBG', 9, anchor='m', fondo=None)
    ref.scritta(c, CX, 71.4, 'rimasti', 'EBG', 9, anchor='m', fondo=None)
    ref.rettangolo(c, CX - 7.0, 64.8, 14.0, 5.0, fill=WHITE, lw=0.6)

    # --- posti d'attesa in basso a sinistra: Tagliaborse (11) e Mazzieri (10)
    cerchio_rimasti(c, 25.5, 72.0, 'Tagliaborse 11')
    cerchio_rimasti(c, 56.0, 72.0, 'Mazzieri 10')

    # --- DIETRO e DAVANTI in colonna sopra la scala: DAVANTI è all'imbocco
    ref.casella(c, 'nano', CX, 223.0, '')
    ref.sigla(c, CX, 217.0, 'DAVANTI', 9, 'm', fondo=None)
    ref.scritta(c, CX, 228.0, 'un reparto di nani', 'EBG', 9, anchor='m', fondo=None)
    ref.casella(c, 'nano', CX, 254.5, '')
    ref.sigla(c, CX, 248.5, 'DIETRO', 9, 'm', fondo=None)
    ref.scritta(c, CX, 259.5, 'l\'altro reparto', 'EBG', 9, anchor='m', fondo=None)

    # --- la freccia: da dove salgono i briganti
    segmento(c, (67.0, 84.0), (67.0, 196.0), lw=2.0)
    poligono(c, [(64.0, 193.0), (67.0, 202.0), (70.0, 193.0)], fill=INK, lw=0.6)
    c.saveState()
    c.translate(L(65.0), L(166.0))
    c.rotate(90)
    ref.scritta(c, 0.0, 0.0, 'I BRIGANTI SALGONO', 'EBG', 10, anchor='m', fondo=PAPER)
    c.restoreState()

    # --- gli eroi ai lati della scala: due con i Veterani, due con i Balestrieri
    ref.sigla(c, 41.0, 141.4, 'Harbek e Yrsa', 9, 'm', fondo=PAPER)
    ref.casella(c, 'eroe', 30.0, 130.0, '')
    ref.scritta(c, 30.0, 127.6, 'guida', 'EBG', 9, anchor='m', fondo=None)
    ref.casella(c, 'eroe', 52.0, 130.0, '')
    ref.scritta(c, 52.0, 127.6, 'gesto', 'EBG', 9, anchor='m', fondo=None)
    ref.sigla(c, 181.0, 121.4, 'Dara e Nala', 9, 'm', fondo=PAPER)
    ref.casella(c, 'eroe', 172.0, 110.0, '')
    ref.scritta(c, 172.0, 107.6, 'guida', 'EBG', 9, anchor='m', fondo=None)
    ref.casella(c, 'eroe', 190.0, 110.0, '')
    ref.scritta(c, 190.0, 107.6, 'gesto', 'EBG', 9, anchor='m', fondo=None)

    # --- piazzale della cava, in alto: famiglia e mulo disegnati
    ref.rettangolo(c, 9.0, 271.0, 192.0, 17.0, fill=PAPER, lw=0.9)
    ref.trama(c, 'terra', 9.6, 271.6, 190.8, 15.8, seme=24)
    ref.scritta(c, 13.0, 279.5, 'PIAZZALE DELLA CAVA', 'EBG', 10, fondo=PAPER)
    ref.scritta(c, 13.0, 274.5, 'la famiglia sta partendo: i nani la difendono', 'EBG', 10, fondo=PAPER)
    persona(c, 135.0, 273.0, 11.0)
    persona(c, 143.0, 273.0, 9.5)
    persona(c, 150.0, 273.0, 6.0)
    mulo(c, 175.0, 274.0)

    # --- le regole, ai lati dei due quadrati, su fondo pulito
    def blocco(x, righe):
        for y, lead, rest in righe:
            w = ref.sigla(c, x, y, lead, 9, anchor='l', fondo=PAPER) if lead else 0
            ref.scritta(c, x + w + (1.0 if lead else 0), y, rest, 'EBG', 9, fondo=PAPER)
    blocco(12.0, [(256.0, 'DAVANTI:', ' se eri davanti anche il'),
                  (251.5, '', 'round prima, togli 6 ai dadi.'),
                  (241.0, 'CERCHIO:', ' se è in piedi sale di 1,'),
                  (236.5, '', 'più 1 per soldato perso.')])
    blocco(126.0, [(256.0, 'VINCETE:', ' non in cima entro'),
                   (251.5, '', 'il 4° round.'),
                   (241.0, 'PERDETE:', ' in cima, a fine'),
                   (236.5, '', 'di un round.')])
    ref.sigla(c, 9.0, 291.0, 'La scala nella roccia', 15, anchor='l')

    # --- cornice e titolo
    ref.rettangolo(c, 9, 56, 192, 232, lw=1.2)

    # --- pannello sotto la cornice: sequenza su due righe, pista, legenda
    ref.sigla(c, 9.0, 50.0, "SEQUENZA DEL ROUND (ogni round, in quest'ordine)", 9, anchor='l')
    passi = ['1 · Il DM parla', '2 · Parlatene', '3 · Dite e scrivete', '4 · I gesti',
             '5 · Dadi rossi', '6 · Dadi bianchi', '7 · Scambio esagoni']
    for i, t in enumerate(passi):
        x = 9.0 + (i % 4) * 48.0
        y = 41.0 if i < 4 else 33.5
        ref.rettangolo(c, x, y, 46.0, 5.8, fill=WHITE, lw=0.6)
        ref.scritta(c, x + 1.6, y + 1.3, t, 'EBG', 9)
    ref.rettangolo(c, 153.0, 33.5, 48.0, 5.8, fill=WHITE, lw=0.6, tratteggio=[2.2, 1.6])
    ref.sigla(c, 155.0, 35.0, 'ROUND', 8, anchor='l')
    for i in range(4):
        cx = 172.0 + i * 8.0
        c.saveState()
        c.setStrokeColorRGB(*INK)
        c.setLineWidth(0.6)
        c.circle(L(cx), L(36.4), L(2.5), stroke=1, fill=0)
        c.restoreState()
        ref.scritta(c, cx, 35.3, str(i + 1), 'EBG', 8, anchor='m')
    legenda_a = [('nano', 'scudo', 'Veterani'), ('nano', 'balestra', 'Balestrieri'),
                 ('brigante', 'mazza', 'Mazzieri'), ('brigante', 'coltello', 'Tagliaborse')]
    for i, (forma, fig, nome) in enumerate(legenda_a):
        x = 9.0 + i * 48.0
        ref.segnalino(c, forma, fig, x + 5.5, 24.0, s=0.36)
        ref.scritta(c, x + 13.0, 22.5, nome, 'EBG', 9)
    legenda_b = [('eroe', 'simbolo', 'Harbek'), ('eroe', 'stendardo', 'Yrsa'),
                 ('eroe', 'arco', 'Dara'), ('eroe', 'liuto', 'Nala')]
    for i, (forma, fig, nome) in enumerate(legenda_b):
        x = 9.0 + i * 48.0
        ref.segnalino(c, forma, fig, x + 5.5, 13.0, s=0.53)
        ref.scritta(c, x + 13.0, 11.5, nome, 'EBG', 9)

    c.showPage()
    c.save()


if __name__ == '__main__':
    mappa(OUT_PDF)
    ref.png_da_pdf(OUT_PDF, OUT_PNG)
    print('ok', OUT_PDF, OUT_PNG)
