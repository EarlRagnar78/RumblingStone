#!/usr/bin/env python3
"""Mappa B «Il carro al guado», A4 VERTICALE, stile della mappa di prova 2 (scaramuccia al ponte).

Una sola colonna di caselle: PARTENZA sulla riva vicina (in basso), 1-8 nell'acqua in fila, 9 sulla
riva lontana asciutta (in alto). L'acqua occupa tutta la larghezza. Mazzieri, Veterani ed esagoni a
sinistra; Tagliaborse, Balestrieri ed esagoni a destra; tutto dentro l'acqua.
Riusa le primitive del generatore approvato (sola lettura). Non tocca il repo.
Regole: B-giocatori.md. Ogni testo su fondo pulito (PAPER).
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
OUT_PDF = os.path.join(ref.USCITA, 'mappa-B-carro-al-guado.pdf')
OUT_PNG = os.path.join(ref.USCITA, 'mappa-B-carro-al-guado.png')
L, INK, PAPER, WHITE = ref.L, ref.INK, ref.PAPER, ref.WHITE
GUADO = (0.72, 0.84, 0.91)
CIOTTOLO = (0.82, 0.78, 0.72)
ACQUA_BASSO, ACQUA_ALTO = 76.0, 250.0
COLONNA = 105.0


def guado(c, x, y, w, h, seme):
    rnd = random.Random(seme)
    c.saveState()
    p = c.beginPath()
    p.rect(L(x), L(y), L(w), L(h))
    c.clipPath(p, stroke=0, fill=0)
    c.setFillColorRGB(*GUADO)
    c.rect(L(x), L(y), L(w), L(h), stroke=0, fill=1)
    for _ in range(int(w * h / 110)):
        cx, cy = x + rnd.random() * w, y + rnd.random() * h
        r = rnd.uniform(0.7, 1.3)
        c.setFillColorRGB(*CIOTTOLO)
        c.setStrokeColorRGB(*INK)
        c.setLineWidth(0.3)
        c.ellipse(L(cx - r), L(cy - r * 0.7), L(cx + r), L(cy + r * 0.7), stroke=1, fill=1)
    c.restoreState()


def moneta(c, x, y, n, r=9.5):
    c.saveState()
    c.setFillColorRGB(*WHITE)
    c.setStrokeColorRGB(*INK)
    c.setLineWidth(1.1)
    c.circle(L(x), L(y), L(r), stroke=1, fill=1)
    c.restoreState()
    ref.sigla(c, x, y - 1.7, str(n), 10, 'm')


def esagono(c, x, y, ruolo):
    """Eroe vuoto: nessun nome sull'esagono, solo il ruolo."""
    ref.casella(c, 'eroe', x, y, '')
    ref.scritta(c, x, y - 1.6, ruolo, 'EBG', 9, anchor='m', fondo=None)


