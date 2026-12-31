#!/usr/bin/env python3
"""Mappa «Il mulino e il granaio» (battaglia media), A4 orizzontale 297 x 210, stile della mappa di prova 2.

Posizioni, etichette e numeri da sorgenti-mappe/RICHIESTA-MAPPA.md §1. Riusa le primitive del
generatore di riferimento (sola lettura). Mappa y 0..190 traslata di 20 mm; legenda in basso.
Uso: python3 genera-mulino-granaio.py -> mappa-battaglia-A4.pdf / .png (200 dpi)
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
OUT_PDF = os.path.join(ref.USCITA, 'mappa-battaglia-A4.pdf')
OUT_PNG = os.path.join(ref.USCITA, 'mappa-battaglia-A4.png')
L, INK, PAPER, WHITE = ref.L, ref.INK, ref.PAPER, ref.WHITE
BOSCO = (0.80, 0.87, 0.72)
PIETRA = (0.82, 0.81, 0.78)
GRANO = (0.95, 0.93, 0.86)
ALT = 20.0  # la mappa sta da 20 mm in su: sotto, la legenda


def tratteggio(c, x, y, w, h, passo=3.2):
    """Bosco: tratteggio diagonale ritagliato sul rettangolo (mm)."""
    c.saveState()
    p = c.beginPath()
    p.rect(L(x), L(y), L(w), L(h))
    c.clipPath(p, stroke=0, fill=0)
    c.setStrokeColorRGB(*INK)
    c.setLineWidth(0.35)
    k = -h
    while k < w:
        q = c.beginPath()
        q.moveTo(L(x + k), L(y))
        q.lineTo(L(x + k + h), L(y + h))
        c.drawPath(q, stroke=1, fill=0)
        k += passo
    c.restoreState()


def ruota(c, x, y, r):
    c.saveState()
    c.setStrokeColorRGB(*INK)
    c.setFillColorRGB(*WHITE)
    c.setLineWidth(1.4)
    c.circle(L(x), L(y), L(r), stroke=1, fill=1)
    c.restoreState()
    for a in (0, 45, 90, 135):
        d = math.radians(a)
        ref.linea(c, [(x - r * math.cos(d), y - r * math.sin(d)), (x + r * math.cos(d), y + r * math.sin(d))], lw=0.6)


def capitano(c, x, y):
    """Cerchio 20 mm con doppio bordo (come nella richiesta)."""
    c.saveState()
    c.setStrokeColorRGB(*INK)
    c.setFillColorRGB(*WHITE)
    c.setLineWidth(1.0)
    c.circle(L(x), L(y), L(10), stroke=1, fill=1)
    c.setLineWidth(1.0)
    c.circle(L(x), L(y), L(8.4), stroke=1, fill=0)
    c.restoreState()


def tacche(c, x0, y):
    """Tre caselle da 7 mm per settore, in colonna."""
    for i in range(3):
        ref.rettangolo(c, x0, y - i * 8, 7, 7, fill=WHITE, lw=0.8)


def round_col(c):
    ref.sigla(c, 148.5, 128, 'ROUND', 10, 'm', fondo=PAPER)
    for i in range(6):
        top = 118 - i * 9
        ref.rettangolo(c, 145, top - 7, 7, 7, fill=WHITE, lw=0.8)
        ref.scritta(c, 148.5, top - 5.2, str(i + 1), 'EBG', 10, 'm')


def mappa(path):
    c = canvas.Canvas(path, pagesize=landscape(A4))
    c.setTitle('Il mulino e il granaio - mappa della battaglia media')
    c.setAuthor('RumblingStone - libro battaglia media')
    c.saveState()
    c.setFillColorRGB(*PAPER)
    c.rect(0, 0, L(297), L(210), stroke=0, fill=1)
    c.restoreState()

    # --- legenda in basso (coordinate di pagina)
    ref.scritta(c, 6, 16.0, 'Vincete se dopo il sesto round reggono il mulino e il granaio. '
                'Un settore che in un round fa cadere meno di 4 mercenari prende una tacca,', 'EBG', 9)
    ref.scritta(c, 6, 11.5, 'salvo che siano caduti tutti e due i cerchi.', 'EBG', 9)
    ref.scritta(c, 6, 6.0, 'Torre = Guardia · scudo = Veterani · balestra = Balestrieri · '
                'lancia = Fanti · picca = Picchieri · spada = capitano', 'EBG', 9)

    c.translate(0, L(ALT))  # da qui le coordinate sono quelle della richiesta (y in alto)

    # --- bosco e strada
    ref.rettangolo(c, 6, 150, 285, 34, fill=BOSCO, lw=0.0)
    tratteggio(c, 6, 150, 285, 34)
    ref.trama(c, 'strada', 136, 150, 25, 34, seme=21)
    ref.rettangolo(c, 136, 150, 25, 34, lw=0.9)
    ref.sigla(c, 148.5, 177, 'strada', 9, 'm', fondo=ref.TERRENI['strada'][0])
    ref.sigla(c, 9, 176, 'Il mulino e il granaio', 15, 'l', fondo=PAPER)
    ref.scritta(c, 9, 168, 'Mappa della battaglia media. Campo astratto, non in scala.', 'EBG', 10, fondo=PAPER)

    # --- aia di fango gelato, due settori e la striscia centrale
    ref.trama(c, 'terra', 6, 60, 285, 90, seme=31)
    ref.rettangolo(c, 6, 60, 285, 90, lw=0.9)
    ref.trama(c, 'acqua', 6, 60, 4, 90, seme=32)       # canale ghiacciato sul bordo sinistro
    ref.rettangolo(c, 6, 60, 4, 90, lw=0.9)
    ref.linea(c, [(136, 60), (136, 150)], lw=0.9)
    ref.linea(c, [(161, 60), (161, 150)], lw=0.9)

    # --- edifici (sotto i posti: i posti vincono)
    ruota(c, 12, 22, 9)
    ref.rettangolo(c, 25, 5, 85, 33, fill=PIETRA, lw=1.4)
    for yy in (11, 17, 23, 29):
        ref.linea(c, [(25, yy), (110, yy)], lw=0.4)
    ref.scritta(c, 67.5, 19.0, 'mulino di sasso', 'EBG', 10, 'm', fondo=PIETRA)

    ref.trama(c, 'tegole', 185, 30, 70, 8, seme=7)
    ref.rettangolo(c, 185, 30, 70, 8, lw=1.0)
    ref.rettangolo(c, 185, 5, 70, 25, fill=GRANO, lw=1.4)
    ref.rettangolo(c, 207, 5, 10, 11, fill=WHITE, lw=1.0)   # porta
    ref.sigla(c, 220, 21, 'GRANAIO', 10, 'm', fondo=GRANO)
    for yy in (12, 22):                                    # sacchi accanto alla porta
        c.saveState()
        c.setStrokeColorRGB(*INK)
        c.setFillColorRGB(*WHITE)
        c.setLineWidth(1.0)
        c.circle(L(179), L(yy), L(5), stroke=1, fill=1)
        c.restoreState()
    ref.rettangolo(c, 262, 5, 30, 25, fill=WHITE, lw=1.4)
    ref.sigla(c, 277, 16, 'stalla', 9, 'm', fondo=WHITE)

    # --- sezione del mulino e del granaio: titoli e tacche
    ref.sigla(c, 12, 145, 'IL MULINO', 11, 'l', fondo=PAPER)
    ref.scritta(c, 12, 140.3, 'tacche: alla terza, il settore cade', 'EBG', 9, fondo=PAPER)
    tacche(c, 12, 128)
    ref.sigla(c, 164, 145, 'IL GRANAIO', 11, 'l', fondo=PAPER)
    ref.scritta(c, 164, 140.3, 'tacche: alla terza, il settore cade', 'EBG', 9, fondo=PAPER)
    tacche(c, 164, 128)

    # --- capitano, con la sua didascalia
    capitano(c, 68, 140)
    # etichetta sotto il tondo, centrata: resta fra i due cerchi dei mercenari, senza toccarli
    # etichetta a destra del tondo, sopra il cerchio dei mercenari (che sta a y 107-137): tre righe corte
    for riga, testo in ((146.0, 'capitano:'), (141.0, 'quando lo dice'), (136.0, 'il DM')):
        ref.scritta(c, 80.5, riga, testo, 'EBG', 9, 'l', fondo=PAPER)

    # --- mercenari: cerchi 30 tratteggiati, casella bianca 10 x 8 a destra
    for x in (38, 98, 199, 259):
        ref.casella(c, 'brigante', x, 122, '')
        ref.rettangolo(c, x + 18, 117, 10, 8, fill=WHITE, lw=0.8)
        ref.scritta(c, x + 18, 112.5, 'mercenari', 'EBG', 9, fondo=PAPER)

    # --- reparti (quadrati 30), con la scritta dentro in basso
    posti_q = [
        (38, 82, ('Guardia', 'Yrsa')),
        (98, 82, ('Veterani', 'Nala')),
        (199, 82, ('Veterani', 'Harbek')),
        (259, 82, ('Balestrieri', 'Dara')),
    ]
    for x, y, (a, b) in posti_q:
        ref.casella(c, 'nano', x, y, '')
        ref.scritta(c, x, y - 9.0, a, 'EBG', 9, 'm', fondo=ref.T_NANI)
        ref.scritta(c, x, y - 13.2, b, 'EBG', 9, 'm', fondo=ref.T_NANI)

    # --- eroi (esagoni 20, nome dentro)
    for x, nome in ((38, 'Yrsa'), (98, 'Nala'), (199, 'Harbek'), (259, 'Dara')):
        ref.casella(c, 'eroe', x, 52, nome)

    round_col(c)

    # --- contatore del morale: caselle da -5 a +4, la 2 è la partenza (in alto a sinistra)
    ref.sigla(c, 9, 162.6, 'MORALE (si parte da +2)', 9, 'l', fondo=PAPER)
    for i in range(10):
        v = i - 5
        x = 9 + i * 12.2
        partenza = v == 2
        ref.rettangolo(c, x, 152, 11.8, 8, fill=WHITE, lw=(2.0 if partenza else 0.8))
        etich = ('+%d' % v) if v > 0 else ('\u2212%d' % -v if v < 0 else '0')
        ref.scritta(c, x + 5.9, 154.4, etich, 'EBG', 9, 'm')

    # --- sequenza del round: sette passi, titoli brevi come sulla mappa del ponte
    passi = ['1 · Il DM parla', '2 · Parlatene', '3 · Dite e scrivete', '4 · I gesti',
             '5 · Dadi rossi', '6 · Dadi bianchi', '7 · Il conto']
    ref.sigla(c, 170, 180.4, 'SEQUENZA DEL ROUND', 8, 'l', fondo=WHITE)
    for i, t in enumerate(passi):
        colonna, riga = (0, i) if i < 4 else (1, i - 4)
        x = 170 + colonna * 61
        y = 173.5 - riga * 6.0
        ref.rettangolo(c, x, y, 58, 5.2, fill=WHITE, lw=0.6)
        ref.scritta(c, x + 2.0, y + 1.4, t, 'EBG', 9)

    c.showPage()
    c.save()


if __name__ == '__main__':
    mappa(OUT_PDF)
    ref.png_da_pdf(OUT_PDF, OUT_PNG)
    print('ok', OUT_PDF, OUT_PNG)
