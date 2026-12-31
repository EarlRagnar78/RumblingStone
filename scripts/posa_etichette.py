"""Posa delle scritte sulle mappe (R-346): solo geometria, Python puro.

Posizioni candidate di Christensen, Marks e Shieber («An Empirical Study of
Algorithms for Point-Feature Label Placement», ACM TOG 1995): otto posti
attorno all'ancora, poi due anelli lontani con la linea di richiamo. Il costo
somma le sovrapposizioni con segnalini, simboli, altre scritte e bordo, gli
incroci dei richiami e la distanza. Prima un giro greedy in ordine fisso, poi
la ricerca locale finché una scritta migliora (al più `_GIRI` giri). Niente
casuale e niente limiti di tempo: stessi dati, stesso disegno.
"""
from dataclasses import dataclass, field
from typing import NamedTuple


class Box(NamedTuple):
    x0: float
    y0: float
    x1: float
    y1: float


class Ostacolo(NamedTuple):
    tipo: str          # "segnalino" | "simbolo" | "rampa" (pesa solo sui gruppi)
    box: Box
    oggetto: bool = False   # incudine, gru, pozzo: un richiamo che lo taglia sembra indicarlo


@dataclass
class Etichetta:
    tipo: str
    testo: str
    ancora: Box                    # ciò che la scritta nomina
    forme: list                    # [(larga, alta)], la prima è quella di partenza
    partenza: tuple                # angolo in alto a sinistra di oggi
    dentro: bool = False           # l'ancora è un'area: la scritta può starci dentro
    dati: dict = field(default_factory=dict, compare=False)


class Posa(NamedTuple):
    box: Box
    forma: int
    richiamo: "tuple | None"       # ((x, y) sull'ancora, (x, y) sulla scritta)
    libera: bool


_TOCCO = 6.0        # px² sotto i quali due riquadri si toccano e basta
_GIRI = 8
_SECCHIO = 56.0
_ANELLI = (30.0, 62.0, 100.0)
_AREA_AMPIA = 140.0
_AREA_ALTA = 140.0
_DURO = {"segnalino": 1000.0, "simbolo": 800.0, "rampa": 800.0}
_SCRITTA, _FUORI = 1200.0, 5000.0
_STACCATA = 4 * _FUORI
_SENZA_RICHIAMO = _FUORI   # chi deve avere la linea la prende, anche coprendo un filo di muro
# un richiamo che passa su una pedina si legge come riferito a lei; una scritta
# su un percorso o una freccia lo interrompe: meglio un posto più lontano
_RICHIAMO_SOPRA = {"segnalino": 80.0, "simbolo": 6.0, "rampa": 0.0}
_RICHIAMO_OGGETTO = 70.0
_SOPRA_UN_TRATTO = 45.0


def area(a: Box, b: Box) -> float:
    largo = min(a.x1, b.x1) - max(a.x0, b.x0)
    alto = min(a.y1, b.y1) - max(a.y0, b.y0)
    return largo * alto if largo > 0 and alto > 0 else 0.0


def _fuori(b: Box, confini: Box) -> bool:
    return b.x0 < confini.x0 - 0.5 or b.y0 < confini.y0 - 0.5 \
        or b.x1 > confini.x1 + 0.5 or b.y1 > confini.y1 + 0.5


def conta(scritte: list, ostacoli: list, confini: "Box | None" = None) -> dict:
    """Coppie sovrapposte: scritta-segnalino, scritta-simbolo, scritta-scritta;
    `fuori`: scritte che escono dalla griglia."""
    esito = {"segnalino": 0, "simbolo": 0, "scritta": 0, "fuori": 0}
    griglia = _Secchi(ostacoli)
    for i, b in enumerate(scritte):
        for o in griglia.vicini(b):
            if area(b, o.box) > _TOCCO:
                if o.tipo in esito:
                    esito[o.tipo] += 1
        esito["scritta"] += sum(area(b, altra) > _TOCCO for altra in scritte[i + 1:])
        if confini and _fuori(b, confini):
            esito["fuori"] += 1
    return esito


