#!/usr/bin/env python3
"""Il duello col capitano della battaglia media (ARC08-08, ARC08-09): chi lo vince, da solo e in coppia.

Viene da ../scontri-epici-pregen-2026-11-25/simula_scontri_epici.py: iniziativa,
pf e CA degli eroi, tiro per colpire, Riflessi con l'1 e il 20 naturali. Qui si
aggiunge quello che al tavolo si vede: i quadretti. Regole di prova del foglio
dei giocatori:

- il luogo ha tre cose. Un canale gelato taglia il campo: conta due quadretti e non
  si carica attraverso. Sulla sponda degli eroi c'e' una pedana: salirci conta due, e
  da' +2 a colpire chi sta sotto. Accanto alla partenza c'e' la fune di un carico
  appeso: mollarla vale come muoversi (resta un attacco solo, niente incantesimi),
  una volta; chi sta sotto prende CARICO danni e cade. Chi e' a terra si prende +4 da
  chi lo attacca, e nel suo turno, rialzandosi, fa un attacco solo;
- quattro giri, distanza di partenza 14 quadretti, una diagonale vale uno;
- danni fissi (la media, arrotondata in giu'), niente critici;
- a un quadretto di distanza dal bersaglio si fanno tutti gli attacchi; entro il
  movimento uno; entro il doppio la carica, uno con +2; piu' lontano si corre;
- finche' il capitano non si e' mosso sta dietro il carro: 25 contro le frecce;
- Harbek ha gia' addosso il potere divino; Yrsa non usa la Sfida;
- si vince abbattendolo o mandandolo via con Suggestione entro il quarto giro.

Il capitano e' Bestiario/mostri/teschio-nero-commander-cr10.md, senza nome e
senza fazione, gia' in ira (+4 For e Cos, +2 Volonta', -2 CA). Va sempre
dall'eroe piu' vicino. Gli eroi seguono un piano (PIANI) e per il
resto fanno la cosa ovvia: Harbek i due
incantesimi e poi il martello, Nala le due Suggestioni e poi lo stocco.

Uso: python3 duello_capitano.py [--n 20000]
"""
import argparse
import importlib.util
import itertools
import random
from pathlib import Path

VECCHIO = Path(__file__).resolve().parents[1] / "scontri-epici-pregen-2026-11-25" / "simula_scontri_epici.py"
_spec = importlib.util.spec_from_file_location("simula_scontri_epici", VECCHIO)
epici = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(epici)

EROI = ("Yrsa", "Harbek", "Dara", "Nala")
PF = {n: epici.EROI[n]["pf"] + (12 if n == "Harbek" else 0) for n in EROI}  # potere divino: +12 pf
CA = {n: epici.EROI[n]["ca"] for n in EROI}
INIZ = {n: epici.EROI[n]["iniz"] for n in EROI}
PASSI = dict(Yrsa=6, Harbek=4, Dara=4, Nala=4)  # quadretti da 1,5 m (ARC08-15)
MISCHIA = dict(Yrsa=((23, 18, 13), 15), Harbek=((20, 15, 10), 12), Nala=((14, 9), 6))
CAPITANO = dict(ca=21, carro=25, pf=115, attacchi=(20, 15), danni=18, passi=4, iniz=1, rifl=4, vol=7)
GELO = (7,)  # quadretti dalla partenza degli eroi: colonna 9 della mappa
PEDANA = 6  # colonna 8
SOTTO = (1, 2)  # colonne 3 e 4, sotto il carico; la fune si raggiunge dalle colonne 1 e 2
CARICO = 24
ALTO = 2
# avanti: ignora pedana e carico. pedana: ci corre e combatte da li'. carico: resta alla fune
PIANI = ("avanti", "pedana", "carico")
CFG = dict(gelo=True, giri=4, distanza=14, suggestioni=2, incantesimi=2, sfida=False, fugge_a_meta=False)


