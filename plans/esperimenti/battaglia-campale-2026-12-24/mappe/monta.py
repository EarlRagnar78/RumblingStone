#!/usr/bin/env python3
"""Monta il booklet delle mappe: indice e una mappa per pagina. Uso: python3 -I monta.py

Indice e numeri di pagina usano le stesse primitive e gli stessi font dei generatori
della cartella (genera-ponte.py): carta, inchiostro,
EB Garamond per il testo, Cinzel per i titoli. Il numero di pagina sta in un angolo
libero, ad almeno 6 mm dal bordo, e non tocca testo né disegni. Nessuna pagina viene
scalata: le misure in mm restano quelle dei sorgenti.
"""
import importlib.util
import os
import pymupdf
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm

QUI = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'genera-ponte.py')
_spec = importlib.util.spec_from_file_location('ref_scaramuccia', REF)
ref = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ref)  # registra EBG e CIN; dà PAPER, INK, FONTS, larg, scritta, sigla

MARGINE_NUMERO = 6 * mm   # distanza minima dal bordo del foglio
PT_NUMERO = 9             # corpo del numero di pagina, in punti
PAGINE = [  # (partita, che cos'è, file, pagina dalla 0)
    ('Scaramuccia al ponte del Salice', 'mappa', os.path.join(ref.USCITA, 'mappa-ponte-A4.pdf'), 0),
    ('Scaramuccia al ponte del Salice', 'segnalini', os.path.join(ref.USCITA, 'segnalini-ponte-A4.pdf'), 0),
    ('Battaglia media: il mulino e il granaio', 'mappa', os.path.join(ref.USCITA, 'mappa-battaglia-A4.pdf'), 0),
    ('Battaglia media: il duello', 'mappa a quadretti', os.path.join(ref.USCITA, 'mappa-duello-A4.pdf'), 0),
    ('Battaglia media', 'segnalini', os.path.join(ref.USCITA, 'segnalini-media-A4.pdf'), 0),
    ('Scaramuccia nuova: la scala nella roccia', 'mappa', os.path.join(ref.USCITA, 'mappa-A-scala-nella-roccia.pdf'), 0),
    ('Scaramuccia nuova: il carro al guado', 'mappa', os.path.join(ref.USCITA, 'mappa-B-carro-al-guado.pdf'), 0),
]


def indice(percorso):
    c = canvas.Canvas(percorso, pagesize=A4)
    c.setTitle('Le mappe delle scaramucce e della battaglia media')
    c.setAuthor('RumblingStone')
    # fondo color carta, come le mappe
    c.saveState()
    c.setFillColorRGB(*ref.PAPER)
    c.rect(0, 0, A4[0], A4[1], stroke=0, fill=1)
    c.restoreState()
    titolo = 'Le mappe delle scaramucce e della battaglia media'
    pt_titolo = 20
    while ref.larg(titolo, 'CIN', pt_titolo) > 170:
        pt_titolo -= 0.5
    y = 270
    ref.sigla(c, 20, y, titolo, pt=pt_titolo, anchor='l')
    y -= 14
    for riga in ('Stampate solo fronte, al 100% (non «adatta alla pagina»): i segnalini e i quadretti',
                 'hanno misure esatte. Il colore aiuta, il bianco e nero basta.',
                 'Alcune pagine sono in orizzontale. I segnalini si ritagliano.'):
        ref.scritta(c, 20, y, riga, 'EBG', 11)
        y -= 5.5
    y -= 8
    for n, (partita, cosa, _, _) in enumerate(PAGINE, start=2):
        ref.scritta(c, 20, y, f'{partita}: {cosa}', 'EBG', 11)
        ref.scritta(c, 190, y, f'pagina {n}', 'EBG', 11, anchor='r')
        y -= 8
    y -= 4
    ref.scritta(c, 20, y, 'La scala nella roccia e il carro al guado usano i segnalini della scaramuccia al ponte.', 'EBG', 11)
    c.showPage()
    c.save()


