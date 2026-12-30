#!/usr/bin/env python3
"""
genera_fogli_salita.py - i quattro fogli della salita a Hammerfist, per giocatori e DM.

PROVVISORIO. Lo sostituirà render_map_svg quando saprà disegnare il sentiero
curvo (proposta ADR-0202, non ancora nel repo). Fino ad allora chi cambia un
contratto in "08_La Battaglia Di Hammerfist/Mappe/sentiero-specchio/" deve
riportare il cambio anche qui: questo script non li legge, ha la geometria e i
testi scritti dentro.

Disegna un SVG per foglio e lo rasterizza con lo script Node accanto
(genera_fogli_salita.js). Uscita: 8 PNG in
"08_La Battaglia Di Hammerfist/Mappe/salita-stampa/". Gli SVG non restano.

Uso:
    python3 scripts/genera_fogli_salita.py

Serve (canale unstable, ADR-0099): node con il pacchetto playwright e il suo
Chromium, installati a mano; il repo non li installa. I caratteri sono quelli
del sistema (EB Garamond, poi Georgia, poi DejaVu Serif): su un'altra macchina
i pixel possono differire.

Icone da game-icons.net, licenza CC BY 3.0: falling di sbed, wind-slap e
wolf-head di Lorc, qui ricolorate. Il credito è stampato in fondo a ogni foglio.

Exit code: 0 = ok; 1 = node o playwright mancanti, o rasterizzazione fallita.
"""
from __future__ import annotations

import argparse
import math
import random
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

RADICE = Path(__file__).resolve().parent.parent
USCITA = RADICE / "08_La Battaglia Di Hammerfist" / "Mappe" / "salita-stampa"
ARCHI_ATT = []
RASTER = Path(__file__).resolve().with_name("genera_fogli_salita.js")

CREDITO = "Icone: game-icons.net, CC BY 3.0 · falling di sbed · wind-slap e wolf-head di Lorc · ricolorate"
ALTEZZA_CREDITO = 18      # unità SVG della fascia aggiunta sotto il foglio

# misure del foglio: quadretto, origine della griglia, griglia 20 x 25
S, X, Y = 28, 46, 41
W, H = 20, 25
INK, CARTA, ROSSO, BLU = '#2b2118', '#f3ead6', '#a01f26', '#1f4e9c'


# ---- proiezione a specchio: parete a est, vuoto a ovest; testi e lettere restano dritti
def px(x):
    return X + (W - x)*S


def py(y):
    return Y + y*S




# ---- primitive
def rect(x, y, w, h, f, extra=''):
    return f'<rect x="{px(x+w):.1f}" y="{py(y):.1f}" width="{w*S:.1f}" height="{h*S:.1f}" fill="{f}" {extra}/>'

def linea(pts, col, w, extra=''):
    return f'<path d="M' + ' L'.join(f'{px(a):.1f} {py(b):.1f}' for a, b in pts) + f'" fill="none" stroke="{col}" stroke-width="{w}" {extra}/>'

def testo(x, y, t, sz=15, col=INK, extra='text-anchor="middle"'):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{sz}" font-weight="bold" fill="{col}" {extra}>{t}</text>'

def sasso(x, y):
    a, b = px(x+1), py(y)
    return (f'<path d="M{a+3} {b+22} L{a+6} {b+8} L{a+15} {b+3} L{a+24} {b+10} L{a+25} {b+23} L{a+14} {b+26} Z" fill="#6f6a60" stroke="{INK}" stroke-width="2"/>'
            f'<path d="M{a+6} {b+8} L{a+14} {b+13} L{a+24} {b+10} M{a+14} {b+13} L{a+14} {b+26}" fill="none" stroke="#b9b3a5" stroke-width="1.5"/>')

def worg(x, y):
    return (f'<g transform="translate({px(x+.5):.1f},{py(y+.5):.1f})"><rect x="-10" y="-10" width="20" height="20" transform="rotate(45)" fill="{ROSSO}" stroke="{CARTA}" stroke-width="2"/>'
            f'<path d="M-7 -6 L-2 -2 L2 -2 L7 -6 L6 2 L0 8 L-6 2 Z" fill="{CARTA}"/></g>')

def ic(nome, col=CARTA):
    L = f'fill="none" stroke="{col}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    return {
     'equilibrio': f'<circle cx="0" cy="-7" r="2.6" fill="{col}"/><path d="M0 -4 L0 2 M-9 -3 L0 -1 L9 -5 M0 2 L-3 8 M0 2 L4 8" {L}/><path d="M-10 9.5 L10 9.5" {L}/>',
    }[nome]

def badge(x, y, nome, testo, fondo=INK):
    """Pastiglia: icona + poche cifre, centrata in (x, y) px."""
    w = 40 + 11 * len(testo)
    return (f'<g transform="translate({x-w/2:.1f},{y:.1f})"><rect x="0" y="-15" width="{w:.1f}" height="30" rx="15" fill="{fondo}" stroke="{CARTA}" stroke-width="2"/>'
            f'<g transform="translate(16,0)">{ic(nome)}</g><text x="29" y="6" font-size="17" font-weight="bold" fill="{CARTA}">{testo}</text></g>')

def porta(x, y, testo):
    w = 40 + 10.2 * len(testo)
    return (f'<g transform="translate({x:.1f},{y:.1f})"><rect x="0" y="-13" width="{w:.1f}" height="26" rx="4" fill="{BLU}" stroke="{CARTA}" stroke-width="2"/>'
            f'<path d="M14 7 L14 -7 M8 -1 L14 -8 L20 -1" fill="none" stroke="{CARTA}" stroke-width="3" stroke-linecap="round"/>'
            f'<text x="27" y="5.5" font-size="15" font-weight="bold" fill="{CARTA}">{testo}</text></g>')