class Duello:
    def __init__(self, nomi, rng, piano=None, **cfg):
        self.c = dict(CFG, **cfg)
        self.r, self.nomi = rng, nomi
        self.pf = {n: PF[n] for n in nomi}
        self.pos = {n: 0 for n in nomi}
        self.cap = self.c["distanza"]
        self.vita = CAPITANO["pf"]
        self.mosso = self.via = self.giu = False
        self.piano, self.carico = piano or {}, True
        self.sug, self.inc = self.c["suggestioni"], self.c["incantesimi"]

    def d20(self):
        return self.r.randint(1, 20)

    def colpisce(self, bonus, ca):
        t = self.d20()
        return t == 20 or (t > 1 and t + bonus >= ca)

    def salva(self, bonus, cd):
        t = self.d20()
        return t == 20 or (t > 1 and t + bonus >= cd)

    def costo(self, casa, sale=False):
        """Quanto conta entrare in un quadretto."""
        return 2 if (self.c["gelo"] and casa in GELO) or (sale and casa == PEDANA) else 1

    def verso(self, da, a, passi, attacchi, sale=False):
        """Va accanto ad a: dove arriva, e con quali attacchi (passo, movimento, carica, corsa)."""
        v = 1 if a > da else -1
        via = list(range(da + v, a, v))
        conti = [self.costo(x, sale) for x in via]
        if sum(conti) <= 1:
            return a - v, attacchi
        if sum(conti) <= passi:
            return a - v, attacchi[:1]
        if sum(conti) <= 2 * passi and max(conti) == 1:
            return a - v, (attacchi[0] + 2,)
        return self.cammina(da, via, conti, 2 * passi), ()

    @staticmethod
    def cammina(da, via, conti, passi):
        for x, c in zip(via, conti):
            if c > passi:
                break
            passi -= c
            da = x
        return da

    def turno_capitano(self):
        vivi = [n for n in self.nomi if self.pf[n] > 0]
        n = min(vivi, key=lambda k: (abs(self.cap - self.pos[k]), self.pf[k]))
        self.mosso = True
        if self.giu:  # rialzarsi e' il suo movimento: resta il passo e un attacco
            self.giu = False
            dove, att = self.verso(self.cap, self.pos[n], 1, CAPITANO["attacchi"][:1])
            if att == CAPITANO["attacchi"][:1]:
                self.cap = dove
            else:
                att = ()
        else:
            self.cap, att = self.verso(self.cap, self.pos[n], CAPITANO["passi"], CAPITANO["attacchi"])
        for b in att:
            if self.pf[n] > 0 and self.colpisce(b, CA[n]):
                self.pf[n] -= CAPITANO["danni"]

    def alto(self, n):
        return ALTO if self.pos[n] == PEDANA and self.cap != PEDANA else 0

    def turno_eroe(self, n):
        piano = self.piano.get(n, "avanti")
        if piano == "pedana" and self.pos[n] < PEDANA and self.cap > PEDANA:
            via = list(range(self.pos[n] + 1, PEDANA + 1))
            self.pos[n] = self.cammina(self.pos[n], via, [self.costo(x, True) for x in via], 2 * PASSI[n])
            return
        solo_uno = False
        magie = (n == "Harbek" and self.inc) or (n == "Nala" and self.sug)
        if piano == "carico" and self.carico and not magie and self.pos[n] <= 0 and self.cap in SOTTO and not any(
                self.pos[k] in SOTTO for k in self.nomi if self.pf[k] > 0):
            self.carico = False
            self.giu = True
            self.vita -= CARICO
            solo_uno = True  # mollare la fune vale come muoversi
        dist = abs(self.cap - self.pos[n])
        v = 1 if self.cap > self.pos[n] else -1
        if n == "Dara":
            if dist == 1 and not solo_uno:  # il passo indietro
                self.pos[n] -= v
                dist = 2
            k = (1 if dist <= 6 else 0) + self.alto(n) + (4 if self.giu else 0)
            for b in (18,) if solo_uno else (18, 18, 13, 8):
                if self.colpisce(b + k, CAPITANO["ca"] if self.mosso else CAPITANO["carro"]):
                    self.vita -= 11 if dist <= 6 else 10
            return
        if n == "Harbek" and self.inc:
            self.inc -= 1
            primo = self.inc == self.c["incantesimi"] - 1
            if primo:  # colpo infuocato: chi riesce dimezza
                self.vita -= 21 if self.salva(CAPITANO["rifl"], 21) else 42
            elif not self.salva(CAPITANO["rifl"], 22):  # barriera di lame: chi riesce la schiva
                self.vita -= 42
            return
        if n == "Nala" and self.sug:
            if dist > 9 and piano != "carico":
                self.pos[n] += v * min(PASSI[n], dist - 9)
            elif dist == 1 and piano != "carico":
                self.pos[n] -= v
            if abs(self.cap - self.pos[n]) <= 9:
                self.sug -= 1
                self.via = not self.salva(CAPITANO["vol"], 16)
            return
        att, danni = MISCHIA[n]
        if piano == "carico" and self.carico and dist > 1:
            return  # aspetta alla fune
        self.pos[n], att = self.verso(self.pos[n], self.cap, PASSI[n], att)
        for b in att[:1] if solo_uno else att:
            if self.colpisce(b + self.alto(n) + (4 if self.giu else 0), CAPITANO["ca"]):
                self.vita -= danni + (18 if n == "Yrsa" and self.c["sfida"] else 0)

    def gioca(self):
        """(vinto, giri giocati, eroi a terra)."""
        ordine = sorted([(self.d20() + INIZ[n], self.r.random(), n) for n in self.nomi]
                        + [(self.d20() + CAPITANO["iniz"], self.r.random(), None)], reverse=True)
        fine = CAPITANO["pf"] / 2 if self.c["fugge_a_meta"] else 0
        for giro in range(1, self.c["giri"] + 1):
            for _, _, n in ordine:
                if n is None:
                    self.turno_capitano()
                elif self.pf[n] > 0:
                    self.turno_eroe(n)
                giu = sum(p <= 0 for p in self.pf.values())
                if self.via or self.vita <= fine:
                    return True, giro, giu
                if giu == len(self.nomi):
                    return False, giro, giu
        return False, self.c["giri"], sum(p <= 0 for p in self.pf.values())


