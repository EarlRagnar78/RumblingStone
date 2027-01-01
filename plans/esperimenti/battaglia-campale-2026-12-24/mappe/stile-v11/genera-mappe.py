#!/usr/bin/env python3
"""Un solo generatore per le mappe di battaglia campale, con un dato per mappa.

Uso: python3 -I genera-mappe.py [ponte|A|B ...]   (senza argomenti: tutte)
Uscite in ../uscita/stile-v11/ (o in RS_MAPPE_USCITA): mappa-ponte, mappa-A-scala, mappa-B-guado: .png, -grigio.png, .pdf
Il ponte (chiave «ponte») esce come la v11: stesse coordinate, stessa testata con i 18 caduti.

Ogni mappa è una lista di elementi (tipo, argomenti) che la libreria stile.py disegna.
I numeri, i nomi, le soglie e le condizioni vengono dai fascicoli (vedi README.md).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stile as s  # noqa: E402

INK, LIGHT = s.INK, s.LIGHT


def disegna(elemento):
    """Traduce un elemento del dato in SVG. Solo primitive di stile.py: nessuna geometria qui."""
    tipo, *a = elemento
    if tipo == "testo":          # x, y, testo, misura, colore, ancora, grassetto
        x, y, txt, size = a[:4]
        col = a[4] if len(a) > 4 else INK
        anc = a[5] if len(a) > 5 else "middle"
        bold = a[6] if len(a) > 6 else True
        return s.t(x, y, txt, size, col, anc, bold)
    if tipo == "banda":          # x, y, w, h, testo, fondo, colore, misura
        return s.banda(*a[:6], *(a[6:8] if len(a) > 6 else (s.LIGHT, 20)))
    if tipo == "briganti":       # cx, cy, r, colore, icona, n, in attesa
        return s.briganti(*a)
    if tipo == "soglie":         # x, y, difesa, assalto
        return s.soglie(*a)
    if tipo == "restano":        # x, y, larghezza
        return s.restano(*a)
    if tipo == "reparto":        # x, y, colore, icona, n
        return s.reparto(*a)
    if tipo == "eroe":           # cx, cy, nome, ruolo
        return s.eroe(*a)
    if tipo == "nota":           # x, y, w, h, [(dy, testo, misura)], freccia
        return s.nota(*a)
    if tipo == "linea":          # x1, y1, x2, y2, colore, spessore
        return s.linea(*a)
    if tipo == "bordo":          # x1, y1, x2, y2: doppia linea del collegamento fra cerchio e reparto
        x1, y1, x2, y2 = a
        return s.linea(x1, y1, x2, y2, INK, 10) + s.linea(x1, y1, x2, y2, LIGHT, 4)
    if tipo == "casella":        # x, y, testo, larghezza, colore
        x, y, txt, w = a[:4]
        fill = a[4] if len(a) > 4 else "#fffaf0"
        return (s.rett(x - w / 2, y - 22, w, 44, fill, INK, 3, 8)
                + s.t(x, y + 7, txt, 20 if w < 80 else 17, INK))
    if tipo == "slot":           # x, y, nome: posto di un reparto sopra la scala (tratteggiato)
        x, y, nome = a
        return s.rett(x, y, 128, 128, "#fffaf0", INK, 3, 12, tratteggio=True) + s.t(x + 64, y + 24, nome, 16, INK)
    if tipo == "tacche":         # x, y: tre caselle vuote di un settore
        return s.tacche(*a)
    if tipo == "morale":         # x, y: contatore del morale da -5 a +4
        return s.morale(*a)
    if tipo == "gettone":        # cx, cy, testo: segnalino di un eroe senza ritratto
        return s.gettone(*a)
    if tipo == "capitano":       # cx, cy, r: capitano dei mercenari
        return s.capitano(*a)
    if tipo == "figura":         # pezzo già disegnato dalla libreria (SVG grezzo, per i pezzi senza nome)
        return a[0]
    raise ValueError(f"elemento sconosciuto: {tipo}")


# ---------------- i dati delle mappe ----------------

PONTE = {
    "chiave": "ponte",
    "titolo": "Il ponte del Salice",
    "sfondo": "ponte",
    "testata": {"caduti": True,
                "perde": "se dopo 4 round sono meno di 18, o non vi resta un soldato"},
    "elementi": [
        ("testo", 360, 172, "IL PONTE DEL SALICE", 22, INK, "start"),
        ("banda", 484, 232, 220, 30, "TAGLIABORSE", INK, LIGHT, 20),
        # cerchi di Tagliaborse sul ponte, con restano e soglie
        ("briganti", 404, 318, 50, s.RED, "plain-dagger", "11", False),
        ("restano", 466, 288, 108),
        ("soglie", 354, 380, "20", "30"),
        ("bordo", 452, 427, 452, 480),
        ("briganti", 688, 318, 50, s.RED, "plain-dagger", "11", False),
        ("restano", 750, 288, 108),
        ("soglie", 638, 380, "20", "30"),
        ("bordo", 736, 427, 736, 480),
        # Mazzieri in attesa sulla strada
        ("briganti", 910, 168, 46, s.PURP, "mace-head", "10", True),
        ("banda", 984, 106, 184, 36, "MAZZIERI", INK, LIGHT, 21),
        ("soglie", 972, 150, "22", "34"),
        ("restano", 1026, 204, 108),
        ("nota", 606, 118, 240, 62, [(25, "il round dopo, al posto del", 17),
                                     (50, "primo cerchio rosso caduto", 17)], (846, 160, 862, 164)),
        # i nostri reparti
        ("reparto", 388, 478, s.BLUE, "shield", "7"),
        ("reparto", 672, 478, s.GREEN, "crossbow", "5"),
        ("banda", 196, 478, 178, 44, "VETERANI", s.BLUE, LIGHT, 22),
        ("banda", 816, 478, 178, 44, "BALESTRIERI", s.GREEN, LIGHT, 22),
        ("restano", 222, 530, 126),
        ("restano", 842, 530, 126),
        ("eroe", 398, 662, "harbek", "guida"),
        ("eroe", 506, 662, "yrsa", "gesto"),
        ("eroe", 682, 662, "dara", "guida"),
        ("eroe", 790, 662, "nala", "gesto"),
        ("testo", 452, 672, "&#8644;", 30),
        ("testo", 736, 672, "&#8644;", 30),
        ("nota", 200, 634, 140, 66, [(21, "guida e gesto", 15), (39, "si scambiano", 15),
                                     (57, "a ogni round", 15)], None),
    ],
}

def _scala_figure():
    """Pezzi disegnati a mano per la scala: famiglia e mulo in cima, carro-free."""
    # il mulo intero: sagoma «donkey» di Twemoji (CC BY 4.0), tinta d'inchiostro; gli zoccoli sul bordo (y = 396)
    with open(os.path.join(HERE, "mulo-twemoji.svgpart"), encoding="utf-8") as fh:
        corpo = fh.read()
    mulo = f'<g transform="translate(902 293) scale(3.1)">{corpo}</g>'
    # in piedi sul bordo della roccia (y = 560)
    return (s.ic("person", 1070, 321, 76, INK) + s.ic("person", 1116, 321, 76, INK) + mulo
            + s.t(1131, 308, "la famiglia", 14, INK, "middle", False)
            + s.t(958, 290, "il mulo", 14, INK, "middle", False))


SCALA = {
    "chiave": "A",
    "titolo": "La scala nella roccia",
    "sfondo": "scala",
    "testata": {"vince": "alla fine del 4° round i briganti non sono in cima; subito, se cadono i tre cerchi",
                "perde": "se alla fine di un round i briganti sono in cima"},
    "elementi": [
        ("testo", 40, 186, "LA SCALA NELLA ROCCIA", 22, INK, "start"),
        ("testo", 40, 212, "in cima: la famiglia e il mulo", 15, INK, "start", False),
        ("testo", 40, 232, "DAVANTI e DIETRO: potete cambiare a ogni round", 15, INK, "start", False),
        ("testo", 40, 252, "davanti anche il round prima: -6 ai due dadi", 15, INK, "start", False),
        ("banda", 90, 272, 178, 40, "VETERANI", s.BLUE, LIGHT, 20),
        ("restano", 116, 320, 126),
        ("banda", 300, 272, 178, 40, "BALESTRIERI", s.GREEN, LIGHT, 20),
        ("restano", 326, 320, 126),
        ("figura", _scala_figure()),
        # i due reparti già in cima alla scala: DIETRO sopra, DAVANTI all'imbocco
        ("reparto", 566, 130, s.GREEN, "crossbow", "5"),
        ("reparto", 566, 270, s.BLUE, "shield", "7"),
        ("testo", 700, 150, "DIETRO", 15, INK, "start"),
        ("testo", 700, 290, "DAVANTI", 15, INK, "start"),
        ("testo", 536, 296, "&#8645;", 34),
        # i gradini: CIMA in alto, poi tre gradini, la pedata e l'alzata
        ("testo", 630, 433, "CIMA: perdete", 15, INK, "middle"),
        ("testo", 630, 489, "GRADINO 3", 15, INK, "middle"),
        ("testo", 630, 545, "GRADINO 2", 15, INK, "middle"),
        ("testo", 630, 601, "GRADINO 1", 15, INK, "middle"),
        # i briganti in fila sotto la scala, nell'ordine di arrivo 1, 2, 3
        ("testo", 112, 658, "1: sul fondo", 17, INK, "middle"),
        ("briganti", 56, 690, 28, s.RED, "plain-dagger", "11", False),
        ("soglie", 94, 668, "20", "30"),
        ("restano", 298, 668, 110),
        ("testo", 492, 658, "2: aspetta", 17, INK, "middle"),
        ("briganti", 436, 690, 28, s.RED, "plain-dagger", "11", False),
        ("soglie", 474, 668, "20", "30"),
        ("restano", 678, 668, 110),
        ("testo", 872, 658, "3: aspetta", 17, INK, "middle"),
        ("briganti", 816, 690, 28, s.PURP, "mace-head", "10", False),
        ("soglie", 854, 668, "22", "34"),
        ("restano", 1054, 668, 110),
        # eroi: ciascuna coppia con il suo reparto, come al ponte (guida e gesto si scambiano)
        ("eroe", 300, 470, "harbek", "guida"),
        ("eroe", 430, 470, "yrsa", "gesto"),
        ("testo", 365, 482, "&#8644;", 30),
        ("eroe", 830, 470, "dara", "guida"),
        ("eroe", 960, 470, "nala", "gesto"),
        ("testo", 895, 482, "&#8644;", 30),
        ("nota", 1030, 440, 140, 66, [(21, "guida e gesto", 15), (39, "si scambiano", 15),
                                     (57, "a ogni round", 15)], None),
    ],
}

def _guado_figure():
    """Il carro sulla PARTENZA, la freccia dalla partenza al 9, la bandiera sul 9."""
    cart = (s.rett(494, 698, 200, 44, "#fffaf0") + s.t(640, 726, "PARTENZA", 17, INK)
            + s.rett(506, 712, 52, 18, "#8a6f4a", INK, 1.5, 3)
            + s.cerchio(514, 736, 7, INK, INK, 0) + s.cerchio(550, 736, 7, INK, INK, 0)
            + s.linea(558, 716, 566, 702, "#8a6f4a", 4))
    freccia = (s.linea(630, 684, 630, 190, INK, 5)
               + f'<polygon points="619,196 641,196 630,174" fill="{INK}"/>')
    bandiera = (s.linea(648, 170, 648, 100, INK, 3)
                + f'<polygon points="648,100 682,111 648,122" fill="#f0b429" stroke="{INK}" stroke-width="2"/>')
    return cart + freccia + bandiera


GUADO = {
    "chiave": "B",
    "titolo": "Il carro al guado",
    "sfondo": "guado",
    "testata": {"vince": "appena, a fine round, il carro è sulla casella 9",
                "perde": "dopo il 4° round il carro non c'è, o non resta un soldato in nessuno dei due reparti"},
    "elementi": [
        ("testo", 40, 130, "IL CARRO AL GUADO", 22, INK, "start"),
        ("figura", _guado_figure()),
        # la fila del carro: 1-8 nell'acqua, 9 sulla riva lontana
        ("casella", 594, 657, "1", 44),
        ("casella", 594, 594, "2", 44),
        ("casella", 594, 531, "3", 44),
        ("casella", 594, 468, "4", 44),
        ("casella", 594, 405, "5", 44),
        ("casella", 594, 342, "6", 44),
        ("casella", 594, 279, "7", 44),
        ("casella", 594, 216, "8", 44),
        ("casella", 594, 157, "9", 44, "#f0b429"),
        # cerchi dei briganti, e il tratto che li lega al reparto che li affronta
        ("banda", 334, 146, 200, 30, "MAZZIERI", INK, LIGHT, 18),
        ("briganti", 434, 224, 46, s.PURP, "mace-head", "10", False),
        ("bordo", 434, 270, 434, 300),
        ("restano", 248, 206, 124),
        ("soglie", 40, 214, "22", "34"),
        ("banda", 780, 146, 200, 30, "TAGLIABORSE", INK, LIGHT, 18),
        ("briganti", 880, 224, 46, s.RED, "plain-dagger", "11", False),
        ("bordo", 880, 270, 880, 300),
        ("restano", 950, 176, 124),
        ("soglie", 950, 244, "20", "30"),
        # reparti e restano
        ("reparto", 370, 300, s.BLUE, "shield", "7"),
        ("banda", 170, 300, 178, 44, "VETERANI", s.BLUE, LIGHT, 20),
        ("restano", 196, 354, 124),
        ("reparto", 820, 300, s.GREEN, "crossbow", "5"),
        ("banda", 960, 300, 178, 44, "BALESTRIERI", s.GREEN, LIGHT, 20),
        ("restano", 986, 354, 124),
        # eroi sotto il loro reparto: guida sopra, gesto sotto
        ("eroe", 434, 478, "harbek", "guida"),
        ("eroe", 434, 606, "yrsa", "gesto"),
        ("eroe", 884, 478, "dara", "guida"),
        ("eroe", 884, 606, "nala", "gesto"),
        ("nota", 200, 634, 140, 66, [(21, "guida e gesto", 15), (39, "si scambiano", 15),
                                     (57, "a ogni round", 15)], None),
    ],
}

def colonna(cx, nome, colore, icona, eroe, ruolo):
    """Un reparto della battaglia media: cerchio dei Fanti con la sua casella, soglie, targa, restano, quadrato, eroe."""
    return [
        ("briganti", cx, 272, 44, s.RED, "spears", "11", False),
        ("restano", cx + 52, 240, 96),
        ("soglie", cx - 98, 326, "20", "30"),
        ("banda", cx - 89, 384, 178, 36, nome, colore, s.LIGHT, 20),
        ("restano", cx - 62, 428, 124),
        ("reparto", cx - 50, 500, colore, icona, "6", 100),
        ("eroe", cx, 652, eroe, ruolo),
    ]


# Battaglia media, «Il mulino e il granaio»: sei round, due settori, tacche, morale, capitano (ARC08-08/09).
MULINO = {
    "chiave": "M",
    "titolo": "Il mulino e il granaio",
    "sfondo": "mulino",
    "testata": {"vince": "alla fine del 6° round mulino e granaio sono vostri; con uno solo, mezza vittoria",
                "perde": "se cadono tutti e due i settori", "rounds": 6},
    "elementi": (
        [("morale", 384, 132),
         ("banda", 50, 186, 180, 30, "IL MULINO", INK, LIGHT, 18),
         ("tacche", 244, 190),
         ("testo", 338, 206, "alla terza, il settore cade", 12, INK, "start", False),
         ("banda", 708, 186, 180, 30, "IL GRANAIO", INK, LIGHT, 18),
         ("tacche", 902, 190),
         ("testo", 996, 206, "alla terza, il settore cade", 12, INK, "start", False),
         ("capitano", 597, 262, 34),
         ("testo", 597, 318, "capitano", 13, INK),
         ("testo", 597, 333, "quando lo dice il DM", 11, INK, "middle", False),
         ("nota", 539, 352, 116, 176,
          [(22, "SEQUENZA", 12), (46, "1 DM parla", 12), (66, "2 Parlatene", 12),
           (86, "3 Dite, scrivete", 12), (106, "4 I gesti", 12), (126, "5 Dadi rossi", 12),
           (146, "6 Dadi bianchi", 12), (166, "7 Il conto", 12)], None),
         ("nota", 510, 556, 174, 84,
          [(23, "il round dopo, al posto", 12), (43, "di un cerchio caduto:", 12), (65, "Picchieri, 10", 13)], None)]
        + [("bordo", x, 366, x, 383) for x in (145, 350, 810, 1006)]
        + colonna(145, "GUARDIA", s.BLUE, "guarded-tower", "yrsa", "portastendardo")
        + colonna(350, "VETERANI", s.BLUE, "shield", "nala", "barda")
        + colonna(810, "VETERANI", s.BLUE, "shield", "harbek", "chierico")
        + colonna(1006, "BALESTRIERI", s.GREEN, "crossbow", "dara", "ranger")
    ),
}

# Battaglia media, «Il duello»: griglia 18 x 10, capitano Scorzanera (ARC08-09 §4, geometria da genera-duello.py).
DUELLO = {
    "chiave": "D",
    "titolo": "Il duello",
    "sfondo": "duello",
    "testata": {"vince": "Scorzanera cade, con le armi o con suggestione",
                "perde": "se vince lui, o finiscono i quattro giri", "rounds": 4, "etichetta": "GIRO"},
    "elementi": [
        ("testo", 90, 122, "IL DUELLO: l\u2019aia fra il mulino e la strada", 18, INK, "start"),
        ("gettone", s.cella_x(2), s.cella_y(6), "eroe"),
        ("gettone", s.cella_x(2), s.cella_y(5), "eroe"),
        ("capitano", s.cella_x(16), s.cella_y(5), 20),
        ("testo", s.cella_x(16) + 26, s.cella_y(5) + 4, "Scorzanera", 12, INK, "start"),
    ],
}

MAPPE = [PONTE, SCALA, GUADO, MULINO, DUELLO]


def genera(mappa):
    corpo = s.SFONDI[mappa["sfondo"]]() + s.testata(**mappa["testata"]) + "".join(
        disegna(e) for e in mappa["elementi"]) + (s.legenda_duello() if mappa["chiave"] == "D" else s.legenda(mappa["chiave"] == "M", s.CREDITO + "; mulo: Twemoji, CC BY 4.0" if mappa["chiave"] == "A" else None))
    nomi = {"ponte": "mappa-ponte", "A": "mappa-A-scala", "B": "mappa-B-guado",
            "M": "mappa-mulino-granaio", "D": "mappa-duello"}
    base = os.path.join(s.USCITA, nomi[mappa["chiave"]])
    s.esporta(s.pagina(corpo), base)
    return base


if __name__ == "__main__":
    scelte = sys.argv[1:]
    note = [m["chiave"].lower() for m in MAPPE]
    ignote = [c for c in scelte if c.lower() not in note]
    if ignote:
        sys.exit("mappa sconosciuta: " + ", ".join(ignote) + " (valide: " + " ".join(m["chiave"] for m in MAPPE) + ")")
    for m in MAPPE:
        if scelte and m["chiave"].lower() not in [c.lower() for c in scelte]:
            continue
        print("ok", genera(m))
