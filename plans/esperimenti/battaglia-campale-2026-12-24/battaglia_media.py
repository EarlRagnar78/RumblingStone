#!/usr/bin/env python3
"""Prova a tavolino della battaglia media (ARC08-08, ARC08-09): il mulino e il granaio.
Regole di ARC08-18 con le regole di prova scritte in ARC08-09 §7.

Due settori, un reparto e un eroe per giocatore, sei round. Il duello col
capitano e' una probabilita' (DUELLO), presa da duello_capitano.py: un test
controlla che le due misure restino d'accordo.

pol = quota di scelte ragionevoli, il resto a caso, come in scaramuccia.py.
Le scelte ragionevoli guardano un round solo: non e' il gioco ottimo.

Uso: python3 battaglia_media.py [--n 20000]
"""
import argparse
import random

EROI = ("Yrsa", "Harbek", "Dara", "Nala")
SETTORE = dict(Yrsa="mulino", Nala="mulino", Harbek="granaio", Dara="granaio")
BONUS = dict(Yrsa=23, Harbek=13, Dara=20, Nala=14)  # ARC08-18 §11
# AU, DU (ARC08-18 §11) e soldati, meno del reparto intero: regola di prova
REPARTI = dict(Yrsa=(11, 22, 6), Harbek=(10, 21, 6), Dara=(9, 18, 6), Nala=(10, 21, 6))
VETERANI = ("Harbek", "Nala")  # Tenere +6 invece di +4
# AU, DU, PFU di ARC08-18 §11: i Fanti sono i guerrieri, i Picchieri gli hobgoblin
NEMICI = dict(F=(8, 20, 11), P=(12, 22, 10))
# probabilita' che il duello sia vinto, da duello_capitano.py
DUELLO = {("Yrsa",): .64, ("Harbek",): .75, ("Dara",): .71, ("Nala",): .66}
CFG = dict(round=6, morale=2, code=dict(mulino="FF", granaio="FF"), urgenza=3, costo=2,
           capitano=4, ultimo=6, posto="mulino", tacca=4, muro=True, competenza=True, duello=True,
           soldati=None, gesti=True)


def rosso(m):
    """Tabella unica, colonna del rosso: m = totale meno difesa."""
    return 0 if m < 0 else 1 if m < 5 else 2 if m < 10 else 3


def bianco(m):
    """Tabella unica, colonna del bianco: m = assalto meno totale."""
    return 0 if m <= 0 else 1 if m <= 5 else 2 if m <= 10 else 3


