"""Modello delle urgenze: un'urgenza arriva in un round, scade dopo qualche round,
chiede 1 o 2 pregen che per la sua durata non agiscono nel loro settore. Se
nessuno viene mandato, alla scadenza applica il suo effetto sul campo.

Tutto ciò che non viene dalle fonti è INFERRED (pesi, costo, durate, effetti di
dettaglio). Spento di default: senza `scheda` la battaglia è quella di sim.py.
Esperimento (ADR-0096), non uno strumento del repo.

    python3 -m pytest -q test_urgenze.py
"""
import itertools
import random
from dataclasses import dataclass, field

import sim

OFFSET = {1: 0, 2: 5, 3: 10}          # round assoluto del primo round di ogni giorno - 1
PUNTI_TACCA = 4                        # INFERRED: una tacca vale 4 PFU
PUNTI_MORALE = 2                       # INFERRED: 1 punto di morale vale 2 PFU
PUNTI_PFU = 1                          # INFERRED: 1 PFU vale 1


@dataclass
class Urgenza:
    nome: str
    giorno: int
    eroi: int                          # quanti pregen chiede (1 o 2)
    durata: int                        # round in cui non agiscono nel loro settore
    effetti: tuple                     # ("pfu", settore, dadi) | ("tacca", settore) | ("morale", punti)
    comparsa: int = 0                  # round assoluto (1..14)
    scadenza: int = 0
    coperta: bool = False
    peso: float = 0.0
    settore: str = ""
    dati: dict = field(default_factory=dict)


def _peso(effetti):
    p = 0.0
    for e in effetti:
        if e[0] == "pfu":
            p += PUNTI_PFU * e[2] * 2.5          # media di un dado da n: (n+1)/2 ~ 2.5 per d4
        elif e[0] == "tacca":
            p += PUNTI_TACCA
        elif e[0] == "morale":
            p += PUNTI_MORALE * e[1]
    return p


# Catalogo: soggetti da ARC08-DEF-2 (cancello/ariete, Gorthak, Grimjaw, mina, rampa, Cantitrici).
# Gli effetti di dettaglio sono INFERRED; la fonte dà il soggetto e il settore.
CATALOGO = {
    "Gorthak":           dict(giorno=1, eroi=2, durata=2, effetti=(("morale", 2), ("pfu", "Cancello", 2))),
    "Sortita al Cancello": dict(giorno=1, eroi=2, durata=1, effetti=(("tacca", "Cancello"),)),
    "Pattuglia worg":    dict(giorno=1, eroi=1, durata=1, effetti=(("pfu", "Torre Ovest", 1),)),
    "Scale sulle Mura":  dict(giorno=1, eroi=1, durata=1, effetti=(("tacca", "Mura"),)),
    "Cantitrici":        dict(giorno=2, eroi=2, durata=2, effetti=(("tacca", "Mura"), ("morale", 1))),
    "Ariete al Cancello": dict(giorno=2, eroi=2, durata=1, effetti=(("tacca", "Cancello"),)),
    "Aggiramento Torre Est": dict(giorno=2, eroi=1, durata=1, effetti=(("pfu", "Torre Est", 1),)),
    "Scale Torre Est":   dict(giorno=2, eroi=1, durata=1, effetti=(("tacca", "Torre Est"),)),
    "Grimjaw":           dict(giorno=3, eroi=2, durata=2, effetti=(("morale", 2), ("tacca", "Cancello"))),
    "Rampa dei giganti": dict(giorno=3, eroi=2, durata=2, effetti=(("tacca", "Mura"),)),
    "Mina sotto le torri": dict(giorno=3, eroi=1, durata=1, effetti=(("pfu", "Torre Ovest", 1), ("tacca", "Torre Ovest"))),
    "Pattuglia worg G3": dict(giorno=3, eroi=1, durata=1, effetti=(("pfu", "Torre Est", 1),)),
}

# Schema A: 3 al giorno, almeno 2 da due eroi. Schema B: 5 semplici (1 eroe, 1 round).
SCHEMA_A = {1: ("Gorthak", "Sortita al Cancello", "Pattuglia worg"),
            2: ("Cantitrici", "Ariete al Cancello", "Scale Torre Est"),
            3: ("Grimjaw", "Rampa dei giganti", "Mina sotto le torri")}
SCHEMA_B = {1: ("Pattuglia worg", "Scale sulle Mura"),
            2: ("Aggiramento Torre Est", "Scale Torre Est"),
            3: ("Mina sotto le torri",)}
