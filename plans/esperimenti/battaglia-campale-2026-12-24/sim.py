"""Simulatore di riferimento della battaglia campale di ARC-08: le regole di OGGI.

Fonti: ARC08-18 (libretto), ARC08-19 (segreti dell'orda), ARC08-DEF-2 (i tre
giorni), ARC08-15 (carte dei pregen). Esperimento, non strumento del repo
(ADR-0096). Ciò che le fonti non dicono è un parametro in PARAMETRI, marcato
INFERRED, e la sua sensibilità si misura con misure.py.

Non si giocano sulla mappa né i duelli (si legge l'esito dalle tabelle di
DEF-2) né il soffio della Scena 6 (solo il 1d4 PFU sulle Mura).
"""
import random
from functools import lru_cache
from itertools import product

SETTORI = ("Cancello", "Mura", "Torre Ovest", "Torre Est")
TORRI = ("Torre Ovest", "Torre Est")
FRONTE = {"Cancello": 3, "Mura": 3, "Torre Ovest": 2, "Torre Est": 2}
REPARTO_DI = {"Cancello": "guardia", "Mura": "veterani", "Torre Ovest": "balestrieri", "Torre Est": "veterani"}
NANI = {"guardia": (11, 22, 12), "veterani": (10, 21, 11), "balestrieri": (9, 18, 9)}
ORDA = {"hob": (12, 22, 10), "guer": (8, 20, 11), "orchi": (8, 16, 8), "lupi": (9, 19, 10)}  # ferocia 2; orchi AU 9 a ferocia 3 (25/12, regola di casa ARC08-02 §5)
ORDINI = {"tenere": (None, 4), "colpire": (0, 0), "caricare": (2, -2),
          "spezzare": (None, 0), "copertura": (None, 0)}
BALISTA = 10
GIORNI = {1: 5, 2: 5, 3: 4}
EROI = {"Borin": (21, 142), "Dara": (20, 102), "Harbek": (13, 114), "Nala": (14, 90),
        "Ragnhild": (5, 84), "Yrsa": (23, 114)}
# incantesimi d'area (nome, CD); None = senza tiro salvezza
AREA = {"Harbek": [("barriera di lame", 22), ("colpo infuocato", 21)],
        "Ragnhild": [("palla ritardata", 26), ("cono di freddo", 24), ("muro di fuoco", 23),
                     ("palla rapida", 22), ("palla potenziata", 22), ("palla", 22), ("palla 2", 22),
                     ("fulmine", 22), ("tempesta di ghiaccio", None)]}
# (lui fugge, lui a 0 pf o meno, un eroe a terra) per cento. DEF-2 r.391-405 e r.1698-1705,
# ricalcolate con le schede corrette (SIMULATORE-PRIMA-DOPO.md: Borin CA 26).
GORTHAK = {("Borin",): (11, 0, 100), ("Yrsa",): (59, 22, 52), ("Borin", "Yrsa"): (51, 48, 60),
           ("Yrsa", "Borin"): (44, 55, 19), ("Borin", "Dara"): (82, 18, 81),
           ("Borin", "Yrsa", "Dara"): (30, 70, 33), ("Yrsa", "Borin", "Dara"): (25, 75, 9),
           ("Borin", "Yrsa", "Ragnhild"): (30, 70, 19), ("Yrsa", "Borin", "Ragnhild"): (30, 70, 3),
           ("Harbek",): (0, 0, 100), ("Nala",): (0, 0, 100), ("Harbek", "Nala"): (0, 0, 100),
           ("Harbek", "Nala", "Dara"): (94, 6, 98), ("Harbek", "Nala", "Ragnhild"): (98, 2, 93),
           ("Ragnhild",): (100, 0, 0), ("Dara",): (95, 5, 0)}
GRIMJAW = {("Borin",): (0, 0, 100), ("Yrsa",): (16, 5, 82), ("Borin", "Yrsa"): (55, 21, 68),
           ("Borin", "Yrsa", "Harbek"): (62, 26, 77), ("Borin", "Yrsa", "Ragnhild"): (66, 34, 0),
           ("Harbek",): (0, 0, 100), ("Nala",): (0, 0, 100), ("Harbek", "Nala"): (0, 0, 100),
           ("Harbek", "Nala", "Ragnhild"): (100, 0, 18), ("Ragnhild",): (92, 0, 8),
           ("Dara",): (0, 0, 100)}

# Tutto INFERRED tranne dove c'è scritto altro. Il primo valore è la base.
PARAMETRI = {
    "ordine_ripetuto": "si",    # leva soglia 2 (INFERRED): no = «comandare» non due round di fila
    "aiuto_bonus": 1,           # leva soglia 9 (INFERRED): il +1 di Harbek e Nala al reparto
    "ferocia": 2,               # 2 = feroce, base delle misure del README; in gioco dal 25/12 vale 3 (terrificante)
    "trappole": 4,              # quante ne porta l'avanguardia
    "morale": 1,                # quello lasciato dalla Sessione 1; +1 se non giocata
    "macigni": "caso",          # su quale reparto: caso | debole
    "gesti_propri": "no",       # si: Harbek «puntellare» (d20+11 CD 15, +1 PFU) e Nala «falsa ritirata» (d20+22 CD 30, −2 a un reparto nemico), una volta al giorno [proposta, da approvare]
    "controcanto": "no",        # si: Nala basta da sola per le Cantitrici: con Ispirare Competenza (ARC08-15) sostiene il canto; non sostituisce una voce caduta (DEF-2:1863) [proposta]
    "muro_di_pietra": "no",     # si: gesto di Harbek, una volta al giorno: con due tacche, il suo settore non ne prende nel round (Muro di Pietra di 5°, ARC08-15) [proposta]
    "duello_urg": "vero",     # urgenza col comandante: vero = va vinto il duello (ARC08-18 §12) | invio = basta andarci
    "altrove": "si",            # card DM 2026-12-24: l'eroe del settore caduto rinforza un altro | no
    "sorvolo": "uno",         # uno (card DM 2026-12-24) | tutti i balestrieri della torre | uno
    "p_drago": 0.15,            # Dara toglie almeno 1 pf a Fauci al sorvolo
    "paura_round": 2,           # round di -2 al gesto di chi fallisce la Presenza
    "breccia_cancello": "canone",   # canone: fronte +1 nei giorni 2-3 (DEF-2 r.1588) | solo_se_ceduto
    "dm_eroi": "retrovia",      # retrovia | duello: i due del DM possono unirsi ai duelli
    "dara_vicini": ("Cancello", "Mura"),
    "riserva": ("veterani", "balestrieri", "balestrieri"),
    "grimjaw_g3": True,         # il DM gioca la carta il Giorno 3
    "re_a_terra": True,         # morale -2 al round 3 del Giorno 3 (DEF-2 r.2410)
    "cure_singole": 2,          # cure di 3°-6° su un reparto, al giorno, di Harbek
    "cure_massa": 1,
    "palla_g2r3": "piu_reparti",
    "mina": "no",               # no | pesa: la mina sotto le torri entra nel Giorno 3 (DEF-2 r.1934)
    "rampa": "no",              # no | intatta: rampa del Muro Est, fronte +1 alla Mura dal Giorno 3 (DEF-2 r.1519-1555)
    "p_rampa_rotta": 0.5,       # INFERRED: chance che il Coro della Montagna la faccia crollare (Scena 4)
    "bestia": "no",             # no | si: orsi crudeli attirati dalle carogne (INFERRED): 1d4 PFU ai due fronti di un settore, G2 round 2
    "fumo": "no",               # no | si: fumo delle macchine bruciate (INFERRED): −2 al bonus rosso del Cancello, G2 round 3-4
    "worg": "no",               # no | fianco: la carta lupi del mazzo va in testa al settore senza eroe (ARC08-01 r.1267, ARC08-19 §4)
    "p_fermata": 0.5,           # INFERRED: chance che i guastatori siano fermati nella notte (Scena 5)
}


