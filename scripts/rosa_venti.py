#!/usr/bin/env python3
"""Rosa dei venti e NORD/SUD nel margine di una mappa (R-346, ADR-0201).

`nord` sono i gradi, in senso orario dall'alto del disegno, verso cui punta il
nord: è il dato `@north` della mappa. Le lettere restano dritte. Solo stdlib.
"""
from __future__ import annotations

import math
import re

# Il corpo delle lettere in proporzione al foglio: a 190 mm utili di un A4 sono 3 mm.
QUOTA_CORPO, CORPO_MINIMO = 0.018, 15.0
BORDI = ("alto", "destra", "basso", "sinistra")


def lati(nord: float) -> tuple[str, str]:
    """Il bordo del NORD e quello del SUD, al quarto di giro più vicino."""
    q = round((nord % 360) / 90) % 4
    return BORDI[q], BORDI[(q + 2) % 4]


def corpo(larghezza: float, alto_griglia: float, minimo: float = CORPO_MINIMO) -> float:
    # una mappa alta si guarda stretta in altezza (A4: 1 / 1,41)
    return round(max(minimo, CORPO_MINIMO, QUOTA_CORPO * max(larghezza, 0.707 * alto_griglia)), 1)


def raggio(c: float) -> float:
    return 1.8 * c


def bande(nord: float, c: float) -> tuple[int, int, int]:
    """Quanto margine serve: sopra la griglia, sotto, e per ciascun fianco."""
    fianco = lati(nord)[0] in ("destra", "sinistra")
    return math.ceil(2 * raggio(c) + 2.6 * c + 12), math.ceil(2.2 * c), math.ceil(2.4 * c) if fianco else 0


def disegna(nord: float, c: float, griglia: tuple[float, float, float, float], y_banda: float,
            fianchi: tuple[float, float], inchiostro: str, carta: str) -> str:
    """`griglia` = (ox, oy, larghezza, altezza); `y_banda` è dove comincia la banda di sopra,
    `fianchi` i due bordi del foglio di prima, fuori dai quali stanno le bande di lato."""
    ox, oy, gw, gh = griglia
    r, t = raggio(c), 1.35 * c
    alta, bassa, fianco = bande(nord, c)
    cx, cy = ox + gw - r - 1.3 * c, y_banda + r + 1.3 * c + 2
    n = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")  # noqa: E731

    def punta(gradi: float, lunga: float, larga: float, pieno: str) -> str:
        a = math.radians(gradi)
        vx, vy, px, py = math.sin(a), -math.cos(a), math.cos(a), math.sin(a)
        return (f'<path d="M{n(cx + vx * lunga)} {n(cy + vy * lunga)}L{n(cx + px * larga)} {n(cy + py * larga)}'
                f'L{n(cx - px * larga)} {n(cy - py * larga)}Z" fill="{pieno}" stroke="{inchiostro}" '
                f'stroke-width="{n(c * 0.07)}"/>')

    g = [f'<g class="rosa-venti" data-centro="{n(cx)} {n(cy)}" data-raggio="{n(r)}" data-corpo="{n(c)}">',
         f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}" fill="{carta}" stroke="{inchiostro}" '
         f'stroke-width="{n(c * 0.14)}"/>']
    g += [punta(nord + k, r * 0.6, r * 0.14, carta) for k in (45, 135, 225, 315)]
    g += [punta(nord + k, r * 0.93, r * 0.2, "#b3261e" if k == 0 else inchiostro) for k in (90, 180, 270, 0)]
    for lettera, k in (("N", 0), ("E", 90), ("S", 180), ("O", 270)):
        a = math.radians(nord + k)
        x, y = cx + math.sin(a) * (r + 0.65 * c), cy - math.cos(a) * (r + 0.65 * c) + 0.36 * c
        g.append(f'<text class="lettera-rosa" x="{n(x)}" y="{n(y)}" font-size="{n(c)}" font-weight="bold" '
                 f'text-anchor="middle" fill="{inchiostro}">{lettera}</text>')
    g.append("</g>")

    # NORD e SUD sul bordo: nella banda (sopra, sotto) o di traverso nel fianco
    posti = {"alto": (ox + gw / 2, y_banda + alta / 2 + 0.36 * t, 0),
             "basso": (ox + gw / 2, oy + gh + bassa / 2 + 0.36 * t + 2, 0),
             "sinistra": (fianchi[0] - fianco / 2, oy + gh / 2, -90),
             "destra": (fianchi[1] + fianco / 2, oy + gh / 2, 90)}
    for punto, lato in zip(("NORD", "SUD"), lati(nord)):
        x, y, giro = posti[lato]
        if lato == "alto":      # su un foglio stretto la scritta si scosta dalla rosa e dalle sue lettere
            x = min(x, cx - r - c - 2.4 * t)
        ruota = f' transform="rotate({giro} {n(x)} {n(y)})"' if giro else ""
        g.append(f'<text class="punto-cardinale" data-lato="{lato}" data-punto="{punto}" x="{n(x)}" y="{n(y)}" '
                 f'font-size="{n(t)}" font-weight="bold" letter-spacing="{n(t * 0.18)}" text-anchor="middle" '
                 f'fill="{inchiostro}"{ruota}>{punto}</text>')
    return "".join(g)


def allarga(svg: str, nord: float, c: float, griglia: tuple[float, float, float, float], testata: float,
            inchiostro: str, carta: str) -> str:
    """Il foglio si allarga sopra (e di lato) e riceve rosa e punti cardinali: la griglia non si muove.
    `testata` è il fondo del titolo, che il chiamante ha alzato di `bande(...)[0]`."""
    alta, _, fianco = bande(nord, c)
    radice = re.match(r'<svg [^>]*?width="([\d.]+)" height="([\d.]+)" viewBox="(-?[\d.]+) 0 [\d.]+ [\d.]+"', svg)
    largo, alto, x0 = (float(v) for v in radice.groups())
    n = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")  # noqa: E731
    nuova = radice[0]
    nuova = re.sub(r'width="[\d.]+" height="[\d.]+" viewBox="[^"]+"',
                   f'width="{n(largo + 2 * fianco)}" height="{n(alto + alta)}" '
                   f'viewBox="{n(x0 - fianco)} {-alta} {n(largo + 2 * fianco)} {n(alto + alta)}"', nuova)
    svg = nuova + svg[radice.end():]

    def cornice(m: re.Match) -> str:
        """Foglio e filetti (inset 0, 5, 9 px) seguono il foglio nuovo."""
        t = m[0]
        misure = dict(re.findall(r' (x|y|width|height)="(-?[\d.]+)"', t))
        filo = float(misure.get("y", 0))
        if filo not in (0, 5, 9) or abs(float(misure.get("height", -1)) - (alto - 2 * filo)) > 1:
            return t
        nuove = {"x": float(misure.get("x", 0)) - fianco, "y": filo - alta,
                 "width": float(misure["width"]) + 2 * fianco, "height": float(misure["height"]) + alta}
        t = re.sub(r' (x|y|width|height)="-?[\d.]+"', "", t)
        return "<rect " + " ".join(f'{k}="{n(v)}"' for k, v in nuove.items()) + t[len("<rect"):]

    svg = re.sub(r"<rect [^>]*?>", cornice, svg)
    segni = disegna(nord, c, griglia, testata - alta, (x0, x0 + largo), inchiostro, carta)
    return svg[:svg.rindex("</svg>")] + segni + "\n</svg>"