# ---- geometria del sentiero: colonne e righe dall’alto, ogni foglio entra ed esce a x=10
def _arco(p0,p1,lato,n=24):
    """Semicerchio da p0 a p1; lato=+1 gonfia verso x crescente, -1 verso x calante."""
    cx,cy=(p0[0]+p1[0])/2,(p0[1]+p1[1])/2
    r=math.dist(p0,p1)/2
    a0=math.atan2(p0[1]-cy,p0[0]-cx); a1=a0+math.pi
    pts=[(cx+r*math.cos(a0+(a1-a0)*k/n),cy+r*math.sin(a0+(a1-a0)*k/n)) for k in range(n+1)]
    if (pts[n//2][0]-cx)*lato<0:
        pts=[(cx+r*math.cos(a0-math.pi*k/n),cy+r*math.sin(a0-math.pi*k/n)) for k in range(n+1)]
    return pts
def _via(seq):
    """seq: punti (x,y) e archi ('A',lato) fra il punto prima e quello dopo."""
    out=[seq[0]]; i=1
    while i<len(seq):
        if seq[i][0]=='A':
            out+=_arco(out[-1],seq[i+1],seq[i][1])[1:]; i+=2
        else: out.append(seq[i]); i+=1
    fit=[out[0]]
    for p,q in zip(out,out[1:]):
        m=max(1,int(math.dist(p,q)/.12))
        fit+=[(p[0]+(q[0]-p[0])*k/m,p[1]+(q[1]-p[1])*k/m) for k in range(1,m+1)]
    for _ in range(3):
        fit=[fit[i] if i<9 or i>len(fit)-10 else (sum(p[0] for p in fit[i-8:i+9])/17,sum(p[1] for p in fit[i-8:i+9])/17) for i in range(len(fit))]
    return fit
# rami quasi orizzontali: x grande = ovest (vuoto), x piccolo = est (parete)
_SEQ={
 1:[(10,25),(12.5,23),('A',1),(12.5,18.5),(3.5,9),('A',-1),(3.5,4.5),(10,1.5),(10,0)],
 2:[(10,25),(13,23.5),('A',1),(13,19),(6.5,17.3),('A',-1),(6.5,12.8),(13,11),('A',1),(13,6.5),(9.5,4.5),(10,1.5),(10,0)],
 3:[(10,25),(12,23.5),('A',1),(12,19.5),(8.5,18),(8.5,10.5),(12,9.7),('A',1),(12,6.5),(8,5.9),('A',-1),(8,3),(10,1.3),(10,0)],
 4:[(10,25),(11,24.4),('A',1),(11,20.8),(8,20),('A',-1),(8,16.4),(11,15.6),('A',1),(11,12),(8,11.2),('A',-1),(8,7.6),(10,5.5),(10,0)],
}
_SCALA={1: 1.142, 2: 0.515, 3: 0.607, 4: 0.492}
_VIE = {n: _via([p if p[0] == 'A' else (10 + (p[0] - 10) * _SCALA[n], p[1]) for p in s]) for n, s in _SEQ.items()}
geo = SimpleNamespace(SEQ=_SEQ, SCALA=_SCALA, VIE=_VIE)
SPOSTA = 1.5                      # la strada sta più a ovest: a est resta roccia per i ripari
def _sp(c):
    L = [0]
    for p, q in zip(c, c[1:]): L.append(L[-1] + math.dist(p, q))
    out = []
    for (x, y), l in zip(c, L):
        t = min(1.0, l/3.0, (L[-1]-l)/2.0)   # entrata e uscita restano in J-K
        out.append((x + SPOSTA*max(0.0, t), y))
    return out
VIE = {n: _sp(c) for n, c in geo.VIE.items()}
CURVE = VIE
RIFUGI = {1: dict(N=14, F=11, S=20.7, A=3), 2: dict(N=21, F=15, S=9.6, A=3),
          3: dict(N=21.5, F=6, S=2.3, A=23.8), 4: dict(N=18.2, F=13.8, S=9.4, A=22.6)}

def archi(n):
    """I gomiti del foglio: (centro, raggio, lato) con lato +1 = curva a ovest, sul vuoto."""
    seq = geo.SEQ[n]; out = []
    f = lambda p: (10+(p[0]-10)*geo.SCALA[n]+SPOSTA, p[1])
    for i, p in enumerate(seq):
        if p[0] == 'A':
            a, b = f(seq[i-1]), f(seq[i+1])
            out.append((((a[0]+b[0])/2, (a[1]+b[1])/2), math.dist(a, b)/2, p[1]))
    return out

def normale(c, i, lato):
    """Normale unitaria in c[i] verso valle (lato=+1) o a monte (lato=-1)."""
    a, b = c[max(0, i-3)], c[min(len(c)-1, i+3)]
    dx, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dy) or 1
    nx, ny = -dy/l, dx/l
    x, y = c[i]
    for (cx, cy), r, verso in ARCHI_ATT:
        if abs(math.hypot(x-cx, y-cy)-r) < .25 and (x-cx)*verso > 0:
            ox, oy = (x-cx)/r, (y-cy)/r
            v = (ox, oy) if verso > 0 else (-ox, -oy)
            return (v[0]*lato, v[1]*lato)
    if ny < 0 or (ny == 0 and nx < 0): nx, ny = -nx, -ny
    return (nx*lato, ny*lato)

def bordo_via(c, lato, scarto=1.02):
    return [(p[0]+normale(c, i, lato)[0]*scarto, p[1]+normale(c, i, lato)[1]*scarto) for i, p in enumerate(c)]

def lato_parete(c, i):
    """Normale verso la parete: a est, cioè x dei dati calante (il foglio è specchiato)."""
    nx, ny = normale(c, i, 1)
    return (nx, ny) if nx < 0 else (-nx, -ny)

def cengia(n):
    """Fascia di roccia 3-5 m sotto il ciglio, sul lato del vuoto, sotto i tratti dritti e le curve a est."""
    c = CURVE[n]; pezzi = [[]]
    for i, (x, y) in enumerate(c):
        ovest_curva = any(v > 0 and abs(math.hypot(x-cx, y-cy)-r) < .25 and (x-cx)*v > 0 for (cx, cy), r, v in ARCHI_ATT)
        ex, ey = lato_parete(c, i); p = (x-ex*1.55, y-ey*1.55)
        fuori = ovest_curva or (n == 3 and 10.5 <= y <= 15.5) or any(math.dist(p, q) < 1.15 for q in c[::3])
        if fuori or (pezzi[-1] and math.dist(p, pezzi[-1][-1]) > .45): pezzi.append([])
        if not fuori: pezzi[-1].append(p)
    return [f'<path d="{d(t)}" fill="none" stroke="#3f382e" stroke-width="{.95*S:.0f}" stroke-linejoin="round"/>'
            f'<path d="{d(t)}" fill="none" stroke="#c3ad84" stroke-width="{.95*S-5:.0f}" stroke-linejoin="round"/>'
            f'<path d="{d(t)}" fill="none" stroke="#6b5a3e" stroke-width="3" stroke-dasharray="2 9"/>' for t in pezzi if len(t) > 4]

def xa(n, riga):
    return min(CURVE[n], key=lambda p: abs(p[1]-riga))[0]

def quota(n, riga):
    c = CURVE[n]; L = [0]
    for p, q in zip(c, c[1:]): L.append(L[-1] + math.dist(p, q))
    i = min(range(len(c)), key=lambda k: abs(c[k][1]-riga))
    return 15*(n-1) + 15*L[i]/L[-1]

def d(pts):
    return 'M' + ' L'.join(f'{px(x):.1f} {py(y):.1f}' for x, y in pts)


# ---- terreno e cornice
def spezza(t, soglia=.45):
    out = [[t[0]]]
    for p in t[1:]:
        if math.dist(p, out[-1][-1]) > soglia: out.append([])
        out[-1].append(p)
    return [x for x in out if len(x) > 2]

def targa(x, y, a, b):
    return (f'<rect x="{x-25:.1f}" y="{y-21:.1f}" width="50" height="42" rx="7" fill="{ROSSO}" stroke="{CARTA}" stroke-width="2"/>'
            + testo(x, y-3, a, 16, CARTA) + testo(x, y+15, b, 16, CARTA))

def macchia(cx, cy, rx, ry, rnd, k=18, j=.28):
    return [(cx+rx*math.cos(t/k*2*math.pi)*rnd.uniform(1-j, 1+j), cy+ry*math.sin(t/k*2*math.pi)*rnd.uniform(1-j, 1+j)) for t in range(k)]

SPERONI = {4: [(11.75, 9.0, 1.0)]}

def terreno(n):
    c = CURVE[n]; rnd = random.Random(n); o = []
    o.append('<defs><linearGradient id="vuoto" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#2c2a30"/><stop offset="1" stop-color="#050508"/></linearGradient></defs>')
    o.append(rect(0, 0, W, H, 'url(#vuoto)'))
    global ARCHI_ATT
    ARCHI_ATT = archi(n)
    env = []
    for k in range(0, 101):
        r = k/4
        env.append((max(p[0] for p in c if abs(p[1]-r) <= 2.6) + 1.3, r))
    for k in range(50):
        y = rnd.uniform(0, 24); x = max(p[0] for p in c if abs(p[1]-y) <= 2.6) + rnd.uniform(1.8, 6)
        if x < 19.3: o.append(linea([(x, y), (x+.25, y+rnd.uniform(.7, 1.8))], '#8b8577', 1.5, 'opacity=".35"'))
    o.append(f'<path d="{d(env)} L{px(0)} {py(25)} L{px(0)} {py(0)} Z" fill="#8a7a63"/>')
    for _ in range(520):
        y = rnd.uniform(.1, 24.6); lim = max(p[0] for p in c if abs(p[1]-y) <= 2.6) + .6
        x = rnd.uniform(0, max(.6, lim))
        if min((x-a)**2+(y-b)**2 for a, b in c[::4]) > 2.6:
            o.append(f'<path d="M{px(x):.0f} {py(y):.0f} l{rnd.randint(5,11)} {rnd.randint(-5,5)} l{rnd.randint(3,7)} {rnd.randint(3,8)}" fill="none" stroke="#5a4c3a" stroke-width="1.6" opacity=".55"/>')
    R = RIFUGI[n]
    # spiazzo col masso (5 quadretti dentro la parete) e fenditura (5 quadretti, stretta), poi la nicchia
    y = R['S']; x = xa(n, y)
    sp = macchia(x-4.1, y, 3.0, 1.55, rnd)                      # spiazzo: erba e pietre, bordo irregolare
    o.append(f'<path d="{d(sp)} Z" fill="#76784a" stroke="#3c3d22" stroke-width="2" stroke-dasharray="3 3"/>')
    for _ in range(26):
        gx, gy = x-4.1+rnd.uniform(-2.3, 2.3), y+rnd.uniform(-1.1, 1.1)
        o.append(f'<path d="M{px(gx)-5:.0f} {py(gy):.0f}l3 -7l2 7l3 -6" fill="none" stroke="#c9cf86" stroke-width="1.6"/>')
    for _ in range(9):
        o.append(f'<circle cx="{px(x-4.1+rnd.uniform(-2.4, 2.4)):.0f}" cy="{py(y+rnd.uniform(-1.2, 1.2)):.0f}" r="{rnd.randint(2,6)}" fill="#9a958a" stroke="{INK}"/>')
    y = R['F']; x = xa(n, y)
    su = [(x-.9-k*.7, y-.5+rnd.uniform(-.3, .15)) for k in range(8)]
    giu = [(a, y+.5+rnd.uniform(-.15, .3)) for a, _ in su]
    o.append(f'<path d="{d(su+giu[::-1])} Z" fill="#0d0a07" stroke="#c3b59a" stroke-width="3" stroke-dasharray="7 4" stroke-linejoin="miter"/>')
    for a, b in su+giu:
        o.append(f'<path d="M{px(a):.0f} {py(b):.0f}l{rnd.randint(-6,6)} {rnd.randint(-7,-2)}l{rnd.randint(3,8)} {rnd.randint(2,8)}z" fill="#b8ab92" stroke="{INK}"/>')
    # cengia: 2 quadretti = 3 m
    for (cx, cy), r, verso in ARCHI_ATT:           # piazzole: lì il carretto gira
        o.append(f'<circle cx="{px(cx+verso*r):.1f}" cy="{py(cy):.1f}" r="{1.55*S:.1f}" fill="#e3c99c" stroke="#6d5836" stroke-width="3"/>')
    o.append(f'<path d="{d(c)}" fill="none" stroke="#6d5836" stroke-width="{2*S+5}" stroke-linejoin="round"/>')
    o.append(f'<path d="{d(c)}" fill="none" stroke="#e3c99c" stroke-width="{2*S}" stroke-linejoin="round"/>')
    for (cx, cy), r, verso in ARCHI_ATT:
        o.append(f'<circle cx="{px(cx+verso*r):.1f}" cy="{py(cy):.1f}" r="{1.35*S:.1f}" fill="#e3c99c"/>')
    y = R['N']; x = xa(n, y)
    xn = x-1.7
    for (cx, cy), r, verso in ARCHI_ATT:                       # nel gomito a est la nicchia sta oltre la piazzola
        if verso < 0 and abs(cy-y) < 1.6: xn = min(xn, cx-r-2.3)
    nx_, ny_ = px(xn), py(y)
    o.append(f'<path d="M{nx_-22:.0f} {ny_+22:.0f}v-24a22 22 0 0 1 44 0v24z" fill="#120d09" stroke="#cfc2a6" stroke-width="6"/>')
    muro = [(p[0]+lato_parete(c, i)[0]*1.12, p[1]+lato_parete(c, i)[1]*1.12) for i, p in enumerate(c)]                  # muretto a secco a monte, rotto ai ripari
    pezzo = []
    for i, p in enumerate(muro):
        fuori = all(abs(c[i][1]-RIFUGI[n][k]) > 1.3 for k in 'NFS') and not (n == 3 and 10.5 <= c[i][1] <= 15.5)
        salto = bool(pezzo) and math.dist(p, pezzo[-1]) > .45
        if fuori and not salto: pezzo.append(p)
        if (not fuori or salto or i == len(muro)-1) and len(pezzo) > 2:
            o.append(f'<path d="{d(pezzo)}" fill="none" stroke="#3f382e" stroke-width="8" stroke-linejoin="round"/>'
                     f'<path d="{d(pezzo)}" fill="none" stroke="#b9b09c" stroke-width="5" stroke-dasharray="8 3"/>')
        if not fuori or salto: pezzo = []
    for _ in range(160):
        k = rnd.randrange(len(c)); x, y = c[k]
        o.append(f'<circle cx="{px(x+rnd.uniform(-.7,.7)):.0f}" cy="{py(y+rnd.uniform(-.3,.3)):.0f}" r="{rnd.uniform(1,2.4):.1f}" fill="#8d744c" opacity=".7"/>')
    if n == 3:                                                  # canalone e ponte 3 x 6 m
        o.append(rect(0, 11, 20, 4, '#0c0b10'))
        o.append(linea([(0, 11), (20, 11)], '#000', 5) + linea([(0, 15), (20, 15)], '#000', 5))
        xp = xa(3, 13)
        o.append(rect(xp-1, 11, 2, 4, '#cdbfa6', f'stroke="{INK}" stroke-width="3"'))
        for k in range(1, 4): o.append(linea([(xp-.9, 11+k), (xp+.9, 11+k)], '#8d744c', 2))
    for (cx, cy), r, verso in ARCHI_ATT:           # riga nera: solo dove sotto c'e' il vuoto
        if verso < 0: continue
        arco_ = [(cx+(r+1.05)*math.cos(t/24*math.pi-math.pi/2), cy+(r+1.05)*math.sin(t/24*math.pi-math.pi/2)) for t in range(25)]
        o.append(f'<path d="{d(arco_)}" fill="none" stroke="#000" stroke-width="7" stroke-linecap="round"/>')
    for u, w, rr in SPERONI.get(n, []):                        # sperone di roccia: copre la vista
        q_ = [(u+rr*math.cos(t*math.pi/4)*(1.0 if t % 2 else .82), w+rr*math.sin(t*math.pi/4)*(1.0 if t % 2 else .82)) for t in range(8)]
        o.append(f'<path d="{d(q_)} Z" fill="#a89c86" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>')
        for a_ in (1, 3, 6):
            o.append(linea([(u, w-rr*.15), q_[a_]], '#5a4c3a', 2.5))
    # massi (spiazzo)
    y = R['S']; x = xa(n, y)
    o.append(sasso(x-6.2, y-.5))
    if n == 2:                                                   # frana: rami di sassi sul tratto
        idx = [i for i, p in enumerate(c) if 15.2 <= p[1] <= 17.2]
        ff = [c[i] for i in idx]
        o.append(f'<path d="{d(ff)}" fill="none" stroke="#98705a" stroke-width="{2*S-6}"/><path d="{d(ff)}" fill="none" stroke="#4a3a28" stroke-width="3" stroke-dasharray="7 5"/>')
        for k in range(46):
            i = idx[rnd.randrange(len(idx))]; nx, ny = normale(c, i, rnd.choice((-1, 1, 1)))
            u = rnd.uniform(.2, 2.0)
            o.append(f'<circle cx="{px(c[i][0]+nx*u):.0f}" cy="{py(c[i][1]+ny*u):.0f}" r="{rnd.randint(3,8)}" fill="#9a958a" stroke="{INK}"/>')
    # griglia sopra tutto
    for i in range(1, W): o.append(linea([(i, 0), (i, H)], '#cfc4ad', .7, 'opacity=".28"'))
    for i in range(1, H): o.append(linea([(0, i), (W, i)], '#cfc4ad', .7, 'opacity=".28"'))
    return ''.join(o)

def salita(n):
    out = ''
    c = CURVE[n]
    for i in range(14, len(c)-8, 30):
        (ax, ay), (bx, by) = c[i-1], c[i+1]
        if n == 3 and 10.5 <= c[i][1] <= 15.5: continue
        if abs(c[i][1] - RIFUGI[n]['A']) < 1.6: continue
        out += (f'<g transform="translate({px(c[i][0]):.0f},{py(c[i][1]):.0f}) rotate({math.degrees(math.atan2(by-ay, ax-bx)):.0f})">'
                f'<path d="M-7 -8 L3 0 L-7 8" fill="none" stroke="#7a3b12" stroke-width="4" stroke-linecap="round"/></g>')
    return out

def vignetta4(n):
    o = ['<g transform="translate(22,-52)">']
    for k in range(1, 5):
        xx = (k-1)*46; att = k == n
        p = 'M' + ' L'.join(f'{xx+4+(W-x)*1.7:.1f} {3+y*1.7:.1f}' for x, y in CURVE[k][::4])
        o.append(f'<rect x="{xx}" y="0" width="42" height="48" rx="3" fill="{INK if att else CARTA}" stroke="{INK}" stroke-width="1.5"/>'
                 f'<path d="{p}" fill="none" stroke="{"#ffd35a" if att else "#8a6a45"}" stroke-width="{2.8 if att else 1.6}"/>' + testo(xx+21, 64, str(k), 15))
    o.append(testo((n-1)*46+21, -4, 'SEI QUI', 12))
    return ''.join(o) + '</g>'

def sezione(y0, n):
    """La sezione di lato: perché chi cade arriva in fondo."""
    q = f'+{15*(n-1)}/+{15*n} m'
    return (f'<g transform="translate(22,{y0})">' + testo(0, 12, 'DI LATO (guardando a nord)', 14, INK, '')
            + '<g transform="translate(172,0) scale(-1,1)">'
            + f'<path d="M0 24 L130 24 L130 62 L96 62 L96 70 L150 70 L150 80 L130 80 Q112 96 118 124 L0 124 Z" fill="#8a7a63" stroke="{INK}" stroke-width="2"/>'
            + f'<path d="M96 62 L150 62 L150 70 L96 70 Z" fill="#e3c99c" stroke="{INK}" stroke-width="2"/>'
            + f'<path d="M118 100 L146 100 L146 108 L117 108 Z" fill="#c3ad84" stroke="{INK}" stroke-width="2"/>'
            + f'<circle cx="123" cy="51" r="4" fill="#2a6fc9"/><path d="M123 55 L123 62" stroke="#2a6fc9" stroke-width="3"/>'
            + f'<path d="M166 66 L166 122 M160 112 L166 123 L172 112" fill="none" stroke="{ROSSO}" stroke-width="3"/>'
            + '</g>' + testo(186, 60, 'strada 3 m, a quota ' + q, 14, INK, '')
            + testo(186, 82, 'a est la parete sale', 14, INK, '')
            + testo(186, 104, 'sotto i tratti dritti: cengia di roccia, 3-5 m', 14, INK, '')
            + testo(186, 124, 'sotto le curve a ovest: la piana (0 m)', 14, INK, '') + '</g>')


# ---- disegni del progetto, griglia 48x48
GLIFI_PROPRI = {
 'nicchia': '<rect x="4" y="6" width="40" height="36" fill="{c}"/><path d="M15 42 L15 24 Q24 12 33 24 L33 42 Z" fill="{i}"/>',
 'fenditura': '<rect x="4" y="6" width="40" height="36" fill="{c}"/><path d="M22 6 L26 16 L20 24 L29 34 L25 42" fill="none" stroke="{i}" stroke-width="3.5" stroke-linejoin="round"/>',
}

# ---- game-icons.net, CC BY 3.0: falling (sbed), wind-slap e wolf-head (Lorc)
GLIFI_GAME_ICONS = {
 'raffica': '<path fill="currentColor" d="M164.672 15.316c-4.24-.02-8.52-.008-12.848.032c356.973 34.267 149.668 296.606-133.02 225.675v29.272c208.715 52.028 406.9-83.077 335.225-186.316c74.252 54.5 10.927 228.767-217.44 261.272c80.052-17.795 151.75-58.013 188.793-112.78v-.003c-76.777 75.27-199.896 99.73-306.61 83.514v38.547l.03.003v29.983c103.604 17.95 230.47-10.83 317.05-98.192c-64.335 91.95-198.984 149.52-317.05 142.64v62.942C398.408 491.783 590.073 234.433 449.346 98c90.898 155.644-119.865 338.862-308.12 339.258C392.92 399.278 523.24 116.29 322.532 33.352c-43.685-11.26-96.104-17.76-157.86-18.036"/>',
 'caduta': '<path fill="currentColor" d="M221.313 16a23.682 23.695 0 0 0-23.688 23.688v106.406a23.682 23.695 0 0 0 2.156 9.72a23.682 23.695 0 0 0 3.157 13.81l41.75 71.626l-79 55.438l6.094-48.625a23.682 23.695 0 0 0-8.186-20.97l-66.28-81.937a23.682 23.695 0 0 0-33.314-3.5l-9.188 7.438a23.682 23.695 0 0 0-3.53 33.344l59.78 73.906l-11.25 89.937a23.682 23.695 0 0 0 12.47 23.876l37.468 53.47a23.695 23.682 1.57 0 0 2.344 2.812a23.682 23.695 0 0 0 13.594 20.062L262 491.53a23.682 23.695 0 0 0 9.97 2.22a23.682 23.695 0 0 0 23.53-2.063l87.156-60.937a23.682 23.695 0 0 0 5.844-33l-6.78-9.688a23.682 23.695 0 0 0-32.97-5.875l-72.406 50.657l-59.063-27.625l120.595-84.626a23.695 23.682 1.57 0 0 5.53-5.5a23.682 23.695 0 0 0 14.626-13.594l37.22-91.53l87.813-44.845a23.694 23.682 1.18 0 0 10.312-31.875L488 122.687a23.694 23.682 1.18 0 0-31.875-10.343l-94.688 48.375a23.694 23.682 1.18 0 0-9.843 9.436a23.682 23.695 0 0 0-8.344 10.47l-27.375 67.31l-5.22-7.436a23.682 23.695 0 0 0-3-8.844l-50.81-87.094V39.688A23.682 23.695 0 0 0 233.154 16h-11.843zM77.75 376A59.994 60 0 0 0 16 436a59.994 60 0 1 0 120 0a59.994 60 0 0 0-58.25-60"/>',
 'pattuglia': '<path fill="currentColor" d="M179.3 38.94C154.7 77.7 142.7 139.7 168.4 185.9l-16.3 9.2c-6.7-11.9-11.2-24.4-13.9-37.2c-34.5-6.3-69.42-7.5-104.98-2.1c34.07 10.1 52.77 23.7 76.68 46.7c-26.82 9.7-60.25 30.2-92.93 70.2c35.47-8.8 64.83-11.5 89.43-6.3c-36.94 22.5-64.06 56.1-88.34 114.1c35.9-17.2 64.89-18.8 102.94-18.8c-23.07 32.7-35.27 77.2-36.31 112.8c24.51-26 57.61-60.2 87.21-79c3 29.9 15 58.3 35.9 85.3c-.2-43.9 10.3-88.3 31.6-133.4c-18.8 9-32.4 18.1-49.9 29.3c6.2-27.9 12.4-55.8 18.7-83.7c-23.3 2.4-39 10-60.5 18.5c16.3-33.1 32.7-66.1 49.1-99.2l16.8 8.3l-28.4 57.4c18.4-4.4 28.7-4.1 45.7-1.3c-4.5 20.4-9 40.7-13.6 61c65.3-36.2 148.3-45.9 226.7-50c7.6-12.9 13.8-24.2 18.8-34.8l-6.3-24.4l-24.4 30.8l-7.8-27.5l-22.5 29.2l-7.5-26.1l-23.9 31.5l-7.7-28.2l-23.8 31.4l1.2-41.1l22.6-42.7l7.6 28.3l23.9-31.5l7.6 28.2l23.5-30l6.5 26.9l24.5-30.8l7.8 27.5l24.6-32c2.3-10.8 4.6-22.4 7.4-35.7c-55.5-3.7-106.3 4.8-154 9.8c-38-20.8-80.8-26.8-121.9-18.5c-13.6-29.69-27.2-59.38-40.9-89.06M325.5 158.3c-4.5 14.2-13 18.3-24.7 20.6c-16.1-4.4-28.3-15.5-34.4-30.2c20.4-3.8 42.4 3.4 59.1 9.6"/>',
}


# ---- simboli, legenda e foglio
def _d_A(key):
    return re.search(r' d="([^"]+)"', GLIFI_GAME_ICONS[key]).group(1)

def _wrapA(key):                  # disegno A (game-icons) riportato nella tessera, stesso inchiostro
    return f'<g transform="translate(4,4) scale({40/512:.5f})"><path fill="{{i}}" d="{_d_A(key)}"/></g>'

TESSERA = '<rect x="4" y="4" width="40" height="40" rx="4" fill="{c}"/>'

GLIFI_M = {
 'nicchia': GLIFI_PROPRI['nicchia'],                       # disegno del progetto
 'fenditura': GLIFI_PROPRI['fenditura'],                   # disegno del progetto
 'raffica': TESSERA + _wrapA('raffica'),              # game-icons
 'caduta': TESSERA + _wrapA('caduta'),                # game-icons
 'pattuglia': TESSERA + _wrapA('pattuglia'),          # game-icons
 'eroi': TESSERA + ''.join(f'<circle cx="{x}" cy="{y}" r="7" fill="{{i}}"/><text x="{x}" y="{y+3.5}" font-size="9" font-weight="bold" text-anchor="middle" fill="{{c}}">{l}</text>'
                          for x, y, l in ((16, 16, 'B'), (32, 16, 'H'), (16, 32, 'D'), (32, 32, 'N'))),
}

CONCETTO = {'N': 'nicchia', 'F': 'fenditura', 'S': 'spiazzo', 'A': 'appiglio'}

def glifo_m(key, fondo=INK):
    return GLIFI_M[key].replace('{c}', CARTA).replace('{i}', INK)

def disco_m(cx, cy, key, fondo=INK, r=S):
    """Icona di due quadretti: disco scuro, tessera carta col disegno inchiostro."""
    k = r*1.5/48
    return (f'<g transform="translate({cx:.1f},{cy:.1f})"><circle r="{r}" fill="{fondo}" stroke="{CARTA}" stroke-width="2"/>'
            f'<g transform="translate({-24*k:.2f},{-24*k:.2f}) scale({k:.4f})">{glifo_m(key)}</g></g>')

def pastiglia_m(x, y, key, testo_, fondo=INK):
    """Pillola della mappa (DM): stessa icona in piccolo, centrata in (x, y) px."""
    w = 40 + 11 * len(testo_)
    return (f'<g transform="translate({x-w/2:.1f},{y:.1f})"><rect x="0" y="-15" width="{w:.1f}" height="30" rx="15" fill="{fondo}" stroke="{CARTA}" stroke-width="2"/>'
            f'<g transform="translate(4,-12) scale(0.5)">{glifo_m(key)}</g>'
            f'<text x="29" y="6" font-size="17" font-weight="bold" fill="{CARTA}">{testo_}</text></g>')

def tok(x, y, lettera):
    return (f'<circle cx="{px(x+.5):.1f}" cy="{py(y+.5):.1f}" r="12" fill="#2a6fc9" stroke="{CARTA}" stroke-width="2.5"/>'
            + testo(px(x+.5), py(y+.5)+5, lettera, 14, CARTA))

def punti(n):
    """Per N, F, S, A: (centro disco, riga, punto del fenomeno). Disco sulla parete, a est del punto."""
    res = {}
    for k, r_ in RIFUGI[n].items():
        xa_ = xa(n, r_)
        xp = {'N': xa_-1.6, 'F': xa_-4.8, 'S': xa_-4.4, 'A': xa_+.95}[k]
        xc = max(1.2, xp-2.2) if k != 'A' else max(1.2, xa_-3.5)
        if k == 'N':                                           # nel gomito a est l'icona sta oltre la nicchia
            for (cx, cy), r, verso in archi(n):
                if verso < 0 and abs(cy-r_) < 1.6 and cx-r-2.3 < xa_-1.7: xc = max(1.2, min(xc, cx-r-4.2))
        res[k] = (xc, r_, xp)
    return res

def etichetta(cx, cy, t, big=True):
    w = 62 if big else 50
    return (f'<rect x="{cx-w/2:.1f}" y="{cy-19:.1f}" width="{w}" height="38" rx="8" fill="{CARTA}" stroke="{INK}" stroke-width="3.5"/>'
            + f'<text x="{cx:.1f}" y="{cy+9:.1f}" font-size="26" font-weight="bold" text-anchor="middle" fill="{INK}">{t}</text>')

def sample(key):
    if key == 'massi':
        return (f'<rect x="-16" y="-15" width="32" height="30" fill="#6f6456" stroke="{INK}"/>'
                + ''.join(f'<path d="{p}" fill="#9a958a" stroke="{INK}"/>' for p in ('M-11 -9 l8 -2 l3 6 l-6 4 z', 'M3 -3 l8 1 l-1 7 l-7 -1 z', 'M-9 4 l6 1 l1 6 l-8 0 z')))
    return (f'<rect x="-16" y="-15" width="32" height="30" fill="#0c0b10" stroke="{INK}"/><rect x="-8" y="-15" width="16" height="30" fill="#cdbfa6" stroke="{INK}" stroke-width="2"/>'
            + ''.join(f'<line x1="-7" y1="{y}" x2="7" y2="{y}" stroke="#8d744c" stroke-width="2"/>' for y in (-6, 3)))

def pastiglia_t(x, y, t_, fondo=INK):
    w = 40 + 11 * len(t_)
    return (f'<g transform="translate({x-w/2:.1f},{y:.1f})"><rect x="0" y="-15" width="{w:.1f}" height="30" rx="15" fill="{fondo}" stroke="{CARTA}" stroke-width="2"/>'
            f'<text x="{w/2:.1f}" y="6" font-size="17" font-weight="bold" text-anchor="middle" fill="{CARTA}">{t_}</text></g>')

def icona_punto(xc, riga, xp, sigla=None):
    cx, cy = px(xc), py(riga)
    punta = cy
    if sigla == 'A4': cy -= 2.0*S
    if sigla and sigla[0] == 'S': cy += 1.8*S
    o = f'<path d="M{cx:.1f} {cy:.1f} L{cx-S*1.4:.1f} {punta:.1f} L{px(xp):.1f} {punta:.1f}" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
    if sigla and sigla[0] == 'A': o += f'<circle cx="{px(xp):.1f}" cy="{punta:.1f}" r="10" fill="{CARTA}" stroke="{INK}" stroke-width="5"/>'
    if sigla and sigla[0] in 'SA': o += etichetta(cx, cy, sigla)
    else: o += disco_m(cx, cy, CONCETTO[sigla[0]] if sigla else '')
    if sigla and sigla[0] not in 'SA':
        o += (f'<rect x="{cx-27:.1f}" y="{cy+S-10:.1f}" width="54" height="26" rx="10" fill="{CARTA}" stroke="{INK}" stroke-width="2.5"/>'
              + testo(cx, cy+S+10, sigla, 20, INK))
    return o

def blind_bordo():
    return (f'<rect x="{X}" y="{Y}" width="560" height="700" fill="none" stroke="{INK}" stroke-width="3"/>'
            + ''.join(testo(X+(i+.5)*S, Y-5, chr(65+i), 14) for i in range(W))
            + ''.join(testo(X-4, py(i+.5)+5, f'{i+1:02d}', 14, INK, 'text-anchor="end"') for i in range(H)))

def foglio_m(n, dm):
    o = [terreno(n)] + (cengia(n) if dm else []) + [salita(n)]
    for k, (xc, riga, xp) in punti(n).items():
        o.append(icona_punto(xc, riga, xp, f'{k}{n}'))
    if n == 1:
        o.append(tok(9, 23, 'B') + tok(10, 23, 'H') + tok(9, 24, 'D') + tok(10, 24, 'N'))
    o.append(porta(px(max(1.9, xa(n, 24)-5.6)), py(24.3), 'PARTITE QUI' if n == 1 else f'DAL {n-1}'))
    o.append(porta(px(max(1.9, xa(n, 1)-(3.6 if n == 4 else 3.4))), py(1), f'AL {n+1}' if n < 4 else 'TORRIONE'))
    if n == 4 and dm:
        o.append(linea([(6.6, 3.2), (3.0, 2.8)], INK, 3))
        o.append(disco_m(px(3.0), py(2.8), 'pattuglia'))
    for (cx, cy), r, verso in ARCHI_ATT:
        if verso < 0: continue
        h = 3*round(quota(n, cy)/3) or 3
        x = min(18.4, max(p[0] for p in CURVE[n] if abs(p[1]-cy) <= 2.6)+2.1)
        if dm:
            arco_ = [(cx+(r+1.75)*math.cos(t/20*math.pi-math.pi/2), cy+(r+1.75)*math.sin(t/20*math.pi-math.pi/2)) for t in range(21)]
            o.append(f'<path d="{d(arco_)}" fill="none" stroke="{ROSSO}" stroke-width="9" stroke-linecap="round"/>')
            o.append(targa(px(x), py(cy), f'{h} m', f'{min(20, h//3)}d6'))
        else:
            o.append(f'<rect x="{px(x)-26}" y="{py(cy)-11}" width="52" height="22" rx="4" fill="{CARTA}" stroke="{INK}"/>' + testo(px(x), py(cy)+5, f'+{h} m', 14))
    if n == 3:
        o.append(pastiglia_m(px(15.3), py(13), 'caduta', '36 m: 12d6', ROSSO) if dm else testo(px(14.5), py(13.2), 'CANALONE', 17, CARTA))
        if dm: o.append(badge(px(3.6), py(13), 'equilibrio', 'Equilibrio 12'))
    if dm:
        o.append(f'<path d="{d(CURVE[n])}" fill="none" stroke="{ROSSO}" stroke-width="3.5" stroke-dasharray="9 7"/>')
        if n == 2: o.append(pastiglia_t(px(16.1), py(18.6), 'massi sul tratto'))
        if n == 4:
            for c in (15, 17, 19):
                o.append(f'<g transform="translate({px(c-.5)},{py(4.3)})"><path d="M0 0 L0 62 M-9 48 L0 63 L9 48" fill="none" stroke="#f8fbff" stroke-width="6" stroke-linecap="round"/></g>')
            o.append(pastiglia_m(px(16.5), py(7.5), 'raffica', 'Forza 15'))
            cx, cy = xa(4, 5), 5
            o.append(f'<clipPath id="campo"><rect x="{X}" y="{Y}" width="560" height="700"/></clipPath><g clip-path="url(#campo)"><circle cx="{px(cx)}" cy="{py(cy)}" r="{6*S}" fill="{ROSSO}" fill-opacity=".10" stroke="{ROSSO}" stroke-width="3" stroke-dasharray="8 6"/></g>')
            for yy in (4.2, 5.4, 6.6): o.append(worg(xa(4, yy)-.5, yy-.5))
            o.append(testo(px(max(2.6, xa(4, 5.4)-4.2)), py(4.6), 'partono', 15, CARTA) + testo(px(max(2.6, xa(4, 5.4)-4.2)), py(5.3), 'da qui', 15, CARTA))
    o = [f'<clipPath id="quadro"><rect x="{X}" y="{Y}" width="560" height="700"/></clipPath><g clip-path="url(#quadro)">'] + o + ['</g>']
    bordo = (blind_bordo()
             + testo(326, -16, 'NORD', 20) + testo(326, 766, 'SUD', 20)
             + f'<g transform="translate(590,-34)"><path d="M0 -30 L9 10 L0 3 L-9 10 Z" fill="{ROSSO}" stroke="{INK}"/>' + testo(0, 30, 'N', 17) + '</g>'
             + ''.join(f'<rect x="{46+28*k}" y="774" width="28" height="8" fill="{INK if k % 2 == 0 else CARTA}" stroke="{INK}"/>' for k in range(5))
             + testo(194, 783, '7,5 m (5 quadretti)', 13, INK, ''))
    q = lambda f, extra='': f'<rect x="-15" y="-15" width="30" height="30" fill="{f}" stroke="{INK}"/>{extra}'
    tondo = lambda key, f=INK: f'<g transform="translate(0,0)">{disco_m(0, 0, key, f)}</g>'
    voci = [(q('#e3c99c'), 'Strada di 3 m:|più larga nei gomiti'),
            (q('#8a7a63', '<path d="M-15 0 L15 0" stroke="#b9b09c" stroke-width="7" stroke-dasharray="8 3"/>'), 'Muretto a secco: a monte,|dalla parte della parete'),
            *([(q('#a89c86', '<path d="M-9 6 L-2 -9 L9 3 Z" fill="#a89c86" stroke="#2a2118" stroke-width="3"/>'), 'Sperone di roccia:|copre la vista')] if n == 4 else []),
            (q('#8a7a63', '<path d="M-9 -4 l8 -3 l5 6 M-7 8 l9 -4 l6 5" fill="none" stroke="#3f3428" stroke-width="2"/>'), 'A est: parete'),
            (q('#8a7a63', '<path d="M-15 4 L15 4" stroke="#000" stroke-width="5"/>'), 'Riga nera: ciglio sul vuoto'),
            (q('#17120d'), 'A ovest, oltre la roccia:|il vuoto fino in fondo'),
            (tondo('nicchia'), f'N{n} · nicchia: ci si nasconde'),
            (tondo('fenditura'), f'F{n} · fenditura: ci si entra,|in fondo non vi vedono'),
            (etichetta(0, 0, f'S{n}', False), f'S{n} · spiazzo: riparo|dietro il masso'),
            (etichetta(0, 0, f'A{n}', False), f'A{n} · appiglio: in fondo alla linea|ci si cala sotto il ciglio')]
    if n == 1: voci.append((tondo('eroi'), 'I vostri 4 eroi' if not dm else 'I 4 pregen'))
    if n == 2: voci.append((sample('massi'), 'Ghiaione: i sassi cadono|sulla zona rossiccia'))
    if n == 3: voci.append((sample('ponte'), 'Ponte 3 × 6 m sul canalone:|lastra sopra il vuoto'))
    if not dm: voci.append((f'<rect x="-26" y="-11" width="52" height="22" rx="4" fill="{CARTA}" stroke="{INK}"/>' + testo(0, 5, '+6 m', 13), 'Quota del sentiero|sopra la piana'))
    if dm:
        voci.append((f'<rect x="-16" y="-7" width="32" height="14" fill="#c3ad84" stroke="#3f382e" stroke-width="3"/>', 'Cengia 3-5 m sotto il ciglio:|chi cade si ferma qui'))
        voci.append((f'<path d="M-12 -12 Q16 0 -12 12" fill="none" stroke="{ROSSO}" stroke-width="7"/>', 'Curva sul vuoto: si cade|fino in fondo (dadi accanto)'))
        voci.append((f'<path d="M-15 0 L15 0" stroke="{ROSSO}" stroke-width="4" stroke-dasharray="7 5"/>', 'Giro della pattuglia:|parte dalla cima'))
        voci.append((tondo('pattuglia', ROSSO), 'Pattuglia: 3 goblin su worg|(i rombi: dove partono)'))
        if n == 4: voci.append((tondo('raffica', ROSSO), 'Raffica: vento da nord|forza indicata nella pillola'))
        voci.append((f'<circle r="14" fill="{ROSSO}" fill-opacity=".15" stroke="{ROSSO}" stroke-width="2" stroke-dasharray="4 3"/>', 'Fiuto 9 m; vento da nord:|worg più su 4,5, più giù 18'))
    voci.append(('<path d="M-6 8 L0 -6 L6 8" fill="none" stroke="#7a3b12" stroke-width="4" stroke-linecap="round"/>', 'Si sale da questa parte'))
    L, y0 = [], 797
    righe = (len(voci)+1)//2
    alt = 30 + righe*64 + (320 if dm else 0)
    L.append(f'<rect x="0" y="{y0}" width="652" height="{alt}" fill="{CARTA}"/><line x1="20" y1="{y0+4}" x2="632" y2="{y0+4}" stroke="{INK}" stroke-width="2"/>')
    for k, (dis, t) in enumerate(voci):
        x, y = 22 + (k % 2)*318, y0 + 36 + (k//2)*64
        L.append(f'<g transform="translate({x+26},{y})">{dis}</g>' + ''.join(
            f'<text x="{x+66}" y="{y+1+17*a+(5 if "|" not in t else -1)}" font-size="15" fill="{INK}">{r}</text>' for a, r in enumerate(t.split('|'))))
    if dm:
        pericolo = {1: 'Il worg spinge: Forza contrapposta, +3 (in carica +5); chi è sul bordo esce.',
                    2: 'Massi: Riflessi 15; se fallite, 3d6 e spinti (presa 20).',
                    3: 'Ponte di corsa: Equilibrio 12, di 5 o più si scivola.',
                    4: 'Raffica: Forza 15; di 5 o più, oltre il ciglio: Riflessi 20.'}[n]
        for k, (t, peso) in enumerate(((pericolo, 'bold'), ('Per afferrarsi al ciglio: Riflessi 15 (scivolati), 20 (spinti o colpiti).', ''),
                                       ('Dai tratti dritti si cade sulla cengia: 3-5 m, 1d6.', ''),
                                       ('Chi cade fa rumore: la pattuglia, Ascoltare CD 10.', ''),
                                       ('Fra tornanti ci si vede: coprono sperone, nicchie, fenditure, massi.', ''),
                                       ('Risalire da cengia o appesi: Scalare 15 a round; 5 se uno tiene (Forza 10).', ''))):
            L.append(testo(22, y0 + 40 + righe*64 + 22*k, t, 15, ROSSO if peso else INK, ''))
        if n == 4: L.append(testo(22, y0 + 40 + righe*64 + 134, 'Al preavviso chi si aggrappa alla parete non tira.', 15, ROSSO, ''))
        L.append(sezione(y0 + 194 + righe*64, n))
    Htot = 129 + y0 + alt
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="652" height="{Htot}" viewBox="0 -129 652 {Htot}" font-family="\'EB Garamond\', Georgia, \'DejaVu Serif\', serif">'
           f'<rect x="0" y="-129" width="652" height="{Htot}" fill="#efe4c9"/>'
           + testo(22, -80, f'LA SALITA · FOGLIO {n} DI 4 · da +{15*(n-1)} a +{15*n} m', 19, INK, '')
           + ''.join(o) + bordo + vignetta4(n) + ''.join(L) + '</svg>')
    return svg


def striscia_credito():
    """La fascia del credito: un SVG a parte, messo sotto il foglio senza ridisegnarlo.

    Allungare il viewBox del foglio cambierebbe il ricampionamento di tutta l'immagine.
    """
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="652" height="{ALTEZZA_CREDITO}" viewBox="0 0 652 {ALTEZZA_CREDITO}" '
            'font-family="\'EB Garamond\', Georgia, \'DejaVu Serif\', serif">'
            f'<rect width="652" height="{ALTEZZA_CREDITO}" fill="{CARTA}"/>'
            f'<text x="326" y="12" font-size="11" text-anchor="middle" fill="{INK}">{CREDITO}</text></svg>')


def fogli():
    """(nome senza estensione, SVG) per gli otto fogli, senza la fascia del credito."""
    for n in (1, 2, 3, 4):
        for dm in (False, True):
            yield f'foglio{n}-{"dm" if dm else "giocatori"}', foglio_m(n, dm)


def main(argv=None) -> int:
    argparse.ArgumentParser(description=__doc__.split("\n")[1]).parse_args(argv)
    node = shutil.which("node")
    if not node:
        print("ERRORE: manca node (serve anche il pacchetto playwright)", file=sys.stderr)
        return 1
    with tempfile.TemporaryDirectory() as tmp:
        striscia = Path(tmp) / "credito.svg"
        striscia.write_text(striscia_credito(), encoding="utf-8")
        files = [str(striscia)]
        for nome, svg in fogli():
            f = Path(tmp) / f"{nome}.svg"
            f.write_text(svg, encoding="utf-8")
            files.append(str(f))
        esito = subprocess.run([node, str(RASTER), str(USCITA), *files])
    if esito.returncode:
        print("ERRORE: rasterizzazione fallita (playwright e Chromium installati?)", file=sys.stderr)
        return 1
    print(f"ok: 8 PNG in {USCITA.relative_to(RADICE)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