def fasce_rosso(margine):
    return 0 if margine < 0 else 1 if margine < 5 else 2 if margine < 10 else 3


def fasce_bianco(manca):
    return 0 if manca <= 0 else 1 if manca <= 5 else 2 if manca <= 10 else 3


class Nemico:
    __slots__ = ("tipo", "au", "du", "pf", "nuovo")

    def __init__(self, tipo, au, du, pf):
        self.tipo, self.au, self.du, self.pf, self.nuovo = tipo, au, du, pf, True


def nemico(tipo, ferocia=2):
    au, du, pf = ORDA[tipo]
    return Nemico(tipo, au + ferocia - 2, du + ferocia - 2, pf)


def mazzo(rng, ferocia):
    carte = ["hob"] * 6 + ["guer"] * 4 + ["orchi"] * 3 + ["lupi"]
    rng.shuffle(carte)
    return [nemico(t, ferocia) for t in carte]


def au_di(e, campo, grimjaw=False, slancio=True):
    au = e.au + (1 if grimjaw else 0)
    if e.tipo == "orchi":
        au += (1 if e.nuovo and slancio else 0) + (1 if e.pf <= 4 else 0)
    return au


def du_di(e, campo, grimjaw=False, slancio=True):
    du = e.du + (1 if grimjaw else 0)
    if e.tipo == "orchi" and e.nuovo and slancio:
        du -= 2
    if e.tipo == "hob" and sum(x.tipo == "hob" and x.pf > 0 for x in campo) >= 2:
        du += 1
    return du


def bonus_eroe(eroe, bersaglio):
    if eroe == "Dara" and bersaglio == "orchi":
        return 24  # arco: Nemico Prescelto +4 (DM, 2026-12-25)
    return EROI[eroe][0]


def schiere(party):
    """Chi tiene cosa (libretto, ramo di gruppo r.49-57)."""
    base = {"Cancello": "Borin", "Mura": "Harbek", "Torre Ovest": "Dara", "Torre Est": "Nala"}
    liberi = [p for p in ("Yrsa", "Ragnhild") if p in party]
    out = {s: h for s, h in base.items() if h in party}
    for settore, ordine in (("Cancello", ("Yrsa", "Ragnhild")), ("Mura", ("Ragnhild", "Yrsa")),
                            ("Torre Est", ("Ragnhild", "Yrsa"))):
        if settore not in out:
            for p in ordine:
                if p in liberi:
                    out[settore] = p
                    liberi.remove(p)
                    break
    out.setdefault("Torre Ovest", "Dara")     # Dara la muove il DM
    return {s: out[s] for s in SETTORI if s in out}


class Reparto:
    __slots__ = ("tipo", "pf", "max", "extra", "spezzato")

    def __init__(self, tipo, extra=False):
        self.tipo, self.extra, self.spezzato = tipo, extra, False
        self.pf = self.max = NANI[tipo][2]


class Settore:
    def __init__(self, nome, eroe):
        self.nome, self.eroe = nome, eroe
        self.reparti = [Reparto(REPARTO_DI[nome]), Reparto(REPARTO_DI[nome])]
        self.campo, self.coda, self.tacche = [], [], 0
        self.ceduto = self.ha_ceduto = False

    def vivi(self):
        return [u for u in self.reparti if u.pf > 0]


class Eroe:
    def __init__(self, nome):
        self.nome, self.bonus, self.max = nome, EROI[nome][0], EROI[nome][1]
        self.pf, self.punto, self.ferito_al, self.a_terra = self.max, True, -1, False
        self.paura_fino, self.gatto_fino, self.gatto = -1, -1, True
        self.comandato_al = -9
        self.nuovo_giorno()

    def nuovo_giorno(self):
        self.pf, self.a_terra, self.gatto = self.max, False, True
        self.area = [cd for _, cd in AREA.get(self.nome, [])]
        self.aiuto = self.nome in ("Harbek", "Nala")
        self.potere = self.nome == "Harbek"
        self.massa, self.singole = 0, 0


# pesi di chi «sceglie bene»: tacca, reparto perso, PFU tolto. Scelti su semi diversi
# da quelli della misura; il PFU tolto in più, oltre alle due soglie, peggiorava (README).
PESI = [1.0, 8.0, 0.0]


# ---------- distribuzioni esatte, per chi «sceglie bene» ----------
@lru_cache(maxsize=None)
def dist_rosso(bonus_meno_du, cap):
    d = [0.0] * 4
    for r in range(1, 21):
        d[min(fasce_rosso(r + bonus_meno_du), cap)] += 0.05
    return tuple(d)


@lru_cache(maxsize=None)
def dist_bianco(bonus_meno_bersaglio, cap):
    d = [0.0] * 4
    for r in range(1, 21):
        d[min(fasce_bianco(-(r + bonus_meno_bersaglio)), cap)] += 0.05
    return tuple(d)


def somma(a, b):
    out = [0.0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] += x * y
    return out