# Schema C: una sola urgenza al giorno, da due eroi, nessuna semplice (richiesta del DM: non coprire tutto).
SCHEMA_C = {1: ("Gorthak",), 2: ("Cantitrici",), 3: ("Grimjaw",)}
# Schema A tarato: come A, ma il Giorno 3 perde la Rampa (breccia Mura) e la Mina (breccia Torre Ovest),
# e prende la Pattuglia worg G3 (un pfu, nessuna tacca).
SCHEMA_AT = {1: SCHEMA_A[1], 2: SCHEMA_A[2], 3: ("Grimjaw", "Pattuglia worg G3", "Scale Torre Est")}
# C2: due al giorno, una da due eroi. C (sopra) è C': una sola, da due eroi.
SCHEMA_C2 = {1: ("Gorthak", "Pattuglia worg"), 2: ("Cantitrici", "Scale Torre Est"),
             3: ("Grimjaw", "Pattuglia worg G3")}
TABELLE = {"A": SCHEMA_A, "B": SCHEMA_B, "C": SCHEMA_C, "C2": SCHEMA_C2, "AT": SCHEMA_AT}


def catalogo():
    out = []
    for nome, d in CATALOGO.items():
        u = Urgenza(nome=nome, giorno=d["giorno"], eroi=d["eroi"], durata=d["durata"], effetti=d["effetti"])
        u.peso = _peso(d["effetti"])
        out.append(u)
    return out


def _da_catalogo(nome):
    d = CATALOGO[nome]
    u = Urgenza(nome=nome, giorno=d["giorno"], eroi=d["eroi"], durata=d["durata"], effetti=d["effetti"])
    u.peso = _peso(d["effetti"])
    return u


def genera(scheda, rng):
    """Le urgenze di una battaglia: giorni, round di comparsa e scadenza. Si pescano dal catalogo."""
    tabella = TABELLE.get(scheda, SCHEMA_B)
    out = []
    for g in (1, 2, 3):
        R = sim.GIORNI[g]
        for nome in tabella[g]:
            u = _da_catalogo(nome)
            if scheda == "B":
                u.durata = 1
                u.eroi = 1
            c = OFFSET[g] + rng.randint(1, R - u.durata + 1) if R - u.durata + 1 >= 1 else OFFSET[g] + 1
            u.comparsa = c
            u.scadenza = min(OFFSET[g] + R, c + u.durata - 1)
            out.append(u)
    return out