class _Secchi:
    """Indice a secchi degli ostacoli, in ordine stabile."""

    def __init__(self, ostacoli: list):
        self.ostacoli = list(ostacoli)
        self.secchi: dict = {}
        for i, o in enumerate(self.ostacoli):
            for chiave in self._chiavi(o.box):
                self.secchi.setdefault(chiave, []).append(i)

    @staticmethod
    def _chiavi(b: Box):
        for x in range(int(b.x0 // _SECCHIO), int(b.x1 // _SECCHIO) + 1):
            for y in range(int(b.y0 // _SECCHIO), int(b.y1 // _SECCHIO) + 1):
                yield x, y

    def vicini(self, b: Box) -> list:
        indici = {i for chiave in self._chiavi(b) for i in self.secchi.get(chiave, ())}
        return [self.ostacoli[i] for i in sorted(indici)]


def taglia(p, q, b: Box) -> bool:
    """Il segmento p-q passa dentro il riquadro (Liang-Barsky)."""
    t0, t1 = 0.0, 1.0
    dx, dy = q[0] - p[0], q[1] - p[1]
    for d, s in ((-dx, p[0] - b.x0), (dx, b.x1 - p[0]), (-dy, p[1] - b.y0), (dy, b.y1 - p[1])):
        if d == 0:
            if s <= 0:
                return False
        else:
            t = s / d
            if d < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
    return t0 < t1


def _incrocia(a, b, c, d) -> bool:
    def lato(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return lato(a, b, c) * lato(a, b, d) < 0 and lato(c, d, a) * lato(c, d, b) < 0


def _attacco(ancora: Box, b: Box) -> tuple:
    """I due capi del richiamo: i punti più vicini fra ancora e scritta."""
    cx, cy = (b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2
    a = (min(max(cx, ancora.x0), ancora.x1), min(max(cy, ancora.y0), ancora.y1))
    return a, (min(max(a[0], b.x0), b.x1), min(max(a[1], b.y0), b.y1))


def _sul_tondo(ancora: Box, raggio: float, b: tuple) -> tuple:
    """Il richiamo di una pedina parte dal suo tondo, non dallo spigolo della casella."""
    cx, cy = (ancora.x0 + ancora.x1) / 2, (ancora.y0 + ancora.y1) / 2
    lungo = ((b[0] - cx) ** 2 + (b[1] - cy) ** 2) ** 0.5 or 1.0
    return (cx + raggio * (b[0] - cx) / lungo, cy + raggio * (b[1] - cy) / lungo), b


def _attorno(ancora: Box, w: float, h: float, d: float) -> list:
    """Le otto posizioni a distanza `d`, in ordine di preferenza."""
    cx, cy = (ancora.x0 + ancora.x1) / 2 - w / 2, (ancora.y0 + ancora.y1) / 2 - h / 2
    ovest, est = ancora.x0 - d - w, ancora.x1 + d
    nord, sud = ancora.y0 - d - h, ancora.y1 + d
    return [(cx, nord), (cx, sud), (est, cy), (ovest, cy),
            (ancora.x1 - w, nord), (ancora.x0, nord), (ancora.x1 - w, sud), (ancora.x0, sud),
            (est, nord), (ovest, nord), (est, sud), (ovest, sud)]


def candidati(e: Etichetta, confini: Box) -> list:
    """[(costo del posto, Box, forma, richiamo)], il primo è quello di oggi."""
    esito = []
    # un'area che regge un testo a capo: il nome sta meglio se non è più largo di lei
    ampia = e.dentro and e.ancora.x1 - e.ancora.x0 >= _AREA_AMPIA

    def sporge(w):
        return 0.4 * max(0.0, w - (e.ancora.x1 - e.ancora.x0)) if ampia else 0.0

    def metti(x, y, k, costo, lontano):
        w, h = e.forme[k]
        x = min(max(x, confini.x0), max(confini.x0, confini.x1 - w))
        y = min(max(y, confini.y0), max(confini.y0, confini.y1 - h))
        b = Box(x, y, x + w, y + h)
        richiamo = _attacco(e.ancora, b) if lontano else None
        if richiamo and e.dati.get("raggio"):
            richiamo = _sul_tondo(e.ancora, e.dati["raggio"], richiamo[1])
        if richiamo:
            (ax, ay), (bx, by) = richiamo
            lungo = ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5
            if lungo < 12:
                richiamo = None
            costo += lungo * 0.5
        esito.append((costo, b, k, richiamo))

    metti(*e.partenza, 0, sporge(e.forme[0][0]), e.dati.get("richiamo", False))
    for k, (w, h) in enumerate(e.forme):
        base = 3.0 * k + sporge(w) + 5.0 * max(0.0, (h - 14) / 12 - 1)     # ogni riga oltre la seconda pesa
        for i, (x, y) in enumerate(_attorno(e.ancora, w, h, 2)):
            # per un'area: prima dentro, poi ai lati; lo spigolo nudo non si legge
            fuori = 8 if e.dentro else 4
            metti(x, y, k, base + fuori + i + (40 if i >= 8 else 0), False)
        a = e.ancora
        if e.dentro and a.x1 - a.x0 >= w and a.y1 - a.y0 >= h:
            # scorre lungo i lati e il mezzo dell'area
            passi = max(1, int((a.x1 - a.x0 - w) // 28))
            alti = max(1, int((a.y1 - a.y0 - h) // 28))
            for j in range(alti + 1):
                for i in range(passi + 1):
                    x = a.x0 + 2 + (a.x1 - a.x0 - w - 4) * i / passi
                    y = a.y0 + 2 + (a.y1 - a.y0 - h - 4) * j / alti
                    metti(x, y, k, base + 1 + 0.05 * i + 0.5 * j, False)
        if a.y1 - a.y0 >= _AREA_ALTA:       # un'area alta e stretta: il nome scorre lungo i fianchi
            for i, quota in enumerate((0.2, 0.35, 0.65, 0.8)):
                y = a.y0 + (a.y1 - a.y0) * quota - h / 2
                for x in (a.x1 + 2, a.x0 - 2 - w):
                    metti(x, y, k, base + 6 + i, False)
        for giro, d in enumerate(_ANELLI):
            for i, (x, y) in enumerate(_attorno(a, w, h, d)):
                metti(x, y, k, base + 30 + 25 * giro + i, True)
    return esito


def colloca(etichette: list, ostacoli: list, tratti: list, confini: Box) -> list:
    """Una `Posa` per etichetta, nello stesso ordine. `tratti`: segmenti
    ((x, y), (x, y)) di percorsi e frecce, da evitare se si può."""
    griglia = _Secchi(ostacoli)
    liste = []
    for e in etichette:
        lista = []
        for costo, b, k, richiamo in candidati(e, confini):
            duro = 0.0
            for o in griglia.vicini(b):
                s = area(b, o.box)
                if s > _TOCCO and (o.tipo != "rampa" or e.tipo == "gruppo"):
                    duro += _DURO[o.tipo] + s
            if _fuori(b, confini):
                duro += _FUORI
            duro += _FUORI * sum(area(b, v) > _TOCCO for v in e.dati.get("vieta", ()))
            costo += duro + _SOPRA_UN_TRATTO * sum(taglia(p, q, b) for p, q in tratti)
            if richiamo and e.dati.get("vicina"):     # non si stacca da ciò che nomina
                costo += _STACCATA
            obbligato = e.dati.get("richiamo_obbligato", False)
            if obbligato and not richiamo:
                costo += _SENZA_RICHIAMO
            if richiamo:
                p, q = richiamo
                linea = Box(min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]) + 1, max(p[1], q[1]) + 1)
                for o in griglia.vicini(linea):
                    bx = o.box      # il disegno di un oggetto sborda un poco dal suo riquadro
                    if o.oggetto:
                        bx = Box(bx.x0 - 4, bx.y0 - 8, bx.x1 + 4, bx.y1 + 4)
                    if taglia(p, q, bx):
                        # il numero di una pedina non passa sopra le altre
                        altrui = (e.tipo == "richiamo" and o.tipo == "segnalino"
                                  and area(o.box, e.ancora) <= _TOCCO)
                        if obbligato:   # la linea di un portone non taglia pedine né ante
                            altrui = (o.tipo == "segnalino"
                                      or o.box in e.dati.get("non_tagliare", ()))
                        costo += _FUORI if altrui else (_RICHIAMO_OGGETTO if o.oggetto else _RICHIAMO_SOPRA[o.tipo])
            lista.append((costo, b, k, richiamo, duro))
        lista.sort(key=lambda c: c[0])          # ordinamento stabile: a parità vince il primo
        liste.append(lista)

    scelte: list = [None] * len(etichette)

    def reciproco(c, i):
        costo_, b, richiamo = 0.0, c[1], c[3]
        for j, altra in enumerate(scelte):
            if j == i or altra is None:
                continue
            s = area(b, altra[1])
            if s > _TOCCO:
                costo_ += _SCRITTA + s
            r = altra[3]
            if richiamo and taglia(*richiamo, altra[1]):
                costo_ += 300
            if r and taglia(*r, b):
                costo_ += 300
            if richiamo and r and _incrocia(*richiamo, *r):
                costo_ += 60
        return costo_

    def migliore(i):
        meglio, totale = None, float("inf")
        for c in liste[i]:
            if c[0] >= totale:
                break
            t = c[0] + reciproco(c, i)
            if t < totale:
                meglio, totale = c, t
        return meglio, totale

    # prima chi ha meno posti liberi, poi dall'alto a sinistra
    ordine = sorted(range(len(etichette)), key=lambda i: (
        sum(c[4] == 0 for c in liste[i]), etichette[i].ancora.y0, etichette[i].ancora.x0, i))
    for i in ordine:
        scelte[i] = migliore(i)[0]
    for _ in range(_GIRI):
        mosso = False
        for i in ordine:
            prima = scelte[i][0] + reciproco(scelte[i], i)
            nuova, totale = migliore(i)
            if totale < prima - 1e-9:
                scelte[i], mosso = nuova, True
        if not mosso:
            break
    return [Posa(c[1], c[2], c[3],
                 c[4] == 0 and all(area(c[1], a[1]) <= _TOCCO for j, a in enumerate(scelte) if j != i))
            for i, c in enumerate(scelte)]
