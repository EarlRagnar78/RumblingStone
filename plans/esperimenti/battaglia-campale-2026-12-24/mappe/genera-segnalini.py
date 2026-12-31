#!/usr/bin/env python3
"""Segnalini da ritagliare, due fogli A4 orizzontali: segnalini-ponte-A4.pdf e segnalini-media-A4.pdf.

Stessi colori, bordi e caratteri (EB Garamond, Cinzel) della legenda della mappa del ponte
(genera-mappa-scaramuccia-nuova.py, sola lettura). Quantità e nomi come nei fogli precedenti:
media = 22 pezzi (4 quadrati, 4 Fanti, 4 Picchieri, capitano, 4 esagoni 20, 4 duello 14 e il tondo C);
ponte = 8 pezzi più il carro della mappa B (tondo 17 mm; i cerchi della mappa B misurano 19 mm).
Il nome sta DENTRO ogni pezzo, sotto la figura; la figura occupa circa metà del pezzo.
Il taglio tratteggiato segue il contorno del pezzo. Barra di controllo da 30 mm.

Uso: python3 genera-segnalini.py
"""
import importlib.util
import math
import os

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape

REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'genera-ponte.py')
spec = importlib.util.spec_from_file_location('ref_ponte', REF)
ref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ref)

HERE = os.path.dirname(os.path.abspath(__file__))
L, INK, PAPER, WHITE = ref.L, ref.INK, ref.PAPER, ref.WHITE
NANI, BRIGANTI, EROI = ref.NANI, ref.BRIGANTI, ref.EROI
W_MM, H_MM = 297.0, 210.0
X0, TOP0 = 12.0, 186.0
CELLA_W = 39.0
PASSO_R = 38.0          # il ponte lo porta a 42 (sottotitolo sotto il pezzo)
SOTTO = False           # il ponte: sottotitolo fuori dal pezzo


def taglio_quadrato(c, x, y, lato=30.0):
    d = 0.7
    ref.rettangolo(c, x - lato / 2 - d, y - lato / 2 - d, lato + 2 * d, lato + 2 * d, lw=0.5, tratteggio=[2.2, 1.6])


def taglio_cerchio(c, x, y, r):
    c.saveState()
    c.setStrokeColorRGB(*INK)
    c.setLineWidth(0.5)
    c.setDash([2.2, 1.6])
    c.circle(L(x), L(y), L(r + 0.7), stroke=1, fill=0)
    c.restoreState()


def taglio_esagono(c, x, y, r):
    pts = [(x + (r + 0.8) * math.cos(math.radians(30 + 60 * j)), y + (r + 0.8) * math.sin(math.radians(30 + 60 * j))) for j in range(6)]
    c.saveState()
    c.setStrokeColorRGB(*INK)
    c.setLineWidth(0.5)
    c.setDash([2.2, 1.6])
    p = c.beginPath()
    p.moveTo(L(pts[0][0]), L(pts[0][1]))
    for a, b in pts[1:]:
        p.lineTo(L(a), L(b))
    p.close()
    c.drawPath(p, stroke=1, fill=0)
    c.restoreState()


def nome(c, x, y, righe, pt=6.5, fondo=None):
    """Il nome dentro il pezzo: una riga per elemento di `righe`, a partire da y in giù."""
    for i, r in enumerate(righe):
        ref.sigla(c, x, y - i * (pt / 72 * 25.4 * 1.45), r, pt, 'm', fondo=fondo)


def lancia(c, x, y, k=1.0):
    ref.linea(c, [(x, y - 7.0 * k), (x, y + 6.0 * k)], lw=1.8)
    ref.linea(c, [(x - 2.6 * k, y + 3.4 * k), (x, y + 8.0 * k), (x + 2.6 * k, y + 3.4 * k)], lw=1.0, chiudi=True, fill=WHITE)