def misura(nomi, n=20000, seme=1372, piano=None, **cfg):
    rng = random.Random(f"{seme}{nomi}")
    e = [Duello(nomi, rng, piano, **cfg).gioca() for _ in range(n)]
    return dict(vinti=round(100 * sum(x[0] for x in e) / n), giri=round(sum(x[1] for x in e) / n, 1),
                a_terra=round(100 * sum(x[2] > 0 for x in e) / n))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=20000)
    n = ap.parse_args().n
    squadre = [(x,) for x in EROI] + list(itertools.combinations(EROI, 2))
    print("vinti %, giri medi, almeno un eroe a terra %; un piano per eroe")
    for s in squadre:
        print(f"\n{'+'.join(s)}   (senza canale, pedana e carico: {misura(s, n, gelo=False)['vinti']})")
        for p in itertools.product(PIANI, repeat=len(s)):
            m = misura(s, n, piano=dict(zip(s, p)))
            print(f"  {' / '.join(p):18} {m['vinti']:3} {m['giri']:4} {m['a_terra']:3}")
    for titolo, cfg in (("tre giri", dict(giri=3)), ("cinque giri", dict(giri=5)),
                        ("con la Sfida di Yrsa", dict(sfida=True)),
                        ("fugge a meta' pf, come nel libretto", dict(fugge_a_meta=True))):
        print(f"\n{titolo}, piano avanti:", *(f"{h} {misura((h,), n, **cfg)['vinti']}" for h in EROI))


if __name__ == "__main__":
    main()
