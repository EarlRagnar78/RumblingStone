#!/usr/bin/env python3
"""La mappa della rocca per l'assedio (ARC08-18): quattro settori, nello stile delle mappe campali.

Uso: python3 -I genera-rocca.py  ->  mappa-rocca.png, -grigio.png, .pdf in ../uscita/stile-v11/ (o in RS_MAPPE_USCITA).
Numeri da ARC08-18: fronte (§1), PFU dei reparti (§11), tacche e balista (§7, §7-bis), morale (§6).
Solo quello che sanno i giocatori: niente breccia del Muro Est, niente percorsi dell'orda.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stile as s  # noqa: E402

INK, LIGHT = s.INK, s.LIGHT
PIETRA, MURO, ORDA = "#d9d2c3", "#8d8477", "#b9ac84"
FOGLIO = "#fffaf0"


def fondo():
    c = f'<rect x="0" y="96" width="{s.W}" height="658" fill="{s.BANK}"/>'
    c += f'<rect x="0" y="648" width="{s.W}" height="106" fill="{ORDA}"/>'
    c += s.rett(524, 640, 232, 114, s.WATER, INK, 2, 0) + s.rett(596, 648, 88, 106, s.WOOD, INK, 3, 0)   # fossato e ponte
    for y in range(668, 750, 20):
        c += s.linea(600, y, 680, y, "#8a6638", 2)
    c += s.rett(0, 622, 1022, 28, MURO, INK, 3, 0)                                                  # il muro sud
    for x in range(8, 1000, 34):
        c += s.rett(x, 642, 18, 14, MURO, INK, 2, 1)
    for x, w in ((12, 248), (768, 248)):                                                            # le torri
        c += s.rett(x, 600, w, 62, PIETRA, INK, 5, 6)
    for x in (502, 754):                                                                            # i due bastioni del cancello
        c += s.rett(x, 604, 24, 58, PIETRA, INK, 4, 4)
    return c


def settore(x, w, nome, colore, reparti, eroe, ruolo, fronte):
    cx = x + w / 2
    c = s.rett(x, 168, w, 424, "#f4ecd6", INK, 2, 10) + s.banda(x + 8, 176, w - 16, 38, nome, colore, LIGHT, 22)
    for giorno in range(3):                                                                          # tacche, una fila per giorno
        y = 222 + giorno * 29
        c += s.t(cx - 62, y + 18, f"giorno {giorno + 1}", 14, INK, "end", False) + s.tacche(cx - 48, y)
    for i, (icona, pfu, col) in enumerate(reparti):
        rx = cx - 104 + i * 118
        c += s.reparto(rx, 310, col, icona, pfu, 90) + s.restano(rx - 7, 406, 104)
    c += s.eroe(cx, 512, eroe, ruolo)
    largo = 44
    for i in range(fronte):                                                                          # il fronte: un posto per ogni reparto nemico
        ex = cx + (i - (fronte - 1) / 2) * (largo + 16)
        c += s.cerchio(ex, 702, largo / 2, FOGLIO, s.RED, 2) + s.ic("orc-head", ex - 16, 686, 32, s.RED)
    c += s.rett(cx - 42, 729, 84, 22, FOGLIO, INK, 1, 6) + s.t(cx, 746, f"fronte {fronte}", 16, INK)
    return c


def mappa():
    c = fondo()
    c += s.morale_pieno(0, 0) if False else ""
    c += s.t(20, 134, "MORALE", 16, INK, "start")
    for i, v in enumerate(range(-5, 6)):
        x = 100 + i * 40
        c += s.rett(x, 116, 36, 28, FOGLIO, INK, 1, 4) + s.t(x + 18, 136, f"+{v}" if v > 0 else str(v).replace("-", "\u2212"), 14, INK)
    c += s.t(556, 135, "sui dadi dei reparti vale al massimo 2", 14, INK, "start", False)
    c += s.t(964, 137, "GIORNO", 18, INK, "end") + s.t(1010, 164, "il 3° ha 4 round", 13, INK, "start", False)
    for i in range(3):
        c += s.cerchio(996 + i * 46, 130, 18, FOGLIO, INK, 2) + s.t(996 + i * 46, 137, str(i + 1), 19, INK)
    g, v, b = ("guarded-tower", "12", s.BLUE), ("shield", "11", s.BLUE), ("crossbow", "9", s.GREEN)
    c += settore(12, 248, "TORRE OVEST", s.GREEN, [b, b], "dara", "ranger", 2)
    c += settore(264, 248, "LE MURA", s.BLUE, [v, v], "harbek", "chierico", 3)
    c += settore(516, 248, "IL CANCELLO", s.BLUE, [g, g], "yrsa", "portastendardo", 3)
    c += settore(768, 248, "TORRE EST", s.BLUE, [v, v], "nala", "barda", 2)
    c += s.rett(1032, 168, 144, 572, "#f4ecd6", INK, 2, 10) + s.banda(1038, 176, 132, 38, "RISERVA", INK, LIGHT, 20)
    for k, riga in enumerate(("nel cortile,", "dietro le mura:", "entra dove", "un settore cede")):
        c += s.t(1104, 238 + k * 19, riga, 14, INK, "middle", False)
    for i, (icona, pfu, col) in enumerate((b, b, v)):
        c += s.reparto(1063, 340 + i * 122, col, icona, pfu, 82)
    for x in (24, 780):                                                                              # balista sulle torri
        c += s.ic("ballista", x, 604, 52, INK) + s.t(x + 58, 624, "balista d20+10", 14, INK, "start") + s.t(x + 58, 646, "+1 ai vostri dadi", 14, INK, "start")
    return c


def legenda():
    c = f'<rect x="0" y="754" width="{s.W}" height="86" fill="{s.PAPER}"/>' + s.linea(0, 754, s.W, 754, INK, 3)
    c += s.reparto(20, 764, s.BLUE, "shield", "11", 44) + s.t(78, 780, "reparto", 17, INK, "start") + s.t(78, 800, "il numero: i soldati", 16, INK, "start", False)
    c += s.tacche(290, 772) + s.t(382, 780, "tacche: alla terza cede", 17, INK, "start") + s.t(382, 800, "una se l'orda perde meno di 2", 16, INK, "start", False)
    c += s.cerchio(636, 786, 20, FOGLIO, s.RED, 2) + s.ic("orc-head", 621, 771, 30, s.RED)
    c += s.t(664, 780, "fronte", 17, INK, "start") + s.t(664, 800, "reparti dell'orda insieme", 16, INK, "start", False)
    c += s.t(906, 780, "mura intatte: +1 per difendervi", 16, INK, "start") + s.t(906, 800, "al dado bianco, il 1° giorno", 16, INK, "start", False)
    return c + s.t(24, 824, s.CREDITO, 12, INK, "start", False)


if __name__ == "__main__":
    testata = s.testata(vince="nessun punteggio: dopo il 3° giorno si contano brecce, reparti, comandanti, Re e gente",
                        perde="il giorno, se cedono tutti e quattro i settori", rounds=5)
    base = os.path.join(s.USCITA, "mappa-rocca")
    s.esporta(s.pagina(mappa() + testata.replace(">VINCETE<", ">ALLA FINE<") + legenda()), base)
    print("ok", base)