def spada(c, x, y):
    """Spada con la lama a punta in alto, elsa e pomolo (dentro il tondo da 20 mm)."""
    ref.linea(c, [(x - 1.3, y - 0.5), (x, y + 5.8), (x + 1.3, y - 0.5)], lw=1.0, chiudi=True, fill=WHITE)
    ref.linea(c, [(x - 4.0, y - 0.5), (x + 4.0, y - 0.5)], lw=1.6)
    ref.linea(c, [(x, y - 0.5), (x, y - 3.2)], lw=1.6)
    c.saveState()
    c.setStrokeColorRGB(*INK)
    c.setFillColorRGB(*INK)
    c.circle(L(x), L(y - 3.8), L(1.0), stroke=0, fill=1)
    c.restoreState()


def torre(c, x, y):
    """Torre della Guardia: corpo con tre merli, porta ad arco."""
    c.saveState()
    c.setStrokeColorRGB(*INK)
    c.setFillColorRGB(*WHITE)
    c.setLineWidth(1.1)
    c.rect(L(x - 3.6), L(y - 5.0), L(7.2), L(8.6), stroke=1, fill=1)
    for mx in (-3.6, -0.9, 1.8):
        c.rect(L(x + mx), L(y + 3.6), L(1.8), L(2.2), stroke=1, fill=1)
    c.setFillColorRGB(*INK)
    c.rect(L(x - 1.1), L(y - 5.0), L(2.2), L(3.2), stroke=0, fill=1)
    c.restoreState()


def carro_fig(c, x, y, k=1.0):
    ref.rettangolo(c, x - 4.2 * k, y - 2.6 * k, 8.4 * k, 4.8 * k, fill=WHITE, lw=0.9)
    ref.linea(c, [(x + 4.2 * k, y - 0.2 * k), (x + 6.4 * k, y + 1.2 * k)], lw=0.9)
    for dx in (-2.6, 2.6):
        c.saveState()
        c.setStrokeColorRGB(*INK)
        c.setFillColorRGB(*WHITE)
        c.setLineWidth(1.0)
        c.circle(L(x + dx * k), L(y - 3.2 * k), L(1.5 * k), stroke=1, fill=1)
        c.restoreState()


# ------------------------------------------------------------------ pezzi
def quadrato(c, x, y, fig, righe, fondo=NANI):
    c.saveState()
    c.setFillColorRGB(*fondo)
    c.setStrokeColorRGB(*INK)
    c.setLineWidth(2.0)
    c.rect(L(x - 15), L(y - 15), L(30), L(30), stroke=1, fill=1)
    c.setLineWidth(0.5)
    c.rect(L(x - 13.4), L(y - 13.4), L(26.8), L(26.8), stroke=1, fill=0)
    c.restoreState()
    if fig == 'torre':
        torre(c, x, y + 4.0)
    else:
        ref.figura_in(c, fig, x, y + 4.0, 1.0)
    nome(c, x, y - 7.6, righe)
    taglio_quadrato(c, x, y)


def brigante(c, x, y, fig, righe):
    c.saveState()
    c.setFillColorRGB(*BRIGANTI)
    c.setStrokeColorRGB(*INK)
    c.setLineWidth(1.7)
    c.setDash([3.2, 2.0])
    c.circle(L(x), L(y), L(15), stroke=1, fill=1)
    c.restoreState()
    ref.figura_in(c, fig, x, y + 4.0, 1.0)
    nome(c, x, y - 9.4, righe)
    taglio_cerchio(c, x, y, 15)


def fanti(c, x, y):
    c.saveState()
    c.setFillColorRGB(*WHITE)
    c.setStrokeColorRGB(*INK)
    c.setLineWidth(1.6)
    c.circle(L(x), L(y), L(15), stroke=1, fill=1)
    c.restoreState()
    lancia(c, x, y + 1.5, 1.2)
    nome(c, x, y - 9.6, ['FANTI'])
    taglio_cerchio(c, x, y, 15)


