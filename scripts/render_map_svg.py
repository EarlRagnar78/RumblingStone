#!/usr/bin/env python3
"""
render_map_svg.py — render the campaign's emoji-grid tactical maps to SVG.

The revised maps of ARC-07/08/09 (files `*Ultra-Clear*.md`, `*MAPPE*.md`,
`SUPPLEMENTO-P1C-MAPPE-CAMPI-DROW-COMPLETO.md`, ...) share one format:
fenced code blocks whose rows start with a 2-digit row number followed by
emoji cells (with or without spaces). This script parses those grids and
emits print-quality SVG battlemaps in the "pergamena" (parchment) style:

  - procedurally textured terrain, merged into ORGANIC regions (traced cell
    contours smoothed by corner-cutting, so caves and coasts curve instead
    of stair-stepping);
  - inked hand-drawn boundaries, ambient-occlusion darkening beside walls,
    cast shadows of walls/structures, low-frequency tonal mottling that
    breaks texture repetition;
  - an ORIGINAL vector prop library (door, bed, crate, brazier, tree, …)
    drawn in-house — icons render as illustrated objects, not emoji;
  - VTT-style unit tokens, 1,5 m/quadretto grid, coordinates, scale bar,
    a compass rose (orientation) and a textured legend.

Optional `@`-directives inside the fenced block (after the grid) add a
professional overlay + an "INDICAZIONI" legend — orientation, movement
routes, numbered callouts and labelled zones (see parse_annotations):
    @north <deg|N|NE|E|SE|S|SW|W|NW>   where north points, clockwise from the top
    @path  <label> ; <c1 c2 c3 ...[ loop]> ; [#rrggbb]   movement route
    @mark  <n> ; <coord> ; <text>                        numbered callout
    @zone  <c1-c2> ; <text>                               labelled area
                                                          «Cono … N m» or «Linea … N m»
                                                          (1 square wide) draws a breath
                                                          from the only creature with @taglia
                                                          (if the text says «acido»: hatching
                                                          with drops, dashed border)
    @volo <c> ; <quota>                                  the creature there is airborne
    @tratto <etichetta> ; <col,riga> … ; #colore ; <col,riga targa> ; <testo>
                                                          a numbered leg of a route (decimals ok)
    @acido <c1-c2> ; <testo>                              acid streak on the squares of a line
    @soffio <c-c> ; <c1-c2> ; …                           an inclined cone: mouth between the
                                                          two cells, then the only squares hit
    @sale <c1[-c2]> ; N|S|E|O [; quota_da ; quota_a]   which way a stair climbs (not written)
    @veste <c1-c2> ; <glifo dei dati> ; <glifo disegnato>   la griglia dice le
           regole (camminamento percorribile), il disegno mostra il muro
    @porta <c> ; N|S|E|O                                  porta ferrata nel muro, su quel lato
    @ruolo <c1-c2> ; <tipo>                               tipo delle pedine (difensori e orda)
Coordinates use A1 labels (column letters + printed row number, e.g. "M6").
`scripts/compile_map_json.py` emits these directives from a JSON contract.

Everything is generated procedurally (SVG patterns + filters + in-house
symbols): no external image assets, no licensing constraints, and
byte-deterministic output (enforced by scripts/validate_maps.py in CI).

The markdown grid stays the MASTER (human-readable, diffable, table-usable);
the SVG is a generated artifact. Never hand-edit the SVG.

Usage:
    python3 scripts/render_map_svg.py <file.md> [...]      # render all maps
    python3 scripts/render_map_svg.py <file.md> --list     # list maps found
    python3 scripts/render_map_svg.py <file.md> -o DIR     # output directory
    python3 scripts/render_map_svg.py <file.md> --map 2    # only map #2

Default output: a `rendered/` directory next to the input file,
one `<input-stem>_mapN_<slug>.svg` per map. Pure Python 3, no dependencies.
"""
from __future__ import annotations

import argparse
import html
import functools
import base64
import json
import heapq
import bisect
import itertools
import math
import operator
import os
from itertools import accumulate, groupby
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dmcore import chiusure, legenda  # noqa: E402
from dmcore.testo import slug  # noqa: E402
from posa_etichette import Box, Etichetta, Ostacolo, Posa, area, conta  # noqa: E402
from posa_etichette import area as sovrapposta  # noqa: E402
from posa_etichette import taglia as taglia_box  # noqa: E402
from posa_etichette import colloca as posa  # noqa: E402
import rosa_venti  # noqa: E402


def nome_mappa(title: str) -> str:
    """Il pezzo di nome-file che identifica una mappa: 48 caratteri, ripiego «mappa».

    Sta qui e non in `dmcore.testo` perché è una convenzione di questa catena,
    non una regola di normalizzazione. `import_ultraclear`, `validate_maps` ed
    `export_uvtt` la leggono da qui per costruire lo stesso nome di questo
    modulo: se cambia, cambia in un punto.
    """
    return slug(title, max_len=48, ripiego="mappa")


CELL = 28          # px per grid square (1,5 m)
MARGIN = 46        # px around the grid for coordinates
LEGEND_ROW_H = 22  # px per legend row
MIN_WIDTH = 480    # px, so the legend never overflows on tiny maps

# I font dei volumi (ADR-0085): EB Garamond per il testo, Cinzel per tutto cio'
# che e' in grassetto. Viaggiano dentro l'SVG, in sottoinsieme, cosi' la mappa
# ha la stessa faccia su ogni macchina; Georgia resta come ripiego per chi
# apre un SVG generato prima dei sottoinsiemi.
FONT = "'EB Garamond', Georgia, 'DejaVu Serif', serif"
FONT_MAPPE = Path(__file__).resolve().parent / "fonts" / "mappe"


EMOJI_NOTO = Path(__file__).resolve().parent / "emoji-noto"

# Il tema «texture» (R4-bis di PIANO-RESA-E-ASSET): i terreni riempiti con le
# texture CC0 di Poly Haven (`build_texture_cc0.py`), velate del colore della
# pergamena. Una tessera copre CELLE_PER_TESSERA quadretti per lato. Gli SVG
# di questo tema vanno in `rendered-texture/`, accanto a `rendered/`.
TEXTURE_CC0 = Path(__file__).resolve().parent / "texture-cc0"
TEMI = ("pergamena", "texture", "pianta")
CELLE_PER_TESSERA = 2
VELATURA = 0.30    # opacità del colore del terreno sopra la texture: tarata dal DM
                   # il 2026-10-09 sulle texture vere (D16), fra 0,45 e 0,20
CARTELLA_TEMA = {"pergamena": "rendered", "texture": "rendered-texture", "pianta": "rendered-pianta"}
# Il modo stampa (`--stampa`, in `rendered-stampa-<tema>/`; ADR-0105, M7-H)
# vale per ogni tema. Una mappa grande stampata nel booklet si
# rimpicciolisce fino a 0,3 e le scritte scendono a 3 pt. Qui ogni scritta ha
# un corpo in punti, per una mappa stampata larga quanto la gabbia A4 del
# booklet (21 cm − 2,0 − 1,5 di margini = 17,5 cm), mai sotto i 7 pt della
# misura di stampa. Indicazioni e legenda vanno in un secondo SVG (`_legenda`)
# perché a 7 pt non entrano sotto la griglia senza che il foglio diventi più
# alto che largo e torni a rimpicciolirsi. Niente filtri: Typst li
# rasterizza a 288 dpi, sotto i 300 della misura.
LARGHEZZA_STAMPA_PT = 496.0


def cartella_stampa(tema: str) -> str:
    """La cartella del modo stampa di un tema: `rendered-stampa-pianta/`…"""
    return f"rendered-stampa-{tema}"



CORPO_STAMPA_PT = 7.4
# D24 di RESA-ASSET: sulle texture i glifi perdevano contrasto (mediana 7,9 →
# 4,5 misurata da misura_resa.py) e alcuni terreni si confondevano (⛰ e 🔳 a
# ΔE 1,2). Nel tema texture un alone del colore della carta sta sotto ogni
# glifo, tessera e segnalino, e un terreno può avere una velatura sua. I due
# numeri li trova `misura_resa.py tara` e stanno in texture-cc0/taratura.json,
# non qui: un dato per simbolo nel renderer sarebbe una legenda bis (ADR-0048).
TARATURA = TEXTURE_CC0 / "taratura.json"


def _taratura() -> dict:
    if not TARATURA.exists():
        return {}
    return json.loads(TARATURA.read_text(encoding="utf-8"))


def _velatura(simbolo: str) -> float:
    return _taratura().get("velatura_per_terreno", {}).get(simbolo, VELATURA)


def _alone() -> float:
    return _taratura().get("alone", 0.0)


def _texture_cc0() -> tuple[dict, dict[str, str]] | None:
    """(terreni → id, id → webp in base64), o None se le texture non ci sono."""
    indice = TEXTURE_CC0 / "indice.json"
    if not indice.exists():
        return None
    dati = json.loads(indice.read_text(encoding="utf-8"))
    immagini = {}
    for tid in dati.get("texture", {}):
        f = TEXTURE_CC0 / f"{tid}.webp"
        if f.exists():
            immagini[tid] = base64.b64encode(f.read_bytes()).decode("ascii")
    if not immagini:
        # l'indice senza tessere (il 2026-10-09 il .gitignore le escludeva):
        # il tema non c'è, e build_texture_cc0 --check lo dice
        return None
    return dati.get("terreni", {}), immagini


# Gli oggetti di scena del tema texture (R4-ter, D17): tessere webp rese dall'alto
# da modelli 3D CC0 (`build_oggetti_cc0.py`). Dove c'è la tessera prende il posto
# del glifo; dove non c'è, resta il glifo. Questi restano glifi sempre: il fuoco
# e gli effetti (non sono oggetti), i segnali (obiettivo, trappola, allarme,
# tesoro, zona di scontro), le creature (🌳 è un treant, 🐴 le cavalcature), le
# strutture in scala di mappa (torre, edificio, ponte), le scale e i buchi,
# l'affresco, la gru (D21). Le chiusure (porte, finestre, grate, sbarre)
# restano glifi perché ruotano con l'asse del muro (ADR-0083), e una tessera
# con la luce fissa non può ruotare. Il muretto 🧱 invece è un oggetto: ha due
# tessere, est-ovest e nord-sud, rese girando il modello (D21).
OGGETTI_CC0 = Path(__file__).resolve().parent / "oggetti-cc0"
RESTANO_GLIFI = legenda.senza_tessera_cc0()   # `render.tessera_cc0: false` in legend.yaml


def resta_glifo(simbolo: str) -> bool:
    """Se il simbolo resta un glifo anche nel tema texture."""
    return simbolo in RESTANO_GLIFI or chiusure.e_chiusura(simbolo)


#: Il glifo che resta sopra la tessera, ridotto: il braciere è un focolare di
#: pietre, e acceso lo dice la fiamma, che resta glifo come il fuoco (D22).
#: Il dato sta in legend.yaml (`render.sopra_la_tessera`), come vuole ADR-0048.
SOPRA_LA_TESSERA = legenda.sopra_la_tessera()
SUFFISSO_NS = "-ns"   # la tessera nord-sud di un oggetto orientabile (🧱, D21)


def _oggetti_cc0() -> tuple[dict[str, list[str]], dict[str, str], set[str]] | None:
    """(simbolo → tessere, tessera → webp in base64, tessere orientabili), o None."""
    indice = OGGETTI_CC0 / "indice.json"
    if not indice.exists():
        return None
    dati = json.loads(indice.read_text(encoding="utf-8"))
    immagini = {}
    for k in dati.get("tessere", {}):
        f = OGGETTI_CC0 / f"{k}.webp"
        if f.exists():
            immagini[k] = base64.b64encode(f.read_bytes()).decode("ascii")
    simboli = {s: [k for k in ks if k in immagini]
               for s, ks in dati.get("simboli", {}).items() if not resta_glifo(s)}
    simboli = {s: ks for s, ks in simboli.items() if ks}
    if not simboli:
        return None
    orientabili = {k for k in dati.get("orientabili", [])
                   if k in immagini and k + SUFFISSO_NS in immagini}
    return simboli, immagini, orientabili


def _tessera_oggetto(ogg, emoji: str, r: int, c: int, celle=None) -> str | None:
    """La tessera di un oggetto per questa cella, con la stessa scelta delle
    varianti. Un oggetto orientabile prende la tessera nord-sud quando ha più
    vicini uguali sopra e sotto che a destra e a sinistra (`celle(c, r)` dà il
    simbolo di una cella, o None fuori dalla griglia)."""
    if not ogg or emoji not in ogg[0]:
        return None
    ks = ogg[0][emoji]
    k = ks[(r * 7 + c * 13) % len(ks)]
    if k in ogg[2] and celle is not None:
        ew = sum(celle(c + d, r) == emoji for d in (-1, 1))
        ns = sum(celle(c, r + d) == emoji for d in (-1, 1))
        if ns > ew:
            k += SUFFISSO_NS
    return k


def _ambiente(annotazioni: list[str]) -> str | None:
    """L'ambiente di `@tipo <tipo> <ambiente>` (D18), o None."""
    for riga in annotazioni or []:
        parole = riga.strip().split()
        if parole and parole[0].lower() == "@tipo" and len(parole) > 2:
            return parole[2].lower()
    return None


def _pattern_texture(pid: str, simbolo: str, ambiente: str | None,
                     tex: tuple[dict, dict[str, str]] | None) -> tuple[str, str] | None:
    """(pattern con la texture, id della texture) per un terreno, o None."""
    if not tex:
        return None
    terreni, immagini = tex
    tid = terreni.get(f"{simbolo}@{ambiente}") or terreni.get(simbolo)
    if not tid or tid not in immagini:
        return None
    t = CELL * CELLE_PER_TESSERA
    corpo = (f'<image href="data:image/webp;base64,{immagini[tid]}" width="{t}" height="{t}" '
             f'preserveAspectRatio="none"/>'
             f'<rect width="{t}" height="{t}" fill="{SYMBOLS[simbolo]["fill"]}" '
             f'opacity="{_velatura(simbolo)}"/>')
    return _pattern(pid, t, corpo), tid


def _simbolo_noto(emoji: str) -> tuple[str, str] | None:
    """(id, <symbol>) dell'SVG Noto di un'emoji locale, o None se non c'e'.

    Il ripiego di ADR-0085: un simbolo che la legenda universale non conosce si
    disegna con l'immagine Noto (Apache-2.0, `scripts/emoji-noto/`) invece che
    con il font di sistema. Senza il file, resta il testo, come prima.
    """
    codice = "_".join(f"{ord(c):x}" for c in emoji if ord(c) != 0xFE0F)
    f = EMOJI_NOTO / f"emoji_u{codice}.svg"
    if not codice or not f.exists():
        return None
    svg = f.read_text(encoding="utf-8")
    m = re.search(r"<svg\b[^>]*>", svg)
    vb = re.search(r'viewBox="([^"]+)"', m.group(0)) if m else None
    if not m or not vb:
        return None
    corpo = svg[m.end():svg.rfind("</svg>")].replace("xlink:href=", "href=")
    pid = f"nt_{codice}"
    return pid, f'<symbol id="{pid}" viewBox="{vb.group(1)}">{corpo.strip()}</symbol>'


def _corpo_titolo(testo: str, spazio: float, corpo: float = 19.0) -> tuple[float, bool]:
    """Il corpo del titolo in Cinzel perche' entri in `spazio` px, e se serve
    comprimerlo (`textLength`) quando neanche a 11 px ci sta.

    Cinzel e' piu' largo del Georgia che c'era prima, e gia' con Georgia i
    titoli lunghi delle mappe strette uscivano dal foglio a destra. Le
    larghezze vengono dal font stesso (`copertura.json`, scritto da
    build_font_mappe.py); un carattere che il sottoinsieme non ha conta 0,7 em.
    Si stringe, non si allarga mai.
    """
    import json
    f = FONT_MAPPE / "copertura.json"
    if not f.exists():
        return corpo, False
    avanzi = json.loads(f.read_text(encoding="utf-8")).get("cinzel-700.woff2", {}).get("avanzi", {})
    em = sum(avanzi.get(str(ord(c)), 0.7) for c in testo)
    largo = em * corpo + 0.5 * len(testo)  # letter-spacing 0.5
    if largo <= spazio:
        return corpo, False
    adatto = math.floor((spazio - 0.5 * len(testo)) / em * 2) / 2 if em else corpo
    if adatto >= 11:
        return adatto, False
    return 11.0, True


@functools.lru_cache(maxsize=None)
def _avanzi(font: str) -> dict:
    f = FONT_MAPPE / "copertura.json"
    return json.loads(f.read_text(encoding="utf-8")).get(font, {}).get("avanzi", {}) if f.exists() else {}


def _largo(testo: str, corpo: float, font: str = "cinzel-700.woff2") -> float:
    """La larghezza del testo in px, dagli avanzi del font incorporato (il
    grassetto delle mappe è Cinzel, il resto EB Garamond)."""
    avanzi = _avanzi(font)
    return sum(avanzi.get(str(ord(c)), 0.7) for c in testo) * corpo


def _a_capo_px(testo: str, spazio: float, corpo: float, font: str) -> list[str]:
    """Come `_a_capo`, con la larghezza misurata invece che contata."""
    righe: list[str] = []
    for parola in testo.split(" "):
        if righe and _largo(f"{righe[-1]} {parola}", corpo, font) <= spazio:
            righe[-1] += f" {parola}"
        else:
            righe.append(parola)
    return righe or [""]


def _stile_font() -> str:
    """Lo <style> con i due font incorporati, o niente se i woff2 mancano."""
    import base64
    voci = (("ebgaramond-400.woff2", "EB Garamond", 400), ("cinzel-700.woff2", "Cinzel", 700))
    facce = []
    for nome, famiglia, peso in voci:
        f = FONT_MAPPE / nome
        if not f.exists():
            return ""
        dati = base64.b64encode(f.read_bytes()).decode("ascii")
        facce.append(f"@font-face{{font-family:'{famiglia}';font-weight:{peso};"
                     f"src:url(data:font/woff2;base64,{dati}) format('woff2')}}")
    return ("<style>" + "".join(facce)
            + "text[font-weight=\"bold\"]{font-family:Cinzel,'EB Garamond',Georgia,serif}"
            + "</style>")
PAPER = "#efe4c9"       # parchment base
PLATE = "#e6d9b8"       # map plate behind the grid
INK = "#3b2e1e"         # dark ink
INK_SOFT = "#7a6a50"    # faded ink

# ---------------------------------------------------------------------------
# Symbol table — la legenda universale del repo.
#
# ⚠️ NON si dichiara qui. Dal 2026-09-12 (ADR-0048) la fonte e' una sola,
# `scripts/legend.yaml`, e questo modulo la legge come tutti gli altri. Prima
# la stessa informazione viveva in cinque posti, e le due volte in cui erano
# divergiti era costato un ADR per volta (ADR-0042, ADR-0043).
#
# Per aggiungere o cambiare un simbolo: si modifica `scripts/legend.yaml` e si
# rigenera con `python3 scripts/build_legend.py`. Il gate
# `legend/single-source` boccia chi ridichiara un set proprio.
# ---------------------------------------------------------------------------
SYMBOLS: dict[str, dict] = dict(legenda.simboli())
DEFAULT_TERRAIN = {"mode": "fill", "fill": PAPER, "it": ""}

# walls, buildings, pillars and massifs cast a shadow and get the heavy
# ink outline (plus a light grid on top, so squares stay countable).
# Indicizzato per pattern e non per simbolo perche' e' cosi' che il ciclo di
# pittura lo interroga; il dato sta in `legend.yaml` come `render.heavy`.
HEAVY_PATS = set(legenda.pattern_pesanti())

# paint order: backgrounds first, solids last (small overlaps hide seams)
Z_ORDER = ["t_void", "t_grass", "t_veg", "t_sand", "t_earth", "t_cave", "t_floor", "t_lava",
           "t_lethal", "t_deep", "t_water", "t_shallow", "t_sewer", "t_forest", "t_mountain",
           "t_telo", "t_struct", "t_pillar", "t_wall"]

# ---------------------------------------------------------------------------
# Procedural texture patterns (pure SVG, deterministic — no external assets)
# ---------------------------------------------------------------------------


def _pattern(pid: str, tile: int, body: str) -> str:
    return (
        f'<pattern id="{pid}" width="{tile}" height="{tile}" '
        f'patternUnits="userSpaceOnUse">{body}</pattern>'
    )


def _canopy(cx: float, cy: float, r: float) -> str:
    return (
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#435f3c"/>'
        f'<circle cx="{cx - r * 0.28}" cy="{cy - r * 0.3}" r="{r * 0.62}" fill="#5d7f53"/>'
        f'<circle cx="{cx - r * 0.4}" cy="{cy - r * 0.45}" r="{r * 0.26}" fill="#6f9163"/>'
    )


PATTERNS: dict[str, str] = {
    "t_grass": _pattern("t_grass", 28,
        '<rect width="28" height="28" fill="#b3c489"/>'
        '<path d="M5 21q1.5-4 3-5M8 21q0-3 2-5M20 8q1.5-2.5 3-3.5" '
        'stroke="#94a76a" stroke-width="0.9" stroke-opacity="0.6" fill="none" stroke-linecap="round"/>'
        '<circle cx="14" cy="16" r="0.9" fill="#c5d29b"/>'
        '<circle cx="24" cy="24" r="0.8" fill="#c5d29b"/>'
        '<circle cx="4" cy="7" r="0.8" fill="#a3b573"/>'
        '<circle cx="25" cy="13" r="0.7" fill="#a3b573"/>'),
    "t_veg": _pattern("t_veg", 28,
        '<rect width="28" height="28" fill="#9db97b"/>'
        '<circle cx="7" cy="8" r="3.2" fill="#7d9c5e"/>'
        '<circle cx="9.5" cy="9.5" r="2.4" fill="#8fae6e"/>'
        '<circle cx="20" cy="20" r="3.6" fill="#7d9c5e"/>'
        '<circle cx="22.5" cy="18.5" r="2.6" fill="#8fae6e"/>'
        '<circle cx="24" cy="6" r="1" fill="#b9cf97"/>'
        '<circle cx="4" cy="23" r="1" fill="#b9cf97"/>'),
    "t_forest": _pattern("t_forest", 42,
        '<rect width="42" height="42" fill="#55754d"/>'
        + _canopy(10, 12, 9) + _canopy(30, 28, 10) + _canopy(34, 6, 7) + _canopy(6, 34, 7.5)),
    "t_earth": _pattern("t_earth", 28,
        '<rect width="28" height="28" fill="#b08d68"/>'
        '<circle cx="6" cy="6" r="1.1" fill="#93714e"/>'
        '<circle cx="18" cy="11" r="0.9" fill="#93714e"/>'
        '<circle cx="24" cy="22" r="1.2" fill="#93714e"/>'
        '<circle cx="9" cy="20" r="1" fill="#c8a87f"/>'
        '<circle cx="22" cy="4" r="0.8" fill="#c8a87f"/>'
        '<path d="M3 15q4-1.5 8 0" stroke="#a17d59" stroke-width="0.8" fill="none"/>'),
    "t_sand": _pattern("t_sand", 28,
        '<rect width="28" height="28" fill="#e4cf9c"/>'
        '<circle cx="5" cy="8" r="0.8" fill="#c8ad72"/>'
        '<circle cx="14" cy="4" r="0.7" fill="#c8ad72"/>'
        '<circle cx="23" cy="12" r="0.8" fill="#c8ad72"/>'
        '<circle cx="9" cy="19" r="0.7" fill="#c8ad72"/>'
        '<circle cx="20" cy="24" r="0.8" fill="#c8ad72"/>'
        '<circle cx="26" cy="26" r="0.6" fill="#f0e0b4"/>'
        '<circle cx="3" cy="25" r="0.6" fill="#f0e0b4"/>'),
    "t_lava": _pattern("t_lava", 28,
        '<rect width="28" height="28" fill="#d59650"/>'
        '<path d="M3 24l5-6 3 2 4-7M18 26l4-5 3 1" '
        'stroke="#9c5a2a" stroke-width="1" fill="none"/>'
        '<circle cx="8" cy="8" r="1.1" fill="#b3542c"/>'
        '<circle cx="21" cy="14" r="1" fill="#e8b070"/>'),
    "t_lethal": _pattern("t_lethal", 28,
        '<rect width="28" height="28" fill="#b94a3c"/>'
        '<path d="M-2 8L8-2M6 30L30 6M20 34L34 20" '
        'stroke="#93392e" stroke-width="2" stroke-opacity="0.7"/>'
        '<circle cx="14" cy="18" r="1" fill="#d9776a"/>'),
    "t_deep": _pattern("t_deep", 28,
        '<rect width="28" height="28" fill="#4c7ba3"/>'
        '<path d="M2 8q5-3 10 0t10 0" stroke="#6f9dc0" stroke-width="1.2" fill="none" stroke-linecap="round"/>'
        '<path d="M-4 20q5-3 10 0t10 0t10 0" stroke="#3c648c" stroke-width="1.2" fill="none" stroke-linecap="round"/>'),
    "t_water": _pattern("t_water", 28,
        '<rect width="28" height="28" fill="#6aa5c4"/>'
        '<path d="M2 9q5-3 10 0t10 0" stroke="#a5cede" stroke-width="1.2" fill="none" stroke-linecap="round"/>'
        '<path d="M-4 21q5-3 10 0t10 0t10 0" stroke="#4f86a6" stroke-width="1.1" fill="none" stroke-linecap="round"/>'),
    "t_struct": _pattern("t_struct", 28,
        '<rect width="28" height="28" fill="#6b5b47"/>'
        '<path d="M-2 6l8-8M-2 14l16-16M-2 22l24-24M6 30l24-24M14 30l16-16M22 30l8-8" '
        'stroke="#5a4b39" stroke-width="0.9"/>'
        '<path d="M0 14.5h28" stroke="#7d6c56" stroke-width="0.8"/>'),
    "t_dais": _pattern("t_dais", 28,
        '<rect width="28" height="28" fill="#b9a884"/>'
        '<rect x="2.5" y="2.5" width="23" height="23" fill="#c8b795" '
        'stroke="#9c8b6a" stroke-width="1.1"/>'
        '<path d="M2.5 25.5h23M25.5 2.5v23" stroke="#8b7a5c" stroke-width="1.4"/>'),
    "t_floor": _pattern("t_floor", 28,
        '<rect width="28" height="28" fill="#d8cdb4"/>'
        '<path d="M0 0.5h28M0 14.5h28M7 0.5v14M21 14.5v14" '
        'stroke="#b4a789" stroke-width="1"/>'
        '<circle cx="15" cy="8" r="2.4" fill="#cfc3a9" fill-opacity="0.6"/>'
        '<circle cx="6" cy="22" r="2" fill="#cfc3a9" fill-opacity="0.5"/>'),
    "t_wall": _pattern("t_wall", 28,
        '<rect width="28" height="28" fill="#3f3931"/>'
        '<path d="M-2 6l8-8M-2 14l16-16M-2 22l24-24M-2 30l32-32M6 30l24-24M14 30l16-16M22 30l8-8" '
        'stroke="#2b2620" stroke-width="1"/>'
        '<circle cx="8" cy="18" r="1" fill="#554d42"/>'
        '<circle cx="21" cy="7" r="0.9" fill="#554d42"/>'),
    "t_pillar": _pattern("t_pillar", 28,
        '<rect width="28" height="28" fill="#8a67b5"/>'
        '<path d="M9 0v28" stroke="#b697dd" stroke-width="3" stroke-opacity="0.7"/>'
        '<path d="M20 0v28" stroke="#6d4c96" stroke-width="3" stroke-opacity="0.5"/>'),
    # 🌫 l'aria dove non c'e' pavimento (RIPRESA-PR 4j-4, dal ramo della PR #42):
    # grigio-verde chiaro, due correnti e due punti di luce. Si dipinge per primo.
    "t_void": _pattern("t_void", 42,
        '<rect width="42" height="42" fill="#c9d2ce"/>'
        '<path d="M4 12q8-5 16 0t16 0" stroke="#dde5e1" stroke-width="2.2" fill="none" '
        'stroke-linecap="round" opacity="0.8"/>'
        '<path d="M-4 30q8-5 16 0t16 0t16 0" stroke="#b6c1bc" stroke-width="1.8" fill="none" '
        'stroke-linecap="round" opacity="0.7"/>'
        '<circle cx="33" cy="20" r="1" fill="#e8eeeb"/>'
        '<circle cx="9" cy="38" r="0.9" fill="#e8eeeb"/>'),
    "t_mountain": _pattern("t_mountain", 42,
        '<rect width="42" height="42" fill="#8d8271"/>'
        '<path d="M2 22L11 6l9 16z" fill="#a49a87"/>'
        '<path d="M11 6l9 16h-9z" fill="#6f6553"/>'
        '<path d="M2 22L11 6l9 16" stroke="#4a4237" stroke-width="1" fill="none"/>'
        '<path d="M20 40l8-14 8 14z" fill="#a49a87"/>'
        '<path d="M28 26l8 14h-8z" fill="#6f6553"/>'
        '<path d="M20 40l8-14 8 14" stroke="#4a4237" stroke-width="1" fill="none"/>'
        '<path d="M28 16l6-10 6 10z" fill="#9c9280"/>'
        '<path d="M34 6l6 10h-6z" fill="#776b58"/>'
        '<circle cx="7" cy="30" r="1" fill="#776b58"/>'
        '<circle cx="16" cy="36" r="0.9" fill="#a49a87"/>'),
    # V2-bis di PIANO-COLLAUDO-E-GENERAZIONE-MAPPE (D8, 2026-10-08): tre terreni
    # nuovi. Si aggiungono in coda e non toccano le mappe che non li usano.
    # 🟤 pavimento di caverna: roccia naturale, grigio-bruno, crepe irregolari.
    "t_cave": _pattern("t_cave", 28,
        '<rect width="28" height="28" fill="#9a8a76"/>'
        '<path d="M2 9l5 2 3-3 6 1M15 20l4-3 6 2M4 24l3-2" '
        'stroke="#7c6d5b" stroke-width="0.9" fill="none" stroke-linecap="round"/>'
        '<circle cx="21" cy="7" r="1.6" fill="#8a7b68"/>'
        '<circle cx="8" cy="17" r="1.2" fill="#ab9c88"/>'
        '<circle cx="24" cy="25" r="0.9" fill="#ab9c88"/>'),
    # 💧 acqua bassa o pozza: piu' chiara di 🌊, increspature corte.
    "t_shallow": _pattern("t_shallow", 28,
        '<rect width="28" height="28" fill="#9cc6d6"/>'
        '<path d="M3 8q3-2 6 0M15 16q3-2 6 0M5 23q3-2 6 0" '
        'stroke="#d3e8ef" stroke-width="1" fill="none" stroke-linecap="round"/>'
        '<circle cx="22" cy="6" r="0.8" fill="#7fb0c4"/>'),
    # 🫧 fogna o liquame: verde torbido con bolle.
    "t_sewer": _pattern("t_sewer", 28,
        '<rect width="28" height="28" fill="#6f7a4c"/>'
        '<path d="M-2 12q5-3 10 0t10 0t10 0" stroke="#5a6339" stroke-width="1.2" fill="none"/>'
        '<circle cx="7" cy="20" r="1.8" fill="none" stroke="#9aa66b" stroke-width="0.8"/>'
        '<circle cx="19" cy="6" r="1.3" fill="none" stroke="#9aa66b" stroke-width="0.8"/>'
        '<circle cx="22" cy="22" r="1" fill="none" stroke="#9aa66b" stroke-width="0.7"/>'),
    # 🎪 telo di tenda visto dall'alto (2026-10-21): pelle scura a teli cuciti,
    # le cuciture tratteggiate e un velo piu' chiaro a ogni secondo telo. Si
    # distingue da ⬛ (tratteggio diagonale della muratura) e da 🏰.
    "t_telo": _pattern("t_telo", 28,
        '<rect width="28" height="28" fill="#5e4b3b"/>'
        '<rect y="14" width="28" height="14" fill="#6a5644"/>'
        '<path d="M0 0.6h28M0 14.3h28" stroke="#3f3227" stroke-width="1.1"/>'
        '<path d="M0 2.4h28M0 16.1h28" stroke="#8a735c" stroke-width="0.7" '
        'stroke-dasharray="2 1.6"/>'
        '<circle cx="9" cy="8" r="1" fill="#544334"/>'
        '<circle cx="21" cy="22" r="0.9" fill="#776149"/>'),
}

# ---------------------------------------------------------------------------
# In-house illustrated prop library (original vector art, drawn for this
# repo following pro-cartography conventions: ink outline, muted palette,
# small highlight — inspired by the *conventions* of published AP maps,
# every path authored from scratch here).
# ---------------------------------------------------------------------------

_PK = "#2f2415"  # prop ink


def _symbol(pid: str, body: str) -> str:
    return f'<symbol id="{pid}" viewBox="0 0 28 28">{body}</symbol>'


PROPS: dict[str, str] = {
    "pr_door": _symbol("pr_door",
        f'<rect x="5" y="9.5" width="18" height="9" rx="1.4" fill="#8a6032" stroke="{_PK}" stroke-width="1.2"/>'
        '<path d="M9.5 9.5v9M14 9.5v9M18.5 9.5v9" stroke="#6e4b26" stroke-width="1"/>'
        f'<circle cx="7.2" cy="14" r="0.9" fill="{_PK}"/><circle cx="20.8" cy="14" r="0.9" fill="{_PK}"/>'),
    "pr_rocks": _symbol("pr_rocks",
        f'<path d="M5 16l3-5.5 5.5-1.5 3.5 4-1 5.5-7 2.5z" fill="#9b917f" stroke="{_PK}" stroke-width="1.1"/>'
        '<path d="M8 10.5l5.5-1.5 1 4.5-6.5 2z" fill="#b0a692"/>'
        f'<path d="M16 19l2-4.5 5-1 2.5 4-3 4.5h-4.5z" fill="#8a8071" stroke="{_PK}" stroke-width="1"/>'
        '<path d="M18 14.5l5-1 1.5 2.5-5.5 1z" fill="#a29885"/>'
        '<circle cx="12" cy="21.5" r="1" fill="#6f6552"/>'
        '<circle cx="20" cy="9" r="1.2" fill="#776b58"/>'),
    "pr_rocks_b": _symbol("pr_rocks_b",
        f'<path d="M11 8l5.5 1 2.5 5-2.5 5-6 .5-2.5-5z" fill="#948a77" stroke="{_PK}" stroke-width="1.1"/>'
        '<path d="M11 8l5.5 1 1 3.5-6 1z" fill="#aca28e"/>'
        f'<path d="M6 18.5l1.5-3.5 4-.5 1.5 3-1.5 3.5h-4z" fill="#8a8071" stroke="{_PK}" stroke-width="1"/>'
        '<path d="M7.5 15l4-.5 1 2-4.5 1z" fill="#a29885"/>'
        '<circle cx="19.5" cy="20.5" r="1.6" fill="#8a8071" stroke="#2f2415" stroke-width="0.8"/>'
        '<circle cx="6.5" cy="9.5" r="1" fill="#776b58"/>'),
    "pr_fire": _symbol("pr_fire",
        '<path d="M14 4c4 5 7 8 7 13a7 7 0 0 1-14 0c0-5 3-8 7-13z" fill="#e2762d" stroke="#8a3c14" stroke-width="1"/>'
        '<path d="M14 9c2.5 3.5 4.5 5.5 4.5 8.5a4.5 4.5 0 0 1-9 0c0-3 2-5 4.5-8.5z" fill="#f2a93b"/>'
        '<path d="M14 14c1.3 1.8 2.3 2.8 2.3 4.4a2.3 2.3 0 0 1-4.6 0c0-1.6 1-2.6 2.3-4.4z" fill="#f8d778"/>'),
    "pr_boom": _symbol("pr_boom",
        '<path d="M14 3l2.2 6 5-3.6-1.8 5.9 6.2.7-5.2 3.4 4 4.8-6-1.4.2 6.2-4.6-4.2-4.6 4.2.2-6.2-6 1.4 4-4.8-5.2-3.4 6.2-.7-1.8-5.9 5 3.6z" '
        'fill="#d9542f" stroke="#7e2810" stroke-width="1"/>'
        '<circle cx="14" cy="14" r="4.5" fill="#f2a93b"/><circle cx="14" cy="14" r="2.2" fill="#f8d778"/>'),
    "pr_skull": _symbol("pr_skull",
        f'<circle cx="14" cy="12.5" r="7" fill="#e8e2d2" stroke="{_PK}" stroke-width="1.1"/>'
        f'<rect x="10.5" y="17" width="7" height="5" rx="1.5" fill="#e8e2d2" stroke="{_PK}" stroke-width="1.1"/>'
        f'<circle cx="11.3" cy="12" r="1.8" fill="{_PK}"/><circle cx="16.7" cy="12" r="1.8" fill="{_PK}"/>'
        f'<path d="M14 14.2l-1.1 2.2h2.2z" fill="{_PK}"/>'
        f'<path d="M12.2 18.6v2.2M14 18.6v2.2M15.8 18.6v2.2" stroke="{_PK}" stroke-width="0.8"/>'),
    "pr_acido": _symbol("pr_acido",
        f'<path d="M14 3c3 0 3 4 6 4.5s6 1 5.5 4.5s-3 2.5-2.5 6s1 7-3 7s-3.5-3-6.5-2.5s-5 3-7.5.5'
        f's1-4.5-1.5-7s-3-6 .5-7.5s4 0 5.5-2.5S11.500 3 14 3Z" fill="#a7c957" stroke="{_PK}" '
        f'stroke-width="1.8" stroke-linejoin="round"/>'
        f'<circle cx="11" cy="12" r="3" fill="#f4f7e4" stroke="{_PK}" stroke-width="1"/>'
        f'<circle cx="17.5" cy="17" r="2.2" fill="#f4f7e4" stroke="{_PK}" stroke-width="1"/>'
        f'<circle cx="18" cy="10.5" r="1.3" fill="{_PK}"/>'
        f'<circle cx="11.5" cy="19.5" r="1.3" fill="{_PK}"/>'),
    "pr_pit": _symbol("pr_pit",
        '<ellipse cx="14" cy="14" rx="9.5" ry="7.5" fill="#141009" stroke="#4d4132" stroke-width="1.4"/>'
        '<ellipse cx="14" cy="12.6" rx="7" ry="5" fill="#000000" opacity="0.65"/>'
        '<path d="M6 16.5q4 4 12 2.7" stroke="#6a5c46" stroke-width="0.8" fill="none" opacity="0.7"/>'),
    "pr_tree": _symbol("pr_tree",
        '<circle cx="14" cy="14" r="9.2" fill="#4a6a42" stroke="#26331f" stroke-width="1.2"/>'
        '<circle cx="9" cy="10" r="4.2" fill="#567a4c"/>'
        '<circle cx="18.5" cy="10.5" r="3.6" fill="#516f47"/>'
        '<circle cx="19" cy="17.5" r="3.8" fill="#43603b"/>'
        '<circle cx="10.5" cy="18.5" r="4" fill="#47653f"/>'
        '<circle cx="14" cy="13" r="3.6" fill="#5d8153"/>'
        '<path d="M20.5 18.5A9.2 9.2 0 0 1 9.5 21.2" stroke="#33492d" stroke-width="1.6" fill="none" opacity="0.7"/>'
        '<circle cx="9.5" cy="9.5" r="1.6" fill="#6f9163"/>'
        '<circle cx="12.5" cy="11.5" r="1" fill="#6f9163"/>'),
    "pr_tree_b": _symbol("pr_tree_b",
        '<circle cx="14" cy="14" r="8.6" fill="#50704a" stroke="#26331f" stroke-width="1.2"/>'
        '<circle cx="17.5" cy="9.5" r="4" fill="#5d8153"/>'
        '<circle cx="9.5" cy="12" r="3.8" fill="#567a4c"/>'
        '<circle cx="16.5" cy="18" r="4.2" fill="#43603b"/>'
        '<circle cx="12" cy="16.5" r="3" fill="#4c6b44"/>'
        '<path d="M19.8 18.8A8.6 8.6 0 0 1 10.2 20.8" stroke="#33492d" stroke-width="1.5" fill="none" opacity="0.7"/>'
        '<circle cx="16.5" cy="8.5" r="1.5" fill="#75996a"/>'
        '<circle cx="10" cy="11" r="1" fill="#6f9163"/>'),
    "pr_star": _symbol("pr_star",
        '<path d="M14 4l2.6 6.6 7.1.5-5.5 4.5 1.8 6.9-6-3.9-6 3.9 1.8-6.9-5.5-4.5 7.1-.5z" '
        'fill="#e8b73a" stroke="#7e5b14" stroke-width="1.1"/>'),
    # torre tonda in piccolo, come sulla mappa: anello di muro merlato e chiocciola
    "pr_tower": _symbol("pr_tower",
        '<circle cx="15.5" cy="16" r="12.5" fill="#1a140a" opacity="0.45"/>'
        '<circle class="anello" cx="14" cy="14" r="12" fill="#a89c84" stroke="#1a140a" stroke-width="1.6"/>'
        + "".join(f'<rect class="merlo" x="23" y="12" width="4" height="4" transform="rotate({a} 14 14)" '
                  f'fill="#f1e8cc" stroke="#1a140a" stroke-width="0.9"/>' for a in range(0, 360, 36))
        + '<g class="chiocciola-mini"><circle cx="14" cy="14" r="6.5" fill="#f4ead0" stroke="#1a140a" stroke-width="1.2"/>'
        '<path d="M14 14V7.5A6.5 6.5 0 0 1 20.5 14Z" fill="#4f4636"/>'
        '<path d="M14 14H20.5M14 14L18.6 18.6M14 14V20.5M14 14L9.4 18.6M14 14H7.5M14 14L9.4 9.4" '
        'stroke="#1a140a" stroke-width="0.9"/><circle cx="14" cy="14" r="1.4" fill="#1a140a"/></g>'),
    "pr_urn": _symbol("pr_urn",
        '<path d="M11 6h6l-.8 2.6c2.6 1.2 4 3.2 4 6 0 4.2-2.6 7-6.2 7s-6.2-2.8-6.2-7c0-2.8 1.4-4.8 4-6z" '
        'fill="#b0703f" stroke="#5c3517" stroke-width="1.1"/>'
        '<path d="M11.5 8.4h5" stroke="#5c3517" stroke-width="0.8"/>'
        '<path d="M8.6 11.5q-2.4.6-1.6 2.6M19.4 11.5q2.4.6 1.6 2.6" stroke="#5c3517" stroke-width="1" fill="none"/>'
        '<path d="M11 11q-1.4 2.4 0 5.4" stroke="#d09a6a" stroke-width="0.9" fill="none"/>'),
    "pr_bell": _symbol("pr_bell",
        '<path d="M14 5c4 0 6 3 6 7 0 3 .8 4.6 2 5.6H6c1.2-1 2-2.6 2-5.6 0-4 2-7 6-7z" '
        'fill="#c9a13b" stroke="#6e5312" stroke-width="1.1"/>'
        '<circle cx="14" cy="20.4" r="1.7" fill="#6e5312"/>'
        '<circle cx="14" cy="4.6" r="1.3" fill="#6e5312"/>'
        '<path d="M10.5 8.5q-1.3 2-1.3 4.5" stroke="#e8cd7e" stroke-width="0.9" fill="none"/>'),
    "pr_gem": _symbol("pr_gem",
        '<path d="M9 8h10l4 5-9 11-9-11z" fill="#7fc4d8" stroke="#245a70" stroke-width="1.1"/>'
        '<path d="M9 8l5 5 5-5M4.9 13h18.2M14 13v11" stroke="#d9f0f7" stroke-width="0.9" fill="none"/>'),
    "pr_crown": _symbol("pr_crown",
        '<path d="M6 19v-9l4 3.4L14 7l4 6.4 4-3.4v9z" fill="#e8b73a" stroke="#7e5b14" stroke-width="1.1"/>'
        '<rect x="6" y="19" width="16" height="3" fill="#d3a127" stroke="#7e5b14" stroke-width="1"/>'
        '<circle cx="10" cy="20.5" r="0.9" fill="#a33434"/>'
        '<circle cx="14" cy="20.5" r="0.9" fill="#3d6a9e"/>'
        '<circle cx="18" cy="20.5" r="0.9" fill="#a33434"/>'),
    "pr_brazier": _symbol("pr_brazier",
        '<path d="M8 20l-3 6M20 20l3 6M14 22v5" stroke="#1a140a" stroke-width="2.4" stroke-linecap="round"/>'
        f'<circle cx="14" cy="15" r="9.5" fill="#3a2e20" stroke="{_PK}" stroke-width="1.6"/>'
        '<circle cx="14" cy="15" r="7" fill="#e2762d"/>'
        '<path d="M14 2c4 5 7 8 5.5 12.5c-1 3.5-3.500 5-5.500 5s-5-1.500-5.500-5C8 11 11 9 11 6c2 1 2.500 3 2.500 4C15 8 15 5 14 2Z" '
        'fill="#f8d24a" stroke="#8a3410" stroke-width="1.2"/>'),
    "pr_rack": _symbol("pr_rack",
        '<path d="M7 6v16M21 6v16" stroke="#6e4b26" stroke-width="2"/>'
        '<path d="M6 9.5h16" stroke="#8a6032" stroke-width="2.2"/>'
        '<path d="M11 8.5v13" stroke="#8f8574" stroke-width="1.4"/>'
        '<path d="M11 5.6l1.6 3.2h-3.2z" fill="#9aa0a6" stroke="#4c5257" stroke-width="0.7"/>'
        '<path d="M17 8.5v13" stroke="#8f8574" stroke-width="1.4"/>'
        '<path d="M17 9c3 .4 3.6 3 2.6 4.6L17 12.4z" fill="#9aa0a6" stroke="#4c5257" stroke-width="0.7"/>'),
    "pr_bed": _symbol("pr_bed",
        f'<rect x="7" y="4" width="14" height="20" rx="1.5" fill="#7a5a38" stroke="{_PK}" stroke-width="1.1"/>'
        '<rect x="8.4" y="5.4" width="11.2" height="17.2" rx="1" fill="#cbb894"/>'
        '<rect x="9.6" y="6.4" width="8.8" height="4.2" rx="1.6" fill="#efe6d0" stroke="#b3a78a" stroke-width="0.8"/>'
        '<path d="M8.4 12.5h11.2v8.1a1 1 0 0 1-1 1h-9.2a1 1 0 0 1-1-1z" fill="#96473a"/>'
        '<path d="M8.4 14.6h11.2" stroke="#7e392e" stroke-width="0.9"/>'),
    "pr_crate": _symbol("pr_crate",
        f'<rect x="6" y="6" width="16" height="16" fill="#a5814f" stroke="{_PK}" stroke-width="1.2"/>'
        '<rect x="8.2" y="8.2" width="11.6" height="11.6" fill="none" stroke="#7e5f36" stroke-width="1"/>'
        '<path d="M8.2 8.2l11.6 11.6M19.8 8.2L8.2 19.8" stroke="#7e5f36" stroke-width="1"/>'),
    "pr_horse": _symbol("pr_horse",
        f'<ellipse cx="14" cy="16" rx="4.4" ry="7.6" fill="#7a5a3a" stroke="{_PK}" stroke-width="1.1"/>'
        f'<ellipse cx="14" cy="6.4" rx="2.4" ry="3.4" fill="#6b4d30" stroke="{_PK}" stroke-width="1"/>'
        f'<path d="M12.8 3.8l.5-1.4M15.2 3.8l-.5-1.4" stroke="{_PK}" stroke-width="0.9"/>'
        '<path d="M14 9.5v3" stroke="#4f3a24" stroke-width="1.2"/>'
        f'<rect x="11.4" y="12.8" width="5.2" height="4.6" rx="1.2" fill="#8a3d2e" stroke="{_PK}" stroke-width="0.8"/>'
        '<path d="M14 17.8v5" stroke="#4f3a24" stroke-width="1.2"/>'
        '<path d="M14 23.5q.4 2.4-1 3.2" stroke="#4f3a24" stroke-width="1.2" fill="none"/>'),
    "pr_web": _symbol("pr_web",
        '<g stroke="#cfc8b6" stroke-width="0.9" fill="none" opacity="0.9">'
        '<path d="M4 4L24 6M4 4l18 10M4 4l10 18M4 4l2 20"/>'
        '<path d="M12 4a8 8 0 0 1-8 8M17 4a13 13 0 0 1-13 13M22 4A18 18 0 0 1 4 22"/>'
        '</g>'),
    "pr_ice": _symbol("pr_ice",
        '<g stroke="#8fc3d6" stroke-width="1.3" stroke-linecap="round" fill="none">'
        '<path d="M14 4v20M5.3 9l17.4 10M22.7 9L5.3 19"/>'
        '<path d="M11.6 6.4L14 8.8l2.4-2.4M16.4 21.6L14 19.2l-2.4 2.4"/>'
        '</g>'),
    "pr_bolt": _symbol("pr_bolt",
        '<path d="M16.5 3L8 15.5h4.5L11 25l9-13.5h-4.8z" fill="#f2c744" stroke="#8a6a10" stroke-width="1.1"/>'),
    "pr_portal": _symbol("pr_portal",
        '<circle cx="14" cy="14" r="9.6" fill="#79aec7" opacity="0.35"/>'
        '<path d="M14 4.4A9.6 9.6 0 1 1 4.4 14 7.4 7.4 0 1 0 11.8 6.6 5.2 5.2 0 1 1 6.6 11.8" '
        'fill="none" stroke="#2e6a8a" stroke-width="1.8" stroke-linecap="round"/>'),
    "pr_down": _symbol("pr_down",
        f'<path d="M14 6v11" stroke="{_PK}" stroke-width="2.4" stroke-linecap="round" opacity="0.6"/>'
        f'<path d="M8.5 13.5L14 21l5.5-7.5" fill="none" stroke="{_PK}" stroke-width="2.4" '
        'stroke-linecap="round" stroke-linejoin="round" opacity="0.6"/>'),
    "pr_temple": _symbol("pr_temple",
        f'<rect x="5" y="6" width="18" height="16" fill="#b3a689" stroke="{_PK}" stroke-width="1.2"/>'
        '<rect x="9" y="10" width="10" height="8" fill="#9c8f74" stroke="#6f6350" stroke-width="0.8"/>'
        '<g fill="#6f6350">'
        '<circle cx="7.4" cy="8" r="1"/><circle cx="11.8" cy="8" r="1"/>'
        '<circle cx="16.2" cy="8" r="1"/><circle cx="20.6" cy="8" r="1"/>'
        '<circle cx="7.4" cy="20" r="1"/><circle cx="11.8" cy="20" r="1"/>'
        '<circle cx="16.2" cy="20" r="1"/><circle cx="20.6" cy="20" r="1"/>'
        '<circle cx="7.4" cy="14" r="1"/><circle cx="20.6" cy="14" r="1"/>'
        '</g>'),
    "pr_volcano": _symbol("pr_volcano",
        f'<circle cx="14" cy="14" r="9.5" fill="#6b5344" stroke="{_PK}" stroke-width="1.2"/>'
        '<circle cx="14" cy="14" r="5" fill="#3a2a20"/>'
        '<circle cx="14" cy="14" r="3.2" fill="#d9542f"/>'
        '<circle cx="13.2" cy="13.2" r="1.5" fill="#f2a93b"/>'
        '<path d="M14 4.5v3M5 10l2.5 1.5M23 10l-2.5 1.5M6 20l2.6-1M22 20l-2.6-1" '
        'stroke="#8a6a52" stroke-width="1"/>'),
    "pr_statue": _symbol("pr_statue",
        f'<rect x="3" y="3" width="22" height="22" rx="1.5" fill="#d8d0bc" stroke="{_PK}" stroke-width="1.6"/>'
        '<rect x="6" y="6" width="16" height="16" fill="#b9b09b" stroke="#4a4438" stroke-width="0.8"/>'
        '<path d="M7.5 19.500c0-5 3-7.500 6.500-7.500s6.500 2.500 6.500 7.500z" fill="#6f675c" stroke="#1a140a" stroke-width="1"/>'
        '<circle cx="14" cy="10" r="3.600" fill="#8d8577" stroke="#1a140a" stroke-width="1"/>'
        '<path d="M10.800 7.800l.6-3 2.600 2 2.600-2 .6 3z" fill="#8d8577" stroke="#1a140a" stroke-width="0.8"/>'),
    "pr_bridge": _symbol("pr_bridge",
        f'<rect x="3" y="9" width="22" height="10" fill="#8a6a42" stroke="{_PK}" stroke-width="1.2"/>'
        '<path d="M7 9v10M11 9v10M15 9v10M19 9v10M23 9v10" stroke="#6e4b26" stroke-width="1"/>'
        '<path d="M3 9h22M3 19h22" stroke="#4f3a24" stroke-width="1.8"/>'),
    "pr_target": _symbol("pr_target",
        f'<circle cx="14" cy="14" r="10" fill="#f4ead0" stroke="{_PK}" stroke-width="1.6"/>'
        '<circle cx="14" cy="14" r="6.4" fill="none" stroke="#c0392b" stroke-width="3"/>'
        '<circle cx="14" cy="14" r="2.2" fill="#c0392b"/>'
        '<path d="M14 1.5v7M14 19.5v7M1.5 14h7M19.5 14h7" stroke="#1a140a" stroke-width="1.8"/>'),
    "pr_mural": _symbol("pr_mural",
        f'<rect x="5" y="7" width="18" height="14" fill="#c9a13b" stroke="{_PK}" stroke-width="1.1"/>'
        '<rect x="7.2" y="9.2" width="13.6" height="9.6" fill="#ded5c0"/>'
        '<path d="M8.5 16.5l3-3.5 2.5 2.5 3-4 3.5 5" stroke="#8a7350" stroke-width="1" fill="none"/>'
        '<circle cx="17.5" cy="11.5" r="1.2" fill="#d3a127"/>'),
    "pr_sparkle": _symbol("pr_sparkle",
        '<g fill="#e8c85a" stroke="#7e5b14" stroke-width="0.7">'
        '<path d="M11 5l1.5 4.5L17 11l-4.5 1.5L11 17l-1.5-4.5L5 11l4.5-1.5z"/>'
        '<path d="M20 4.5l.9 2.6 2.6.9-2.6.9-.9 2.6-.9-2.6-2.6-.9 2.6-.9z"/>'
        '<path d="M18 15l1 3 3 1-3 1-1 3-1-3-3-1 3-1z"/>'
        '</g>'),
    "pr_swords": _symbol("pr_swords",
        f'<path d="M7 5.8L21.4 20.2M21 5.8L6.6 20.2" stroke="{_PK}" stroke-width="3.8" stroke-linecap="round"/>'
        '<path d="M7 5.8L21.4 20.2M21 5.8L6.6 20.2" stroke="#b9bfc4" stroke-width="2.2" stroke-linecap="round"/>'
        '<path d="M6.2 10.4l4.2-4.2M17.6 6.2l4.2 4.2" stroke="#6e4b26" stroke-width="2"/>'
        '<circle cx="6.4" cy="5.2" r="1.4" fill="#6e4b26"/>'
        '<circle cx="21.6" cy="5.2" r="1.4" fill="#6e4b26"/>'),
    "pr_coffin": _symbol("pr_coffin",
        f'<path d="M10.5 4h7l3.5 6-2.5 14h-9L7 10z" fill="#7a5a38" stroke="{_PK}" stroke-width="1.1"/>'
        '<path d="M7.6 10.6h12.8" stroke="#4f3a24" stroke-width="0.9"/>'
        '<path d="M14 12.5v8M11.5 15.5h5" stroke="#4f3a24" stroke-width="1.1"/>'),
    "pr_barrel": _symbol("pr_barrel",
        f'<circle cx="14" cy="14" r="8.6" fill="#8a6a42" stroke="{_PK}" stroke-width="1.2"/>'
        '<circle cx="14" cy="14" r="5.6" fill="none" stroke="#6e4b26" stroke-width="1"/>'
        '<circle cx="14" cy="14" r="2" fill="#6e4b26"/>'
        '<path d="M14 5.4v17.2M5.4 14h17.2" stroke="#4f3a24" stroke-width="1" opacity="0.55"/>'),
    "pr_stairs": _symbol("pr_stairs",
        '<g stroke="#6f6552" stroke-width="0.6">'
        '<rect x="6" y="4.5" width="16" height="3.4" fill="#cbbfa4"/>'
        '<rect x="6" y="8.4" width="16" height="3.4" fill="#b8ab8f"/>'
        '<rect x="6" y="12.3" width="16" height="3.4" fill="#a4977c"/>'
        '<rect x="6" y="16.2" width="16" height="3.4" fill="#8f836a"/>'
        '<rect x="6" y="20.1" width="16" height="3.4" fill="#7a6f59"/>'
        '</g>'),
    "pr_bones": _symbol("pr_bones",
        f'<path d="M8.5 8.5L19.5 19.5M19.5 8.5L8.5 19.5" stroke="{_PK}" stroke-width="4" stroke-linecap="round"/>'
        '<path d="M8.5 8.5L19.5 19.5M19.5 8.5L8.5 19.5" stroke="#e8e2d2" stroke-width="2.4" stroke-linecap="round"/>'
        '<g fill="#e8e2d2" stroke="#2f2415" stroke-width="0.6">'
        '<circle cx="7.2" cy="9.4" r="1.5"/><circle cx="9.4" cy="7.2" r="1.5"/>'
        '<circle cx="20.8" cy="18.6" r="1.5"/><circle cx="18.6" cy="20.8" r="1.5"/>'
        '<circle cx="18.6" cy="7.2" r="1.5"/><circle cx="20.8" cy="9.4" r="1.5"/>'
        '<circle cx="9.4" cy="20.8" r="1.5"/><circle cx="7.2" cy="18.6" r="1.5"/>'
        '</g>'),
    "pr_mushrooms": _symbol("pr_mushrooms",
        '<rect x="9.2" y="13" width="2.6" height="7" rx="1.2" fill="#d9cfae" stroke="#8f8368" stroke-width="0.7"/>'
        f'<path d="M4.5 13.5q6-9 12 0z" fill="#b3543f" stroke="{_PK}" stroke-width="1"/>'
        '<circle cx="8" cy="10.8" r="0.9" fill="#e8dfc8"/>'
        '<circle cx="12" cy="10" r="0.8" fill="#e8dfc8"/>'
        '<circle cx="10.2" cy="12.4" r="0.7" fill="#e8dfc8"/>'
        '<rect x="18.4" y="16" width="2" height="4.8" rx="1" fill="#d9cfae" stroke="#8f8368" stroke-width="0.6"/>'
        f'<path d="M15.5 16.5q4-6 8 0z" fill="#c07a4a" stroke="{_PK}" stroke-width="0.9"/>'),
    "pr_candles": _symbol("pr_candles",
        '<ellipse cx="14" cy="21.5" rx="8" ry="2.4" fill="#d9cfae" stroke="#b3a78a" stroke-width="0.6"/>'
        '<g fill="#e8e2d2" stroke="#b3a78a" stroke-width="0.6">'
        '<rect x="8" y="12" width="2.6" height="8.5" rx="1"/>'
        '<rect x="12.8" y="9.5" width="2.6" height="11" rx="1"/>'
        '<rect x="17.6" y="13" width="2.6" height="7.5" rx="1"/>'
        '</g>'
        '<g fill="#f2a93b">'
        '<ellipse cx="9.3" cy="10.6" rx="1" ry="1.6"/>'
        '<ellipse cx="14.1" cy="8.1" rx="1" ry="1.6"/>'
        '<ellipse cx="18.9" cy="11.6" rx="1" ry="1.6"/>'
        '</g>'
        '<circle cx="14.1" cy="8.4" r="0.5" fill="#f8d778"/>'),
    "pr_bush": _symbol("pr_bush",
        '<g stroke="#7d9c5e" stroke-width="1.2" fill="none" stroke-linecap="round">'
        '<path d="M8 21q-1-5 0-9M10 21q0-6 2-9M12.5 21q1-5 3-8M17 21q0-5-1-8M19.5 21q1-4 2.5-7"/>'
        '</g>'
        '<g fill="#c9b45a">'
        '<ellipse cx="8" cy="11.5" rx="1" ry="1.8"/>'
        '<ellipse cx="12.3" cy="11.6" rx="1" ry="1.8"/>'
        '<ellipse cx="15.8" cy="12.8" rx="0.9" ry="1.6"/>'
        '<ellipse cx="22" cy="13.8" rx="0.9" ry="1.6"/>'
        '</g>'),
    "pr_tent": _symbol("pr_tent",
        '<path d="M6 7l8-2 8 2v14l-8 2-8-2z" fill="#a8965f"/>'
        '<path d="M14 5l8 2v14l-8 2z" fill="#8a7a50"/>'
        '<path d="M14 5v18" stroke="#6f6144" stroke-width="1.4"/>'
        f'<path d="M6 7l8-2 8 2v14l-8 2-8-2z" fill="none" stroke="{_PK}" stroke-width="1.1"/>'
        '<path d="M6 7L3.5 4.5M22 7l2.5-2.5M6 21l-2.5 2.5M22 21l2.5 2.5" stroke="#6f6144" stroke-width="0.8"/>'),
    "pr_crystal": _symbol("pr_crystal",
        '<ellipse cx="14" cy="21.5" rx="6.5" ry="2" fill="#6f5a94" opacity="0.6"/>'
        '<path d="M11 21L8 10l4-4 2 5z" fill="#9d7fd0" stroke="#4a3670" stroke-width="1"/>'
        '<path d="M15 21l-1-9 4-5 3 7z" fill="#b79ae0" stroke="#4a3670" stroke-width="1"/>'
        '<path d="M12 6.5l1.5 4M18 7l-1.5 4.5" stroke="#e2d4f4" stroke-width="0.8"/>'),
    "pr_table": _symbol("pr_table",
        f'<rect x="11.5" y="4.5" width="5" height="3" rx="1" fill="#6e4b26" stroke="{_PK}" stroke-width="0.8"/>'
        f'<rect x="11.5" y="20.5" width="5" height="3" rx="1" fill="#6e4b26" stroke="{_PK}" stroke-width="0.8"/>'
        f'<rect x="8" y="8.5" width="12" height="11" rx="1" fill="#8a6a42" stroke="{_PK}" stroke-width="1.1"/>'
        '<path d="M10 11h8M10 14h8M10 17h8" stroke="#6e4b26" stroke-width="0.7"/>'),
    "pr_lowwall": _symbol("pr_lowwall",
        f'<rect x="4" y="10" width="20" height="8" fill="#9c7a5a" stroke="{_PK}" stroke-width="1.2"/>'
        '<path d="M4 14h20M9 10v4M15 10v4M21 10v4M6 14v4M12 14v4M18 14v4" '
        'stroke="#6e4b3a" stroke-width="0.8"/>'),
    # --- V2-bis (D8, 2026-10-08): chiusure, passaggi fra livelli, detriti, arredi.
    # Disegnati in casa come gli altri (regola 5 della skill mapmaking).
    "pr_lockdoor": _symbol("pr_lockdoor",
        f'<rect x="5" y="9.5" width="18" height="9" rx="1.4" fill="#8a6032" stroke="{_PK}" stroke-width="1.2"/>'
        '<path d="M9.5 9.5v9M14 9.5v9M18.5 9.5v9" stroke="#6e4b26" stroke-width="1"/>'
        '<path d="M5 11.6h18M5 16.4h18" stroke="#3d3a36" stroke-width="1.5"/>'
        f'<rect x="19.6" y="3.8" width="5.6" height="4.6" rx="0.7" fill="#c9a13b" stroke="{_PK}" stroke-width="0.8"/>'
        f'<path d="M20.9 3.8v-1.2a1.5 1.5 0 0 1 3 0v1.2" stroke="{_PK}" stroke-width="0.9" fill="none"/>'
        f'<circle cx="22.4" cy="6.1" r="0.7" fill="{_PK}"/>'),
    "pr_secretdoor": _symbol("pr_secretdoor",
        f'<rect x="5" y="5" width="18" height="18" rx="2" fill="#f4ead0" stroke="{_PK}" stroke-width="1.6"/>'
        '<path d="M18 10.500c-2-2.200-8-2-8 1.200c0 3.500 8 1.800 8 5.200c0 3.200-6 3.400-8.200 1.200" '
        'stroke="#1a140a" stroke-width="2.600" fill="none" stroke-linecap="round"/>'),
    "pr_grate": _symbol("pr_grate",
        f'<rect x="4.5" y="8" width="19" height="12" fill="none" stroke="{_PK}" stroke-width="1.4"/>'
        '<path d="M8 8v12M11.5 8v12M15 8v12M18.5 8v12M4.5 12h19M4.5 16h19" '
        'stroke="#4a4540" stroke-width="1.1"/>'
        '<path d="M8 20v1.6M11.5 20v1.6M15 20v1.6M18.5 20v1.6" stroke="#4a4540" stroke-width="1.1"/>'),
    "pr_window": _symbol("pr_window",
        '<rect x="4" y="10" width="20" height="8" fill="#5d544a" stroke="#2f2415" stroke-width="1"/>'
        '<rect x="9" y="11.5" width="10" height="5" fill="#bfe0ea" stroke="#2f2415" stroke-width="0.9"/>'
        '<path d="M14 11.5v5M9 14h10" stroke="#2f2415" stroke-width="0.8"/>'),
    "pr_bars": _symbol("pr_bars",
        '<path d="M4 7h20M4 21h20" stroke="#3d3a36" stroke-width="1.6"/>'
        '<path d="M6.5 7v14M10.3 7v14M14 7v14M17.7 7v14M21.5 7v14" '
        'stroke="#5a5651" stroke-width="1.5" stroke-linecap="round"/>'),
    "pr_stairs_up": _symbol("pr_stairs_up",
        f'<rect x="5" y="5" width="18" height="18" fill="#cfc4ad" stroke="{_PK}" stroke-width="1"/>'
        '<path d="M5 9.5h18M5 14h18M5 18.5h18" stroke="#9c8f74" stroke-width="1"/>'
        f'<path d="M14 6.5l4.5 5h-3v6h-3v-6h-3z" fill="#f4ecd6" stroke="{_PK}" stroke-width="0.9"/>'),
    "pr_stairs_down": _symbol("pr_stairs_down",
        f'<rect x="5" y="5" width="18" height="18" fill="#8f8470" stroke="{_PK}" stroke-width="1"/>'
        '<path d="M5 9.5h18M5 14h18M5 18.5h18" stroke="#6b604d" stroke-width="1"/>'
        f'<path d="M14 21.5l4.5-5h-3v-6h-3v6h-3z" fill="#3a3329" stroke="#f4ecd6" stroke-width="0.9"/>'),
    "pr_trapdoor": _symbol("pr_trapdoor",
        '<rect x="5" y="5" width="18" height="18" fill="#2a221a"/>'
        f'<rect x="6.5" y="6.5" width="15" height="15" fill="#7a5a34" stroke="{_PK}" stroke-width="1"/>'
        '<path d="M6.5 11.5h15M6.5 16.5h15" stroke="#5c4223" stroke-width="0.8"/>'
        '<path d="M10 11l4 4.5 4-4.5" stroke="#f4ecd6" stroke-width="1.8" fill="none" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
        f'<circle cx="14" cy="19" r="1.3" fill="none" stroke="{_PK}" stroke-width="0.9"/>'),
    # --- R2 di PIANO-RESA-E-ASSET (2026-10-08): stalagmite e cristallo, dall'alto.
    "pr_stalagmite": _symbol("pr_stalagmite",
        f'<path d="M14 4.5l6.8 4.3 2 7.6-4.6 6.6-7.6.6-5.6-5.2 1-8z" fill="#9b917f" stroke="{_PK}" stroke-width="1.1"/>'
        '<path d="M14 8.2l4.2 2.8 1.2 4.8-2.9 4-4.8.4-3.4-3.3.6-5z" fill="#b0a692"/>'
        '<path d="M14 11.6l2 1.4.6 2.3-1.4 1.9-2.3.2-1.6-1.6.3-2.3z" fill="#cfc6b2"/>'
        '<circle cx="13.6" cy="14" r="0.9" fill="#ece5d5"/>'),
    "pr_crystal_giant": _symbol("pr_crystal_giant",
        f'<path d="M14 3l8.5 5v12L14 25l-8.5-5V8z" fill="#7fb0c4" stroke="{_PK}" stroke-width="1.2"/>'
        '<path d="M14 3l8.5 5L14 13 5.5 8z" fill="#bfe0ea"/>'
        '<path d="M14 13l8.5-5v12L14 25z" fill="#5f93a8"/>'
        '<path d="M14 13v12M5.5 8L14 13l8.5-5" stroke="#2f5a6b" stroke-width="0.8" fill="none"/>'
        '<path d="M9 7.6l2.4 1.4" stroke="#f2fafc" stroke-width="1.1" stroke-linecap="round"/>'),
    "pr_debris": _symbol("pr_debris",
        f'<path d="M4 9l11 3-0.6 2.2-11-3z" fill="#8a6032" stroke="{_PK}" stroke-width="0.9"/>'
        f'<path d="M12 20l10-6 1.2 1.9-10 6z" fill="#9c7444" stroke="{_PK}" stroke-width="0.9"/>'
        '<path d="M6 19l2-1.5M18 7l2.2 0.6M21 22l1.5 1" stroke="#5c4223" stroke-width="0.9"/>'
        '<circle cx="9" cy="15" r="1.2" fill="#8a8071"/>'
        '<circle cx="20" cy="10.5" r="1" fill="#8a8071"/>'),
    "pr_cabinet": _symbol("pr_cabinet",
        f'<rect x="6" y="5" width="16" height="18" rx="0.8" fill="#7a5530" stroke="{_PK}" stroke-width="1.2"/>'
        '<path d="M14 5v18M6 14h16" stroke="#5c3e1f" stroke-width="1"/>'
        f'<circle cx="12.5" cy="9.5" r="0.7" fill="{_PK}"/><circle cx="15.5" cy="9.5" r="0.7" fill="{_PK}"/>'),
    "pr_books": _symbol("pr_books",
        f'<rect x="4.5" y="6" width="19" height="16" fill="#6e4b26" stroke="{_PK}" stroke-width="1.1"/>'
        '<rect x="6" y="7.5" width="2.4" height="6" fill="#8b2f2f"/><rect x="8.8" y="7.5" width="2" height="6" fill="#2f5a8b"/>'
        '<rect x="11.2" y="7.5" width="2.6" height="6" fill="#c9a13b"/><rect x="14.2" y="7.5" width="2" height="6" fill="#3f6b3a"/>'
        '<rect x="6" y="15" width="2" height="5.5" fill="#2f5a8b"/><rect x="8.4" y="15" width="2.6" height="5.5" fill="#8b2f2f"/>'
        '<rect x="11.4" y="15" width="2.2" height="5.5" fill="#3f6b3a"/><rect x="14" y="15" width="2.6" height="5.5" fill="#c9a13b"/>'
        '<path d="M4.5 14h19" stroke="#2f2415" stroke-width="1"/>'),
    "pr_chest": _symbol("pr_chest",
        f'<rect x="7.5" y="9" width="13" height="10" rx="2.6" fill="#7a3f22" stroke="{_PK}" stroke-width="1.2"/>'
        '<path d="M7.5 12.5h13" stroke="#c9a13b" stroke-width="1.3"/>'
        '<path d="M5.6 13.5h1.9M20.5 13.5h1.9" stroke="#3d3a36" stroke-width="1.6" stroke-linecap="round"/>'
        f'<rect x="12.7" y="11.3" width="2.6" height="3.2" fill="#c9a13b" stroke="{_PK}" stroke-width="0.6"/>'),
    "pr_fountain": _symbol("pr_fountain",
        f'<circle cx="14" cy="14" r="10" fill="#b5ab98" stroke="{_PK}" stroke-width="1.2"/>'
        '<circle cx="14" cy="14" r="7.5" fill="#7fb0c4"/>'
        '<path d="M9 14q2.5-1.6 5 0t5 0" stroke="#d3e8ef" stroke-width="0.9" fill="none"/>'
        f'<circle cx="14" cy="14" r="2" fill="#b5ab98" stroke="{_PK}" stroke-width="0.8"/>'),
    "pr_anvil": _symbol("pr_anvil",
        f'<path d="M5 10h15q3 0 4 2.5h-6l-1.5 2.5v3h3v2.5H8.5V18h3v-3L10 12.5H5z" fill="#4d4a46" stroke="{_PK}" stroke-width="1"/>'
        '<path d="M6 10.8h13" stroke="#7a7570" stroke-width="0.8"/>'
        '<circle cx="22" cy="21" r="1.6" fill="#e2762d"/>'),
    "pr_alchemy": _symbol("pr_alchemy",
        f'<rect x="4.5" y="9" width="19" height="10" rx="1" fill="#8a6a42" stroke="{_PK}" stroke-width="1.1"/>'
        f'<path d="M8.5 10.5h3l-0.4 2.4 1.9 3.6h-6l1.9-3.6z" fill="#7fc49a" stroke="{_PK}" stroke-width="0.7"/>'
        f'<circle cx="17.5" cy="14" r="2.4" fill="#c27fd8" stroke="{_PK}" stroke-width="0.7"/>'
        f'<rect x="20.4" y="10.8" width="1.6" height="5" rx="0.6" fill="#e8b73a" stroke="{_PK}" stroke-width="0.5"/>'),
    "pr_altar": _symbol("pr_altar",
        f'<rect x="5" y="8" width="18" height="12" rx="0.8" fill="#bdb3a0" stroke="{_PK}" stroke-width="1.2"/>'
        '<rect x="5" y="8" width="18" height="3" fill="#8b2f2f"/>'
        f'<path d="M12 13h4v5h-4zM10.5 14.2h7" stroke="{_PK}" stroke-width="0.9" fill="#c9a13b"/>'),
    # gru da cantiere: castello, albero, braccio, carrucola, fune e gancio
    "pr_crane": _symbol("pr_crane",
        '<path d="M3 26h13M5 26l4.5-9M14 26l-4.500-9" stroke="#1a140a" stroke-width="1.8" fill="none"/>'
        '<path d="M9.500 25V4" stroke="#6e4b26" stroke-width="3" fill="none"/>'
        '<path d="M5 6.500L25 4.500M9.500 15L19 5" stroke="#6e4b26" stroke-width="2.200" fill="none"/>'
        '<rect x="2.500" y="6" width="4.500" height="4.500" fill="#1a140a"/>'
        '<circle cx="23.500" cy="6.500" r="2.800" fill="#f4ead0" stroke="#1a140a" stroke-width="1.400"/>'
        '<path d="M23.500 9.500v8.500" stroke="#1a140a" stroke-width="1.100"/>'
        '<path d="M23.500 18v3a2.800 2.800 0 1 1-4.500-2" stroke="#1a140a" stroke-width="1.800" fill="none"/>'),
}

# deterministic per-cell shape variants (breaks repetition in fields of the
# same prop: tree lines, rubble fields)
VARIANTS: dict[str, list[str]] = {
    "pr_tree": ["pr_tree", "pr_tree_b"],
    "pr_rocks": ["pr_rocks", "pr_rocks_b"],
}

EMOJI_RANGES = (
    (0x2600, 0x27BF),
    (0x2B00, 0x2BFF),
    (0x1F000, 0x1FAFF),
    (0xFE00, 0xFE0F),   # variation selectors (skipped, but recognised)
    (0x200D, 0x200D),   # ZWJ
)


def is_emoji_char(ch: str) -> bool:
    cp = ord(ch)
    return any(lo <= cp <= hi for lo, hi in EMOJI_RANGES)


ROW_RE = re.compile(r"^\s*(\d{1,3})(?:-(\d{1,3}))?\s")
TITLE_KEYWORDS = ("MAPPA", "MAP ", "CAMPO", "ARENA", "TORRE", "FASE", "GRID", "LIVELLO")


def parse_row_cells(text: str) -> list[str]:
    """Extract emoji cells from a row line (after the row number).

    Fidelity contract (PIANO-RENDER-MAPPE-FEDELTA-DETTAGLI F2): once cells have
    started, the scan STOPS at the first side-annotation — box drawing, a run of
    >=3 spaces, or ANY non-emoji character (arrows, accented prose, '=', digits).
    Emoji inside a side annotation must never become phantom cells.
    """
    cells: list[str] = []
    spaces = 0
    for ch in text:
        if ch in (" ", "\t"):
            spaces += 1
            if cells and spaces >= 3:  # >=3 spazi dopo le celle = annotazione
                break
            continue
        if ch in ("│", "|"):
            if cells and spaces >= 2:
                break  # pipe staccato dopo le celle = colonna annotazioni
            spaces = 0  # bordo-griglia legacy ("01 │ 🏰 …")
            continue
        spaces = 0
        cp = ord(ch)
        if 0x2500 <= cp <= 0x257F:  # box drawing — annotations, stop reading
            break
        if cp in (0xFE0F, 0x200D):  # modifier: belongs to previous cell
            continue
        if is_emoji_char(ch):
            cells.append(ch)
        elif cells:
            break  # qualunque altro carattere dopo le celle = annotazione
    return cells


def col_label(i: int) -> str:
    label = ""
    i += 1
    while i > 0:
        i, rem = divmod(i - 1, 26)
        label = chr(ord("A") + rem) + label
    return label


# ---------------------------------------------------------------------------
# Map annotations (compass, movement routes, numbered callouts, area zones)
#
# Optional `@`-directives placed inside the fenced block, after the grid.
# They are ignored by the grid parser (they never match ROW_RE) and let a
# map declare orientation, patrol movements, numbered references and zones —
# rendered as an overlay + an "INDICAZIONI" legend. Coordinates use the same
# A1 labels as the ruler (column letters + printed row number), e.g. "M6".
#
#   @north <deg|N|NE|E|SE|S|SW|W|NW>   where north points, clockwise from the top
#   @path  <label> ; <c1 c2 c3 ...[ loop]> ; [#rrggbb]
#   @mark  <n> ; <coord> ; <text>
#   @zone  <c1-c2> ; <text>            (c1 top-left, c2 bottom-right)
#   @nome  <emoji> ; <text>            legend name of a symbol on this map only
# ---------------------------------------------------------------------------
_COORD_RE = re.compile(r"^([A-Za-z]+)(\d{1,3})$")
_DIR_DEG = {"N": 0, "NE": 45, "E": 90, "SE": 135,
            "S": 180, "SW": 225, "W": 270, "NW": 315}


def col_index(label: str) -> int:
    x = 0
    for ch in label:
        if not ch.isalpha():
            break
        x = x * 26 + (ord(ch.upper()) - ord("A") + 1)
    return x - 1


def coord_to_cell(token: str):
    """'M6' -> (col_index, printed_row_number) or None."""
    m = _COORD_RE.match(token.strip())
    if not m:
        return None
    return col_index(m.group(1)), int(m.group(2))


_CHIAVE_AREA = re.compile(r"[A-Z]{1,2}\d{1,2}")


# lato dell'ingombro in quadretti per taglia 3.5 (Large, Huge, Gargantuan, Colossal)
LATO_TAGLIA = {"grande": 2, "enorme": 3, "mastodontica": 4, "colossale": 6}


def parse_annotations(raw_lines: list[str]) -> dict:
    ann = {"north": 0, "paths": [], "marks": [], "zones": [], "taglie": {}, "sale": [], "ambiente": _ambiente(raw_lines), "volo": {}, "tratti": [], "acidi": [], "fasce": [], "ruoli": [], "forze": [], "senza_conto": [], "composizioni": [],
           "livelli": [], "curve": [], "sezione": [], "punta": [], "impronte": [], "partenze": [],
           "fosse": [], "tronchi": [], "legati": [], "fuori_scala": False, "fazioni": False, "nomi_interi": False,
           "scritte": [],
           "salti": [], "archi": [], "continua": [],
           "torrette": [], "vuoti": [], "ponticelli": [], "porte": [], "nomi": {}, "soffio": None, "tavole": [], "tende": [], "dirupi": [], "crepe": [], "pedine": 0,
           # la scelta «@stile simboli» viaggia con la mappa: chi disegna la legge qui, non dalla variabile
           "simboli": STILE == "simboli" or any(_STILE_RE.match(str(a).strip()) for a in raw_lines)}
    for line in raw_lines:
        s = line.strip()
        if not s.startswith("@"):
            continue
        kind, _, rest = s[1:].partition(" ")
        kind = kind.lower()
        parts = [p.strip() for p in rest.split(";")]
        if kind == "tavola" and len(parts) >= 2 and re.fullmatch(r"\d+-\d+", parts[1]):
            r0, r1 = map(int, parts[1].split("-"))
            ann["tavole"].append({"nome": parts[0], "righe": (r0, r1), "testo": parts[2] if len(parts) > 2 else ""})
        if kind == "north":
            v = rest.strip().upper()
            if v in _DIR_DEG:
                ann["north"] = _DIR_DEG[v]
            else:
                try:
                    ann["north"] = float(v) % 360
                except ValueError:
                    pass
        elif kind == "path" and len(parts) >= 2:
            coords = [coord_to_cell(t) for t in parts[1].split() if t.lower() != "loop"]
            loop = "loop" in parts[1].lower().split()
            coords = [c for c in coords if c]
            if len(coords) >= 2:
                color = parts[2] if len(parts) >= 3 and parts[2].startswith("#") else "#c81d25"
                ann["paths"].append({"label": parts[0], "coords": coords,
                                     "loop": loop, "color": color})
        elif kind == "mark" and len(parts) >= 3:
            c = coord_to_cell(parts[1])
            if c:
                sigla = parts[3].strip().upper() if len(parts) >= 4 else ""
                capo = len(parts) >= 5 and parts[4].lower() == "capo"
                testo = parts[2]
                if sigla and not _SIGLA_RE.fullmatch(sigla):   # era un «;» dentro il testo
                    sigla, capo, testo = "", False, "; ".join(parts[2:])
                if eroe := _sigla_eroe(testo):      # il nome vale più della sigla scritta nel dato
                    sigla, capo = eroe, False
                voce = {"n": parts[0], "coord": c, "text": testo, "sigla": sigla, "capo": capo}
                if nome := _nome_capo(testo):       # un capo nominato si distingue, dal nome
                    voce.update(generale=nome, capo=True, sigla=sigla or _CAPI_NOMINATI[nome][0])
                ann["marks"].append(voce)
        elif kind == "sale" and len(parts) >= 2:
            # il verso di una scala detto dai dati senza scriverlo sulla mappa
            ends = [coord_to_cell(t) for t in parts[0].split("-")]
            verso = _PUNTI.get(parts[1].strip().lower(), parts[1].strip().upper())
            if all(ends) and verso in ("N", "S", "E", "O"):
                da, a = (q.removesuffix("m").strip() for q in (parts[2:4] + ["", ""])[:2])     # quote, facoltative
                ann["sale"].append({"a": ends[0], "b": ends[-1], "sale": verso, "da": da, "quota": a})
        elif kind == "porta" and len(parts) >= 2:
            c = coord_to_cell(parts[0])
            lato = _PUNTI.get(parts[1].lower(), parts[1].upper())
            if c and lato in ("N", "S", "E", "O"):
                ann["porte"].append({"coord": c, "lato": lato})
        elif kind == "ruolo" and len(parts) >= 2:
            # «@ruolo A4-D4 ; ingegnere»: il ruolo di quelle pedine, senza un richiamo per squadra
            ends = [coord_to_cell(t) for t in parts[0].split("-")]
            if all(ends) and parts[1].lower() in _VOCI_RUOLO:
                ann["ruoli"].append({"a": ends[0], "b": ends[-1], "ruolo": parts[1].lower()})
        elif kind == "punta" and len(parts) >= 2:
            # «@punta D10 ; K10 ; B1»: la balista in D10 tira verso K10, grande e con la sua sigla
            da, a = coord_to_cell(parts[0]), coord_to_cell(parts[1])
            if da and a and da != a:
                ann["punta"].append({"coord": da, "a": a, "sigla": parts[2] if len(parts) > 2 else ""})
        elif kind == "impronta" and len(parts) >= 2:
            # «@impronta K09-M11 ; Il drago cade qui»: dove atterrerà una creatura, non ancora lì
            ends = [coord_to_cell(t) for t in parts[0].split("-")]
            if all(ends):
                ann["impronte"].append({"a": ends[0], "b": ends[-1], "testo": parts[1]})
        elif kind in ("fossa", "tronco", "legati"):
            # «@fossa B4-C4 ; Fossa 1», «@tronco D3-H3 ; Pino», «@legati E5-G6» (massi tenuti dalle corde)
            ends = [coord_to_cell(t) for t in parts[0].split("-")]
            if all(ends):
                ann[{"fossa": "fosse", "tronco": "tronchi", "legati": "legati"}[kind]].append(
                    {"a": ends[0], "b": ends[-1], "testo": parts[1] if len(parts) > 1 else ""})
        elif kind == "fuori-scala":
            ann["fuori_scala"] = True
        elif kind == "fazioni":            # oro i nostri; il nemico nominato resta nero e rosso
            ann["fazioni"] = True
        elif kind == "nomi-interi":        # il segnalino dell'eroe porta il nome, non la sigla
            ann["nomi_interi"] = True
        elif kind == "scritta" and len(parts) >= 2:
            # «@scritta H1 ; LE MURA»: un nome grande sopra il disegno
            c = coord_to_cell(parts[0])
            if c:
                ann["scritte"].append({"coord": c, "testo": parts[1]})
        elif kind == "partenza" and coord_to_cell(parts[0]):
            # «@partenza L17»: da lì parte chi poi si sposta; il posto resta vuoto, tratteggiato
            ann["partenze"].append(coord_to_cell(parts[0]))
        elif kind == "composizione" and len(parts) == 2:
            # forma breve «@composizione area ; nome»: i segni parlano da soli, tacciono le «×N»
            ends = [coord_to_cell(t) for t in parts[0].split("-")]
            if all(ends):
                ann["composizioni"].append({"a": ends[0], "b": ends[-1], "titolo": parts[1], "voci": []})
        elif kind == "composizione" and len(parts) >= 4:
            # «@composizione W21-AD28 ; H21 ; B1 NORD ; 20 veterani ; 4 ingegnere»: chi sta in
            # quell'area, in un cartiglio con l'angolo nella casella data («10 - di scorta»: senza segno)
            ends = [coord_to_cell(t) for t in parts[0].split("-")]
            angolo = coord_to_cell(parts[1])
            voci = [re.fullmatch(r"(\d+)\s+(\S+)(?:\s+(.+))?", p) for p in parts[3:]]
            if all(ends) and angolo and all(v and (v[2] == "-" or v[2] in _NOMI_TRUPPA) for v in voci):
                ann["composizioni"].append({"a": ends[0], "b": ends[-1], "angolo": angolo, "titolo": parts[2],
                                            "voci": [(int(v[1]), v[2], v[3] or "") for v in voci]})
        elif kind == "forze" and len(parts) == 2 and parts[1] == "senza conto":
            # «@forze AF2-AI4 ; senza conto»: i numeri non sono ancora decisi, la targhetta dice solo il nome
            ends = [coord_to_cell(t) for t in parts[0].split("-")]
            if all(ends):
                ann["senza_conto"].append({"a": ends[0], "b": ends[-1]})
        elif kind == "forze" and len(parts) >= 2:
            # «@forze A9-C21 ; 50 worg»: quante creature stanno davvero in quell'area
            ends = [coord_to_cell(t) for t in parts[0].split("-")]
            nome = next((p[5:].strip() for p in parts[1:] if p.startswith("nome ")), "")
            parti = [re.fullmatch(r"(\d+)\s+(\S+)", p) for p in parts[1:] if not p.startswith("nome ")]
            if all(ends) and parti and all(parti) and all(m[2] == "-" or m[2] in _VOCI_RUOLO for m in parti):
                ann["forze"].append({"a": ends[0], "b": ends[-1], "nome": nome,
                                     "parti": [(int(m[1]), m[2]) for m in parti]})
        elif kind == "fascia" and len(parts) >= 2:
            # «@fascia 43-73 ; +80 m ; cortile esterno»: righe, quota del terreno, nome
            righe = [int(v) for v in re.findall(r"\d+", parts[0])]
            if righe and re.fullmatch(r"[+-]?\d+(?:,\d+)? m", parts[1]):
                ann["fasce"].append({"da": righe[0], "a": righe[-1], "quota": parts[1],
                                     "nome": parts[2] if len(parts) >= 3 else "",
                                     "margine": len(parts) >= 4 and parts[3].lower() == "margine"})
        elif kind == "salto" and len(parts) >= 2:
            # «@salto AD43 ; N»: su quel lato il piano cambia quota, col muro
            ends = [coord_to_cell(x) for x in parts[0].split("-")]
            lato = _PUNTI.get(parts[1].strip().lower(), parts[1].strip().upper())
            if all(ends) and lato in ("N", "S", "E", "O"):
                ann["salti"].append({"a": ends[0], "b": ends[-1], "lato": lato})
        elif kind == "torretta" and parts:
            # «@torretta AB43-AD45 ; ferrata S ; porta N»: torretta scalare e le sue porte
            ends = [coord_to_cell(x) for x in parts[0].split("-")]
            porte = [(m[0].lower(), m[1].upper()) for m in
                     (re.findall(r"(ferrata|rinforzata|porta)\s+([NSEOnseo])\b", x) for x in parts[1:]) for m in m]
            if all(ends):
                ann["torrette"].append({"a": ends[0], "b": ends[-1], "porte": porte})
        elif kind in ("vuoto", "ponticello") and parts:
            # «@vuoto AB46-AD46»: il camminamento è tagliato; «@ponticello AC46»: le tavole che si tolgono
            ends = [coord_to_cell(x) for x in parts[0].split("-")]
            if all(ends):
                ann["vuoti" if kind == "vuoto" else "ponticelli"].append({"a": ends[0], "b": ends[-1]})
        elif kind == "continua" and len(parts) >= 2:
            # «@continua A36-D36 ; S ; testo»: il disegno seguita oltre quel bordo
            ends = [coord_to_cell(x) for x in parts[0].split("-")]
            lato = _PUNTI.get(parts[1].strip().lower(), parts[1].strip().upper())
            if all(ends) and lato in ("N", "S"):
                ann["continua"].append({"a": ends[0], "b": ends[-1], "lato": lato,
                                        "testo": parts[2] if len(parts) >= 3 else ""})
        elif kind == "tenda" and parts:
            # «@tenda U22-V23»: una tenda vista dall'alto; chi sta dentro resta in vista
            ends = [coord_to_cell(x) for x in parts[0].split("-")]
            if all(ends):
                ann["tende"].append({"a": ends[0], "b": ends[-1]})
        elif kind == "crepe" and parts:
            # «@crepe CM55-CO64»: il muro lesionato che regge ancora
            ends = [coord_to_cell(x) for x in parts[0].split("-")]
            if all(ends):
                ann["crepe"].append({"a": ends[0], "b": ends[-1]})
        elif kind == "dirupo" and len(parts) >= 3:
            # «@dirupo A1-J40 ; E ; 40 m»: vuoto, col ciglio sul lato detto e la caduta scritta
            ends = [coord_to_cell(x) for x in parts[0].split("-")]
            lato = _PUNTI.get(parts[1].lower(), parts[1].upper())
            if all(ends) and lato in ("N", "S", "E", "O", "NS", "EO") and re.fullmatch(r"\d+(?:,\d+)? m", parts[2]):
                ann["dirupi"].append({"a": ends[0], "b": ends[-1], "lato": lato, "caduta": parts[2]})
        elif kind == "archi" and parts:
            # «@archi C8-C15»: la scala lì sta su arcate, e sotto si passa
            ends = [coord_to_cell(x) for x in parts[0].split("-")]
            if all(ends):
                ann["archi"].append({"a": ends[0], "b": ends[-1]})
        elif kind == "livello" and len(parts) >= 2:
            # «@livello AK60 ; +80 m»: l'indicatore di livello di un piano, nel punto detto
            c = coord_to_cell(parts[0])
            if c and re.fullmatch(r"[+-]?\d+(?:,\d+)? m", parts[1]):
                ann["livelli"].append({"coord": c, "quota": parts[1]})
        elif kind == "curva" and len(parts) >= 2:
            # «@curva +70 m ; A7 F8 X7 ; S»: la curva di livello per quelle caselle, i trattini verso
            # valle; con una casella sola resta il cartellino (il ripiano, senza linea)
            punti = [coord_to_cell(t) for t in parts[1].split()]
            valle = _PUNTI.get(parts[2].strip().lower(), parts[2].strip().upper()) if len(parts) > 2 else "S"
            if punti and all(punti) and valle in ("N", "S", "E", "O") and re.fullmatch(r"[+-]?\d+(?:,\d+)? m", parts[0]):
                ann["curve"].append({"quota": parts[0], "punti": punti, "valle": valle})
        elif kind == "sezione" and len(parts) >= 4:
            # «@sezione 43-69 ; +80 m ; cortile esterno ; suolo [; altezza]»: un pezzo del profilo
            # nord-sud. Tipi: suolo, opera, oltre (dietro il taglio), acqua, lontano
            righe = [int(v) for v in re.findall(r"\d+", parts[0])]
            quota = parts[1] if re.fullmatch(r"[+-]?\d+(?:,\d+)? m", parts[1]) else ""
            alta = parts[4].replace(",", ".") if len(parts) >= 5 else ""
            if righe and parts[3].lower() in ("suolo", "opera", "oltre", "acqua", "lontano", "rampa"):
                ann["sezione"].append({"da": righe[0], "a": righe[-1], "quota": quota, "nome": parts[2],
                                       "tipo": parts[3].lower(),
                                       "alta": float(alta) if re.fullmatch(r"\d+(?:\.\d+)?", alta) else 0.0})
        elif kind == "taglia" and len(parts) >= 2:
            c = coord_to_cell(parts[0])
            if c and parts[1].lower() in LATO_TAGLIA:
                ann["taglie"][c] = parts[1].lower()
        elif kind == "acido" and len(parts) >= 2:
            ends = [coord_to_cell(t) for t in parts[0].split("-")]
            if all(ends):
                ann["acidi"].append({"a": ends[0], "b": ends[-1], "text": "; ".join(parts[1:])})
        elif kind == "tratto" and len(parts) >= 4:
            # «@tratto 4 · quota ; col,riga col,riga ; #colore ; col,riga della targa ; testo»
            punto = re.compile(r"(\d+(?:\.\d+)?),(\d+(?:\.\d+)?)")
            punti = [(float(c), float(r)) for c, r in punto.findall(parts[1])]
            targa = punto.findall(parts[3])
            if punti and targa and re.fullmatch(r"#[0-9a-fA-F]{6}", parts[2]):
                ann["tratti"].append({"etichetta": parts[0], "punti": punti, "colore": parts[2],
                                      "targa": tuple(map(float, targa[0])), "text": "; ".join(parts[4:])})
        elif kind == "soffio" and len(parts) >= 2:
            # «@soffio T23-U23 ; P14-R14 ; …»: la bocca (in mezzo alle due caselle) e i quadretti presi,
            # quando il cono è inclinato e la sagoma in pianta non è il quarto di cerchio
            pezzi = [[coord_to_cell(t) for t in x.split("-")] for x in parts if x]
            if len(pezzi) >= 2 and all(all(q) for q in pezzi):
                ann["soffio"] = {"bocca": (pezzi[0][0], pezzi[0][-1]), "aree": [(q[0], q[-1]) for q in pezzi[1:]]}
        elif kind == "volo" and parts[0]:
            c = coord_to_cell(parts[0])     # la creatura di quel richiamo è in volo, alla quota detta
            if c:
                ann["volo"][c] = parts[1] if len(parts) >= 2 else ""
        elif kind == "pedine" and parts and parts[0].isdigit():
            # «@pedine 5»: nei reparti una pedina vale cinque creature
            ann["pedine"] = int(parts[0])
        elif kind == "nome" and len(parts) >= 2 and parts[0] and parts[1]:
            # senza U+FE0F, come le celle della griglia
            ann["nomi"][parts[0].replace("\ufe0f", "")] = parts[1]
        elif kind == "zone" and len(parts) >= 2:
            ends = parts[0].split("-")
            if len(ends) == 2:
                a, b = coord_to_cell(ends[0]), coord_to_cell(ends[1])
                if a and b:
                    # ultima parte facoltativa: la chiave d'area del testo, «C1»
                    # (ADR-0122, S2). Solo se ha la forma di una chiave: molte
                    # descrizioni hanno già un «;» nel testo.
                    codice = parts[-1].upper() if len(parts) >= 3 and _CHIAVE_AREA.fullmatch(parts[-1].upper()) else ""
                    # «intero»: anche ciò che sta dopo un «;», che l'etichetta non porta
                    intero = "; ".join(parts[1:-1] if codice else parts[1:])
                    # il nome si ferma al primo «;»: se era dentro una parentesi, la richiude
                    nome = parts[1] + ")" * max(0, parts[1].count("(") - parts[1].count(")"))
                    ann["zones"].append({"a": a, "b": b, "text": nome, "intero": intero,
                                         "codice": codice or None})
    _nomi_interi(ann)
    return ann


def extract_maps(md_text: str) -> list[dict]:
    """Find fenced code blocks with >=3 emoji grid rows.

    Title preference: the banner line inside the fence (between ═══ rules,
    e.g. "CAMPO DROW 1 - BURNING OPERATIONS BASE (...)"), then the nearest
    heading containing a map keyword, then the nearest heading.
    """
    maps: list[dict] = []
    lines = md_text.splitlines()
    headings: list[str] = []
    in_fence = False
    skip_next_block = False
    block: list[str] = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("```"):
            if in_fence:
                grid = None if skip_next_block else parse_block(block)
                if grid and len(grid["rows"]) >= 3:
                    grid["title"] = grid.pop("banner", "") or _pick_heading(headings) \
                        or f"Mappa {len(maps) + 1}"
                    maps.append(grid)
                block = []
                skip_next_block = False
            in_fence = not in_fence
            continue
        if in_fence:
            block.append(line)
        else:
            # F4: `<!-- render: none -->` immediately before a fence (blank
            # lines allowed) = schematic/non-grid map, deliberately NOT
            # rendered (hex, sections, strategic views).
            if re.search(r"render:\s*none", stripped, re.IGNORECASE):
                skip_next_block = True
            elif stripped:
                skip_next_block = False
                m = re.match(r"^#{1,4}\s+(.*)", stripped)
                if m:
                    headings.append(m.group(1).strip().rstrip("#").strip())
    return maps


def _pick_heading(headings: list[str]) -> str:
    for kw in TITLE_KEYWORDS:  # keyword priority, then nearest heading
        for h in reversed(headings[-4:]):
            if kw in h.upper():
                return h
    return headings[-1] if headings else ""


_DIMS_RE = re.compile(r"(\d{1,3})\s*col\w*\s*[×x]\s*(\d{1,3})\s*righe", re.IGNORECASE)


def _parse_local_legend(legend_text: str) -> dict[str, str]:
    """F3: 'LEGENDA · 🧲 pareti magnetiche · 🟡 altare …' → {emoji: descrizione}.

    Only single-emoji keys are mapped (composite keys like 🛡️🥋🔮 are skipped —
    each member is usually in SYMBOLS already). Gives local symbols a real
    description in the SVG legend instead of '(simbolo locale)'.
    """
    local: dict[str, str] = {}
    for frag in legend_text.split("·"):
        frag = frag.strip().lstrip("=").strip()
        if not frag:
            continue
        key = ""
        rest = frag
        while rest and (is_emoji_char(rest[0]) or ord(rest[0]) in (0xFE0F, 0x200D)):
            if ord(rest[0]) not in (0xFE0F, 0x200D):
                key += rest[0]
            rest = rest[1:]
        rest = rest.strip().lstrip("=").strip()
        if len(key) == 1 and rest and any(c.isalpha() for c in rest):
            local.setdefault(key, rest.rstrip(".·"))
    return local


def parse_block(block_lines: list[str]) -> dict | None:
    rows: dict[int, list[str]] = {}
    filled: set[int] = set()
    banner = ""
    annotations: list[str] = []
    legend_lines: list[str] = []
    in_legend = False
    declared: tuple[int, int] | None = None
    scale_m: float | None = None
    for line in block_lines:
        s = line.strip()
        if s.startswith("@"):
            annotations.append(s)
            continue
        if s.upper().startswith("LEGENDA"):
            in_legend = True
        if in_legend:
            if set(s) <= {"═", "─", "="} and s:
                in_legend = False
            else:
                legend_lines.append(s)
        if declared is None:
            dm = _DIMS_RE.search(s)
            if dm and not ROW_RE.match(line):
                declared = (int(dm.group(1)), int(dm.group(2)))
                sm = re.search(r"righe\s*·\s*([\d.,]+)\s*m", s, re.IGNORECASE)
                if sm:
                    try:
                        scale_m = float(sm.group(1).replace(",", "."))
                    except ValueError:
                        scale_m = None
        if not banner and s and not set(s) <= {"═", "─", "="} and not ROW_RE.match(line) \
                and 8 < len(s) < 120 \
                and not s.startswith(("COLONNE", "RIGHE", "-", "NOTA", "SCALA", "LEGENDA",
                                      "TOTALE", "DIMENSIONI", "TUTTO", "POSIZIONI", "@")) \
                and not any(c in s for c in "│└┘├┤┌┐↑↓←→") \
                and any(ch.isalpha() for ch in s):
            banner = s
        m = ROW_RE.match(line)
        if not m:
            continue
        cells = parse_row_cells(line[m.end():])
        if len(cells) >= 5:  # ignore stray numbered annotations
            n0 = int(m.group(1))
            n1 = int(m.group(2)) if m.group(2) else n0
            for n in range(n0, n1 + 1):
                # keep the widest reading if a row number repeats
                if n not in rows or len(cells) > len(rows[n]):
                    rows[n] = cells
                if n != n0:
                    filled.add(n)
    if not rows:
        return None
    # the source files skip rows identical to the previous one: fill the
    # gaps by repeating the last drawn row (marked gray in the output)
    nums = sorted(rows)
    for n in range(nums[0], nums[-1] + 1):
        if n not in rows:
            rows[n] = rows[max(k for k in rows if k < n)]
            filled.add(n)
    return {"rows": rows, "filled": filled, "banner": banner, "annotations": annotations,
            "local_legend": _parse_local_legend(" ".join(legend_lines)),
            "declared_dims": declared, "scale_m": scale_m}


# ---------------------------------------------------------------------------
# Rendering helpers
# ---------------------------------------------------------------------------


def _esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;")


def _n(v: float) -> str:
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return s if s else "0"


def _mix(hex_color: str, target: str, k: float) -> str:
    """Blend hex_color toward target (#rrggbb) by factor k in [0,1]."""
    a = [int(hex_color[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(target[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * k):02x}" for x, y in zip(a, b))


def _grad_id(color: str) -> str:
    return "g_" + color.lstrip("#")


def _unit_gradient(color: str) -> str:
    gid = _grad_id(color)
    return (
        f'<radialGradient id="{gid}" cx="0.35" cy="0.3" r="0.8">'
        f'<stop offset="0" stop-color="{_mix(color, "#ffffff", 0.45)}"/>'
        f'<stop offset="0.55" stop-color="{color}"/>'
        f'<stop offset="1" stop-color="{_mix(color, "#000000", 0.35)}"/>'
        f'</radialGradient>'
    )


def _legend_key(e: str) -> tuple:
    """Group the legend elegantly: terrains, then units, then objects,
    then local symbols — alphabetical inside each group."""
    spec = SYMBOLS.get(e)
    if spec is None:
        return (3, "", e)
    rank = {"fill": 0, "unit": 1}.get(spec["mode"], 2)
    return (rank, spec["it"], e)


def _resolve_bases(rows: dict[int, list[str]], n_cols: int) -> dict[int, list[str | None]]:
    """Per-cell terrain pattern id. Units/icons/unknown inherit the nearest
    terrain in their row (left first, then right); cells beyond the row's
    width stay None (bare parchment)."""
    row_nums = sorted(rows)
    base: dict[int, list[str | None]] = {}
    for rn in row_nums:
        cells = rows[rn]
        direct: list[str | None] = []
        for c in range(n_cols):
            e = cells[c] if c < len(cells) else None
            if e is None:
                direct.append(None)
                continue
            spec = SYMBOLS.get(e)
            if spec and spec["mode"] == "fill":
                direct.append(spec["pat"])
            else:
                direct.append("INHERIT")
        resolved: list[str | None] = list(direct)
        last: str | None = None
        for c in range(n_cols):  # left neighbor pass
            if direct[c] == "INHERIT":
                resolved[c] = last
            elif direct[c] is not None:
                last = direct[c]
        nxt: str | None = None
        for c in range(n_cols - 1, -1, -1):  # right neighbor fallback
            if direct[c] == "INHERIT":
                if resolved[c] is None:
                    resolved[c] = nxt
            elif direct[c] is not None:
                nxt = direct[c]
        _pedine_sul_terreno(cells, direct, resolved)
        base[rn] = resolved
    return base


def _fondo_rampe(base: dict, rampe: list, row_nums: list) -> None:
    """Una rampa addossata a un muro ha per fondo il pavimento da cui si sale,
    non il muro: se no il contorno della massa le disegna attorno sbaffi neri."""
    for rampa in rampe:
        for c, r in sorted(rampa["celle"]):
            if base[row_nums[r]][c] not in HEAVY_PATS:
                continue
            for dc, dr in _FUORI.values():
                c_, r_ = c + dc, r + dr
                while (c_, r_) in rampa["celle"]:
                    c_, r_ = c_ + dc, r_ + dr
                if 0 <= r_ < len(row_nums) and 0 <= c_ < len(base[row_nums[r_]]):
                    p = base[row_nums[r_]][c_]
                    if p is not None and p not in HEAVY_PATS:
                        base[row_nums[r]][c] = p
                        break


def _pedine_sul_terreno(cells: list, direct: list, resolved: list) -> None:
    """R-346: una fila di pedine chiusa a sinistra da un muro pieno (anche
    attraverso una scala) e a destra da terreno prende il terreno: il
    combattente non sta dentro la roccia. Fra due muri resta com'è."""
    for c, e in enumerate(cells[:len(resolved)]):
        if (SYMBOLS.get(e) or {}).get("mode") != "unit" or resolved[c] not in HEAVY_PATS:
            continue
        destra = next((d for d in direct[c + 1:] if d != "INHERIT"), None)
        if destra and destra not in HEAVY_PATS:
            resolved[c] = destra


def _trace_loops(cells: set[tuple[int, int]]) -> list[list[tuple[float, float]]]:
    """Trace the boundary of a set of (row, col) cells into closed loops of
    grid-corner points (x, y). Outer loops and holes are both returned; the
    even-odd fill rule sorts them out. Deterministic."""
    edges: dict[tuple[int, int], list[tuple[int, int]]] = {}

    def add(a: tuple[int, int], b: tuple[int, int]) -> None:
        edges.setdefault(a, []).append(b)

    for (r, c) in sorted(cells):
        if (r - 1, c) not in cells:
            add((c, r), (c + 1, r))
        if (r, c + 1) not in cells:
            add((c + 1, r), (c + 1, r + 1))
        if (r + 1, c) not in cells:
            add((c + 1, r + 1), (c, r + 1))
        if (r, c - 1) not in cells:
            add((c, r + 1), (c, r))

    loops: list[list[tuple[float, float]]] = []
    while edges:
        start = min(edges)
        pt = start
        prev_dir: tuple[int, int] | None = None
        loop: list[tuple[float, float]] = [pt]
        while True:
            outs = edges[pt]
            if len(outs) == 1 or prev_dir is None:
                nxt = sorted(outs)[0]
            else:
                # at pinch points prefer the sharpest right turn, keeping
                # touching loops separate (y grows downward: right = cw)
                px, py = prev_dir

                def turn(q: tuple[int, int]) -> float:
                    dx, dy = q[0] - pt[0], q[1] - pt[1]
                    return math.atan2(px * dy - py * dx, px * dx + py * dy)

                nxt = max(outs, key=lambda q: (turn(q), q))
            outs.remove(nxt)
            if not outs:
                del edges[pt]
            prev_dir = (nxt[0] - pt[0], nxt[1] - pt[1])
            pt = nxt
            if pt == start:
                break
            loop.append(pt)
        if len(loop) >= 4:
            loops.append(loop)
    return loops


def _dedup_collinear(pts: list[tuple[float, float]]) -> list[tuple[float, float]]:
    out: list[tuple[float, float]] = []
    n = len(pts)
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        if (p1[0] - p0[0]) * (p2[1] - p1[1]) != (p1[1] - p0[1]) * (p2[0] - p1[0]):
            out.append(p1)
    return out if len(out) >= 3 else pts


def _smooth_loop(pts: list[tuple[float, float]], cut: float = 0.35,
                 iters: int = 2) -> list[tuple[float, float]]:
    """Corner cutting with an absolute cut distance (grid units): straight
    runs stay straight, corners get a uniform hand-drawn rounding."""
    for _ in range(iters):
        out: list[tuple[float, float]] = []
        n = len(pts)
        for i in range(n):
            p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
            for q in (p0, p2):
                dx, dy = q[0] - p1[0], q[1] - p1[1]
                dist = math.hypot(dx, dy)
                if dist < 1e-9:
                    continue
                d = min(cut, dist * 0.45)
                out.append((p1[0] + dx / dist * d, p1[1] + dy / dist * d))
        pts = out
        cut *= 0.55
    return pts


def _region_path(cells: set[tuple[int, int]], ox: int, oy: int) -> str:
    """Organic path (with holes) for a set of cells, in px coordinates."""
    parts: list[str] = []
    for loop in _trace_loops(cells):
        sm = _smooth_loop(_dedup_collinear(loop))
        coords = [f"{_n(ox + x * CELL)} {_n(oy + y * CELL)}" for x, y in sm]
        parts.append("M" + "L".join(coords) + "Z")
    return "".join(parts)


def _arrowhead(x1: float, y1: float, x2: float, y2: float, color: str, size: float = 7.0) -> str:
    ang = math.atan2(y2 - y1, x2 - x1)
    a1 = ang + math.radians(150)
    a2 = ang - math.radians(150)
    p1 = (x2 + size * math.cos(a1), y2 + size * math.sin(a1))
    p2 = (x2 + size * math.cos(a2), y2 + size * math.sin(a2))
    return (f'<path d="M{_n(x2)} {_n(y2)}L{_n(p1[0])} {_n(p1[1])}'
            f'L{_n(p2[0])} {_n(p2[1])}Z" fill="{color}"/>')


_PARTICELLE = {"di", "della", "de", "del", "dei", "da"}


def _parole_nome(testo: str) -> list[str]:
    """Le parole del nome proprio: senza la descrizione fra parentesi o dopo «—»,
    senza particelle e numeri romani, solo lettere."""
    nome = re.split(r"\(|—", testo, maxsplit=1)[0]
    return [p for p in re.findall(r"[^\W\d_]+", nome)
            if p.lower() not in _PARTICELLE and not re.fullmatch(r"[IVXLC]+", p)]


def _sigla(testo: str) -> str:
    """La sigla di un'unità nominata (R-346), sempre di due lettere: le iniziali
    delle prime due parole del nome («Borin Giuraferro» → «BG»), o le prime due
    lettere se il nome è di una parola sola."""
    parole = _parole_nome(testo)
    if len(parole) >= 2:
        return (parole[0][0] + parole[1][0]).upper()
    return parole[0][:2].upper() if parole else ""


_SIGLA_RE = re.compile(r"[^\W\d_][^\W_]")


def _ripieghi(testo: str):
    """Le sigle di riserva, nell'ordine fisso in cui si provano: iniziale più una
    lettera della seconda parola, poi della prima, poi iniziale più cifra."""
    parole = _parole_nome(testo) or ["X"]
    testa = parole[0][0]
    for parola in parole[1:2] + parole[:1] + parole[2:]:
        for lettera in parola[1:]:
            yield (testa + lettera).upper()
    for cifra in "23456789":
        yield testa.upper() + cifra


def _assegna_sigle(marks: list[dict], riservate: "set | None" = None) -> dict:
    """{cella: sigla} per i segnalini nominati di una mappa: due lettere, tutte
    diverse fra loro e dalle `riservate`. Le dichiarate (valide) si servono per
    prime, le derivate dopo, nell'ordine dei mark: il risultato non cambia da
    un render all'altro."""
    prese = {r.upper() for r in (riservate or set())}
    dichiarata = {i: m["sigla"].upper() for i, m in enumerate(marks)
                  if _SIGLA_RE.fullmatch(m.get("sigla") or "")}
    esito: dict = {}
    for i in sorted(range(len(marks)), key=lambda i: i not in dichiarata):
        m = marks[i]
        if m.get("intero"):          # «@nomi-interi»: il nome per intero, senza ripieghi
            esito[m["coord"]] = m["sigla"]
            continue
        sigla = dichiarata.get(i) or _sigla(m["text"])
        if len(sigla) != 2 or sigla in prese:
            sigla = next(s for s in _ripieghi(m["text"]) if s not in prese)
        prese.add(sigla)
        esito[m["coord"]] = sigla
    return {m["coord"]: esito[m["coord"]] for m in marks}


def _forma_unita(emoji: str, cx: float, cy: float, rr: float, fill: str = "none") -> str:
    """La forma del segnalino per affiliazione (APP-6: la forma dice l'appartenenza,
    il colore la rafforza): PG e alleati cerchio, nemico e comandante rombo,
    incantatore triangolo, creatura evocata quadrato, creatura speciale esagono.
    Così si legge anche in bianco e nero."""
    attr = f'fill="{fill}" stroke="#241c10" stroke-width="1.6"'
    if emoji == "🟣":
        pts = [(cx + rr * 1.18 * dx, cy + rr * 1.18 * dy)
               for dx, dy in ((1, 0), (0.5, 0.87), (-0.5, 0.87), (-1, 0), (-0.5, -0.87), (0.5, -0.87))]
        return f'<polygon points="{" ".join(f"{_n(x)},{_n(y)}" for x, y in pts)}" {attr}/>'
    if emoji in ("🔴", "⚫"):
        pts = [(cx, cy - rr * 1.18), (cx + rr * 1.18, cy), (cx, cy + rr * 1.18), (cx - rr * 1.18, cy)]
        return f'<polygon points="{" ".join(f"{_n(x)},{_n(y)}" for x, y in pts)}" {attr}/>'
    if emoji == "🟡":
        pts = [(cx, cy - rr * 1.2), (cx + rr * 1.1, cy + rr * 0.8), (cx - rr * 1.1, cy + rr * 0.8)]
        return f'<polygon points="{" ".join(f"{_n(x)},{_n(y)}" for x, y in pts)}" {attr}/>'
    if emoji == "🟢":
        return (f'<rect x="{_n(cx - rr * 0.95)}" y="{_n(cy - rr * 0.95)}" width="{_n(rr * 1.9)}" '
                f'height="{_n(rr * 1.9)}" rx="2" {attr}/>')
    return f'<circle cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(rr)}" {attr}/>'


def _sigle_mappa(ann: dict, unita: set) -> dict:
    """Le sigle dei segnalini nominati (sigla dichiarata, su una cella con
    un'unità, o di una creatura che `@volo` tiene in aria). Le chiavi d'area
    delle zone non si riusano."""
    return _assegna_sigle([m for m in ann["marks"]
                           if (m.get("sigla") or m.get("capo")) and (m["coord"] in unita or m["coord"] in ann["volo"])],
                          {z["codice"] for z in ann["zones"] if z.get("codice")})


def _intervallo(z: dict) -> str:
    """«A1–B2», o «F9» se l'area è di una cella sola."""
    (ac, ar), (bc, br) = z["a"], z["b"]
    a, b = f"{col_label(ac)}{ar}", f"{col_label(bc)}{br}"
    return a if a == b else f"{a}–{b}"


def _senza_quota(testo: str, quota: str) -> str:
    """La scritta di un corpo che ha già il bollino non ripete la quota."""
    if not quota:
        return testo
    return re.sub(rf",?\s*(?:terrazza\s+)?(?:\b(?:a|alt[aoie])\s+)?{re.escape(quota)}(?!\d|,\d)", "", testo).strip()


_MERLATURA_RE = re.compile(r",?\s*merlatura a (?:nord|sud|est|ovest)\b", re.IGNORECASE)


def _senza_merlatura(testo: str) -> str:
    """«merlatura a sud» serve al disegno (il lato di fuori); ai due lati i merli ci sono, non si stampa."""
    return _MERLATURA_RE.sub("", testo)


def _testi_indicazioni(ann: dict, unita: "set | None" = None) -> list[str]:
    """Le righe delle INDICAZIONI, nell'ordine in cui si disegnano. Un mark
    su un'unità porta la sigla, che è la stessa scritta dentro il segnalino."""
    testi = []
    sigle = _sigle_mappa(ann, unita) if unita else {}
    for m in ann["marks"]:
        pos = f"{col_label(m['coord'][0])}{m['coord'][1]}"
        testo = m["text"]
        if m.get("generale") and "+" in testo:     # «capo + seguito»: sulla mappa c'è un segno solo
            testo += " · il segno è uno solo, per il capo"
        if m["coord"] in sigle:
            capo = ""
            if m.get("capo"):
                taglia = ann.get("taglie", {}).get(m["coord"])
                capo = f" — capo nemico{', ' + taglia.capitalize() if taglia else ''}"
            testi.append(f"{sigle[m['coord']]} · {pos} — {testo}{capo}")
        else:
            testi.append(f"{pos} — {testo}")
    for p in ann["paths"]:
        route = " → ".join(f"{col_label(c[0])}{c[1]}" for c in p["coords"])
        if p["loop"]:
            route += " → (loop)"
        testi.append(f"{p['label']}: {route}")
    testi += [f"{t['etichetta']} — {t['text']}" for t in ann.get("tratti", []) if t["text"]]
    testi += [a["text"] for a in ann.get("acidi", [])]
    testi += [f"{_intervallo(z)} — {_senza_merlatura(z['text'])}" for z in ann["zones"]]
    return testi


def _etichetta(emoji: str, local_legend: dict, nomi: "dict | None" = None) -> str:
    """Il nome di un simbolo nella LEGENDA. `@nome` vale per la sola mappa che
    lo dichiara e batte il nome universale: il disegno resta lo stesso."""
    if nomi and emoji in nomi:
        return nomi[emoji]
    spec = SYMBOLS.get(emoji)
    generica = spec["it"] if spec and spec["it"] else ""
    if generica.startswith("Obiettivo") and local_legend.get(emoji):   # la mappa dice che cosa è
        return local_legend[emoji].removesuffix(" LEGENDA")
    return generica or local_legend.get(emoji) or "(simbolo locale — vedi legenda del file sorgente)"


def _lettera_zona(i: int, zona: "dict | None" = None) -> str:
    """La lettera della zona `i` nel tema stampa: minuscola, per non
    confonderla con le colonne (A, B, … AA). Se `@zone` ha la terza parte,
    la zona porta la chiave d'area del testo, «C1» (ADR-0122, S2)."""
    if zona and zona.get("codice"):
        return zona["codice"]
    return chr(ord("a") + i) if i < 26 else f"z{i + 1}"


def _a_capo(testo: str, caratteri: float) -> list[str]:
    """Spezza `testo` in righe di al più `caratteri` caratteri, fra le parole."""
    righe: list[str] = []
    riga = ""
    for parola in testo.split(" "):
        if riga and len(riga) + 1 + len(parola) > caratteri:
            righe.append(riga)
            riga = parola
        else:
            riga = f"{riga} {parola}" if riga else parola
    return righe + [riga] if riga else righe or [""]


def _righe_zona(testo: str, x: float, y: float, sinistra: float, destra: float,
                basso: float) -> tuple[float, float, list[str]]:
    """(x, prima linea di base, righe) di un'etichetta di zona: a capo quando
    uscirebbe dalla griglia. 0,72 em a carattere sta sopra il massimo misurato
    col browser sulle etichette dei master in Cinzel grassetto (0,69)."""
    car = 10.5 * 0.72
    largo = destra - x - 3
    if len(testo) * car > largo:
        # vicino al bordo destro la colonna sarebbe troppo stretta: almeno 240 px,
        # o la parola più lunga, spostando l'ancora a sinistra
        largo = min(max(largo, 240, max(map(len, testo.split())) * car), destra - sinistra - 6)
    righe = _a_capo(testo, int(largo / car))
    x = max(sinistra + 3, min(x, destra - 3 - max(map(len, righe)) * car))
    return x, min(y, basso - 4 - 12 * (len(righe) - 1)), righe


def _testo_zona(righe: list[str], x: float, y: float) -> list[str]:
    """Il testo con l'alone color carta: muri e scarpe sono scuri."""
    return [f'<text x="{_n(x)}" y="{_n(y + 12 * i)}" font-size="10.5" font-weight="bold" '
            f'fill="#2c2313" stroke="{PAPER}" stroke-width="3" stroke-linejoin="round" '
            f'paint-order="stroke">{_esc(r)}</text>' for i, r in enumerate(righe)]


def _etichetta_zona(testo: str, x: float, y: float, sinistra: float, destra: float,
                    basso: float) -> list[str]:
    x, y, righe = _righe_zona(testo, x, y, sinistra, destra, basso)
    return _testo_zona(righe, x, y)


# --- R-346: le scritte che si posano da sole (temi a schermo) -----------------

_CAR_ZONA = 10.5 * 0.70     # larghezza stimata di un carattere dell'etichetta di zona
_PRIMO_RECT = re.compile(r'<rect x="([-\d.]+)" y="([-\d.]+)" width="([-\d.]+)" height="([-\d.]+)"')


_SOLO_SIMBOLO_RE = re.compile(r"chiocciola|scala chiusa|^balista\b", re.IGNORECASE)


_FERRO_RE = re.compile(r"^porta (di ferro|ferrata)\b", re.IGNORECASE)


def _porte_di_ferro(row_nums: list, ann: dict) -> set:
    return set().union(set(), *(_area_zona(z, row_nums[0]) for z in ann["zones"] if _FERRO_RE.match(z["text"])))


def _solo_simbolo(zona: dict) -> bool:
    """Balista, scala a chiocciola e porta di ferro si riconoscono dal disegno: in mappa niente scritta."""
    (ac, ar), (bc, br) = zona["a"], zona["b"]
    return (abs(bc - ac) + 1) * (abs(br - ar) + 1) <= 4 and bool(
        _SOLO_SIMBOLO_RE.search(zona["text"]) or _FERRO_RE.match(zona["text"]))


def _scritta_zona(testo: str, ancora: Box, ox: float, grid_w: float, basso: float,
                  lungo_muro: bool = False) -> Etichetta:
    """L'etichetta di zona con le sue forme: quella di oggi, poi più strette."""
    x, y, prima = _righe_zona(testo, ancora.x0 + 4, ancora.y0 + 13, ox, ox + grid_w, basso)
    varianti = [prima]
    for larga in (max(115, ancora.x1 - ancora.x0 - 10), 170, 115):
        righe = _a_capo(testo, int(larga / _CAR_ZONA))
        if righe not in varianti:
            varianti.append(righe)
    forme = [(max(_largo(t, 10.5) for t in r) + 6, 12 * len(r) + 2) for r in varianti]
    partenza = (x - 3, y - 10.5)
    verticali: set = set()
    # un piano stretto e lungo: il nome corre lungo il muro, non esce a fianco
    lungo = _largo(testo, 10.5) + 6
    if lungo_muro and forme[0][0] > ancora.x1 - ancora.x0 and lungo <= ancora.y1 - ancora.y0:
        varianti = [[testo]]
        forme = [(14.0, lungo)]
        partenza = ((ancora.x0 + ancora.x1) / 2 - 7, (ancora.y0 + ancora.y1 - lungo) / 2)
        verticali = {0}

    def disegna(box: Box, k: int) -> str:
        if k in verticali:
            cx, cy = (box.x0 + box.x1) / 2, (box.y0 + box.y1) / 2
            return (f'<rect x="{_n(box.x0)}" y="{_n(box.y0)}" width="{_n(box.x1 - box.x0)}" '
                    f'height="{_n(box.y1 - box.y0)}" rx="3" fill="{PAPER}" opacity="0.88"/>'
                    f'<g transform="rotate(-90 {_n(cx)} {_n(cy)})">'
                    + "".join(_testo_zona(varianti[k], cx - (lungo - 6) / 2, cy + 3.8)) + "</g>")
        return (f'<rect x="{_n(box.x0)}" y="{_n(box.y0)}" width="{_n(box.x1 - box.x0)}" '
                f'height="{_n(box.y1 - box.y0)}" rx="3" fill="{PAPER}" opacity="0.88"/>'
                + "".join(_testo_zona(varianti[k], box.x0 + 3, box.y0 + 10.5)))

    return Etichetta("zona", testo, ancora, forme, partenza, dentro=True,
                     dati={"disegna": disegna, "verticali": verticali})


_NOME_DI_TORRE_RE = re.compile(r"torre\b", re.IGNORECASE)


def _nome_sotto_la_torre(e: Etichetta) -> None:
    """Il nome di una torre sta fuori, sotto il suo piede: dentro ci sono baliste,
    scale e uomini. La regola è la stessa per tutte, così due torri gemelle
    vengono uguali."""
    torre = e.ancora
    w, h = e.forme[0]
    e.dentro = False
    e.partenza = ((torre.x0 + torre.x1 - w) / 2, torre.y1 + _SOTTO_LA_TORRE)
    e.dati["vieta"] = [torre]


def _scritta_mobile(tipo: str, testo: str, pezzo: str, box: Box,
                    ancora: "Box | None" = None, dentro: bool = False) -> Etichetta:
    """Un riquadro già disegnato in `box`: per spostarlo basta traslarlo."""
    def disegna(nuovo: Box, _k: int) -> str:
        dx, dy = nuovo.x0 - box.x0, nuovo.y0 - box.y0
        sposta = f' transform="translate({_n(dx)} {_n(dy)})"' if abs(dx) + abs(dy) > 0.05 else ""
        return f"<g{sposta}>{pezzo}</g>"

    return Etichetta(tipo, testo, ancora or box, [(box.x1 - box.x0, box.y1 - box.y0)],
                     (box.x0, box.y0), dentro=dentro, dati={"disegna": disegna})


def _riquadro(pezzo: str) -> Box:
    x, y, w, h = map(float, _PRIMO_RECT.search(pezzo).groups())
    return Box(x, y, x + w, y + h)


def _ostacoli_pedine_e_simboli(rows: dict, row_nums: list, ann: dict, capi: dict, sotto_il_capo: dict,
                               nominati: dict, assorbite: set, ox: float, oy: float) -> list:
    """Ciò che una scritta non deve coprire: i segnalini e i simboli di scena.
    Le masse di terreno (muri, pendio, scale, parapetti) non contano."""
    pozzi = {(z["a"][0], z["a"][1] - row_nums[0]) for z in ann["zones"]
             if z["a"] == z["b"] and z["text"].lower().startswith("pozzo")}
    scale = {(c, r) for r, rn in enumerate(row_nums) for c, e in enumerate(rows[rn]) if e == "🪜"}
    scalette = set().union(set(), *(k for k in _componenti(scale) if len(k) <= 2))
    esito = []
    torri = _torri(rows, row_nums, ann)

    def quadro(tipo, cx, cy, mezzo, oggetto=False):
        esito.append(Ostacolo(tipo, Box(cx - mezzo, cy - mezzo, cx + mezzo, cy + mezzo), oggetto))

    for r, rn in enumerate(row_nums):
        for c, emoji in enumerate(rows[rn]):
            if emoji is None or sotto_il_capo.get((c, rn)) == emoji or emoji.startswith("☁"):
                continue          # il cielo è fondo, non una cosa da non coprire
            spec = SYMBOLS.get(emoji)
            x, y = ox + c * CELL, oy + r * CELL
            cx, cy = x + CELL / 2, y + CELL / 2
            if emoji == "🎯":
                dx, dy = _rientro(c, r, torri)
                cx, cy = cx + dx, cy + dy
            elif spec and spec["mode"] == "unit" and (c, rn) not in capi:
                dx, dy = _dentro(c, r, torri)
                cx, cy = cx + dx, cy + dy
            if (c, rn) in capi:
                lato = capi[(c, rn)]
                if lato > 1:
                    esito.append(Ostacolo("segnalino", Box(x, y, x + lato * CELL, y + lato * CELL)))
                else:
                    quadro("segnalino", cx, cy, CELL * 0.62)
            elif spec and spec["mode"] == "unit":
                quadro("segnalino", cx, cy, CELL * 0.43 + 3 if (c, rn) in nominati else CELL * 0.37)
            elif (c, r) in pozzi and emoji == "🟦":
                quadro("simbolo", cx, cy, CELL * 0.62)
            elif (c, r) in scalette:
                quadro("simbolo", cx, cy, CELL * 0.4)
            elif spec is None or spec["mode"] == "icon":
                if emoji in ("🪜", "🧱") or (emoji in ("🪨", "🗼") and (c, r) in assorbite):
                    continue
                scala = SCALA_GLIFO.get((spec or {}).get("prop"), 1)
                quadro("simbolo", cx, cy, CELL * 0.4 * scala, True)
    return esito


def _emetti_scritte(scritte: list, pose: list) -> list[str]:
    """Prima le linee di richiamo, poi le scritte al loro posto."""
    esito = []
    for p in pose:
        if p.richiamo:
            (ax, ay), (bx, by) = p.richiamo
            linea = f'M{_n(ax)} {_n(ay)}L{_n(bx)} {_n(by)}'
            esito.append(f'<g class="richiamo"><path d="{linea}" stroke="{PAPER}" stroke-width="3.6" '
                         f'fill="none"/><path d="{linea}" stroke="#1a140a" stroke-width="1.3" fill="none"/>'
                         f'<circle cx="{_n(ax)}" cy="{_n(ay)}" r="2.6" fill="#1a140a"/></g>')
    return esito + [f'<g class="scritta" data-tipo="{e.tipo}">{e.dati["disegna"](p.box, p.forma)}</g>'
                    for e, p in zip(scritte, pose)]


def misura_etichette(grid: dict, tema: str = "pergamena", colloca: bool = True) -> dict:
    """Le sovrapposizioni delle scritte di una mappa, dalla geometria del disegno.
    `colloca=False`: le scritte dove le metteva il renderer prima della posa."""
    registro: dict = {}
    render_svg(grid, "misura.md", tema, registro=registro, colloca=colloca)
    boxes = [p.box for p in registro["pose"]]
    esito = conta(boxes, registro["ostacoli"], registro["confini"])
    # quante scritte stanno sopra muri, scale e percorsi (una volta per specie)
    for specie, celle in registro["opere"].items():
        esito[specie] = sum(any(area(b, c) > 6.0 for c in celle) for b in boxes)
    esito["percorso"] = sum(any(taglia_box(p, q, b) for p, q in registro["percorsi"]) for b in boxes)
    esito["scritte"] = len(registro["pose"])
    esito["senza_posto"] = [e.testo for e, p in zip(registro["etichette"], registro["pose"]) if not p.libera]
    return esito


def _opere(rows: dict, row_nums: list, torri: list, ox: float, oy: float, baliste: set) -> dict:
    """I riquadri delle celle di muro (col perimetro delle torri), di scala e di balista."""
    muri = legenda.muri() | {"🧱"}
    celle = {"muro": set(), "scala": set(), "balista": set(baliste)}
    for r, rn in enumerate(row_nums):
        for c, e in enumerate(rows[rn]):
            if e in muri:
                celle["muro"].add((c, r))
            elif e == "🪜":
                celle["scala"].add((c, r))
    for zona, _ in torri:
        c0, r0, w, h = _rettangolo(zona)
        celle["muro"] |= {(c, r) for c, r in zona if c in (c0, c0 + w - 1) or r in (r0, r0 + h - 1)}
    return {k: [Box(ox + c * CELL, oy + r * CELL, ox + (c + 1) * CELL, oy + (r + 1) * CELL)
                for c, r in sorted(v)] for k, v in celle.items()}


# ---------------------------------------------------------------------------
# R-346: caselle vicine dello stesso manufatto si disegnano come un corpo solo
# ---------------------------------------------------------------------------

_MASSA_MIN = 6          # celle di roccia contigue oltre le quali è un pendio, non detriti
_SALE_RE = re.compile(r"\b(su per|sale|salgono|salita|risal)", re.IGNORECASE)
_SCALA_RE = re.compile(r"\b(scala|scale|salita|rampa)", re.IGNORECASE)


def _porta_a_battenti(emoji: str) -> bool:
    return emoji == "🚪" or emoji == "🔒"   # non la segreta né la grata: hanno il loro glifo


def _regge(emoji: str) -> bool:
    """Ciò su cui un parapetto si affaccia: i muri della legenda e le terrazze."""
    return emoji == "🔳" or emoji in legenda.muri()


def _componenti(celle: set) -> list[set]:
    """Le macchie di celle contigue (4 vicini), in ordine di lettura."""
    resto, esito = set(celle), []
    for inizio in sorted(celle, key=lambda p: (p[1], p[0])):
        if inizio not in resto:
            continue
        resto.discard(inizio)
        comp, coda = {inizio}, [inizio]
        while coda:
            c, r = coda.pop()
            for v in ((c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)):
                if v in resto:
                    resto.discard(v)
                    comp.add(v)
                    coda.append(v)
        esito.append(comp)
    return esito


def _rettangolo(celle: set) -> tuple[int, int, int, int]:
    cs, rs = [c for c, _ in celle], [r for _, r in celle]
    return min(cs), min(rs), max(cs) - min(cs) + 1, max(rs) - min(rs) + 1


def _corse(celle: set, verticale: bool) -> list[list]:
    """Le file di almeno due celle contigue, in riga o in colonna."""
    passo = (0, 1) if verticale else (1, 0)
    esito = []
    for c, r in sorted(celle):
        if (c - passo[0], r - passo[1]) in celle:
            continue
        corsa = [(c, r)]
        while (corsa[-1][0] + passo[0], corsa[-1][1] + passo[1]) in celle:
            corsa.append((corsa[-1][0] + passo[0], corsa[-1][1] + passo[1]))
        if len(corsa) > 1:
            esito.append(corsa)
    return esito


def _lato_fuori(corsa: list, verticale: bool, cella, n_cols: int, n_rows: int) -> str:
    """Il bordo su cui sta il parapetto: quello opposto al pieno (muro, edificio,
    terrazza); a parità, quello più lontano dal centro della mappa."""
    dc, dr = (1, 0) if verticale else (0, 1)
    pieni = [sum(_regge(cella(c + s * dc, r + s * dr)) for c, r in corsa) for s in (-1, 1)]
    if pieni[0] != pieni[1]:
        primo = pieni[0] < pieni[1]
    else:
        primo = (corsa[0][0] < n_cols / 2) if verticale else (corsa[0][1] < n_rows / 2)
    return ("O" if primo else "E") if verticale else ("N" if primo else "S")


# che cosa è davvero un 🎯, detto dalla zona o dal richiamo che lo copre: il primo che combacia vince
_SEGNI_BERSAGLIO = (("🪵", "ariete", re.compile(r"\bariete\b", re.IGNORECASE)),
                    ("🎯", "balista", re.compile("balist", re.IGNORECASE)),
                    ("🎯", "catapulta", re.compile("catapult", re.IGNORECASE)),
                    ("🎯", "curva", re.compile(r"\bcurva\b", re.IGNORECASE)),
                    ("🛢", "carro", re.compile(r"\bcarr[oi]\b", re.IGNORECASE)))
_CON_SEGNO = tuple(dict.fromkeys(e for e, _, _ in _SEGNI_BERSAGLIO))    # che un testo può chiamare per nome


def _bersagli(rows: dict, row_nums: list, ann: dict) -> dict:
    """{casella: nome} dei 🎯 che i dati chiamano con un nome: gli altri restano obiettivi."""
    celle = {e_: {(c, r) for r, rn in enumerate(row_nums) for c, e in enumerate(rows[rn]) if e == e_}
             for e_ in _CON_SEGNO}
    detti = [({(m["coord"][0], m["coord"][1] - row_nums[0])}, m["text"]) for m in ann["marks"]]
    detti += [(_area_zona(z, row_nums[0]), z["text"]) for z in ann["zones"]]
    esito: dict = {}
    for emoji_, nome, regola in _SEGNI_BERSAGLIO:
        for area, testo in detti:
            if regola.search(testo):
                for cella_ in celle[emoji_] & area:
                    esito.setdefault(cella_, nome)
    return esito


def _macchine_grandi(rows: dict, row_nums: list, ann: dict) -> dict:
    """{casella: nome} delle macchine disegnate su quattro caselle, dall'angolo in alto a
    sinistra: una catapulta o un ariete che il master segna su un quadrato 2×2 è uno solo."""
    bersagli = _bersagli(rows, row_nums, ann)
    grandi, prese = {}, set()
    for c, r in sorted(bersagli, key=lambda p: (p[1], p[0])):
        nome = bersagli[(c, r)]
        quadro = {(c, r), (c + 1, r), (c, r + 1), (c + 1, r + 1)}
        if nome in ("catapulta", "ariete") and not quadro & prese and all(bersagli.get(p) == nome for p in quadro):
            grandi[(c, r)] = nome
            prese |= quadro
    return grandi


def _baliste(rows: dict, row_nums: list, ann: dict) -> set:
    return {p for p, nome in _bersagli(rows, row_nums, ann).items() if nome == "balista"}


_INGOMBRO_BALISTA = 20      # px: bracci e telaio dal centro della casella


def coperture(grid: dict) -> list[tuple]:
    """(cosa, casella, cosa, casella) per ogni balista o chiocciola coperta da un
    segnalino o da un riquadro di schiera, e per i riquadri accavallati, con gli
    scarti di disegno della pergamena. Caselle (colonna, riga) da zero la
    colonna, col numero della mappa la riga."""
    rows = grid["rows"]
    row_nums = sorted(rows)
    r0 = row_nums[0]
    ann = parse_annotations(grid.get("annotations", []) or [])
    ann["scala"] = grid.get("scale_m")
    ann["marks"] = _sigle_insieme(ann["marks"])
    unita = {(c, rn) for rn, cs in rows.items() for c, e in enumerate(cs)
             if e and (SYMBOLS.get(e) or {}).get("mode") == "unit"}
    sigle = _sigle_mappa(ann, unita)
    capi = _creature(rows, ann, sigle)
    grandi = {p for coord, lato in capi.items() for p in _ingombro(coord, lato)}
    torri = _torri(rows, row_nums, ann)
    ruoli = _ruoli(rows, ann)
    centro = lambda c, r, d: ((c + 0.5) * CELL + d[0], (r + 0.5) * CELL + d[1])

    strutture = []
    for c, r in _baliste(rows, row_nums, ann):
        strutture.append(("balista", (c, r + r0), *centro(c, r, _rientro(c, r, torri)), _INGOMBRO_BALISTA))
    for rampa in _scale(rows, row_nums, ann)[0]:
        if rampa.get("chiocciola"):
            c, r, w, h = _rettangolo(rampa["celle"])
            strutture.append(("chiocciola", (c, r + r0), (c + w / 2) * CELL, (r + h / 2) * CELL,
                              CELL * (0.68 if min(w, h) < 2 else 0.95)))
    pedine = []
    for c, rn in sorted(unita - grandi):
        r = rn - r0
        raggio = CELL / 2
        if (c, rn) in sigle:
            raggio = CELL * 0.43 + 3.2
        elif (c, r) in ruoli:
            raggio = CELL * 0.43
        pedine.append(((c, rn), *centro(c, r, _dentro(c, r, torri)), raggio))
    scalette = {(c, r) for r, rn in enumerate(row_nums) for c, e in enumerate(rows[rn]) if e == "🪜"}
    riquadri = []
    for g in _conta_creature(_gruppi(rows, ann), rows, ann):
        c, r, w, h = g["rett"]
        ms, mn, me, mz = _margini_gruppo(g, torri, scalette)
        riquadri.append(((c, r + r0), Box(c * CELL + ms, r * CELL + mn, (c + w) * CELL - me, (r + h) * CELL - mz)))

    def tocca(x, y, raggio, x1, y1, r1) -> bool:
        return (x - x1) ** 2 + (y - y1) ** 2 < (raggio + r1 - 1) ** 2

    esito = []
    for nome, cella, x, y, raggio in strutture:
        esito += [(nome, cella, "pedina", p) for p, px, py, pr in pedine if tocca(x, y, raggio, px, py, pr)]
        for dove, b in riquadri:
            if tocca(x, y, raggio, min(max(x, b.x0), b.x1), min(max(y, b.y0), b.y1), 0):
                esito.append((nome, cella, "riquadro", dove))
    for i, (dove, b) in enumerate(riquadri):
        esito += [("riquadro", dove, "riquadro", altro) for altro, d in riquadri[i + 1:] if area(b, d) > 1]
    return esito


def _verso_balista(rows: dict, row_nums: list, cella: tuple) -> str:
    """Da che parte tira: verso il grosso dei nemici in mappa; senza nemici, a sud."""
    nemici = [(c, r) for r, rn in enumerate(row_nums) for c, e in enumerate(rows[rn])
              if (SYMBOLS.get(e) or {}).get("mode") == "unit" and e in ("🔴", "⚫", "🟣", "🔺")]
    if not nemici:
        return "S"
    dc = sum(c for c, _ in nemici) / len(nemici) - cella[0]
    dr = sum(r for _, r in nemici) / len(nemici) - cella[1]
    if dr:                       # il fronte è il muro di sopra o di sotto: il lato conta solo in riga
        return "S" if dr > 0 else "N"
    return "E" if dc > 0 else "O"


def _disegno_balista(cx: float, cy: float, verso: str, gradi: int | None = None) -> str:
    """La balista vista dall'alto, da macchina d'assedio e non da balestra: due
    gruppi di torsione nel telaio di testa, un braccio per gruppo, corda a V,
    fusto lungo con il dardo, argano e piede largo in coda. Disegnata verso sud."""
    giro = {"S": 0, "O": 90, "N": 180, "E": 270}[verso] if gradi is None else gradi
    legno = 'fill="#9a6a34" stroke="#1a140a" stroke-width="1.4"'
    g = [f'<g class="balista" data-verso="{verso}" transform="translate({_n(cx)} {_n(cy)}) rotate({giro})">',
         f'<circle r="18" fill="{PAPER}" opacity="0.7"/>',
         f'<path d="M-10 -15L0 -6L10 -15" fill="none" stroke="#1a140a" stroke-width="4.6"/>',    # il piede
         f'<path d="M-10 -15L0 -6L10 -15" fill="none" stroke="#7a4f24" stroke-width="2"/>',
         f'<rect x="-3.5" y="-15" width="7" height="28" {legno}/>']
    for lato in (-1, 1):
        braccio = f"M{lato * 9} 8L{lato * 19} 1"
        g.append(f'<path d="{braccio}" stroke="#1a140a" stroke-width="5" stroke-linecap="round"/>'
                 f'<path d="{braccio}" stroke="#7a4f24" stroke-width="2.4" stroke-linecap="round"/>')
    g.append('<path d="M-19 1L0 -8L19 1" fill="none" stroke="#1a140a" stroke-width="1.1"/>'      # la corda
             f'<rect x="-13" y="4" width="26" height="9" {legno}/>')                             # il telaio
    for lato in (-1, 1):                                                                         # le matasse
        g.append(f'<circle cx="{lato * 8}" cy="8.5" r="3.6" fill="#d8ceb2" stroke="#1a140a" stroke-width="1.4"/>'
                 f'<path d="M{lato * 8 - 2} 8.5h4" stroke="#1a140a" stroke-width="1.2"/>')
    g.append('<path d="M0 -8V17" stroke="#1a140a" stroke-width="1.6"/>'
             '<path d="M-3.4 15L0 21L3.4 15Z" fill="#4a5058" stroke="#1a140a" stroke-width="1"/>'
             '<path d="M-7 -11H7" stroke="#1a140a" stroke-width="2.6" stroke-linecap="round"/></g>')   # l'argano
    return "".join(g)


_VOCE_BALISTA = ("balista", "Balista: macchina d'assedio a due bracci vista dall'alto; la punta del dardo dice da che parte tira")


def _voce_balista(lx: float, y: float) -> str:
    return f'<g transform="translate({_n(lx + 10)} {_n(y - 4)}) scale(0.55)">{_disegno_balista(0, 0, "S")}</g>'


def _disegno_catapulta(cx: float, cy: float) -> str:
    """La catapulta vista dall'alto: telaio largo su quattro ruote, matassa di traverso e un
    braccio solo col masso nel cucchiaio. Rivolta a nord, col braccio armato verso sud."""
    legno = 'fill="#9a6a34" stroke="#1a140a" stroke-width="1.4"'
    g = [f'<g class="catapulta" transform="translate({_n(cx)} {_n(cy)})">',
         f'<circle r="18" fill="{PAPER}" opacity="0.7"/>']
    for x in (-15, 11):                     # le ruote, di taglio
        for y in (-15, 2):
            g.append(f'<rect x="{x}" y="{y}" width="4" height="9" rx="1.5" fill="#1a140a"/>')
    for x in (-10, 6):                      # le due travi: in mezzo si vede il terreno
        g.append(f'<rect x="{x}" y="-17" width="4" height="27" {legno}/>')
    g.append(f'<rect x="-10" y="-17" width="20" height="5" {legno}/>'               # la battuta
             f'<rect x="-12" y="-4" width="24" height="5" rx="2.5" {legno}/>'       # la matassa
             '<path d="M0 -10V10" stroke="#1a140a" stroke-width="5.6" stroke-linecap="round"/>'
             '<path d="M0 -10V10" stroke="#d8ceb2" stroke-width="2.4" stroke-linecap="round"/>'    # il braccio
             '<circle cy="12" r="7.4" fill="#4a5058" stroke="#1a140a" stroke-width="1.8"/>'     # il masso
             '<circle cx="-2.2" cy="10" r="2.2" fill="#aab0b6"/></g>')
    return "".join(g)


def _disegno_curva(cx: float, cy: float) -> str:
    """La curva di una pista: un cartello tondo con la freccia che gira."""
    return (f'<g class="curva" transform="translate({_n(cx)} {_n(cy)})">'
            f'<circle r="13" fill="{PAPER}" stroke="#1a140a" stroke-width="2.2"/>'
            '<path d="M-6 8V-1A6 6 0 0 1 6 -1V3" fill="none" stroke="#1a140a" stroke-width="3.4"/>'
            '<path d="M1 1L6 8L11 1Z" fill="#1a140a"/></g>')


def _disegno_carro(cx: float, cy: float) -> str:
    """Un carro visto dall'alto: cassone di assi, quattro ruote di taglio, timone."""
    g = [f'<g class="carro" transform="translate({_n(cx)} {_n(cy)})">',
         '<path d="M0 -8V-20M-5 -20H5" stroke="#1a140a" stroke-width="2.4" stroke-linecap="round"/>']
    for x in (-14, 9):
        for y in (-7, 6):
            g.append(f'<rect x="{x}" y="{y}" width="5" height="10" rx="1.5" fill="#1a140a"/>')
    g.append('<rect x="-9" y="-9" width="18" height="27" rx="1.5" fill="#b98a4c" stroke="#1a140a" stroke-width="1.8"/>'
             '<path d="M-9 -2H9M-9 5H9M-9 11H9" stroke="#5a3b1a" stroke-width="1"/></g>')
    return "".join(g)


def _disegno_ariete(cx: float, cy: float) -> str:
    """L'ariete visto dall'alto: il tronco sotto la tettoia a ruote, la testa di ferro a nord."""
    g = [f'<g class="ariete" transform="translate({_n(cx)} {_n(cy)})">']
    for x in (-14, 9):
        for y in (-6, 8):
            g.append(f'<rect x="{x}" y="{y}" width="5" height="10" rx="1.5" fill="#1a140a"/>')
    g.append('<rect x="-10" y="-7" width="20" height="26" rx="2" fill="#8a6b42" stroke="#1a140a" stroke-width="1.6"/>'
             '<path d="M0 -7V19M-10 -7L0 2 10 -7M-10 6L0 15 10 6" fill="none" stroke="#3b2a14" stroke-width="1.2"/>'
             '<rect x="-4" y="-18" width="8" height="12" fill="#b98a4c" stroke="#1a140a" stroke-width="1.6"/>'
             '<path d="M-6 -15L0 -23 6 -15Z" fill="#4a5058" stroke="#1a140a" stroke-width="1.6"/></g>')
    return "".join(g)


_DISEGNI_BERSAGLIO = {"catapulta": _disegno_catapulta, "curva": _disegno_curva, "carro": _disegno_carro,
                      "ariete": _disegno_ariete}


# lato in metri (testo di regole SRD: balista 5 ft, catapulta leggera 10 ft, pesante 15 ft) e
# larghezza del disegno in px; ARC-08 non dice se le catapulte sono leggere o pesanti
_INGOMBRO_MACCHINA = {"balista": (1.5, 42), "catapulta": (3.0, 40)}
_INGOMBRO_QUADRO = {"catapulta": 40, "ariete": 30}     # larghezza del disegno che riempie il quadrato


def _disegno_bersaglio(nome: str, rows: dict, row_nums: list, cella_: tuple, cx: float, cy: float,
                       scala=None, lato: int = 1) -> str:
    if lato > 1:                     # la macchina sta su un quadrato di caselle
        metri, largo = lato * (scala or 1.5), _INGOMBRO_QUADRO[nome]
    elif nome not in _INGOMBRO_MACCHINA:
        return _DISEGNI_BERSAGLIO[nome](cx, cy)
    else:
        metri, largo = _INGOMBRO_MACCHINA[nome]
    px = metri / (scala or 1.5) * CELL
    x, y = cx - CELL / 2, cy - CELL / 2            # l'ingombro parte dall'angolo della casella
    mx, my = x + px / 2, y + px / 2
    disegno = (_disegno_balista(mx, my, _verso_balista(rows, row_nums, cella_)) if nome == "balista"
               else _DISEGNI_BERSAGLIO[nome](mx, my))
    return (f'<g class="{nome}-ingombro" data-metri="{metri:g}">'
            f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(px)}" height="{_n(px)}" fill="none" '
            f'stroke="#1a140a" stroke-width="0.9" stroke-dasharray="3 2"/>'
            f'<g transform="translate({_n(mx)} {_n(my)}) scale({px / largo:.4f}) translate({_n(-mx)} {_n(-my)})">'
            f'{disegno}</g></g>')


_VOCE_CATAPULTA = ("catapulta", "Catapulta: macchina d'assedio a un braccio col masso, vista dall'alto")
_VOCE_CURVA = ("curva", "Curva della pista")
_VOCE_CARRO = ("carro", "Carro, visto dall'alto")
_VOCE_ARIETE = ("ariete", "Ariete: tronco con la testa di ferro su ruote, visto dall'alto")
_VOCE_CREPE = ("crepe", "Crepe: il muro è lesionato e regge ancora")
_VOCE_TENDA = ("tenda", "Tenda vista dall'alto: telo sui pali, con chi sta dentro in vista")
_VOCE_DIRUPO = ("dirupo", "Dirupo: vuoto oltre il ciglio dentellato, si cade per i metri scritti")


def _voce_ponte_pietra(lx: float, y: float) -> str:
    return (f'<rect x="{_n(lx + 3)}" y="{_n(y - 11)}" width="13" height="13" fill="#c3bcab" stroke="#1a140a"/>'
            f'<path d="M{_n(lx + 3)} {_n(y - 6)}h13M{_n(lx + 9)} {_n(y - 11)}v5M{_n(lx + 11)} {_n(y - 6)}v8" '
            f'stroke="#6f685a"/>')


def _voce_pedine(lx: float, y: float) -> str:
    return "".join(f'<circle cx="{_n(lx + x)}" cy="{_n(y - 4)}" r="5" fill="#c8c0ae" stroke="#1a140a"/>'
                   for x in (6, 14))


def _voce_carro(lx: float, y: float) -> str:
    return (f'<g class="voce-carro" transform="translate({_n(lx + 10)} {_n(y - 4)}) scale(0.55)">'
            f'{_disegno_carro(0, 0)}</g>')


def _voce_ariete(lx: float, y: float) -> str:
    return (f'<g class="voce-ariete" transform="translate({_n(lx + 10)} {_n(y - 3)}) scale(0.45)">'
            f'{_disegno_ariete(0, 0)}</g>')


def _disegno_crepa(x: float, y: float) -> str:
    """Una crepa a zigzag dentro la casella d'angolo (x, y)."""
    a, c = CELL / 8, CELL
    d = (f'M{_n(x + c * .2)} {_n(y)}l{_n(a * 2)} {_n(a * 2)} {_n(-a)} {_n(a * 2)} {_n(a * 3)} {_n(a * 2)} {_n(-a)} {_n(a * 2)}'
         f'M{_n(x + c * .2 + a)} {_n(y + a * 4)}l{_n(-a * 2)} {_n(a * 2)}')
    return (f'<path d="{d}" fill="none" stroke="#f4ecd8" stroke-width="3.4" opacity="0.75"/>'
            f'<path d="{d}" fill="none" stroke="#1a140a" stroke-width="1.6"/>')


def _voce_crepe(lx: float, y: float) -> str:
    return f'<g class="voce-crepe" transform="translate({_n(lx)} {_n(y - 14)}) scale(0.65)">{_disegno_crepa(0, 0)}</g>'


def _voce_tenda(lx: float, y: float) -> str:
    return f'<g transform="translate({_n(lx)} {_n(y - 12)}) scale(0.34)">{_disegno_tenda(0, 0, 60, 46, "voce-tenda")}</g>'


def _voce_dirupo(lx: float, y: float) -> str:
    return (f'<rect x="{_n(lx)}" y="{_n(y - 12)}" width="20" height="16" fill="#3a3634"/>'
            f'<path d="M{_n(lx + 20)} {_n(y - 12)}v16" stroke="#1a140a" stroke-width="3"/>'
            f'<path d="M{_n(lx + 20)} {_n(y - 9)}l-7 3M{_n(lx + 20)} {_n(y - 3)}l-7 3" stroke="#d8ceb2" stroke-width="1.4"/>')


def _disegno_tenda(x: float, y: float, w: float, h: float, classe: str = "tenda") -> str:
    """Il telo a padiglione: colmo in mezzo, quattro falde, l'ingresso su un lato corto."""
    m = min(w, h) / 2
    a, b = ((x + m, y + h / 2), (x + w - m, y + h / 2)) if w >= h else ((x + w / 2, y + m), (x + w / 2, y + h - m))
    falde = (f'M{_n(x)} {_n(y)}L{_n(a[0])} {_n(a[1])}L{_n(x + (0 if w >= h else w))} {_n(y + (h if w >= h else 0))}'
             f'M{_n(x + w)} {_n(y + h)}L{_n(b[0])} {_n(b[1])}L{_n(x + (w if w >= h else 0))} {_n(y + (0 if w >= h else h))}'
             f'M{_n(a[0])} {_n(a[1])}L{_n(b[0])} {_n(b[1])}')
    return (f'<g class="{classe}"><rect x="{_n(x + 1)}" y="{_n(y + 1)}" width="{_n(w - 2)}" height="{_n(h - 2)}" rx="3" '
            f'fill="#d6bd86" fill-opacity="0.7" stroke="#3b2a14" stroke-width="3"/>'
            f'<path d="{falde}" fill="none" stroke="#3b2a14" stroke-width="1.8"/>'
            f'<path d="M{_n(x + w / 2 - 6)} {_n(y + h - 1)}l6 -10 6 10Z" fill="#3b2a14"/></g>')


def _disegno_dirupo(d: dict, x: float, y: float, w: float, h: float) -> str:
    """Il vuoto: buio che schiarisce verso il ciglio, il ciglio coi dentelli che
    guardano giù, e la caduta scritta per lungo. «NS» e «EO»: due sponde."""
    lati = list(d["lato"])
    g = [f'<g class="dirupo"><rect x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{_n(h)}" fill="#3a3634"/>']
    for lato in lati:
        largo = (w if lato in "EO" else h) / len(lati)
        for i, tinta in enumerate(("#5a534c", "#7a7064")):        # le cenge sotto il ciglio
            fascia = min(largo * (0.3 - 0.17 * i), largo)
            rx = x + w - fascia if lato == "E" else x
            ry = y + h - fascia if lato == "S" else y
            rw, rh = (fascia, h) if lato in "EO" else (w, fascia)
            g.append(f'<rect x="{_n(rx)}" y="{_n(ry)}" width="{_n(rw)}" height="{_n(rh)}" fill="{tinta}"/>')
        if lato in "EO":
            xx, giu = (x + w, -1) if lato == "E" else (x, 1)
            orlo = f'M{_n(xx)} {_n(y)}v{_n(h)}'
            denti = "".join(f'M{_n(xx)} {_n(y + i)}l{_n(20 * giu)} 7' for i in range(6, int(h) - 6, 16))
        else:
            yy, giu = (y + h, -1) if lato == "S" else (y, 1)
            orlo = f'M{_n(x)} {_n(yy)}h{_n(w)}'
            denti = "".join(f'M{_n(x + i)} {_n(yy)}l7 {_n(20 * giu)}' for i in range(6, int(w) - 6, 16))
        g.append(f'<path class="ciglio" d="{orlo}" fill="none" stroke="#1a140a" stroke-width="7"/>'
                 f'<path d="{denti}" fill="none" stroke="#e8dcbc" stroke-width="2.4"/>')
    corpo = min(30, min(w, h) / 5)
    cx, cy = x + w / 2, y + h / 2
    giro = f' transform="rotate(-90 {_n(cx)} {_n(cy)})"' if h > w else ""
    g.append(f'<text x="{_n(cx)}" y="{_n(cy + corpo / 3)}"{giro} font-size="{_n(corpo)}" font-weight="bold" '
             f'text-anchor="middle" letter-spacing="3" fill="#f4ecd8" stroke="#1a140a" stroke-width="3" '
             f'paint-order="stroke">DIRUPO −{d["caduta"]}</text></g>')
    return "".join(g)


def _crepe(ann: dict, row_nums: list, ox: float, oy: float) -> list[str]:
    """Le lesioni vanno sopra muri e camminamenti, a differenza di tende e dirupi."""
    if not ann["simboli"]:
        return []
    esito = []
    for z in ann["crepe"]:
        celle = sorted(_area_zona(z, row_nums[0]), key=lambda q: (q[1], q[0]))
        passo = [q for q in celle if (q[0] + 2 * q[1]) % 3 == 0] or celle[:1]     # non ogni casella
        esito.append('<g class="crepe">' + "".join(_disegno_crepa(ox + c * CELL, oy + r * CELL) for c, r in passo) + "</g>")
    return esito


def _tende_e_dirupi(ann: dict, row_nums: list, ox: float, oy: float) -> list[str]:
    """Stanno sul terreno e sotto le pedine. Solo coi segni di R-346."""
    if not ann["simboli"]:
        return []
    esito = []
    for chiave, disegno in (("dirupi", _disegno_dirupo), ("tende", None)):
        for z in ann[chiave]:
            c0, c1 = sorted((z["a"][0], z["b"][0]))
            r0, r1 = sorted((z["a"][1] - row_nums[0], z["b"][1] - row_nums[0]))
            box = (ox + c0 * CELL, oy + r0 * CELL, (c1 - c0 + 1) * CELL, (r1 - r0 + 1) * CELL)
            esito.append(disegno(z, *box) if disegno else _disegno_tenda(*box))
    return esito


def _voce_catapulta(lx: float, y: float) -> str:
    return f'<g transform="translate({_n(lx + 10)} {_n(y - 4)}) scale(0.55)">{_disegno_catapulta(0, 0)}</g>'


def _voce_curva(lx: float, y: float) -> str:
    return f'<g transform="translate({_n(lx + 10)} {_n(y - 4)}) scale(0.65)">{_disegno_curva(0, 0)}</g>'


def _merlatura(x0: float, y0: float, lunga: float, lato: str) -> str:
    """Il disegno: un cordolo continuo lungo il bordo `lato` e i merli verso fuori.
    (x0, y0) è l'inizio del bordo; chiaro con filo scuro, si legge su roccia e
    pavimento."""
    verticale = lato in "OE"
    dentro = 1 if lato in "ON" else -1
    pezzi = []

    def rett(lungo, fondo, largo, alto):
        a = y0 + lungo if verticale else x0 + lungo
        b = (x0 if verticale else y0) + (fondo if dentro > 0 else -fondo - alto)
        x, y, w, h = (b, a, alto, largo) if verticale else (a, b, largo, alto)
        pezzi.append(f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{_n(h)}" '
                     f'fill="#e9dcb8" stroke="#1a140a" stroke-width="1"/>')

    rett(0, 6, lunga, 4)                       # il cordolo
    passo = CELL / 2
    for i in range(int(lunga // passo)):
        rett(i * passo + passo * 0.2, 1, passo * 0.6, 5)   # i merli
    return "".join(pezzi)


def _verso_salita(rett: tuple, percorsi: list, row_min: int) -> str:
    """N, S, E, O: da che parte si sale, letto dai `@path` che nel nome dicono
    di salire e attraversano il corpo. Vuoto se i dati non lo dicono."""
    c0, r0, w, h = rett
    for p in percorsi:
        if not _SALE_RE.search(p["label"]):
            continue
        pts = [(c, rn - row_min) for c, rn in p["coords"]]
        for (ac, ar), (bc, br) in zip(pts, pts[1:]):
            if ar == br and r0 <= ar < r0 + h and ac != bc \
                    and min(ac, bc) < c0 + w and max(ac, bc) >= c0:
                return "E" if bc > ac else "O"
            if ac == bc and c0 <= ac < c0 + w and ar != br \
                    and min(ar, br) < r0 + h and max(ar, br) >= r0:
                return "S" if br > ar else "N"
    return ""


# La scala come in pianta (R-346): due bordi pieni, gradini a passo costante,
# linea di salita col tondo al piede e la punta in cima, pianerottolo libero.
# La pietra è uno strato a parte: tolto quello il disegno si legge lo stesso.
# Una casella è 1,5 m, quindi ogni scala della griglia è a larghezza piena: la
# forma che si restringe, per le scalette sotto il quadretto, qui non ha casi.
_PASSO_GRADINO = CELL / 3
_PUNTI = {"n": "N", "nord": "N", "s": "S", "sud": "S", "e": "E", "est": "E", "o": "O", "ovest": "O"}
_VERSO_TESTO_RE = re.compile(r"\bsale\s+(?:a|verso)\s+(nord|sud|est|ovest|[NSEO])\b", re.IGNORECASE)
_QUOTA = r"([+\-\u2212]\d+(?:,\d+)?)"
_DA_A_RE = re.compile(rf"\bda\s+{_QUOTA}(?:\s*m)?\s+a\s+{_QUOTA}\s*m\b")
_ARRIVA_RE = re.compile(rf"\barriva a\s+{_QUOTA}\s*m\b")


def _area_zona(z: dict, row_min: int) -> set:
    (ac, ar), (bc, br) = z["a"], z["b"]
    return {(c, rn - row_min) for c in range(min(ac, bc), max(ac, bc) + 1)
            for rn in range(min(ar, br), max(ar, br) + 1)}


_VARCO_RE = re.compile(r"\bvarco nei merli\b", re.IGNORECASE)


def _zone_varco(rows: dict, row_nums: list, ann: dict) -> list[tuple[set, str]]:
    """(celle, verso) dei gradini che entrano in un bastione o in una torre."""
    torri = _torri(rows, row_nums, ann)
    esito = []
    for z in ann["zones"]:
        if not (_VARCO_RE.search(z["intero"]) and _SCALA_RE.search(z["intero"])):
            continue
        area = _area_zona(z, row_nums[0])
        verso = next((lato for lato, (dc, dr) in _FUORI.items() for t, _ in torri
                      if any((c + dc, r + dr) in t - area for c, r in area)), "")
        esito.append((area, verso))
    return esito


def _scale(rows: dict, row_nums: list, ann: dict) -> tuple[list[dict], list[set]]:
    """(rampe, pianerottoli). Ogni rampa è {celle, sale, da, a}: verso e quote
    vengono solo dai dati (un `@path` che sale, o il testo di una `@zone`)."""
    def cella(c, r):
        if not (0 <= r < len(row_nums)) or not (0 <= c < len(rows[row_nums[r]])):
            return None
        return rows[row_nums[r]][c]

    scale = {(c, r) for r, rn in enumerate(row_nums) for c, e in enumerate(rows[rn]) if e == "🪜"}
    # R-346: «Gradini … varco nei merli»: la zona basta, anche se la griglia
    # lì ha ancora il muro; si sale verso il corpo che le sta accanto
    varchi = _zone_varco(rows, row_nums, ann)
    for area, _ in varchi:
        scale -= area
    pianerottoli = []
    for z in ann["zones"]:
        area = _area_zona(z, row_nums[0])
        if "pianerottolo" in z["text"].lower() and scale \
                and all(cella(*p) in ("⬜", "🔳", "🟫", "🪜") for p in area):
            pianerottoli.append(area)
            scale -= area
    rampe, presi = [], set().union(set(), *(area for area, _ in varchi))
    # prima le zone che si chiamano scala: le pedine ci stanno sopra
    for z in ann["zones"]:
        area = _area_zona(z, row_nums[0])
        if _SCALA_RE.search(z["text"]) and area & scale and len(area) > 1 and not area & presi:
            # la zona vale se è fatta di scala e di pedine, non se ci passa vicino
            if all(cella(*p) == "🪜" or (SYMBOLS.get(cella(*p)) or {}).get("mode") == "unit"
                   for p in area):
                rampe.append(area)
                presi |= area
    rampe += _componenti(scale - presi)
    esito = [{"celle": area, "sale": verso, "da": "", "a": "", "varco": True} for area, verso in varchi]
    for comp in rampe:
        testi = [z["text"] for z in ann["zones"]
                 if _SCALA_RE.search(z["text"]) and _area_zona(z, row_nums[0]) & comp]
        detta = next((z for z in ann.get("sale", []) if _area_zona(z, row_nums[0]) & comp), {})
        sale = detta.get("sale") \
            or _verso_salita(_rettangolo(comp), ann["paths"], row_nums[0])
        da, a = detta.get("da", ""), detta.get("quota", "")
        for t in testi:
            if not sale and (m := _VERSO_TESTO_RE.search(t)):
                sale = _PUNTI[m.group(1).lower()]
            if m := _DA_A_RE.search(t):
                da, a = m.group(1), m.group(2)
            elif m := _ARRIVA_RE.search(t):
                a = m.group(1)
        esito.append({"celle": comp, "sale": sale, "da": da, "a": a})
    for rampa in esito:
        if rampa.get("varco"):
            continue
        testo = " ".join(z["text"].lower() for z in ann["zones"]
                         if _area_zona(z, row_nums[0]) & rampa["celle"] and _SCALA_RE.search(z["text"]))
        if ("chiocciola" in testo or "scala chiusa" in testo) and len(rampa["celle"]) <= 4:
            rampa["chiocciola"], rampa["sale"] = True, ""
        elif "rampa piegata" in testo and min(_rettangolo(rampa["celle"])[2:]) >= 2:
            _piega(rampa, rows, row_nums, ann)
    _apri_approdi(esito)
    return esito, pianerottoli


def _piega(rampa: dict, rows: dict, row_nums: list, ann: dict) -> None:
    """La rampa a elle: arriva sul lato che tocca il camminamento, e il secondo
    braccio sta dalla parte della torre o del bastione più vicino."""
    c0, r0, w, h = _rettangolo(rampa["celle"])
    piani = set().union(set(), *(k["celle"] for k in _camminamenti(rows, row_nums, ann)))
    rampa["sale"] = "N" if any((c, r0 - 1) in piani for c in range(c0, c0 + w)) else "S"
    corpi = set().union(set(), *(area for area, _ in _torri(rows, row_nums, ann)))
    # i gradini (varco) vicini: l'arrivo sta dall'altra parte, per non sembrarne il seguito
    gradini = set().union(set(), *(area for area, _ in _zone_varco(rows, row_nums, ann)))
    for k in range(1, 5):
        for lato, c, via in (("E", c0 + w - 1 + k, "O"), ("O", c0 - k, "E")):
            if any((c, r) in gradini for r in range(r0, r0 + h + 3)):
                rampa["piega"] = via
                return
    rampa["piega"] = next((lato for k in range(1, 5) for lato, c in (("E", c0 + w - 1 + k), ("O", c0 - k))
                           if any((c, r) in corpi for r in range(r0, r0 + h))), "E")


def _elle(rampa: dict, ox: float, oy: float):
    """Misure della rampa piegata, nel suo verso base (sale a est, poi a sud),
    e le due riflessioni che la portano dove serve."""
    c0, r0, w, h = _rettangolo(rampa["celle"])
    x, y, lw, lh = ox + c0 * CELL, oy + r0 * CELL, w * CELL, h * CELL
    fx = (lambda a: x + lw - a) if rampa["piega"] == "O" else (lambda a: x + a)
    fy = (lambda b: y + lh - b) if rampa["sale"] == "N" else (lambda b: y + b)
    return fx, fy, lw, lh, min(CELL * 1.5, lw / 2), lh / 2


def _corpo_elle(rampa: dict, ox: float, oy: float) -> str:
    fx, fy, lw, lh, largo_b, alto_a = _elle(rampa, ox, oy)
    xb = lw - largo_b
    def poli(punti):
        return "M" + "L".join(f"{_n(fx(a))} {_n(fy(b))}" for a, b in punti)
    sagoma = poli([(0, 0), (lw, 0), (lw, lh), (xb, lh), (xb, alto_a), (0, alto_a)]) + "Z"
    passo = _PASSO_GRADINO
    gradini = "".join(poli([(i * passo, 0), (i * passo, alto_a)]) for i in range(1, int(xb / passo + 0.5) + 1))
    gradini += "".join(poli([(xb, alto_a + i * passo), (lw, alto_a + i * passo)])
                       for i in range(int((lh - alto_a) / passo + 0.5)))
    mezzo = xb + largo_b / 2
    punti = [(8, alto_a / 2), (mezzo, alto_a / 2), (mezzo, lh - 4)]
    a, m, b = [(fx(p), fy(q)) for p, q in punti]
    freccia = f"M{_n(a[0])} {_n(a[1])}L{_n(m[0])} {_n(m[1])}L{_n(b[0])} {_n(b[1])}"
    g = [f'<g class="scala piegata" data-sale="{rampa["sale"]}" data-piega="{rampa["piega"]}" '
         f'data-celle="{len(rampa["celle"])}">',
         f'<path d="{sagoma}" fill="#eee6ce"/>',
         f'<path class="gradini" d="{gradini}" stroke="#3a2f1e" stroke-width="1.1" fill="none"/>',
         f'<path class="bordi" d="{sagoma}" stroke="#14100a" stroke-width="3" fill="none"/>']
    for colore, spesso, punta in (("#f6eed6", 7, 14), ("#1a140a", 2.6, 11)):
        g.append(f'<circle cx="{_n(a[0])}" cy="{_n(a[1])}" r="{_n(spesso / 2 + 2)}" fill="{colore}"/>')
        g.append(f'<path class="{"freccia-elle" if punta == 11 else "alone-elle"}" d="{freccia}" '
                 f'stroke="{colore}" stroke-width="{spesso}" fill="none"/>')
        g.append(_arrowhead(m[0], m[1], b[0], b[1], colore, punta))
    g.append("</g><!--/scala-->")
    return "".join(g)


def _corpo_chiocciola(celle: set, ox: float, oy: float) -> str:
    """La scala a chiocciola in pianta: tromba tonda, gradini a raggiera, anima."""
    c0, r0, w, h = _rettangolo(celle)
    cx, cy, r = ox + (c0 + w / 2) * CELL, oy + (r0 + h / 2) * CELL, CELL * (0.68 if min(w, h) < 2 else 0.95)
    punto = lambda ang, q: f"{_n(cx + q * math.cos(ang))} {_n(cy + q * math.sin(ang))}"
    n = 11
    g = ['<g class="chiocciola">',
         f'<circle cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(r)}" fill="#eee6ce" stroke="#14100a" stroke-width="3"/>',
         f'<path d="M{_n(cx)} {_n(cy)}L{punto(-math.pi / 2, r)}A{_n(r)} {_n(r)} 0 0 1 {punto(0, r)}Z" '
         f'fill="#4f4636"/>',     # il vano da cui si scende
         '<path class="gradini" d="' + "".join(f"M{_n(cx)} {_n(cy)}L{punto(i * 2 * math.pi / n, r)}"
                                               for i in range(n))
         + '" stroke="#14100a" stroke-width="1.5" fill="none"/>',
         f'<circle cx="{_n(cx)}" cy="{_n(cy)}" r="3.6" fill="#14100a"/>', "</g><!--/scala-->"]
    return "".join(g)


def _apri_approdi(rampe: list) -> None:
    """Dove una rampa arriva sui gradini di un varco le due sono un passaggio
    solo: in `aperti` i lati di cella (c, r, verso) che non si bordano."""
    varco = set().union(set(), *(r["celle"] for r in rampe if r.get("varco")))
    for rampa in rampe:
        if rampa.get("varco"):
            continue
        for verso, (dc, dr) in _FUORI.items():
            lato = {(c, r) for c, r in rampa["celle"] if (c + dc, r + dr) not in rampa["celle"]}
            if not any((c + dc, r + dr) in varco for c, r in lato):
                continue
            rampa.setdefault("aperti", set()).update((c, r, verso) for c, r in lato)
            for altra in rampe:
                if altra.get("varco"):
                    altra.setdefault("aperti", set()).update(
                        (c + dc, r + dr, _OPPOSTO[verso]) for c, r in lato if (c + dc, r + dr) in altra["celle"])


def _lungo_x(rampa: dict, cella) -> bool:
    c0, r0, w, h = _rettangolo(rampa["celle"])
    if rampa["sale"]:
        return rampa["sale"] in "EO"
    if w != h:
        return w > h
    # quadrata: i gradini si allineano al muro accanto
    return not any(cella(c, r0 - 1) == "🏰" or cella(c, r0 + h) == "🏰" for c in range(c0, c0 + w))


def _corpo_scala(rampa: dict, ox: float, oy: float, cella) -> str:
    celle, sale = rampa["celle"], rampa["sale"]
    if rampa.get("chiocciola"):
        return _corpo_chiocciola(celle, ox, oy)
    if rampa.get("piega"):
        return _corpo_elle(rampa, ox, oy)
    c0, r0, w, h = _rettangolo(celle)
    x, y, lw, lh = ox + c0 * CELL, oy + r0 * CELL, w * CELL, h * CELL
    lungo_x = _lungo_x(rampa, cella)
    lunga, larga = (lw, lh) if lungo_x else (lh, lw)
    if rampa.get("varco"):      # i gradini stanno fra i merli del camminamento, che restano interi
        rientro = max(0.0, min(_FRA_I_MERLI, (larga - 24) / 2))
        larga -= 2 * rientro
        if lungo_x:
            y, lh = y + rientro, larga
        else:
            x, lw = x + rientro, larga

    def punto(a, b):            # (lungo la rampa, di traverso) -> (x, y)
        return (x + a, y + b) if lungo_x else (x + b, y + a)

    def seg(a, b, lunghezza, di_traverso):
        px, py = punto(a, b)
        verso = "h" if lungo_x != di_traverso else "v"
        return f"M{_n(px)} {_n(py)}{verso}{_n(lunghezza)}"

    n = int(lunga / _PASSO_GRADINO + 0.5)
    gradini = "".join(seg(i * _PASSO_GRADINO, 0, larga, True) for i in range(1, n))
    # la pietra: i giunti dei conci di ogni gradino, sfalsati di gradino in gradino
    giunti = "".join(seg(i * _PASSO_GRADINO, b, _PASSO_GRADINO, False) for i in range(n)
                     for b in range(8 + 7 * (i % 2), int(larga) - 4, 16))
    verso = "" if sale else ' data-verso="mancante"'
    testate = f'{seg(0, 0, larga, True)}{seg(lunga, 0, larga, True)}'
    fianchi = f'{seg(0, 0, lunga, False)}{seg(0, larga, lunga, False)}'
    if aperti := rampa.get("aperti"):
        def filo(lati):     # il bordo cella per cella, saltando i lati aperti
            d = ""
            for lato in lati:
                dc, dr = _FUORI[lato]
                for c, r in sorted(celle):
                    if (c + dc, r + dr) in celle or (c, r, lato) in aperti:
                        continue
                    px, py = ox + (c + (lato == "E")) * CELL, oy + (r + (lato == "S")) * CELL
                    d += f"M{_n(px)} {_n(py)}{'h' if lato in 'NS' else 'v'}{CELL}"
            return d
        testate, fianchi = filo("OE" if lungo_x else "NS"), filo("NS" if lungo_x else "OE")
    g = [f'<g class="scala" data-sale="{sale}" data-celle="{len(celle)}"{verso}>',
         f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(lw)}" height="{_n(lh)}" fill="#eee6ce"/>',
         f'<path class="pietra" d="{giunti}" stroke="#8a7a5c" stroke-width="0.7" opacity="0.6" fill="none"/>',
         f'<path class="gradini" d="{gradini}" stroke="#3a2f1e" stroke-width="1.1" fill="none"/>',
         f'<path d="{testate}" stroke="#241c10" '
         f'stroke-width="1.1" fill="none"/>',
         f'<path class="bordi" d="{fianchi}" stroke="#14100a" '
         f'stroke-width="3" stroke-linecap="square" fill="none"/>']
    if sale:
        avanti = sale in "ES"
        piede, cima = (7, lunga - 7) if avanti else (lunga - 7, 7)
        a, b = punto(piede, larga / 2), punto(cima, larga / 2)
        g.append('<g class="freccia">')
        for colore, spesso, raggio, punta in (("#f6eed6", 6, 6, 13), ("#1a140a", 2.2, 3.5, 10)):
            g.append(f'<circle cx="{_n(a[0])}" cy="{_n(a[1])}" r="{raggio}" fill="{colore}"/>')
            g.append(f'<path d="M{_n(a[0])} {_n(a[1])}L{_n(b[0])} {_n(b[1])}" stroke="{colore}" '
                     f'stroke-width="{spesso}" fill="none"/>')
            g.append(_arrowhead(a[0], a[1], b[0], b[1], colore, punta))
        g.append("</g>")
    g.append("</g><!--/scala-->")
    return "".join(g)


def _corpo_pianerottolo(celle: set, ox: float, oy: float) -> str:
    c0, r0, w, h = _rettangolo(celle)
    return (f'<g class="pianerottolo"><rect x="{_n(ox + c0 * CELL)}" y="{_n(oy + r0 * CELL)}" '
            f'width="{_n(w * CELL)}" height="{_n(h * CELL)}" fill="#eee6ce" stroke="#14100a" '
            f'stroke-width="3"/></g>')


def _disegna_scale(rows: dict, row_nums: list, ann: dict, ox: float, oy: float) -> tuple[list[str], set]:
    """(disegni, celle assorbite): serve a tutti i temi."""
    def cella(c, r):
        if not (0 <= r < len(row_nums)) or not (0 <= c < len(rows[row_nums[r]])):
            return None
        return rows[row_nums[r]][c]

    rampe, pianerottoli = _scale(rows, row_nums, ann)
    svg, assorbite = [], set()
    for area in pianerottoli:
        svg.append(_corpo_pianerottolo(area, ox, oy))
        assorbite |= area
    for rampa in rampe:
        svg.append(_corpo_scala(rampa, ox, oy, cella))
        assorbite |= {p for p in rampa["celle"] if cella(*p) == "🪜" or (
            rampa.get("varco") and (SYMBOLS.get(cella(*p)) or {}).get("mode") != "unit")}
    return svg, assorbite


def _quote_scale(rows: dict, row_nums: list, ann: dict, ox: float, oy: float) -> list[str]:
    """Le quote di piede e di cima, sopra le pedine: appena oltre il capo della
    rampa, in asse, così non coprono la freccia; se lì c'è una pedina, dentro."""
    def libera(c, r):
        if not (0 <= r < len(row_nums)) or not (0 <= c < len(rows[row_nums[r]])):
            return False
        return (SYMBOLS.get(rows[row_nums[r]][c]) or {}).get("mode") != "unit"

    esito = []

    def detta(testo: str, riga: int) -> str:       # con le fasce, l'altezza sul terreno
        if not testo or not ann.get("fasce"):
            return testo
        return _sul_terreno(f"{testo} m", [row_nums[min(max(riga, 0), len(row_nums) - 1)]], ann).removesuffix(" m")

    for rampa in _scale(rows, row_nums, ann)[0]:
        sale = rampa["sale"]
        if not sale:
            continue
        c0, r0, w, h = _rettangolo(rampa["celle"])
        if rampa.get("piega"):
            fx, fy, lw, lh, largo_b, alto_a = _elle(rampa, ox, oy)
            largo = lambda t: _largo(f"{t} m", 12.5) + 10
            posti = ((detta(rampa["da"], r0), fx(-largo(rampa["da"]) / 2 - 3), fy(alto_a / 2)),
                     # in cima: nell'angolo vuoto della elle, di fianco al braccio che arriva
                     (detta(rampa["a"], r0 + h - 1), fx(lw - largo_b - largo(rampa["a"]) / 2 - 3), fy(alto_a + 13)))
            esito += [_pezzo_quota(t, cx, cy) for t, cx, cy in posti if t]
            continue
        dc, dr = {"E": (1, 0), "O": (-1, 0), "S": (0, 1), "N": (0, -1)}[sale]
        mc, mr = c0 + (w - 1) // 2, r0 + (h - 1) // 2
        cima = (c0 + w - 1 if dc > 0 else c0 if dc < 0 else mc, r0 + h - 1 if dr > 0 else r0 if dr < 0 else mr)
        piede = (c0 if dc > 0 else c0 + w - 1 if dc < 0 else mc, r0 if dr > 0 else r0 + h - 1 if dr < 0 else mr)
        for testo, qui, fuori in ((rampa["da"], piede, -1), (rampa["a"], cima, 1)):
            testo = detta(testo, qui[1])
            if not testo:
                continue
            oltre = (qui[0] + fuori * dc, qui[1] + fuori * dr)
            c, r = oltre if libera(*oltre) else qui
            cx, cy = ox + (c + 0.5) * CELL, oy + (r + 0.5) * CELL
            if dc:                  # in asse con la rampa, anche se è larga due
                cy = oy + (r0 + h / 2) * CELL
            else:
                cx = ox + (c0 + w / 2) * CELL
            largo = _largo(f"{testo} m", 12.5) + 10
            if (c, r) == oltre:     # tutta fuori dalla rampa: la punta della freccia resta in vista
                if dc:
                    cx = ox + (c0 + (w if fuori * dc > 0 else 0)) * CELL + fuori * dc * (largo / 2 + 3)
                else:
                    cy = oy + (r0 + (h if fuori * dr > 0 else 0)) * CELL + fuori * dr * 12
            esito.append(_pezzo_quota(testo, cx, cy))
    return esito


def _pezzo_quota(testo: str, cx: float, cy: float) -> str:
    largo = _largo(f"{testo} m", 12.5) + 10
    return (f'<g class="quota-scala" data-quota="{testo} m">'
            f'{_targa_quota(f"{testo} m", cx, cy, largo, 18, 12.5, 1.2)}</g>')


def _corpo_porta(celle: set, emoji: str, ox: int, oy: int) -> str:
    c0, r0, w, h = _rettangolo(celle)
    x, y, lw, lh = ox + c0 * CELL, oy + r0 * CELL, w * CELL, h * CELL
    orizz = lw >= lh
    spesso = min(CELL * 0.62, lh if orizz else lw)
    px, py, pw, ph = (x, y + (lh - spesso) / 2, lw, spesso) if orizz \
        else (x + (lw - spesso) / 2, y, spesso, lh)
    g = [f'<g class="porta">',
         f'<rect x="{_n(px)}" y="{_n(py)}" width="{_n(pw)}" height="{_n(ph)}" fill="#8a5a2b" '
         f'stroke="#f2e6c4" stroke-width="3"/>',
         f'<rect x="{_n(px)}" y="{_n(py)}" width="{_n(pw)}" height="{_n(ph)}" fill="none" '
         f'stroke="#1a140a" stroke-width="1.4"/>']
    mx, my = x + lw / 2, y + lh / 2
    g.append(f'<path d="M{_n(mx)} {_n(py)}v{_n(ph)}" stroke="#1a140a" stroke-width="2"/>' if orizz else
             f'<path d="M{_n(px)} {_n(my)}h{_n(pw)}" stroke="#1a140a" stroke-width="2"/>')
    if emoji == "🔒":
        g.append(f'<rect x="{_n(mx - 6)}" y="{_n(my - 3)}" width="12" height="10" rx="2" fill="#f2d16b" '
                 f'stroke="#1a140a" stroke-width="1.2"/><path d="M{_n(mx - 3.5)} {_n(my - 3)}v-2'
                 f'a3.5 3.5 0 0 1 7 0v2" fill="none" stroke="#1a140a" stroke-width="1.6"/>')
    g.append("</g>")
    return "".join(g)


_PENDIO = ('<pattern id="t_pendio" width="14" height="14" patternUnits="userSpaceOnUse">'
           '<path d="M1 12L7 4M8 13L13 6M3 3L5 1" stroke="#3b2e1e" stroke-width="1.1" '
           'fill="none" opacity="0.7"/></pattern>')


def _voce_corpo(emoji: str, lx: float, y: float) -> str:
    """Il campione di legenda dei manufatti disegnati a corpo continuo."""
    box = f'x="{_n(lx)}" y="{_n(y - 12)}" width="19" height="15"'
    if emoji == "⬛":
        return (f'<rect {box} fill="#cfc3a4" stroke="#1a140a" stroke-width="1.2"/>'
                + _falde(lx + 3, y - 9, 13, 9, ("#8d6a4e", "#6b4c36", "#2a1c10")))
    if emoji == "🎪":
        return (f'<rect {box} fill="#f7f1df" stroke="#1a140a"/>'
                + _falde(lx + 1, y - 11, 17, 13, ("#f7f1df", "#ded2b2", "#5a4a30")))
    if emoji == "🗼":
        return (f'<path d="{_anello(lx + 2, y - 12, 15, 15, 3.5)}" fill="#cfc3a4" fill-rule="evenodd" '
                f'stroke="#1a140a" stroke-width="1.2"/>')
    if emoji == "🧱":
        return _merlatura(lx, y - 9, 19, "N")
    if emoji == "🪜":
        return (f'<rect {box} fill="#eee6ce"/><path d="'
                + "".join(f"M{_n(lx + i * 4.75)} {_n(y - 12)}v15" for i in (1, 2, 3))
                + f'" stroke="#3a2f1e"/><path d="M{_n(lx)} {_n(y - 12)}h19M{_n(lx)} {_n(y + 3)}h19" '
                f'stroke="#14100a" stroke-width="2.4"/>')
    if _porta_a_battenti(emoji):
        return (f'<rect x="{_n(lx)}" y="{_n(y - 9)}" width="19" height="9" fill="#8a5a2b" stroke="#1a140a" '
                f'stroke-width="1.2"/><path d="M{_n(lx + 9.5)} {_n(y - 9)}v9" stroke="#1a140a"/>'
                + (f'<circle cx="{_n(lx + 9.5)}" cy="{_n(y - 4.5)}" r="3" fill="#f2d16b" stroke="#1a140a"/>'
                   if emoji == "🔒" else ""))
    if emoji == "🪨":
        return (f'<rect {box} fill="#b7a888" stroke="#4a3c26"/><rect {box} fill="url(#t_pendio)"/>'
                f'<circle cx="{_n(lx + 9.5)}" cy="{_n(y - 4.5)}" r="3.5" fill="#8d8270" stroke="#241c10"/>')
    return ""


def _tipo_capo(rows: dict, ann: dict, coord: tuple) -> str:
    """Il tipo di una creatura sul suo ingombro: dichiarato, o detto dal suo richiamo."""
    row_min = min(rows)
    for d in ann.get("ruoli", []):
        if (coord[0], coord[1] - row_min) in _area_zona(d, row_min) and d["ruolo"] in _VOCI_NEMICI:
            return d["ruolo"]
    riga = rows.get(coord[1], [])
    if coord[0] >= len(riga) or riga[coord[0]] not in _NEMICI_EMOJI:
        return ""
    qui = (coord[0], coord[1] - min(rows))
    for d in ann.get("ruoli", []):
        if d["ruolo"] in _VOCI_NEMICI and qui in _area_zona(d, min(rows)):
            return d["ruolo"]
    return next((_ruolo_nemico(m["text"]) for m in ann["marks"] if m["coord"] == coord), "")


def _disegno_capo(x: float, y: float, lato: int, sigla: str, margine: float = 0, capo: bool = True,
                  tipo: str = "") -> str:
    """Il capo nemico: occupa il suo ingombro, rombo grande e scuro col bordo
    doppio (nero e osso), così si stacca dai rombi rossi anche in grigio."""
    misura = lato * CELL
    cx, cy = x + misura / 2, y + misura / 2
    mezzo = misura / 2 - margine if lato > 1 else CELL * 0.62

    def rombo(r, attr):
        pts = f"{_n(cx)},{_n(cy - r)} {_n(cx + r)},{_n(cy)} {_n(cx)},{_n(cy + r)} {_n(cx - r)},{_n(cy)}"
        return f'<polygon points="{pts}" {attr}/>'

    corpo = CELL * 0.46 if lato == 1 else CELL * 0.3 * lato
    g = [f'<g class="capo" data-lato="{lato}">']
    if lato > 1:
        m = max(1.5, margine)
        g.append(f'<rect x="{_n(x + m)}" y="{_n(y + m)}" width="{_n(misura - 2 * m)}" height="{_n(misura - 2 * m)}" '
                 f'fill="#4a0d10" fill-opacity="0.22" stroke="#1a140a" stroke-width="2.4" stroke-dasharray="7 3"/>')
    g.append(rombo(mezzo, f'fill="{"#4a0d10" if capo else "#c8282e"}" stroke="#0d0906" stroke-width="3.5"'))
    g.append(rombo(mezzo - 4, 'fill="none" stroke="#f4ead0" stroke-width="1.8"'))
    segno = tipo and lato > 1        # sul rombo grande ci stanno il segno e la sigla
    if segno:
        g.append(_sagoma(tipo, cx, cy - mezzo * 0.3 if sigla else cy, mezzo * 0.55, "#fdf6e0"))
    if sigla:
        g.append(f'<text x="{_n(cx)}" y="{_n(cy + corpo * 0.36 + (mezzo * 0.28 if segno else 0))}" '
                 f'font-size="{_n(corpo * (0.8 if segno else 1))}" font-weight="bold" '
                 f'text-anchor="middle" fill="#fdf6e0">{_esc(sigla)}</text>')
    return "".join(g) + "</g>"


_VOCE_GENERALE = ("generale", "Generale o capo nominato: rombo nero grande, orlo rosso, col nome")


def _voce_generale(lx: float, y: float) -> str:
    cx, cy = lx + 9.5, y - 4.5
    pts = f"{_n(cx)},{_n(cy - 10)} {_n(cx + 10)},{_n(cy)} {_n(cx)},{_n(cy + 10)} {_n(cx - 10)},{_n(cy)}"
    return (f'<polygon points="{pts}" fill="#1a0c0c" stroke="#c8282e" stroke-width="2.4"/>'
            + _sagoma("generale", cx, cy, 11, "#fdf6e0"))


_VOCE_VOLO = ("volo", "Nemico in volo: rombo con le ali; il tratteggio è lo spazio che occupa in aria")


def _ali(cx: float, cy: float, mezzo: float, r: float) -> str:
    """Due ali da pipistrello, sagoma nostra, dal rombo al bordo dello spazio."""
    punti = [(0.6 * r, -0.4 * r), (mezzo - 1, -0.62 * mezzo), (mezzo - 3, -0.02 * mezzo),
             (0.76 * mezzo, -0.14 * mezzo), (0.66 * mezzo, 0.22 * mezzo), (0.48 * mezzo, 0.06 * mezzo),
             (0.6 * r, 0.45 * r)]
    return "".join(f'<polygon class="ala" points="{" ".join(f"{_n(cx + s_ * a)},{_n(cy + b)}" for a, b in punti)}" '
                   f'fill="#7d1a1f" stroke="#0d0906" stroke-width="1.8" stroke-linejoin="round"/>'
                   for s_ in (-1, 1))


def _quota_volo_stampa(cx: float, y: float, quota: str, corpo: float) -> str:
    """In stampa «in volo» e la quota vanno su due targhe a corpo leggibile."""
    alto = corpo * 1.15
    return "".join(_targa_quota(t, cx, y + i * alto, _largo(t, corpo) + 8, alto, corpo, 0.8)
                   for i, t in enumerate(("in volo", quota) if quota else ("in volo",)))


def _disegno_volante(x: float, y: float, lato: int, sigla: str, quota: str, capo: bool,
                     corpo_stampa: float = 0) -> str:
    misura = lato * CELL
    cx, cy, r = x + misura / 2, y + misura / 2 - 5, misura * 0.25
    scritta = f"in volo · {quota}" if quota else "in volo"
    largo = min(misura - 2, _largo(scritta, 10) + 8)

    def rombo(q, attr):
        return (f'<polygon points="{_n(cx)},{_n(cy - q)} {_n(cx + q)},{_n(cy)} {_n(cx)},{_n(cy + q)} '
                f'{_n(cx - q)},{_n(cy)}" {attr}/>')

    return (f'<g class="volante" data-lato="{lato}">'
            f'<rect x="{_n(x + 1.5)}" y="{_n(y + 1.5)}" width="{_n(misura - 3)}" height="{_n(misura - 3)}" '
            f'fill="#f4ead0" fill-opacity="0.45" stroke="#1a140a" stroke-width="1.8" stroke-dasharray="6 4"/>'
            + _ali(cx, cy, misura / 2, r)
            + rombo(r, f'fill="{"#4a0d10" if capo else "#c8282e"}" stroke="#0d0906" stroke-width="2.6"')
            + rombo(r - 3, 'fill="none" stroke="#f4ead0" stroke-width="1.3"')
            + (f'<text x="{_n(cx)}" y="{_n(cy + r * 0.34)}" font-size="{_n(r * 0.92)}" font-weight="bold" '
               f'text-anchor="middle" fill="#fdf6e0">{_esc(sigla)}</text>' if sigla else "")
            + (_quota_volo_stampa(cx, y + misura - corpo_stampa * 0.3, quota, corpo_stampa) if corpo_stampa else
               _targa_quota(scritta, cx, y + misura - 9.5, largo, 13, 10, 0.8) if quota else
               f'<rect x="{_n(cx - largo / 2)}" y="{_n(y + misura - 16)}" width="{_n(largo)}" height="13" rx="3" '
               f'fill="{PAPER}" stroke="#1a140a" stroke-width="0.6"/>'
               f'<text x="{_n(cx)}" y="{_n(y + misura - 6)}" font-size="10" font-weight="bold" '
               f'text-anchor="middle" fill="#2c2313">{scritta}</text>') + "</g>")


def _di_acido(k: dict) -> bool:
    return "acid" in k["zona"].get("text", "").lower()


# il soffio di acido: fondo acido, righe oblique e gocce, così si legge anche in grigio
_PAT_ACIDO = ('<defs><pattern id="pat_acido" width="28" height="28" patternUnits="userSpaceOnUse">'
              '<rect width="28" height="28" fill="#d9e021" fill-opacity="0.3"/>'
              '<path d="M-2 16L16 -2M-2 30L30 -2M12 30L30 12" stroke="#1f3d0c" stroke-width="1.7" '
              'stroke-opacity="0.8"/><path d="M21 16C23 20 25 21 25 23A4 4 0 0 1 17 23C17 21 19 20 21 16Z" '
              f'fill="#1f3d0c" stroke="{PAPER}" stroke-width="1.2"/></pattern></defs>')


def _voce_acido(lx: float, y: float) -> str:
    return (_PAT_ACIDO + f'<rect x="{_n(lx)}" y="{_n(y - 13)}" width="19" height="17" fill="url(#pat_acido)" '
            f'stroke="#1f3d0c" stroke-width="2.4" stroke-dasharray="6 3"/>')


def _linea_di_celle(a: tuple, b: tuple) -> list:
    """Le caselle di una linea retta fra due (Bresenham): (colonna, riga dei dati)."""
    (c0, r0), (c1, r1) = a, b
    n = max(abs(c1 - c0), abs(r1 - r0))
    return [(round(c0 + (c1 - c0) * i / n), round(r0 + (r1 - r0) * i / n)) for i in range(n + 1)] if n else [a]


def _strisciate(rows: dict, ann: dict, ox: float, oy: float) -> list[str]:
    """«@acido»: il soffio a terra, caselle col tratteggio di acido; dove passa su un muro, la breccia."""
    row_min, esito = min(rows), []
    for striscia in ann["acidi"]:
        celle = {(c, rn - row_min) for c, rn in _linea_di_celle(striscia["a"], striscia["b"])}
        muri = [(c, r) for c, r in sorted(celle) if 0 <= r < len(rows)
                and c < len(rows[r + row_min]) and rows[r + row_min][c] in ("🏰", "🧱")]
        rotto = "".join(
            f'<path class="breccia" transform="translate({_n(ox + c * CELL)} {_n(oy + r * CELL)})" '
            f'd="M3 4L13 9L9 15L22 13L25 24L14 20L6 25L8 16Z" fill="{PAPER}" stroke="#1a140a" stroke-width="1.8"/>'
            for c, r in muri)
        esito.append(f'<g class="strisciata-acido" data-caselle="{len(celle)}">{_PAT_ACIDO}'
                     f'<path d="{_quadrati(celle, ox, oy)}" fill="url(#pat_acido)"/>'
                     f'<path d="{_bordo(celle, ox, oy)}" stroke="#1f3d0c" stroke-width="2.6" '
                     f'stroke-dasharray="9 5" fill="none"/>{rotto}</g>')
    return esito


def _tratti_di_rotta(ann: dict, ox: float, oy: float, row_min: int, corpo: float = 13) -> list[str]:
    """«@tratto»: un pezzo di rotta con la sua targa (numero e quota) e la punta."""
    def px(p):
        return ox + (p[0] - 0.5) * CELL, oy + (p[1] - row_min + 0.5) * CELL

    linee, targhe = [], []
    for t in ann["tratti"]:
        pts = [px(p) for p in t["punti"]]
        d = "M" + "L".join(f"{_n(x)} {_n(y)}" for x, y in pts)
        punta = ""
        if len(pts) > 1:
            (x0, y0), (x1, y1) = pts[-2], pts[-1]
            a = math.atan2(y1 - y0, x1 - x0)
            ali = [(x1 - 17 * math.cos(a + q), y1 - 17 * math.sin(a + q)) for q in (-0.45, 0.45)]
            punta = (f'<polygon points="{_n(x1)},{_n(y1)} ' + " ".join(f"{_n(x)},{_n(y)}" for x, y in ali)
                     + f'" fill="{t["colore"]}" stroke="{PAPER}" stroke-width="1.5"/>')
        linee.append(f'<path d="{d}" fill="none" stroke="{PAPER}" stroke-width="7" stroke-linejoin="round"/>'
                     f'<path d="{d}" fill="none" stroke="{t["colore"]}" stroke-width="3.6" '
                     f'stroke-linejoin="round"/>{punta}')
        x, y = px(t["targa"])
        largo = _largo(t["etichetta"], corpo) + corpo + 1
        alto = corpo * 20 / 13
        targhe.append(f'<g class="tratto">{punta}<rect x="{_n(x - largo / 2)}" y="{_n(y - alto / 2)}" width="{_n(largo)}" '
                      f'height="{_n(alto)}" rx="4" fill="{PAPER}" stroke="{t["colore"]}" stroke-width="2.4"/>'
                      f'<text x="{_n(x)}" y="{_n(y + corpo * 0.354)}" font-size="{_n(corpo)}" font-weight="bold" '
                      f'text-anchor="middle" fill="#1a140a">{_esc(t["etichetta"])}</text></g>')
    return ['<g class="rotta">' + "".join(linee) + "</g>", *targhe] if linee else []


def _disegno_alleato_grande(x: float, y: float, lato: int, sigla: str) -> str:
    misura = lato * CELL
    cx, cy = x + misura / 2, y + misura / 2
    return (f'<g class="alleato-grande" data-lato="{lato}"><rect x="{_n(x + 1.5)}" y="{_n(y + 1.5)}" '
            f'width="{_n(misura - 3)}" height="{_n(misura - 3)}" fill="#1f5fbf" fill-opacity="0.2" '
            f'stroke="#1a140a" stroke-width="2.4" stroke-dasharray="7 3"/>'
            f'<circle cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(misura / 2 - 4)}" fill="#1f5fbf" stroke="#0d1b33" '
            f'stroke-width="3"/>'
            + (f'<text x="{_n(cx)}" y="{_n(cy + lato * CELL * 0.11)}" font-size="{_n(lato * CELL * 0.3)}" '
               f'font-weight="bold" text-anchor="middle" fill="#fdf6e0">{_esc(sigla)}</text>' if sigla else "")
            + "</g>")


def _taglie_sole(rows: dict, ann: dict) -> dict:
    """{casella: lato} di ogni pedina con una taglia dichiarata; una casella già
    dentro l'ingombro di un'altra (un dato doppio) non ne disegna una seconda."""
    esito: dict = {}
    presi: set = set()
    principali = {m["coord"] for m in ann["marks"] if m.get("capo") or m["coord"] in ann["volo"] or m.get("sigla")}
    for coord in sorted(ann["taglie"], key=lambda p: (p not in principali, p[1], p[0])):
        c, rn = coord
        riga = rows.get(rn, [])
        lato = LATO_TAGLIA.get(ann["taglie"][coord], 1)
        celle = _ingombro(coord, lato)
        if lato > 1 and c < len(riga) and (SYMBOLS.get(riga[c]) or {}).get("mode") == "unit" and not celle & presi:
            esito[coord] = lato
            presi |= celle
    return esito


_VOCE_RINFORZATA = ("rinforzata", "Porta di legno rinforzata di ferro, sbarrata: si abbatte (non è di ferro)")
_VOCE_ACIDO = ("acido", "Soffio di acido: righe oblique con gocce e bordo a tratti sui quadretti presi")


def _voce_volo(lx: float, y: float) -> str:
    cx, cy = lx + 9.5, y - 4.5
    return (_ali(cx, cy, 10, 4) + f'<polygon points="{_n(cx)},{_n(cy - 5)} {_n(cx + 5)},{_n(cy)} {_n(cx)},'
            f'{_n(cy + 5)} {_n(cx - 5)},{_n(cy)}" fill="#c8282e" stroke="#0d0906" stroke-width="1.2"/>')


# --- R-346: una sola fonte dei simboli, per pergamena e pianta ----------------

def _creature(rows: dict, ann: dict, sigle: dict) -> dict:
    """{casella: lato} delle pedine che occupano il loro ingombro: capi, nemici in
    volo e ogni unità con una taglia dichiarata."""
    capi = {m["coord"]: LATO_TAGLIA.get(ann["taglie"].get(m["coord"], ""), 1)
            for m in ann["marks"] if m["coord"] in ann["volo"] or (m.get("capo") and m["coord"] in sigle)}
    capi.update(_taglie_sole(rows, ann))
    return capi


_ALLEATO_RE = re.compile(r"\balleat[oaie]\b", re.IGNORECASE)


def _alleata(emoji: str, coord: tuple, ann: dict) -> bool:
    """Il tondo blu, o una pedina non nemica che un suo richiamo dice alleata."""
    if emoji == "🔵":
        return True
    celle = _ingombro(coord, LATO_TAGLIA.get(ann["taglie"].get(coord, ""), 1))
    return emoji not in _NEMICI_EMOJI and any(m["coord"] in celle and _ALLEATO_RE.search(m["text"])
                                              for m in ann["marks"])


def _disegno_creatura(emoji: str, coord: tuple, ann: dict, x: float, y: float, lato: int, sigla: str,
                      corpo_stampa: float = 0, tipo: str = "") -> str:
    """Alleato grande, creatura in volo o capo: chi è lo dicono i dati."""
    capo = any(m["coord"] == coord and m.get("capo") for m in ann["marks"])
    generale = next((m["generale"] for m in ann["marks"] if m["coord"] == coord and m.get("generale")), "")
    if generale and coord not in ann["volo"] and not _alleata(emoji, coord, ann):
        sopra = any(m.get("targa_sopra") for m in ann["marks"] if m["coord"] == coord)
        return _disegno_generale(x, y, lato, generale, corpo_stampa, sopra, ann.get("scala"))
    if coord in ann["volo"]:
        return _disegno_volante(x, y, lato, sigla, ann["volo"][coord], capo, corpo_stampa)
    if _alleata(emoji, coord, ann):
        return _disegno_alleato_grande(x, y, lato, sigla)
    return _disegno_capo(x, y, lato, sigla, capo=capo, tipo=tipo)


_ROMBO_IN_CASELLA = 0.87 / 1.18


def _disegno_pedina(emoji: str, cx: float, cy: float, nominato: bool, sigla: str = "",
                    ruolo: str = "", raggio: float = 0, scuro: bool = False) -> str:
    """Il segnalino di una casella: la forma dice l'appartenenza; il nominato è
    dorato, con l'anello e, se si legge, la sigla (in stampa c'è il richiamo)."""
    mezzo = raggio or CELL / 2       # metà dell'ingombro: il segno lo riempie fino ai bordi
    rr = CELL * 0.43 if nominato else mezzo - 0.5
    nemico = not nominato and emoji in ("🔴", "⚫")
    if nemico:      # il rombo sporge di 1,18 volte: deve stare nella casella (misura_resa, segnalino)
        rr = (mezzo - 0.5) * _ROMBO_IN_CASELLA
    g = [f'<ellipse cx="{cx + 1.4}" cy="{cy + 2.2}" rx="{rr}" ry="{rr * 0.82}" fill="#241c10" opacity="0.3"/>']
    if not nominato:
        tinta = "#a3161c" if emoji in _NEMICI_EMOJI or emoji == "⚫" else SYMBOLS[emoji]["fill"]
        g.insert(0, f'<rect class="impronta" x="{_n(cx - mezzo)}" y="{_n(cy - mezzo)}" width="{_n(2 * mezzo)}" '
                    f'height="{_n(2 * mezzo)}" fill="none" stroke="{tinta}" stroke-width="0.8"/>')
    if nominato and scuro and emoji in ("🔴", "⚫"):
        g.append(_forma_unita("⚫", cx, cy, rr, fill="#1a0c0c").replace('stroke="#241c10" stroke-width="1.6"',
                                                                       'stroke="#c8282e" stroke-width="3.2"'))
        g.append(f'<text x="{_n(cx)}" y="{_n(cy + CELL * 0.15)}" font-size="{_n(CELL * 0.4)}" '
                 f'font-weight="bold" text-anchor="middle" fill="#fdf6e0">{_esc(sigla)}</text>')
    elif nominato:
        g.append(f'<circle class="pedina-nominata" cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(rr + 3.2)}" fill="none" '
                 f'stroke="#f2d16b" stroke-width="2.4"/>')
        g.append(_forma_unita(emoji, cx, cy, rr, fill="#f2d16b"))
        if " o " in sigla:       # «BORIN o YRSA»: due righe, per restare stretta
            primo, secondo = sigla.split(" o ", 1)
            largo = max(_largo(primo, 10), _largo("o " + secondo, 10)) + 8
            g.append(f'<rect class="targa-nome" x="{_n(cx - largo / 2)}" y="{_n(cy - 12)}" width="{_n(largo)}" height="25" '
                     f'rx="4" fill="#f2d16b" stroke="#1a140a" stroke-width="1.4"/>'
                     + "".join(f'<text x="{_n(cx)}" y="{_n(cy + dy)}" font-size="10" font-weight="bold" '
                               f'text-anchor="middle" fill="#1a140a">{_esc(t)}</text>' for t, dy in ((primo, -2), ("o " + secondo, 9))))
        elif len(sigla) > 3:       # il nome intero: in una targhetta d'oro, più larga della casella
            largo = _largo(sigla, 11) + 8
            g.append(f'<rect class="targa-nome" x="{_n(cx - largo / 2)}" y="{_n(cy - 8)}" width="{_n(largo)}" height="16" '
                     f'rx="4" fill="#f2d16b" stroke="#1a140a" stroke-width="1.4"/><text x="{_n(cx)}" y="{_n(cy + 4)}" '
                     f'font-size="11" font-weight="bold" text-anchor="middle" fill="#1a140a">{_esc(sigla)}</text>')
        elif sigla:
            g.append(f'<text x="{_n(cx)}" y="{_n(cy + CELL * 0.17)}" font-size="{_n(CELL * 0.46)}" '
                     f'font-weight="bold" text-anchor="middle" fill="#1a140a">{_esc(sigla)}</text>')
    elif ruolo:
        g.append(_disegno_ruolo(emoji, cx, cy, rr, ruolo))
    else:
        g.append(_forma_unita(emoji, cx, cy, rr, fill=f'url(#{_grad_id(SYMBOLS[emoji]["fill"])})'))
        if nemico:      # il filo chiaro tiene il contrasto sul terreno scuro
            g.append(_forma_unita(emoji, cx, cy, rr * 0.66).replace(
                'stroke="#241c10" stroke-width="1.6"', 'stroke="#ffffff" stroke-width="1.2" opacity="0.41"'))
        if emoji == "🔵":
            g.append(f'<circle cx="{cx}" cy="{cy}" r="{rr - 2.4}" fill="none" stroke="#ffffff" '
                     f'stroke-width="0.9" opacity="0.55"/>')
    return "".join(g)


def _torri_tonde_svg(rows: dict, row_nums: list, ann: dict, torri: list, ox: float, oy: float) -> tuple[list, set]:
    """(le torri tonde, le caselle che assorbono)."""
    svg, prese = [], set()
    cammini = _camminamenti(rows, row_nums, ann)
    for dato, (cc, rr) in _torri_tonde(rows, row_nums, ann, torri):
        cx, cy = ox + (cc + 0.5) * CELL, oy + (rr + 0.5) * CELL
        porte = _porte_tonda((cc, rr), cammini, ox, oy)
        scala = bool(porte) or any("chiocciola" in z["text"].lower() and dato in _area_zona(z, row_nums[0])
                                   for z in ann["zones"])
        svg.append(_corpo_torre_tonda(cx, cy, 1.5 * CELL, porte, scala))
        prese |= {dato} | {(c, r) for r, rn in enumerate(row_nums) for c, e in enumerate(rows[rn])
                           if e and (e.startswith("☁") or e == "🪨") and _tocca_tonda((cc, rr), (c, r))}
    return svg, prese


def _porte_tonda(centro: tuple, cammini: list, ox: float, oy: float) -> list:
    """I punti verso cui guardano le porte di una torre tonda: uno per ogni
    braccio di camminamento che arriva al suo cerchio."""
    cc, rr = centro
    punti = []
    for k in cammini:
        asse = 0 if k["lato"] in "NS" else 1      # il camminamento corre lungo x o lungo y
        for verso in (-1, 1):
            braccio = [p for p in k["celle"] if 1.4 < verso * (p[asse] - centro[asse]) <= 2.6
                       and math.dist(p, centro) <= 2.8]
            if braccio:
                c, r = (sum(v) / len(braccio) for v in zip(*braccio))
                punti.append((ox + (c + 0.5) * CELL, oy + (r + 0.5) * CELL))
    return punti


def _voci_simboli(rows: dict, row_nums: list, ann: dict, stampa: bool) -> tuple[list, set]:
    """(voci di legenda dei disegni, simboli che una voce sostituisce)."""
    cammini = _camminamenti(rows, row_nums, ann)
    voci, sostituiti = [], set()
    if cammini:
        voci = list(_VOCI_CAMMINO[:2 if any(k["passo"] for k in cammini) else 1])
    if ponti := _ponti(rows, row_nums, ann):
        if di_pietra := [p for p in ponti if p["pietra"]]:
            voci.append(("ponte-pietra", "Ponte di pietra: lastre, senza parapetti"))
            lastre = {c for p in di_pietra for c in p["celle"]}
            if all((c, r) in lastre for r, rn in enumerate(row_nums)
                   for c, e in enumerate(rows[rn]) if e == "🌉"):
                sostituiti.add("🌉")
        if legno := [p for p in ponti if not p["pietra"]]:
            voci.append(("ponte", "Ponte levatoio: impalcato di tavole, assi di bordo e catene")
                        if all(p["intero"] for p in legno) else _VOCE_PONTE)
    # le quote di torri e rampe in stampa stanno nel testo delle zone
    targhette = not stampa and bool(
        any(q for _, q in _torri(rows, row_nums, ann)) or any(k["quota"] for k in cammini)
        or any(r["da"] or r["a"] for r in _scale(rows, row_nums, ann)[0] if r["sale"]))
    if ann.get("fasce"):
        voci.extend(_voci_quote_fasce(ann, targhette or bool(ann.get("livelli"))))
    elif targhette:
        voci.append(_VOCE_QUOTE)
    if _ghiaioni(rows, row_nums, cammini, ann):
        voci.append(_VOCE_GHIAIONE)
    if _porte_di_ferro(row_nums, ann) or ann["porte"]:
        voci.append(_VOCE_FERRO)
    ruoli = _ruoli(rows, ann)
    capi = _creature(rows, ann, _sigle_mappa(ann, {(c, rn) for rn, riga in rows.items() for c, e in enumerate(riga)
                                                   if e in _NEMICI_EMOJI}))
    generali = {m["coord"] for m in ann["marks"] if m.get("generale") and m["coord"] in capi
                and m["coord"] not in ann["volo"]
                and not _alleata(rows[m["coord"][1]][m["coord"][0]], m["coord"], ann)}
    presenti = set(ruoli.values()) | {q for d in ann.get("forze", []) for _, q in d["parti"]} | {t for coord, lato in capi.items()
                                      if lato > 1 and coord not in ann["volo"] and coord not in generali
                                      and (t := _tipo_capo(rows, ann, coord))}
    fauci = any("fauci" in m["text"].lower() for m in ann["marks"])
    voci += [(ruolo, voce + (f" · {_TAGLIE_NOME[lato]}" if (lato := _LATO_RUOLO.get(ruolo))
                             and (ruolo != "drago" or fauci) else ""))
             for ruolo, voce in _VOCI_RUOLO.items() if ruolo in presenti]
    coperte = {p for coord, lato in capi.items() for p in _ingombro(coord, lato)}
    for e in ("🔴", "🟡", "🟣"):
        celle = {(c, rn - row_nums[0]) for rn, riga in rows.items() for c, x in enumerate(riga)
                 if x == e and (c, rn) not in coperte} - _nelle_forze(ann, row_nums[0])
        if any(x == e for riga in rows.values() for x in riga) and all(ruoli.get(p) in _VOCI_NEMICI for p in celle):
            sostituiti.add(e)
    if generali:
        voci.append(_VOCE_GENERALE)
    if ann["volo"]:
        voci.append(_VOCE_VOLO)
    if any(tipo == "rinforzata" for z in ann["torrette"] for tipo, _ in z["porte"]):
        voci.append(_VOCE_RINFORZATA)
    # un cartiglio di soli numeri: qui si legge quale segno conta chi
    for d in ann.get("composizioni", []):
        if d["titolo"] in ann.get("cartigli_stretti", ()):
            voci += [(f"cart:{q}", f"Cartiglio {d['titolo']}: {n} {v or _NOMI_TRUPPA.get(q, ('nano', 'nani'))[n != 1]}")
                     for n, q, v in d["voci"]]
    if _cantatrici(rows, ann):
        voci.append(_VOCE_CANTATRICE)
    if bersagli := _bersagli(rows, row_nums, ann):
        nomi = set(bersagli.values())
        voci += [v for v in (_VOCE_BALISTA, _VOCE_CATAPULTA, _VOCE_CURVA, _VOCE_CARRO, _VOCE_ARIETE) if v[0] in nomi]
        for emoji_ in _CON_SEGNO:
            detti = [c for c in bersagli if rows[row_nums[c[1]]][c[0]] == emoji_]
            if detti and len(detti) == sum(riga.count(emoji_) for riga in rows.values()):
                sostituiti.add(emoji_)
    if ann["pedine"]:
        voci.append(("pedine", f"1 pedina = {ann['pedine']} creature nei reparti; "
                               "le creature Grandi o più e i capi: una pedina ciascuno"))
    if ann["crepe"]:
        voci.append(_VOCE_CREPE)
    if ann["tende"]:
        voci.append(_VOCE_TENDA)
    if ann["dirupi"]:
        voci.append(_VOCE_DIRUPO)
        sotto = {(c, r) for d in ann["dirupi"] for c, r in _area_zona(d, row_nums[0])}
        for emoji_ in ("⛰", "🟥"):      # il fondo coperto per intero dal vuoto non va in legenda
            sue = {(c, r) for r, rn in enumerate(row_nums) for c, e in enumerate(rows[rn]) if e == emoji_}
            if sue <= sotto:
                sostituiti.add(emoji_)
    return voci, sostituiti


def _voce_congegno(chiave: str, lx: float, y: float) -> str:
    if chiave == "capo-nemico":
        return (f'<polygon points="{_n(lx + 9)},{_n(y - 14)} {_n(lx + 19)},{_n(y - 4)} {_n(lx + 9)},{_n(y + 6)} {_n(lx - 1)},{_n(y - 4)}" '
                f'fill="#1a0c0c" stroke="#c8282e" stroke-width="2.4"/>')
    if chiave == "nostri":
        return f'<circle cx="{_n(lx + 9)}" cy="{_n(y - 4)}" r="8" fill="#f2d16b" stroke="#1a140a" stroke-width="1.4"/>'
    if chiave == "fossa":
        return (f'<rect x="{_n(lx)}" y="{_n(y - 12)}" width="19" height="15" rx="2" fill="#5a3e28" stroke="#1a140a"/>'
                f'<path d="M{_n(lx + 3)} {_n(y)}l3 -9l3 9zM{_n(lx + 10)} {_n(y)}l3 -9l3 9z" fill="#e1cda0"/>')
    if chiave == "tronco":
        return (f'<rect x="{_n(lx)}" y="{_n(y - 9)}" width="20" height="9" rx="4" fill="#8a5a32" stroke="#1a140a"/>'
                f'<ellipse cx="{_n(lx + 16)}" cy="{_n(y - 4.5)}" rx="2" ry="3" fill="none" stroke="#3b2614"/>')
    return (f'<polygon points="{_n(lx + 1)},{_n(y - 2)} {_n(lx + 6)},{_n(y - 12)} {_n(lx + 16)},{_n(y - 11)} {_n(lx + 19)},{_n(y - 1)} '
            f'{_n(lx + 10)},{_n(y + 2)}" fill="#8c867a" stroke="#1a140a"/><path d="M{_n(lx)} {_n(y - 6)}h20" stroke="#6b3f14" stroke-width="2.4"/>')


def _voce_simbolo(chiave: str, lx: float, y: float) -> str:
    if chiave in ("fossa", "tronco", "legati", "nostri", "capo-nemico"):
        return _voce_congegno(chiave, lx, y)
    disegna = {"ponte": _voce_ponte, "quote": _voce_quote, "ghiaione": _voce_ghiaione, "volo": _voce_volo,
               "balista": _voce_balista, "catapulta": _voce_catapulta,
               "curva": _voce_curva, "carro": _voce_carro, "ariete": _voce_ariete, "crepe": _voce_crepe, "tenda": _voce_tenda, "dirupo": _voce_dirupo, "pedine": _voce_pedine, "ponte-pietra": _voce_ponte_pietra, "generale": _voce_generale, "acido": _voce_acido, "rinforzata": _voce_rinforzata, "cantatrice": _voce_cantatrice, "ferro": _voce_ferro}.get(chiave)
    if chiave in _VOCI_RUOLO:
        return _voce_ruolo(chiave, lx, y)
    if chiave.startswith("cart:"):
        ruolo = chiave.removeprefix("cart:")
        return (_forma_unita("🔵", lx + 9.5, y - 4.5, 7, fill=SYMBOLS["🔵"]["fill"]) if ruolo == "-"
                else _disegno_ruolo("🔵", lx + 9.5, y - 4.5, 8, ruolo))
    if chiave.startswith("terreno:"):
        return _voce_terreno(chiave.removeprefix("terreno:"), lx, y)
    return disegna(lx, y) if disegna else _voce_cammino(chiave, lx, y)


# --- R-346: torri tonde -------------------------------------------------------

def _tocca_tonda(centro: tuple, cella_: tuple) -> bool:
    """Il cerchio di tre caselle entra nella casella per più di uno spigolo."""
    return math.hypot(max(abs(centro[0] - cella_[0]) - 0.5, 0), max(abs(centro[1] - cella_[1]) - 0.5, 0)) < 1.4


def _torri_tonde(rows: dict, row_nums: list, ann: dict, torri: list) -> list[tuple[tuple, tuple]]:
    """(casella del dato, casella centrale) delle torri di una casella sola: si
    disegnano tonde e larghe tre, dove non coprono pedine, campane, porte o scale,
    sporgendo verso il bordo della mappa."""
    dentro = set().union(set(), *(area for area, _ in torri))
    celle = {(c, r) for r, rn in enumerate(row_nums) for c, e in enumerate(rows[rn]) if e == "🗼"}
    occupate = {(c + i, rn - row_nums[0] + j): 10 for c, rn in ann["taglie"]     # campane e creature pesano
                for i in range(LATO_TAGLIA[ann["taglie"][(c, rn)]])
                for j in range(LATO_TAGLIA[ann["taglie"][(c, rn)]])}
    for r, rn in enumerate(row_nums):
        for c, e in enumerate(rows[rn]):
            if e not in (None, "🗼", "🪨") and not e.startswith("☁"):      # roccia e cielo sono fondo
                unita = (SYMBOLS.get(e) or {}).get("mode") == "unit"
                if unita or e in ("🔔", "🪜") or _porta_a_battenti(e):
                    occupate[(c, r)] = 10
                elif (SYMBOLS.get(e) or {}).get("mode") == "icon":
                    occupate[(c, r)] = 1
    n_cols, n_rows = max(len(rows[rn]) for rn in row_nums), len(row_nums)
    esito = []
    for comp in _componenti(celle - dentro):
        if len(comp) != 1:
            continue
        ((c, r),) = comp
        passi = [k / 2 for k in range(-3, 4)]
        posti = [(c + a, r + b) for a in passi for b in passi
                 if 1 <= c + a <= n_cols - 2 and 1 <= r + b <= n_rows - 2 and _tocca_tonda((c + a, r + b), (c, r))]
        if posti:
            centro = min(posti, key=lambda p: (
                sum(peso for cella_, peso in occupate.items() if _tocca_tonda(p, cella_)),
                math.hypot(p[0] - c, p[1] - r),
                -(((p[0] - (n_cols - 1) / 2) / n_cols) ** 2 + ((p[1] - (n_rows - 1) / 2) / n_rows) ** 2)))
            esito.append(((c, r), centro))
    return esito


def _corpo_torre_tonda(cx: float, cy: float, raggio: float, porte: "list | None" = None,
                       scala: bool = True) -> str:
    """La torre come nelle mappe: anello di muro spesso, merli lungo il cerchio,
    scala a chiocciola al centro, ombra a sud-est; la porta è nel muro."""
    spesso = min(14.0, raggio * 0.3)
    g = [f'<g class="torre-tonda" data-cx="{_n(cx)}" data-cy="{_n(cy)}" data-r="{_n(raggio)}">',
         f'<circle cx="{_n(cx + 5)}" cy="{_n(cy + 7)}" r="{_n(raggio)}" fill="#1a140a" opacity="0.42"/>',
         f'<circle class="muro" cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(raggio)}" fill="#a89c84" stroke="#1a140a" '
         f'stroke-width="2.6"/>',
         f'<circle cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(raggio - spesso)}" fill="#c6bda6" stroke="#1a140a" '
         f'stroke-width="2"/>']
    soglie = [math.atan2(py - cy, px - cx) for px, py in porte or ()]
    n = max(8, int(2 * math.pi * raggio / 17))
    for i in range(n):
        ang = 2 * math.pi * i / n
        if any(abs(math.remainder(ang - a, 2 * math.pi)) < 14 / raggio for a in soglie):
            continue
        g.append(f'<rect class="merlo" x="{_n(cx + raggio - 7)}" y="{_n(cy - 4.5)}" width="9" height="9" '
                 f'transform="rotate({_n(math.degrees(ang))} {_n(cx)} {_n(cy)})" fill="#f1e8cc" stroke="#1a140a" '
                 f'stroke-width="1.5"/>')
    for a in soglie:
        g.append(f'<g class="porta-a-terra" transform="rotate({_n(math.degrees(a))} {_n(cx)} {_n(cy)})">'
                 f'<rect x="{_n(cx + raggio - spesso - 1)}" y="{_n(cy - 12)}" width="{_n(spesso + 2)}" height="24" '
                 f'fill="#bab29e"/><rect x="{_n(cx + raggio - spesso / 2 - 3)}" y="{_n(cy - 10)}" width="6" '
                 f'height="20" fill="#a8682c" stroke="#1a140a" stroke-width="1.4"/>'
                 + "".join(f'<rect x="{_n(cx + raggio - spesso - 1)}" y="{_n(cy + s_ * 12 - 2)}" '
                           f'width="{_n(spesso + 2)}" height="4" fill="#d8ceb2" stroke="#1a140a" stroke-width="1.4"/>'
                           for s_ in (-1, 1)) + "</g>")
    if raggio < 50 and scala:      # nella torre grande la chiocciola viene dai dati
        g.append(_chiocciola_di_torre(cx, cy, raggio - spesso - 5))
    g.append("</g>")
    return "".join(g)


def _tonda(area: set, ann: dict, row_min: int) -> bool:
    return any("tonda" in z["text"].lower() and _area_zona(z, row_min) == area for z in ann["zones"])


# --- R-346: torri e bastioni --------------------------------------------------

_TORRE_RE = re.compile(r"(Bastione|Torre|B\d)\b")
_QUOTE_RE = (r"(\+\d+(?:,\d+)? m)\b", r"(\d+(?:,\d+)? m) sul ", r"\balt[aoie] (\d+(?:,\d+)? m)\b")
_LATO_TORRE = 4     # celle: sotto questo lato la zona non è un corpo di torre
_SPESSORE = 9       # px del muro perimetrale
_SOTTO_LA_TORRE = 12    # px: oltre l'ombra del corpo


def _quota(testo: str) -> str:
    """La quota scritta nel testo della zona; vuota se i dati non la dicono."""
    for modello in _QUOTE_RE:
        m = re.search(modello, testo)
        if m:
            return m.group(1)
    return ""


_COL_SEGNO_RE = re.compile(r"\b(?:a|da|terrazza a)\s+\+\d")


def _sul_terreno(quota: str, righe: list, ann: dict) -> str:
    """Con le fasce di terreno ai margini la targhetta dice l'altezza sulla
    fascia in cui sta. Fuori da ogni fascia, o sotto il terreno: senza targhetta."""
    if not quota.startswith("+"):
        return quota                # è già un'altezza
    riga = sorted(righe)[len(righe) // 2]
    base = next((f["quota"] for f in ann["fasce"] if f["da"] <= riga <= f["a"] and not f["margine"]), "")
    if not base:
        return ""
    numero = lambda t: float(t.split()[0].replace(",", "."))
    alto = numero(quota) - numero(base)
    return f"{alto:g} m".replace(".", ",") if alto >= 0 else ""


def _quota_in_pianta(quota: str, ann: dict, righe: "list | None" = None) -> str:
    """Un solo sistema di quote per mappa: se i dati ne danno col segno (dal piano
    zero), un'altezza senza segno non ha targhetta e resta scritta nel testo."""
    if quota and ann.get("fasce") and righe:
        return _sul_terreno(quota, righe, ann)
    if quota and not quota.startswith("+") and any(_COL_SEGNO_RE.search(z["intero"]) for z in ann["zones"]):
        return ""
    return quota


def _torri(rows: dict, row_nums: list, ann: dict) -> list[tuple[set, str]]:
    """Le zone che si chiamano bastione o torre e hanno celle di pedana o di
    torre, più ogni rettangolo di caselle torre di almeno 2 × 2: (celle, quota)."""
    esito = []
    for z in ann["zones"]:
        (ac, ar), (bc, br) = z["a"], z["b"]
        c0, c1 = sorted((ac, bc))
        r0, r1 = sorted((ar - row_nums[0], br - row_nums[0]))
        if not _TORRE_RE.match(z["text"]) or min(c1 - c0, r1 - r0) + 1 < _LATO_TORRE:
            continue
        area = {(c, r) for c in range(c0, c1 + 1) for r in range(r0, r1 + 1)}
        if any(0 <= r < len(row_nums) and c < len(rows[row_nums[r]])
               and rows[row_nums[r]][c] in ("🔳", "🗼") for c, r in area):
            esito.append((area, _quota_in_pianta(_quota(z["text"]), ann, [row_nums[r] for _, r in area])))
    presi = set().union(set(), *(area for area, _ in esito))
    celle = {(c, r) for r, rn in enumerate(row_nums) for c, e in enumerate(rows[rn]) if e == "🗼"}
    for comp in _componenti(celle - presi):
        _, _, w, h = _rettangolo(comp)
        if min(w, h) >= 2 and len(comp) == w * h:
            esito.append((set(comp), ""))
    return esito


def _anello(x: float, y: float, w: float, h: float, s: float) -> str:
    return (f'M{_n(x)} {_n(y)}h{_n(w)}v{_n(h)}h{_n(-w)}Z'
            f'M{_n(x + s)} {_n(y + s)}v{_n(h - 2 * s)}h{_n(w - 2 * s)}v{_n(2 * s - h)}Z')


def _contatti(celle: set, cammini: list, gradini: "set | None" = None) -> list:
    """(lato, cella della torre, unito) dove un camminamento le sta accanto;
    `unito`: i dati dicono che il piano «unisce», quindi il muro è aperto."""
    esito = []
    for k in cammini:
        unito = "unisce" in k["zona"]["intero"].lower()
        for c, r in sorted(celle):
            for lato, (dc, dr) in _FUORI.items():
                p = (c + dc, r + dr)
                if p in k["celle"] and p not in celle:
                    scalini = p in (gradini or set())
                    esito.append((lato, (c, r), "varco" if scalini else unito and p not in k["muro"]))
    return esito


def _porte_torre(area: set, contatti: list, ann: dict, row_min: int) -> list:
    """Dove un camminamento tocca una torre o un bastione si entra da una porta,
    in mezzo al lato; non se i dati dicono che ci si sale da una scala chiusa."""
    if any("scala chiusa" in z["text"].lower() and _area_zona(z, row_min) & area for z in ann["zones"]):
        return contatti
    esito = list(contatti)
    for lato in _FUORI:
        sul_lato = [i for i, (v, _, _u) in enumerate(esito) if v == lato]
        if sul_lato and not any(esito[i][2] for i in sul_lato):
            i = sul_lato[len(sul_lato) // 2]
            esito[i] = (lato, esito[i][1], "porta")
    return esito


def _corpo_torre(celle: set, quota: str, ox: int, oy: int, contatti: "list | None" = None,
                 porte: "set | None" = None, ferro: "set | None" = None, simbolo: bool = False) -> str:
    """Muro perimetrale spesso, merlatura sul filo e ombra portata a sud-est:
    il modo delle mappe tattiche di dire «questo si alza»."""
    c0, r0, w, h = _rettangolo(celle)
    x, y, lw, lh = ox + c0 * CELL, oy + r0 * CELL, w * CELL, h * CELL
    g = [f'<g class="torre" data-quota="{_esc(quota)}">',
         f'<path class="ombra" d="M{_n(x + lw)} {_n(y + 9)}l9 9v{_n(lh)}h{_n(-lw)}l-9 -9h{_n(lw)}Z" '
         f'fill="#1a140a" opacity="0.42"/>',
         # il piano a quota: sotto merli, pedine e obiettivi c'è il lastrico, mai il terreno
         f'<rect class="piano-torre" x="{_n(x)}" y="{_n(y)}" width="{_n(lw)}" height="{_n(lh)}" fill="#c6bda6"/>',
         '<path class="lastre" d="' + "".join(f"M{_n(x + i * CELL)} {_n(y)}v{_n(lh)}" for i in range(1, w))
         + "".join(f"M{_n(x)} {_n(y + i * CELL)}h{_n(lw)}" for i in range(1, h))
         + '" stroke="#5d5442" stroke-width="0.8" fill="none"/>',
         f'<path class="muro" d="{_anello(x, y, lw, lh, _SPESSORE)}" fill="#a89c84" '
         f'fill-rule="evenodd" stroke="#1a140a" stroke-width="2.2"/>']
    passo, lato = CELL / 2, CELL * 0.27
    contatti = contatti or []
    chiusi = {(verso, c if verso in "NS" else r) for verso, (c, r), _ in contatti}       # qui niente merli
    soglie = []      # (lato, cella) delle porte a terra: l'anta nel muro, senza merli davanti
    for c, r in sorted(porte or ()):
        lati = [v for v, fuori in (("O", c == c0), ("E", c == c0 + w - 1), ("S", r == r0 + h - 1),
                                   ("N", r == r0)) if fuori]
        if (c, r) in (ferro or ()):       # la porta di ferro guarda il camminamento, non il vuoto
            lati = [v for v, cella_, _ in contatti if cella_ == (c, r)] or lati
        verso = lati[0] if lati else ""
        if verso:
            soglie.append((verso, c, r))
            chiusi.add((verso, c if verso in "NS" else r))

    def aperto(verso: str, a: float) -> bool:   # `a`: il centro del merlo lungo il lato
        return (verso, int((a - (ox if verso in "NS" else oy)) // CELL)) in chiusi

    for i in range(int(lw / passo)):
        for verso, yy in (("N", y - 2), ("S", y + lh - lato + 2)):
            if aperto(verso, x + i * passo + passo * 0.22 + lato / 2):
                continue
            g.append(f'<rect class="merlo" x="{_n(x + i * passo + passo * 0.22)}" y="{_n(yy)}" '
                     f'width="{_n(lato)}" height="{_n(lato)}" fill="#f1e8cc" stroke="#1a140a"/>')
    for i in range(1, int(lh / passo) - 1):
        for verso, xx in (("O", x - 2), ("E", x + lw - lato + 2)):
            if aperto(verso, y + i * passo + passo * 0.22 + lato / 2):
                continue
            g.append(f'<rect class="merlo" x="{_n(xx)}" y="{_n(y + i * passo + passo * 0.22)}" '
                     f'width="{_n(lato)}" height="{_n(lato)}" fill="#f1e8cc" stroke="#1a140a"/>')
    for verso, c, r in soglie:
        vert = verso in "OE"
        px = ox + c * CELL + (0 if verso != "E" else CELL - _SPESSORE - 1)
        py = oy + r * CELL + (0 if verso != "S" else CELL - _SPESSORE - 1)
        lw_, lh_ = (_SPESSORE + 1, CELL) if vert else (CELL, _SPESSORE + 1)
        stipiti = "".join(f'<rect x="{_n(px + (0 if vert else k))}" y="{_n(py + (k if vert else 0))}" '
                          f'width="{_n(lw_ if vert else 4)}" height="{_n(4 if vert else lh_)}" fill="#d8ceb2" '
                          f'stroke="#1a140a" stroke-width="1.6"/>' for k in (0, CELL - 4))
        anta = (f'M{_n(px + lw_ / 2)} {_n(py + 4)}v{_n(CELL - 8)}' if vert
                else f'M{_n(px + 4)} {_n(py + lh_ / 2)}h{_n(CELL - 8)}')
        if (c, r) in (ferro or ()):
            g.append(_porta_nel_parapetto(verso, ox + (c + 0.5) * CELL, oy + (r + 0.5) * CELL))
            continue
        g.append(f'<g class="porta-a-terra"><rect x="{_n(px)}" y="{_n(py)}" width="{_n(lw_)}" height="{_n(lh_)}" '
                 f'fill="#bab29e"/><path d="{anta}" stroke="#1a140a" stroke-width="7" fill="none"/>'
                 f'<path d="{anta}" stroke="#a8682c" stroke-width="4" fill="none"/>{stipiti}</g>')
    if simbolo:     # corpo di sole caselle torre: la chiocciola dice che cos'è
        g.append(f'<g class="simbolo-torre">{_chiocciola_di_torre(x + lw / 2, y + lh / 2, min(lw, lh) * 0.3)}</g>')
    g.append("</g><!--/torre-->")
    return "".join(g)


def _chiocciola_di_torre(cx: float, cy: float, r: float) -> str:
    """Il simbolo della torre, lo stesso in legenda: disco, spicchio e gradini."""
    punto = lambda a, q: f"{_n(cx + q * math.cos(a))} {_n(cy + q * math.sin(a))}"
    return (f'<circle cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(r)}" fill="#eee6ce" stroke="#14100a" stroke-width="2.2"/>'
            f'<path d="M{_n(cx)} {_n(cy)}L{punto(-math.pi / 2, r)}A{_n(r)} {_n(r)} 0 0 1 {punto(0, r)}Z" '
            f'fill="#4f4636"/><path class="gradini" d="'
            + "".join(f"M{_n(cx)} {_n(cy)}L{punto(i * 2 * math.pi / 10, r)}" for i in range(10))
            + f'" stroke="#14100a" stroke-width="1.3" fill="none"/><circle cx="{_n(cx)}" cy="{_n(cy)}" r="2.8" '
            f'fill="#14100a"/>')


def _porta_nel_parapetto(verso: str, cx: float, cy: float) -> str:
    """La porta di ferro nella convenzione di pianta: il parapetto si interrompe,
    il lastrico passa fra gli stipiti, l'anta è socchiusa verso l'interno col suo
    arco. Disegnata per il lato sud della casella e poi girata."""
    mezzo, muro = CELL / 2, CELL / 2 - _SPESSORE - 1     # il filo interno del parapetto
    luce, angolo = mezzo - 4, math.radians(28)
    punta = (-luce + 2 * luce * math.cos(angolo), muro - 2 * luce * math.sin(angolo))
    anta = f"M{_n(-luce)} {_n(muro)}L{_n(punta[0])} {_n(punta[1])}"
    stipiti = "".join(f'<rect x="{_n(x)}" y="{_n(muro)}" width="4" height="{_n(_SPESSORE + 1)}" fill="#d8ceb2" '
                      f'stroke="#1a140a" stroke-width="1.6"/>' for x in (-mezzo, luce))
    return (f'<g class="porta-ferrata" data-lato="{verso}" transform="translate({_n(cx)} {_n(cy)}) '
            f'rotate({ {"S": 0, "O": 90, "N": 180, "E": 270}[verso]})">'
            f'<rect class="varco-parapetto" x="{_n(-luce)}" y="{_n(muro - 2)}" width="{_n(2 * luce)}" '
            f'height="{_n(mezzo - muro + 4)}" fill="#c6bda6"/>'
            f'<path class="arco-apertura" d="M{_n(luce)} {_n(muro)}A{_n(2 * luce)} {_n(2 * luce)} 0 0 0 '
            f'{_n(punta[0])} {_n(punta[1])}" fill="none" stroke="#1a140a" stroke-width="1" stroke-dasharray="3 2"/>'
            f'<path class="anta" d="{anta}" stroke="#1a140a" stroke-width="7" fill="none"/>'
            f'<path d="{anta}" stroke="#66707c" stroke-width="4" fill="none"/>'
            f'<path d="{anta}" stroke="#f1e8cc" stroke-width="2" stroke-dasharray="1.5 5" fill="none"/>'
            f'{stipiti}</g><!--/porta-->')


def _disegno_ferro(x: float, y: float, w: float, h: float) -> str:
    """Anta di ferro borchiata: scura, piena, con le borchie in fila."""
    vert = h > w
    borchie = "".join(f'<circle cx="{_n(x + (w / 2 if vert else 5 + i * (w - 10) / 3))}" '
                      f'cy="{_n(y + (5 + i * (h - 10) / 3 if vert else h / 2))}" r="1.7" fill="#f1e8cc"/>'
                      for i in range(4))
    return (f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{_n(h)}" fill="#4a5058" stroke="#1a140a" '
            f'stroke-width="2"/>{borchie}')


_VOCE_FERRO = ("ferro", "Porta di ferro sbarrata da dentro")


def _disegno_rinforzata(x: float, y: float, w: float, h: float) -> str:
    """Anta di legno chiaro con due bande di ferro in croce: si distingue dal ferro pieno anche in grigio."""
    return (f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{_n(h)}" fill="#c8924e" stroke="#1a140a" '
            f'stroke-width="2"/><path d="M{_n(x)} {_n(y)}L{_n(x + w)} {_n(y + h)}M{_n(x + w)} {_n(y)}L{_n(x)} '
            f'{_n(y + h)}" stroke="#2b2f35" stroke-width="2.2" fill="none"/>')


def _voce_rinforzata(lx: float, y: float) -> str:
    return _disegno_rinforzata(lx, y - 9, 19, 9)


def _porte_nel_muro(ann: dict, row_nums: list, ox: float, oy: float) -> list[str]:
    """«@porta AC68 ; N»: l'anta di ferro nello spessore del muro, sul lato detto
    della casella. Sta nel filo del muro, così non copre pedine."""
    esito = []
    for p in ann["porte"]:
        c, rn = p["coord"]
        cx, cy = ox + (c + 0.5) * CELL, oy + (rn - row_nums[0] + 0.5) * CELL
        x, y, w, h = {"N": (cx - 9, cy - 14.5, 18, 10), "S": (cx - 9, cy + 4.5, 18, 10),
                      "E": (cx + 3.5, cy - 9, 10, 18), "O": (cx - 13.5, cy - 9, 10, 18)}[p["lato"]]
        esito.append(f'<g class="porta-ferrata-muro" data-lato="{p["lato"]}">{_disegno_ferro(x, y, w, h)}</g>')
    return esito


def _voce_ferro(lx: float, y: float) -> str:
    return _disegno_ferro(lx, y - 9, 19, 9)


# una convenzione sola per le quote: il segno dice che la quota è assoluta
_VOCE_QUOTE = ("quote", "Quote: col segno (+95 m) = dal piano zero della mappa; targhetta nera senza segno "
                        "(15 m) = altezza sul piano ai piedi, solo dove non ci sono quote col segno")


# un colore e un tratto per altezza del terreno: si distinguono anche in grigio
_STILI_QUOTA = {0: ("#1f6fb2", "2 5"), 60: ("#7b3fa0", "14 4 2 4"), 75: ("#2e8b57", "6 4"),
                80: ("#f2a93b", "14 7"), 100: ("#6e0f1c", "none")}
_STILI_ALTRI = (("#5a5a5a", "20 4 4 4"), ("#0f7c80", "9 3 3 3"), ("#7a5c14", "3 3"), ("#1f2f8f", "24 6"))


def _stile_quota(quota: str) -> tuple[str, str]:
    metri = float(quota.split()[0].replace(",", ".").lstrip("+"))
    return _STILI_QUOTA.get(int(metri) if metri == int(metri) else metri) or _STILI_ALTRI[int(metri) % len(_STILI_ALTRI)]


def _sopra_colore(colore: str) -> str:
    """Il bianco o l'inchiostro, quello che si legge sul colore di una quota."""
    chiaro = sum(int(colore[i:i + 2], 16) * k for i, k in ((1, .299), (3, .587), (5, .114))) / 255 > 0.55
    return "#1a140a" if chiaro else "#ffffff"


def _voci_quote_fasce(ann: dict, targhette: bool) -> list[tuple[str, str]]:
    """Le voci di legenda di una mappa a fasce: una per altezza del terreno, col
    suo campione. Delle targhette parla solo se la mappa ne ha."""
    nomi: dict[str, list] = {}
    for f in ann["fasce"]:
        if f["nome"] not in nomi.setdefault(f["quota"], []):
            nomi[f["quota"]].append(f["nome"])
    voci = [(f"terreno:{q}", f'Terreno a {q}' + (f' · {", ".join(n)}' if any(n) else ""))
            for q, n in sorted(nomi.items(), key=lambda v: float(v[0].split()[0].replace(",", ".")))]
    if targhette:
        voci.append(("quote", "Le targhette nella mappa sono l'altezza sul terreno della fascia"))
    return voci


def _voce_terreno(quota: str, lx: float, y: float) -> str:
    colore, tratto = _stile_quota(quota)
    return (f'<rect x="{_n(lx + 1)}" y="{_n(y - 11)}" width="18" height="13" fill="{colore}" fill-opacity="0.25" '
            f'stroke="{colore}" stroke-width="2.6" stroke-dasharray="{tratto}"/>')


def _targa_quota(testo: str, cx: float, cy: float, largo: float, alto: float, corpo: float,
                 bordo: float = 1.4) -> str:
    """Rettangolo e scritta di una quota: chiara col «+» (assoluta), nera senza (altezza)."""
    fondo, filo, inchiostro = (("#f6eed6", "#1a140a", "#1a140a") if testo.startswith("+")
                               else ("#1a140a", "#f1e8cc", "#fdf6e0"))
    return (f'<rect x="{_n(cx - largo / 2)}" y="{_n(cy - alto / 2)}" width="{_n(largo)}" height="{_n(alto)}" '
            f'rx="3" fill="{fondo}" stroke="{filo}" stroke-width="{bordo}"/>'
            f'<text x="{_n(cx)}" y="{_n(cy + corpo * 0.36)}" font-size="{_n(corpo)}" font-weight="bold" '
            f'text-anchor="middle" fill="{inchiostro}">{_esc(testo)}</text>')


def _fasce_ai_margini(svg: str, ann: dict, row_nums: list, oy: float, carattere: float,
                      ox: float, gw: float) -> str:
    """Le fasce di terreno: l'area a quella quota è tinta e contornata col suo
    colore e tratto, e a ridosso dei due lati una banda dello stesso colore ne
    dice la quota. Il foglio si allarga, la mappa non si muove."""
    if not ann.get("fasce"):
        return svg
    testa = re.match(r'<svg [^>]*?width="([\d.]+)" height="([\d.]+)" viewBox="0 0 [\d.]+ [\d.]+"', svg)
    largo, alto = round(float(testa.group(1))), float(testa.group(2))
    banda = round(carattere * 1.6)
    numeri = max(30, carattere * 2.4)       # i numeri di riga stanno a sinistra della griglia
    esterne = banda + 3 if any(f["margine"] for f in ann["fasce"]) else 0
    margine = math.ceil(max(0, numeri + banda + esterne - ox, ox + gw + 4 + banda + esterne - largo)) + 12
    g = []
    w, h = testa.group(1), testa.group(2)
    if f'<rect width="{w}" height="{h}" fill="{PAPER}"' in svg:     # foglio e cornice si allargano con lui
        svg = svg.replace(f'<rect width="{w}" height="{h}" ',
                          f'<rect x="{_n(-margine)}" width="{_n(largo + 2 * margine)}" height="{h}" ')
        for filo in (5, 9):
            svg = svg.replace(f'<rect x="{filo}" y="{filo}" width="{largo - 2 * filo}" ',
                              f'<rect x="{_n(filo - margine)}" y="{filo}" width="{_n(largo - 2 * filo + 2 * margine)}" ')
    else:
        g = [f'<rect x="{_n(x)}" y="0" width="{_n(margine)}" height="{_n(alto)}" fill="{PAPER}"/>'
             for x in (-margine, largo)]
    for f in ann["fasce"]:
        y0 = oy + (f["da"] - row_nums[0]) * CELL
        y1 = oy + (f["a"] - row_nums[0] + 1) * CELL
        colore, tratto = _stile_quota(f["quota"])
        g.append(f'<rect class="area-quota" data-quota="{_esc(f["quota"])}" x="{_n(ox + 1.5)}" y="{_n(y0 + 1.5)}" '
                 f'width="{_n(gw - 3)}" height="{_n(y1 - y0 - 3)}" fill="{colore}" fill-opacity="0.09" '
                 f'stroke="{colore}" stroke-width="3.6" stroke-dasharray="{tratto}" pointer-events="none"/>')
        scritta = f'terreno {f["quota"]} · {f["nome"]}'
        if f["quota"].startswith("0") and f["a"] - f["da"] < 6:
            scritta = f'{f["nome"]} 0 ↓'            # tre righe: ci sta solo il nome e il verso
        fuori = esterne if f["margine"] else 0
        inchiostro = _sopra_colore(colore)
        for x, orlo in ((ox - numeri - banda - fuori, 2.5), (ox + gw + 4 + fuori, banda - 2.5)):
            tx = x + banda / 2 + carattere * 0.36
            ty = (y0 + y1) / 2
            g.append(f'<g class="fascia-terreno" data-quota="{_esc(f["quota"])}">'
                     f'<rect x="{_n(x)}" y="{_n(y0 + 1)}" width="{banda}" height="{_n(y1 - y0 - 2)}" rx="2" '
                     f'fill="{colore}" stroke="#1a140a" stroke-width="1"/>'
                     f'<path class="riga-quota" d="M{_n(x + orlo)} {_n(y0 + 3)}V{_n(y1 - 3)}" stroke="{inchiostro}" '
                     f'stroke-width="3" stroke-dasharray="{tratto}" fill="none"/>'
                     f'<text x="{_n(tx)}" y="{_n(ty)}" font-size="{_n(carattere)}" font-weight="bold" '
                     f'text-anchor="middle" fill="{inchiostro}" '
                     f'transform="rotate(-90 {_n(tx)} {_n(ty)})">{_esc(scritta)}</text></g>')
    nuova = testa.group(0).split(" viewBox")[0].replace(f'width="{testa.group(1)}"', f'width="{_n(largo + 2 * margine)}"')
    svg = nuova + f' viewBox="{_n(-margine)} 0 {_n(largo + 2 * margine)} {testa.group(2)}"' + svg[testa.end():]
    return svg.replace("</svg>", "".join(g) + "</svg>")


def _livello(quota: str, cx: float, cy: float) -> str:
    """L'indicatore di livello delle piante: il tondo a quarti e la quota accanto."""
    r = 8.0
    largo = _largo(quota, 13.0) + 10
    if not quota.startswith("+"):       # un'altezza sul terreno: la sola targhetta, senza simbolo
        return (f'<g class="livello" data-quota="{quota}">'
                f'{_targa_quota(quota, cx, cy, largo, 18, 13.0, 1.2)}</g>')
    x0 = cx - (2 * r + 3 + largo) / 2
    tx = x0 + 2 * r + 3
    cerchio = x0 + r
    quarti = (f'M{_n(cerchio)} {_n(cy)}V{_n(cy - r)}A{_n(r)} {_n(r)} 0 0 1 {_n(cerchio + r)} {_n(cy)}Z'
              f'M{_n(cerchio)} {_n(cy)}V{_n(cy + r)}A{_n(r)} {_n(r)} 0 0 1 {_n(cerchio - r)} {_n(cy)}Z')
    return (f'<g class="livello" data-quota="{quota}">'
            f'<rect x="{_n(x0 - 2)}" y="{_n(cy - 10)}" width="{_n(2 * r + 7 + largo)}" height="20" fill="none"/>'
            f'<circle cx="{_n(cerchio)}" cy="{_n(cy)}" r="{_n(r)}" fill="#fdf6e0" stroke="#1a140a" '
            f'stroke-width="1.6"/><path d="{quarti}" fill="#1a140a"/>'
            f'{_targa_quota(quota, tx + largo / 2, cy, largo, 18, 13.0, 1.2)}</g>')


_SUOLO_LIBERO = legenda.cartellini()   # dove un cartellino di quota può stare (legend.yaml)


def _punti_curva(curva: dict, ox: float, oy: float, riga0: int) -> list:
    """La spezzata per le caselle dette, a passi di mezza casella, con un'ondulazione leggera."""
    base = [(ox + (c + 0.5) * CELL, oy + (r - riga0 + 0.5) * CELL) for c, r in curva["punti"]]
    if len(base) < 2:
        return base
    for capo, vicino in ((0, 1), (-1, -2)):     # i capi arrivano al bordo della casella
        (x, y), (vx, vy) = base[capo], base[vicino]
        lungo = math.hypot(x - vx, y - vy) or 1.0
        base[capo] = (x + (x - vx) / lungo * CELL / 2, y + (y - vy) / lungo * CELL / 2)
    seme = sum(map(ord, curva["quota"]))
    punti, passo = [], 0
    for (ax, ay), (bx, by) in zip(base, base[1:]):
        lungo = math.hypot(bx - ax, by - ay) or 1.0
        nx, ny = -(by - ay) / lungo, (bx - ax) / lungo
        n = max(1, int(lungo / (CELL / 2)))
        for k in range(n):
            onda = CELL * (0.4 * math.sin(passo * 0.42 + seme) + 0.18 * math.sin(passo * 1.1 + seme / 3))
            punti.append((ax + (bx - ax) * k / n + nx * onda, ay + (by - ay) * k / n + ny * onda))
            passo += 1
    return punti + [base[-1]]


def _curve_di_livello(curve: list, ox: float, oy: float, riga0: int) -> str:
    verso = {"N": (0, -1), "S": (0, 1), "E": (1, 0), "O": (-1, 0)}
    g = []
    for k in curve:
        punti = _punti_curva(k, ox, oy, riga0)
        if len(punti) < 2:
            continue
        dx, dy = verso[k["valle"]]
        tratti = "".join(f"M{_n(x)} {_n(y)}l{_n(dx * 6 + dy * 1.5)} {_n(dy * 6 + dx * 1.5)}" for x, y in punti[1:-1])
        g.append(f'<g class="curva-livello" data-quota="{k["quota"]}" clip-path="url(#clipgrid)" '
                 f'fill="none" stroke="#5b3f1c">'
                 f'<path d="M{" L".join(f"{_n(x)} {_n(y)}" for x, y in punti)}" stroke-width="2.4" opacity="0.85"/>'
                 f'<path d="{tratti}" stroke-width="1.4" opacity="0.7"/></g>')
    return "".join(g)


def _cartellini_curve(curve: list, rows: dict, row_nums: list, ox: float, oy: float, ingombri: list, corpo: float = 15.0) -> list:
    """Un cartellino per capo di ogni curva, sul prato nudo: non copre segni né caselle con qualcosa
    dentro. Se sulla curva non c'è posto, sta appena fuori dalla griglia."""
    n_cols, fatti, out = len(rows[row_nums[0]]), [], []

    def libero(x0, y0, x1, y1):
        if x0 < ox or y0 < oy or x1 > ox + n_cols * CELL or y1 > oy + len(row_nums) * CELL:
            return False
        if any(x0 < b[2] + 4 and b[0] < x1 + 4 and y0 < b[3] + 4 and b[1] < y1 + 4 for b in [*fatti, *ingombri]):
            return False
        return all(rows[row_nums[r]][c] in _SUOLO_LIBERO
                   for r in range(int((y0 - oy) // CELL), int((y1 - 0.01 - oy) // CELL) + 1)
                   for c in range(int((x0 - ox) // CELL), int((x1 - 0.01 - ox) // CELL) + 1))

    for k in curve:
        punti = _punti_curva(k, ox, oy, row_nums[0])
        largo, alto = _largo(k["quota"], corpo) + 14 * corpo / 15, 22 * corpo / 15
        messi = []
        for giro in (punti[::-1], punti):
            for x, y in ((x_, y_ + dy_) for x_, y_ in giro for dy_ in (0, -CELL / 3, CELL / 3)):
                x0 = min(max(x - largo / 2, ox + 2), ox + n_cols * CELL - largo - 2)     # dentro la griglia
                b = (x0, y - alto / 2, x0 + largo, y + alto / 2)
                if libero(*b) and all(abs(x - m) > CELL * 4 for m in messi):
                    messi.append(x)
                    fatti.append(b)
                    break
        if not fatti or not messi:
            x, y = punti[-1]
            b = (ox + n_cols * CELL + 4, y - alto / 2, ox + n_cols * CELL + 4 + largo, y + alto / 2)
            messi.append(x)
            fatti.append(b)
        for x0, y0, x1, y1 in fatti[-len(messi):]:
            out.append(f'<g class="cartellino-quota" data-quota="{k["quota"]}"><rect x="{_n(x0)}" y="{_n(y0)}" '
                       f'width="{_n(x1 - x0)}" height="{_n(y1 - y0)}" rx="6" fill="#f3ead2" stroke="#241c10" stroke-width="2"/>'
                       f'<text x="{_n((x0 + x1) / 2)}" y="{_n(y0 + 16 * corpo / 15)}" font-size="{_n(corpo)}" font-weight="bold" '
                       f'text-anchor="middle" fill="#241c10">{_esc(k["quota"])}</text></g>')
    return out


_GRIGLIA_GROSSA = re.compile(r'<path d="[^"]*" stroke="#2e2313" stroke-width="1.4" opacity="0.48" fill="none"/>')


def _ingombri(svg: str, lato_max: float) -> list:
    """Quello che è già disegnato e che un cartellino non deve coprire: riquadri, targhe, numeri."""
    svg = re.sub(r"<defs>.*?</defs>", "", svg, flags=re.S)
    box = [tuple(map(float, m.split())) for m in re.findall(r'data-box="([-\d. ]+)"', svg)]
    for x, y, w, h in re.findall(r'<rect x="(-?[\d.]+)" y="(-?[\d.]+)" width="([\d.]+)" height="([\d.]+)"', svg):
        if float(w) < lato_max and float(h) < lato_max:
            box.append((float(x), float(y), float(x) + float(w), float(y) + float(h)))
    for x, y, r in re.findall(r'<circle cx="(-?[\d.]+)" cy="(-?[\d.]+)" r="([\d.]+)"', svg):
        box.append((float(x) - float(r), float(y) - float(r), float(x) + float(r), float(y) + float(r)))
    for attr, testo_ in re.findall(r"<text ([^>]*)>([^<]+)</text>", svg):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', attr))
        if "x" not in a or "y" not in a:
            continue
        x, y, c = float(a["x"]), float(a["y"]), float(a.get("font-size", 11))
        w = len(testo_) * c * 0.55
        x -= {"middle": w / 2, "end": w}.get(a.get("text-anchor"), 0)
        box.append((x, y - c, x + w, y + c * 0.3))
    return box


def _posa_cartellini(svg: str, grid: dict, stampa: bool = False) -> str:
    """I cartellini delle quote, in fondo al disegno: così non spostano niente di ciò che c'era."""
    curve = parse_annotations(grid.get("annotations", []) or [])["curve"]
    origine = re.search(r'<clipPath id="clipgrid"><rect x="([\d.]+)" y="([\d.]+)"', svg)
    pianta = re.search(r'<clipPath id="pt-telaio"><rect x="([\d.]+)" y="([\d.]+)"', svg)
    origine = origine or pianta          # le piante non hanno la griglia: l'angolo è quello del telaio
    if not (curve and origine):
        return svg
    rows = grid["rows"]
    row_nums = sorted(rows)
    ox, oy = float(origine.group(1)), float(origine.group(2))
    ingombri = _ingombri(svg, CELL * len(rows[row_nums[0]]) / 2)
    corpo = 15.0
    if stampa and (largo := re.search(r'<svg [^>]*width="([\d.]+)"', svg)):     # leggibile sul foglio
        corpo = max(corpo, CORPO_STAMPA_PT * float(largo[1]) / LARGHEZZA_STAMPA_PT)
    cartellini = "\n".join(_cartellini_curve(curve, rows, row_nums, ox, oy, ingombri, corpo))
    return svg.replace("</svg>", cartellini + "\n</svg>")


def _righe_quota(grid: dict) -> list:
    """Le righe del cartiglio fisso, da «@quota» e «@dislivello»: numero e riferimento breve.
    Un dislivello di zero non si scrive; nella vista dei giocatori restano solo i numeri."""
    note = [str(n).strip() for n in grid.get("annotations", []) or []]
    giocatori = any(re.match(r"@vista\s+giocatori\b", n, re.I) for n in note)
    righe = {}
    for n in note:
        m = re.match(r"@(quota|dislivello)\s+([+\-−]?\d+(?:,\d+)?\s*m)\b\s*(?:;\s*(.*))?$", n, re.I)
        if not m:
            continue
        tipo, valore, rif = m[1].lower(), m[2], (m[3] or "")
        if tipo == "dislivello" and re.match(r"[+\-−]?0(?:,0+)?\s*m", valore):
            continue
        if tipo == "dislivello" and valore[0].isdigit():
            valore = "+" + valore
        rif = re.sub(r"\[[^\]]*\]?", "", rif)     # le marche di provenienza non si stampano
        pezzi = [p.strip() for p in re.split(r"[,:;\[(]", rif) if p.strip()]
        if tipo == "quota":      # il soggetto: «s.l.m., il cortile interno» → «cortile interno, 620 m s.l.m.»
            soggetto = next((p for p in pezzi if p != "s.l.m."), "")
            soggetto = re.sub(r"^(?:il|lo|la|i|gli|le)\s+|^l['’]", "", soggetto)
            coda = " s.l.m." if "s.l.m." in pezzi else ""
            righe[tipo] = f"{valore}{coda}" if giocatori or not 0 < len(soggetto) <= 34 else f"{soggetto}, {valore}{coda}"
        else:
            breve = pezzi[0] if pezzi else ""
            righe[tipo] = valore if giocatori or len(breve) > 34 else f"{valore} {breve}".strip()
    return [righe[t] for t in ("quota", "dislivello") if t in righe]


def _cartellini_punto(grid: dict) -> list:
    """«@cartellino AA5 ; cortile interno | +100 m»: un cartellino per livello, sul punto detto."""
    out = []
    for n in grid.get("annotations", []) or []:
        m = re.match(r"@cartellino\s+([A-Z]+\d+)\s*;\s*(.+)$", str(n).strip())
        if m and (cella := coord_to_cell(m[1])):
            out.append((cella, [r.strip() for r in m[2].split("|") if r.strip()]))
    return out


def _coperture(xs: list, ys: list, w: float, h: float, ox: float, oy: float, piene: list, ingombri: list) -> dict:
    """Per ogni posto (x, y) di un cartiglio w×h: (caselle non vuote sotto, riquadri toccati).
    Somme cumulate: il conto posto per posto superava i dieci minuti di validate_maps."""
    nr, nc = len(piene), len(piene[0])
    somma = [[0] * (nc + 1)]
    for riga in piene:
        somma.append([sopra + sx for sopra, sx in zip(somma[-1], itertools.accumulate(riga, initial=0))])
    # ogni riquadro tocca un intervallo di colonne e uno di righe: si segna ai quattro angoli e si cumula
    fini_x, fini_y = [x + w for x in xs], [y + h for y in ys]
    segni = [[0] * (len(ys) + 1) for _ in range(len(xs) + 1)]
    for b in ingombri:
        i0, i1 = bisect.bisect_right(fini_x, b[0]), bisect.bisect_left(xs, b[2])
        j0, j1 = bisect.bisect_right(fini_y, b[1]), bisect.bisect_left(ys, b[3])
        if i0 < i1 and j0 < j1:
            segni[i0][j0] += 1
            segni[i1][j0] -= 1
            segni[i0][j1] -= 1
            segni[i1][j1] += 1
    esito, colonna = {}, [0] * len(ys)
    for i, x in enumerate(xs):
        colonna = [prima + qui for prima, qui in zip(colonna, itertools.accumulate(segni[i][:len(ys)]))]
        c0 = int((x - ox) // CELL)
        c1 = max(c0, min(nc, int((x + w - 0.01 - ox) // CELL) + 1))
        for j, y in enumerate(ys):
            r0 = int((y - oy) // CELL)
            r1 = max(r0, min(nr, int((y + h - 0.01 - oy) // CELL) + 1))
            sotto = somma[r1][c1] - somma[r0][c1] - somma[r1][c0] + somma[r0][c0] if c0 < nc and r0 < nr else 0
            esito[x, y] = (sotto, colonna[j])
    return esito


def _posa_cartiglio_quota(svg: str, grid: dict, stampa: bool = False) -> str:
    """Senza «@curva», una mappa che dichiara quota o dislivello li mostra in un cartiglio fisso,
    nel posto libero più vicino a un angolo: solo suolo nudo, mai su segni o scritte."""
    punti = _cartellini_punto(grid)
    righe = _righe_quota(grid)
    origine = re.search(r'<clipPath id="(?:clipgrid|pt-telaio)"><rect x="([\d.]+)" y="([\d.]+)"', svg)
    if not origine or not (punti or righe and not parse_annotations(grid.get("annotations", []) or [])["curve"]):
        return svg
    rows = grid["rows"]
    row_nums = sorted(rows)
    n_cols = len(rows[row_nums[0]])
    ox, oy = float(origine[1]), float(origine[2])
    foglio = re.search(r'<svg [^>]*width="([\d.]+)"', svg)
    largo = float(foglio[1]) if foglio else 0.0
    corpo = max(15.0, largo * 0.015)     # si legge a colpo d'occhio anche sul foglio di una mappa grande
    if stampa and largo:
        corpo = max(corpo, CORPO_STAMPA_PT * largo / LARGHEZZA_STAMPA_PT)
    ingombri = _ingombri(svg, CELL * n_cols / 2)

    def posa(righe, meta):
        """Il cartellino nel posto libero più vicino a «meta» (o a un angolo)."""
        w = max(_largo(t, corpo) for t in righe) + corpo
        h = corpo * 1.25 * len(righe) + corpo * 0.45
        destra, fondo = ox + n_cols * CELL - w - 4, oy + len(row_nums) * CELL - h - 4

        passo = CELL / 2
        xs = [ox + 4 + i * passo for i in range(max(1, int((destra - ox - 4) / passo) + 1))]
        ys = [oy + 4 + j * passo for j in range(max(1, int((fondo - oy - 4) / passo) + 1))]
        libero = _SUOLO_LIBERO | ({"🟫", "⬜", "🟤"} if meta else set())   # sul punto detto vale ogni suolo nudo, anche di grotta
        coperte = _coperture(xs, ys, w, h, ox, oy, [[rows[r][c] not in libero for c in range(n_cols)] for r in row_nums], ingombri)
        posti = [(x, y) for x in xs for y in ys]
        if meta:
            mete = ((meta[0] - w / 2, meta[1] - h / 2),)
        else:
            mete = ((destra, oy + 4), (ox + 4, oy + 4), (destra, fondo), (ox + 4, fondo))
        x0, y0 = min(posti, key=lambda p: (*coperte[p][::-1], min(math.dist(p, a) for a in mete), p))
        ingombri.append((x0, y0, x0 + w, y0 + h))
        filo = ""
        if meta:       # il filo dice a che punto si riferisce, se il cartellino è finito lontano
            bx, by = min(max(meta[0], x0), x0 + w), min(max(meta[1], y0), y0 + h)
            if math.dist((bx, by), meta) > CELL * 2:
                filo = (f'<path d="M{_n(bx)} {_n(by)}L{_n(meta[0])} {_n(meta[1])}" stroke="#241c10" stroke-width="2.5"/>'
                        f'<circle cx="{_n(meta[0])}" cy="{_n(meta[1])}" r="{_n(CELL / 4)}" fill="#241c10"/>')
        testo = "".join(f'<text x="{_n(x0 + w / 2)}" y="{_n(y0 + corpo * (1.15 + 1.25 * i))}" font-size="{_n(corpo)}" '
                        f'font-weight="bold" text-anchor="middle" fill="#241c10">{_esc(t)}</text>' for i, t in enumerate(righe))
        return (f'<g class="cartiglio-quota">{filo}<rect x="{_n(x0)}" y="{_n(y0)}" width="{_n(w)}" height="{_n(h)}" rx="6" '
                f'fill="#f3ead2" stroke="#241c10" stroke-width="2"/>{testo}</g>')

    if punti:
        g = "\n".join(posa(r, (ox + (c + 0.5) * CELL, oy + (riga - row_nums[0] + 0.5) * CELL))
                      for (c, riga), r in punti)
    else:
        g = posa(righe, None)
    return svg.replace("</svg>", g + "\n</svg>")


def _curve_sul_classico(svg: str, grid: dict) -> str:
    """Il disegno classico è congelato: le curve entrano nella sua uscita, sotto le pedine (dopo la
    griglia grossa). Senza «@curva» l'uscita non cambia."""
    curve = parse_annotations(grid.get("annotations", []) or [])["curve"]
    griglia = _GRIGLIA_GROSSA.search(svg)
    origine = re.search(r'<clipPath id="clipgrid"><rect x="([\d.]+)" y="([\d.]+)"', svg)
    if not (curve and griglia and origine):
        return svg
    ox, oy = float(origine.group(1)), float(origine.group(2))
    svg = svg[:griglia.end()] + "\n" + _curve_di_livello(curve, ox, oy, sorted(grid["rows"])[0]) + svg[griglia.end():]
    return _posa_cartellini(svg, grid)


_PX_METRO = 9.0      # scala del profilo, uguale in orizzontale e in verticale
_METRI_RIGA = 1.5


def _profilo(svg: str, ann: dict) -> str:
    """A destra della mappa il profilo nord-sud con gli indicatori di livello. Ci
    stanno solo le quote dichiarate: un pezzo senza quota resta senza."""
    pezzi = ann.get("sezione")
    if not pezzi:
        return svg
    testa = re.match(r'<svg [^>]*?width="([\d.]+)" height="([\d.]+)" viewBox="(-?[\d.]+) 0 [\d.]+ [\d.]+"', svg)
    largo, alto, x_vista = round(float(testa.group(1))), float(testa.group(2)), float(testa.group(3))
    numero = lambda q: float(q.split()[0].replace(",", "."))
    vicini = [p for p in pezzi if p["tipo"] != "lontano"]
    r0, r1 = min(p["da"] for p in vicini), max(p["a"] for p in vicini)
    quote = [numero(p["quota"]) for p in vicini if p["quota"]]
    sotto, sopra = min(quote) - 5, max(quote) + 8
    w_prof = (r1 - r0 + 1) * _METRI_RIGA * _PX_METRO
    margine, colonna = 40, 390
    x0, y0 = 0.0, 130.0
    k = max(1.0, largo / 2100)      # il foglio di una mappa grande si guarda rimpicciolito: il profilo cresce con lui
    X = lambda riga: x0 + (riga - r0) * _METRI_RIGA * _PX_METRO
    Y = lambda q: y0 + (sopra - q) * _PX_METRO
    fondo = Y(sotto)
    suoli = [p for p in vicini if p["tipo"] == "suolo"]

    def suolo_a(riga):
        return next((numero(p["quota"]) for p in suoli if p["quota"] and p["da"] <= riga <= p["a"]), sotto)

    g = [f'<g class="sezione" transform="translate({_n(x_vista + largo + margine * k)} 0) scale({k:.3f})">',
         f'<text x="{_n(x0)}" y="{_n(y0 - 70)}" font-size="34" font-weight="bold" fill="#1a140a">'
         f'Profilo nord-sud</text>',
         f'<text x="{_n(x0)}" y="{_n(y0 - 36)}" font-size="22" fill="#1a140a">schema in scala; il tratteggio '
         f'è ciò che sta dietro il taglio</text>',
         f'<text x="{_n(x0)}" y="{_n(fondo + 30)}" font-size="22" font-weight="bold" fill="#1a140a">NORD</text>',
         f'<text x="{_n(x0 + w_prof)}" y="{_n(fondo + 30)}" font-size="22" font-weight="bold" '
         f'text-anchor="end" fill="#1a140a">SUD</text>']
    for p in sorted(vicini, key=lambda p: ("suolo", "acqua", "oltre", "rampa", "opera").index(p["tipo"])):
        xa, xb = X(p["da"]), X(p["a"] + 1)
        if p["tipo"] == "suolo" and p["quota"]:
            g.append(f'<rect x="{_n(xa)}" y="{_n(Y(numero(p["quota"])))}" width="{_n(xb - xa)}" '
                     f'height="{_n(fondo - Y(numero(p["quota"])))}" fill="#a8916c"/>'
                     f'<path d="M{_n(xa)} {_n(Y(numero(p["quota"])))}H{_n(xb)}" stroke="#1a140a" stroke-width="3"/>')
            continue
        base = suolo_a((p["da"] + p["a"]) // 2)
        cima = numero(p["quota"]) if p["quota"] else base + p["alta"]
        if p["tipo"] == "rampa":     # sale verso nord: da «alta» (quota del piede) alla quota del pezzo
            piede = p["alta"] or base
            g.append(f'<path class="rampa-profilo" d="M{_n(xb)} {_n(Y(piede))}L{_n(xa)} {_n(Y(cima))}'
                     f'V{_n(Y(base))}H{_n(xb)}Z" fill="none" stroke="#1a140a" stroke-width="2.6" '
                     f'stroke-dasharray="9 4"/>')
        elif p["tipo"] == "acqua":
            g.append(f'<rect x="{_n(xa)}" y="{_n(Y(cima))}" width="{_n(xb - xa)}" height="{_n(fondo - Y(cima))}" '
                     f'fill="#5d87a8" stroke="#1a140a" stroke-width="1.5"/>')
        elif p["tipo"] == "oltre":
            g.append(f'<rect x="{_n(xa)}" y="{_n(Y(cima))}" width="{_n(xb - xa)}" height="{_n(Y(base) - Y(cima))}" '
                     f'fill="none" stroke="#1a140a" stroke-width="2.2" stroke-dasharray="9 6"/>')
        else:
            g.append(f'<rect x="{_n(xa)}" y="{_n(Y(cima))}" width="{_n(xb - xa)}" height="{_n(Y(base) - Y(cima))}" '
                     f'fill="#e8dcbc" stroke="#1a140a" stroke-width="2.6"/>')
    # un indicatore per quota, in colonna: i nomi di chi sta a quella quota
    per_quota: dict = {}
    for p in vicini:
        if p["quota"]:
            # la scala arriva in quota al capo nord: la linea parte da lì
            per_quota.setdefault(p["quota"], []).append(
                (p["nome"], X(p["da"] if p["tipo"] == "rampa" else p["a"] + 1)))
    xt, ultimo = x0 + w_prof + 34, y0 - 60
    for quota, chi in sorted(per_quota.items(), key=lambda kv: -numero(kv[0])):
        y = Y(numero(quota))
        yt = max(y, ultimo + 56)
        nomi = list(dict.fromkeys(n for n, _ in chi))
        ultimo = yt + 20 * (len(nomi) - 1)
        righe = "".join(f'<text x="{_n(xt + 4)}" y="{_n(yt + 20 * (i + 1))}" font-size="17" fill="#1a140a">'
                        f'{_esc(n)}</text>' for i, n in enumerate(nomi))
        g.append(f'<g class="quota-sezione" data-quota="{quota}">'
                 f'<path d="M{_n(max(x for _, x in chi))} {_n(y)}H{_n(x0 + w_prof + 8)}L{_n(xt - 4)} {_n(yt)}H{_n(xt + colonna - 40)}" '
                 f'fill="none" stroke="#1a140a" stroke-width="1.2"/>'
                 f'<path d="M{_n(xt + 10)} {_n(yt)}l-9 -14h18Z" fill="#1a140a"/>'
                 f'<text x="{_n(xt + 26)}" y="{_n(yt - 5)}" font-size="24" font-weight="bold" fill="#1a140a">{quota}</text>'
                 f'{righe}</g>')
    for i, p in enumerate(p for p in pezzi if p["tipo"] == "lontano"):
        g.append(f'<g class="quota-sezione" data-quota="{p["quota"]}">'
                 f'<path d="M{_n(x0)} {_n(fondo + 56)}l60 0 14 -12 14 24 14 -12h{_n(w_prof - 102)}" fill="none" '
                 f'stroke="#1a140a" stroke-width="1.6"/>'
                 f'<text x="{_n(x0 + w_prof / 2)}" y="{_n(fondo + 90 + i * 30)}" font-size="22" font-weight="bold" '
                 f'text-anchor="middle" fill="#1a140a">{p["quota"]} · {_esc(p["nome"])}</text></g>')
    g.append("</g>")
    extra = (w_prof + margine + colonna + 20) * k
    carta = f'<rect x="{_n(x_vista + largo)}" y="0" width="{_n(extra)}" height="{_n(alto)}" fill="{PAPER}"/>'
    extra = math.ceil(extra)
    nuova = testa.group(0).split(" viewBox")[0].replace(f'width="{testa.group(1)}"', f'width="{largo + extra}"')
    svg = nuova + f' viewBox="{_n(x_vista)} 0 {largo + extra} {testa.group(2)}"' + svg[testa.end():]
    return svg.replace("</svg>", carta + "".join(g) + "</svg>")


def _salti(ann: dict, row_nums: list, ox: float, oy: float) -> list[str]:
    """Il bordo dove il piano cambia quota: muro pieno coi dentelli verso il basso."""
    esito = []
    for z in ann["salti"]:
        c0, c1 = sorted((z["a"][0], z["b"][0]))
        r0, r1 = sorted((z["a"][1] - row_nums[0], z["b"][1] - row_nums[0]))
        x, y, w, h = ox + c0 * CELL, oy + r0 * CELL, (c1 - c0 + 1) * CELL, (r1 - r0 + 1) * CELL
        lato = z["lato"]
        if lato in "NS":
            yy, giu = (y, 1) if lato == "N" else (y + h, -1)
            linea = f'M{_n(x)} {_n(yy)}h{_n(w)}'
            denti = "".join(f'M{_n(x + i)} {_n(yy)}l-4 {_n(7 * giu)}' for i in range(8, int(w), 9))
        else:
            xx, giu = (x, 1) if lato == "O" else (x + w, -1)
            linea = f'M{_n(xx)} {_n(y)}v{_n(h)}'
            denti = "".join(f'M{_n(xx)} {_n(y + i)}l{_n(7 * giu)} -4' for i in range(8, int(h), 9))
        esito.append(f'<g class="salto"><path d="{linea}" fill="none" stroke="#1a140a" stroke-width="6"/>'
                     f'<path d="{denti}" fill="none" stroke="#1a140a" stroke-width="1.8"/></g>')
    return esito


def _trappola(ann: dict, row_nums: list, ox: float, oy: float) -> list[str]:
    """I pezzi di un congegno sul terreno: impronte d'arrivo, partenze vuote e baliste puntate."""
    esito = []
    centro = lambda c: (ox + (c[0] + 0.5) * CELL, oy + (c[1] - row_nums[0] + 0.5) * CELL)
    def riquadro(z):
        (x0, y0), (x1, y1) = centro(z["a"]), centro(z["b"])
        return x0 - CELL / 2, y0 - CELL / 2, x1 - x0 + CELL, y1 - y0 + CELL

    def nome(t, x, y):
        return (f'<text x="{_n(x)}" y="{_n(y)}" font-size="11" font-weight="bold" text-anchor="middle" fill="#1a140a" '
                f'stroke="{PAPER}" stroke-width="3.5" paint-order="stroke">{_esc(t)}</text>') if t else ""

    for z in ann["fosse"]:
        x, y, w, h = riquadro(z)
        passo = (w - 8) / max(1, round((w - 8) / 11))
        pali = "".join(f'M{_n(x + 4 + i * passo + 1)} {_n(y + h - 7)}l{_n(passo / 2 - 1)} {_n(-h + 15)}l{_n(passo / 2 - 1)} {_n(h - 15)}z'
                       for i in range(round((w - 8) / passo)))
        esito.append(f'<g class="fossa"><rect x="{_n(x + 2)}" y="{_n(y + 3)}" width="{_n(w - 4)}" height="{_n(h - 6)}" rx="3" '
                     f'fill="#5a3e28" stroke="#1a140a" stroke-width="2"/><path d="{pali}" fill="#e1cda0" stroke="#1a140a" '
                     f'stroke-width="0.8"/>{nome(z["testo"], x + w / 2, y + 2)}</g>')
    for z in ann["tronchi"]:
        x, y, w, h = riquadro(z)
        anelli = "".join(f'<ellipse cx="{_n(x + w - 9)}" cy="{_n(y + h / 2)}" rx="{a}" ry="{b}" fill="none" stroke="#3b2614" '
                         f'stroke-width="1.2"/>' for a, b in ((6, 9), (3, 5)))
        vene = "".join(f'M{_n(x + 12 + i * CELL)} {_n(y + h / 2 + (-4 if i % 2 else 4))}h{_n(CELL * 0.55)}'
                       for i in range(int((w - 30) // CELL)))
        esito.append(f'<g class="tronco"><rect x="{_n(x + 2)}" y="{_n(y + 5)}" width="{_n(w - 4)}" height="{_n(h - 10)}" rx="9" '
                     f'fill="#8a5a32" stroke="#1a140a" stroke-width="2"/><path d="{vene}" stroke="#3b2614" stroke-width="1.4"/>'
                     f'{anelli}{nome(z["testo"], x + w / 2, y + h / 2 + 4)}</g>')
    for z in ann["legati"]:
        x, y, w, h = riquadro(z)
        corde = "".join(f"M{_n(x + 3)} {_n(y + h * q)}Q{_n(x + w / 2)} {_n(y + h * q + 9)} {_n(x + w - 3)} {_n(y + h * q)}"
                        for q in (0.25, 0.68))
        paletti = "".join(f'<circle cx="{_n(a)}" cy="{_n(y + h * q)}" r="3.5" fill="#5a3e28" stroke="#1a140a"/>'
                          for a in (x + 3, x + w - 3) for q in (0.25, 0.68))
        massi = []
        for i in range(round(w / CELL)):
            for j in range(round(h / CELL)):
                cx, cy = x + (i + 0.5) * CELL, y + (j + 0.5) * CELL
                raggi = (13, 11, 14, 12, 13, 10, 13)
                punti = " ".join(f"{_n(cx + raggi[(k + i + j) % 7] * math.cos(k * 0.9 + i))},"
                                 f"{_n(cy + raggi[(k + i + j) % 7] * math.sin(k * 0.9 + i))}" for k in range(7))
                massi.append(f'<polygon points="{punti}" fill="#8c867a" stroke="#1a140a" stroke-width="1.8"/>'
                             f'<path d="M{_n(cx - 6)} {_n(cy - 5)}l7 -2" stroke="#d8d2c4" stroke-width="2"/>')
        esito.append(f'<g class="legati"><rect x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{_n(h)}" rx="6" fill="#cfc3a2"/>'
                     f'{"".join(massi)}<path d="{corde}" fill="none" stroke="{PAPER}" stroke-width="5"/>'
                     f'<path d="{corde}" fill="none" stroke="#6b3f14" stroke-width="2.6" stroke-dasharray="7 2"/>'
                     f'{paletti}{nome(z["testo"], x + w / 2, y + 12)}</g>')
    for z in ann["scritte"]:
        x, y = centro(z["coord"])
        largo = _largo(z["testo"], 16) + 16
        esito.append(f'<g class="scritta"><rect x="{_n(x - largo / 2)}" y="{_n(y - 12)}" width="{_n(largo)}" height="24" rx="4" '
                     f'fill="#1a140a"/><text x="{_n(x)}" y="{_n(y + 6)}" font-size="16" font-weight="bold" '
                     f'text-anchor="middle" fill="#f4ead2">{_esc(z["testo"])}</text></g>')
    for z in ann["impronte"]:
        (x0, y0), (x1, y1) = centro(z["a"]), centro(z["b"])
        x, y, w, h = x0 - CELL / 2, y0 - CELL / 2, x1 - x0 + CELL, y1 - y0 + CELL
        righe = z["testo"].split(" cade ")
        righe = [righe[0], "cade " + righe[1]] if len(righe) == 2 else [z["testo"]]
        scritte = "".join(f'<text x="{_n(x + w / 2)}" y="{_n(y + 15 + i * 12)}" '
                          f'font-size="11" font-weight="bold" text-anchor="middle" fill="#5a0f14" stroke="{PAPER}" '
                          f'stroke-width="3" paint-order="stroke">{_esc(t)}</text>' for i, t in enumerate(righe))
        esito.append(f'<g class="impronta-arrivo"><rect x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{_n(h)}" '
                     f'rx="8" fill="#a3161c" fill-opacity="0.14" stroke="#7a1d22" stroke-width="2.4" '
                     f'stroke-dasharray="8 5"/>{scritte}</g>')
    for c in ann["partenze"]:
        cx, cy = centro(c)
        esito.append(f'<circle class="partenza" cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(CELL * 0.43)}" fill="none" '
                     f'stroke="#b8860b" stroke-width="2.4" stroke-dasharray="5 3"/>')
    for p in ann["punta"]:
        (x, y), (ax, ay) = centro(p["coord"]), centro(p["a"])
        gradi = round(math.degrees(math.atan2(x - ax, ay - y)))      # il disegno nasce rivolto a sud
        esito.append(f'<g transform="translate({_n(x)} {_n(y)}) scale(1.25) translate({_n(-x)} {_n(-y)})">'
                     f'{_disegno_balista(x, y, "S", gradi)}</g>')
        if p["sigla"]:
            tx, ty = x, y - CELL * 0.95
            esito.append(f'<rect x="{_n(tx - 12)}" y="{_n(ty - 9)}" width="24" height="17" rx="3" fill="#1a140a"/>'
                         f'<text x="{_n(tx)}" y="{_n(ty + 4)}" font-size="12" font-weight="bold" '
                         f'text-anchor="middle" fill="#f4ead2">{_esc(p["sigla"])}</text>')
    return esito


def _archi(ann: dict, row_nums: list, ox: float, oy: float) -> list[str]:
    """Le arcate sotto una scala, come si segnano in pianta le cose nascoste: a
    tratteggio, con la volta che sporge dal fianco della rampa."""
    esito = []
    for z in ann["archi"]:
        c0, c1 = sorted((z["a"][0], z["b"][0]))
        r0, r1 = sorted((z["a"][1] - row_nums[0], z["b"][1] - row_nums[0]))
        x, y, w, h = ox + c0 * CELL, oy + r0 * CELL, (c1 - c0 + 1) * CELL, (r1 - r0 + 1) * CELL
        lungo = h >= w
        n = max(1, round((h if lungo else w) / (2 * CELL)))
        passo = (h if lungo else w) / n
        d = []
        for i in range(n):
            a, b = i * passo + 3, (i + 1) * passo - 3
            if lungo:
                d.append(f'M{_n(x + w)} {_n(y + a)}Q{_n(x + w + 16)} {_n(y + (a + b) / 2)} {_n(x + w)} {_n(y + b)}'
                         f'M{_n(x)} {_n(y + a)}h{_n(w)}M{_n(x)} {_n(y + b)}h{_n(w)}')
            else:
                d.append(f'M{_n(x + a)} {_n(y + h)}Q{_n(x + (a + b) / 2)} {_n(y + h + 16)} {_n(x + b)} {_n(y + h)}'
                         f'M{_n(x + a)} {_n(y)}v{_n(h)}M{_n(x + b)} {_n(y)}v{_n(h)}')
        esito.append(f'<g class="archi"><path d="{"".join(d)}" fill="none" stroke="#1a140a" '
                     f'stroke-width="2.2" stroke-dasharray="6 4"/></g>')
    return esito


def _box_zona(z: dict, row_nums: list, ox: float, oy: float) -> Box:
    c0, c1 = sorted((z["a"][0], z["b"][0]))
    r0, r1 = sorted((z["a"][1] - row_nums[0], z["b"][1] - row_nums[0]))
    return Box(ox + c0 * CELL, oy + r0 * CELL, ox + (c1 + 1) * CELL, oy + (r1 + 1) * CELL)


def _vuoti_e_ponticelli(ann: dict, row_nums: list, ox: float, oy: float) -> list[str]:
    esito = []
    for z in ann["vuoti"]:
        b = _box_zona(z, row_nums, ox, oy)
        w, h = b.x1 - b.x0, b.y1 - b.y0
        righe = "".join(f'M{_n(b.x0 + i)} {_n(b.y0)}l{_n(-min(i, h))} {_n(min(i, h))}' for i in range(8, int(w), 8))
        esito.append(f'<g class="vuoto"><rect x="{_n(b.x0)}" y="{_n(b.y0)}" width="{_n(w)}" height="{_n(h)}" '
                     f'fill="#2a2016"/><path d="{righe}" stroke="#6b5a40" stroke-width="1.4"/></g>')
    for z in ann["ponticelli"]:
        b = _box_zona(z, row_nums, ox, oy)
        tavole = "".join(f'M{_n(b.x0 + 3)} {_n(y)}H{_n(b.x1 - 3)}' for y in range(int(b.y0) + 3, int(b.y1), 6))
        esito.append(f'<g class="ponticello"><rect x="{_n(b.x0 + 3)}" y="{_n(b.y0 - 3)}" '
                     f'width="{_n(b.x1 - b.x0 - 6)}" height="{_n(b.y1 - b.y0 + 6)}" fill="#a9743c" stroke="#1a140a" '
                     f'stroke-width="2"/><path d="{tavole}" stroke="#4a2f14" stroke-width="1.6"/></g>')
    return esito


def _fino_ai_merli(z: dict, cammini: list, row_nums: list) -> tuple[float, float]:
    """(a ovest, a est): i pixel che restano fra il fianco di una torretta o di un
    taglio e i merli esterni del camminamento su cui sta. Sembrerebbero lastrico
    da cui passare."""
    c0, c1 = sorted((z["a"][0], z["b"][0]))
    r0 = min(z["a"][1], z["b"][1]) - row_nums[0]
    esito = {"O": 0.0, "E": 0.0}
    for k in cammini:
        lato = k["lato"]
        if lato not in esito or (c0 - 1 if lato == "O" else c1 + 1, r0) not in k["celle"]:
            continue
        spesso = CELL if k["muro"] else _PARAPETTO_SOTTILE
        esito[lato] = CELL + 3 - (max(spesso * 0.62, _PARAPETTO_SOTTILE) + 5)    # oltre il merlone
    return esito["O"], esito["E"]


def _raccordi(ann: dict, cammini: list, row_nums: list, ox: float, oy: float) -> list[str]:
    """Accanto a un taglio il vuoto arriva fino ai merli."""
    esito = []
    for z in ann["vuoti"]:
        b = _box_zona(z, row_nums, ox, oy)
        sx, dx = _fino_ai_merli(z, cammini, row_nums)
        esito += [f'<rect class="raccordo-vuoto" x="{_n(x)}" y="{_n(b.y0)}" width="{_n(largo)}" '
                  f'height="{_n(b.y1 - b.y0)}" fill="#2a2016"/>'
                  for x, largo in ((b.x0 - sx, sx + 1), (b.x1 - 1, dx + 1)) if largo > 1]
    return esito


def _continuazioni(ann: dict, row_nums: list, ox: float, oy: float) -> list[str]:
    """La linea di interruzione del disegno tecnico (tratto con il dente a zig-zag)
    sul bordo oltre il quale l'opera seguita, con la scritta di dove va."""
    esito = []
    for z in ann["continua"]:
        b = _box_zona(z, row_nums, ox, oy)
        y = b.y1 - 5 if z["lato"] == "S" else b.y0 + 5
        xm = (b.x0 + b.x1) / 2
        linea = (f'M{_n(b.x0 - 6)} {_n(y)}H{_n(xm - 8)}l5 -11l6 22l5 -11H{_n(b.x1 + 6)}')
        g = [f'<path d="{linea}" fill="none" stroke="{PAPER}" stroke-width="7"/>',
             f'<path d="{linea}" fill="none" stroke="#1a140a" stroke-width="2.2"/>']
        if z["testo"]:
            largo = _largo(z["testo"], 10.5) + 8
            ty = y - 30 if z["lato"] == "S" else y + 16
            g.append(f'<rect x="{_n(xm - largo / 2)}" y="{_n(ty)}" width="{_n(largo)}" height="15" rx="3" '
                     f'fill="{PAPER}" stroke="#1a140a" stroke-width="0.8"/>'
                     f'<text x="{_n(xm)}" y="{_n(ty + 11)}" font-size="10.5" font-weight="bold" '
                     f'text-anchor="middle" fill="#1a140a">{_esc(z["testo"])}</text>')
        esito.append(f'<g class="continua">{"".join(g)}</g>')
    return esito


def _torrette(ann: dict, row_nums: list, ox: float, oy: float, cammini: list) -> list[str]:
    """La torretta scalare vista dall'alto: muri spessi, merli tutto intorno,
    la chiocciola al centro e le porte sui lati detti."""
    esito = []
    for z in ann["torrette"]:
        b = _box_zona(z, row_nums, ox, oy)
        cx, cy = (b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2      # l'asse delle porte è quello delle caselle
        sx, dx = _fino_ai_merli(z, cammini, row_nums)      # muratura continua fino al parapetto
        b = Box(b.x0 - sx, b.y0, b.x1 + dx, b.y1)         # il corpo si allarga, l'asse no
        w, h = b.x1 - b.x0, b.y1 - b.y0
        r = 2.4 / 3.0 * CELL        # chiocciola di 2,4 m: un quadretto sono 1,5 m
        g = [f'<rect class="torretta-corpo" x="{_n(b.x0)}" y="{_n(b.y0)}" width="{_n(w)}" height="{_n(h)}" fill="#a39579" '
             f'stroke="#1a140a" stroke-width="3"/>']
        passo, alzo = w / 7, h / 7
        for i in range(0, 7, 2):
            for x, y, mw, mh in ((b.x0 + i * passo, b.y0, passo, 8), (b.x0 + i * passo, b.y1 - 8, passo, 8),
                                 (b.x0, b.y0 + i * alzo, 8, alzo), (b.x1 - 8, b.y0 + i * alzo, 8, alzo)):
                g.append(f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(mw)}" height="{_n(mh)}" fill="#f2e8ca" '
                         f'stroke="#1a140a" stroke-width="1.4"/>')
        raggi = "".join(f'M{_n(cx)} {_n(cy)}L{_n(cx + r * math.cos(math.radians(a)))} '
                        f'{_n(cy + r * math.sin(math.radians(a)))}' for a in range(0, 360, 30))
        g.append(f'<g class="chiocciola-torretta"><circle cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(r)}" fill="#f2e8ca" '
                 f'stroke="#1a140a" stroke-width="2.4"/><path d="{raggi}" stroke="#1a140a" stroke-width="1.3"/>'
                 f'<circle cx="{_n(cx)}" cy="{_n(cy)}" r="3.5" fill="#1a140a"/></g>')
        spesso = (h - 2 * r) / 2        # dal filo esterno alla chiocciola
        for tipo, lato in z["porte"]:
            dx, dy = _FUORI[lato]
            lw, lh = (20, spesso) if dy else (spesso, 20)
            px = cx - lw / 2 if dy else (b.x1 - lw if dx > 0 else b.x0)
            py = cy - lh / 2 if dx else (b.y1 - lh if dy > 0 else b.y0)
            if tipo == "rinforzata":
                g.append(f'<g class="porta-torretta" data-lato="{lato}" data-tipo="{tipo}">'
                         f'{_disegno_rinforzata(px, py, lw, lh)}</g>')
                continue
            fondo = "#3f4750" if tipo == "ferrata" else "#8a5a2b"
            borchie = "".join(f'<circle cx="{_n(px + lw * i / 4)}" cy="{_n(py + lh / 2)}" r="1.6" fill="#e8e0c8"/>'
                              for i in (1, 2, 3)) if tipo == "ferrata" else ""
            g.append(f'<g class="porta-torretta" data-lato="{lato}" data-tipo="{tipo}"><rect x="{_n(px)}" '
                     f'y="{_n(py)}" width="{_n(lw)}" height="{_n(lh)}" fill="{fondo}" stroke="#1a140a" '
                     f'stroke-width="2"/>{borchie}</g>')
        esito.append(f'<g class="torretta">{"".join(g)}</g><!--torretta-->')
    return esito


def _senza_quote_piccole(pezzi: list, minimo: float) -> list:
    """In stampa una targa di quota sotto il corpo minimo non si legge: la quota
    sta già nel testo della zona, in legenda."""
    def scelta(m):
        return "" if float(re.search(r'font-size="([\d.]+)"', m.group(0)).group(1)) < minimo else m.group(0)
    return [re.sub(r'<g class="quota">(?:(?!</g>).)*</g>', scelta, p) for p in pezzi]


def _voce_quote(lx: float, y: float) -> str:
    return "".join(f'<rect x="{_n(lx + dx)}" y="{_n(y - 10)}" width="9" height="11" rx="2" fill="{f}" '
                   f'stroke="#1a140a"/>' for dx, f in ((0, "#f6eed6"), (10, "#1a140a")))


_RIENTRO = 11   # px: di quanto un bersaglio sul muro perimetrale si disegna verso l'interno


def _rientro(c: int, r: int, torri: list) -> tuple[int, int]:
    """Lo scarto di disegno di un bersaglio la cui casella è sul muro di una torre:
    la casella dei dati resta, il disegno sta dentro e non sui merli."""
    for area, _ in torri:
        if (c, r) not in area:
            continue
        cs, rs = [p[0] for p in area], [p[1] for p in area]
        verso = lambda v, lo, hi: _RIENTRO if v == lo else -_RIENTRO if v == hi else 0
        return verso(c, min(cs), max(cs)), verso(r, min(rs), max(rs))
    return 0, 0


_FILO_INTERNO = 12      # px: il margine che resta fra il muro di una torre e la griglia delle pedine


def _dentro(c: int, r: int, torri: list) -> tuple[float, float]:
    """Lo scarto di disegno di una pedina sul piano di una torre: le file si
    stringono quanto basta perché nessuna salga sul muro coi merli."""
    for area, _ in torri:
        if (c, r) not in area:
            continue
        esito = []
        for v, assi in ((c, [p[0] for p in area]), (r, [p[1] for p in area])):
            lungo = (max(assi) - min(assi) + 1) * CELL
            qui = (v - min(assi) + 0.5) * CELL
            esito.append(round(_FILO_INTERNO + qui * (lungo - 2 * _FILO_INTERNO) / lungo - qui, 1))
        return esito[0], esito[1]
    return 0, 0


def _quota_torre(celle: set, quota: str, ox: int, oy: int, occupate: set) -> str:
    """La quota dentro il corpo, nel posto libero più vicino al centro."""
    c0, r0, w, h = _rettangolo(celle)
    largo = _largo(quota, 13.5) + 10
    n = max(1, math.ceil(largo / CELL))     # quante celle di fila deve trovare libere
    cc, cr = c0 + (w - n) / 2, r0 + (h - 1) / 2
    # mai nella prima né nell'ultima fila: lì c'è il muro coi merli, e la posa la butterebbe fuori
    posti = [(c, r) for r in range(r0 + 1, r0 + h - 1) for c in range(c0, c0 + max(w - n + 1, 1))
             if not any((c + i, r) in occupate for i in range(n))]
    if not posti:       # interno pieno: meglio la fila del bordo libera che sopra le pedine
        posti = [(c, r) for r in (r0, r0 + h - 1) for c in range(c0, c0 + max(w - n + 1, 1))
                 if not any((c + i, r) in occupate for i in range(n))]
        cr, cc = r0, c0 + 0.5      # di lato: al centro passa il richiamo della schiera
    col, riga = min(posti, key=lambda p: (abs(p[1] - cr) + abs(p[0] - cc), p[1], p[0])) if posti else (cc, cr)
    cx, cy = ox + (col + n / 2) * CELL, oy + (riga + 0.5) * CELL
    return f'<g class="quota">{_targa_quota(quota, cx, cy, largo, 20, 13.5)}</g>'


# --- R-346: camminamenti, piano sopra un passaggio, portone -------------------

_CAMMINO_RE = re.compile(r"^Camminamento\b.*?\bmerlatura a (nord|sud|est|ovest)\b", re.IGNORECASE)
_QUOTA_CAMMINO_RE = re.compile(r"\ba (\+?\d+(?:,\d+)? m)\b")
_FUORI = {"N": (0, -1), "S": (0, 1), "E": (1, 0), "O": (-1, 0)}
_OPPOSTO = {"N": "S", "S": "N", "E": "O", "O": "E"}
_PARAPETTO_SOTTILE = 11     # px: il parapetto quando i dati non gli danno una fila di 🧱
_FRA_I_MERLI = 20           # px: di quanto i gradini di un varco rientrano dai due filari di merli
_MERLO_SUL_PASSAGGIO = 11   # px: sopra un cancello il merlo è spesso metà di quello della cinta
_CORDOLO = 11               # px: il bordo basso verso l'interno, leggibile anche ridotto
# le voci di legenda: valori già scritti nel repo (merli +4 CA come la voce 🧱 di
# legend.yaml; caduta 1d6 ogni 3 m, SRD, nei master di Hammerfist)
_VOCI_CAMMINO = (
    ("camminamento", "Camminamento sul muro: merli sui due lati (+4 CA dal basso), aperti dove arriva "
                     "una scala o si entra in una torre o bastione; chi cade: 1d6 ogni 3 m"),
    ("portone", "Portone a due battenti a livello terra; il tratteggio è il passaggio sotto il piano"),
)
_VOCE_GHIAIONE = ("ghiaione", "Ghiaione e rocce a tratteggio: fuori dalla cinta non si sale")


def _voce_ghiaione(lx: float, y: float) -> str:
    return (f'<rect x="{_n(lx + 3)}" y="{_n(y - 11)}" width="13" height="13" fill="#b7a888" stroke="#4a3c26"/>'
            f'<rect x="{_n(lx + 3)}" y="{_n(y - 11)}" width="13" height="13" fill="url(#t_pendio)"/>')


def _ghiaioni(rows: dict, row_nums: list, cammini: list, ann: dict) -> list[set]:
    """Le masse di pendio di una mappa con una cinta; senza cinta un pendio è solo un pendio."""
    if not cammini:
        return []
    celle = {(c, r) for r, rn in enumerate(row_nums) for c, e in enumerate(rows[rn]) if e == "🪨"}
    for z in ann["zones"]:      # le macerie di un crollo si salgono: non sono un pendio
        if re.search(r"breccia|macerie|crollat", z["text"], re.IGNORECASE):
            celle -= _area_zona(z, row_nums[0])
    return [k for k in _componenti(celle) if len(k) >= _MASSA_MIN]


def _rettangolo_pieno(celle: set) -> tuple:
    """(c0, r0, w, h) del rettangolo più grande tutto dentro `celle`."""
    meglio, area = (0, 0, 0, 0), 0
    alte: dict = {}
    for r in sorted({r for _, r in celle}):
        alte = {c: alte.get(c, 0) + 1 for c, r_ in celle if r_ == r}
        for c in sorted(alte):
            h, k = alte[c], c
            while k in alte:
                h = min(h, alte[k])
                if h * (k - c + 1) > area:
                    meglio, area = (c, r - h + 1, k - c + 1, h), h * (k - c + 1)
                k += 1
    return meglio


def _scritta_ghiaione(ancora: Box) -> Etichetta:
    testo = "Ghiaione, non si sale"
    lungo, alto = _largo(testo, 10.5) + 8, 14
    ritta = ancora.y1 - ancora.y0 > ancora.x1 - ancora.x0      # in una striscia alta si legge di lato
    w, h = (alto, lungo) if ritta else (lungo, alto)

    def disegna(box: Box, _k: int) -> str:
        cx, cy = (box.x0 + box.x1) / 2, (box.y0 + box.y1) / 2
        gira = f' transform="rotate(-90 {_n(cx)} {_n(cy)})"' if ritta else ""
        return (f'<g{gira}><rect x="{_n(cx - lungo / 2)}" y="{_n(cy - alto / 2)}" width="{_n(lungo)}" height="{alto}" '
                f'rx="3" fill="{PAPER}" opacity="0.92" stroke="#1a140a" stroke-width="0.6"/>'
                f'<text x="{_n(cx)}" y="{_n(cy + 3.6)}" font-size="10.5" font-weight="bold" text-anchor="middle" '
                f'fill="#2c2313">{testo}</text></g>')

    partenza = ((ancora.x0 + ancora.x1 - w) / 2, (ancora.y0 + ancora.y1 - h) / 2)
    return Etichetta("oggetto", testo, ancora, [(w, h)], partenza, dentro=True, dati={"disegna": disegna})


_VOCE_PONTE = ("ponte", "Ponte levatoio crollato: tavole, i due assi di bordo e le catene")


def _camminamenti(rows: dict, row_nums: list, ann: dict) -> list[dict]:
    """Le zone «Camminamento …, merlatura a <lato>»: il piano in cima al muro. Il
    parapetto prende la fila di 🧱 sul lato di fuori, se c'è; il lato non si
    inventa. La porta (celle 🚪🔒 o «sotto, il passaggio») sta sotto il piano."""
    def cella(c, r):
        if not (0 <= r < len(row_nums)) or not (0 <= c < len(rows[row_nums[r]])):
            return None
        return rows[row_nums[r]][c]

    esito = []
    for z in ann["zones"]:
        m = _CAMMINO_RE.match(z["text"])
        if not m:
            continue
        lato = _PUNTI[m.group(1).lower()]
        area = _area_zona(z, row_nums[0])
        dc, dr = _FUORI[lato]
        bordo = {(c, r) for c, r in area if (c + dc, r + dr) not in area}
        muro = {p for p in bordo if cella(*p) == "🧱"}
        muro |= {(c + dc, r + dr) for c, r in bordo - muro if cella(c + dc, r + dr) == "🧱"}
        porte = {p for p in area if cella(*p) in ("🚪", "🔒")}
        davanti: set = set()        # la porta nella fila subito fuori: il piano le passa sopra
        if not porte:
            davanti = {(c + dc, r + dr) for c, r in bordo if cella(c + dc, r + dr) in ("🚪", "🔒")}
            porte = {(c - dc, r - dr) for c, r in davanti}
        testo = z["intero"].lower()
        quota = _QUOTA_CAMMINO_RE.search(z["text"])
        passo = set()
        if porte or "passaggio" in testo:     # i quadretti lungo il muro che hanno il varco sotto
            passo = {c if lato in "NS" else r for c, r in (porte or area)}
        esito.append({"zona": z, "lato": lato, "celle": area | muro | davanti, "muro": muro,
                      "quota": _quota_in_pianta(quota.group(1) if quota else "", ann, [row_nums[r] for _, r in area if 0 <= r < len(row_nums)]),
                      "passo": passo,
                      "stato": "sfondato" if "sfondat" in testo else "chiuso"})
    return esito


def _blocchi(quadretti: set) -> list:
    """I quadretti contigui, a gruppi (primo, ultimo): un passaggio per gruppo."""
    esito: list = []
    for q in sorted(quadretti):
        if esito and q == esito[-1][1] + 1:
            esito[-1] = (esito[-1][0], q)
        else:
            esito.append((q, q))
    return esito


def _filo(k: dict) -> int:
    """La fila (o colonna) esterna di un camminamento: due tratti allineati la condividono."""
    dc, dr = _FUORI[k["lato"]]
    return max(c * dc + r * dr for c, r in k["celle"])


def _cime_scale(rows: dict, row_nums: list, ann: dict) -> set:
    """Le celle in cima alle scale che hanno un verso: lì il bordo interno si apre."""
    cime = set()
    for rampa in _scale(rows, row_nums, ann)[0]:
        if rampa["sale"] and not rampa.get("varco"):     # al varco i merli restano interi
            dc, dr = _FUORI[rampa["sale"]]
            estremo = max(c * dc + r * dr for c, r in rampa["celle"])
            testa = {(c, r) for c, r in rampa["celle"] if c * dc + r * dr == estremo}
            if rampa.get("piega"):
                lati = sorted(testa, reverse=rampa["piega"] == "E")
                testa = set(lati[:2])
            cime |= testa
    return cime


def _muretto(x: float, y: float, lato: str) -> str:
    """Il parapetto in testa a una scala, sul lato `lato` della casella: lì si cadrebbe."""
    px, py, w, h = {"N": (x, y, CELL, _CORDOLO), "S": (x, y + CELL - _CORDOLO, CELL, _CORDOLO),
                    "O": (x, y, _CORDOLO, CELL), "E": (x + CELL - _CORDOLO, y, _CORDOLO, CELL)}[lato]
    return (f'<rect class="muretto-testata" data-lato="{lato}" x="{_n(px)}" y="{_n(py)}" width="{_n(w)}" '
            f'height="{_n(h)}" fill="#d8ceb2" stroke="#1a140a" stroke-width="2.6"/>')


def _freccia_approdo(a: tuple, centro: tuple, b: tuple) -> str:
    linea = f"M{_n(a[0])} {_n(a[1])}L{_n(centro[0])} {_n(centro[1])}L{_n(b[0])} {_n(b[1])}"
    g = []
    for colore, spesso, punta, classe in (("#f6eed6", 6, 13, "alone"), ("#1a140a", 2.2, 10, "freccia-approdo")):
        g.append(f'<path class="{classe}" d="{linea}" stroke="{colore}" stroke-width="{spesso}" fill="none"/>')
        g.append(_arrowhead(centro[0], centro[1], b[0], b[1], colore, punta))
    return "".join(g) + "</g><!--/approdo-->"


def _approdo_elle(rampa: dict, ox: float, oy: float) -> str:
    fx, fy, lw, lh, largo, _ = _elle(rampa, ox, oy)

    def quadro(a0, b0, a1, b1, attr):
        xs, ys = sorted((fx(a0), fx(a1))), sorted((fy(b0), fy(b1)))
        return (f'<rect {attr} x="{_n(xs[0])}" y="{_n(ys[0])}" width="{_n(xs[1] - xs[0])}" '
                f'height="{_n(ys[1] - ys[0])}"/>')

    xb, mezzo = lw - largo, lw - largo / 2
    g = [quadro(xb, lh - CELL, lw, lh, 'class="pianerottolo-scala" fill="#c2bba8" stroke="#5d5442" stroke-width="0.8"'),
         quadro(xb + 1.5, lh - 2, lw - 1.5, lh + _CORDOLO + 3, 'class="soglia" fill="#c2bba8"')]
    for a_ in (xb, lw):      # i fianchi del pianerottolo: muretto, il passaggio è solo in testa
        xs, ys = sorted((fx(a_), fx(a_ + (_CORDOLO if a_ == xb else -_CORDOLO)))), sorted((fy(lh - CELL), fy(lh)))
        verso = "O" if fx(a_) == xs[0] else "E"
        g.append(f'<rect class="muretto-testata" data-lato="{verso}" x="{_n(xs[0])}" y="{_n(ys[0])}" '
                 f'width="{_CORDOLO}" height="{CELL}" fill="#d8ceb2" stroke="#1a140a" stroke-width="2.6"/>')
    return "".join(g) + _freccia_approdo((fx(mezzo), fy(lh - CELL * 1.3)), (fx(mezzo), fy(lh - CELL / 2)),
                                         (fx(mezzo), fy(lh + CELL / 2)))


def _approdi(rows: dict, row_nums: list, ann: dict, cammini: list, ox: float, oy: float) -> list[str]:
    """Dove una scala arriva a un camminamento: l'ultima casella è il pianerottolo
    a quota del piano, il parapetto è aperto per tutta la sua larghezza e la linea
    di salita entra nel camminamento. Dal lato dei merli non si passa."""
    if not cammini:
        return []
    esito = []
    for rampa in _scale(rows, row_nums, ann)[0]:
        celle, sale = rampa["celle"], rampa["sale"]
        chiusa = any("chius" in z["text"].lower() and _area_zona(z, row_nums[0]) & celle for z in ann["zones"])
        if not sale or rampa.get("varco") or chiusa or (len(celle) < 3 and not rampa.get("piega")):
            continue
        dc, dr = _FUORI[sale]
        estremo = max(c * dc + r * dr for c, r in celle)
        cima = sorted((c, r) for c, r in celle if c * dc + r * dr == estremo)
        if rampa.get("piega"):
            cima = sorted(cima, reverse=rampa["piega"] == "E")[:2]
        passi = []                      # (cella in cima, verso, cella del piano)
        for c, r in cima:
            for verso, (vc, vr) in _FUORI.items():
                p = (c + vc, r + vr)
                if p not in celle and any(p in k["celle"] and p not in k["muro"]
                                          and _OPPOSTO[verso] != k["lato"] for k in cammini):
                    passi.append(((c, r), verso, p))
        if not passi:
            continue
        aperti = sorted({v for _, v, _ in passi})
        nomi = ",".join(f"{col_label(c)}{row_nums[r]}" for c, r in cima)
        g = [f'<g class="approdo" data-cella="{nomi}" data-aperti="{"".join(aperti)}">']
        if rampa.get("piega"):      # il pianerottolo chiude il secondo braccio, largo quanto lui
            g.append(_approdo_elle(rampa, ox, oy))
            esito.append("".join(g))
            continue
        for c, r in cima:
            x, y = ox + c * CELL, oy + r * CELL
            g.append(f'<rect class="pianerottolo-scala" x="{_n(x)}" y="{_n(y)}" width="{CELL}" height="{CELL}" '
                     f'fill="#c2bba8" stroke="#5d5442" stroke-width="0.8"/>')
            chiusi = {v for v in _FUORI if (c + _FUORI[v][0], r + _FUORI[v][1]) not in cima
                      and v != _OPPOSTO[sale]} - {v for q, v, _ in passi if q == (c, r)}
            lati = {"N": f"M{_n(x)} {_n(y)}h{CELL}", "S": f"M{_n(x)} {_n(y + CELL)}h{CELL}",
                    "O": f"M{_n(x)} {_n(y)}v{CELL}", "E": f"M{_n(x + CELL)} {_n(y)}v{CELL}"}
            for v in sorted(chiusi):
                g.append(_muretto(x, y, v))
            g.append(f'<path d="{lati[_OPPOSTO[sale]]}" stroke="#14100a" stroke-width="1.4" fill="none"/>')
        for (c, r), verso, _ in passi:      # il varco: si passa sopra il parapetto e il filo del piano
            x, y, f = ox + c * CELL, oy + r * CELL, _CORDOLO + 3
            px, py, w, h = {"N": (x + 1, y - f, CELL - 2, f + 2), "S": (x + 1, y + CELL - 2, CELL - 2, f + 2),
                            "O": (x - f, y + 1, f + 2, CELL - 2), "E": (x + CELL - 2, y + 1, f + 2, CELL - 2)}[verso]
            g.append(f'<rect class="soglia" x="{_n(px)}" y="{_n(py)}" width="{_n(w)}" height="{_n(h)}" '
                     f'fill="#c2bba8"/>')
        # la linea di salita: dall'ultimo gradino al pianerottolo, poi dentro il piano
        (c, r), _, p = next((q for q in passi if q[1] == sale), passi[0])
        centro = (ox + (c + 0.5) * CELL, oy + (r + 0.5) * CELL)
        a = (centro[0] - dc * CELL * 0.8, centro[1] - dr * CELL * 0.8)
        b = (ox + (p[0] + 0.5) * CELL, oy + (p[1] + 0.5) * CELL)
        g.append(_freccia_approdo(a, centro, b))
        esito.append("".join(g))
    return esito


def _accessi(contatti: list, ox: float, oy: float) -> str:
    """Il muro aperto fra torre e camminamento, dove i dati dicono «unisce»:
    si disegna sopra il camminamento, così copre anche il filo del suo capo."""
    esito = []
    for verso, (c, r), unito in contatti:
        if not unito:
            continue
        vert, largo = verso in "EO", _SPESSORE + 3
        px = ox + c * CELL + (CELL - largo + 1.5 if verso == "E" else -1.5 if verso == "O" else 0)
        py = oy + r * CELL + (CELL - largo + 1.5 if verso == "S" else -1.5 if verso == "N" else 0)
        esito.append(f'<rect class="{"vano-porta" if unito == "porta" else "accesso"}" x="{_n(px)}" y="{_n(py)}" width="{_n(largo if vert else CELL)}" '
                     f'height="{_n(CELL if vert else largo)}" fill="#bab29e"/>')
    # gli stipiti ai due capi del varco: il muro tagliato, non solo interrotto
    tagli: dict = {}
    for verso, (c, r), unito in contatti:
        if unito in ("varco", "porta"):
            vert = verso in "EO"
            tagli.setdefault((verso, c if vert else r), []).append(r if vert else c)
    for (verso, linea), lungo in sorted(tagli.items()):
        vert = verso in "EO"
        fondo = (ox if vert else oy) + linea * CELL + (CELL - _SPESSORE - 2 if verso in "ES" else -2)
        for i, capo in enumerate((min(lungo), max(lungo) + 1)):
            a = (oy if vert else ox) + capo * CELL - (5 if i else 0)
            x, y, w, h = (fondo, a, _SPESSORE + 4, 5) if vert else (a, fondo, 5, _SPESSORE + 4)
            esito.append(f'<rect class="stipite-varco" x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" '
                         f'height="{_n(h)}" fill="#f1e8cc" stroke="#1a140a" stroke-width="1.6"/>')
    return "".join(esito)


def _merli_del_quadretto(sul_varco: bool) -> tuple:
    """(da dove, largo) in quadretti: uno per quadretto, due e stretti sopra un passaggio."""
    return ((0.1, 0.3), (0.6, 0.3)) if sul_varco else ((0.14, 0.72),)


def _corpo_camminamento(k: dict, cime: set, occupate: set, ox: float, oy: float,
                        piani: "set | None" = None, gradini: "set | None" = None,
                        muro_accanto: bool = False) -> tuple[str, str]:
    """Dall'esterno: ombra verso il terreno, lastricato a quadretti, passaggio
    tratteggiato, parapetto merlato spesso, bordo basso dentro, quota; a parte il
    portone, che va sopra il pianerottolo e le scale che gli stanno davanti."""
    lato, celle = k["lato"], k["celle"]
    dentro = _OPPOSTO[lato]
    c0, r0, w, h = _rettangolo(celle)
    x, y, lw, lh = ox + c0 * CELL, oy + r0 * CELL, w * CELL, h * CELL
    orizz = lato in "NS"
    lunga, fonda = (lw, lh) if orizz else (lh, lw)
    # sul passaggio non c'è la fila di 🧱: i merli restano quelli del muro accanto
    spesso = CELL if k["muro"] or (k["passo"] and muro_accanto) else _PARAPETTO_SOTTILE
    merlone = max(spesso * 0.62, _PARAPETTO_SOTTILE) + 5        # il merlone, spesso come in pianta

    def rett(a, b, lungo, fondo, attr):
        """a: lungo il muro; b: dal filo esterno verso dentro (negativo: oltre il filo)."""
        if orizz:
            px, pw = x + a, lungo
            py, ph = (y + b if lato == "N" else y + lh - b - fondo), fondo
        else:
            py, ph = y + a, lungo
            px, pw = (x + b if lato == "O" else x + lw - b - fondo), fondo
        return f'<rect x="{_n(px)}" y="{_n(py)}" width="{_n(pw)}" height="{_n(ph)}" {attr}/>'

    g = [f'<g class="camminamento" data-lato="{lato}" data-cordolo="{dentro}" data-ponte="{int(bool(k["passo"]))}" '
         f'data-celle="{len(celle)}" data-quota="{_esc(k["quota"])}">']
    ombra = 'class="ombra" fill="#1a140a" opacity="0.4"'
    g += [rett(3, -9, lunga, 9, ombra), rett(3, fonda, lunga, 9, ombra)]
    for c, r in sorted(celle, key=lambda p: (p[1], p[0])):
        px, py = ox + c * CELL, oy + r * CELL
        tono = "#c2bba8" if (c + r) % 2 else "#bab29e"
        g.append(f'<rect x="{_n(px)}" y="{_n(py)}" width="{CELL}" height="{CELL}" fill="{tono}" '
                 f'stroke="#5d5442" stroke-width="0.8"/>')
    g.append(rett(0, 0, lunga, fonda, 'fill="none" stroke="#1a140a" stroke-width="2"'))
    origine_ = c0 if orizz else r0
    varchi_ = [((a - origine_) * CELL + m_, (b - origine_ + 1) * CELL - m_)      # una porticina ha meno margine
               for a, b in _blocchi(k["passo"]) for m_ in [5 if a == b else 10]]
    for a0, a1 in varchi_:
        g.append('<g class="passaggio">' + rett(a0, 0, a1 - a0, fonda, 'fill="#1a140a" opacity="0.1"') + "</g>")
    # parapetto: fascia di muratura e merli sul filo, con i vuoti fra l'uno e l'altro
    # sopra un passaggio il parapetto è solo tratteggiato: pieno, sembra un muro che lo chiude
    sul_varco = {p - origine_ for p in k["passo"]}
    # sopra un passaggio il parapetto resta pieno: si disegna dopo il portone, che sta sotto
    sopra_il_portone: list = []
    for tratto in (set(range(int(lunga // CELL))) - sul_varco, sul_varco):
        dove = sopra_il_portone if tratto and tratto <= sul_varco else g
        for primo, ultimo in _blocchi(tratto):
            dove.append(rett(primo * CELL, 0, (ultimo + 1 - primo) * CELL,
                             (_MERLO_SUL_PASSAGGIO if primo in sul_varco else merlone) - 4,
                             'fill="#8f856f" stroke="#1a140a" stroke-width="1.6"'))
        for i in sorted(tratto):
            for dove_, largo_ in _merli_del_quadretto(i in sul_varco):
                dove.append(rett((i + dove_) * CELL, -3, CELL * largo_,
                                 _MERLO_SUL_PASSAGGIO if i in sul_varco else merlone,
                                 'class="merlo" fill="#f1e8cc" stroke="#1a140a" '
                                 f'stroke-width="{1.6 if i in sul_varco else 2.4}"'))
    # bordo interno: merlato come fuori, aperto in cima alle scale e dove si entra in un altro corpo
    di, dj = _FUORI[dentro]
    aperti = {(c if orizz else r) - (c0 if orizz else r0)
              for c, r in celle if (c + di, r + dj) in cime
              or ((c + di, r + dj) in (piani or set()) and (c + di, r + dj) not in celle)}
    n = int(lunga // CELL)
    # dove una pedina sta sul filo il cordolo esce dalla casella: sotto il
    # segnalino sembrerebbe una soglia
    sotto = {(c if orizz else r) - (c0 if orizz else r0)
             for c, r in celle & occupate if (c + di, r + dj) not in celle}
    pieni_dentro = [i for i in range(n) if i not in aperti]      # sopra un varco resta pieno: sotto c'è il portone
    for primo, ultimo in _blocchi(set(pieni_dentro)):
        for (fuori_, stretto), tratto in groupby(range(primo, ultimo + 1),
                                                 key=lambda i: (i in sotto, i in sul_varco)):
            tratto = list(tratto)
            alto_ = _MERLO_SUL_PASSAGGIO if stretto else merlone
            b = fonda - (alto_ - 4) + (alto_ - 6 if fuori_ else 0)
            g.append(rett(tratto[0] * CELL, b, len(tratto) * CELL, alto_ - 4,
                          'class="bordo" fill="#8f856f" stroke="#1a140a" stroke-width="1.6"'))
    for i in pieni_dentro:
        alto_ = _MERLO_SUL_PASSAGGIO if i in sul_varco else merlone
        b = fonda - alto_ + 3 + (alto_ - 6 if i in sotto else 0)
        for dove_, largo_ in _merli_del_quadretto(i in sul_varco):
            g.append(rett((i + dove_) * CELL, b, CELL * largo_, alto_,
                          'class="merlo-interno" fill="#f1e8cc" stroke="#1a140a" '
                          f'stroke-width="{1.6 if i in sul_varco else 2.4}"'))
    fronte = "".join(_corpo_varco(k["stato"], lato, x, y, lw, lh, v, spesso * 0.62) for v in varchi_)
    if fronte:
        fronte = fronte[:-len("</g>")] + "".join(sopra_il_portone) + "</g>"
    else:
        g += sopra_il_portone
    if k["quota"]:
        libere = [p for p in sorted(celle - k["muro"], key=lambda p: (p[1], p[0]))
                  if not {p, (p[0] + 1, p[1])} & (occupate | (gradini or set())) and (p[0] + 1, p[1]) in celle]
        libere = [p for p in libere if (p[0] if orizz else p[1]) not in k["passo"]] or libere
        if libere:
            c, r = libere[len(libere) // 5]
            cx, cy = ox + (c + 1) * CELL, oy + (r + 0.5) * CELL
            largo = _largo(k["quota"], 12.5) + 10
            g.append(f'<g class="quota">{_targa_quota(k["quota"], cx, cy, largo, 20, 12.5)}</g>')
    g.append("</g>")
    if fronte and k["quota"]:       # la quota si legge: va sopra il tratteggio
        m_ = re.search(r'<g class="quota">.*?</g>', "".join(g))
        if m_:
            return "".join(g).replace(m_.group(0), ""), fronte[:-4] + m_.group(0) + "</g>"
    return "".join(g), fronte


def _corpo_varco(stato: str, lato: str, x: float, y: float, lw: float, lh: float, varco: tuple,
                 parapetto: float) -> str:
    """Ciò che del passaggio si vede sopra il piano, in pianta: le due linee
    tratteggiate che lo attraversano, gli stipiti massicci e le due ante con
    l'arco d'apertura, tutto dentro lo spessore del muro: niente ne sporge."""
    a0, a1 = varco
    orizz = lato in "NS"
    fonda = lh if orizz else lw

    def pt(a, b):       # a: lungo il muro; b: dal filo esterno verso dentro
        if orizz:
            return (x + a, y + b) if lato == "N" else (x + a, y + lh - b)
        return (x + b, y + a) if lato == "O" else (x + lw - b, y + a)

    def poli(punti, attr):
        return f'<polygon points="{" ".join(f"{_n(px)},{_n(py)}" for px, py in (pt(*p) for p in punti))}" {attr}/>'

    def spezzata(punti, attr):
        return '<path d="M' + "L".join(f"{_n(px)} {_n(py)}" for px, py in (pt(*p) for p in punti)) + f'" {attr}/>'

    g = ['<g class="varco">']
    for a in (a0, a1):
        g.append(spezzata([(a, 0), (a, fonda)], 'class="tratteggio" stroke="#1a140a" stroke-width="2.6" '
                                                'stroke-dasharray="7 5" fill="none"'))
    faccia = pt(0, 0)[1 if orizz else 0]
    g.append(f'<g class="portone" data-stato="{stato}" data-faccia="{_n(faccia)}">')
    legno = 'fill="#a8682c" stroke="#1a140a" stroke-width="1.8"'
    cardine = parapetto + 6                  # le ante, subito dietro il parapetto
    anta = (a1 - a0) / 2                     # ciascuna chiude metà luce
    # aperte verso dentro quanto lo spessore permette, senza toccare il cordolo
    giro = math.asin(min(0.94, max(0.3, (fonda - _CORDOLO - cardine - 4) / anta)))
    if stato == "sfondato":
        anta *= 0.78                         # la testa spezzata
    for capo, s_ in ((a0, 1), (a1, -1)):
        def q(lungo, largo, capo=capo, s_=s_):
            return (capo + s_ * (lungo * math.cos(giro) - largo * math.sin(giro)),
                    cardine + lungo * math.sin(giro) + largo * math.cos(giro))
        pieno = (a1 - a0) / 2                # l'arco d'apertura, dal chiuso all'aperto
        g.append(spezzata([(capo + s_ * pieno * math.cos(giro * i / 8), cardine + pieno * math.sin(giro * i / 8))
                           for i in range(9)],
                          'class="arco-apertura" stroke="#1a140a" stroke-width="1.6" fill="none"'))
        punti = [q(0, -3), q(anta, -3), q(anta, 3), q(0, 3)]
        if stato == "sfondato":
            punti = [q(0, -3), q(anta, -3), q(anta - 9, 0), q(anta - 2, 3), q(0, 3)]
        g.append(poli(punti, 'class="battente" ' + legno))
    if stato == "sfondato":                  # le schegge nel vano
        for t, giu in ((0.7, 6), (1.0, 14), (1.25, 8)):
            a = a0 + (a1 - a0) / 2 * t
            g.append(poli([(a, cardine + giu), (a + 9, cardine + giu + 3), (a + 2, cardine + giu + 6)], legno))
    stipite = 'class="stipite" fill="#d8ceb2" stroke="#1a140a" stroke-width="2.6"'
    largo = 14 if a1 - a0 >= CELL else 6
    for a in (a0 - largo + 1, a1 - 1):
        g.append(poli([(a, parapetto + 1), (a + largo, parapetto + 1), (a + largo, fonda - 1), (a, fonda - 1)],
                      stipite))
    g.append("</g></g>")
    return "".join(g)


def _ostacoli_camminamento(k: dict, ox: float, oy: float) -> list:
    """Parapetto, bordo interno e portone: una scritta non li deve coprire."""
    c0, r0, w, h = _rettangolo(k["celle"])
    x, y, x1, y1 = ox + c0 * CELL, oy + r0 * CELL, ox + (c0 + w) * CELL, oy + (r0 + h) * CELL

    def striscia(lato, da, a):      # fra `da` e `a` px dal bordo `lato`, verso dentro
        return {"N": Box(x, y + da, x1, y + a), "S": Box(x, y1 - a, x1, y1 - da),
                "O": Box(x + da, y, x + a, y1), "E": Box(x1 - a, y, x1 - da, y1)}[lato]

    strisce = [striscia(k["lato"], -4, CELL * 0.6), striscia(_OPPOSTO[k["lato"]], -2, _CORDOLO + 1)]
    for primo, ultimo in _blocchi(k["passo"]):
        fuori = striscia(k["lato"], -4, CELL * 2)      # il portone, nello spessore del muro
        if k["lato"] in "NS":
            strisce.append(Box(ox + primo * CELL, fuori.y0, ox + (ultimo + 1) * CELL, fuori.y1))
        else:
            strisce.append(Box(fuori.x0, oy + primo * CELL, fuori.x1, oy + (ultimo + 1) * CELL))
        # le code del tratteggio, oltre il bordo interno: due fili, non tutto il piano
        fonda = (h if k["lato"] in "NS" else w) * CELL
        coda = striscia(k["lato"], fonda, fonda + 16)
        for a in (primo * CELL + 10, (ultimo + 1) * CELL - 10):
            strisce.append(Box(ox + a - 5, coda.y0, ox + a + 5, coda.y1) if k["lato"] in "NS"
                           else Box(coda.x0, oy + a - 5, coda.x1, oy + a + 5))
    return [Ostacolo("simbolo", b) for b in strisce]


def _box_ante(svg: str) -> list:
    """Il riquadro di ogni portone disegnato: ante e archi d'apertura."""
    esito = []
    for pezzo in svg.split('<g class="portone"')[1:]:
        punti = []
        for d in re.findall(r'<path d="M([^"]*)" class="arco-apertura"', pezzo):
            punti += [tuple(map(float, p.split())) for p in d.split("L")]
        for pts in re.findall(r'<polygon points="([^"]*)" class="battente"', pezzo):
            punti += [tuple(map(float, p.split(","))) for p in pts.split()]
        if punti:
            xs, ys = [p[0] for p in punti], [p[1] for p in punti]
            esito.append(Box(min(xs), min(ys), max(xs), max(ys)))
    return esito


def _box_corpi_portone(svg: str) -> list:
    """Per ogni portone (corpo di guardia disegnato, soglia sul lato di fuori)."""
    esito = []
    for pezzo in svg.split('<g class="varco">')[1:]:
        pezzo = pezzo.split("</g></g>")[0]
        punti = [tuple(map(float, q.split(","))) for pts in re.findall(r'<polygon points="([^"]*)"', pezzo)
                 for q in pts.split()]
        righe = [[tuple(map(float, q.split())) for q in d.split("L")]
                 for d in re.findall(r'<path d="M([^"]*)" class="tratteggio"', pezzo)]
        faccia = float(re.search(r'data-faccia="([\d.]+)"', pezzo).group(1))
        punti += [q for r in righe for q in r]
        xs, ys = [q[0] for q in punti], [q[1] for q in punti]
        corpo = Box(min(xs), min(ys), max(xs), max(ys))
        if righe[0][0][0] == righe[0][-1][0]:      # tratteggi verticali: la soglia è a nord o a sud
            y = corpo.y1 if abs(corpo.y1 - faccia) < abs(corpo.y0 - faccia) else corpo.y0
            soglia = Box(corpo.x0, y - 1, corpo.x1, y + 1)
        else:
            x = corpo.x1 if abs(corpo.x1 - faccia) < abs(corpo.x0 - faccia) else corpo.x0
            soglia = Box(x - 1, corpo.y0, x + 1, corpo.y1)
        esito.append((corpo, soglia))
    return esito


def _portone_della_zona(ancora: Box, portoni: list):
    """Il portone (corpo, soglia) che tocca la zona, entro un quadretto. `None` se
    la zona non ne ha uno (un cancello sfondato): il nome resta sul posto."""
    vicini = [p for p in portoni
              if p[0].x0 - CELL <= ancora.x1 and ancora.x0 <= p[0].x1 + CELL
              and p[0].y0 - CELL <= ancora.y1 and ancora.y0 <= p[0].y1 + CELL]
    return min(vicini, default=None, key=lambda p: abs(p[0].x0 - ancora.x0) + abs(p[0].y0 - ancora.y0))


def _vano(soglia: Box, ante: list) -> Box:
    """La striscia del passaggio fra le ante e la soglia."""
    cx, cy = (soglia.x0 + soglia.x1) / 2, (soglia.y0 + soglia.y1) / 2
    a = min(ante, key=lambda b: abs((b.x0 + b.x1) / 2 - cx) + abs((b.y0 + b.y1) / 2 - cy))
    if soglia.x1 - soglia.x0 > soglia.y1 - soglia.y0:      # soglia a nord o a sud
        m = (a.x1 - a.x0) / 8                              # lontano dallo stipite
        return Box(a.x0 + m, a.y1, a.x1 - m, cy) if cy > a.y1 else Box(a.x0 + m, cy, a.x1 - m, a.y0)
    return Box(a.x1, a.y0, cx, a.y1) if cx > a.x1 else Box(cx, a.y0, a.x0, a.y1)


def _senza(area_: Box, taglio: Box) -> Box:
    """La parte più grande di `area_` che resta fuori da `taglio`."""
    if min(area_.x1, taglio.x1) <= max(area_.x0, taglio.x0) or min(area_.y1, taglio.y1) <= max(area_.y0, taglio.y0):
        return area_
    pezzi = [Box(area_.x0, area_.y0, taglio.x0, area_.y1), Box(taglio.x1, area_.y0, area_.x1, area_.y1),
             Box(area_.x0, area_.y0, area_.x1, taglio.y0), Box(area_.x0, taglio.y1, area_.x1, area_.y1)]
    pezzi = [q for q in pezzi if q.x1 > q.x0 and q.y1 > q.y0]
    return max(pezzi, key=lambda q: (q.x1 - q.x0) * (q.y1 - q.y0), default=area_)


def _ostacoli_torre(celle: set, ox: float, oy: float) -> list:
    """Il muro perimetrale coi merli: una scritta non ci sta a cavallo."""
    c0, r0, w, h = _rettangolo(celle)
    x, y, x1, y1 = ox + c0 * CELL, oy + r0 * CELL, ox + (c0 + w) * CELL, oy + (r0 + h) * CELL
    f = _SPESSORE + 2
    return [Ostacolo("simbolo", b) for b in (Box(x, y - 2, x1, y + f), Box(x, y1 - f, x1, y1 + 2),
                                             Box(x - 2, y, x + f, y1), Box(x1 - f, y, x1 + 2, y1))]


def _voce_cammino(chiave: str, lx: float, y: float) -> str:
    if chiave == "camminamento":
        return (f'<rect x="{_n(lx)}" y="{_n(y - 12)}" width="19" height="15" fill="#bab29e" stroke="#1a140a"/>'
                + "".join(f'<rect x="{_n(lx + i * 7)}" y="{_n(y - 14)}" width="5" height="6" fill="#f1e8cc" '
                          f'stroke="#1a140a"/>' for i in range(3))
                + f'<rect x="{_n(lx)}" y="{_n(y)}" width="19" height="3" fill="#6f6552" stroke="#1a140a"/>')
    return (f'<rect x="{_n(lx + 2)}" y="{_n(y - 8)}" width="7" height="7" fill="#8a5a2b" stroke="#1a140a"/>'
            f'<rect x="{_n(lx + 10)}" y="{_n(y - 8)}" width="7" height="7" fill="#8a5a2b" stroke="#1a140a"/>'
            f'<path d="M{_n(lx + 2)} {_n(y - 14)}v6M{_n(lx + 17)} {_n(y - 14)}v6" stroke="#1a140a" '
            f'stroke-width="1.6" stroke-dasharray="2 2"/>')


# --- R-346: il ponte levatoio crollato -----------------------------------------

_PONTE_RE = re.compile(r"\bponte (levatoio|di pietra)\b", re.IGNORECASE)
_ASSE_BORDO = 11     # px: la larghezza di ciascuno dei due assi di bordo


def _ponti(rows: dict, row_nums: list, ann: dict) -> list[dict]:
    """Le zone «… ponte levatoio …» che hanno travi (🪵) dentro: la zona dà la
    larghezza del ponte e la sua lunghezza."""
    esito = []
    for z in ann["zones"]:
        nome = _PONTE_RE.search(z["text"])
        pietra = bool(nome) and nome[1].lower() == "di pietra"
        if not nome or (pietra and not ann["simboli"]):
            continue
        area = {(c, r) for c, r in _area_zona(z, row_nums[0])
                if 0 <= r < len(row_nums) and 0 <= c < len(rows[row_nums[r]])}
        fatto_di = {rows[row_nums[r]][c] for c, r in area}
        if fatto_di & {"🪵", "🌉"}:
            esito.append({"zona": z, "celle": area, "intero": "🪵" not in fatto_di, "pietra": pietra})
    return esito


def _corpo_ponte_pietra(celle: set, ox: float, oy: float) -> str:
    """Un impalcato di lastre, coi due fianchi nudi: niente parapetti né catene."""
    c0, r0, w, h = _rettangolo(celle)
    x, y, lw, lh = ox + c0 * CELL, oy + r0 * CELL, w * CELL, h * CELL
    per_lungo = lh >= lw
    g = [f'<g class="ponte-pietra"><rect x="{_n(x)}" y="{_n(y)}" width="{_n(lw)}" height="{_n(lh)}" '
         f'fill="#c3bcab" stroke="#1a140a" stroke-width="1"/>']
    passo = CELL * 0.75
    for i in range(1, int((lh if per_lungo else lw) / passo) + 1):
        q, meta = i * passo, (0.4, 0.6)[i % 2]
        g.append(f'<path d="M{_n(x)} {_n(y + q)}h{_n(lw)}M{_n(x + lw * meta)} {_n(y + q - passo)}v{_n(passo)}" '
                 f'stroke="#6f685a" stroke-width="1.4" fill="none"/>' if per_lungo else
                 f'<path d="M{_n(x + q)} {_n(y)}v{_n(lh)}M{_n(x + q - passo)} {_n(y + lh * meta)}h{_n(passo)}" '
                 f'stroke="#6f685a" stroke-width="1.4" fill="none"/>')
    fianchi = (f'M{_n(x)} {_n(y)}v{_n(lh)}M{_n(x + lw)} {_n(y)}v{_n(lh)}' if per_lungo else
               f'M{_n(x)} {_n(y)}h{_n(lw)}M{_n(x)} {_n(y + lh)}h{_n(lw)}')
    g.append(f'<path d="{fianchi}" stroke="#f4ecd8" stroke-width="5" fill="none"/></g>')
    return "".join(g)


def _corpo_ponte(celle: set, ox: float, oy: float, intero: bool = False) -> str:
    """Il ponte nel fossato: tavole di traverso, rotte, i due assi di bordo per
    tutta la lunghezza e una catena su ciascuno."""
    c0, r0, w, h = _rettangolo(celle)
    x, y, lw, lh = ox + c0 * CELL, oy + r0 * CELL, w * CELL, h * CELL
    g = [f'<g class="ponte" data-larghezza="{w}" data-stato="{"intero" if intero else "crollato"}">']
    if intero:
        g.append(f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(lw)}" height="{_n(lh)}" fill="#8a5a2b" '
                 f'stroke="#1a140a" stroke-width="2"/>')
    passo = CELL / 2
    for i in range(int(lh / passo)):
        if i % 5 == 3 and not intero:   # una tavola mancante: si vede l'acqua
            continue
        rotto = (i * 7) % 11
        g.append(f'<rect class="tavola" x="{_n(x + 4)}" y="{_n(y + i * passo + 2)}" width="{_n(lw - 8)}" '
                 f'height="{_n(passo - (1.5 if intero else 4))}" fill="{"#9c6a36" if i % 2 else "#8a5a2b"}" stroke="#1a140a" '
                 f'stroke-width="1.2"/>')
        if intero:
            continue
        g.append(f'<path d="M{_n(x + lw * (0.3 + rotto / 30))} {_n(y + i * passo + 2)}l5 4l-4 3l4 3" '
                 f'stroke="#1a140a" stroke-width="1.2" fill="none"/>')
    for bx in (x, x + lw - _ASSE_BORDO):
        g.append(f'<rect class="asse-bordo" x="{_n(bx)}" y="{_n(y)}" width="{_ASSE_BORDO}" height="{_n(lh)}" '
                 f'rx="2" fill="#5a3814" stroke="#f1e8cc" stroke-width="1.4"/>')
        cx = bx + _ASSE_BORDO / 2
        anelli = "".join(
            f'<ellipse cx="{_n(cx)}" cy="{_n(y + 5 + i * 9)}" rx="{3.8 if i % 2 == 0 else 1.6}" ry="6.2" '
            f'fill="none" stroke="#14100a" stroke-width="3.4"/>'
            f'<ellipse cx="{_n(cx)}" cy="{_n(y + 5 + i * 9)}" rx="{3.8 if i % 2 == 0 else 1.6}" ry="6.2" '
            f'fill="none" stroke="#d9d6cc" stroke-width="1.5"/>' for i in range(int((lh - 8) // 9)))
        g.append(f'<g class="catena">{anelli}</g>')
    g.append("</g>")
    return "".join(g)


def _voce_ponte(lx: float, y: float) -> str:
    return (f'<rect x="{_n(lx + 3)}" y="{_n(y - 11)}" width="13" height="13" fill="#9c6a36" stroke="#1a140a"/>'
            f'<path d="M{_n(lx + 3)} {_n(y - 11)}v13M{_n(lx + 16)} {_n(y - 11)}v13" stroke="#5a3814" '
            f'stroke-width="4"/>'
            f'<path d="M{_n(lx + 4)} {_n(y - 6)}h11M{_n(lx + 4)} {_n(y - 2)}h11" stroke="#1a140a"/>')


# --- R-346: il nome breve in mappa, il testo intero nelle indicazioni ---------

_NOME_LUNGO = 30
# chi si ritira usa la scala, non ci si disegna sopra: la freccia della scala dice dove va
_RITIRATA_RE = re.compile(r"\b(ritirata|evacuazione)\b", re.IGNORECASE)


def _nome_breve(testo: str) -> str:
    """Ciò che sta sulla mappa: prima dei due punti, senza parentesi e, se è
    ancora lungo, prima della prima virgola."""
    if len(testo) <= _NOME_LUNGO:
        return testo
    breve = re.sub(r"\s*\([^)]*\)", "", testo).strip()
    if breve.startswith("Giorno "):     # l'ora da sola non dice che cosa c'è lì
        return breve
    breve = breve.split(":")[0].strip()
    return breve.split(", ")[0] if len(breve) > _NOME_LUNGO else breve


def _zone_ripetute(rows: dict, row_nums: list, ann: dict, cammini: list) -> list:
    """Le zone «Sopra …» tutte dentro un camminamento con il passaggio: dicono la
    stessa cosa di quello e sulla mappa non hanno una scritta loro."""
    return [z for z in ann["zones"] if z["text"].lower().startswith("sopra ")
            and any(k["passo"] and k["zona"] is not z and _area_zona(z, row_nums[0]) <= k["celle"]
                    for k in cammini)]


# --- R-346: edifici e tende ---------------------------------------------------

_EDIFICIO_MIN = 12      # celle di muratura piena contigue: sotto, resta un blocco


def _pieno(celle: set) -> bool:
    """Il corpo riempie il suo rettangolo (a meno di una cella su dieci)."""
    _, _, w, h = _rettangolo(celle)
    return min(w, h) >= 2 and len(celle) >= 0.9 * w * h


def _porte_del_bordo(celle: set, cella) -> list[set]:
    """Le porte che toccano il rettangolo dell'edificio, dentro o subito fuori."""
    c0, r0, w, h = _rettangolo(celle)
    porte = {(c, r) for c in range(c0 - 1, c0 + w + 1) for r in range(r0 - 1, r0 + h + 1)
             if _porta_a_battenti(cella(c, r) or "")}
    return _componenti(porte)


def _falde(x: float, y: float, w: float, h: float, toni: tuple) -> str:
    """Un tetto a due falde con le teste spioventi, visto dall'alto: colmo sul
    lato lungo e quattro displuvi. `toni`: falda in luce, falda in ombra, filo."""
    luce, ombra, filo = toni
    rientro = min(w, h) / 2
    if w >= h:
        a, b = (x + rientro, y + h / 2), (x + w - rientro, y + h / 2)
        falde = [(luce, [(x, y), (x + w, y), b, a]), (ombra, [(x, y + h), (x + w, y + h), b, a]),
                 (luce, [(x, y), a, (x, y + h)]), (ombra, [(x + w, y), b, (x + w, y + h)])]
    else:
        a, b = (x + w / 2, y + rientro), (x + w / 2, y + h - rientro)
        falde = [(luce, [(x, y), a, b, (x, y + h)]), (ombra, [(x + w, y), a, b, (x + w, y + h)]),
                 (luce, [(x, y), (x + w, y), a]), (ombra, [(x, y + h), (x + w, y + h), b])]
    g = [f'<polygon class="falda" points="{" ".join(f"{_n(px)},{_n(py)}" for px, py in punti)}" '
         f'fill="{colore}" stroke="{filo}" stroke-width="1.2" stroke-linejoin="round"/>'
         for colore, punti in falde]
    g.append(f'<path class="colmo" d="M{_n(a[0])} {_n(a[1])}L{_n(b[0])} {_n(b[1])}" stroke="{filo}" '
             f'stroke-width="3.2" stroke-linecap="round" fill="none"/>')
    return "".join(g)


def _soglia(edificio: tuple, porta: set, emoji: str, ox: int, oy: int) -> str:
    """La porta dentro lo spessore del muro, sul lato più vicino, con il battente
    aperto verso fuori."""
    c0, r0, w, h = edificio
    pc, pr, pw, ph = _rettangolo(porta)
    lati = {"N": pr - r0, "S": (r0 + h) - (pr + ph), "O": pc - c0, "E": (c0 + w) - (pc + pw)}
    # la porta corre lungo il lato su cui è larga; se è quadrata, sul lato più vicino
    orizz = pw > ph or (pw == ph and min(lati["N"], lati["S"]) <= min(lati["O"], lati["E"]))
    lato = min(("N", "S") if orizz else ("O", "E"), key=lambda k: lati[k])
    spesso = 11
    if orizz:
        x, lungo = ox + pc * CELL, pw * CELL
        y = oy + r0 * CELL - 1 if lato == "N" else oy + (r0 + h) * CELL - spesso + 1
        box = (x, y, lungo, spesso)
    else:
        y, lungo = oy + pr * CELL, ph * CELL
        x = ox + c0 * CELL - 1 if lato == "O" else ox + (c0 + w) * CELL - spesso + 1
        box = (x, y, spesso, lungo)
    bx, by, bw, bh = box
    g = [f'<rect class="soglia" x="{_n(bx)}" y="{_n(by)}" width="{_n(bw)}" height="{_n(bh)}" '
         f'fill="#b9793b" stroke="#1a140a" stroke-width="1.6"/>']
    g.append(f'<path d="M{_n(bx + bw / 2)} {_n(by)}v{_n(bh)}" stroke="#1a140a" stroke-width="1.6"/>' if orizz else
             f'<path d="M{_n(bx)} {_n(by + bh / 2)}h{_n(bw)}" stroke="#1a140a" stroke-width="1.6"/>')
    if emoji == "🔒":
        g.append(f'<circle cx="{_n(bx + bw / 2)}" cy="{_n(by + bh / 2)}" r="4" fill="#f2d16b" stroke="#1a140a"/>')
    return "".join(g)


def _corpo_edificio(celle: set, porte: list, cella, ox: int, oy: int) -> str:
    """Muro perimetrale di pietra chiara, dentro il tetto a falde scuro."""
    c0, r0, w, h = _rettangolo(celle)
    x, y, lw, lh = ox + c0 * CELL, oy + r0 * CELL, w * CELL, h * CELL
    s = _SPESSORE
    g = [f'<g class="edificio" data-porte="{len(porte)}">',
         f'<rect x="{_n(x + 5)}" y="{_n(y + 6)}" width="{_n(lw)}" height="{_n(lh)}" fill="#1a140a" opacity="0.35"/>',
         f'<rect class="muro" x="{_n(x + 1)}" y="{_n(y + 1)}" width="{_n(lw - 2)}" height="{_n(lh - 2)}" '
         f'fill="#cfc3a4" stroke="#1a140a" stroke-width="2.4"/>',
         _falde(x + s, y + s, lw - 2 * s, lh - 2 * s, ("#8d6a4e", "#6b4c36", "#2a1c10"))]
    for porta in porte:
        c, r = min(porta)
        g.append(_soglia((c0, r0, w, h), porta, cella(c, r), ox, oy))
    g.append("</g>")
    return "".join(g)


def _corpo_tenda(celle: set, ox: int, oy: int) -> str:
    """Telo chiaro, colmo, displuvi e tiranti coi picchetti: si distingue dalla
    muratura anche in grigio perché è la cosa più chiara del cortile."""
    c0, r0, w, h = _rettangolo(celle)
    x, y, lw, lh = ox + c0 * CELL + 4, oy + r0 * CELL + 4, w * CELL - 8, h * CELL - 8
    cx, cy = x + lw / 2, y + lh / 2
    punti = [(x, y, -1, -1), (x + lw, y, 1, -1), (x, y + lh, -1, 1), (x + lw, y + lh, 1, 1),
             (cx, y, 0, -1), (cx, y + lh, 0, 1), (x, cy, -1, 0), (x + lw, cy, 1, 0)]
    g = ['<g class="tenda">']
    for px, py, dx, dy in punti:
        qx, qy = px + dx * 11, py + dy * 11
        g.append(f'<path class="tirante" d="M{_n(px)} {_n(py)}L{_n(qx)} {_n(qy)}" stroke="#1a140a" '
                 f'stroke-width="1.4"/><circle cx="{_n(qx)}" cy="{_n(qy)}" r="2.2" fill="#1a140a"/>')
    g.append(f'<rect class="telo" x="{_n(x)}" y="{_n(y)}" width="{_n(lw)}" height="{_n(lh)}" '
             f'fill="#f3ecd8" stroke="#1a140a" stroke-width="1.8"/>')
    g.append(_falde(x, y, lw, lh, ("#f7f1df", "#ded2b2", "#5a4a30")))
    g.append("</g>")
    return "".join(g)


# --- R-346: oggetti che da soli non si capivano -------------------------------

# fattore sul lato della cella: i glifi fini si leggono solo più grandi
SCALA_GLIFO = {"pr_brazier": 1.35, "pr_crane": 1.45, "pr_anvil": 1.8, "pr_bell": 1.35,
               "pr_secretdoor": 1.5, "pr_tower": 1.9, "pr_target": 1.4, "pr_acido": 1.35}


def _bordo(celle: set, ox: float, oy: float) -> str:
    """Il contorno di un insieme di celle, lato per lato."""
    d = []
    for c, r in sorted(celle):
        x, y = ox + c * CELL, oy + r * CELL
        for vicina, seg in (((c, r - 1), f"M{_n(x)} {_n(y)}h{CELL}"), ((c, r + 1), f"M{_n(x)} {_n(y + CELL)}h{CELL}"),
                            ((c - 1, r), f"M{_n(x)} {_n(y)}v{CELL}"), ((c + 1, r), f"M{_n(x + CELL)} {_n(y)}v{CELL}")):
            if vicina not in celle:
                d.append(seg)
    return "".join(d)


def _quadrati(celle: set, ox: float, oy: float) -> str:
    return "".join(f"M{_n(ox + c * CELL)} {_n(oy + r * CELL)}h{CELL}v{CELL}h{-CELL}Z" for c, r in sorted(celle))


def _corpo_statua(celle: set, ox: int, oy: int) -> str:
    """Una statua sola: basamento sulle sue celle, figura nel rettangolo pieno
    più grande, così non entra nella cella di una pedina."""
    c0, r0, w, h = _rettangolo(_rettangolo_massimo(celle))
    lato = min(w, h) * CELL
    x, y = ox + c0 * CELL + (w * CELL - lato) / 2, oy + r0 * CELL + (h * CELL - lato) / 2
    return (f'<g class="statua"><path data-origine="{_n(ox)},{_n(oy)}" d="{_quadrati(celle, ox, oy)}" '
            f'fill="#d8d0bc"/><path d="{_bordo(celle, ox, oy)}" stroke="#1a140a" stroke-width="1.6" fill="none"/>'
            f'<use href="#pr_statue" x="{_n(x)}" y="{_n(y)}" width="{_n(lato)}" height="{_n(lato)}"/></g>')


def _corpo_pozzo(cella_: tuple, ox: int, oy: int) -> str:
    """La vera di pietra a conci attorno all'acqua scura."""
    cx, cy = ox + (cella_[0] + 0.5) * CELL, oy + (cella_[1] + 0.5) * CELL
    r = CELL * 0.62
    return (f'<g class="pozzo"><circle cx="{_n(cx + 2)}" cy="{_n(cy + 3)}" r="{_n(r)}" fill="#1a140a" opacity="0.35"/>'
            f'<circle cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(r)}" fill="#cfc3a4" stroke="#1a140a" stroke-width="1.8"/>'
            f'<circle cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(r - 4)}" fill="none" stroke="#1a140a" stroke-width="6" '
            f'stroke-dasharray="1.2 6.3" opacity="0.8"/>'
            f'<circle cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(r - 7)}" fill="#2f5d80" stroke="#1a140a" stroke-width="1.6"/></g>')


# --- R-346: il cono del soffio ------------------------------------------------

_CONO_RE = re.compile(r"^Cono\b.*?\b(\d+(?:,\d+)?) m\b")


def _cono_35(lato: int) -> list[int]:
    """La sagoma a griglia 3.5 di un cono in ortogonale lungo `lato` quadretti:
    le larghezze fila per fila dal vertice. Vale un quadretto dentro il quarto di
    cerchio il cui angolo lontano dista al più `lato` (diagonali 1-2-1)."""
    return [2 * sum(int(1.5 * (i + 1)) + j - i <= lato for i in range(j + 1)) for j in range(lato)]


_LINEA_RE = re.compile(r"^Linea\b.*?\b(\d+(?:,\d+)?) m\b")


def _coni(rows: dict, row_nums: list, n_cols: int, ann: dict) -> list[dict]:
    """I soffi dichiarati da una zona «Cono … N m» o «Linea … N m» (la linea è
    larga un quadretto, 1,5 m): vertice sul lato del drago
    (l'unica creatura con `@taglia`) rivolto verso la zona, lunghezza dai dati.
    Senza un drago solo, o in diagonale, non si disegna niente."""
    righe = len(row_nums)

    def unita(c, r):
        return 0 <= r < righe and 0 <= c < len(rows[row_nums[r]]) \
            and (SYMBOLS.get(rows[row_nums[r]][c]) or {}).get("mode") == "unit"

    ingombri = set()
    for (c, rn), taglia in ann.get("taglie", {}).items():
        lato, r = LATO_TAGLIA[taglia], rn - row_nums[0]
        corpo = next((k for k in _componenti({(x, y) for y in range(righe) for x in range(n_cols)
                                              if unita(x, y) and rows[row_nums[y]][x] == rows[row_nums[r]][c]})
                      if (c, r) in k), set()) if unita(c, r) else set()
        if corpo and _rettangolo(corpo)[2:] == (lato, lato):
            ingombri.add(_rettangolo(corpo))
        else:       # segnalino solo: l'angolo nord-ovest, come lo scrive il compilatore
            ingombri.add((c, r, lato, lato))
    esito = []
    for z in ann["zones"]:
        m = _CONO_RE.match(z["text"])
        forma = "cono" if m else "linea"
        m = m or _LINEA_RE.match(z["text"])
        if m and ann.get("soffio"):
            esito.append(_soffio_a_quadretti(z, ann["soffio"], row_nums[0]))
            continue
        if not m or len(ingombri) != 1:
            continue
        c0, r0, w, h = next(iter(ingombri))
        zc0, zr0, zw, zh = _rettangolo(_area_zona(z, row_nums[0]))
        dx, dy = zc0 + zw / 2 - (c0 + w / 2), zr0 + zh / 2 - (r0 + h / 2)
        if min(abs(dx), abs(dy)) > 0.41 * max(abs(dx), abs(dy)):
            continue
        if abs(dy) >= abs(dx):
            verso = "N" if dy < 0 else "S"
            vertice = (min(max(int(zc0 + zw / 2), c0), c0 + w), r0 if verso == "N" else r0 + h)
        else:
            verso = "O" if dx < 0 else "E"
            vertice = (c0 if verso == "O" else c0 + w, min(max(int(zr0 + zh / 2), r0), r0 + h))
        raggio = float(m.group(1).replace(",", ".")) / 1.5
        lato = int(raggio + 0.5)
        if forma == "linea":
            esito.append({"zona": z, "forma": forma, "verso": verso, "lato": lato,
                          **_linea(verso, lato, (c0, r0, w, h), (zc0 + zw / 2, zr0 + zh / 2), n_cols, righe)})
            continue
        vx, vy = vertice
        celle = set()
        for j, largo in enumerate(_cono_35(lato)):
            for i in range(-largo // 2, largo // 2):
                celle.add({"N": (vx + i, vy - 1 - j), "S": (vx + i, vy + j),
                           "O": (vx - 1 - j, vy + i), "E": (vx + j, vy + i)}[verso])
        if abs(raggio - lato) > 0.01:      # fra due quadretti la sagoma 3.5 non c'è: contano i centri
            ux, uy = {"N": (0, -1), "S": (0, 1), "O": (-1, 0), "E": (1, 0)}[verso]
            celle = {(c, r) for c in range(n_cols) for r in range(righe)
                     if math.hypot(c + 0.5 - vx, r + 0.5 - vy) <= raggio
                     and abs((c + 0.5 - vx) * uy - (r + 0.5 - vy) * ux)
                     <= (c + 0.5 - vx) * ux + (r + 0.5 - vy) * uy}
        celle = {(c, r) for c, r in celle if 0 <= c < n_cols and 0 <= r < righe}
        # dove sta il nome: la metà lontana del cono
        meta = lato // 2
        ancora = {"N": (vx - meta, vy - lato, 2 * meta, lato - meta), "S": (vx - meta, vy + meta, 2 * meta, lato - meta),
                  "O": (vx - lato, vy - meta, lato - meta, 2 * meta), "E": (vx + meta, vy - meta, lato - meta, 2 * meta)}[verso]
        esito.append({"zona": z, "forma": forma, "verso": verso, "lato": lato, "vertice": vertice,
                      "raggio": raggio, "celle": celle, "ancora": ancora})
    return esito


def _linea(verso: str, lato: int, drago: tuple, mira: tuple, n_cols: int, righe: int) -> dict:
    """La linea dal lato del drago verso il centro della zona: la fila è quella
    del centro (fra due file, quella a ovest o a nord), tenuta dentro l'ingombro."""
    c0, r0, w, h = drago
    lungo_y = verso in "NS"
    da, largo = (c0, w) if lungo_y else (r0, h)
    fila = min(max(math.ceil(mira[0 if lungo_y else 1]) - 1, da), da + largo - 1)
    bordo = {"N": r0, "S": r0 + h, "O": c0, "E": c0 + w}[verso]
    passi = range(bordo - 1, bordo - lato - 1, -1) if verso in "NO" else range(bordo, bordo + lato)
    celle = {(fila, p) if lungo_y else (p, fila) for p in passi}
    celle = {(c, r) for c, r in celle if 0 <= c < n_cols and 0 <= r < righe}
    vertice = (fila + 0.5, bordo) if lungo_y else (bordo, fila + 0.5)
    # dove sta il nome: accanto alla metà lontana
    meta = lato // 2
    lontano = bordo - lato if verso in "NO" else bordo + meta
    ancora = (fila + 1, lontano, 8, lato - meta) if lungo_y else (lontano, fila + 1, lato - meta, 3)
    return {"vertice": vertice, "celle": celle, "ancora": ancora}


def _soffio_a_quadretti(zona: dict, dato: dict, row_min: int) -> dict:
    celle = set().union(*(_area_zona({"a": a, "b": b}, row_min) for a, b in dato["aree"]))
    (c1, r1), (c2, r2) = dato["bocca"]
    c0, r0, w, h = _rettangolo(celle)
    return {"zona": zona, "forma": "celle", "verso": "N", "lato": max(w, h), "celle": celle,
            "vertice": ((c1 + c2) / 2 + 0.5, (r1 + r2) / 2 - row_min + 0.5),
            "ancora": (c0 + w // 2 - 4, r0, 8, 3)}


def _vertice_px(k: dict, ox: float, oy: float) -> tuple:
    return ox + k["vertice"][0] * CELL, oy + k["vertice"][1] * CELL


def _lati_cono(k: dict, ox: float, oy: float) -> list[tuple]:
    """I due lati del soffio, dal drago all'estremo: ((inizio), (fine)). Per il
    cono sono i raggi del quarto di cerchio, per la linea i due bordi lunghi."""
    if k["forma"] == "celle":
        return []
    vx, vy = _vertice_px(k, ox, oy)
    ux, uy = {"N": (0, -1), "S": (0, 1), "O": (-1, 0), "E": (1, 0)}[k["verso"]]
    if k["forma"] == "linea":
        r, m = k["lato"] * CELL, CELL / 2
        return [((vx + s * uy * m, vy + s * ux * m), (vx + s * uy * m + r * ux, vy + s * ux * m + r * uy))
                for s in (-1, 1)]
    r = k["raggio"] * CELL * math.sqrt(0.5)
    return [((vx, vy), (vx + r * (ux - s * uy), vy + r * (uy + s * ux))) for s in (-1, 1)]


def _punto_soffio(v: tuple) -> str:
    """Il punto da cui parte il soffio, sul bordo del drago."""
    return (f'<circle cx="{_n(v[0])}" cy="{_n(v[1])}" r="6" fill="#1f3d0c" stroke="{PAPER}" '
            f'stroke-width="2"/>')


def _disegno_linea(k: dict, ox: float, oy: float, griglia: tuple) -> str:
    """Le caselle prese e i loro due bordi, chiusi in punta: dal drago."""
    (a, b), (c, d) = _lati_cono(k, ox, oy)
    contorno = f'M{_n(a[0])} {_n(a[1])}L{_n(b[0])} {_n(b[1])}L{_n(d[0])} {_n(d[1])}L{_n(c[0])} {_n(c[1])}'
    gx, gy, gw, gh = griglia
    acido = _di_acido(k)
    riempi = 'fill="url(#pat_acido)"' if acido else 'fill="#7bbf3a" opacity="0.42"'
    tratto = ' stroke-dasharray="11 6"' if acido else ""
    return ((_PAT_ACIDO if acido else "") + f'<g class="linea-soffio" data-dir="{k["verso"]}" data-lato="{k["lato"]}" mask="url(#m_pedine)">'
            f'<clipPath id="clip_cono"><rect x="{_n(gx)}" y="{_n(gy)}" width="{_n(gw)}" height="{_n(gh)}"/></clipPath>'
            f'<g clip-path="url(#clip_cono)">'
            f'<path d="{_quadrati(k["celle"], ox, oy)}" {riempi}/>'
            f'<path d="{contorno}" stroke="{PAPER}" stroke-width="7" fill="none"/>'
            f'<path d="{contorno}" stroke="#1f3d0c" stroke-width="3.8" stroke-linejoin="round" fill="none"{tratto}/>'
            f'</g>{_punto_soffio(_vertice_px(k, ox, oy))}</g>')


def _contorno_soffio(k: dict, ox: float, oy: float) -> list:
    """I tratti del soffio: i due lati e, per il cono, l'arco."""
    if k["forma"] == "linea":
        return [f'M{_n(a[0])} {_n(a[1])}L{_n(b[0])} {_n(b[1])}' for a, b in _lati_cono(k, ox, oy)]
    (v, a), (_, b) = _lati_cono(k, ox, oy)
    r = _n(k["raggio"] * CELL)
    return [f'M{_n(v[0])} {_n(v[1])}L{_n(x)} {_n(y)}' for x, y in (a, b)] + [
        f'M{_n(a[0])} {_n(a[1])}A{r} {r} 0 0 1 {_n(b[0])} {_n(b[1])}']


def _disegno_cono(k: dict, ox: float, oy: float, griglia: tuple) -> str:
    """Le caselle prese (la regola) e sopra il settore dal vertice sul drago:
    due lati dritti e l'arco, così il verso si legge a colpo d'occhio."""
    if k["forma"] == "linea":
        return _disegno_linea(k, ox, oy, griglia)
    acido = _di_acido(k)
    defs, tratto = (_PAT_ACIDO, ' stroke-dasharray="11 6"') if acido else ("", "")
    if k["forma"] == "celle":
        bordo = _bordo(k["celle"], ox, oy)
        vx, vy = k["vertice"]
        riempi = 'fill="url(#pat_acido)"' if acido else 'fill="#7bbf3a" opacity="0.4"'
        return (defs + f'<g class="cono" data-quadretti="{len(k["celle"])}" data-origine="{_n(vx)},{_n(vy)}">'
                f'<g mask="url(#m_pedine)"><path d="{_quadrati(k["celle"], ox, oy)}" {riempi}/>'
                f'<path d="{bordo}" stroke="{PAPER}" stroke-width="7" stroke-linecap="square" fill="none"/>'
                f'<path class="lato" d="{bordo}" stroke="#1f3d0c" stroke-width="3.8" '
                f'stroke-linecap="{"butt" if acido else "square"}" fill="none"{tratto}/></g>'
                # la bocca sta dentro lo spazio del drago: fuori dalla maschera, se no sparisce
                f'{_punto_soffio(_vertice_px(k, ox, oy))}</g>')
    (v, a), (_, b) = _lati_cono(k, ox, oy)
    r = _n(k["raggio"] * CELL)
    arco = f'A{r} {r} 0 0 1 {_n(b[0])} {_n(b[1])}'
    settore = f'M{_n(v[0])} {_n(v[1])}L{_n(a[0])} {_n(a[1])}{arco}Z'
    bordi = _contorno_soffio(k, ox, oy)
    gx, gy, gw, gh = griglia
    pieno = 'fill="url(#pat_acido)"' if acido else 'fill="#7bbf3a" opacity="0.34"'
    return (defs + f'<g class="cono" data-dir="{k["verso"]}" data-lato="{k["lato"]}" '
            f'data-origine="{k["vertice"][0]},{k["vertice"][1]}" mask="url(#m_pedine)">'
            f'<clipPath id="clip_cono"><rect x="{_n(gx)}" y="{_n(gy)}" width="{_n(gw)}" height="{_n(gh)}"/></clipPath>'
            f'<g clip-path="url(#clip_cono)">'
            f'<path d="{_quadrati(k["celle"], ox, oy)}" fill="#7bbf3a" opacity="0.14"/>'
            f'<path d="{settore}" {pieno}/>'
            + "".join(f'<path d="{d}" stroke="{PAPER}" stroke-width="7" fill="none"/>' for d in bordi)
            + "".join(f'<path class="{"lato" if i < 2 else "arco"}" d="{d}" stroke="#1f3d0c" '
                      f'stroke-width="3.8" stroke-linecap="{"butt" if acido else "round"}" fill="none"{tratto}/>'
                      for i, d in enumerate(bordi))
            + f'</g>{_punto_soffio(v)}</g>')


def _celle_protette(rows: dict, row_nums: list) -> set:
    """(c, riga stampata) che un percorso non deve coprire: la porta segreta e le
    scalette, che hanno la loro freccia (le rampe lunghe il percorso le sale)."""
    scale, esito = set(), set()
    for r, rn in enumerate(row_nums):
        for c, e in enumerate(rows[rn]):
            if e == "🪜":
                scale.add((c, r))
            elif (SYMBOLS.get(e) or {}).get("prop") == "pr_secretdoor":
                esito.add((c, rn))
    for comp in _componenti(scale):
        if len(comp) <= 2:
            esito |= {(c, row_nums[r]) for c, r in comp}
    return esito


def _punta_libera(pts: list, protette: list, pedine: list) -> list:
    """Se il percorso finisce su una cella protetta, la punta arretra lungo il
    tracciato fino al primo posto libero (né cella protetta né pedina)."""
    def dentro(p, b):
        return b.x0 < p[0] < b.x1 and b.y0 < p[1] < b.y1

    if not any(dentro(pts[-1], b) for b in protette):
        return pts
    for i in range(len(pts) - 1, 0, -1):
        (x0, y0), (x1, y1) = pts[i - 1], pts[i]
        lungo = math.hypot(x1 - x0, y1 - y0)
        for passo in range(int(lungo)):
            t = 1 - passo / lungo
            p = (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
            if not any(dentro(p, b) for b in protette + pedine):
                return pts[:i] + [p]
    return pts


def _maschera_pedine(pedine: set, capi: dict, ox: float, oy: float, w: float, h: float, row_min: int,
                     protette: set = frozenset(), pezzi: list = ()) -> str:
    """Ciò che passa sotto le pedine si interrompe attorno a ognuna. `pezzi`
    sono le creature di una schiera «@forze», che non stanno al centro delle celle."""
    g = [f'<mask id="m_pedine" maskUnits="userSpaceOnUse" x="0" y="0" width="{_n(w)}" height="{_n(h)}">'
         f'<rect width="{_n(w)}" height="{_n(h)}" fill="#fff"/>']
    for c, rn in sorted(pedine):
        g.append(f'<circle cx="{_n(ox + (c + 0.5) * CELL)}" cy="{_n(oy + (rn - row_min + 0.5) * CELL)}" '
                 f'r="{_n(CELL * 0.52)}" fill="#000"/>')
    for x, y, lato in pezzi:
        g.append(f'<circle cx="{_n(ox + x * CELL)}" cy="{_n(oy + y * CELL)}" r="{_n(lato * CELL * 0.52)}" fill="#000"/>')
    for (c, rn), lato in sorted(capi.items()):
        if lato > 1:
            g.append(f'<rect x="{_n(ox + c * CELL)}" y="{_n(oy + (rn - row_min) * CELL)}" '
                     f'width="{lato * CELL}" height="{lato * CELL}" fill="#000"/>')
    for c, rn in sorted(protette):
        g.append(f'<rect x="{_n(ox + c * CELL)}" y="{_n(oy + (rn - row_min) * CELL)}" '
                 f'width="{CELL}" height="{CELL}" fill="#000"/>')
    g.append("</mask>")
    return "".join(g)


# --- R-346: il nome breve di ciò che il solo disegno non basta a dire ---------

# il nome viene dalla legenda (`breve`); qui le parole con cui i dati lo hanno
# già nominato (nessuna: basta una zona piccola sulla cella)
_GIA_DETTO = {"torre": ("torr",), "gru": ("gru",), "obiettivo": (), "acido": ("acid",), "scala": ("scal", "salit")}


def _pozzi(rows: dict, row_nums: list, ann: dict) -> list[tuple[tuple, bool]]:
    """(cella, ha già la sua zona): l'acqua di una sola cella che una zona chiama
    «pozzo», o che sta nel lastricato quando i dati elencano un pozzo."""
    def cella(c, r):
        if not (0 <= r < len(row_nums)) or not (0 <= c < len(rows[row_nums[r]])):
            return None
        return rows[row_nums[r]][c]

    esito = [((z["a"][0], z["a"][1] - row_nums[0]), True) for z in ann["zones"]
             if z["a"] == z["b"] and z["text"].lower().startswith("pozzo")
             and cella(z["a"][0], z["a"][1] - row_nums[0]) == "🟦"]
    # il richiamo che lo nomina vale quanto la zona: «Il pozzo sulla cisterna»
    for m in ann.get("marks", ()):
        posto = (m["coord"][0], m["coord"][1] - row_nums[0])
        if re.search(r"\bpozzo\b", m["text"], re.IGNORECASE) \
                and cella(*posto) == "🟦" and all(posto != p for p, _ in esito):
            esito.append((posto, True))
    if not esito and any("pozzo" in z["text"].lower() for z in ann["zones"]):
        esito = [((c, r), False) for r, rn in enumerate(row_nums) for c, e in enumerate(rows[rn])
                 if e == "🟦" and all(cella(c + dc, r + dr) == "⬜" for dc, dr in _FUORI.values())]
    return esito


def _oggetti_da_nominare(rows: dict, row_nums: list, ann: dict, torri: list) -> list[tuple[str, set]]:
    dentro_torri = set().union(set(), *(area for area, _ in torri))
    esito = []
    for emoji, nome in ((e, v["breve"]) for e, v in SYMBOLS.items() if "breve" in v):
        parole = _GIA_DETTO.get(nome, ())
        celle = {(c, r) for r, rn in enumerate(row_nums) for c, e in enumerate(rows[rn]) if e == emoji}
        detti = _bersagli(rows, row_nums, ann) if nome == "obiettivo" else {}
        # una cella «torre» dentro un corpo di torre non è un'altra torre
        for comp in _componenti(celle - dentro_torri if nome == "torre" else celle):
            if emoji == "🪜" and len(comp) > 2:     # una rampa si riconosce da sé
                continue
            nominato = any(
                (area := _area_zona(z, row_nums[0])) & comp and len(area) <= max(6, 4 * len(comp))
                and (not parole or any(p in z["text"].lower() for p in parole))
                for z in ann["zones"])
            if not nominato:
                if comp <= detti.keys():
                    nomi = {detti[p] for p in comp}
                    if nomi & {"balista", "curva"}:     # il disegno basta
                        continue
                    esito.append(("catapulte" if len(comp) > 1 else "catapulta", comp))
                else:
                    esito.append((nome, comp))
    return esito + [("pozzo", {posto}) for posto, detto in _pozzi(rows, row_nums, ann) if not detto]


def _scritta_oggetto(nome: str, ancora: Box) -> Etichetta:
    largo, alto = _largo(nome, 10.5) + 8, 14

    def disegna(box: Box, _k: int) -> str:
        return (f'<rect x="{_n(box.x0)}" y="{_n(box.y0)}" width="{_n(largo)}" height="{alto}" rx="3" '
                f'fill="{PAPER}" opacity="0.92" stroke="#1a140a" stroke-width="0.6"/>'
                f'<text x="{_n(box.x0 + largo / 2)}" y="{_n(box.y0 + 10.5)}" font-size="10.5" '
                f'font-weight="bold" text-anchor="middle" fill="#2c2313">{_esc(nome)}</text>')

    partenza = ((ancora.x0 + ancora.x1 - largo) / 2, ancora.y1 + 1)
    return Etichetta("oggetto", nome, ancora, [(largo, alto)], partenza, dati={"disegna": disegna})


def _corpi_continui(rows: dict, row_nums: list, n_cols: int, ann: dict,
                    ox: int, oy: int, tessere: frozenset = frozenset()) -> tuple[list[str], set, set, list]:
    """(disegni, celle assorbite {(c, r)}, simboli con un corpo, torri [(celle, quota)])."""
    celle: dict[str, set] = {}
    for r, rn in enumerate(row_nums):
        for c, e in enumerate(rows[rn]):
            celle.setdefault(e, set()).add((c, r))

    def cella(c, r):
        if not (0 <= r < len(row_nums)) or not (0 <= c < len(rows[row_nums[r]])):
            return None
        return rows[row_nums[r]][c]

    svg: list[str] = []
    assorbite: set = set()
    con_corpo: set = set()
    torri = _torri(rows, row_nums, ann)
    cammini = _camminamenti(rows, row_nums, ann)
    for area, quota in torri:
        porte_t = celle.get("🚪", set()) & area
        if _tonda(area, ann, row_nums[0]):
            c0, r0, w, h = _rettangolo(area)
            svg.append(_corpo_torre_tonda(ox + (c0 + w / 2) * CELL, oy + (r0 + h / 2) * CELL, min(w, h) * CELL / 2,
                                          [(ox + (c + 0.5) * CELL, oy + (r + 0.5) * CELL) for c, r in porte_t]))
        else:
            svg.append(_corpo_torre(area, quota, ox, oy, _contatti(area, cammini), porte_t,
                                    _porte_di_ferro(row_nums, ann) & porte_t,
                                    simbolo=area <= celle.get("🗼", set())))
        for e in ("🔳", "🧱", "🗼", "🚪"):
            dentro = celle.get(e, set()) & area
            celle.get(e, set()).difference_update(dentro)
            assorbite |= dentro
            if dentro and e == "🗼":
                con_corpo.add(e)
    # camminamenti: piano, parapetto e, sotto, il portone
    portoni: list[str] = []
    if cammini:
        cime = _cime_scale(rows, row_nums, ann)
        cime = set(cime).union(*(r["celle"] for r in _scale(rows, row_nums, ann)[0]
                                 if r.get("aperti") and not r.get("varco")))
        pedine = {p for e, s_ in celle.items() if (SYMBOLS.get(e) or {}).get("mode") == "unit" for p in s_}
        piani = set().union(*(k["celle"] for k in cammini), *(area for area, _ in torri))
        gradini = set().union(set(), *(area for area, _ in _zone_varco(rows, row_nums, ann)))
        for k in cammini:
            piano, fronte = _corpo_camminamento(
                k, cime, pedine, ox, oy, piani, gradini,
                any(a["muro"] and a["lato"] == k["lato"] and _filo(a) == _filo(k) for a in cammini))
            aperti = "".join(_accessi(_porte_torre(area, _contatti(area, [k], gradini), ann, row_nums[0]), ox, oy)
                             for area, _ in torri)
            piano = piano[:-len("</g>")] + aperti + "</g>"
            svg.append(piano)
            portoni.append(fronte)
            for e in ("🏰", "🧱", "⬜", "🔳", "🚪", "🔒"):
                dentro = celle.get(e, set()) & k["celle"]
                celle.get(e, set()).difference_update(dentro)
                assorbite |= dentro
                if dentro and e in ("🧱", "🚪", "🔒"):
                    con_corpo.add(e)
    for p_ in _ponti(rows, row_nums, ann):
        svg.append(_corpo_ponte_pietra(p_["celle"], ox, oy) if p_["pietra"]
                   else _corpo_ponte(p_["celle"], ox, oy, p_["intero"]))
        for e in ("🪵", "🌉"):
            dentro = celle.get(e, set()) & p_["celle"]
            celle.get(e, set()).difference_update(dentro)
            assorbite |= dentro
    # tende ed edifici: la muratura piena prende muro e tetto, le porte nel muro
    for comp in _componenti(celle.get("🎪", set())):
        if _pieno(comp):
            svg.append(_corpo_tenda(comp, ox, oy))
            assorbite |= comp
            con_corpo.add("🎪")
    for comp in _componenti(celle.get("⬛", set()) | celle.get("🚪", set()) | celle.get("🔒", set())):
        muratura = comp & celle.get("⬛", set())
        if ann.get("ambiente") in ("interni", "caverna") or len(muratura) < _EDIFICIO_MIN or not _pieno(comp):   # al chiuso è roccia o muro
            continue
        porte = _porte_del_bordo(comp, cella)
        svg.append(_corpo_edificio(comp, porte, cella, ox, oy))
        assorbite |= comp
        for porta in porte:
            assorbite |= porta
            for e in ("🚪", "🔒"):
                celle.get(e, set()).difference_update(porta)
        con_corpo.add("⬛")
    # statue su più celle e pozzi (la cella d'acqua che una zona chiama «pozzo»)
    for comp in _componenti(celle.get("🗿", set())):
        if len(comp) > 1:
            svg.append(_corpo_statua(comp, ox, oy))
            assorbite |= comp
    for posto, _ in _pozzi(rows, row_nums, ann):
        svg.append(_corpo_pozzo(posto, ox, oy))
    # pendio: sotto a tutto il resto
    for comp in _componenti(celle.get("🪨", set())):
        if len(comp) < _MASSA_MIN:
            continue
        d = _region_path({(r, c) for c, r in comp}, ox, oy)
        svg.append(f'<g class="pendio"><path d="{d}" fill="#b7a888" stroke="#4a3c26" stroke-width="1.6"/>'
                   f'<path d="{d}" fill="url(#t_pendio)"/></g>')
        assorbite |= comp
        con_corpo.add("🪨")
    disegni, prese = _disegna_scale(rows, row_nums, ann, ox, oy)
    if disegni:
        svg += disegni
        assorbite |= prese
        con_corpo.add("🪜")
    for emoji in sorted(filter(_porta_a_battenti, filter(None, celle)), reverse=True):
        for comp in _componenti(celle.get(emoji, set())):
            if len(comp) > 1:
                svg.append(_corpo_porta(comp, emoji, ox, oy))
                assorbite |= comp
                con_corpo.add(emoji)
    parapetto = set() if "🧱" in tessere else celle.get("🧱", set())
    for verticale in (False, True):
        for corsa in _corse(parapetto, verticale):
            lato = _lato_fuori(corsa, verticale, cella, n_cols, len(row_nums))
            c, r = corsa[0]
            x0 = ox + (c + (lato == "E")) * CELL
            y0 = oy + (r + (lato == "S")) * CELL
            svg.append(f'<g class="parapetto" data-lato="{lato}">'
                       f'{_merlatura(x0, y0, len(corsa) * CELL, lato)}</g>')
            assorbite |= set(corsa)
            con_corpo.add("🧱")
    # il muretto isolato porta gli stessi merli, al centro della sua cella
    for c, r in sorted(parapetto - assorbite):
        svg.append(f'<g class="parapetto" data-lato="">'
                   f'{_merlatura(ox + c * CELL + 2, oy + (r + 0.5) * CELL - 5, CELL - 4, "N")}</g>')
        assorbite.add((c, r))
        con_corpo.add("🧱")
    return svg + list(filter(None, portoni)), assorbite, con_corpo, torri


# --- R-346: i gruppi di pedine ------------------------------------------------

_GRUPPO_MIN = 4   # pedine contigue oltre le quali un blocco si chiama e si conta


def _rettangolo_massimo(celle: set) -> set:
    """Il rettangolo pieno più grande dentro `celle` (a parità: il più in alto a sinistra)."""
    migliore, area = set(), 0
    for c0, r0 in sorted(celle, key=lambda p: (p[1], p[0])):
        largo = 10 ** 6
        r = r0
        while (c0, r) in celle:
            n = 0
            while n < largo and (c0 + n, r) in celle:
                n += 1
            largo = n
            if largo * (r - r0 + 1) > area:
                area = largo * (r - r0 + 1)
                migliore = {(c, rr) for c in range(c0, c0 + largo) for rr in range(r0, r + 1)}
            r += 1
    return migliore


def _nome_gruppo(testo: str) -> str:
    """Il nome breve dal testo del mark: «Anello — arco SUD (…)» → «Arco SUD»."""
    nome, prima = testo, None
    while nome != prima:            # le parentesi annidate, dall'interno
        prima, nome = nome, re.sub(r"\s*\([^()]*\)", "", nome)
    nome = nome.split(",")[0]
    nome = nome.split("—")[-1]
    nome = re.split(r"\s+(?:della|del|dalla|dal|sulla|verso|nel)\s+", nome.strip())[0]
    return nome[:1].upper() + nome[1:]


# le parole che il segno sulla pedina dice già: un nome fatto solo di queste si tace
_PAROLE_DEL_SEGNO = {
    "orco": "orco orchi", "hobgoblin": "hobgoblin",
    "veterano": "hobgoblin veterano veterani sergente sergenti", "orog": "orog",
    "worg": "worg riders cavalcaworg", "bugbear": "bugbear", "troll": "troll", "gigante": "gigante giganti",
    "ettin": "ettin", "incantatore": "incantatore incantatori",
    "sacerdote": "sacerdote sacerdoti chierico chierici warpriest warpriests sciamano sciamani shamano shamani", "drago": "drago", "reale": "guardia guardie reale reali",
    "elite": "nani d elite élite", "balestriere": "balestriere balestrieri", "ingegnere": "ingegnere ingegneri genieri", "veterani": "veterano veterani nani",
}


def _aggiunge(nome: str, ruolo: str) -> bool:
    """Il nome di una schiera dice più del segno delle sue pedine."""
    parole = set(re.findall(r"[^\W\d_]+", nome.lower())) - {"i", "il", "gli", "le", "la"}
    return not parole <= set(_PAROLE_DEL_SEGNO.get(ruolo, "").split())


def _ingombro(coord: tuple, lato: int) -> set:
    """Le celle (colonna, riga stampata) sotto un capo con l'angolo in `coord`."""
    return {(coord[0] + i, coord[1] + j) for i in range(lato) for j in range(lato)}


_CANTATRICE_RE = re.compile(r"cant(a|i)tric", re.IGNORECASE)


# Il ruolo si legge dal nome che il richiamo dà alla schiera, e solo se il nome
# comincia da lì: «Riserva: 2 unità di balestrieri e 1 di veterani» è mista.
_RUOLI = (("cantatrice", _CANTATRICE_RE),
          ("reale", re.compile(r"^(?:\d+\s+)?guardi[ae]\s+real", re.IGNORECASE)),
          ("balestriere", re.compile(r"^(?:(?:i\s+)?\d+\s+)?balestrier", re.IGNORECASE)),
          ("ingegnere", re.compile(r"^(?:\d+\s+)?(?:ingegner|genier)", re.IGNORECASE)),
          ("elite", re.compile(r"^[^,:+]*?(?<!\w)[eé]lite(?!\w)", re.IGNORECASE)))


# un richiamo senza ruolo ferma la macchia solo se nomina un'altra schiera
_SCHIERA_RE = re.compile(r"guerrieri|veterani|difensori|riserva|orchi|nani|uomini|hobgoblin|anello|nucleo|"
                         r"retroguardia|cuneo|\bala\b|coda|testa", re.IGNORECASE)


# L'orda: il tipo si legge dal richiamo. Se il testo ne nomina più d'uno la
# schiera è mista e resta generica: il tipo non si indovina.
_NEMICI_EMOJI = legenda.nemici()
_TIPI_NEMICI = {
    "orco": r"\borch[ie]\w*|\borc[oh]\w*|\bberserker",
    "hobgoblin": r"\bhobgoblin",
    "orog": r"\borog\b",
    "bugbear": r"\bbugbear",
    # «gigante» in coda a un altro nome è un aggettivo (ragno gigante)
    "gigante": r"^(?:\d+\s+|il\s+)?gigant[ei]\b|\bgiganti\b|\bgigante\s+d(?:elle|el|i)\b",
    "ettin": r"\bettin\b",
    # divino o arcano: l'Adepto dell'SRD è divino, il «war adept» di questa campagna è uno stregone
    "sacerdote": r"\bwarpriest|\bchieric[oi]|\bsacerdot|\b(?:sciam|sham)an|(?<!war )\badept",
    "incantatore": r"\bwar\s*adept|\bmag(?:hi|o)\b|\bstregon",
    "drago": r"\bdrago\b|\bviverne?\b|\bwyvern",
}


def _ruolo_nemico(testo: str) -> str:
    t = testo.lower()
    if "·" in t or "contrada" in t:     # un elenco di contrade («Torre · Drago · Ombre»): nomi, non mostri
        return ""
    if "worg" in t:            # chi cavalca si riconosce dalla cavalcatura
        return "worg"
    if re.search(r"\btroll\b", t):
        return "troll"
    trovati = {nome for nome, regola in _TIPI_NEMICI.items() if re.search(regola, t)}
    if re.search(r"\bveteran|^(?:il\s+)?sergente", t) and trovati <= {"hobgoblin"}:
        return "veterano"
    if trovati == {"sacerdote", "incantatore"}:
        return "misto"          # due classi nella stessa schiera: rombo dell'orda senza segno
    return trovati.pop() if len(trovati) == 1 else ""


def _ruolo_di(testo: str) -> str:
    return next((nome for nome, regola in _RUOLI if regola.search(testo)), "")


def _ruoli(rows: dict, ann: dict) -> dict:
    """{(colonna, riga): ruolo} delle pedine di una schiera con un ruolo. Le
    pedine di una macchia vanno al richiamo più vicino, di fila; il nominato con
    la sigla tiene solo la sua casella."""
    row_min = min(rows)

    def emoji(c, r):
        riga = rows.get(r + row_min, [])
        return riga[c] if 0 <= c < len(riga) else None

    di_chi, coda = {}, []
    for d in ann.get("ruoli", []):      # dichiarato nei dati: vale più del richiamo vicino
        for p in _area_zona(d, row_min):
            if (SYMBOLS.get(emoji(*p)) or {}).get("mode") == "unit":
                di_chi[p] = d["ruolo"]
    for m in ann["marks"]:
        p = (m["coord"][0], m["coord"][1] - row_min)
        if (SYMBOLS.get(emoji(*p)) or {}).get("mode") != "unit" or p in di_chi:
            continue                        # una casella dichiarata non passa il ruolo ai vicini
        nemico = emoji(*p) in _NEMICI_EMOJI
        if m.get("sigla") or m.get("capo"):
            di_chi[p] = ""                  # la sua casella è sua e la macchia non passa di lì
        elif nemico or _ruolo_di(m["text"]) or _SCHIERA_RE.search(m["text"]):
            di_chi[p] = (_ruolo_nemico if nemico else _ruolo_di)(m["text"])
            coda.append((p, emoji(*p)))
    for (c, r), e in coda:      # la coda cresce mentre si scorre: a ondate, il più vicino arriva primo
        for p in ((c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)):
            if p not in di_chi and emoji(*p) == e:
                di_chi[p] = di_chi[(c, r)]
                coda.append((p, e))
    return {p: ruolo for p, ruolo in di_chi.items() if ruolo}


def _cantatrici(rows: dict, ann: dict) -> set:
    """Le pedine delle cantatrici."""
    return {p for p, ruolo in _ruoli(rows, ann).items() if ruolo == "cantatrice"}


_VOCI_NEMICI = {"orco": "Orco (zanne)", "hobgoblin": "Hobgoblin (lancia)",
                "veterano": "Hobgoblin veterano o sergente (due galloni)", "orog": "Orog (ascia doppia)",
                "worg": "Cavalcaworg (testa di lupo)", "lupo": "Lupo col goblin in sella (testa di lupo)", "bugbear": "Bugbear (pugnale)",
                "troll": "Troll (tre artigliate)", "gigante": "Gigante (clava)", "ettin": "Ettin (due teste)",
                "incantatore": "Incantatore arcano (fiamma)", "sacerdote": "Sacerdote (simbolo sacro)",
                "misto": "Arcani e sacerdoti insieme (fiamma e simbolo sacro)",
                "drago": "Drago (testa di drago)"}
_VOCI_RUOLO = {"reale": "Guardia reale (scudo con corona, bordo marcato)",
               "elite": "Élite (elmo, bordo marcato)", "balestriere": "Balestriere (balestra)",
               "ingegnere": "Ingegnere, servente di balista (martello)",
               "veterani": "Veterano nano (due galloni)", **_VOCI_NEMICI}
# sagome nostre, piene e senza dettagli fini (un riquadro di 100, centro in 0;0): si leggono piccole e
# in bianco e nero, ed escono coi booklet senza debiti di licenza
_SAGOME = {
    "balestra": "M-46 6Q-30 -34 0 -34Q30 -34 46 6L34 12Q22 -18 0 -18Q-22 -18 -34 12ZM-40 4L0 14L40 4L42 12L0 26L-42 12ZM-8 -30H8V48H-8ZM-17 -28L0 -50L17 -28Z",
    "martello": "M1 -55L55 -1L33 21L13 1L-28 42L-42 28L-1 -13L-21 -33Z",
    "elmo": "M-36 44V0C-36 -30 -20 -46 0 -46C20 -46 36 -30 36 0V44H9V10H26V-7H-26V10H-9V44Z",
    "scudo": "M-42 -42H42V0Q42 32 0 50Q-42 32 -42 0Z",
    "corona": "M-28 12L-32 -26L-14 -9L0 -32L14 -9L32 -26L28 12Z",
    # l'orda: un profilo per tipo, leggibile dalla sola sagoma
    "orco": "M-44 -38Q-22 -22 -20 4H20Q22 -22 44 -38Q52 36 0 44Q-52 36 -44 -38Z",
    "hobgoblin": "M0 -60L22 -18H8V54H-8V-18H-22Z",
    "veterano": "M-44 -4L0 -40L44 -4V16L0 -20L-44 16ZM-44 30L0 -6L44 30V50L0 14L-44 50Z",
    "orog": "M-7 -52H7V52H-7ZM-7 -34Q-44 -54 -50 -8Q-44 30 -7 12ZM7 -34Q44 -54 50 -8Q44 30 7 12Z",
    # di profilo, fauci aperte: di fronte si confondeva con le zanne dell'orco
    "worg": "M-44 54L-46 -4L-34 -56L-10 -26L10 -22L56 -8V8L2 10L50 32L32 48L8 38L6 54ZM-16 -12V2H0V-12Z",
    "bugbear": "M-9 -54H9V-26H34V-10H13L0 58L-13 -10H-34V-26H-9Z",
    "troll": "M-48 -34L-30 -44L-6 40L-16 44ZM-14 -48L6 -52L20 46L6 46ZM20 -44L40 -36L46 30L34 34Z",
    "gigante": "M16 -52C40 -60 62 -34 46 -14C38 -2 24 -6 16 -2L-30 46Q-40 54 -48 46Q-54 38 -46 30L2 -18C0 -34 4 -46 16 -52Z",
    # due teste cornute sul collo, staccate: coi soli due tondi sembrava una faccia spaventata
    "ettin": "M-52 -54L-38 -40Q-26 -48 -14 -40L-4 -54L-6 -24Q-8 -8 -18 -6L-14 6H14L18 -6Q8 -8 6 -24L4 -54L14 -40Q26 -48 38 -40L52 -54L46 -22Q42 -6 28 -4L48 14V54H-48V14L-28 -4Q-42 -6 -46 -22Z",
    # il simbolo sacro al collo: la catena e il medaglione con la stella forata
    "sacerdote": "M-42 -54L-30 -60L4 -16L-8 -10ZM30 -60L42 -54L8 -10L-4 -16ZM0 -20a38 38 0 1 1 -0.1 0ZM0 -10L-6 12L-28 18L-6 24L0 46L6 24L28 18L6 12Z",
    # i capi nominati: tre teste per il Trifronte, elmo cornuto per il generale, ascia per Krusk
    # un corpo solo, tre colli, tre teste con gli occhi forati (verso contrario)
    "trifronte": "M-46 58V30Q-40 8 -22 6H22Q40 8 46 30V58ZM-26 14L-46 -10L-30 -20L-12 8ZM26 14L12 8L30 -20L46 -10ZM-9 8V-24H9V8Z"
                 "M-17 -52L-11 -44Q0 -52 11 -44L17 -52L18 -34Q14 -18 0 -16Q-14 -18 -18 -34ZM-10 -36a4 4 0 1 0 8 0a4 4 0 1 0 -8 0ZM2 -36a4 4 0 1 0 8 0a4 4 0 1 0 -8 0Z"
                 "M-52 -36L-46 -28Q-38 -32 -30 -28L-24 -36L-24 -18Q-28 -6 -38 -4Q-50 -6 -52 -18ZM-48 -19a3.5 3.5 0 1 0 7 0a3.5 3.5 0 1 0 -7 0ZM-35 -19a3.5 3.5 0 1 0 7 0a3.5 3.5 0 1 0 -7 0Z"
                 "M24 -36L30 -28Q38 -32 46 -28L52 -36L52 -18Q50 -6 38 -4Q28 -6 24 -18ZM28 -19a3.5 3.5 0 1 0 7 0a3.5 3.5 0 1 0 -7 0ZM41 -19a3.5 3.5 0 1 0 7 0a3.5 3.5 0 1 0 -7 0Z",
    "generale": "M-50 -52Q-48 -16 -24 -12V40L-8 54V14H8V54L24 40V-12Q48 -16 50 -52Q38 -32 22 -30Q0 -48 -22 -30Q-38 -32 -50 -52Z",
    "ascia": "M-8 -56H6V56H-8ZM6 -48Q52 -58 52 -16Q52 26 6 14Z",
    "incantatore": "M2 -60C8 -30 40 -18 40 14C40 40 22 52 0 52C-22 52 -40 38 -40 14C-40 -4 -28 -12 -24 -28C-14 -18 -12 -8 -10 -2C4 -20 8 -36 2 -60Z",
    # testa di profilo: corna all'indietro, fauci aperte coi denti, l'occhio forato
    "drago": "M-48 -10L-36 -18L-26 -13L-9 -25L4 -27L41 -47L21 -22L46 -23L24 -6L38 2L23 9L34 49H0L2 26L-9 17L-43 26L-38 15L-14 7L-21 4L-26 12L-30 2L-36 1L-40 10L-45 0L-48 -1ZM-13 -13L-8 -7L1 -11L-4 -16Z",
}


def _sagoma(nome: str, cx: float, cy: float, lato: float, colore: str) -> str:
    return (f'<path class="sagoma {nome}" transform="translate({_n(cx)} {_n(cy)}) scale({lato / 100:.4f})" '
            f'fill="{colore}" d="{_SAGOME[nome]}"/>')


# --- R-346: il segno è grande quanto la creatura della scheda ----------------
# lato in caselle da 1,5 m; chi non è qui è Medio (Bestiario: bugbear, worg, orog, orchi, hobgoblin)
_LATO_RUOLO = {"troll": 2, "ettin": 2, "gigante": 2, "drago": 3}
_TAGLIE_NOME = {2: "Grande", 3: "Enorme"}
def _passo_fine(scala) -> int:
    """Caselle da 1,5 m sul lato di un quadretto: 2 sulle mappe a 3 m."""
    return 2 if (scala or 1.5) == 3 else 1


def _lato_px(lato: int, scala) -> float:
    """Il lato a schermo di un ingombro di `lato` caselle da 1,5 m."""
    return lato * 1.5 / (scala or 1.5) * CELL


def _media(scala) -> tuple:
    """(raggio, dx, dy) di una creatura Media: una casella da 1,5 m, dall'angolo del quadretto."""
    d = (_lato_px(1, scala) - CELL) / 2 if _passo_fine(scala) > 1 else 0
    return CELL / 2 + d, d, d


def _segni_grandi(rows: dict, ann: dict, ruoli: dict) -> dict:
    """{(colonna, riga): (raggio, dx, dy, blocco) oppure None} dei segni più grandi
    di una casella da 1,5 m. L'ingombro parte dall'angolo della casella (a 1,5 m
    verso il quadrante libero). Un drago è Enorme quando è Fauci (la scheda); se
    sta su più caselle è uno solo: la prima lo disegna al centro, le altre no."""
    scala = ann.get("scala") or 1.5
    esito: dict = {}
    fauci = any("fauci" in m["text"].lower() for m in ann["marks"])
    draghi = {p for p, ruolo in ruoli.items() if ruolo == "drago"} if fauci else set()
    row_min = min(rows)

    def unita(c, r):
        riga = rows.get(r + row_min, [])
        return 0 <= c < len(riga) and (SYMBOLS.get(riga[c]) or {}).get("mode") == "unit"

    def scarto(p, raggio):
        d = raggio - CELL / 2
        if d <= 0:
            return d, d
        for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            if not any(unita(p[0] + i, p[1] + j) for i, j in ((sx, 0), (0, sy), (sx, sy))):
                return sx * d, sy * d
        return d, d

    for comp in _componenti(draghi):
        primo = min(comp, key=lambda p: (p[1], p[0]))
        cs, rs = [c for c, _ in comp], [r for _, r in comp]
        raggio = _lato_px(3, scala) / 2
        esito.update({p: None for p in comp})
        if len(comp) > 1:
            esito[primo] = (raggio, ((min(cs) + max(cs)) / 2 - primo[0]) * CELL,
                            ((min(rs) + max(rs)) / 2 - primo[1]) * CELL, True)
        else:
            esito[primo] = (raggio, *scarto(primo, raggio), False)
    for p, ruolo in ruoli.items():
        if ruolo != "drago" and (lato := _LATO_RUOLO.get(ruolo)):
            raggio = _lato_px(lato, scala) / 2
            esito[p] = (raggio, *scarto(p, raggio), False)
    return esito


# --- R-346: le schiere dichiarate in creature, sulla griglia da 1,5 m ---------
def _scelti(posti: list, quanti: int) -> list:
    """`quanti` posti presi a passo costante: il fronte della schiera non cambia."""
    if quanti >= len(posti):
        return posti
    return [posti[int((i + 0.5) * len(posti) / quanti)] for i in range(quanti)]


# schiere di pochi: si disegnano raccolte al centro della loro area, non sparse sul fronte
_RACCOLTE = {"incantatore", "sacerdote", "gigante", "ettin"}


def _blocco_raccolto(d: dict, liberi: set) -> set:
    """Il rettangolo più piccolo di caselle fini che tiene la schiera, largo circa
    il doppio dell'alto e con lo stesso centro dell'area. Vuoto se la schiera non
    è di quelle piccole o se lì qualcuno occupa già il posto."""
    lati = {_LATO_RUOLO.get(r, 1) for _, r in d["parti"]}
    if len(lati) != 1 or any(r not in _RACCOLTE for _, r in d["parti"]):
        return set()
    lato, n = lati.pop(), sum(n for n, _ in d["parti"])
    x0, y0 = min(x for x, _ in liberi), min(y for _, y in liberi)
    larga = max(x for x, _ in liberi) - x0 + 1
    alta = max(y for _, y in liberi) - y0 + 1
    file_ = max(alta // lato, 1)
    colonne = min(larga // lato, max(math.ceil(n / file_), math.ceil(math.sqrt(2 * n))))
    if not colonne:
        return set()
    w, h = colonne * lato, math.ceil(n / colonne) * lato
    bx, by = x0 + (larga - w) // 2, y0 + (alta - h) // 2
    blocco = {(bx + i, by + j) for i in range(w) for j in range(h)}
    return blocco if blocco <= liberi else set()


def _schiera_fine(d: dict, row_min: int, k: int, occupate: set) -> list:
    """[(x, y, lato, ruolo)] in caselle da 1,5 m: prima le Grandi, poi le Medie
    nei posti che restano. «@forze» dice quante creature stanno nell'area."""
    celle = _area_zona(d, row_min) - occupate
    liberi = {(c * k + i, r * k + j) for c, r in celle for i in range(k) for j in range(k)}
    if not liberi:
        return []
    raccolta = _blocco_raccolto(d, liberi)
    liberi = raccolta or liberi
    x0, y0 = min(x for x, _ in liberi), min(y for _, y in liberi)
    in_fila = lambda s: sorted(s, key=lambda p: (p[1], p[0]))
    esito = []
    for n, ruolo in sorted(d["parti"], key=lambda q: -_LATO_RUOLO.get(q[1], 1)):
        lato = _LATO_RUOLO.get(ruolo, 1)
        blocco = lambda x, y: [(x + i, y + j) for i in range(lato) for j in range(lato)]
        posti = [(x, y) for x, y in in_fila(liberi) if (x - x0) % lato == 0 and (y - y0) % lato == 0
                 and all(q in liberi for q in blocco(x, y))]
        for x, y in _scelti(posti, n) if not raccolta else posti[:n]:
            liberi -= set(blocco(x, y))
            esito.append((x, y, lato, ruolo))
    return esito


def _nelle_forze(ann: dict, row_min: int) -> set:
    return set().union(*(_area_zona(d, row_min) for d in ann.get("forze", []))) if ann.get("forze") else set()


def _pezzi_schiere(rows: dict, ann: dict, occupate: set) -> list:
    """[(x, y, lato)] in quadretti: centro e lato di ogni creatura delle schiere,
    nel posto in cui la disegna `_schiere_svg`."""
    k = _passo_fine(ann.get("scala"))
    return [((x + lato / 2) / k, (y + lato / 2) / k, lato / k)
            for d in ann.get("forze", []) for x, y, lato, _ in _schiera_fine(d, min(rows), k, occupate)]


def _schiere_svg(rows: dict, ann: dict, ox: float, oy: float, occupate: set) -> list:
    row_min = min(rows)
    k = _passo_fine(ann.get("scala"))
    passo = CELL / k
    esito = []
    for d in ann.get("forze", []):
        glifi = [rows[r + row_min][c] for c, r in _area_zona(d, row_min)
                 if r + row_min in rows and c < len(rows[r + row_min])]
        glifi = [e for e in glifi if (SYMBOLS.get(e) or {}).get("mode") == "unit"]
        base = max(sorted(set(glifi)), key=glifi.count) if glifi else "🔴"
        for x, y, lato, ruolo in _schiera_fine(d, row_min, k, occupate):
            mezzo = lato * passo / 2
            emoji = "🔴" if ruolo == "-" and base in _NEMICI_EMOJI else base
            esito.append(_disegno_pedina(emoji, ox + x * passo + mezzo, oy + y * passo + mezzo, False, "",
                                         "" if ruolo == "-" else ruolo, mezzo))
    return esito


def _disegno_ruolo(emoji: str, cx: float, cy: float, rr: float, ruolo: str) -> str:
    """Il segnalino di sempre (la forma dice chi è) con dentro il segno del ruolo."""
    # l'orda con un tipo è tutta rombo rosso (la fazione); il capo resta nero
    forma = "🔴" if ruolo in _VOCI_NEMICI and emoji != "⚫" else emoji
    scelta = forma in ("🔵", "🔴", "⚫")
    base = _forma_unita(forma, cx, cy, rr, fill=SYMBOLS[forma]["fill"] if scelta else "#4a5058")
    if ruolo in ("elite", "reale"):
        base = base.replace('stroke="#241c10" stroke-width="1.6"', 'stroke="#0d0906" stroke-width="3.2"')
    lato = rr * (1.35 if forma in ("🔴", "⚫") else 1.55)
    if rr < 10:                      # la casella da 1,5 m di una mappa a 3 m: tratto sottile
        base = base.replace('stroke-width="1.6"', 'stroke-width="0.9"')
    if ruolo == "reale":
        segno = _sagoma("scudo", cx, cy, lato * 1.1, "#fdf6e0") + _sagoma("corona", cx, cy, lato * 0.95, "#1a140a")
    else:
        segno = (_sagoma("incantatore", cx - lato * 0.27, cy, lato * 0.62, "#fdf6e0")
                 + _sagoma("sacerdote", cx + lato * 0.27, cy, lato * 0.62, "#fdf6e0")) if ruolo == "misto" else _sagoma({"elite": "elmo", "balestriere": "balestra", "ingegnere": "martello", "veterani": "veterano", "lupo": "worg"}.get(ruolo, ruolo),
                        cx, cy, lato, "#fdf6e0")
    return f'<g class="ruolo" data-ruolo="{ruolo}" data-pedina="{emoji}">{base}{segno}</g>'


def _voce_ruolo(ruolo: str, lx: float, y: float) -> str:
    raggio = {2: 9.0, 3: 11.0}.get(_LATO_RUOLO.get(ruolo), 7.0) if ruolo in _VOCI_NEMICI else 8.5
    return _disegno_ruolo("🔴" if ruolo in _VOCI_NEMICI else "🔵", lx + 9.5, y - 4.5, raggio, ruolo)


def _disegno_cantatrice(cx: float, cy: float, r: float) -> str:
    """La pedina alleata con la croma: la nota è il segno del bardo nei VTT."""
    k = r / 12
    return (f'<g class="cantatrice" transform="translate({_n(cx)} {_n(cy)}) scale({_n(k)})">'
            f'<circle r="12" fill="#1f5fbf" stroke="#0d1b33" stroke-width="2"/>'
            f'<ellipse cx="-2.6" cy="4.6" rx="4.4" ry="3.3" transform="rotate(-20 -2.6 4.6)" fill="#fdf6e0"/>'
            f'<path d="M1 4V-8.4C3 -4.6 8.4 -5 6.4 1.2C6.6 -2.4 3.6 -2.6 2.2 -4V4Z" fill="#fdf6e0" '
            f'stroke="#fdf6e0" stroke-width="1" stroke-linejoin="round"/></g>')


_VOCE_CANTATRICE = ("cantatrice", "Cantatrice (bardo)")


def _voce_cantatrice(lx: float, y: float) -> str:
    return _disegno_cantatrice(lx + 9.5, y - 4.5, 8)


def _gruppi(rows: dict, ann: dict) -> list[dict]:
    """I blocchi di pedine uguali: ogni macchia contigua si taglia in rettangoli,
    dal più grande, così due schiere che si toccano restano due. Il numero è
    contato sulle pedine; `dichiarati` è quello scritto nel testo del mark."""
    row_min = min(rows)
    uno_solo = {p for p, v in _segni_grandi(rows, ann, _ruoli(rows, ann)).items() if v is None or v[3]}
    in_volo = {(c + i, rn - row_min + j) for c, rn in ann.get("volo", {})       # sono del rombo con le ali
               for i in range(LATO_TAGLIA.get(ann["taglie"].get((c, rn), ""), 1))
               for j in range(LATO_TAGLIA.get(ann["taglie"].get((c, rn), ""), 1))}
    per_emoji: dict[str, set] = {}
    for rn, cs in rows.items():
        for c, e in enumerate(cs):
            if e and (SYMBOLS.get(e) or {}).get("mode") == "unit":
                per_emoji.setdefault(e, set()).add((c, rn - row_min))
    capi: set = set()
    for m in ann["marks"]:
        if m.get("capo"):
            lato = LATO_TAGLIA.get(ann.get("taglie", {}).get(m["coord"], ""), 1)
            capi |= {(c, rn - row_min) for c, rn in _ingombro(m["coord"], lato)}
    for coord, lato in _taglie_sole(rows, ann).items():
        capi |= {(c, rn - row_min) for c, rn in _ingombro(coord, lato)}
    ruoli = _ruoli(rows, ann)
    nominati = {(m["coord"][0], m["coord"][1] - row_min) for m in ann["marks"] if m.get("sigla")}
    # chi ha un ruolo suo fa schiera a sé: toccandone un'altra non ne gonfia il conto
    schiere = {(e, ruolo): {p for p in celle if ruoli.get(p, "") == ruolo or (p in nominati and p not in ruoli)}
               for e, celle in per_emoji.items() for ruolo in sorted({ruoli.get(p, "") for p in celle})}
    esito = []
    for (emoji, ruolo_), celle in schiere.items():
        resto = celle - capi - in_volo - uno_solo - _cantatrici(rows, ann)
        while resto:
            blocco = _rettangolo_massimo(resto)
            if len(blocco) < _GRUPPO_MIN:
                # con «@pedine» un reparto piccolo ha due o tre pedine e il nome resta
                if not ann["pedine"] or len(blocco) < 2:
                    break
                if not any((m["coord"][0], m["coord"][1] - row_min) in blocco for m in ann["marks"]):
                    resto -= blocco
                    continue
            resto -= blocco
            marchi = [m for m in ann["marks"] if not (m.get("sigla") or m.get("capo") or m["coord"] in ann["volo"])
                      and (m["coord"][0], m["coord"][1] - row_min) in blocco]
            testo = marchi[0]["text"] if marchi else ""
            numero = re.search(r"~?(\d+)\s+(?:orchi|nani|guerrieri|uomini|arcieri|hobgoblin|goblin)", testo)
            esito.append({"emoji": emoji, "ruolo": ruolo_, "celle": blocco, "rett": _rettangolo(blocco),
                          "nome": _nome_gruppo(testo), "n": len(blocco),
                          "dichiarati": int(numero.group(1)) if numero else None})
        # chi ha un richiamo suo resta per conto suo
        sciolte = resto - {(m["coord"][0], m["coord"][1] - row_min) for m in ann["marks"]}
        for g in (g for g in esito if (g["emoji"], g["ruolo"]) == (emoji, ruolo_)):
            while vicine := {(c, r) for c, r in sciolte
                             if {(c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)} & g["celle"]}:
                g["celle"] = g["celle"] | vicine
                sciolte -= vicine
            g["rett"], g["n"] = _rettangolo(g["celle"]), len(g["celle"])
    # chi ha la sigla sta nella schiera ma è in più: non occupa uno dei posti dichiarati
    for g in esito:
        g["n"] = len(g["celle"] - nominati)
        # chi tocca la schiera con un richiamo suo, ma con lo stesso nome, è della schiera: si conta
        compagni = {(m["coord"][0], m["coord"][1] - row_min) for m in ann["marks"]
                    if g["nome"] and _nome_gruppo(m["text"]) == g["nome"] and not (m.get("sigla") or m.get("capo"))}
        orlo = set(g["celle"])
        while vicini := {(c, r) for c, r in compagni - orlo if per_emoji.get(g["emoji"], set()) >= {(c, r)}
                         and {(c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)} & orlo}:
            orlo |= vicini
        g["n"] += len(orlo - g["celle"] - set().union(set(), *(a["celle"] for a in esito if a is not g)))
        nomi = {_nome_gruppo(m["text"]) for m in ann["marks"] if not (m.get("sigla") or m.get("capo"))
                and m["coord"] not in ann["volo"] and (m["coord"][0], m["coord"][1] - row_min) in g["celle"]}
        # fra i difensori il nome deve nominare la truppa: un richiamo caduto lì sopra non la battezza
        altrui = g["emoji"] == "🔵" and not (set(re.findall(r"[^\W\d_]+", g["nome"].lower()))
                                            & set(_PAROLE_DEL_SEGNO.get(g["ruolo"], "").split()))
        # l'orda ha sempre il suo nome; un difensore solo se dice più del segno
        ripetuto = g["emoji"] == "🔵" and not _aggiunge(g["nome"], g["ruolo"])
        if g["ruolo"] and (len(nomi) > 1 or altrui or ripetuto):
            g["nome"] = ""          # il segno dice già chi sono, o dentro c'è più di una schiera
    for g in esito:
        g["vicine"] = set().union(set(), *(a["celle"] for a in esito if a is not g))
    return sorted(esito, key=lambda g: (g["rett"][1], g["rett"][0]))


_RITIRO = 7     # px: di quanto il riquadro di una schiera si tira dentro da merli e scalette


def _margini_gruppo(g: dict, torri: list, scalette: set) -> tuple:
    """(sinistra, sopra, destra, sotto): 1 px di norma; in una torre il riquadro
    segue le pedine tirate dentro; `_RITIRO` sul lato che tocca una scaletta."""
    c0, r0, w, h = g["rett"]      # una schiera raccolta può finire a mezzo quadretto
    w, h = math.ceil(c0 + w) - math.floor(c0), math.ceil(r0 + h) - math.floor(r0)
    c0, r0 = math.floor(c0), math.floor(r0)
    lati = ([(c0, r) for r in range(r0, r0 + h)], [(c, r0) for c in range(c0, c0 + w)],
            [(c0 + w - 1, r) for r in range(r0, r0 + h)], [(c, r0 + h - 1) for c in range(c0, c0 + w)])
    capi = (_dentro(c0, r0, torri), _dentro(c0 + w - 1, r0 + h - 1, torri))
    scarti = (capi[0][0], capi[0][1], -capi[1][0], -capi[1][1])
    esito = []
    for celle, scarto, (dc, dr) in zip(lati, scarti, ((-1, 0), (0, -1), (1, 0), (0, 1))):
        margine = round(scarto + 1.2, 1) if scarto else 1
        # in torre le file si stringono: verso un'altra schiera ciascun riquadro
        # cede metà del passo perso, sennò i due si accavallano
        stretta = max((abs(_dentro(c, r, torri)[not dc] - _dentro(c + dc, r + dr, torri)[not dc])
                       for c, r in celle if (c + dc, r + dr) in g.get("vicine", ())), default=0)
        if stretta:
            margine = round(margine + stretta / 2 + 0.6, 1)
        if any((c + dc, r + dr) in scalette and (c + dc, r + dr) not in g["celle"] for c, r in celle):
            margine = max(margine, _RITIRO)
        esito.append(margine)
    return tuple(esito)


def _testo_gruppo(g: dict) -> str:
    """«×N» sono creature. A 3 m una casella non è una creatura: senza «@forze»
    resta il solo nome."""
    if not g.get("conta", True):
        return g["nome"]
    return f'{g["nome"]} ×{g["n"]}' if g["nome"] else f'×{g["n"]}'


def _conta_creature(gruppi: list, rows: dict, ann: dict) -> list:
    row_min = min(rows)
    for g in gruppi:
        dato = next((d for d in ann.get("forze", []) if g["celle"] & _area_zona(d, row_min)), None)
        if dato:                        # il contorno è quello dell'area dove stanno le creature
            g["n"] = sum(n for n, _ in dato["parti"])
            g["nome"] = dato["nome"] or g["nome"]
            g["rett_area"] = g["rett"] = _rettangolo(_area_zona(dato, row_min))
            k = _passo_fine(ann.get("scala"))
            pezzi = _schiera_fine(dato, row_min, k, set())
            if pezzi and all(r in _RACCOLTE for _, r in dato["parti"]):
                x0, y0 = min(p[0] for p in pezzi), min(p[1] for p in pezzi)
                g["rett"] = (x0 / k, y0 / k, (max(p[0] + p[2] for p in pezzi) - x0) / k,
                             (max(p[1] + p[2] for p in pezzi) - y0) / k)
        elif _passo_fine(ann.get("scala")) > 1:
            g["conta"] = False
        if any(g["celle"] & _area_zona(d, row_min) for d in ann.get("senza_conto", [])):
            g["conta"] = False
    return gruppi


def _senza_targhetta(gruppi: list, rows: dict, ann: dict) -> list:
    """Dove c'è un cartiglio di composizione le targhette «×N» dei blocchi tacciono."""
    aree = [_area_zona(d, min(rows)) for d in ann.get("composizioni", [])]
    return [g for g in gruppi if not any(g["celle"] <= a for a in aree)]


_NOMI_TRUPPA = {"veterani": ("veterano", "veterani"), "balestriere": ("balestriere", "balestrieri"),
                "ingegnere": ("servente", "serventi"), "elite": ("élite", "élite"),
                "reale": ("Guardia Reale", "Guardie Reali")}


# Ciò che un cartiglio non copre, oltre a pedine e disegni (ogni simbolo che
# non è un fondo): i fondi costruiti, detti per retino (muri, tele, pedane e
# corpi di fabbrica).
_RETINI_PIENI = ("t_wall", "t_telo", "t_dais")
_CORPO_CARTIGLIO = 17           # a schermo; in stampa CORPO_STAMPA_PT
_PASSO_CARTIGLIO = CELL / 4     # la grana della ricerca di un posto libero


def _box_testi(svg: str) -> list["Box"]:
    """I riquadri delle scritte e dei segnalini numerati già disegnati."""
    esito = []
    for attr, testo in re.findall(r"<text ([^>]*)>([^<]*)</text>", svg):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', attr))
        if "x" not in a or "y" not in a or not testo.strip():
            continue
        x, y, corpo = float(a["x"]), float(a["y"]), float(a.get("font-size", 11))
        largo = _largo(testo, corpo) * 1.08
        x -= {"middle": largo / 2, "end": largo}.get(a.get("text-anchor"), 0)
        box = Box(x, y - corpo * 0.85, x + largo, y + corpo * 0.3)
        giro = re.search(r"rotate\((-?90)[ ,]+([\d.]+)[ ,]+([\d.]+)\)", a.get("transform", ""))
        if giro:
            g, cx, cy = int(giro[1]), float(giro[2]), float(giro[3])
            punti = [((cx - (py - cy), cy + (px - cx)) if g > 0 else (cx + (py - cy), cy - (px - cx)))
                     for px, py in ((box.x0, box.y0), (box.x1, box.y1))]
            box = Box(min(p[0] for p in punti), min(p[1] for p in punti),
                      max(p[0] for p in punti), max(p[1] for p in punti))
        esito.append(box)
    for cx, cy, r in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"', svg):
        cx, cy, r = float(cx), float(cy), float(r)
        if 6 <= r <= CELL:
            esito.append(Box(cx - r, cy - r, cx + r, cy + r))
    return esito


class _Occupato:
    """La griglia a quarti di casella: quanto di un riquadro è già preso."""

    def __init__(self, ox: float, oy: float, largo: float, alto: float, box: list):
        self.ox, self.oy = ox, oy
        self.nx, self.ny = int(largo / _PASSO_CARTIGLIO), int(alto / _PASSO_CARTIGLIO)
        celle = [[0] * self.nx for _ in range(self.ny)]
        for b in box:
            i0, i1, j0, j1 = self._indici(b)
            for j in range(j0, j1):
                celle[j][i0:i1] = [1] * max(0, i1 - i0)
        self.somme = [[0] * (self.nx + 1)]
        for riga in celle:          # somme cumulate, in C: è il passo più ripetuto dei cartigli
            self.somme.append([0, *map(operator.add, self.somme[-1][1:], accumulate(riga))])

    def _indici(self, b) -> tuple[int, int, int, int]:
        p = _PASSO_CARTIGLIO

        def dentro(v, n):
            return min(n, max(0, v))

        i0, j0 = dentro(int((b.x0 - self.ox) / p + 1e-6), self.nx), dentro(int((b.y0 - self.oy) / p + 1e-6), self.ny)
        return (i0, max(i0, dentro(math.ceil((b.x1 - self.ox) / p - 1e-6), self.nx)),
                j0, max(j0, dentro(math.ceil((b.y1 - self.oy) / p - 1e-6), self.ny)))

    def preso(self, b) -> int:
        i0, i1, j0, j1 = self._indici(b)
        if i1 <= i0 or j1 <= j0:
            return 0
        s = self.somme
        return s[j1][i1] - s[j0][i1] - s[j1][i0] + s[j0][i0]


def _filo_cartiglio(box: "Box", pedine: list) -> tuple[float, tuple, tuple]:
    """(lunghezza, dal cartiglio, alla pedina più vicina dell'area)."""
    migliore = None
    for cx, cy in pedine:
        px, py = min(max(cx, box.x0), box.x1), min(max(cy, box.y0), box.y1)
        d = math.hypot(cx - px, cy - py)
        if migliore is None or d < migliore[0]:
            migliore = (d, (px, py), (cx, cy))
    d, p, (cx, cy) = migliore
    taglio = min(1.0, CELL * 0.45 / d) if d else 0.0     # il filo si ferma al bordo del disco
    return d, p, (cx + (p[0] - cx) * taglio, cy + (p[1] - cy) * taglio)


def _attraversa(p: tuple, q: tuple, mappa: "_Occupato") -> int:
    """Quanti punti del filo passano sopra qualcosa di preso, oltre l'arrivo."""
    lungo = math.hypot(q[0] - p[0], q[1] - p[1])
    n = int(lungo / _PASSO_CARTIGLIO)
    esito = 0
    for k in range(1, n):
        t = k / n
        if (1 - t) * lungo < CELL * 0.6:
            break
        x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
        esito += bool(mappa.preso(Box(x - 1, y - 1, x + 1, y + 1)))
    return esito


def _posti_in_gara(mappa: "_Occupato", pedine: list, dato: tuple, misure: tuple,
                   griglia: tuple) -> list[tuple[int, float, "Box"]]:
    """(occupato, punteggio, riquadro) dei posti a quarti di casella fra cui
    scegliere: i 400 liberi col filo più corto, oppure il solo meno occupato se
    libero non ce n'è. Gli scarti dal disco si fanno una volta per colonna e per
    riga, e il filo si misura solo sui posti che possono vincere."""
    (w, h), (largo_g, alto_g), ox, oy = misure, griglia, mappa.ox, mappa.oy
    xs, ys = [], []
    while ox + len(xs) * _PASSO_CARTIGLIO + w <= ox + largo_g:
        xs.append(ox + len(xs) * _PASSO_CARTIGLIO)
    while oy + len(ys) * _PASSO_CARTIGLIO + h <= oy + alto_g:
        ys.append(oy + len(ys) * _PASSO_CARTIGLIO)
    if not xs or not ys:
        return []
    colonne = [mappa._indici(Box(x, oy, x + w, oy + h))[:2] for x in xs]
    righe = [mappa._indici(Box(ox, y, ox + w, y + h))[2:] for y in ys]
    s, presi = mappa.somme, []
    for j0, j1 in righe:            # come _Occupato.preso, a indici già fatti
        su, giu = s[j0], s[j1]
        presi.append([giu[i1] - su[i1] - giu[i0] + su[i0] if i1 > i0 and j1 > j0 else 0
                      for i0, i1 in colonne])
    meno = min(min(riga) for riga in presi)
    dx = [[cx - min(max(cx, x), x + w) for cx, _ in pedine] for x in xs]
    dy = [[cy - min(max(cy, y), y + h) for _, cy in pedine] for y in ys]
    hypot = math.hypot
    punti = [(min(map(hypot, dx[i], dy[j])) + 0.02 * hypot(xs[i] - dato[0], ys[j] - dato[1]), j, i)
             for j, riga in enumerate(presi) for i, v in enumerate(riga) if v == meno]
    punti = heapq.nsmallest(400 if meno == 0 else 1, punti)      # a pari punti vince chi sta più in alto
    return [(meno, punto, Box(xs[i], ys[j], xs[i] + w, ys[j] + h)) for punto, j, i in punti]


def _cartigli(rows: dict, ann: dict, ox: float, oy: float, corpo: float = _CORPO_CARTIGLIO,
              occupati: "list | None" = None, nome: str = "") -> list[tuple["Box", str]]:
    """[(riquadro, svg)] dei cartigli di composizione, col filo fino ai segnalini.

    Il posto è la casella data dal master, se è libera e il filo non taglia
    niente; se no il posto libero più vicino all'area: niente pedine, disegni,
    edifici, tettoie, scale o scritte sotto il riquadro."""
    scritte_ = [d for d in ann.get("composizioni", []) if d["voci"]]
    if not scritte_:
        return []
    row_min, alto = min(rows), max(rows) - min(rows) + 1
    largo_g, alto_g = max(len(r) for r in rows.values()) * CELL, alto * CELL
    vietati = list(occupati or [])
    for rn, riga in rows.items():
        for c, e in enumerate(riga):
            spec = SYMBOLS.get(e) if e else None
            if e and ((spec is None and not e.startswith("☁"))
                      or (spec and (spec["mode"] != "fill" or spec.get("pat") in _RETINI_PIENI))):
                x, y = ox + c * CELL, oy + (rn - row_min) * CELL
                vietati.append(Box(x, y, x + CELL, y + CELL))
    for z in ann["zones"]:      # un oggetto col nome (colonna, altare) resta in vista
        cs = _area_zona(z, row_min)
        if len(cs) <= 30:
            vietati += [Box(ox + c * CELL, oy + r * CELL, ox + (c + 1) * CELL, oy + (r + 1) * CELL)
                        for c, r in cs]
    esito, posati = [], []

    def taglia_un_cartiglio(b) -> bool:
        _, p, q = _filo_cartiglio(b, pedine)
        n = int(math.hypot(q[0] - p[0], q[1] - p[1]) / _PASSO_CARTIGLIO) + 1
        return any(a.x0 < p[0] + (q[0] - p[0]) * k / n < a.x1 and a.y0 < p[1] + (q[1] - p[1]) * k / n < a.y1
                   for a in posati for k in range(n + 1))

    # prima i più alti, che hanno meno posti: i piccoli si sistemano attorno
    for d in sorted(scritte_, key=lambda d_: -len(d_["voci"])):
        righe = [(n, q, v or _NOMI_TRUPPA.get(q, ("nano", "nani"))[n != 1]) for n, q, v in d["voci"]]
        passo, raggio = corpo * 1.3, corpo * 0.52
        rientro = corpo * 0.45
        intero = (max([_largo(d["titolo"], corpo) * 1.08 + 2 * rientro]
                      + [_largo(f"{n} {v}", corpo) * 1.08 + 2 * raggio + 2.6 * rientro for n, _, v in righe]),
                  passo * (1 + len(righe)) + rientro)
        # la forma stretta: solo segni e numeri, per dove l'intera finirebbe lontano
        larghi = [2 * raggio + rientro * 1.6 + _largo(str(n), corpo) * 1.08 for n, _, _ in righe]
        stretto = (sum(larghi) + 2 * rientro, passo + rientro * 0.5)
        area_celle = [(c, r) for c, r in _area_zona(d, row_min) if 0 <= r + row_min and r + row_min in rows
                      and c < len(rows[r + row_min])]
        nominati = {(m["coord"][0], m["coord"][1] - row_min) for m in ann["marks"] if m.get("sigla")}
        unita = [(c, r) for c, r in area_celle if (c, r) not in nominati      # il filo va alla schiera
                 and (SYMBOLS.get(rows[r + row_min][c]) or {}).get("mode") == "unit"]
        pedine = [(ox + (c + 0.5) * CELL, oy + (r + 0.5) * CELL) for c, r in unita or area_celle]
        if not pedine:
            continue
        mappa = _Occupato(ox, oy, largo_g, alto_g, vietati)
        dato = (ox + d["angolo"][0] * CELL, oy + (d["angolo"][1] - row_min) * CELL)

        def posto(w, h):
            def qui(x, y):
                return Box(x, y, x + w, y + h)

            box = qui(*dato)
            if (box.x1 <= ox + largo_g and box.y1 <= oy + alto_g and not mappa.preso(box)
                    and not _attraversa(*_filo_cartiglio(box, pedine)[1:], mappa)):
                return box
            candidati = _posti_in_gara(mappa, pedine, dato, (w, h), (largo_g, alto_g))
            if not candidati:
                return box
            if candidati[0][0]:           # nessun posto libero: il meno occupato
                return candidati[0][2]
            # vince il punteggio più le penali del filo; i posti sono già in ordine di
            # punteggio e le penali non scendono sotto zero: oltre il migliore è inutile guardare
            vince, meglio = None, math.inf
            for _, punto, b in candidati:
                if punto >= meglio:
                    break
                voto = punto + _PASSO_CARTIGLIO * _attraversa(*_filo_cartiglio(b, pedine)[1:], mappa)
                if voto < meglio:
                    voto += 6 * CELL * taglia_un_cartiglio(b)
                    if voto < meglio:
                        vince, meglio = b, voto
            return vince

        (w, h), corto = intero, False
        box = posto(w, h)
        lontano = _filo_cartiglio(box, pedine)[0]
        taglia = taglia_un_cartiglio(box)      # un filo non passa sulle scritte di un altro
        if mappa.preso(box) or taglia or lontano > 6 * CELL:
            altro = posto(*stretto)
            if not mappa.preso(altro) and (mappa.preso(box) or (not taglia_un_cartiglio(altro) and (
                    taglia or _filo_cartiglio(altro, pedine)[0] < lontano - 3 * CELL))):
                box, (w, h), corto = altro, stretto, True
        if mappa.preso(box):
            print(f"avviso: {nome}: il cartiglio «{d['titolo']}» non ha un posto libero", file=sys.stderr)
        lungo, p, q = _filo_cartiglio(box, pedine)
        o = [f'<g class="composizione" data-titolo="{_esc(d["titolo"])}" '
             f'data-box="{_n(box.x0)} {_n(box.y0)} {_n(box.x1)} {_n(box.y1)}"'
             f'{" data-forma=" + chr(34) + "stretta" + chr(34) if corto else ""}>']
        if lungo > CELL * 0.75:
            filo = f'M{_n(p[0])} {_n(p[1])}L{_n(q[0])} {_n(q[1])}'
            o.append(f'<path class="filo" d="{filo}" stroke="{PAPER}" stroke-width="4"/>'
                     f'<path d="{filo}" stroke="#1a140a" stroke-width="1.6"/>')
        o.append(f'<rect x="{_n(box.x0)}" y="{_n(box.y0)}" width="{_n(w)}" height="{_n(h)}" rx="5" '
                 f'fill="{PAPER}" stroke="#1a140a" stroke-width="1.8"/>')

        def segno(ruolo, cx, cy):
            o.append(_forma_unita("🔵", cx, cy, raggio, fill=SYMBOLS["🔵"]["fill"]) if ruolo == "-"
                     else _disegno_ruolo("🔵", cx, cy, raggio, ruolo))

        def scritta(x, y, testo):
            o.append(f'<text x="{_n(x)}" y="{_n(y)}" font-size="{_n(corpo)}" font-weight="bold" '
                     f'fill="#1a140a">{_esc(testo)}</text>')

        if corto:
            x, cy = box.x0 + rientro, box.y0 + h / 2
            for (n, ruolo, _), largo in zip(righe, larghi):
                segno(ruolo, x + raggio, cy)
                scritta(x + 2 * raggio + rientro * 0.4, cy + corpo * 0.35, str(n))
                x += largo
        else:
            scritta(box.x0 + rientro, box.y0 + passo * 0.85, d["titolo"])
            for k, (n, ruolo, voce) in enumerate(righe):
                cy = box.y0 + passo * (1.5 + k) + rientro * 0.3
                cx = box.x0 + rientro + raggio
                segno(ruolo, cx, cy)
                scritta(cx + raggio + rientro * 0.6, cy + corpo * 0.35, f"{n} {voce}")
        o.append("</g><!--/composizione-->")
        esito.append((box, "".join(o)))
        vietati.append(box)
        posati.append(box)
        if lungo > CELL * 0.75:     # il filo è preso: nessun cartiglio dopo ci sta sopra
            passi = int(lungo / _PASSO_CARTIGLIO) + 1
            for k in range(passi + 1):
                x, y = p[0] + (q[0] - p[0]) * k / passi, p[1] + (q[1] - p[1]) * k / passi
                vietati.append(Box(x - 2, y - 2, x + 2, y + 2))
    return esito


def _parti_gruppo(g: dict, ox: int, oy: int, occupate: set, alto: int, corpo: float,
                  margini: tuple = (1, 1, 1, 1)) -> tuple[str, str]:
    """(contorno, targhetta): la targhetta sopra il blocco, se no sotto, se no nel mezzo."""
    c0, r0, w, h = g["rett"]
    x, y, lw, lh = ox + c0 * CELL, oy + r0 * CELL, w * CELL, h * CELL
    testo = _testo_gruppo(g)
    largo, spesso = _largo(testo, corpo) + 10, corpo + 7
    libera = lambda r: 0 <= r < alto and not any((c, r) in occupate
                                                 for c in range(int(c0), math.ceil(c0 + w)))
    if libera(math.floor(r0) - 1):
        ty = y - spesso - 2
    elif libera(math.ceil(r0 + h)):
        ty = y + lh + 2
    else:
        ty = y + lh / 2 - spesso / 2
    tx = max(ox + 2, x + lw / 2 - largo / 2)
    ms, mn, me, mz = margini
    box = (f'x="{_n(x + ms)}" y="{_n(y + mn)}" width="{_n(lw - ms - me)}" height="{_n(lh - mn - mz)}" '
           f'rx="9" fill="none"')
    contorno = (f'<rect {box} stroke="{PAPER}" stroke-width="5"/>'
                f'<rect {box} stroke="#1a140a" stroke-width="2.2"/>')
    if not g["n"] or not testo:         # soli segnalini nominati: non c'è niente da contare
        return contorno, ""
    return (contorno,
            f'<rect x="{_n(tx)}" y="{_n(ty)}" width="{_n(largo)}" height="{_n(spesso)}" rx="4" '
            f'fill="{PAPER}" stroke="#1a140a" stroke-width="1.4"/>'
            f'<text x="{_n(tx + largo / 2)}" y="{_n(ty + spesso / 2 + corpo * 0.36)}" font-size="{_n(corpo)}" '
            f'font-weight="bold" text-anchor="middle" fill="#1a140a">{_esc(testo)}</text>')


def _disegno_gruppo(g: dict, ox: int, oy: int, occupate: set, alto: int, corpo: float,
                    margini: tuple = (1, 1, 1, 1)) -> str:
    contorno, targhetta = _parti_gruppo(g, ox, oy, occupate, alto, corpo, margini)
    return f'<g class="gruppo">{contorno}{targhetta}</g>'


def _simboli_in_vista(rows: dict, sotto_il_capo: dict, capi: dict) -> set:
    """I simboli che la mappa disegna davvero: la legenda nomina solo questi.
    La casella presa dal capo (il suo angolo e le pedine uguali sotto il suo
    ingombro) non conta: al suo posto c'è il disco del capo."""
    return {e for rn, riga in rows.items() for c, e in enumerate(riga)
            if (c, rn) not in capi and sotto_il_capo.get((c, rn)) != e}


def _sigle_insieme(marks: list) -> list:
    """Gli alleati con la sigla stanno di seguito nelle indicazioni, dove sta il
    primo di loro; capi, numeri e luoghi restano nell'ordine dei dati."""
    alleati = [m for m in marks if m["sigla"] and not m["capo"]]
    if not alleati:
        return marks
    primo = next(i for i, m in enumerate(marks) if m is alleati[0])
    altri = [m for m in marks if not any(m is a for a in alleati)]
    return altri[:primo] + alleati + altri[primo:]


def _vestita(grid: dict) -> dict:
    """La griglia da disegnare. «@veste AB29-AD67 ; 🔳 ; 🏰»: nell'area, ciò che
    per le regole è 🔳 (ci si cammina) si disegna come 🏰 (il muro che lo porta).
    La griglia dei dati non si tocca."""
    vesti = []
    for riga in grid.get("annotations", []) or []:
        testa, _, resto = riga.strip().partition(" ")
        parti = [p.strip() for p in resto.split(";")]
        if testa.lower() == "@veste" and len(parti) == 3:
            capi = [coord_to_cell(t) for t in parti[0].split("-")]
            if all(capi):
                vesti.append((capi[0], capi[-1], parti[1], parti[2]))
    if not vesti:
        return grid
    rows = {n: list(celle) for n, celle in grid["rows"].items()}
    for (c0, r0), (c1, r1), dato, disegno in vesti:
        for n in range(min(r0, r1), max(r0, r1) + 1):
            for c in range(min(c0, c1), min(max(c0, c1) + 1, len(rows.get(n, [])))):
                if rows[n][c] == dato:
                    rows[n][c] = disegno
    return {**grid, "rows": rows}


# PG, pregen e il Re: lo stesso segnalino dorato su ogni mappa, riconosciuto dal
# nome con cui il richiamo comincia. «Re Thorek I» è un altro re.
_SIGLE_EROI = {"Borin": "BG", "Dara": "DO", "Nala": "NC", "Harbek": "HR", "Thorek": "RT", "Thorik": "TH",
               "Tordek": "TK", "Artemis": "AR", "Hella": "HE", "Durik": "DU", "Dagmar": "MD",
               "Ragnhild": "RG", "Yrsa": "YR",
               "Dana": "MD"}        # «Dana» è il nome corto di Madre Dagmar
_EROE_RE = re.compile(r"^(?:(?:Madre\s+(?=Dagmar|Dana))?(Borin|Dara|Nala|Harbek|Thorik|Tordek|Artemis|Hella|Durik|Dagmar|Dana|Ragnhild|Yrsa)\b|"
                      r"(?:Re\s+)?(Thorek)\b(?:(?=\s+XIII\b)|(?!\s+[IVXL]+\b)))", re.IGNORECASE)


# i capi dell'orda, dal nome: (sigla, segno)
_CAPI_NOMINATI = {"Gorthak": ("GK", "trifronte", 2), "Grimjaw": ("GJ", "generale", 1),
                  "Krusk": ("KR", "ascia", 2)}
_CAPO_RE = re.compile(r"^(?:(?:il\s+)?generale\s+)?(gorthak|grimjaw|krusk)\b", re.IGNORECASE)


def _nome_capo(testo: str) -> str:
    m = _CAPO_RE.match(testo)
    return m.group(1).capitalize() if m else ""


def _targhe_capi(rows: dict, ann: dict) -> None:
    """Il nome del capo va sopra il rombo quando sotto c'è una pedina e sopra no."""
    def pedina(c, rn):
        riga = rows.get(rn, [])
        return c < len(riga) and (SYMBOLS.get(riga[c]) or {}).get("mode") == "unit"

    for m in ann["marks"]:
        if m.get("generale"):
            c, rn = m["coord"]
            m["targa_sopra"] = pedina(c, rn + 1) and not pedina(c, rn - 1)


def _disegno_generale(x: float, y: float, lato: int, nome: str, corpo_stampa: float = 0,
                      sopra: bool = False, scala=None) -> str:
    """Il capo nominato: rombo nero più grande della casella, orlo rosso e il suo segno."""
    misura = lato * CELL
    cx, cy = x + misura / 2, y + misura / 2
    r = misura / 2 if lato > 1 else CELL * (1.0 if _CAPI_NOMINATI[nome][2] > 1 else 0.75)
    impronta = ""
    if lato == 1 and _passo_fine(scala) > 1:       # a 3 m: l'ingombro vero, dall'angolo della casella
        misura = _lato_px(_CAPI_NOMINATI[nome][2], scala)
        cx, cy, r = x + misura / 2, y + misura / 2, misura / 2
        impronta = (f'<rect class="impronta" x="{_n(x)}" y="{_n(y)}" width="{_n(misura)}" height="{_n(misura)}" '
                    f'fill="#a3161c" fill-opacity="0.28" stroke="#1a140a" stroke-width="0.8"/>')

    def rombo(q, attr):
        return (f'<polygon points="{_n(cx)},{_n(cy - q)} {_n(cx + q)},{_n(cy)} {_n(cx)},{_n(cy + q)} '
                f'{_n(cx - q)},{_n(cy)}" {attr}/>')

    ingombro = ("" if lato == 1 else
                f'<rect x="{_n(x + 1.5)}" y="{_n(y + 1.5)}" width="{_n(misura - 3)}" height="{_n(misura - 3)}" '
                f'fill="#4a0d10" fill-opacity="0.22" stroke="#1a140a" stroke-width="2.4" stroke-dasharray="7 3"/>')
    corpo = max(11.0, corpo_stampa)
    largo, alto = _largo(nome, corpo) + 10, corpo + 5
    ty = cy + r + 1 if lato == 1 else y + misura - alto      # su un 2×2 resta nel suo ingombro
    if sopra and lato == 1:
        ty = cy - r - 1 - alto
    targa = (f'<rect x="{_n(cx - largo / 2)}" y="{_n(ty)}" width="{_n(largo)}" height="{_n(alto)}" rx="3" '
             f'fill="#1a0c0c" stroke="#c8282e" stroke-width="1.4"/><text x="{_n(cx)}" y="{_n(ty + corpo + 0.5)}" '
             f'font-size="{_n(corpo)}" font-weight="bold" text-anchor="middle" fill="#fdf6e0">{_esc(nome)}</text>')
    return (f'<g class="generale" data-nome="{_esc(nome)}" data-lato="{lato}">{impronta}{ingombro}'
            + rombo(r + 2.5, f'fill="{PAPER}"') + rombo(r, 'fill="#1a0c0c" stroke="#c8282e" stroke-width="3.4"')
            + rombo(r - 4, 'fill="none" stroke="#f4ead0" stroke-width="1.2"')
            + _sagoma(_CAPI_NOMINATI[nome][1], cx, cy, r * 1.05, "#fdf6e0") + targa + "</g>")


def _nomi_interi(ann: dict) -> None:
    if ann["nomi_interi"]:
        for m in ann["marks"]:
            if trovato := _EROE_RE.match(m["text"]):
                m["sigla"], m["intero"] = (trovato.group(1) or trovato.group(2)).upper(), True
                if altro := re.match(r"\s+o\s+([A-Z]\w+)", m["text"][trovato.end():]):     # «Borin o Yrsa»
                    m["sigla"] += " o " + altro[1].upper()


def _sigla_eroe(testo: str) -> str:
    m = _EROE_RE.match(testo)
    return _SIGLE_EROI[(m.group(1) or m.group(2)).capitalize()] if m else ""   # anche «THORIK - punta»


def _eroi(grid: dict) -> dict:
    """La griglia da disegnare: la pedina di un eroe è un alleato anche se il
    dato la scrive col glifo del capo nemico. La griglia dei dati non si tocca."""
    rows = None
    for m in parse_annotations(grid.get("annotations", []) or [])["marks"]:
        c, n = m["coord"]
        riga = grid["rows"].get(n, [])
        if _sigla_eroe(m["text"]) and c < len(riga) and riga[c] != "🔵" \
                and (SYMBOLS.get(riga[c]) or {}).get("mode") == "unit":
            rows = rows or {k: list(v) for k, v in grid["rows"].items()}
            rows[n][c] = "🔵"
    return {**grid, "rows": rows} if rows else grid


# Lo stile nuovo (R-346, ADR-0201) si accende mappa per mappa con «@stile simboli». Senza, la
# mappa passa dalla copia congelata e il suo SVG resta byte per byte quello di prima. La variabile
# d'ambiente serve alle prove e ai fogli di confronto: non si usa per rigenerare il repo.
STILE = os.environ.get("RS_STILE_MAPPE", "classico")
_STILE_RE = re.compile(r"^@stile\s+simboli\s*$", re.IGNORECASE)


def stile_nuovo(grid: dict) -> bool:
    return STILE == "simboli" or any(_STILE_RE.match(str(a).strip()) for a in grid.get("annotations", []) or [])


def render_svg(grid: dict, source_name: str, tema: str = "pergamena", parte: str = "mappa",
               stampa: bool = False, registro: "dict | None" = None, colloca: bool = True) -> str:
    """Il disegno di una mappa, coi cartellini delle quote posati per ultimi."""
    svg = _disegna_svg(grid, source_name, tema, parte, stampa, registro, colloca)
    if parte != "mappa" or not isinstance(svg, str):
        return svg
    if stile_nuovo(grid):
        svg = _posa_cartellini(svg, grid, stampa)
    return _posa_cartiglio_quota(svg, grid, stampa)


def _disegna_svg(grid: dict, source_name: str, tema: str = "pergamena", parte: str = "mappa",
               stampa: bool = False, registro: "dict | None" = None, colloca: bool = True) -> str:
    """`stampa`: il modo di stampa (LARGHEZZA_STAMPA_PT), dove `parte` è "mappa"
    (griglia e scritte sopra) o "legenda" (indicazioni e legenda, l'altra pagina)."""
    if not stile_nuovo(grid):
        import render_map_classico  # noqa: PLC0415 (la copia congelata, solo per chi non ha scelto)
        svg = render_map_classico.render_svg(grid, source_name, tema, parte, stampa)
        if tema == "pianta":
            return _posa_cartellini(svg, grid, stampa) if parte == "mappa" else svg
        return _curve_sul_classico(svg, grid)
    if tema not in TEMI:
        raise ValueError(f"tema: uno di {', '.join(TEMI)}")
    if stampa and parte.startswith("legenda"):
        grid = _con_cartigli_stretti(grid, source_name, tema)
    grid = _eroi(_vestita(grid))
    if tema == "pianta":
        # lo stile delle piante delle città (ADR-0102): un modulo suo, stessi simboli
        from render_map_pianta import render_pianta  # noqa: PLC0415 (importa questo modulo)
        return render_pianta(grid, source_name, stampa, parte)
    rows = grid["rows"]
    row_nums = sorted(rows)
    # R-346: le unità nominate portano la sigla dentro il segnalino e in legenda
    unita_celle = {(c_, rn_) for rn_, cs_ in rows.items() for c_, e_ in enumerate(cs_)
                   if e_ and (SYMBOLS.get(e_) or {}).get("mode") == "unit"}
    ann_capi = parse_annotations(grid.get("annotations", []) or [])
    # la sigla in stampa starebbe sotto i 7 pt: il disegno resta, lì parlano i richiami
    sigle = _sigle_mappa(ann_capi, unita_celle)
    sigle_celle = {} if stampa else sigle
    capi = _creature(rows, ann_capi, sigle)
    sotto_il_capo = {cella_: rows[coord[1]][coord[0]] for coord, lato in capi.items()
                     for cella_ in _ingombro(coord, lato) - {coord}}
    sigle_svg: list[str] = []  # le sigle si disegnano sopra percorsi e callout (R-346)
    n_rows = row_nums[-1] - row_nums[0] + 1
    n_cols = max(len(c) for c in rows.values())
    grid_w, grid_h = n_cols * CELL, n_rows * CELL
    width = max(MARGIN * 2 + grid_w, MIN_WIDTH)
    used = sorted({e for cells in rows.values() for e in cells})

    ann = parse_annotations(grid.get("annotations", []) or [])
    ann["cartigli_stretti"] = grid.get("cartigli_stretti", ())
    ann["scala"] = grid.get("scale_m")
    ann["marks"] = _sigle_insieme(ann["marks"])
    # a schermo il testo di ogni area è già scritto sulla mappa: in elenco
    # restano solo in stampa, dove sulla mappa c'è la lettera (R-346)
    cammini = [] if stampa else _camminamenti(rows, row_nums, ann)
    ripetute = _zone_ripetute(rows, row_nums, ann, cammini)
    # il nome breve vale dove la mappa ha i piani sopra le mura: lì le scritte si affollano
    breve = _nome_breve if cammini else str
    zone_elenco = ann["zones"] if stampa else \
        [z for z in ann["zones"]
         if z not in ripetute and (breve(z["text"]) != z["text"] or _solo_simbolo(z))]
    ann_items = len(ann["paths"]) + len(ann["marks"]) + len(zone_elenco) + sum(1 for t in ann["tratti"] if t["text"]) + len(ann["acidi"])
    # a schermo le voci vanno su due colonne, come la legenda, col testo a capo
    due_ind = not stampa and width >= 940 and ann_items > 4
    ind_w = (width - 2 * MARGIN) / (2 if due_ind else 1)
    voci_ind: list[list[str]] = []
    if not stampa:
        testi = _testi_indicazioni({**ann, "zones": []}, unita_celle) + [
            f"{_intervallo(z)} — {_senza_merlatura(z['intero'])}" for z in zone_elenco]
        voci_ind = [_a_capo_px(t, ind_w - 36, 11, "ebgaramond-400.woff2") for t in testi]
    alte = [15 + 13 * (len(r_) - 1) for r_ in voci_ind] or [15] * ann_items
    # la prima voce della seconda colonna: dove la prima ha passato metà dell'altezza
    taglio_ind = next((i + 1 for i in range(len(alte)) if 2 * sum(alte[:i + 1]) >= sum(alte)),
                      len(alte)) if due_ind else len(alte)
    ann_h = (22 + max(sum(alte[:taglio_ind]), sum(alte[taglio_ind:]))) if ann_items else 0
    in_legenda = _simboli_in_vista(rows, sotto_il_capo, capi)

    header_h = 58
    ox = MARGIN
    oy = header_h + 22
    # R-346: rosa dei venti e NORD/SUD hanno il loro margine, fuori dalla griglia
    cr = rosa_venti.corpo(width, grid_h)
    alta, bassa, _ = rosa_venti.bande(ann["north"], cr)
    sb_y = oy + grid_h + 24 + bassa
    ann_y = sb_y + 30
    ly = sb_y + 32 + (ann_h + 12 if ann_items else 0)
    two_cols = width >= 940 and len(in_legenda) > 10
    legend_rows = math.ceil(len(in_legenda) / 2) if two_cols else len(in_legenda)
    voci_cammino, sostituiti = _voci_simboli(rows, row_nums, ann, stampa)
    if ann["acidi"] or any(_di_acido(k) for k in _coni(rows, row_nums, n_cols, ann)):
        voci_cammino = [*voci_cammino, _VOCE_ACIDO]
    in_legenda = in_legenda - sostituiti
    coperte = {p for z in ann["fosse"] + ann["tronchi"] + ann["legati"] for p in _area_zona(z, row_nums[0])}
    nostre = {(c, rn - row_nums[0]) for c, rn in sigle} if ann["fazioni"] else set()
    for e in sorted(in_legenda):
        dove = {(c, r) for r, rn in enumerate(row_nums) for c, x in enumerate(rows[rn]) if x == e}
        if coperte and dove <= coperte:
            in_legenda = in_legenda - {e}
        elif nostre and e in ("🔵", "⚫") and dove <= nostre:
            in_legenda = in_legenda - {e}
    extra = [(k, t) for k, lista, t in (("fossa", "fosse", "Fossa a metà, coi pali"), ("tronco", "tronchi", "Pino abbattuto: terreno difficile"),
                                        ("legati", "legati", "Massi legati con le corde: la frana")) if ann[lista]]
    if ann["fazioni"] and nostre:
        extra.append(("nostri", "Oro: i nostri"))
        if any(rows[rn][c] == "⚫" for c, rn in sigle):
            extra.append(("capo-nemico", "Nero e rosso: il nemico che ha un nome (SE, il sergente)"))
    voci_cammino = [*voci_cammino, *extra]
    in_legenda -= {e for e in in_legenda if ann["nomi"].get(e.replace("\ufe0f", "")) == "-"}     # «@nome 🔵 ; -»: senza voce
    two_cols = width >= 940 and len(in_legenda) > 10
    legend_rows = math.ceil(len(in_legenda) / 2) if two_cols else len(in_legenda)
    legend_h = 18 + LEGEND_ROW_H * (legend_rows + len(voci_cammino))
    height = ly + legend_h + 26

    sola_legenda = stampa and parte == "legenda"
    # u: px dell'SVG per punto stampato. k_leg: la scala del gruppo della legenda,
    # disegnata con le misure di sempre, perché il suo corpo più piccolo (9,5 px,
    # i numeri dei segnalini) esca a CORPO_STAMPA_PT.
    u = width / LARGHEZZA_STAMPA_PT
    k_leg = CORPO_STAMPA_PT * u / 9.5
    leg_ox, leg_destra = ox, width - MARGIN
    righe_ind: dict[int, list[str]] = {}
    local_legend = grid.get("local_legend") or {}
    ordine_leg = sorted(in_legenda, key=_legend_key)
    n_corti = len(ordine_leg)
    if stampa and not sola_legenda:
        header_h = round(23 * u)
        # oltre la Z le colonne hanno due lettere, e a 7 pt due vicine si
        # toccano: le dispari salgono di una riga
        oy = round(header_h + (16.5 if n_cols > 26 else 8.5) * u)
        cr = rosa_venti.corpo(width, grid_h, CORPO_STAMPA_PT * u)
        alta, bassa, _ = rosa_venti.bande(ann["north"], cr)
        sb_y = round(oy + grid_h + 9 * u) + bassa
        height = round(sb_y + 8 * u)
    elif sola_legenda:
        # coordinate virtuali: tutto il gruppo è scalato di k_leg
        larga_v = width / k_leg
        leg_ox, leg_destra = 14, larga_v - 14
        # le voci che non entrano in mezza riga vanno in fondo, a tutta riga
        mezza = (leg_destra - leg_ox) / 2 - 27
        corti = [e for e in ordine_leg if len(_etichetta(e, local_legend, ann["nomi"])) * 5.5 <= mezza]
        ordine_leg = corti + [e for e in ordine_leg if e not in corti]
        n_corti = len(corti)
        two_cols = n_corti > 1
        legend_rows = math.ceil(n_corti / 2) if two_cols else n_corti
        alto_v = 0
        for i, t in enumerate(_testi_indicazioni(ann)):
            righe_ind[i] = _a_capo(t, (leg_destra - leg_ox - 24) / 5.5)
            alto_v += 15 + 13 * (len(righe_ind[i]) - 1)
        ann_y = 30
        ly = (ann_y + 17 + alto_v + 14) if ann_items else 30
        righe_v = legend_rows + len(in_legenda) - n_corti + len(voci_cammino)
        height = round((ly + 18 + LEGEND_ROW_H * righe_v + 4) * k_leg)

    base = _resolve_bases(rows, n_cols)
    # l'angolo vuoto di una rampa piegata è il terreno da cui parte, non il piano accanto
    for rampa in (() if stampa else _scale(rows, row_nums, ann)[0]):
        if rampa.get("piega"):
            _, r0, _, h = _rettangolo(rampa["celle"])
            fuori = r0 - 1 if rampa["sale"] == "S" else r0 + h
            if 0 <= fuori < len(row_nums):
                for c, r in rampa["celle"]:
                    base[row_nums[r]][c] = base[row_nums[fuori]][c]
    if not stampa:
        _fondo_rampe(base, [r_ for r_ in _scale(rows, row_nums, ann)[0] if not r_.get("piega")], row_nums)
    used_pats = sorted({p for r in base.values() for p in r if p})
    unit_colors = sorted({SYMBOLS[e]["fill"] for e in used
                          if e in SYMBOLS and SYMBOLS[e]["mode"] == "unit"})
    prop_set: set[str] = set()
    for e in used:
        spec = SYMBOLS.get(e)
        if spec and spec.get("prop"):
            prop_set.update(VARIANTS.get(spec["prop"], [spec["prop"]]))
    used_props = sorted(prop_set)

    # organic terrain regions (computed early: defs need the heavy outline)
    pat_cells: dict[str, set[tuple[int, int]]] = {}
    for r, rn in enumerate(row_nums):
        for c in range(n_cols):
            p = base[rn][c]
            if p is not None:
                pat_cells.setdefault(p, set()).add((r, c))
    order = [p for p in Z_ORDER if p in pat_cells] + \
            sorted(p for p in pat_cells if p not in Z_ORDER)
    paths = {p: _region_path(pat_cells[p], ox, oy) for p in order}
    heavy_present = [p for p in order if p in HEAVY_PATS]
    heavy_union = set()
    for p in heavy_present:
        heavy_union |= pat_cells[p]
    heavy_union_d = _region_path(heavy_union, ox, oy) if heavy_union else ""

    da_scansare: list = []
    out: list[str] = []
    out.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="{FONT}" data-griglia="{ox} {oy} {grid_w} {grid_h}">'
    )

    # --- defs: filters, vignette, terrain patterns, props, token gradients --
    defs: list[str] = ["<defs>", _stile_font()]
    defs.append(
        '<filter id="grain" x="0" y="0" width="100%" height="100%">'
        '<feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" '
        'seed="11" stitchTiles="stitch"/>'
        '<feColorMatrix type="matrix" values="0 0 0 0 0.36 0 0 0 0 0.28 '
        '0 0 0 0 0.16 0 0 0 0.18 0"/>'
        '<feComposite operator="over" in2="SourceGraphic"/></filter>'
    )
    defs.append(
        '<filter id="rough" x="-5%" y="-5%" width="110%" height="110%">'
        '<feTurbulence type="fractalNoise" baseFrequency="0.045" numOctaves="2" '
        'seed="7" result="n"/>'
        '<feDisplacementMap in="SourceGraphic" in2="n" scale="2.6"/></filter>'
    )
    defs.append(
        '<filter id="softblur" x="-20%" y="-20%" width="140%" height="140%">'
        '<feGaussianBlur stdDeviation="1.6"/></filter>'
    )
    defs.append(
        '<filter id="aoblur" x="-30%" y="-30%" width="160%" height="160%">'
        '<feGaussianBlur stdDeviation="3.2"/></filter>'
    )
    defs.append(
        '<filter id="mottle" x="0" y="0" width="100%" height="100%">'
        '<feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="3" '
        'seed="4" stitchTiles="stitch"/>'
        '<feColorMatrix type="matrix" values="0 0 0 0 0.24 0 0 0 0 0.18 '
        '0 0 0 0 0.10 0 0 0 0.5 0"/></filter>'
    )
    defs.append(
        '<radialGradient id="vign" cx="0.5" cy="0.45" r="0.75">'
        '<stop offset="0.62" stop-color="#3b2e1e" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#3b2e1e" stop-opacity="0.16"/>'
        '</radialGradient>'
    )
    defs.append(
        f'<clipPath id="clipgrid"><rect x="{ox}" y="{oy}" width="{grid_w}" '
        f'height="{grid_h}"/></clipPath>'
    )
    if heavy_union_d:
        defs.append(
            f'<clipPath id="clipheavy"><path d="{heavy_union_d}" '
            f'clip-rule="evenodd"/></clipPath>'
        )
    tex = _texture_cc0() if tema == "texture" else None
    ambiente = _ambiente(grid.get("annotations", []))
    per_pat = {}
    for e, spec in SYMBOLS.items():
        if spec.get("pat"):
            per_pat.setdefault(spec["pat"], e)
    texture_usate = set()
    for p in used_pats:
        tp = _pattern_texture(p, per_pat[p], ambiente, tex) if p in per_pat else None
        if tp:
            defs.append(tp[0])
            texture_usate.add(tp[1])
        else:
            defs.append(PATTERNS[p])
    ogg = _oggetti_cc0() if tema == "texture" else None
    defs.append(_PENDIO)

    def _cella(c_: int, r_: int):
        if not (0 <= r_ < len(row_nums)) or c_ < 0:
            return None
        riga_ = rows[row_nums[r_]]
        return riga_[c_] if c_ < len(riga_) else None
    oggetti_usati = sorted({k for r_, rn_ in enumerate(row_nums)
                            for c_, e_ in enumerate(rows[rn_])
                            if (k := _tessera_oggetto(ogg, e_, r_, c_, _cella))}
                           | {ogg[0][e_][0] for e_ in used if ogg and e_ in ogg[0]})
    # i glifi che nessuna cella disegna più, perché la tessera li sostituisce tutti
    glifi_serviti = {v for e_ in used if (sp := SYMBOLS.get(e_)) and sp.get("prop")
                     and not (ogg and e_ in ogg[0])
                     for v in VARIANTS.get(sp["prop"], [sp["prop"]])}
    glifi_serviti |= {SOPRA_LA_TESSERA[e_] for e_ in used
                      if ogg and e_ in ogg[0] and e_ in SOPRA_LA_TESSERA}
    used_props = sorted(set(used_props) | glifi_serviti)
    for p in used_props:
        if p in glifi_serviti:
            defs.append(PROPS[p])
    for k in oggetti_usati:
        defs.append(f'<symbol id="oc_{k}" viewBox="0 0 96 96"><image '
                    f'href="data:image/webp;base64,{ogg[1][k]}" width="96" height="96"/></symbol>')
    noto = {e: _simbolo_noto(e) for e in used if e and e not in SYMBOLS}
    noto = {e: v for e, v in noto.items() if v}
    for e in sorted(noto):
        defs.append(noto[e][1])
    for color in unit_colors:
        defs.append(_unit_gradient(color))
    defs.append("</defs>")
    out.extend(defs)
    if texture_usate:
        # CC0 non chiede il credito; lo si scrive lo stesso, e senza toccare il foglio
        out.append(f'<desc>Texture CC0 1.0 da Poly Haven (polyhaven.com): '
                   f'{", ".join(sorted(texture_usate))}</desc>')
    if oggetti_usati:
        out.append(f'<desc>Oggetti di scena da modelli 3D CC0 1.0 (Poly Haven, Quaternius), '
                   f'resi dall\'alto: {", ".join(oggetti_usati)}</desc>')

    # --- parchment sheet, vignette, double frame ----------------------------
    out.append(f'<rect width="{width}" height="{height}" fill="{PAPER}" filter="url(#grain)"/>')
    out.append(f'<rect width="{width}" height="{height}" fill="url(#vign)"/>')
    out.append(
        f'<rect x="5" y="5" width="{width - 10}" height="{height - 10}" fill="none" '
        f'stroke="{INK}" stroke-width="0.8" opacity="0.8"/>'
    )
    out.append(
        f'<rect x="9" y="9" width="{width - 18}" height="{height - 18}" fill="none" '
        f'stroke="{INK}" stroke-width="2" opacity="0.85"/>'
    )

    if not sola_legenda:
        # --- header --------------------------------------------------------------
        out.append(f'<g class="testata" transform="translate(0,{-alta})">')   # sopra la banda della rosa
        title = _esc(grid["title"])
        if stampa:
            # il titolo non scende sotto il corpo minimo: se non ci sta, si comprime
            corpo = 9 * u
            comprimi = _corpo_titolo(grid["title"], width - 2 * MARGIN - 24, corpo)[0] < corpo
        else:
            corpo, comprimi = _corpo_titolo(grid["title"], width - 2 * MARGIN)
        stretto = (f' textLength="{_n(width - 2 * MARGIN - (24 if stampa else 0))}" lengthAdjust="spacingAndGlyphs"'
                   if comprimi else "")
        out.append(
            f'<text x="{MARGIN}" y="{_n(12 * u) if stampa else 34}" font-size="{_n(corpo)}" '
            f'font-weight="bold" fill="{INK}" letter-spacing="0.5"{stretto}>{title}</text>'
        )
        scale_m = grid.get("scale_m") or 1.5
        ann_fs = any(str(a).startswith("@fuori-scala") for a in grid.get("annotations", []) or [])
        scale_txt = f"{scale_m:g}".replace(".", ",")
        out.append(
            f'<text x="{MARGIN}" y="{_n(21 * u) if stampa else 51}" '
            f'font-size="{_n(CORPO_STAMPA_PT * u) if stampa else 13}" font-weight="bold" fill="{INK}">'
            + ("SCHEMA FUORI SCALA: le distanze non si contano in quadretti" if ann_fs else
               f'1 quadretto = 3 m = 4 caselle da 1,5 m · {n_cols}×{n_rows} quadretti'
               if _passo_fine(scale_m) > 1 else
               f'{n_cols}×{n_rows} quadretti · scala {scale_txt} m/quadretto') + '</text>'
        )
        out.append("</g>")

        # --- map plate -----------------------------------------------------------
        out.append(
            f'<rect x="{ox - 5}" y="{oy - 5}" width="{grid_w + 10}" height="{grid_h + 10}" '
            f'fill="{PLATE}" stroke="{INK}" stroke-width="1.6"/>'
        )

        # --- organic terrain regions ----------------------------------------------
        out.append(f'<g clip-path="url(#clipgrid)">')
        # light terrains (slight self-stroke overlap hides seams between regions)
        for p in order:
            if p in HEAVY_PATS:
                continue
            out.append(
                f'<path d="{paths[p]}" fill="url(#{p})" fill-rule="evenodd" '
                f'stroke="url(#{p})" stroke-width="2.4" stroke-linejoin="round"/>'
            )
        if heavy_union_d:
            # ambient occlusion: floor darkens beside walls (inner half is
            # covered by the wall fill drawn right after)
            out.append(
                f'<path d="{heavy_union_d}" fill="none" stroke="#241c10" '
                f'stroke-width="9" opacity="0.22" filter="url(#aoblur)"/>'
            )
            # cast shadow, then the solids themselves
            out.append(
                f'<path d="{heavy_union_d}" fill="#241c10" fill-rule="evenodd" '
                f'opacity="0.28" filter="url(#softblur)" transform="translate(2.6,3.4)"/>'
            )
            for p in heavy_present:
                out.append(
                    f'<path d="{paths[p]}" fill="url(#{p})" fill-rule="evenodd" '
                    f'stroke="url(#{p})" stroke-width="2.4" stroke-linejoin="round"/>'
                )
        # low-frequency tonal mottling breaks texture repetition
        out.append(
            f'<rect x="{ox}" y="{oy}" width="{grid_w}" height="{grid_h}" '
            f'filter="url(#mottle)" opacity="0.35"/>'
        )
        # inked hand-drawn boundaries
        for p in order:
            if p in HEAVY_PATS:
                continue
            out.append(
                f'<path d="{paths[p]}" fill="none" stroke="{INK_SOFT}" stroke-width="0.9" '
                f'opacity="0.5" stroke-linejoin="round" filter="url(#rough)"/>'
            )
        for p in heavy_present:
            out.append(
                f'<path d="{paths[p]}" fill="none" stroke="#241c10" stroke-width="1.8" '
                f'opacity="0.9" stroke-linejoin="round" filter="url(#rough)"/>'
            )
        out.append("</g>")

        # --- grid lines (thin every square, thick every 5) ------------------------
        grid_d = "".join(
            f"M{ox + c * CELL} {oy}v{grid_h}" for c in range(n_cols + 1) if c % 5
        ) + "".join(
            f"M{ox} {oy + r * CELL}h{grid_w}" for r in range(n_rows + 1) if r % 5
        )
        grid5_d = "".join(
            f"M{ox + c * CELL} {oy}v{grid_h}" for c in range(0, n_cols + 1, 5)
        ) + "".join(
            f"M{ox} {oy + r * CELL}h{grid_w}" for r in range(0, n_rows + 1, 5)
        )
        out.append(f'<path d="{grid_d}" stroke="#2e2313" stroke-width="0.6" opacity="0.3" fill="none"/>')
        if _passo_fine(grid.get("scale_m")) > 1:        # la mezzeria di ogni quadretto: 1,5 m
            fine_d = ("".join(f"M{ox + (c + 0.5) * CELL} {oy}v{grid_h}" for c in range(n_cols))
                      + "".join(f"M{ox} {oy + (r + 0.5) * CELL}h{grid_w}" for r in range(n_rows)))
            out.append(f'<path class="griglia-fine" d="{fine_d}" stroke="#2e2313" stroke-width="0.4" '
                       f'opacity="0.22" stroke-dasharray="2 2" fill="none"/>')
        out.append(f'<path d="{grid5_d}" stroke="#2e2313" stroke-width="1.4" opacity="0.48" fill="none"/>')
        if ann.get("curve"):
            out.append(_curve_di_livello(ann["curve"], ox, oy, row_nums[0]))
        if heavy_union_d:
            # light grid pass over dark solids, so squares stay countable there
            out.append(
                f'<g clip-path="url(#clipheavy)">'
                f'<path d="{grid_d}" stroke="{PAPER}" stroke-width="0.6" opacity="0.16" fill="none"/>'
                f'<path d="{grid5_d}" stroke="{PAPER}" stroke-width="1.4" opacity="0.26" fill="none"/>'
                f'</g>'
            )

        out.extend(_tende_e_dirupi(ann, row_nums, ox, oy))
        # --- illustrated props and unit tokens --------------------------------------
        # doors, grates and bars take their axis from the neighbours (ADR-0083):
        # the glyphs are drawn for an east-west wall and turn 90° in a north-south one
        def _at(cx_: int, ry_: int):
            if not (0 <= ry_ < len(row_nums)) or cx_ < 0:
                return None
            cells_ = rows[row_nums[ry_]]
            return cells_[cx_] if cx_ < len(cells_) else None
        versi = chiusure.versi_dichiarati(grid.get("annotations", []) or [])
        alone = _alone() if tema == "texture" and tex else 0.0
        tessere = frozenset(ogg[0]) if ogg else frozenset()
        corpi_svg, assorbite, _, torri = _corpi_continui(rows, row_nums, n_cols, ann, ox, oy, tessere)
        if stampa:
            corpi_svg = _senza_quote_piccole(corpi_svg, CORPO_STAMPA_PT * u)
        varchi = [s_ for s_ in corpi_svg if s_.startswith('<g class="varco">')]
        out.extend(s_ for s_ in corpi_svg if not s_.startswith('<g class="varco">'))
        out.extend(_approdi(rows, row_nums, ann, _camminamenti(rows, row_nums, ann), ox, oy))
        tonde_svg, tonde_prese = _torri_tonde_svg(rows, row_nums, ann, torri, ox, oy)
        out.extend(tonde_svg)
        assorbite |= tonde_prese
        for z in ann["fosse"] + ann["tronchi"]:      # le disegna _trappola, intere
            assorbite |= set(_area_zona(z, row_nums[0]))
        ponti = _ponti(rows, row_nums, ann)
        posto_contorni = len(out)       # i contorni delle schiere stanno sotto le pedine
        cantatrici = _cantatrici(rows, ann)
        ruoli = _ruoli(rows, ann)
        grandi = _segni_grandi(rows, ann, ruoli)
        _targhe_capi(rows, ann)
        nelle_forze = _nelle_forze(ann, row_nums[0])
        nominate = {(c, rn - row_nums[0]) for c, rn in sigle}
        nominate |= {q for coord, lato in capi.items() for q in _ingombro((coord[0], coord[1] - row_nums[0]), lato)}
        out.extend(_schiere_svg(rows, ann, ox, oy, nominate))
        macchine_grandi = _macchine_grandi(rows, row_nums, ann)
        coperte_macchine = {(c + i, r + j) for c, r in macchine_grandi for i, j in ((1, 0), (0, 1), (1, 1))}
        celle_torretta = set().union(set(), *(_area_zona(z, row_nums[0]) for z in ann["torrette"]))
        in_torretta: list = []
        for r, rn in enumerate(row_nums):
            cells = rows[rn]
            for c in range(n_cols):
                emoji = cells[c] if c < len(cells) else None
                if emoji is None or (c, r) in assorbite or sotto_il_capo.get((c, rn)) == emoji:
                    continue
                spec = SYMBOLS.get(emoji)
                x, y = ox + c * CELL, oy + r * CELL
                cx, cy = x + CELL / 2, y + CELL / 2
                if (c, r) in coperte_macchine:
                    continue
                if (c, r) in macchine_grandi:
                    out.append(_disegno_bersaglio(macchine_grandi[(c, r)], rows, row_nums, (c, r), cx, cy,
                                                  ann.get("scala"), 2))
                    continue
                if emoji in _CON_SEGNO:
                    dx, dy = _rientro(c, r, torri)
                    x, y, cx, cy = x + dx, y + dy, cx + dx, cy + dy
                    if nome_b := _bersagli(rows, row_nums, ann).get((c, r)):
                        if not any(p["coord"] == (c, row_nums[r]) for p in ann["punta"]):     # la disegna _trappola
                            out.append(_disegno_bersaglio(nome_b, rows, row_nums, (c, r), cx, cy, ann.get("scala")))
                        continue
                elif spec and spec["mode"] == "unit" and (c, rn) not in capi:
                    dx, dy = _dentro(c, r, torri)
                    x, y, cx, cy = x + dx, y + dy, cx + dx, cy + dy
                if alone and not (spec and spec["mode"] == "fill"):
                    out.append(f'<circle cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(CELL * 0.46)}" '
                               f'fill="{PAPER}" opacity="{alone}" filter="url(#softblur)"/>')
                if (c, rn) in capi:
                    # la taglia è quella vera anche sul ponte
                    sigle_svg.append(_disegno_creatura(
                        emoji, (c, rn), ann, x, y, capi[(c, rn)], sigle_celle.get((c, rn), ""),
                        CORPO_STAMPA_PT * u if stampa else 0, _tipo_capo(rows, ann, (c, rn))))
                elif (c, r) in cantatrici:
                    out.append(_disegno_cantatrice(cx, cy, CELL * 0.43))
                elif spec and spec["mode"] == "unit" and (c, r) in nelle_forze and (c, rn) not in sigle:
                    pass                    # la disegna la schiera, una creatura alla volta
                elif spec and spec["mode"] == "unit":
                    nominato = (c, rn) in sigle
                    grande = grandi.get((c, r)) if (c, r) in grandi else _media(ann.get("scala"))
                    if grande is not None:      # None: casella già dentro un segno solo
                        dove = in_torretta if (c, r) in celle_torretta else sigle_svg if nominato else out
                        dove.append(
                            _disegno_pedina(emoji, cx + grande[1], cy + grande[2], nominato,
                                            sigle_celle.get((c, rn), ""), ruoli.get((c, r), ""), grande[0], ann["fazioni"]))
                elif spec and spec.get("prop") and (tess := _tessera_oggetto(ogg, emoji, r, c, _cella)):
                    # la tessera porta la sua ombra: niente ellisse disegnata
                    out.append(f'<use href="#oc_{tess}" x="{x}" y="{y}" '
                               f'width="{CELL}" height="{CELL}"/>')
                    if emoji in SOPRA_LA_TESSERA:
                        m = CELL * 0.22
                        out.append(f'<use href="#{SOPRA_LA_TESSERA[emoji]}" x="{_n(x + m)}" '
                                   f'y="{_n(y + m - 2)}" width="{_n(CELL - 2 * m)}" '
                                   f'height="{_n(CELL - 2 * m)}"/>')
                elif spec and spec.get("prop"):
                    variants = VARIANTS.get(spec["prop"], [spec["prop"]])
                    prop = variants[(r * 7 + c * 13) % len(variants)]
                    ns = chiusure.e_chiusura(emoji) and chiusure.asse_da_disegnare(
                        _at, c, r, col_label(c), rn, versi) == chiusure.NS
                    rx_, ry_ = (4.5, 9) if ns else (9, 4.5)
                    out.append(
                        f'<ellipse cx="{cx + 1}" cy="{cy + 3}" rx="{rx_}" ry="{ry_}" '
                        f'fill="#241c10" opacity="0.2"/>'
                    )
                    ruota = f' transform="rotate(90 {_n(cx)} {_n(cy)})"' if ns else ""
                    # la torre ingrandita non copre il piede o la punta di una scala accanto
                    vicini_ = {_at(c + dc, r + dr) for dc in (-1, 0, 1) for dr in (-1, 0, 1) if dc or dr}
                    stretta = prop == "pr_bell" and "🗼" in vicini_
                    lato = CELL * (1 if stretta else SCALA_GLIFO.get(prop, 1))
                    sposta = (lato - CELL) / 2
                    # sul bordo della mappa non si ingrandisce: sporgerebbe o coprirebbe il vicino
                    if min(x - ox, y - oy, ox + grid_w - x - CELL, oy + grid_h - y - CELL) < sposta:
                        lato, sposta = CELL, 0
                    out.append(
                        f'<use href="#{prop}" x="{_n(x - sposta)}" y="{_n(y - sposta)}" '
                        f'width="{_n(lato)}" height="{_n(lato)}"{ruota}/>'
                    )
                elif spec is None or spec["mode"] == "icon":
                    out.append(
                        f'<ellipse cx="{cx}" cy="{cy + 6}" rx="7.5" ry="2.8" '
                        f'fill="#241c10" opacity="0.14"/>'
                    )
                    if emoji in noto:
                        out.append(f'<use href="#{noto[emoji][0]}" x="{x + 5}" y="{y + 5}" '
                                   f'width="{CELL - 10}" height="{CELL - 10}"/>')
                    else:
                        out.append(
                            f'<text x="{cx}" y="{cy + 6}" font-size="17" '
                            f'text-anchor="middle">{emoji}</text>'
                        )

        # --- coordinates ------------------------------------------------------------
        c_coord = _n(CORPO_STAMPA_PT * u) if stampa else "10"
        for c in range(0 if ann["fuori_scala"] else n_cols):
            out.append(
                f'<text x="{ox + c * CELL + CELL / 2}" '
                f'y="{_n(oy - (10.5 if n_cols > 26 and c % 2 else 2.5) * u) if stampa else oy - 8}" '
                f'font-size="{c_coord}" text-anchor="middle" fill="{INK_SOFT}">{col_label(c)}</text>'
            )
        filled = grid.get("filled", set())
        for r, rn in enumerate([] if ann["fuori_scala"] else row_nums):
            color = "#b1a184" if rn in filled else INK_SOFT
            y_r = oy + r * CELL + CELL / 2
            out.append(
                f'<text x="{ox - (4 if stampa else 9)}" '
                f'y="{_n(y_r + 0.36 * CORPO_STAMPA_PT * u) if stampa else oy + r * CELL + CELL / 2 + 3}" '
                f'font-size="{c_coord}" text-anchor="end" fill="{color}">{rn:02d}</text>'
            )

        # --- annotation overlay: zones, movement routes, numbered callouts ----------
        row_min = row_nums[0]
        scritte: list = []      # R-346: a schermo si posano tutte insieme, alla fine
        tratti: list = []       # percorsi: le scritte li scansano se possono

        def _rett(c0, r0, w, h) -> Box:
            return Box(ox + c0 * CELL, oy + r0 * CELL, ox + (c0 + w) * CELL, oy + (r0 + h) * CELL)

        def _cc(cell):  # (col, printed_row) -> pixel center
            cx0, rn = cell
            dx, dy = _dentro(cx0, rn - row_min, torri) if cell in unita_celle else (0, 0)
            return ox + cx0 * CELL + CELL / 2 + dx, oy + (rn - row_min) * CELL + CELL / 2 + dy

        def _riq_gruppo(g) -> Box:
            c0, r0, w, h = g["rett"]
            a_ = _rett(c0, r0, w, h)
            ms, mn, me, mz = _margini_gruppo(g, torri, set())
            return Box(a_.x0 + ms, a_.y0 + mn, a_.x1 - me, a_.y1 - mz)

        # zones first (under routes/marks)
        coni = _coni(rows, row_nums, n_cols, ann)
        # per le maschere: nelle aree «@forze» contano i pezzi disegnati, non le celle
        pezzi = _pezzi_schiere(rows, ann, nominate)
        forze = _nelle_forze(ann, row_min)
        in_cella = {(c, rn) for c, rn in unita_celle if (c, rn - row_min) not in forze or (c, rn) in sigle}
        protette = _celle_protette(rows, row_nums) if not stampa else set()
        riquadri_protetti = [_rett(c, rn - row_min, 1, 1) for c, rn in sorted(protette)]
        riquadri_pedine = [Box(b.x0 - 5, b.y0 - 5, b.x1 + 5, b.y1 + 5)     # anello dorato compreso
                           for b in (_rett(c, rn - row_min, 1, 1) for c, rn in sorted(in_cella))]
        riquadri_pedine += [Box(b.x0 - 5, b.y0 - 5, b.x1 + 5, b.y1 + 5)
                            for b in (_rett(x - l / 2, y - l / 2, l, l) for x, y, l in pezzi)]
        if coni or ann["paths"] or varchi:     # la maschera serve anche ai piani sopra il soffio
            out.append(_maschera_pedine(in_cella, capi, ox, oy, width, height, row_min, protette, pezzi))
        gruppi = _conta_creature(_gruppi(rows, ann), rows, ann)
        gruppi = _senza_targhetta(gruppi, rows, ann)
        rett_gruppi = {g.get("rett_area", g["rett"]) for g in gruppi}
        sulle_scale = set().union(set(), *(r["celle"] for r in _scale(rows, row_nums, ann)[0]))
        sul_piano = set().union(set(), *(k["celle"] for k in cammini))
        soffi = []                      # il soffio è il livello più alto: si aggiunge dopo il portone
        for iz, z in enumerate(ann["zones"]):
            (ax, ay0), (bx, by0) = z["a"], z["b"]
            x0 = ox + min(ax, bx) * CELL
            y0 = oy + (min(ay0, by0) - row_min) * CELL
            w = (abs(bx - ax) + 1) * CELL
            h = (abs(by0 - ay0) + 1) * CELL
            if not stampa and (min(ax, bx), min(ay0, by0) - row_min,
                               abs(bx - ax) + 1, abs(by0 - ay0) + 1) in rett_gruppi:
                continue  # il contorno del gruppo la porta già (R-346)
            cono = next((k for k in coni if k["zona"] is z), None)
            if cono:
                soffi.append(_disegno_cono(cono, ox, oy, (ox, oy, grid_w, grid_h)))
                tratti += _lati_cono(cono, ox, oy)
                if not stampa:
                    scritte.append(_scritta_zona(breve(z["text"]), _rett(*cono["ancora"]),
                                                 ox, grid_w, oy + grid_h))
                    continue
            if _solo_simbolo(z):
                continue
            if z in ripetute or (not stampa and z["text"].startswith("Piano d")
                                 and any(_area_zona(z, row_min) <= area for area, _ in torri)):
                continue
            if _area_zona(z, row_min) <= sul_piano:    # il piano è già il suo contorno
                # la scritta sta sul lastricato, senza coprire parapetto e bordo
                k = next((k for k in cammini if k["zona"] is z), None)
                m = {"N": 0, "S": 0, "E": 0, "O": 0}
                if k:
                    m[k["lato"]], m[_OPPOSTO[k["lato"]]] = CELL, _CORDOLO + 3
                # la quota del piano sta già nella sua targhetta: il nome resta corto e gira attorno alle porte
                scritte.append(_scritta_zona(_senza_quota(breve(z["text"]), k["quota"] if k else ""),
                                             Box(x0 + m["O"], y0 + m["N"],
                                                                        x0 + w - m["E"], y0 + h - m["S"]),
                                             ox, grid_w, oy + grid_h,
                                             lungo_muro=bool(k) and k["lato"] in "EO"))
                suo = Box(x0, y0, x0 + w, y0 + h)
                vietate = [t for t in (_rett(*_rettangolo(area)) for area, _ in torri) if not sovrapposta(t, suo)]
                if vietate:
                    scritte[-1].dati["vieta"] = vietate
                continue
            # il ponte e la scala sono già il loro contorno: un tratteggio li taglierebbe
            if stampa or not (any(p_["zona"] is z for p_ in ponti)
                              or _area_zona(z, row_min) & (sulle_scale | sul_piano)):
                out.append(
                    f'<rect x="{_n(x0)}" y="{_n(y0)}" width="{_n(w)}" height="{_n(h)}" '
                    f'rx="4" fill="none" stroke="#2c2313" stroke-width="1.6" '
                    f'stroke-dasharray="5 4" opacity="0.75"/>'
                )
            if stampa:
                # in stampa la zona porta solo la sua lettera: il testo è nella legenda
                cz = CORPO_STAMPA_PT * u
                out.append(f'<rect x="{_n(x0 + 2)}" y="{_n(y0 + 2)}" width="{_n(cz * 0.9)}" '
                           f'height="{_n(cz * 1.05)}" rx="2" fill="{PAPER}" opacity="0.88"/>')
                out.append(f'<text class="lettera-zona" x="{_n(x0 + 2 + cz * 0.45)}" y="{_n(y0 + 2 + cz * 0.8)}" '
                           f'font-size="{_n(cz)}" font-style="italic" text-anchor="middle" '
                           f'fill="#2c2313">{_lettera_zona(iz, z)}</text>')
            else:
                quota = next((q for area, q in torri if area == _area_zona(z, row_min)), "")
                scritte.append(_scritta_zona(_senza_quota(breve(z["text"]), quota),
                                             Box(x0, y0, x0 + w, y0 + h), ox, grid_w, oy + grid_h))
                if _NOME_DI_TORRE_RE.match(z["text"]) and any(a == _area_zona(z, row_min) for a, _ in torri):
                    _nome_sotto_la_torre(scritte[-1])

        sotto, gradinate = [], []   # sopra ogni percorso il piano; sopra la ritirata anche le scale
        if ann["paths"]:
            for k in cammini:
                if not k["passo"]:
                    continue
                c0, r0, w, h = _rettangolo(k["celle"])
                for primo, ultimo in _blocchi(k["passo"]):
                    n_ = ultimo - primo + 1
                    sotto.append(_rett(primo, r0, n_, h) if k["lato"] in "NS" else _rett(c0, primo, w, n_))
            gradinate = [_rett(*_rettangolo(rampa["celle"]))
                         for rampa in _scale(rows, row_nums, ann)[0] if not rampa.get("varco")]
        maschere = {}
        for nome, buchi_ in (("m_percorso", sotto), ("m_ritirata", sotto + gradinate)):
            if not buchi_:
                continue
            maschere[nome] = True
            buchi = "".join(f'<rect class="sotto" x="{_n(b.x0)}" y="{_n(b.y0)}" width="{_n(b.x1 - b.x0)}" '
                            f'height="{_n(b.y1 - b.y0)}" fill="#000"/>' for b in buchi_)
            out.append(_maschera_pedine(in_cella, capi, ox, oy, width, height, row_min, protette, pezzi)
                       .replace('id="m_pedine"', f'id="{nome}"').replace("</mask>", buchi + "</mask>"))

        # movement routes (dashed, arrowhead, start dot, label near start)
        for p in ann["paths"]:
            pts = [_cc(c) for c in p["coords"]]
            if p["loop"]:
                pts = pts + [pts[0]]
            pts = _punta_libera(pts, riquadri_protetti, riquadri_pedine)
            tratti += list(zip(pts, pts[1:]))
            d = "M" + "L".join(f"{_n(x)} {_n(y)}" for x, y in pts)
            maschera = "m_ritirata" if _RITIRATA_RE.search(p["label"]) else "m_percorso"
            out.append(f'<g class="percorso" mask="url(#{maschera if maschera in maschere else "m_pedine"})">')
            out.append(
                f'<path d="{d}" fill="none" stroke="#ffffff" stroke-width="3.6" '
                f'opacity="0.55" stroke-linejoin="round" stroke-linecap="round"/>'
            )
            out.append(
                f'<path d="{d}" fill="none" stroke="{p["color"]}" stroke-width="2" '
                f'stroke-dasharray="7 4" stroke-linejoin="round" stroke-linecap="round"/>'
            )
            (sx, sy) = pts[0]
            out.append(f'<circle cx="{_n(sx)}" cy="{_n(sy)}" r="3.4" fill="{p["color"]}" '
                       f'stroke="#ffffff" stroke-width="1"/>')
            (x1, y1), (x2, y2) = pts[-2], pts[-1]
            out.append(_arrowhead(x1, y1, x2, y2, p["color"]))
            out.append("</g>")

        # il passaggio e il portone stanno sopra i percorsi
        if varchi:
            # il capo si disegna per ultimo e sta già sopra: il suo ingombro non buca il portone
            sotto_capi = {(c_ + i, rn_ + j) for (c_, rn_), l_ in capi.items() for i in range(l_) for j in range(l_)}
            out.append(_maschera_pedine(in_cella - sotto_capi, {}, ox, oy, width, height, row_min, protette, pezzi)
                       .replace('id="m_pedine"', 'id="m_varco"'))
            out.append(f'<g mask="url(#m_varco)">{"".join(varchi)}</g>')
        out.extend(soffi)               # trasparente: sotto restano portone e camminamento
        out.extend(_crepe(ann, row_nums, ox, oy))
        out.extend(_strisciate(rows, ann, ox, oy))
        out.extend(_tratti_di_rotta(ann, ox, oy, row_nums[0]))
        out.extend(_trappola(ann, row_nums, ox, oy))

        # numbered callouts (badge at cell corner)
        for m in ann["marks"]:
            if m["coord"] in sigle_celle and m["coord"] in unita_celle:
                continue  # la sigla sta dentro il segnalino (R-346)
            cx, cy = _cc(m["coord"])
            bx, by = cx + CELL * 0.30, cy - CELL * 0.30
            cm = CORPO_STAMPA_PT * u if stampa else 9.5
            inizio = len(out)
            out.append(f'<circle cx="{_n(bx)}" cy="{_n(by)}" r="{_n(cm * 0.68) if stampa else 7}" '
                       f'fill="#1a140a" stroke="#ffffff" stroke-width="1.1"/>')
            out.append(f'<text x="{_n(bx)}" y="{_n(by + (cm * 0.36 if stampa else 3.4))}" font-size="{_n(cm)}" '
                       f'font-weight="bold" text-anchor="middle" fill="#fff">'
                       f'{_esc(str(m["n"]))}</text>')
            if not stampa:
                pezzo = "".join(out[inizio:])
                del out[inizio:]
                c_, r_ = m["coord"][0], m["coord"][1] - row_min
                # il numero di una schiera si legge fuori dalla schiera
                dx, dy = _dentro(c_, r_, torri) if m["coord"] in unita_celle else (0, 0)
                a_ = _rett(c_, r_, 1, 1)
                ancora = next((_riq_gruppo(g) for g in gruppi if (c_, r_) in g["celle"]),
                              Box(a_.x0 + dx, a_.y0 + dy, a_.x1 + dx, a_.y1 + dy))
                scritte.append(_scritta_mobile("richiamo", str(m["n"]), pezzo,
                                               Box(bx - 7.5, by - 7.5, bx + 7.5, by + 7.5), ancora))
                if m["coord"] in unita_celle and ancora.x1 - ancora.x0 == CELL:
                    scritte[-1].dati["raggio"] = CELL * 0.36

        occupate = set().union(*(g["celle"] for g in gruppi)) if gruppi else set()
        occupate |= {(c_, rn_ - row_min) for c_, rn_ in unita_celle}
        scalette = {p for rampa in _scale(rows, row_nums, ann)[0] for p in rampa["celle"]}
        scalette |= {(c, r) for r, rn in enumerate(row_nums) for c, e in enumerate(rows[rn]) if e == "🪜"}
        for g in gruppi:
            corpo_g = CORPO_STAMPA_PT * u if stampa else 12.0
            margini = _margini_gruppo(g, torri, scalette)
            if stampa:
                out.append(_disegno_gruppo(g, ox, oy, occupate, len(row_nums), corpo_g, margini))
                continue
            contorno, targhetta = _parti_gruppo(g, ox, oy, occupate, len(row_nums), corpo_g, margini)
            out.insert(posto_contorni, f'<g class="gruppo">{contorno}</g>')
            if not targhetta:
                continue
            scritta = _scritta_mobile("gruppo", _testo_gruppo(g), targhetta,
                                      _riquadro(targhetta), _riq_gruppo(g), dentro=True)
            torre = next((a for a, _ in torri if g["celle"] <= a), None)
            if torre and g["n"] >= 20:
                # una schiera che riempie il bastione ha il nome appena sopra il suo muro
                t_ = _rett(*_rettangolo(torre))
                b_ = _riquadro(targhetta)
                largo = b_.x1 - b_.x0
                scritta.partenza = ((t_.x0 + t_.x1 - largo) / 2, t_.y0 - (b_.y1 - b_.y0) - 5)
                scritta.dati["richiamo"] = True
            else:
                scritta.dati["vicina"] = True     # la targhetta non si stacca dal suo gruppo
            scritte.append(scritta)
        # la quota parte dove non ci sono cose: pedine, richiami, scale, bersagli tirati
        # dentro. Le scritte le sposta la posa, qui non contano
        cose = {(c_, rn_ - row_min) for c_, rn_ in unita_celle} | scalette
        cose |= {(m["coord"][0], m["coord"][1] - row_min) for m in ann["marks"]}
        for r, rn in enumerate(row_nums):
            for c, e in enumerate(rows[rn]):
                if e == "🎯":
                    dx, dy = _rientro(c, r, torri)
                    cose |= {(c, r), (c + (dx > 0) - (dx < 0), r + (dy > 0) - (dy < 0))}
        quote_torri = [(area, quota, _quota_torre(area, quota, ox, oy, cose))
                       for area, quota in torri if quota]
        quote_scale = _quote_scale(rows, row_nums, ann, ox, oy)
        livelli = [_livello(v["quota"], ox + (v["coord"][0] + 0.5) * CELL,
                            oy + (v["coord"][1] - row_nums[0] + 0.5) * CELL) for v in ann["livelli"]]
        if not stampa:      # in stampa uscirebbero sotto i 7 pt: la quota sta nel testo della zona, in legenda
            scritte += [_scritta_mobile("quota", re.search(r'data-quota="([^"]*)"', pezzo).group(1),
                                        pezzo, _riquadro(pezzo)) for pezzo in quote_scale]
            rientrati: dict = {}        # torre -> riquadri dei bersagli tirati dentro
            for nome, comp in _oggetti_da_nominare(rows, row_nums, ann, torri):
                a_ = _rett(*_rettangolo(comp))
                for dato, (cc, rr_) in _torri_tonde(rows, row_nums, ann, torri):
                    if nome == "torre" and comp == {dato}:
                        a_ = _rett(cc - 1, rr_ - 1, 3, 3)
                dx, dy = (_rientro(*next(iter(comp)), torri) if nome in ("obiettivo", "catapulta") and len(comp) == 1
                          else (0, 0))
                if dx or dy:
                    quale = next(i for i, (area, _) in enumerate(torri) if next(iter(comp)) in area)
                    rientrati.setdefault((quale, nome), []).append(Box(a_.x0 + dx, a_.y0 + dy, a_.x1 + dx, a_.y1 + dy))
                    continue
                scritte.append(_scritta_oggetto(nome, a_))
            for (_, nome_), b_ in rientrati.items():   # due bersagli in una torre: un nome solo, fra i due
                scritte.append(_scritta_oggetto({"obiettivo": "obiettivi", "catapulta": "catapulte"}[nome_]
                                                if len(b_) > 1 else nome_,
                                                Box(min(b.x0 for b in b_), min(b.y0 for b in b_),
                                                    max(b.x1 for b in b_), max(b.y1 for b in b_))))
        if not stampa:
            scritte += [_scritta_ghiaione(_rett(*_rettangolo_pieno(k)))
                        for k in _ghiaioni(rows, row_nums, cammini, ann)]
        portoni_ = _box_corpi_portone("".join(varchi))
        gradinate = [_rett(*_rettangolo(k["celle"])) for k in _scale(rows, row_nums, ann)[0]]
        for e in scritte:
            if e.tipo != "zona":
                continue
            portone = (_portone_della_zona(e.ancora, portoni_)
                       if re.match(r"(cancello|portone)\b", e.testo, re.IGNORECASE) else None)
            if portone:
                corpo, soglia = portone
                # la targhetta sta fuori dal corpo di guardia; la linea arriva nel vano,
                # fra le ante e la soglia, non sul muro accanto
                e.ancora, e.dentro = _vano(soglia, _box_ante("".join(varchi))), False
                e.dati.update(richiamo=True, richiamo_obbligato=True, vieta=[corpo],
                              non_tagliare=_box_ante("".join(varchi)))
            elif e.testo.lower().startswith("camminamento"):
                for g_ in gradinate:    # il nome del piano non punta ai gradini
                    m_ = CELL / 2    # mezzo quadretto dentro il piano, non sul filo del gradino
                    e.ancora = _senza(e.ancora, Box(g_.x0 - m_, g_.y0, g_.x1 + m_, g_.y1))
        out.extend(sigle_svg)
        if not stampa:      # la quota di una torre non si sposta: sono le scritte a scansarla
            out.extend(pezzo for _, _, pezzo in quote_torri)
            out.extend(_salti(ann, row_nums, ox, oy) + _archi(ann, row_nums, ox, oy))
            out.extend(_raccordi(ann, cammini, row_nums, ox, oy))
            out.extend(_vuoti_e_ponticelli(ann, row_nums, ox, oy) + _torrette(ann, row_nums, ox, oy, cammini))
            out.extend(_porte_nel_muro(ann, row_nums, ox, oy))
            if in_torretta:
                out.append('<g class="in-torretta">' + "".join(in_torretta) + "</g>")
            out.extend(_continuazioni(ann, row_nums, ox, oy))
            out.extend(livelli)

        if not stampa:
            ostacoli = _ostacoli_pedine_e_simboli(rows, row_nums, ann, capi, sotto_il_capo,
                                                  sigle_celle, assorbite, ox, oy)
            n_percorsi = len(tratti)
            for rampa in _scale(rows, row_nums, ann)[0]:
                if rampa["sale"] and not rampa.get("piega"):
                    c0, r0, w, h = _rettangolo(rampa["celle"])
                    a_ = _rett(c0, r0, w, h)
                    mx, my = (a_.x0 + a_.x1) / 2, (a_.y0 + a_.y1) / 2
                    tratti.append(((a_.x0, my), (a_.x1, my)) if rampa["sale"] in "EO"
                                  else ((mx, a_.y0), (mx, a_.y1)))
            confini = Box(ox, oy, ox + grid_w, oy + grid_h)
            lati = {l for k in coni for l in _lati_cono(k, ox, oy)}
            percorsi = [t for t in tratti[:n_percorsi] if t not in lati]
            ostacoli += [Ostacolo("simbolo", Box(x - 8, y - 8, x + 8, y + 8))
                         for x, y in (_vertice_px(k, ox, oy) for k in coni)]
            for area, _ in torri:
                ostacoli += _ostacoli_torre(area, ox, oy)
            for k in cammini:
                ostacoli += _ostacoli_camminamento(k, ox, oy)
            ostacoli += [Ostacolo("simbolo", b) for b in _box_ante("".join(varchi))]
            for p_ in ponti:
                c0, r0, w, h = _rettangolo(p_["celle"])
                b_ = _rett(c0, r0, w, h)
                ostacoli += [Ostacolo("simbolo", Box(b_.x0, b_.y0, b_.x0 + _ASSE_BORDO, b_.y1)),
                             Ostacolo("simbolo", Box(b_.x1 - _ASSE_BORDO, b_.y0, b_.x1, b_.y1))]
            tonde = _torri_tonde(rows, row_nums, ann, torri)
            ostacoli += [Ostacolo("simbolo", _rett(cc - 1, rr_ - 1, 3, 3)) for _, (cc, rr_) in tonde]
            for c_, r_ in _baliste(rows, row_nums, ann):      # il disegno sborda dalla casella
                dx, dy = _rientro(c_, r_, torri)
                cx_, cy_ = ox + (c_ + 0.5) * CELL + dx, oy + (r_ + 0.5) * CELL + dy
                ostacoli.append(Ostacolo("simbolo", Box(cx_ - 19, cy_ - 19, cx_ + 19, cy_ + 21)))
            for rampa in _scale(rows, row_nums, ann)[0]:      # nessuna scritta sta sopra i gradini
                b_ = _rett(*_rettangolo(rampa["celle"]))
                m_ = 6 if rampa.get("chiocciola") else 0     # la tromba sporge dalla casella
                if rampa.get("piega"):     # i due bracci: l'angolo vuoto resta alle quote
                    fx, fy, lw, lh, largo_b, alto_a = _elle(rampa, ox, oy)
                    for p0, p1 in (((0, 0), (lw, alto_a)), ((lw - largo_b, alto_a), (lw, lh))):
                        xs, ys = sorted((fx(p0[0]), fx(p1[0]))), sorted((fy(p0[1]), fy(p1[1])))
                        ostacoli.append(Ostacolo("simbolo", Box(xs[0], ys[0], xs[1], ys[1])))
                    continue
                ostacoli.append(Ostacolo("simbolo", Box(b_.x0 - m_, b_.y0 - m_, b_.x1 + m_, b_.y1 + m_)))
            for rampa in _scale(rows, row_nums, ann)[0]:
                ostacoli.append(Ostacolo("rampa", _rett(*_rettangolo(rampa["celle"]))))
            for q in re.finditer(r'<g class="quota"><rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)"',
                                 "".join(corpi_svg)):
                qx, qy, qw = map(float, q.groups())
                ostacoli.append(Ostacolo("simbolo", Box(qx, qy, qx + qw, qy + 20)))
            ostacoli += [Ostacolo("simbolo", _riquadro(pezzo)) for _, _, pezzo in quote_torri]
            ostacoli += [Ostacolo("simbolo", _riquadro(pezzo)) for pezzo in livelli]
            ostacoli += [Ostacolo("simbolo", _box_zona(z, row_nums, ox, oy))
                         for z in ann["torrette"] + ann["vuoti"] + ann["continua"]]
            if colloca:
                pose = posa(scritte, ostacoli, tratti, confini)
            else:
                pose = [Posa(Box(*e.partenza, e.partenza[0] + e.forme[0][0],
                                 e.partenza[1] + e.forme[0][1]), 0, None, True) for e in scritte]
            out.extend(_emetti_scritte(scritte, pose))
            da_scansare = [o_.box for o_ in ostacoli] + [p_.box for p_ in pose]
            if registro is not None:
                registro.update(etichette=scritte, pose=pose, confini=confini, percorsi=percorsi,
                                opere=_opere(rows, row_nums, torri, ox, oy, _baliste(rows, row_nums, ann)),
                                ostacoli=list(ostacoli))

        # --- scale bar (5 squares = 7,5 m, alternating cartographic segments) -------
        for i in range(0 if ann_fs else 5):
            fill = INK if i % 2 == 0 else PAPER
            out.append(
                f'<rect x="{ox + i * CELL}" y="{sb_y - 5}" width="{CELL}" height="7" '
                f'fill="{fill}" stroke="{INK}" stroke-width="1"/>'
            )
        bar_m = f"{5 * scale_m:g}".replace(".", ",")
        out.append(
            f'<text x="{ox + 5 * CELL + 10}" y="{_n(sb_y + 0.3 * CORPO_STAMPA_PT * u) if stampa else sb_y + 3}" '
            f'font-size="{_n(CORPO_STAMPA_PT * u) if stampa else 11}" '
            f'fill="{INK}">{"fuori scala" if ann_fs else bar_m + " m (5 quadretti)"}</text>'
        )

    # --- indications legend (movements / callouts / zones) ----------------------
    if sola_legenda:
        ox = leg_ox
        out.append(f'<g transform="scale({_n(k_leg)})">')
    destra = leg_destra
    disegna_legende = sola_legenda or not stampa
    n_voce = 0

    def _righe(testo: str, x: float, y: float) -> float:
        """Scrive una voce delle INDICAZIONI (a capo solo nel tema stampa) e
        dice di quanto scende la voce dopo."""
        righe = righe_ind.get(n_voce) or [testo]
        for j, riga in enumerate(righe):
            out.append(f'<text x="{x}" y="{_n(y + 13 * j)}" font-size="11" fill="{INK}">'
                       f'{_esc(riga)}</text>')
        return 15 + 13 * (len(righe) - 1)

    testi_ind = _testi_indicazioni(ann) if stampa else [" ".join(r_) for r_ in voci_ind]
    if not stampa:
        righe_ind.update(enumerate(voci_ind))

    def _colonna(x: float, y: float) -> tuple[float, float]:
        """Dove comincia la voce `n_voce`: alla seconda colonna si risale."""
        return (ox + ind_w, ann_y + 17) if due_ind and n_voce == taglio_ind else (x, y)
    if ann_items and disegna_legende:
        out.append(
            f'<text x="{ox}" y="{ann_y}" font-size="12" font-weight="bold" '
            f'fill="{INK}" letter-spacing="2">INDICAZIONI</text>'
        )
        out.append(
            f'<path d="M{_n(ox + _largo("INDICAZIONI", 12) + 2 * len("INDICAZIONI") + 8)} {ann_y - 4}H{_n(destra)}" stroke="{INK_SOFT}" '
            f'stroke-width="0.7" opacity="0.7"/>'
        )
        ix, ey = ox, ann_y + 17
        for m in ann["marks"]:
            ix, ey = _colonna(ix, ey)
            if m["coord"] in sigle_celle:
                sg = sigle_celle[m["coord"]]
                w_ = max(16.0, 6.4 * len(sg) + 6)
                fondo, scritta = ("#4a0d10", "#fdf6e0") if m["coord"] in capi or (ann["fazioni"] and sg == "SE") else ("#f2d16b", "#1a140a")
                out.append(f'<rect x="{_n(ix + 8 - w_ / 2)}" y="{ey - 11}" width="{_n(w_)}" height="14" '
                           f'rx="4" fill="{fondo}" stroke="#1a140a" stroke-width="1"/>')
                out.append(f'<text x="{ix + 8}" y="{ey - 0.8}" font-size="9" font-weight="bold" '
                           f'text-anchor="middle" fill="{scritta}">{_esc(sg)}</text>')
            else:
                out.append(f'<circle cx="{ix + 8}" cy="{ey - 4}" r="7" fill="#1a140a" '
                           f'stroke="#fff" stroke-width="1"/>')
                out.append(f'<text x="{ix + 8}" y="{ey - 0.6}" font-size="9.5" '
                           f'font-weight="bold" text-anchor="middle" fill="#fff">'
                           f'{_esc(str(m["n"]))}</text>')
            ey += _righe(testi_ind[n_voce], ix + max(22, 12 + (6.4 * len(sigle_celle.get(m["coord"], "")) + 6) / 2), ey)
            n_voce += 1
        for p in ann["paths"]:
            ix, ey = _colonna(ix, ey)
            out.append(f'<line x1="{ix}" y1="{ey - 4}" x2="{ix + 16}" y2="{ey - 4}" '
                       f'stroke="{p["color"]}" stroke-width="2" stroke-dasharray="6 3"/>')
            out.append(_arrowhead(ix + 10, ey - 4, ix + 18, ey - 4, p["color"], 5))
            ey += _righe(testi_ind[n_voce], ix + 24, ey)
            n_voce += 1
        for t in [t for t in ann["tratti"] if t["text"]]:
            ix, ey = _colonna(ix, ey)
            out.append(f'<line x1="{ix}" y1="{ey - 4}" x2="{ix + 16}" y2="{ey - 4}" '
                       f'stroke="{t["colore"]}" stroke-width="3.6"/>')
            out.append(_arrowhead(ix + 10, ey - 4, ix + 18, ey - 4, t["colore"], 5))
            ey += _righe(testi_ind[n_voce], ix + 24, ey)
            n_voce += 1
        for _ in ann["acidi"]:
            ix, ey = _colonna(ix, ey)
            out.append(f'<rect x="{ix}" y="{ey - 11}" width="15" height="12" fill="#cfe3a6" '
                       f'stroke="#1f3d0c" stroke-width="1.6" stroke-dasharray="4 2"/>')
            ey += _righe(testi_ind[n_voce], ix + 22, ey)
            n_voce += 1
        for iz, z in enumerate(zone_elenco):
            ix, ey = _colonna(ix, ey)
            out.append(f'<rect x="{ix}" y="{ey - 11}" width="15" height="12" rx="2" '
                       f'fill="none" stroke="#2c2313" stroke-width="1.4" '
                       f'stroke-dasharray="4 3"/>')
            if stampa and not _solo_simbolo(z):
                out.append(f'<text x="{ix + 7.5}" y="{ey - 1.6}" font-size="9.5" font-style="italic" '
                           f'text-anchor="middle" fill="#2c2313">{_lettera_zona(iz, z)}</text>')
            ey += _righe(testi_ind[n_voce], ix + 22, ey)
            n_voce += 1

    # --- legend -------------------------------------------------------------------
    con_corpo = _corpi_continui(rows, row_nums, n_cols, ann, 0, 0,
                                frozenset(ogg[0]) if ogg else frozenset())[2]
    if disegna_legende:
        out.append(
            f'<text x="{ox}" y="{ly}" font-size="12" font-weight="bold" fill="{INK}" '
            f'letter-spacing="2">LEGENDA</text>'
        )
        out.append(
            f'<path d="M{_n(ox + _largo("LEGENDA", 12) + 2 * len("LEGENDA") + 8)} {ly - 4}H{_n(destra)}" stroke="{INK_SOFT}" '
            f'stroke-width="0.7" opacity="0.7"/>'
        )
        col_w = (destra - ox) / 2 if two_cols else destra - ox
        for i, emoji in enumerate(ordine_leg):
            spec = SYMBOLS.get(emoji)
            label = _etichetta(emoji, local_legend, ann["nomi"])
            if i < n_corti:
                col = i // legend_rows if two_cols else 0
                row_i = i % legend_rows if two_cols else i
            else:
                col, row_i = 0, legend_rows + i - n_corti
            lx = ox + col * col_w
            y = ly + 18 + row_i * LEGEND_ROW_H
            corpo_leg = _voce_corpo(emoji, lx, y) if emoji in con_corpo else ""
            if corpo_leg:
                out.append(corpo_leg)
            elif spec and spec["mode"] == "unit":
                out.append(_forma_unita(emoji, lx + 9, y - 4, 7.5,
                                        fill=f'url(#{_grad_id(spec["fill"])})'))
            elif spec and spec["mode"] == "fill":
                out.append(
                    f'<rect x="{lx}" y="{y - 12}" width="19" height="15" fill="url(#{spec["pat"]})" '
                    f'stroke="{INK_SOFT}" stroke-width="0.7"/>'
                )
            elif spec and spec.get("prop") and ogg and emoji in ogg[0]:
                out.append(f'<use href="#oc_{ogg[0][emoji][0]}" x="{lx - 1}" y="{y - 14}" '
                           f'width="20" height="20"/>')
            elif spec and spec.get("prop"):
                out.append(
                    f'<use href="#{spec["prop"]}" x="{lx}" y="{y - 13}" width="18" height="18"/>'
                )
            elif emoji in noto:
                out.append(f'<use href="#{noto[emoji][0]}" x="{lx + 1}" y="{y - 13}" width="17" height="17"/>')
            else:
                out.append(f'<text x="{lx}" y="{y}" font-size="14">{emoji}</text>')
            # in stampa l'emoji esce come un quadratino vuoto: basta il disegno a sinistra
            voce = label
            out.append(f'<text x="{lx + 27}" y="{y}" font-size="11" fill="{INK}">{_esc(voce)}</text>')
        for i, (chiave, voce) in enumerate(voci_cammino):
            y = ly + 18 + (legend_rows + len(ordine_leg) - n_corti + i) * LEGEND_ROW_H
            out.append(_voce_simbolo(chiave, ox, y))
            out.append(f'<text x="{ox + 27}" y="{y}" font-size="11" fill="{INK}">{_esc(voce)}</text>')
    if sola_legenda:
        out.append("</g>")

    # --- provenienza -----------------------------------------------------------------
    # Un commento e non un testo: chi apre il file la legge, la stampa no. Era
    # una riga in corsivo in fondo a ogni mappa, e in un volume diceva al tavolo
    # il nome di un file del repo (ADR-0070, classe A).
    out.append(
        f'<!-- fonte: {_esc(source_name)} · SVG generato da '
        f'scripts/render_map_svg.py (stile pergamena) · non modificare a mano -->'
    )

    out.append("</svg>")
    if stampa:
        # Niente filtri (vedi LARGHEZZA_STAMPA_PT): la grana della carta, la
        # marezzatura e l'occlusione se ne vanno, ombre e bordi restano netti.
        # Via anche la vignettatura: Typst ne fa due strati raster a 72 dpi.
        out = [r for r in out if not any(f"url(#{f})" in r for f in ("mottle", "aoblur", "vign"))]
        out = [re.sub(r' filter="url\(#\w+\)"', "", r) for r in out]
    if ann["composizioni"] and parte == "mappa":
        scale_ = [_rett(*_rettangolo(k["celle"])) for k in _scale(rows, row_nums, ann)[0]]
        cartigli = _cartigli(rows, ann, ox, oy, CORPO_STAMPA_PT * u if stampa else _CORPO_CARTIGLIO,
                             da_scansare + scale_ + _box_testi("\n".join(out)), source_name)
        out[-1:-1] = [pezzo for _, pezzo in cartigli]
    disegno = "\n".join(out)
    if parte == "mappa":
        disegno = _fasce_ai_margini(disegno, ann, row_nums, oy, CORPO_STAMPA_PT * u if stampa else 14.0,
                                    MARGIN, n_cols * CELL)
        if not stampa:
            disegno = _profilo(disegno, ann)
        disegno = rosa_venti.allarga(disegno, ann["north"], cr, (ox, oy, n_cols * CELL, grid_h), header_h,
                                     INK, PAPER)
    return disegno


def render_tavole(grid: dict, source_name: str, tema: str = "pergamena") -> dict[str, str]:
    """R-346: una mappa lunga si divide con `@tavola nome ; righe ; testo`.
    Ogni tavola ha coordinate, scala, rosa dei venti e NORD/SUD suoi; la legenda
    è un foglio a parte. Senza direttive (o senza «@stile simboli»), niente."""
    ann = parse_annotations(grid.get("annotations", []) or [])
    if not ann["tavole"] or not stile_nuovo(grid) or tema == "pianta":
        return {}
    intera = render_svg(grid, source_name, tema)
    ox, oy, gw, _ = map(float, re.search(r'data-griglia="([^"]+)"', intera)[1].split())
    dentro = intera[intera.index(">", intera.index("<svg")) + 1:intera.rindex("</svg>")]
    prima, ultima = min(grid["rows"]), max(grid["rows"])
    passo = float(grid.get("scale_m") or 1.5)
    metri = lambda v: f"{v:g}".replace(".", ",")  # noqa: E731
    uscita: dict[str, str] = {}
    for t in ann["tavole"]:
        r0, r1 = max(prima, t["righe"][0]), min(ultima, t["righe"][1])
        if r1 < r0:
            continue
        gh = (r1 - r0 + 1) * CELL
        cr = rosa_venti.corpo(gw, gh)
        alta, bassa, _ = rosa_venti.bande(ann["north"], cr)
        titolo_c = round(1.5 * cr)
        x0, testa = MARGIN, round(titolo_c * 2)
        y0 = testa + 24
        larga = round(gw + 2 * x0)
        alto = round(y0 + gh + bassa + 2 * cr + 16)
        titolo = f"Tavola {t['nome']}" + (f": {t['testo']}" if t["testo"] else "")
        o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{larga}" height="{alto}" '
             f'viewBox="0 0 {larga} {alto}" font-family="{FONT}">',
             f'<rect width="{larga}" height="{alto}" fill="{PAPER}"/>',
             f'<g transform="translate(0,{-alta})"><text x="{x0}" y="{titolo_c + 8}" font-size="{titolo_c}" '
             f'font-weight="bold" fill="{INK}">{_esc(titolo)} (righe {r0}-{r1})</text></g>',
             f'<svg class="ritaglio" x="{x0}" y="{y0}" width="{_n(gw)}" height="{gh}" '
             f'viewBox="{_n(ox)} {_n(oy + (r0 - prima) * CELL)} {_n(gw)} {gh}">{dentro}</svg>',
             f'<rect x="{x0}" y="{y0}" width="{_n(gw)}" height="{gh}" fill="none" stroke="{INK}" stroke-width="2"/>']
        for c in range(int(gw // CELL)):
            o.append(f'<text x="{_n(x0 + (c + 0.5) * CELL)}" y="{y0 - 7}" font-size="9" text-anchor="middle" '
                     f'fill="{INK_SOFT}">{col_label(c)}</text>')
        for k, rn in enumerate(range(r0, r1 + 1)):
            o.append(f'<text x="{x0 - 7}" y="{_n(y0 + (k + 0.5) * CELL + 3)}" font-size="9" text-anchor="end" '
                     f'fill="{INK_SOFT}">{rn:02d}</text>')
        y_sb = y0 + gh + bassa + round(cr / 2)
        for i in range(5):
            o.append(f'<rect x="{x0 + i * CELL}" y="{y_sb}" width="{CELL}" height="10" '
                     f'fill="{INK if i % 2 == 0 else PAPER}" stroke="{INK}" stroke-width="1"/>')
        o.append(f'<text x="{x0 + 5 * CELL + 12}" y="{y_sb + 11}" font-size="{_n(cr)}" fill="{INK}">'
                 f'{metri(5 * passo)} m (5 caselle da {metri(passo)} m)</text>')
        o.append("</svg>")
        uscita[slug(t["nome"])] = rosa_venti.allarga("\n".join(o), ann["north"], cr, (x0, y0, gw, gh), testa,
                                                     INK, PAPER)
    uscita["legenda"] = render_svg(grid, source_name, tema, "legenda", True)
    return uscita


def _con_cartigli_stretti(grid: dict, source_name: str, tema: str) -> dict:
    """La griglia coi titoli dei cartigli ridotti ai numeri sulla mappa: la legenda
    li deve spiegare, chiunque la chieda (il comando o validate_maps)."""
    if "cartigli_stretti" in grid or not any(
            d["voci"] for d in parse_annotations(grid.get("annotations", []) or []).get("composizioni", [])):
        return grid
    # la mappa si disegna una volta sola anche se la legenda ha più fogli; la
    # chiave è tutto il contenuto della griglia, più lo stile acceso dall'ambiente
    chiave = (repr(grid), source_name, tema, STILE)
    if chiave not in _STRETTI:
        mappa = render_svg(grid, source_name, tema, "mappa", True)
        stretti = re.findall(r'<g class="composizione" data-titolo="([^"]*)"[^>]*data-forma="stretta"', mappa)
        _STRETTI[chiave] = [html.unescape(t) for t in stretti]
    return dict(grid, cartigli_stretti=_STRETTI[chiave])


_STRETTI: dict = {}


def pagine_legenda(grid: dict, source_name: str, tema: str = "pianta") -> list[str]:
    """I fogli della legenda in stampa: più d'uno solo se non entra in una pagina."""
    grid = _con_cartigli_stretti(grid, source_name, tema)     # una volta per tutti i fogli
    fogli = [render_svg(grid, source_name, tema, "legenda", True)]
    while tema == "pianta" and (dopo := render_svg(grid, source_name, tema, f"legenda{len(fogli) + 1}", True)):
        fogli.append(dopo)
    return fogli


def _avvisa_scale_senza_verso(grid: dict, nome: str) -> None:
    """Una scala senza verso nei dati resta senza freccia: lo si dice a chi rende."""
    rows = grid["rows"]
    row_nums = sorted(rows)
    for rampa in _scale(rows, row_nums, parse_annotations(grid.get("annotations", []) or []))[0]:
        if rampa["sale"]:
            continue
        c0, r0, w, h = _rettangolo(rampa["celle"])
        print(f"avviso: {nome}: scala {col_label(c0)}{row_nums[r0]}-{col_label(c0 + w - 1)}"
              f"{row_nums[r0 + h - 1]} senza verso nei dati, resta senza freccia", file=sys.stderr)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", help="markdown file(s) containing emoji-grid maps")
    ap.add_argument("--tutti-i-master", action="store_true",
                    help="ogni master che ha gia' un SVG in rendered/ (per rifare un tema intero); "
                         "col tema pianta solo le cartelle che hanno adottato rendered-pianta/, "
                         "tranne in --stampa, che vale per tutte (ADR-0106)")
    ap.add_argument("-o", "--outdir", help="output directory (default: rendered/ next to input)")
    ap.add_argument("--map", type=int, help="render only map #N (1-based) of each file")
    ap.add_argument("--list", action="store_true", help="list maps found, render nothing")
    ap.add_argument("--strict", action="store_true",
                    help="fail if declared header dims (N col × M righe) don't match parsed cells")
    ap.add_argument("--tema", choices=TEMI, default="pergamena",
                    help="pergamena (default, in rendered/); texture: terreni con le texture "
                         "CC0 di scripts/texture-cc0/, in rendered-texture/; pianta: lo stile "
                         "delle piante delle città (ADR-0102), in rendered-pianta/")
    ap.add_argument("--stampa", action="store_true",
                    help="modo stampa del tema: scritte in punti per il booklet A4, mappa e "
                         "legenda in due SVG, in rendered-stampa-<tema>/ (GUIDA-MAPPE §5.5)")
    ap.add_argument("--tavole", action="store_true",
                    help="le mappe con «@tavola»: una SVG per tavola più la legenda, in tavole/ (R-346)")
    args = ap.parse_args()
    if args.tutti_i_master:
        radice = Path(__file__).resolve().parent.parent
        args.files = sorted({str(p.parent.parent / f"{p.name.split('_map')[0]}.md")
                             for p in radice.glob("**/rendered/*_map[0-9][0-9]_*.svg")
                             if (p.parent.parent / f"{p.name.split('_map')[0]}.md").exists()
                             and (args.tema != "pianta" or args.stampa
                                  or (p.parent.parent / CARTELLA_TEMA["pianta"]).is_dir())})
    if not args.files:
        ap.error("indica i file, oppure --tutti-i-master")
    if args.tema == "texture" and not _texture_cc0():
        print("ERRORE: il tema texture vuole le texture CC0: python3 scripts/build_texture_cc0.py",
              file=sys.stderr)
        return 1

    total = 0
    dim_errors = 0
    for f in args.files:
        path = Path(f)
        if not path.exists():
            print(f"ERRORE: {path} non esiste", file=sys.stderr)
            return 1
        maps = extract_maps(path.read_text(encoding="utf-8"))
        if not maps:
            print(f"{path.name}: nessuna griglia emoji trovata")
            continue
        # F2: header dims (N col × M righe) vs parsed cells — warn, or fail in --strict
        for i, g in enumerate(maps, 1):
            decl = g.get("declared_dims")
            if decl:
                rows = g["rows"]
                got = (max(len(c) for c in rows.values()), len(rows))
                if decl != got:
                    dim_errors += 1
                    print(f"⚠ {path.name} mappa {i} «{g['title']}»: header dichiara "
                          f"{decl[0]}×{decl[1]}, celle lette {got[0]}×{got[1]}",
                          file=sys.stderr)
        if args.list:
            print(f"{path.name}: {len(maps)} mappe")
            for i, g in enumerate(maps, 1):
                rows = g["rows"]
                n_cols = max(len(c) for c in rows.values())
                print(f"  {i:2d}. {g['title']}  ({n_cols}×{len(rows)} celle)")
            continue
        if args.tavole:
            outdir = Path(args.outdir) if args.outdir else path.parent / "tavole"
            outdir.mkdir(parents=True, exist_ok=True)
            for i, g in enumerate(maps, 1):
                if args.map and i != args.map:
                    continue
                for nome, svg in render_tavole(g, path.name, args.tema).items():
                    out_ = outdir / f"{path.stem}_map{i:02d}_{nome}.svg"
                    out_.write_text(svg, encoding="utf-8")
                    print(f"✓ {out_}")
                    total += 1
            continue
        outdir = Path(args.outdir) if args.outdir else path.parent / (
            cartella_stampa(args.tema) if args.stampa else CARTELLA_TEMA[args.tema])
        outdir.mkdir(parents=True, exist_ok=True)
        for i, g in enumerate(maps, 1):
            if args.map and i != args.map:
                continue
            name = f"{path.stem}_map{i:02d}_{nome_mappa(g['title'])}.svg"
            _avvisa_scale_senza_verso(g, name)
            registro: dict = {}
            (outdir / name).write_text(render_svg(g, path.name, args.tema, stampa=args.stampa,
                                                  registro=registro), encoding="utf-8")
            for e, p in zip(registro.get("etichette", []), registro.get("pose", [])):
                if not p.libera:
                    print(f"avviso: {name}: scritta senza posto libero: «{e.testo}»", file=sys.stderr)
            print(f"✓ {outdir / name}")
            total += 1
            if args.stampa:
                for k, foglio in enumerate(pagine_legenda(g, path.name, args.tema), 1):
                    leg = name.removesuffix(".svg") + f"_legenda{k if k > 1 else ''}.svg"
                    (outdir / leg).write_text(foglio, encoding="utf-8")
                    print(f"✓ {outdir / leg}")
                    total += 1
    if not args.list:
        print(f"Totale: {total} SVG generati")
    if args.strict and dim_errors:
        print(f"ERRORE (--strict): {dim_errors} mappa/e con dimensioni header ≠ celle",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