class Partita:
    def __init__(self, rng, pol, cfg=None, dado=None):
        self.r, self.pol, self.c = rng, pol, dict(CFG, **(cfg or {}))
        self.d = dado or (lambda n: rng.randint(1, n))
        self.sold = {h: (self.c["soldati"] or {}).get(h, REPARTI[h][2]) for h in EROI}
        self.pieno = dict(self.sold)
        self.code = {s: list(c) for s, c in self.c["code"].items()}
        self.campo = {s: [self._entra(s), self._entra(s)] for s in self.code}
        self.tacche = dict(mulino=0, granaio=0)
        self.ceduto = {}
        self.morale = self.c["morale"]
        self.canto = False
        self.capitano = "assente"  # assente, in campo, cacciato, resta (duello perso)
        self.feriti, self.comandava = set(), set()
        self.area, self.muro, self.cura = 2, self.c["muro"], True
        self.duello = self.urgenza = None
        self.usi = {}

    def _entra(self, s):
        return list(NEMICI[self.code[s].pop(0) if self.code[s] else "P"])

    def bene(self):
        return self.r.random() < self.pol

    def ordine(self, h):
        """T tenere, C colpire, K caricare."""
        if not self.bene():
            return self.r.choice("TCK")
        return "T" if self.sold[h] <= 2 else "C"

    def chi_sfida(self, liberi):
        return self.r.choice(liberi)

    def gesto(self, h, s, comandato):
        """Il gesto di h nel settore s. Comandare mai due round di fila."""
        ops = ["comb"]
        if h not in self.comandava and not comandato:
            ops.append("com")
        if s == SETTORE[h]:  # incantesimi e canto valgono per il proprio settore
            if h == "Nala" and not self.canto:
                ops.append("canto")
            if h == "Harbek":
                ops += ["area"] * (self.area > 0) + ["cura"] * self.cura + ["muro"] * bool(self.muro)
        if not self.bene():
            return self.r.choice(ops)
        if "canto" in ops:
            return "canto"
        if "muro" in ops and self.tacche[s] == 2:
            return "muro"
        if "area" in ops:
            return "area"
        if "cura" in ops and any(0 < self.sold[k] <= self.pieno[k] - 3 for k in EROI if SETTORE[k] == s):
            return "cura"
        if h in ("Harbek", "Nala") and "com" in ops:
            return "com"
        return "comb"

    def gioca(self):
        for n in range(1, self.c["round"] + 1):
            self.round(n)
            if len(self.ceduto) == 2:
                return self.esito(n)
        return self.esito(self.c["round"])

    def esito(self, n):
        return dict(ceduti=len(self.ceduto), round=n, duello=self.duello, urgenza=self.urgenza, morale=self.morale,
                    soldati=sum(self.sold.values()), distrutti=sum(v <= 0 for v in self.sold.values()), usi=self.usi)

    def round(self, n):
        c = self.c
        in_piedi = [s for s in self.campo if s not in self.ceduto]
        # 1. entrano i nemici nei posti vuoti; entra il capitano
        for s in in_piedi:
            self.campo[s] = [e if e[2] > 0 else self._entra(s) for e in self.campo[s]]
        if n == c["capitano"]:
            self.capitano = "in campo"
        liberi = list(EROI)
        senza_tacca = set()
        # 2. l'urgenza: due eroi, o Nala da sola con Ispirare Competenza
        if n == c["urgenza"]:
            if self.bene():
                va = ["Nala"] if c["competenza"] else ["Harbek", "Nala"]
            else:
                va = self.r.sample(EROI, self.r.choice((0, 1, 2)))
            self.urgenza = len(va) >= 2 or (c["competenza"] and va == ["Nala"])
            liberi = [h for h in liberi if h not in va]
            if not self.urgenza:
                self.morale -= c["costo"]
        # 3. la sfida: una volta sola, un eroe; il settore del duello non prende tacche
        if c["duello"] and self.capitano == "in campo" and self.duello is None and liberi and n <= c["ultimo"]:
            if self.bene() or self.r.random() < 1 / 3:
                chi = self.chi_sfida(liberi)
                liberi = [h for h in liberi if h != chi]
                self.duello = self.r.random() < DUELLO[(chi,)]
                senza_tacca.add(c["posto"])
        # il duello si gioca prima dei dadi, ma l'esito vale dal conto
        aiuto = 1 if self.capitano != "assente" and self.capitano != "cacciato" else 0
        m = max(-2, min(2, self.morale))
        gesti, comandati = {}, set()
        for h in liberi if c["gesti"] else []:
            s = SETTORE[h] if SETTORE[h] in in_piedi else in_piedi[0]
            if h == "Dara" and len(in_piedi) == 2 and self.bene() and self.tacche["mulino"] > self.tacche["granaio"]:
                s = "mulino"  # Dara tira anche nell'altro settore (libretto, §5)
            g = "comb" if s != SETTORE[h] and SETTORE[h] in in_piedi else self.gesto(h, s, s in comandati)
            gesti[h] = (s, g)
            self.usi[(h, g)] = self.usi.get((h, g), 0) + 1
            if g == "com":
                comandati.add(s)
            elif g == "canto":
                self.canto = True
            elif g == "muro":
                self.muro = False
                senza_tacca.add(s)
        self.comandava = {h for h, (s, g) in gesti.items() if g == "com"}
        ordini = {h: self.ordine(h) for h in EROI if self.sold[h] > 0 and SETTORE[h] in in_piedi}
        feriti = set()
        for s in in_piedi:
            self.settore(s, m, aiuto, gesti, comandati, ordini, feriti, s in senza_tacca)
        self.feriti = feriti
        # 4. il conto: morale dal round dopo
        if n >= c["capitano"] and self.duello and self.capitano == "in campo":
            self.capitano = "cacciato"
            self.morale += 2
        elif self.duello is False and self.capitano == "in campo":
            self.capitano = "resta"
        self.morale = max(-5, min(5, self.morale))

    def settore(self, s, m, aiuto, gesti, comandati, ordini, feriti, senza_tacca):
        campo, tolti = self.campo[s], 0
        miei = [h for h in EROI if SETTORE[h] == s]
        vivi = [h for h in miei if self.sold[h] > 0]
        extra = m + (1 if self.canto and s == SETTORE["Nala"] else 0) + (2 if s in comandati else 0)

        def scelto():
            v = [e for e in campo if e[2] > 0]
            return None if not v else min(v, key=lambda e: (e[1], e[2])) if self.bene() else self.r.choice(v)

        def togli(e, q):
            q = min(q, e[2])
            e[2] -= q
            return q

        for h, (dove, g) in gesti.items():
            if dove != s:
                continue
            e = scelto()
            if g == "comb" and e:
                b = BONUS[h] - (2 if h in self.feriti else 0)
                tolti += togli(e, rosso(self.d(20) + b - e[1] - aiuto))
            elif g == "area":
                self.area -= 1
                if e:
                    q = self.d(4) + 1
                    tolti += togli(e, q // 2 if self.d(20) >= 17 else q)
            elif g == "cura":
                self.cura = False
                k = min(vivi or miei, key=lambda x: self.sold[x] - self.pieno[x])
                if self.sold[k] > 0:
                    self.sold[k] = min(self.pieno[k], self.sold[k] + self.d(4))
        for h in vivi:
            o = ordini[h]
            if o == "T":
                continue
            e = campo[miei.index(h)]
            e = e if e[2] > 0 else scelto()
            if e:
                tolti += togli(e, rosso(self.d(20) + REPARTI[h][0] + extra + (2 if o == "K" else 0) - e[1] - aiuto))
        for i, e in enumerate(campo):
            if e[2] <= 0:
                continue
            h = miei[i] if miei[i] in vivi else next((k for k in vivi if k != miei[i]), None)
            if h is None:
                break
            mod = {"T": 6 if h in VETERANI else 4, "C": 0, "K": -2}[ordini[h]]
            q = bianco(22 + e[0] + aiuto - (self.d(20) + REPARTI[h][1] + extra + mod))
            if q == 3 and h in gesti:
                feriti.add(h)
            self.sold[h] -= q
        for h in vivi:
            if self.sold[h] <= 0:
                self.sold[h] = 0
                self.morale -= 1
        if tolti < self.c["tacca"] and not senza_tacca and any(e[2] > 0 for e in campo):
            self.tacche[s] += 1
        if self.tacche[s] >= 3 or not any(self.sold[h] > 0 for h in miei):
            self.ceduto[s] = True
            self.morale -= 2


def misura(pol, n=20000, seme=1372, **cfg):
    rng = random.Random(seme)
    e = [Partita(rng, pol, cfg).gioca() for _ in range(n)]

    def pc(f):
        return round(100 * sum(map(f, e)) / n)
    return dict(vinte=pc(lambda x: x["ceduti"] == 0), meta=pc(lambda x: x["ceduti"] == 1),
                perse=pc(lambda x: x["ceduti"] == 2), duello=pc(lambda x: x["duello"] is True),
                reparto_perso=pc(lambda x: x["distrutti"] > 0), soldati=round(sum(x["soldati"] for x in e) / n, 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=20000)
    n = ap.parse_args().n
    print("scelte buone:", *(f"\n  {p:.0%} {misura(p, n)}" for p in (1, .7, .6, .5, 0)))
    for titolo, cfg in (("tacca sotto 2, come nel libretto", dict(tacca=2)), ("tacca sotto 3", dict(tacca=3)),
                        ("morale di partenza 1", dict(morale=1)), ("morale di partenza 0", dict(morale=0)),
                        ("senza Muro di Pietra", dict(muro=False)),
                        ("senza Ispirare Competenza (vanno in due)", dict(competenza=False)),
                        ("il capitano non e' mai sfidato", dict(duello=False)),
                        ("nessun gesto", dict(gesti=False)),
                        ("cinque round", dict(round=5)), ("sette round", dict(round=7))):
        print(titolo, *(f"\n  {p:.0%} {misura(p, n // 2, **cfg)}" for p in (1, .6, 0)))


if __name__ == "__main__":
    main()