def picchieri(c, x, y):
    """Fondo rigato su tutto il cerchio, picca lunga in primo piano, nome su striscia bianca."""
    c.saveState()
    p = c.beginPath()
    p.circle(L(x), L(y), L(15))
    c.clipPath(p, stroke=0, fill=0)
    c.setFillColorRGB(*WHITE)
    c.rect(L(x - 15), L(y - 15), L(30), L(30), stroke=0, fill=1)
    c.setStrokeColorRGB(*INK)
    c.setLineWidth(0.5)
    k = -30.0
    while k <= 30:
        q = c.beginPath()
        q.moveTo(L(x + k - 15), L(y - 15))
        q.lineTo(L(x + k + 15), L(y + 15))
        c.drawPath(q, stroke=1, fill=0)
        k += 2.4
    c.restoreState()
    c.saveState()
    c.setStrokeColorRGB(*INK)
    c.setFillColorRGB(*WHITE)
    c.setLineWidth(1.6)
    c.circle(L(x), L(y), L(15), stroke=1, fill=0)
    c.restoreState()
    # picca: asta lunga e punta in alto
    ref.linea(c, [(x, y - 4.5), (x, y + 12.0)], lw=1.8)
    ref.linea(c, [(x - 1.6, y + 9.4), (x, y + 13.2), (x + 1.6, y + 9.4)], lw=1.0, chiudi=True, fill=WHITE)
    nome(c, x, y - 9.4, ['PICCHIERI'], fondo=WHITE)
    taglio_cerchio(c, x, y, 15)


def capitano(c, x, y):
    c.saveState()
    c.setStrokeColorRGB(*INK)
    c.setFillColorRGB(*WHITE)
    c.setLineWidth(1.0)
    c.circle(L(x), L(y), L(10), stroke=1, fill=1)
    c.circle(L(x), L(y), L(8.4), stroke=1, fill=0)
    c.restoreState()
    spada(c, x, y)
    nome(c, x, y - 7.2, ['CAPITANO'], pt=6)
    taglio_cerchio(c, x, y, 10)


def tondo_eroe(c, x, y, r, fig, righe):
    """Eroe del ponte: tondo da 20 mm col volto (niente esagoni: la mappa ha ritratti tondi)."""
    c.saveState()
    c.setFillColorRGB(*EROI)
    c.setStrokeColorRGB(*INK)
    c.setLineWidth(1.0)
    c.circle(L(x), L(y), L(r), stroke=1, fill=1)
    c.restoreState()
    ref.figura_in(c, fig, x, y + 2.4, 0.85)
    nome(c, x, y - 6.4, righe, pt=6)
    taglio_cerchio(c, x, y, r)


def esagono(c, x, y, r, fig=None, righe=(), lettera=None):
    """Eroi: esagono a vertice in alto, fondo giallo. r=10: 20 mm con il nome; r=7: duello 14 mm."""
    pts = [(x + r * math.cos(math.radians(30 + 60 * j)), y + r * math.sin(math.radians(30 + 60 * j))) for j in range(6)]
    c.saveState()
    c.setFillColorRGB(*EROI)
    c.setStrokeColorRGB(*INK)
    c.setLineWidth(1.0)
    p = c.beginPath()
    p.moveTo(L(pts[0][0]), L(pts[0][1]))
    for a, b in pts[1:]:
        p.lineTo(L(a), L(b))
    p.close()
    c.drawPath(p, stroke=1, fill=1)
    c.restoreState()
    if lettera:
        ref.scritta(c, x, y - 2.6, lettera, 'EBG', 12, 'm')
        nome(c, x, y - 4.9, ['duello'], pt=4.5)
    else:
        ref.figura_in(c, fig, x, y + 2.4, 0.85)
        nome(c, x, y - 6.4, righe, pt=6)
    taglio_esagono(c, x, y, r)