def _ostacoli(pagina):
    """Testo, disegni e immagini della pagina. Il fondo color carta, che copre tutto il foglio, non conta."""
    area_pagina = pagina.rect.width * pagina.rect.height
    ostacoli = [pymupdf.Rect(w[:4]) for w in pagina.get_text('words')]
    ostacoli += [d['rect'] for d in pagina.get_drawings() if d['rect'].get_area() < 0.95 * area_pagina]
    ostacoli += [pymupdf.Rect(i['bbox']) for i in pagina.get_image_info()]
    return ostacoli


def _posto_numero(pagina, testo, font_file):
    """Primo angolo libero, cercato con passo di 0,5 mm a partire da 6 mm dal bordo.
    Restituisce (rettangolo del numero, punto di inserimento della linea di base)."""
    font = pymupdf.Font(fontfile=font_file)
    lar = font.text_length(testo, fontsize=PT_NUMERO)
    alt = PT_NUMERO
    W, H = pagina.rect.width, pagina.rect.height
    ostacoli = _ostacoli(pagina)
    passo = 0.5 * mm
    dist_max = 16 * mm
    for ang in ('basso-destra', 'basso-sinistra', 'alto-destra', 'alto-sinistra'):
        d = MARGINE_NUMERO
        while d <= dist_max:
            x0 = W - d - lar if 'destra' in ang else d
            y1 = H - d if 'basso' in ang else d + alt   # linea di fondo del rettangolo
            y0 = y1 - alt
            r = pymupdf.Rect(x0, y0, x0 + lar, y1)
            if not any(r.intersects(o) for o in ostacoli):
                return r, (x0, y1 - 0.25 * alt)
            d += passo
    raise RuntimeError(f'nessun angolo libero per il numero {testo}')


def numera(libro, font_file):
    """Stampa il numero di ogni foglio (1 = indice) nell'angolo libero trovato da _posto_numero."""
    posti = []
    for i, pagina in enumerate(libro, start=1):
        testo = str(i)
        r, punto = _posto_numero(pagina, testo, font_file)
        pagina.insert_text(punto, testo, fontname='EBG', fontfile=font_file,
                           fontsize=PT_NUMERO, color=ref.INK)
        posti.append((r, pagina))
    return posti


def verifica(posti):
    """Dopo l'inserimento: il numero non tocca altro testo né disegni."""
    esito = []
    for i, (r, pagina) in enumerate(posti, start=1):
        altri = []
        for w in pagina.get_text('words'):
            wr = pymupdf.Rect(w[:4])
            proprio = abs(wr.x0 - r.x0) < 1 and abs(wr.y0 - r.y0) < 3
            if wr.intersects(r) and not proprio:
                altri.append(w[4])
        area_pagina = pagina.rect.width * pagina.rect.height
        disegni = [d['rect'] for d in pagina.get_drawings()
                   if d['rect'].get_area() < 0.95 * area_pagina and d['rect'].intersects(r)]
        esito.append((i, r, altri, len(disegni)))
    return esito


def monta():
    tmp = os.path.join(ref.USCITA, 'indice-mappe.pdf')
    indice(tmp)
    libro = pymupdf.open(tmp)
    for _, _, f, p in PAGINE:
        libro.insert_pdf(pymupdf.open(f), from_page=p, to_page=p)
    font_file = os.path.join(ref.FONTS, 'EBGaramond[wght].ttf')
    posti = numera(libro, font_file)
    for i, r, altri, disegni in verifica(posti):
        print(f'foglio {i}: numero a {r.x0 / mm:.1f}-{r.x1 / mm:.1f} mm (x), '
              f'{r.y0 / mm:.1f}-{r.y1 / mm:.1f} mm (y): testo toccato {altri or "nessuno"}, disegni toccati {disegni}')
    uscita = os.path.join(ref.USCITA, 'booklet-mappe.pdf')
    libro.save(uscita, garbage=3, deflate=True)
    print(uscita, libro.page_count, 'pagine')

monta()