def mappa(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setTitle('Il carro al guado - mappa B')
    c.setAuthor('RumblingStone - prova scaramucce-AB')
    c.saveState()
    c.setFillColorRGB(*PAPER)
    c.rect(0, 0, L(210), L(297), stroke=0, fill=1)
    c.restoreState()

    # --- le rive e l'acqua, a tutta larghezza
    ref.trama(c, 'terra', 9.6, 56.6, 190.8, ACQUA_BASSO - 56.6, seme=31)     # riva vicina
    guado(c, 9.6, ACQUA_BASSO, 190.8, ACQUA_ALTO - ACQUA_BASSO, seme=33)
    ref.trama(c, 'terra', 9.6, ACQUA_ALTO, 190.8, 287.4 - ACQUA_ALTO, seme=32)  # riva lontana, asciutta
    c.saveState()
    c.setStrokeColorRGB(*INK)
    c.setLineWidth(1.0)
    c.line(L(9), L(ACQUA_BASSO), L(201), L(ACQUA_BASSO))
    c.line(L(9), L(ACQUA_ALTO), L(201), L(ACQUA_ALTO))
    c.restoreState()

    # --- PARTENZA sulla riva vicina, fuori dall'acqua
    ref.rettangolo(c, 90.0, 62.0, 30.0, 10.0, fill=WHITE, lw=1.0)
    ref.sigla(c, COLONNA, 65.2, 'PARTENZA', 10, 'm')
    ref.sigla(c, 12.0, 67.0, 'RIVA VICINA: la vostra', 9, anchor='l', fondo=PAPER)

    # --- caselle 1-8 in fila nell'acqua, 9 sulla riva lontana asciutta
    for n in range(1, 9):
        moneta(c, COLONNA, 88.0 + (n - 1) * 21.0, n)
    moneta(c, COLONNA, 262.0, 9)
    ref.sigla(c, 124.0, 258.5, 'RIVA LONTANA: asciutta', 9, anchor='l', fondo=PAPER)

    # --- a sinistra: Veterani, Mazzieri davanti, esagoni della coppia (guida, gesto)
    ref.casella(c, 'nano', 40.0, 130.0, '')
    ref.sigla(c, 40.0, 123.4, 'Veterani', 9, 'm', fondo=None)
    ref.casella(c, 'brigante', 40.0, 176.0, '')
    ref.sigla(c, 40.0, 171.6, 'Mazzieri', 9, 'm', fondo=None)
    esagono(c, 80.0, 150.0, 'guida')
    esagono(c, 80.0, 128.0, 'gesto')
    ref.sigla(c, 80.0, 164.5, 'Harbek e Yrsa', 9, 'm', fondo=PAPER)
    ref.rettangolo(c, 57.0, 170.0, 14.0, 5.6, fill=WHITE, lw=0.6)    # conteggio a matita
    ref.scritta(c, 64.0, 178.4, 'briganti rimasti', 'EBG', 8, anchor='m', fondo=PAPER)

    # --- a destra: Balestrieri, Tagliaborse davanti, esagoni della coppia
    ref.casella(c, 'nano', 170.0, 130.0, '')
    ref.sigla(c, 170.0, 123.4, 'Balestrieri', 9, 'm', fondo=None)
    ref.casella(c, 'brigante', 170.0, 176.0, '')
    ref.sigla(c, 170.0, 171.6, 'Tagliaborse', 9, 'm', fondo=None)
    esagono(c, 130.0, 150.0, 'guida')
    esagono(c, 130.0, 128.0, 'gesto')
    ref.sigla(c, 130.0, 164.5, 'Dara e Nala', 9, 'm', fondo=PAPER)
    ref.rettangolo(c, 137.0, 170.0, 14.0, 5.6, fill=WHITE, lw=0.6)   # conteggio a matita
    ref.scritta(c, 144.0, 178.4, 'briganti rimasti', 'EBG', 8, anchor='m', fondo=PAPER)

    # --- sulla riva di sotto: vinci / perdi
    for y, lead, rest in ((70.0, 'VINCETE:', ' il carro arriva alla 9.'),
                          (64.0, 'PERDETE:', ' dopo il 4° round, non c\'è arrivato.'),
                          (58.0, 'PERDETE:', ' nessun soldato in piedi.')):
        w = ref.sigla(c, 124.0, y, lead, 9, anchor='l', fondo=PAPER)
        ref.scritta(c, 124.0 + w + 1.0, y, rest, 'EBG', 9, fondo=PAPER)

    # --- sulla riva di sopra: titolo e le due regole nuove
    ref.rettangolo(c, 9, 56, 192, 232, lw=1.2)
    ref.sigla(c, 13.0, 280.0, 'Il carro al guado', 15, anchor='l', fondo=PAPER)
    for y, lead, rest in ((280.0, 'Ogni round:', ' 1 per ogni reparto che non perde soldati.'),
                          (274.0, 'Se spingeva:', ' 2 caselle invece di 1.')):
        x = 124.0
        w = ref.sigla(c, x, y, lead, 9, anchor='l', fondo=PAPER)
        ref.scritta(c, x + w + 1.0, y, rest, 'EBG', 9, fondo=PAPER)

    # --- pannello sotto la cornice: sequenza su due righe, pista, legenda
    ref.sigla(c, 9.0, 50.0, "SEQUENZA DEL ROUND (ogni round, in quest'ordine)", 9, anchor='l')
    passi = ['1 · Il DM parla', '2 · Parlatene', '3 · Dite e scrivete', '4 · I gesti',
             '5 · Dadi rossi', '6 · Dadi bianchi', '7 · Scambio esagoni']
    for i, t in enumerate(passi):
        x = 9.0 + (i % 4) * 48.0
        y = 41.0 if i < 4 else 33.5
        ref.rettangolo(c, x, y, 46.0, 5.8, fill=WHITE, lw=0.6)
        ref.scritta(c, x + 1.6, y + 1.3, t, 'EBG', 9)
    # pista dei round 1-4 da segnare, nel posto libero della seconda riga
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