def tondo_nemico(c, x, y):
    """C (duello): il nemico, tondo a doppio bordo da 14 mm (non un esagono da eroe)."""
    c.saveState()
    c.setStrokeColorRGB(*INK)
    c.setFillColorRGB(*WHITE)
    c.setLineWidth(1.0)
    c.circle(L(x), L(y), L(7), stroke=1, fill=1)
    c.circle(L(x), L(y), L(5.6), stroke=1, fill=0)
    c.restoreState()
    ref.scritta(c, x, y - 2.6, 'C', 'EBG', 12, 'm')
    nome(c, x, y - 4.9, ['duello'], pt=4.5)
    taglio_cerchio(c, x, y, 7)


def carro(c, x, y):
    """Carro della mappa B: tondo 17 mm, nelle caselle tonde da 19 mm."""
    c.saveState()
    c.setFillColorRGB(*WHITE)
    c.setStrokeColorRGB(*INK)
    c.setLineWidth(1.4)
    c.circle(L(x), L(y), L(8.5), stroke=1, fill=1)
    c.restoreState()
    carro_fig(c, x, y + 1.6, 0.9)
    nome(c, x, y - 5.9, ['CARRO'], pt=6)
    taglio_cerchio(c, x, y, 8.5)


# ------------------------------------------------------------------ fogli
def centro(col, riga):
    left = X0 + col * CELLA_W
    top = TOP0 - riga * PASSO_R
    return left + CELLA_W / 2, top - 16.0, top


def intestazione(c, titolo, sotto, note):
    ref.sigla(c, X0, 194.5, titolo, 15, 'l')
    ref.scritta(c, X0, 189.0, sotto, 'EBG', 9)
    for i, riga in enumerate(note):
        ref.scritta(c, X0, 26.5 - i * 4.6, riga, 'EBG', 9)
    y = 14.0
    ref.linea(c, [(X0, y), (X0 + 30, y)], lw=0.9)
    for k in (X0, X0 + 30):
        ref.linea(c, [(k, y - 2.2), (k, y + 2.2)], lw=0.9)
    ref.scritta(c, X0 + 34, y - 1.2, 'Controllo: questa barra misura 30 mm', 'EBG', 9)


def foglio(path, titolo, disegna):
    c = canvas.Canvas(path, pagesize=landscape(A4))
    c.setTitle(titolo)
    c.setAuthor('RumblingStone - libro battaglia media')
    c.saveState()
    c.setFillColorRGB(*PAPER)
    c.rect(0, 0, L(W_MM), L(H_MM), stroke=0, fill=1)
    c.restoreState()
    disegna(c)
    c.showPage()
    c.save()


def ponte(c):
    global PASSO_R
    PASSO_R = 42.0
    intestazione(c, 'La scaramuccia al ponte del Salice · segnalini da ritagliare',
                 "Stampare al 100%. Quadrati e cerchi da 30 mm, i tondi degli eroi da 20 mm; il carro da 17 mm (per un'altra scaramuccia). Ritagliare lungo le linee tratteggiate.",
                 ['Nani: quadrato a bordo doppio (Veterani, Balestrieri). Briganti: cerchio tratteggiato (Tagliaborse, Mazzieri). Eroi: tondo da 20 mm.',
                  'Figure: scudo = Veterani, balestra = Balestrieri, mazza = Mazzieri, coltello = Tagliaborse, stendardo = Yrsa, simbolo = Harbek, arco = Dara, liuto = Nala.'])
    sotto = {
        (0, 0): 'reparto di nani · scudo', (1, 0): 'reparto di nani · balestra',
        (2, 0): 'briganti · 1 di 2', (3, 0): 'briganti · 2 di 2',
        (0, 1): 'briganti · 1 di 1', (1, 1): 'eroe · tondo 20 mm',
        (2, 1): 'eroe · tondo 20 mm', (3, 1): 'eroe · tondo 20 mm',
        (0, 2): 'eroe · tondo 20 mm', (1, 2): 'non serve al ponte · tondo 17 mm',
    }
    for (col, riga), t in sotto.items():
        _, cy, top = centro(col, riga)
        ref.scritta(c, centro(col, riga)[0], top - 36.4, t, 'EBG', 7.5, 'm')
    cx = lambda col, riga: centro(col, riga)[0]
    cy = lambda col, riga: centro(col, riga)[1]
    quadrato(c, cx(0, 0), cy(0, 0), 'scudo', ['VETERANI'])
    quadrato(c, cx(1, 0), cy(1, 0), 'balestra', ['BALESTRIERI'])
    brigante(c, cx(2, 0), cy(2, 0), 'coltello', ['TAGLIABORSE'])
    brigante(c, cx(3, 0), cy(3, 0), 'coltello', ['TAGLIABORSE'])
    brigante(c, cx(0, 1), cy(0, 1), 'mazza', ['MAZZIERI'])
    tondo_eroe(c, cx(1, 1), cy(1, 1), 10, 'stendardo', ['YRSA'])
    tondo_eroe(c, cx(2, 1), cy(2, 1), 10, 'simbolo', ['HARBEK'])
    tondo_eroe(c, cx(3, 1), cy(3, 1), 10, 'arco', ['DARA'])
    tondo_eroe(c, cx(0, 2), cy(0, 2), 10, 'liuto', ['NALA'])
    carro(c, cx(1, 2), cy(1, 2))