class Battaglia(sim.Battaglia):
    """sim.Battaglia con le urgenze sopra. politica_urg: bene | caso | sempre-urgenze | sempre-settore."""

    def __init__(self, politica="bene", seed=1372, party=("Borin", "Dara", "Harbek", "Nala"),
                 scheda="no", politica_urg="sempre-settore", costo=1.5, forza=1.0, **par):
        super().__init__(politica, seed=seed, party=party, **par)
        self.scheda = scheda
        self.politica_urg = politica_urg
        self.costo = costo                   # INFERRED: punti persi per eroe e per round fuori settore
        self.forza = forza                   # moltiplica i dadi PFU e il morale dell'effetto
        self.urg_rng = random.Random(seed * 31 + 7)
        self.urg = genera(scheda, self.urg_rng) if scheda != "no" else []
        self.busy = {}                       # eroe -> ultimo round assoluto fuori settore
        self.inviati = 0
        self.scoperte_registro = []          # (nome, giorno) delle urgenze lasciate scoperte
        self.urg_tot = 0

    def idx(self):
        return OFFSET[self.g] + self.r

    def inizio_round(self):
        super().inizio_round()
        if not self.urg:
            return
        i = self.idx()
        for u in self.urg:
            if u.comparsa == i:
                self._decidi(u, i)
            if u.scadenza == i and not u.coperta:
                self._scoperta(u)

    def _liberi(self, i):
        return [h for h in self.party if self.busy.get(h, -1) < i and self.eroe_di(self.sett[self._settore(h)]) is not None]

    def _settore(self, h):
        for n, s in self.sett.items():
            if s.eroe == h:
                return n
        return None

    def _nemici(self, h):
        s = self.sett[self._settore(h)]
        return sum(e.pf for e in s.campo if e.pf > 0) if s else 0

    def _decidi(self, u, i):
        if self.politica_urg == "sempre-settore":
            return
        liberi = self._liberi(i)
        if self.P["controcanto"] == "si" and u.nome == "Cantitrici" and "Nala" in liberi:
            self.busy["Nala"] = i + u.durata - 1
            u.coperta = True
            self.inviati += 1
            self.novita.add((self.g, self.r))
            self.decisivo["Nala"][self.g - 1] = True
            return
        if len(liberi) < u.eroi:
            return
        if u.nome in ("Gorthak", "Grimjaw") and self.P["duello_urg"] == "vero":
            self._duello_urgenza(u, i, liberi)
            return
        liberi.sort(key=self._nemici)          # il più scarico costa meno
        scelti = liberi[:u.eroi]
        if self.politica_urg == "stato":
            # INFERRED: il peso dell'esito e il costo dell'assenza si leggono sul campo
            costo = sum(u.durata * (1 + self._nemici(h) / 20) for h in scelti)
            if self.peso_stato(u) <= costo:
                return
        elif self.politica_urg == "bene":
            guadagno = u.peso - self.costo * u.eroi * u.durata
            if guadagno <= 0:
                return
        elif self.politica_urg == "caso":
            if self.urg_rng.random() < 0.5:
                return
            self.urg_rng.shuffle(liberi)
            scelti = liberi[:u.eroi]
        for h in scelti:
            self.busy[h] = i + u.durata - 1
        u.coperta = True
        self.inviati += len(scelti)
        self.novita.add((self.g, self.r))

    def odds_duello(self, chi, squadra):
        """(vince, lo abbatte, un eroe cade) per cento: la riga migliore delle tabelle di DEF-2
        fatta solo di eroi mandati. Chi arriva in più non cambia le cifre."""
        tab = sim.GORTHAK if chi == "Gorthak" else sim.GRIMJAW
        righe = [v for k, v in tab.items() if set(k) <= set(squadra)]
        if not righe:
            return (0, 0, 100)
        fugge, muore, giu = max(righe, key=lambda v: (v[0] + v[1], -v[2]))
        return (fugge + muore, muore, giu)

    def _duello_urgenza(self, u, i, liberi):
        """ARC08-18 §12: andarci non basta, il duello si gioca nel primo round e va vinto;
        i gesti saltati restano quelli di tutta l'urgenza."""
        squadre = list(itertools.combinations(liberi, u.eroi))
        scelti = max(squadre, key=lambda k: (self.odds_duello(u.nome, k)[0], -sum(map(self._nemici, k))))
        vince, muore, giu = self.odds_duello(u.nome, scelti)
        if self.politica_urg == "stato":
            costo = sum(u.durata * (1 + self._nemici(h) / 20) for h in scelti)
            if (self.peso_stato(u) + 2 * PUNTI_MORALE) * vince / 100 <= costo:
                return
        elif self.politica_urg == "bene":
            if u.peso * vince / 100 <= self.costo * u.eroi * u.durata:
                return
        elif self.politica_urg == "caso":
            if self.urg_rng.random() < 0.5:
                return
            scelti = self.urg_rng.choice(squadre)
            vince, muore, giu = self.odds_duello(u.nome, scelti)
        for h in scelti:
            self.busy[h] = i + u.durata - 1
        self.inviati += len(scelti)
        self.novita.add((self.g, self.r))
        x = self.urg_rng.random() * 100
        if x < vince:
            u.coperta = True
            esito = "abbattuto" if x < muore else "fuggito"
            self.delta_morale += 2
            self.applica_morale()
            if u.nome == "Gorthak":
                self.gorthak, self.gorthak_in_campo = esito, False
            else:
                self.grimjaw, self.grimjaw_in = esito, None
        if self.urg_rng.random() * 100 < giu:
            mischia = [h for h in scelti if h not in ("Dara", "Nala")] or list(scelti[:1])
            self.eroi[mischia[self.urg_rng.randrange(len(mischia))]].a_terra = True
        for h in scelti:
            if h in self.decisivo:
                self.decisivo[h][self.g - 1] = True

    def peso_stato(self, u):
        """Quanto vale evitare l'effetto adesso: una tacca pesa di più se il settore
        ne ha già, il morale se è già basso, i PFU se un reparto è quasi perso."""
        p = 0.0
        for e in u.effetti:
            if e[0] == "morale":
                p += PUNTI_MORALE * e[1] * (2 if self.morale + self.delta_morale <= 0 else 1)
                continue
            s = self.sett.get(e[1])
            if s is None or s.ceduto or not s.vivi():
                continue
            if e[0] == "tacca":
                p += PUNTI_TACCA * (0.5 + s.tacche)
            else:
                p += PUNTI_PFU * e[2] * 2.5 * (2 if min(x.pf for x in s.vivi()) <= 4 else 1)
        return p

    def _scoperta(self, u):
        self.scoperte_registro.append((u.nome, u.giorno))
        self.novita.add((self.g, self.r))
        for e in u.effetti:
            self.applica_effetto(e)

    def applica_effetto(self, e):
        if e[0] == "pfu":
            s = self.sett[e[1]]
            if s.ceduto or not s.vivi():
                return
            n = round(e[2] * self.forza)          # 0 dadi: l effetto non cade
            u = max(s.vivi(), key=lambda x: x.pf)
            self.danno(u, sum(self.d(4) for _ in range(n)))
        elif e[0] == "tacca":
            s = self.sett[e[1]]
            if not s.ceduto and (self.forza >= 1 or self.urg_rng.random() < self.forza):
                self.tacca(s)           # con forza < 1 la tacca cade con quella probabilità
        elif e[0] == "morale":
            self.delta_morale -= round(e[1] * self.forza)
            self.applica_morale()

    def sceglie_duello(self):
        usati, salvi = super().sceglie_duello()
        i = self.idx()
        return usati | {h for h, t in self.busy.items() if t >= i}, salvi

    def gioca(self):
        out = super().gioca()
        out["urgenze_scoperte"] = [n for n, _ in self.scoperte_registro]
        out["urgenze_tot"] = len(self.urg)
        out["inviati"] = self.inviati
        return out