class Battaglia:
    def __init__(self, politica="bene", seed=1372, party=("Borin", "Dara", "Harbek", "Nala"), **par):
        ignoti = set(par) - set(PARAMETRI)
        assert not ignoti, ignoti
        self.P = dict(PARAMETRI, **par)
        self.politica = politica
        self.rng = random.Random(seed)          # i dadi e il mazzo
        self.scelte = random.Random(seed + 1)   # le scelte a caso
        self.d20 = 0
        self.decisioni = 0
        self.d = self._tira
        self.party = tuple(party)
        self.eroi = {h: Eroe(h) for h in self.party}
        self.sett = {n: Settore(n, h) for n, h in schiere(self.party).items()}
        for h in ("Ragnhild", "Yrsa"):
            if h not in self.eroi and self.P["dm_eroi"] == "duello":
                self.eroi[h] = Eroe(h)
                self.eroi[h].punto = False
        self.g, self.r, self.tempo = 1, 0, 0
        self.morale, self.delta_morale = self.P["morale"], 0
        self.trappole = self.P["trappole"]
        self.riserva = list(self.P["riserva"])
        self.brecce = []
        self.gorthak_in_campo = False
        self.gorthak = "atteso"        # atteso | fuggito | abbattuto
        self.grimjaw = "atteso"
        self.grimjaw_in = None
        self.sfidato_grimjaw = False
        self.tacche_ieri = {n: 0 for n in SETTORI}
        self.aiuto = {n: None for n in SETTORI}   # chi ha dato il +1 del giorno
        self.novita = set()
        self.decisivo = {h: [False] * 3 for h in self.party}
        self.gesti = {h: {} for h in self.party}
        self.persi = [False] * 3
        self.mura_g2 = None            # round in cui le Mura cedono il giorno 2

    def _tira(self, n):
        if n == 20:
            self.d20 += 1
        return self.rng.randint(1, n)

    # ---------- regole ----------
    def mor_dadi(self):
        return max(-2, min(2, self.morale))

    def applica_morale(self):
        self.morale = max(-5, min(5, self.morale + self.delta_morale))
        self.delta_morale = 0

    def fronte(self, s):
        f = FRONTE[s.nome]
        if s.nome == "Mura" and self.g == 3 and getattr(self, "rampa_intatta", False):
            f += 1                                          # INFERRED: la rampa porta un fronte in più
        if s.nome == "Cancello":
            if self.g >= 2 and (self.P["breccia_cancello"] == "canone" or s.ha_ceduto):
                f += 1
            if self.gorthak_in_campo:
                f += 1
        return f

    def muro(self, s):
        return 1 if self.g == 1 or (s.nome == "Mura" and not s.ha_ceduto) else 0

    def torre(self, s, u):
        return 1 if s.nome in TORRI and u.tipo == "balestrieri" else 0

    def bonus_rosso(self, s, u, ordine):
        fumo = -2 if (self.P["fumo"] == "si" and self.g == 2 and self.r in (3, 4) and s.nome == "Cancello") else 0
        return (fumo + ORDINI[ordine][0] + self.mor_dadi()
                + self.torre(s, u) + (self.P["aiuto_bonus"] if self.aiuto[s.nome] else 0))

    def bonus_bianco(self, s, u, ordine, e):
        dd = ORDINI[ordine][1]
        if ordine == "tenere" and u.tipo == "veterani":
            dd = 6
        sb = 2 if e is not None and e.tipo == "lupi" else 0
        return dd + self.muro(s) + self.torre(s, u) + self.mor_dadi() + (self.P["aiuto_bonus"] if self.aiuto[s.nome] else 0) - sb

    def cede(self, s):
        s.ceduto = s.ha_ceduto = True
        self.brecce.append((self.g, s.nome))
        self.delta_morale -= 2
        self.novita.add((self.g, self.r))
        if self.g == 2 and s.nome == "Mura":
            self.mura_g2 = self.r
        if self.riserva:
            s.reparti.append(Reparto(self.riserva.pop(0), extra=True))
            self.delta_morale += 2          # la riserva entra: morale +2 (DEF-2 r.1893)

    def tacca(self, s):
        if self.g <= 2 and self.trappole > 0:
            if self.politica == "bene":
                usa = s.tacche == 2
            elif self.politica == "caso":
                usa = self.scelte.random() < .5
            else:
                usa = True
            if usa:
                self.trappole -= 1
                return
        s.tacche += 1
        if s.tacche >= 3 and not s.ceduto:
            self.cede(s)

    def notte(self):
        for s in self.sett.values():
            for u in s.reparti:
                if u.pf > 0:
                    u.pf = min(u.max, u.pf + 1)
        if not any(g == self.g for g, _ in self.brecce):
            self.delta_morale += 1
        self.applica_morale()

    def ferisci(self, h):
        h.pf -= self.d(6) + self.d(6) + self.d(6)
        h.ferito_al = self.tempo + 1
        if h.pf <= 0:
            h.a_terra = True

    def danno(self, u, n):
        if n <= 0 or u.pf <= 0:
            return
        u.pf = max(0, u.pf - n)
        if u.pf == 0:
            self.delta_morale -= 1
            self.persi[self.g - 1] = True

    def bersaglio(self, s, come):
        v = s.vivi()
        if not v:
            return None
        if come == "debole":
            return min(v, key=lambda u: u.pf)
        return v[self.d(len(v)) - 1]

    def macigni(self, s):
        for _ in range(2):
            u = self.bersaglio(s, self.P["macigni"])
            if u is None:
                return
            du = NANI[u.tipo][1] + (1 if self.g == 1 else 0) + self.mor_dadi()
            self.danno(u, fasce_rosso(self.d(20) + 9 - du))

    def palla(self, s):
        u = self.bersaglio(s, "caso")
        if u is None:
            return
        n = self.d(4) + 1
        salvo = self.d(20) + 5 >= 16
        self.danno(u, n // 2 if salvo else n)

    def area(self, s, cd, bersaglio=None):
        vivi = [e for e in s.campo if e.pf > 0]
        if not vivi:
            return 0
        e = bersaglio or max(vivi, key=lambda x: x.pf)
        n = self.d(4) + 1
        if cd is not None and self.d(20) + 4 >= cd:
            n //= 2
        n = min(n, e.pf)
        e.pf -= n
        return n

    def cura(self, s, massa):
        v = s.vivi()
        if not v:
            return None, 0
        u = min(v, key=lambda x: x.pf - x.max)
        prima = u.pf
        u.pf = min(u.max, u.pf + (self.d(4) if massa else 1))
        return u, u.pf - prima

    def soffio(self):
        s = self.sett["Mura"]
        if not s.ceduto:
            for u in s.vivi():
                self.danno(u, self.d(4))
        self.novita.add((self.g, self.r))

    def settore_di_grimjaw(self):
        aperti = [n for n in SETTORI if n in self.sett]
        return max(aperti, key=lambda n: (self.tacche_ieri[n], -len(self.sett[n].vivi()), n == "Torre Est"))

    def piu_reparti(self):
        v = [s for s in self.sett.values() if not s.ceduto and s.vivi()]
        if not v:
            return None
        m = max(len(s.vivi()) for s in v)
        v = [s for s in v if len(s.vivi()) == m]
        return v[self.d(len(v)) - 1]

    # ---------- eroi e gesti ----------
    def eroe_di(self, s):
        h = self.eroi.get(s.eroe)
        return None if h is None or h.a_terra else h

    def comandante(self, s):
        if s.nome == "Cancello" and self.gorthak_in_campo:
            return "Gorthak"
        if s.nome == self.grimjaw_in:
            return "Grimjaw"
        return None

    def gesti_legali(self, s):
        h = self.eroe_di(s)
        if h is None:
            return []
        out = ["combattere", "comandare"]
        if self.P["ordine_ripetuto"] == "no" and h.comandato_al == self.tempo - 1:
            out.remove("comandare")
        if h.area:
            out.append("area")
        if h.aiuto and not self.aiuto[s.nome]:
            out.append("aiuto")
        if h.nome == "Harbek":
            if h.massa < self.P["cure_massa"] and any(u.pf < u.max for u in s.vivi()):
                out.append("cura_massa")
            if h.singole < self.P["cure_singole"] and any(u.pf < u.max for u in s.vivi()):
                out.append("cura_singola")
        if h.potere:
            out.append("potere")
        if h.nome == "Dara":
            out += [f"vicino:{n}" for n in self.P["dara_vicini"]
                    if n in self.sett and not self.sett[n].ceduto and any(e.pf > 0 for e in self.sett[n].campo)]
        if self.g == 1 and self.r == 4 and h.nome == "Dara":
            out.append("drago")
        if self.P["gesti_propri"] == "si" and getattr(h, "proprio_il", None) != self.g:
            if h.nome == "Harbek" and any(u.pf < u.max for u in s.vivi()):
                out.append("puntella")
            if h.nome == "Nala" and any(e.pf > 0 for e in s.campo):
                out.append("inganno")
        if (self.P["muro_di_pietra"] == "si" and h.nome == "Harbek" and s.tacche == 2
                and getattr(h, "muro_il", None) != self.g):
            out.append("muro")
        if self.comandante(s):
            out.append("sfidare")
        return out

    def bonus_gesto(self, h, tipo, gesto):
        b = bonus_eroe(h.nome, tipo)
        if gesto == "potere":
            b = 20
        if h.nome == "Dara" and h.gatto_fino >= self.tempo:
            b += 2
        if h.ferito_al == self.tempo:
            b -= 2
        if h.paura_fino >= self.tempo:
            b -= 2
        return b

    def scelte_duello(self, s):
        """Le righe della tabella che si possono schierare. Chi tiene il settore esce
        sempre; se la riga non lo nomina, esce in più e non cambia le cifre."""
        tab = GORTHAK if self.comandante(s) == "Gorthak" else GRIMJAW
        liberi = {h for h, e in self.eroi.items() if not e.a_terra}
        return [k for k in tab if set(k) <= liberi]

    def duello(self, s, squadra):
        chi = self.comandante(s)
        fugge, muore, giu = (GORTHAK if chi == "Gorthak" else GRIMJAW)[squadra]
        x = self.rng.random() * 100
        esito = "abbattuto" if x < muore else "fuggito" if x < muore + fugge else None
        if esito:
            self.delta_morale += 2
            if chi == "Gorthak":
                self.gorthak, self.gorthak_in_campo = esito, False
            else:
                self.grimjaw, self.grimjaw_in = esito, None
        if self.rng.random() * 100 < giu:
            mischia = [h for h in squadra if h not in ("Dara", "Ragnhild", "Nala")] or list(squadra[:1])
            self.eroi[mischia[self.rng.randrange(len(mischia))]].a_terra = True
        for h in sorted(set(squadra) | {s.eroe}):
            if h in self.decisivo:
                self.decisivo[h][self.g - 1] = True
                self.gesti[h]["sfidare"] = self.gesti[h].get("sfidare", 0) + 1
        self.novita.add((self.g, self.r))

    def sceglie_duello(self):
        """Prima degli altri gesti: si decide chi esce contro il comandante."""
        usati, salvi = set(), set()
        for s in self.sett.values():
            chi = self.comandante(s)
            if s.ceduto or not chi or not s.vivi() or self.eroe_di(s) is None:
                continue
            squadre = [k for k in self.scelte_duello(s) if not usati & set(k)]
            if not squadre or self.politica in ("niente", "semplice"):
                continue
            if self.politica == "caso":
                # sfidare è uno dei gesti possibili, e la squadra va a caso
                if self.scelte.random() >= 1 / len(self.gesti_legali(s)):
                    continue
                squadra = self.scelte.choice(squadre)
            else:
                tab = GORTHAK if chi == "Gorthak" else GRIMJAW

                def valore(k):
                    f, m, giu = tab[k]
                    return 6 * (f + m) / 100 - 3 * giu / 100 - 1.0 * (len(set(k) | {s.eroe}) - 1)
                squadra = max(squadre, key=valore)
                if valore(squadra) <= 0:
                    continue
            self.decisioni += 1
            self.duello(s, squadra)
            usati |= set(squadra) | {s.eroe}
            salvi.add(s.nome)
        return usati, salvi

    # ---------- scelta di ordini e gesto ----------
    def ordini_possibili(self, s, u):
        out = ["colpire", "caricare"]
        if u.pf <= 6 or self.politica != "bene":
            out.append("tenere")
        if u.tipo == "guardia" and not u.spezzato and any(e.tipo == "orchi" and e.pf > 0 for e in s.campo):
            out.append("spezzare")
        if u.tipo == "balestrieri" and len(s.vivi()) > 1:
            out.append("copertura")
        return out

    def abbina(self, s, unita, ordini):
        """Chi attacca chi e chi si difende da chi."""
        nemici = sorted((e for e in s.campo if e.pf > 0), key=lambda e: e.pf)
        attacchi, difese = [], []
        if not nemici:
            return nemici, attacchi, difese
        for i, (u, o) in enumerate(zip(unita, ordini)):
            if ORDINI[o][0] is not None:
                attacchi.append((u, o, nemici[min(i, len(nemici) - 1)]))
            elif o == "spezzare":
                attacchi.append((u, o, next((e for e in nemici if e.tipo == "orchi"), nemici[0])))
        n = len(unita)
        for k, e in enumerate(nemici):
            if not n:
                break
            if k < n:
                i = k
            elif self.politica == "bene":
                i = max(range(n), key=lambda j: (NANI[unita[j].tipo][1] + ORDINI[ordini[j]][1]) + unita[j].pf)
            elif self.politica == "caso":
                i = self.scelte.randrange(n)
            else:
                i = k % n
            difese.append((e, unita[i], ordini[i]))
        return nemici, attacchi, difese

    def valuta(self, s, gesto, ordini, pieno=True, extra=None):
        """Punteggio atteso di un round nel settore: probabilità di tacca, PFU persi,
        reparti persi, PFU tolti. `pieno` falso: il settore è senza eroe."""
        unita = s.vivi()
        h = self.eroe_di(s) if pieno else None
        nemici, attacchi, difese = self.abbina(s, unita, ordini)
        if not nemici:
            return 0.0
        g = self.grimjaw_in == s.nome
        cmd = 2 if gesto == "comandare" else 0
        dan = {e: [1.0] for e in nemici}
        totale = [1.0]
        costo = 0.0

        def colpo(e, dist):
            nonlocal totale
            dan[e] = somma(dan[e], dist)
            totale = somma(totale, dist)

        if s.nome in TORRI:
            e = nemici[0]
            colpo(e, dist_rosso(BALISTA - du_di(e, s.campo, g), min(3, e.pf)))
        if h is not None:
            if gesto in ("combattere", "potere"):
                e = nemici[0]
                colpo(e, dist_rosso(self.bonus_gesto(h, e.tipo, gesto) - du_di(e, s.campo, g), min(3, e.pf)))
                costo += 0.2 if gesto == "potere" else 0
            elif gesto == "area":
                e = nemici[-1]
                cd = h.area[0]
                d = [0.0] * 6
                p_salva = 0 if cd is None else max(0, min(20, 25 - cd)) / 20
                for tiro in range(1, 5):
                    d[min(tiro + 1, e.pf, 5)] += 0.25 * (1 - p_salva)
                    d[min((tiro + 1) // 2, e.pf)] += 0.25 * p_salva
                colpo(e, d)
                costo += 0.3
        if extra is not None:
            colpo(nemici[0], extra)
        aiuto = 1 if gesto == "aiuto" else 0
        cop = sum(o == "copertura" for o in ordini)
        for u, o, e in attacchi:
            if o == "spezzare":
                d = [0.0] * 5
                for tiro in range(1, 5):
                    d[min(tiro, e.pf)] += 0.25
                colpo(e, d)
            else:
                b = self.bonus_rosso(s, u, o) + NANI[u.tipo][0] + cmd + aiuto
                colpo(e, dist_rosso(b - du_di(e, s.campo, g), min(3, e.pf)))
        vivo = {e: 1 - sum(dan[e][e.pf:]) for e in nemici}
        perdite = {u: [1.0] for u in unita}
        e_persi = 0.0
        coperto = False
        for e, u, o in difese:
            b = NANI[u.tipo][1] + self.bonus_bianco(s, u, o, e) + cmd + aiuto
            if cop and not coperto and o != "copertura":
                b += 2
            d = dist_bianco(b - (22 + au_di(e, s.campo, g)), 3)
            if gesto == "inganno" and e is nemici[-1]:
                d2 = dist_bianco(b + 2 - (22 + au_di(e, s.campo, g)), 3)
                d = [0.65 * x2 + 0.35 * x for x, x2 in zip(d, d2)]
            d = [d[0] * vivo[e] + (1 - vivo[e])] + [x * vivo[e] for x in d[1:]]
            perdite[u] = somma(perdite[u], d)
            e_persi += sum(i * x for i, x in enumerate(d))
        morti = sum(sum(p[u.pf:]) for u, p in perdite.items() if u.pf < len(p))
        rischio = 0 if gesto == "muro" else sum(totale[:2])
        resto = GIORNI[self.g] - self.r
        peso = {0: 1.5, 1: 2.5, 2: 9.0}[min(2, s.tacche)]
        if s.tacche + resto + 1 < 3:
            peso = 0.2
        if gesto in ("cura_massa", "cura_singola"):
            recupero = 2.5 if gesto == "cura_massa" else 1.0
            manca = max(u.max - u.pf for u in unita)
            basso = min(u.pf for u in unita)
            costo -= min(recupero, manca) * (0.8 if basso <= 4 else 0.4)
        if gesto == "aiuto":
            costo -= 0.15 * len(difese) * max(1, resto)
        if gesto == "puntella":
            costo -= 0.85 * (0.8 if min(u.pf for u in unita) <= 4 else 0.4)
        inflitti = sum(i * x for i, x in enumerate(totale))
        w = PESI
        return -w[0] * peso * rischio - 1.0 * e_persi - w[1] * morti + w[2] * inflitti - costo

    def decide(self, s, occupati):
        unita = s.vivi()
        h = self.eroe_di(s)
        if h is not None and h.nome in occupati:
            h = None
        legali = [x for x in self.gesti_legali(s) if x != "sfidare"] if h is not None else []
        if self.politica == "niente":
            return None, ["colpire"] * len(unita)
        if self.politica == "semplice":
            orchi = any(e.tipo == "orchi" for e in s.campo)
            return ("combattere" if h is not None else None), [
                "tenere" if u.pf <= 4 else "caricare" if orchi else "colpire" for u in unita]
        if self.politica == "caso":
            gesto = self.scelte.choice(legali) if legali else None
            return gesto, [self.scelte.choice(self.ordini_possibili(s, u)) for u in unita]
        candidati = list(product(*[self.ordini_possibili(s, u) for u in unita]))
        meglio, punti = (None, ["colpire"] * len(unita)), None
        ordini_base = None
        for gesto in legali or [None]:
            if gesto and (gesto.startswith("vicino:") or gesto == "drago"):
                continue
            for ordini in candidati:
                v = self.valuta(s, gesto, ordini, pieno=h is not None)
                if punti is None or v > punti:
                    meglio, punti, ordini_base = (gesto, list(ordini)), v, list(ordini)
        if "drago" in legali and self.P["p_drago"] > 0:
            v = self.valuta(s, None, ordini_base) + 3 * self.P["p_drago"]
            if v > punti:
                meglio, punti = ("drago", ordini_base), v
        for gesto in legali:
            if not gesto.startswith("vicino:"):
                continue
            t = self.sett[gesto.split(":")[1]]
            e = min((x for x in t.campo if x.pf > 0), key=lambda x: x.pf)
            dist = dist_rosso(self.bonus_gesto(h, e.tipo, "combattere")
                              - du_di(e, t.campo, self.grimjaw_in == t.nome), min(3, e.pf))
            la = ["colpire"] * len(t.vivi())
            capo = "combattere" if self.eroe_di(t) else None
            guadagno = self.valuta(t, capo, la, extra=dist) - self.valuta(t, capo, la)
            v = self.valuta(s, None, ordini_base) + guadagno
            if v > punti:
                meglio, punti = (gesto, ordini_base), v
        return meglio

    # ---------- il round ----------
    def inizio_round(self):
        g, r = self.g, self.r
        if g == 1 and r == 3 and self.gorthak == "atteso":
            self.gorthak_in_campo = True
            self.novita.add((g, r))
        if g == 2 and r == 1:
            self.novita.add((g, r))       # breccia del cancello
            if self.grimjaw != "abbattuto":
                self.grimjaw_in = self.settore_di_grimjaw()
        if g == 2 and r == 3:
            if self.gorthak != "abbattuto":
                self.gorthak_in_campo = True
            else:
                s = self.piu_reparti()
                if s:
                    self.palla(s)
            self.novita.add((g, r))
        if g == 3 and r == 1:
            self.novita.add((g, r))
            if self.grimjaw != "abbattuto" and self.P["grimjaw_g3"]:
                dove = self.settore_di_grimjaw()
                self.grimjaw_in = dove

    def riempi(self):
        for s in self.sett.values():
            if s.ceduto:
                continue
            s.campo = [e for e in s.campo if e.pf > 0]
            while len(s.campo) < self.fronte(s) and s.coda:
                s.campo.append(s.coda.pop(0))

    def carte(self):
        g, r = self.g, self.r
        if g < 3 and r == 2:
            for s in self.sett.values():
                if not s.ceduto:
                    self.macigni(s)
            self.novita.add((g, r))
        if g == 1 and r == 4:
            s = self.piu_reparti()
            if s:
                self.palla(s)
            self.sorvolo()
        if g == 2 and r == 4:
            s = self.sett["Mura"]
            if not s.ceduto and s.vivi():
                self.palla(s)
            self.novita.add((g, r))
        if g == 3 and r == 2:
            self.soffio()
            self.grimjaw_in = None
        if g == 3 and r == 3 and self.P["re_a_terra"]:
            self.delta_morale -= 2
            self.applica_morale()
            self.novita.add((g, r))

    def sorvolo(self):
        self.novita.add((self.g, self.r))
        s = self.sett["Torre Ovest"]
        v = s.vivi() if not s.ceduto else []
        if v and self.P["sorvolo"] == "uno":
            v = [self.bersaglio(s, "caso")]
        for u in v:
            self.danno(u, self.d(4))
        h = self.eroe_di(s)
        if h:
            if self.d(20) + 5 < 25:                 # Volontà di Dara
                h.paura_fino = self.tempo + self.P["paura_round"] - 1
            acido = sum(self.d(4) for _ in range(16))
            h.pf -= acido // 2 if self.d(20) + 11 >= 29 else acido
            if h.pf <= 0:
                h.a_terra = True

    def round(self):
        self.tempo += 1
        self.inizio_round()
        self.riempi()
        self.carte()
        for s in self.sett.values():
            if not s.ceduto and not s.vivi():
                self.cede(s)
        occupati, salvi = self.sceglie_duello()
        if self.g == 3 and self.r == 2:
            # al corno gli eroi corrono al cancello; Dara tira dalla torre
            occupati |= {h for h in self.eroi if h != "Dara"}
        if self.g == 3 and self.r == 3:
            occupati |= {h for h in self.eroi if h != "Dara"}    # un round di corsa per tornare
        piani = []
        for s in self.sett.values():
            if s.ceduto or not s.vivi():
                continue
            h = self.eroe_di(s)
            if h is not None and h.nome == "Dara" and h.gatto and self.politica != "niente" and (
                    self.politica == "bene" or self.scelte.random() < .25):
                h.gatto, h.gatto_fino = False, self.tempo + 3
            gesto, ordini = self.decide(s, occupati)
            if h is None or h.nome in occupati:
                gesto = None
            if gesto:
                if gesto == "comandare":
                    h.comandato_al = self.tempo
                self.decisioni += 1
                k = gesto.split(":")[0]
                self.gesti[h.nome][k] = self.gesti[h.nome].get(k, 0) + 1
            if self.politica != "niente":
                self.decisioni += len(ordini)
            piani.append((s, h, gesto, ordini))
        inflitti = {s.nome: 0 for s, *_ in piani}
        tracce = []
        # prima i gesti che cambiano i numeri o i reparti
        for s, h, gesto, ordini in piani:
            if gesto == "muro":
                h.muro_il = self.g
                salvi = set(salvi) | {s.nome}
            if gesto in ("puntella", "inganno"):
                h.proprio_il = self.g
                if gesto == "puntella" and self.d(20) + 11 >= 15:
                    u = min((x for x in s.vivi() if x.pf < x.max), key=lambda x: x.pf, default=None)
                    if u:
                        u.pf += 1
                        tracce.append(("cura", s, h, u, 1))
                elif gesto == "inganno" and self.d(20) + 22 >= 30:
                    vivi = [e for e in s.campo if e.pf > 0]
                    if vivi:
                        s.ingannato = (max(vivi, key=lambda e: au_di(e, s.campo, False)), h.nome)
            if gesto == "aiuto":
                h.aiuto = False
                self.aiuto[s.nome] = h.nome
            elif gesto in ("cura_massa", "cura_singola"):
                massa = gesto == "cura_massa"
                h.massa += massa
                h.singole += not massa
                u, n = self.cura(s, massa)
                tracce.append(("cura", s, h, u, n))
        # i rossi
        for s, h, gesto, ordini in piani:
            unita = s.vivi()
            nemici, attacchi, difese = self.abbina(s, unita, ordini)
            g = self.grimjaw_in == s.nome
            tiri = []

            def colpisci(e, bonus, t=s, grim=g):
                vivi = [x for x in t.campo if x.pf > 0]
                if e.pf <= 0:
                    if not vivi:
                        return 0, None, None
                    e = min(vivi, key=lambda x: x.pf)
                du = du_di(e, t.campo, grim)
                tiro = self.d(20)
                n = min(fasce_rosso(tiro + bonus - du), e.pf)
                e.pf -= n
                return n, tiro, bonus - du

            if nemici and s.nome in TORRI and not getattr(s, "muta", False):
                inflitti[s.nome] += colpisci(nemici[0], BALISTA)[0]
            if h is not None and gesto and nemici:
                if gesto in ("combattere", "potere"):
                    if gesto == "potere":
                        h.potere = False
                    e = min((x for x in s.campo if x.pf > 0), key=lambda x: x.pf, default=None)
                    if e:
                        n, tiro, mod = colpisci(e, self.bonus_gesto(h, e.tipo, gesto))
                        n += self.punto_eroe(s, h, e, tiro, mod, n)
                        inflitti[s.nome] += n
                        tracce.append(("colpo", s, h, n, s.nome))
                elif gesto == "area":
                    cd = h.area.pop(0)
                    n = self.area(s, cd)
                    inflitti[s.nome] += n
                    tracce.append(("colpo", s, h, n, s.nome))
            if h is not None and gesto and gesto.startswith("vicino:"):
                t = self.sett[gesto.split(":")[1]]
                e = min((x for x in t.campo if x.pf > 0), key=lambda x: x.pf, default=None)
                if e and t.nome in inflitti:
                    n = colpisci(e, self.bonus_gesto(h, e.tipo, "combattere"), t, self.grimjaw_in == t.nome)[0]
                    inflitti[t.nome] += n
                    tracce.append(("colpo", s, h, n, t.nome))
            if h is not None and gesto == "drago":
                if self.rng.random() < self.P["p_drago"]:
                    self.delta_morale += 1
                    self.decisivo[h.nome][self.g - 1] = True
            for u, o, e in attacchi:
                if o == "spezzare":
                    if e.pf > 0:
                        n = min(self.d(4), e.pf)
                        e.pf -= n
                        u.spezzato = True
                        inflitti[s.nome] += n
                    continue
                cmd = 2 if gesto == "comandare" else 0
                n, tiro, mod = colpisci(e, NANI[u.tipo][0] + self.bonus_rosso(s, u, o) + cmd)
                inflitti[s.nome] += n
                if tiro is not None:
                    tiri.append((tiro, mod, n))
            tracce.append(("rossi", s, h, gesto, tiri, difese, ordini))
        if self.P["altrove"] == "si":
            self.rinforza(occupati, inflitti, tracce)
        # i bianchi
        prima_morti = {}
        for voce in [t for t in tracce if t[0] == "rossi"]:
            _, s, h, gesto, tiri, difese, ordini = voce
            g = self.grimjaw_in == s.nome
            cmd = 2 if gesto == "comandare" else 0
            copertura = sum(o == "copertura" for o in ordini)
            coperto = set()
            subiti, ferito = {}, False
            for e, u, o in difese:
                if e.pf <= 0 or u.pf <= 0:
                    continue
                b = NANI[u.tipo][1] + self.bonus_bianco(s, u, o, e) + cmd
                if copertura > len(coperto) and o != "copertura" and u not in coperto:
                    coperto.add(u)
                if u in coperto:
                    b += 2
                serve = 22 + au_di(e, s.campo, g)
                tiro = self.d(20)
                ing = getattr(s, "ingannato", None)
                if ing and ing[0] is e:
                    if fasce_bianco(serve - (tiro + b)) >= u.pf > fasce_bianco(serve - (tiro + b + 2)):
                        self.decisivo[ing[1]][self.g - 1] = True
                    b += 2
                manca = serve - (tiro + b)
                subiti.setdefault(u, []).append((manca, u.pf))
                self.danno(u, fasce_bianco(manca))
                ferito |= manca >= 11
            s.ingannato = None
            if ferito and h is not None:
                self.ferisci(h)
            prima_morti[s.nome] = subiti
        # decisivi: che cosa cambia senza il gesto dell'eroe
        self.decisivi(tracce, inflitti, prima_morti)
        for s, h, gesto, ordini in piani:
            if gesto == "muro" and inflitti[s.nome] < 2:
                self.decisivo["Harbek"][self.g - 1] = True
            if inflitti[s.nome] < 2 and s.nome not in salvi and not s.ceduto:
                self.tacca(s)
            if not s.ceduto and not s.vivi():
                self.cede(s)
            for e in s.campo:
                e.nuovo = False
        self.applica_morale()

    def rinforza(self, occupati, inflitti, tracce):
        """Card DM 24/12: il settore resta perduto, l'eroe continua in un altro. Qui fa «combattere»."""
        for s in self.sett.values():
            h = self.eroe_di(s)
            if not s.ceduto or h is None or h.nome in occupati:
                continue
            bersagli = [t for t in self.sett.values()
                        if t.nome in inflitti and any(e.pf > 0 for e in t.campo)]
            if not bersagli:
                continue
            t = max(bersagli, key=lambda x: sum(e.pf for e in x.campo if e.pf > 0))
            e = min((x for x in t.campo if x.pf > 0), key=lambda x: x.pf)
            du = du_di(e, t.campo, self.grimjaw_in == t.nome)
            n = min(fasce_rosso(self.d(20) + self.bonus_gesto(h, e.tipo, "combattere") - du), e.pf)
            e.pf -= n
            inflitti[t.nome] += n
            self.decisioni += 1
            tracce.append(("colpo", t, h, n, t.nome))

    def punto_eroe(self, s, h, e, tiro, mod, fatti):
        """+4 dopo il tiro. Chi sceglie bene lo spende per salvare la terza tacca."""
        if not h.punto or self.politica in ("niente", "semplice") or tiro is None:
            return 0
        piu = min(fasce_rosso(tiro + mod + 4), fatti + e.pf) - fatti
        if self.politica == "caso":
            if self.scelte.random() >= 1 / 14:
                return 0
        elif not (piu > 0 and fatti < 2 and (s.tacche == 2 or (self.g == 3 and self.r == GIORNI[3]))):
            return 0
        h.punto = False
        piu = max(0, piu)
        e.pf -= piu
        return piu

    def decisivi(self, tracce, inflitti, subiti):
        def segna(nome):
            if nome in self.decisivo:
                self.decisivo[nome][self.g - 1] = True

        for t in tracce:
            if t[0] == "colpo":
                _, s, h, n, dove = t
                if n and inflitti.get(dove, 2) >= 2 > inflitti.get(dove, 2) - n:
                    segna(h.nome)
            elif t[0] == "cura":
                _, s, h, u, n = t
                persi = sum(fasce_bianco(m) for m, _ in subiti.get(s.nome, {}).get(u, []))
                if u is not None and u.pf > 0 and persi >= u.pf + persi - n:
                    segna(h.nome)
            elif t[0] == "rossi":
                _, s, h, gesto, tiri, difese, ordini = t
                aiuto = self.aiuto[s.nome]
                for nome, bonus in ((h.nome if h and gesto == "comandare" else None, 2), (aiuto, self.P["aiuto_bonus"])):
                    if not nome:
                        continue
                    senza = inflitti[s.nome] - sum(n - fasce_rosso(d + mod - bonus) for d, mod, n in tiri
                                                   if n > fasce_rosso(d + mod - bonus))
                    if inflitti[s.nome] >= 2 > senza:
                        segna(nome)
                    for u, lista in subiti.get(s.nome, {}).items():
                        inizio = lista[0][1]
                        con = sum(fasce_bianco(m) for m, _ in lista)
                        no = sum(fasce_bianco(m + bonus) for m, _ in lista)
                        if con < inizio <= no:
                            segna(nome)

    # ---------- la battaglia ----------
    def applica_mina(self):
        """Evento «mina» (ARC08-DEF-2 r.2329-2345, CANONE, con parti INFERRED): sotto ogni
        torre non fermata, al round 1 del Giorno 3: la balista è muta; i reparti della torre
        perdono 1d4 PFU ciascuno senza tiro; il settore parte con una tacca; morale −2."""
        if self.P["mina"] != "pesa":
            return
        for nome in TORRI:
            if self.rng.random() < self.P["p_fermata"]:
                continue
            s = self.sett[nome]
            s.muta = True                                   # INFERRED: la torre cede dalla base
            for u in s.reparti:
                if u.pf > 0:
                    u.pf = max(0, u.pf - self.rng.randint(1, 4))
                    if u.pf == 0:
                        self.persi[2] = True
            self.tacca(s)                                   # una tacca al settore
            self.delta_morale -= 2                          # INFERRED: −2 come un settore che cede
            self.novita.add((3, 1))

    def applica_rampa(self):
        """Evento «rampa del Muro Est» (ARC08-DEF-2 r.1519-1537, r.1555; CANONE, parti INFERRED):
        la rampa di macerie sotto il Muro Est dà ai nemici un accesso in più alla Mura dal
        Giorno 3, se il Coro della Montagna non la fa crollare (CD 22, Scena 4)."""
        if self.P["rampa"] != "intatta":
            return
        self.rampa_intatta = self.rng.random() >= self.P["p_rampa_rotta"]

    def applica_worg(self, s):
        """Evento «aggiramento dei worg» (ARC08-01 r.1267, ARC08-DEF Atlante r.594): nessun
        nemico in più, la carta lupi già nel mazzo arriva per prima nel settore dato."""
        for i, e in enumerate(s.coda):
            if e.tipo == "lupi":
                s.coda.insert(0, s.coda.pop(i))
                return

    def applica_bestia(self):
        """Orsi crudeli attirati dalle carogne (INFERRED, spento di default): al round 2
        del Giorno 2 piombano su un settore a caso e colpiscono i due fronti, 1d4 PFU
        a un reparto nanico e 1d4 a uno dell'orda."""
        if self.P["bestia"] != "si" or self.r != 2 or self.g != 2:
            return
        s = self.sett[self.rng.choice(sorted(self.sett))]
        vivi = s.vivi()
        if vivi:
            self.danno(vivi[self.rng.randrange(len(vivi))], self.rng.randint(1, 4))
        orda = [u for u in s.campo if u.pf > 0]
        if orda:
            u = orda[self.rng.randrange(len(orda))]
            u.pf = max(0, u.pf - self.rng.randint(1, 4))
        self.novita.add((self.g, self.r))

    def giorno(self):
        for s in self.sett.values():
            s.campo, s.tacche, s.ceduto = [], 0, False
            s.muta = False
            s.coda = mazzo(self.rng, self.P["ferocia"])
            for u in s.reparti:
                u.spezzato = False
        for h in self.eroi.values():
            h.nuovo_giorno()
        self.aiuto = {n: None for n in SETTORI}
        self.gorthak_in_campo, self.grimjaw_in = False, None
        if self.g == 1 and self.P["worg"] == "fianco":
            senza = [n for n in SETTORI if n not in self.sett or self.sett[n].eroe is None]
            dove = senza[0] if senza else "Torre Est"
            if dove in self.sett:
                self.applica_worg(self.sett[dove])
        if self.g == 3:
            self.applica_mina()
            self.applica_rampa()
        for self.r in range(1, GIORNI[self.g] + 1):
            self.applica_bestia()
            self.round()
        self.tacche_ieri = {n: s.tacche for n, s in self.sett.items()}
        self.notte()

    def gioca(self):
        for self.g in (1, 2, 3):
            self.giorno()
        br = [g for g, _ in self.brecce]
        base = [u for s in self.sett.values() for u in s.reparti if not u.extra]
        vivi = sum(u.pf > 0 for u in base)
        b12 = sum(g < 3 for g in br)
        usciti = (self.gorthak != "atteso") + (self.grimjaw != "atteso")
        obiettivi = {                       # 0 pieno, 1 parziale, 2 fallito (ARC08-19 r.243-246)
            "breccia": min(2, b12),
            "comandanti": 2 - usciti,
            "cantitrici": 0 if self.mura_g2 is None else 2 if self.mura_g2 <= 3 else 1,
            "posizioni": 0 if vivi >= 0.75 * len(base) else 1 if vivi >= len(base) / 3 else 2,
        }
        return {
            "round": self.tempo,
            "novita": len(self.novita),
            "brecce_g": [br.count(g) for g in (1, 2, 3)],
            "persi_g": list(self.persi),
            "senza_brecce12": b12 == 0,
            "obiettivi": obiettivi,
            "vivi": vivi,
            "gorthak": self.gorthak,
            "grimjaw": self.grimjaw,
            "gesti": self.gesti,
            "decisivo": self.decisivo,
            "d20": self.d20,
            "decisioni": self.decisioni,
        }