def media(c):
    global PASSO_R
    PASSO_R = 38.0
    intestazione(c, 'Il mulino e il granaio · segnalini da ritagliare',
                 'Stampare al 100%. Quadrati e cerchi da 30 mm, il capitano da 20, gli esagoni da 20, il duello da 14. Ritagliare lungo le linee tratteggiate.',
                 ['Nani: quadrato a bordo doppio (Guardia con la torre, Veterani con lo scudo, Balestrieri). Fanti: cerchio bianco con la lancia.',
                  'Picchieri: cerchio a fondo rigato con la picca. Eroi: esagono da 20 mm; per il duello l\'esagono da 14 con l\'iniziale. Nemico: tondo C da 14.'])
    cx = lambda col, riga: centro(col, riga)[0]
    cy = lambda col, riga: centro(col, riga)[1]
    quadrato(c, cx(0, 0), cy(0, 0), 'torre', ['GUARDIA', 'YRSA'])
    quadrato(c, cx(1, 0), cy(1, 0), 'scudo', ['VETERANI', 'DI NALA'])
    quadrato(c, cx(2, 0), cy(2, 0), 'scudo', ['VETERANI', 'DI HARBEK'])
    quadrato(c, cx(3, 0), cy(3, 0), 'balestra', ['BALESTRIERI', 'DARA'])
    for col in (4, 5, 6):
        fanti(c, cx(col, 0), cy(col, 0))
    fanti(c, cx(0, 1), cy(0, 1))
    for col in (1, 2, 3, 4):
        picchieri(c, cx(col, 1), cy(col, 1))
    capitano(c, cx(5, 1), cy(5, 1))
    esagono(c, cx(6, 1), cy(6, 1), 10, 'stendardo', ['YRSA'])
    esagono(c, cx(0, 2), cy(0, 2), 10, 'simbolo', ['HARBEK'])
    esagono(c, cx(1, 2), cy(1, 2), 10, 'arco', ['DARA'])
    esagono(c, cx(2, 2), cy(2, 2), 10, 'liuto', ['NALA'])
    for col, lett in ((3, 'Y'), (4, 'H'), (5, 'D'), (6, 'N')):
        esagono(c, cx(col, 2), cy(col, 2), 7, lettera=lett)
    tondo_nemico(c, cx(0, 3), cy(0, 3))


if __name__ == '__main__':
    foglio(os.path.join(ref.USCITA, 'segnalini-ponte-A4.pdf'), 'La scaramuccia al ponte del Salice - segnalini', ponte)
    foglio(os.path.join(ref.USCITA, 'segnalini-media-A4.pdf'), 'Il mulino e il granaio - segnalini', media)
    print('ok segnalini-ponte-A4.pdf segnalini-media-A4.pdf')
