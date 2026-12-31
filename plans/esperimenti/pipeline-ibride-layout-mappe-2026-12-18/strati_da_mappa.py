"""Strati sopra la mappa dipinta, tutti presi dal master a griglia (ADR-0186): griglia da 1,5 m marcata, contorno dei muri,
coordinate A-J / 1-13, chiavi d'area numerate, scala e bussola. La pittura sotto non si tocca.
La mappa ha NORD in basso (`@north S`): la riga 01 sta in alto, come nel render a pianta; la bussola lo dice.
Uso: strati_da_mappa.py DIPINTA.png MASTER.md USCITA.png [marcata|ciano|ap] [muri|muri:ALFA] [--json CONTRATTO.json]
"muri" = riempie le celle muro del JSON con la tessera CC0 castle_brick_07 (scripts/texture-cc0), distinta dal pavimento per materiale e non solo per tono.
"ap" = griglia come misurata sugli AP (misura_griglia_ap.py): linea scura neutra sottile, opacità bassa."""
import sys, re
sys.path.insert(0, "scripts")
from PIL import Image, ImageDraw, ImageFont
import render_map_svg as R
JSON = None
if "--json" in sys.argv:   # chiavi d'area dal contratto JSON (chiavi_da_json.py) invece dell'elenco scritto a mano
    i = sys.argv.index("--json"); JSON = sys.argv[i + 1]; del sys.argv[i:i + 2]
src, md, out = sys.argv[1:4]
STILE = sys.argv[4] if len(sys.argv) > 4 else "marcata"
C, RW = 10, 13
MURI = len(sys.argv) > 5 and sys.argv[5].startswith("muri")
MURI_ALFA = float(sys.argv[5].split(":")[1]) if MURI and ":" in sys.argv[5] else 1.0   # muri:0.4 = texture al 40% sul dipinto
CHIAVI = [  # (numero, colonna iniziale, colonna finale, riga, testo): dalla legenda del master (mappa S-2)
    (1, "D", "F", 2, "Ingresso sud D-F02 (androne D-F01)"),
    (2, "E", "F", 12, "Trono vuoto E-F12"),
    (3, "E", "E", 11, "Dove sedeva Belkram, E11"),
    (4, "J", "J", 11, "Dipinti Invisibili J11-J12"),
    (5, "B", "B", 7, "Macerie (terreno difficile) B07, H07, I11"),
]
if JSON:
    import json, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import chiavi_da_json
    CHIAVI = chiavi_da_json.chiavi(json.load(open(JSON, encoding="utf-8")))
txt = open(md, encoding="utf-8").read()
blocco = txt[txt.index("STANZA DELLA CORONA — 15 m"):]
righe = {}
for l in blocco.split("\n"):
    m = re.match(r"^(\d\d)\s+(.*)", l)
    if m and len(righe) < RW and int(m.group(1)) not in righe:
        c = R.parse_row_cells(m.group(2))
        if len(c) >= C: righe[int(m.group(1))] = c[:C]
assert len(righe) == RW, righe.keys()
MURO = "🏰"
im = Image.open(src).convert("RGBA"); w, h = im.size
cw, ch = w / C, h / RW
K = w / 768          # le larghezze dei tratti stanno in proporzione alla larghezza dell'immagine (768 px = 1)
def cx(c): return c * cw
def ry(n): return (n - 1) * ch              # riga 01 in alto (nord in basso)
def texture_muri(size):
    """Tessera CC0 Poly Haven del repo (scripts/texture-cc0/castle_brick_07.webp), ripetuta con una tessera larga 1,5 caselle, velata scura."""
    t = Image.open("scripts/texture-cc0/castle_brick_07.webp").convert("RGB")
    lato = round(cw * 1.5); t = t.resize((lato, lato), Image.LANCZOS)
    t = Image.blend(t, Image.new("RGB", t.size, (30, 26, 24)), 0.35)
    out = Image.new("RGB", size)
    for y in range(0, size[1], lato):
        for x in range(0, size[0], lato): out.paste(t, (x, y))
    return out.convert("RGBA")
ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
def tratto(p):
    if STILE == "ap":   # AP (RHoD): ~4 % della casella di larghezza, scuro neutro, opacità 0,10-0,15
        d.line(p, fill=(25, 20, 15, 34), width=round(3 * K))
    elif STILE == "ciano":   # colore che non sta nella pittura (pavimento giallo-oliva e blu-grigio, giunti scuri): nucleo ciano, contorno scuro
        d.line(p, fill=(10, 14, 18, 235), width=round(6 * K)); d.line(p, fill=(70, 225, 235, 235), width=round(3 * K))
    else:
        d.line(p, fill=(15, 8, 4, 235), width=round(5 * K)); d.line(p, fill=(255, 244, 205, 215), width=round(2 * K))
