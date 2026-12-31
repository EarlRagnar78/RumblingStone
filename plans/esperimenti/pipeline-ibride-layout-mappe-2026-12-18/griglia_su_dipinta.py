"""Disegna la griglia da 1,5 m (5 piedi) dal contratto della mappa sopra la mappa dipinta (ADR-0186).
La griglia viene dal numero di caselle del JSON (qui 10 x 13), mai dalla pittura. Doppio tratto, scuro e chiaro,
perché si legga su pavimento chiaro e su zone scure. Uso: griglia_su_dipinta.py DIPINTA.png COLONNE RIGHE USCITA.png"""
import sys
from PIL import Image, ImageDraw
src, C, R, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
im = Image.open(src).convert("RGBA"); w, h = im.size
ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
for c in range(C + 1):
    x = round(c * (w - 1) / C)
    d.line([(x, 0), (x, h)], fill=(20, 12, 6, 200), width=3)
    d.line([(x, 0), (x, h)], fill=(250, 240, 215, 170), width=1)
for r in range(R + 1):
    y = round(r * (h - 1) / R)
    d.line([(0, y), (w, y)], fill=(20, 12, 6, 200), width=3)
    d.line([(0, y), (w, y)], fill=(250, 240, 215, 170), width=1)
Image.alpha_composite(im, ov).convert("RGB").save(out)