for c in range(C + 1):
    x = round(c * (w - 1) / C); tratto([(x, 0), (x, h)])
for r in range(RW + 1):
    y = round(r * (h - 1) / RW); tratto([(0, y), (w, y)])
def muro(r, c): return 1 <= r <= RW and 0 <= c < C and righe[r][c] == MURO
for r in range(1, RW + 1):
    for c in range(C):
        if not muro(r, c): continue
        x0, y0 = cx(c), ry(r)
        for (dr, dc, seg) in ((-1, 0, (x0, y0, x0 + cw, y0)), (1, 0, (x0, y0 + ch, x0 + cw, y0 + ch)),
                              (0, -1, (x0, y0, x0, y0 + ch)), (0, 1, (x0 + cw, y0, x0 + cw, y0 + ch))):
            if not muro(r + dr, c + dc) and 0 <= c + dc < C and 1 <= r + dr <= RW:
                d.line(seg, fill=(10, 5, 2, 255), width=round(9 * K))
if MURI:
    mk = Image.new("L", im.size, 0); dm = ImageDraw.Draw(mk)
    for r in range(1, RW + 1):
        for c in range(C):
            if muro(r, c): dm.rectangle([cx(c), ry(r), cx(c + 1) - 1, ry(r) + ch - 1], fill=255)
    tx = Image.blend(im, texture_muri(im.size), MURI_ALFA) if MURI_ALFA < 1 else texture_muri(im.size)
    im = Image.composite(tx, im, mk)
im = Image.alpha_composite(im, ov)
f = lambda s, b=True: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if b else ""), s)
M, B = 54, 200 + (50 if JSON else 0) + 28 * max(0, (len(CHIAVI) + 1) // 2 - 3)                                  # margine per le coordinate, fascia in basso per scala, bussola e chiavi
T = Image.new("RGB", (w + 2 * M, h + M + B), (236, 224, 196)); T.paste(im.convert("RGB"), (M, M))
d = ImageDraw.Draw(T)
for c in range(C):
    d.text((M + cx(c) + cw / 2, M / 2), "ABCDEFGHIJ"[c], font=f(26), fill=(30, 20, 10), anchor="mm")
for n in range(1, RW + 1):
    d.text((M / 2, M + ry(n) + ch / 2), "%02d" % n, font=f(20), fill=(30, 20, 10), anchor="mm")
for num, c0, c1, riga, _ in CHIAVI:
    x = M + "ABCDEFGHIJ".index(c0) * cw + 24; y = M + ry(riga) + 24     # angolo in alto a sinistra: non copre l'oggetto
    d.ellipse([x - 21, y - 21, x + 21, y + 21], fill=(250, 244, 220), outline=(15, 8, 4), width=4)
    d.text((x, y), str(num), font=f(26), fill=(15, 8, 4), anchor="mm")
y0 = M + h + 22
# scala: 3 quadretti = 4,5 m
d.rectangle([M, y0, M + 3 * cw, y0 + 14], outline=(15, 8, 4), fill=(250, 244, 220), width=3)
for i in range(3):
    if i % 2 == 0: d.rectangle([M + i * cw, y0, M + (i + 1) * cw, y0 + 14], fill=(15, 8, 4))
d.text((M, y0 + 22), "1 quadretto = 1,5 m (5 ft)  ·  barra = 4,5 m", font=f(18, False), fill=(30, 20, 10))
# bussola: nord in basso
bx, by = w + M - 70, y0 + 40
d.polygon([(bx, by + 38), (bx - 13, by), (bx + 13, by)], fill=(15, 8, 4)); d.line([(bx, by - 38), (bx, by)], fill=(15, 8, 4), width=4)
d.text((bx, by + 56), "N", font=f(24), fill=(15, 8, 4), anchor="mm")
# chiavi
for i, (num, _, _, _, t) in enumerate(CHIAVI):
    x = M + (i % 2) * (w // 2 + 10); y = y0 + 58 + (50 if JSON else 0) + (i // 2) * 28
    d.text((x, y), "%d  %s" % (num, t), font=f(17, False), fill=(30, 20, 10))
T.save(out); print(T.size)
