"""Test del duello col capitano (duello_capitano.py): i numeri vengono dalle schede, l'obiettivo e' misurato."""
import math
import random
import re
from pathlib import Path

import duello_capitano as D

RADICE = Path(__file__).resolve().parents[3]
SCHEDA = (RADICE / "Bestiario/mostri/teschio-nero-commander-cr10.md").read_text(encoding="utf-8")


def test_il_capitano_e_la_scheda_del_bestiario_in_ira():
    c = D.CAPITANO
    assert c["ca"] == int(re.search(r"^ca: (\d+)", SCHEDA, re.M)[1]) - 2
    assert c["pf"] == int(re.search(r"^pf: (\d+)", SCHEDA, re.M)[1]) + 20  # +4 Cos su 10 DV
    a, b, dado, fisso, fuoco = map(int, re.search(r"Spada lunga \+1 infuocata \(.*?\): \+(\d+)/\+(\d+), 1d(\d+)\+(\d+)\+1d(\d+)", SCHEDA).groups())
    assert c["attacchi"] == (a + 2, b + 2)  # +4 For in ira: mod da +5 a +7
    assert c["danni"] == math.floor(dado / 2 + 0.5 + fisso + 2 + fuoco / 2 + 0.5)  # medie dei due dadi, +2 For in ira (una mano)
    rifl, vol = map(int, re.search(r"Rifl \+(\d+), Vol \+(\d+)", SCHEDA).groups())
    assert (c["rifl"], c["vol"]) == (rifl, vol + 2)


def test_almeno_tre_eroi_su_quattro_fra_40_e_80():
    v = {n: D.misura((n,), 6000)["vinti"] for n in D.EROI}
    assert sum(40 <= x <= 80 for x in v.values()) >= 3, v


def test_in_due_si_vince_piu_che_da_soli():
    for a, b in (("Yrsa", "Nala"), ("Harbek", "Dara")):
        assert D.misura((a, b), 3000)["vinti"] > max(D.misura((x,), 3000)["vinti"] for x in (a, b))


def test_movimento_e_attacchi():
    att = (20, 15)
    d = D.Duello(("Yrsa",), random.Random(1), gelo=False)
    assert d.verso(1, 0, 4, att) == (1, att)
    assert d.verso(2, 0, 4, att) == (1, att)
    assert d.verso(5, 0, 4, att) == (1, (20,))
    assert d.verso(9, 0, 4, att) == (1, (22,))
    assert d.verso(10, 0, 4, att) == (2, ())


def test_il_canale_conta_due_e_ferma_la_carica():
    att = (20, 15)
    d = D.Duello(("Yrsa",), random.Random(1))
    assert d.verso(9, 6, 4, att) == (7, (20,))  # 8 e il ghiaccio: tre quadretti
    assert d.verso(9, 2, 4, att) == (3, ())  # sette quadretti, ma niente carica
    assert d.verso(8, 6, 4, att) == (7, (20,))  # il passo sul ghiaccio non c'e'


def test_la_pedana_da_due_a_chi_sta_sopra():
    d = D.Duello(("Yrsa",), random.Random(1), piano=dict(Yrsa="pedana"))
    d.turno_eroe("Yrsa")
    assert d.pos["Yrsa"] == D.PEDANA and d.alto("Yrsa") == 2


def test_il_carico_una_volta_danni_fissi_e_un_attacco_solo():
    d = D.Duello(("Dara",), random.Random(1), piano=dict(Dara="carico"))
    d.d20 = lambda: 1  # manca sempre
    d.cap, d.mosso = 1, True
    d.turno_eroe("Dara")
    assert d.vita == D.CAPITANO["pf"] - D.CARICO and d.giu and not d.carico
    colpi = []
    d.colpisce = lambda b, ca: bool(colpi.append(b))
    d.turno_capitano()
    assert colpi == [20] and not d.giu


def test_ogni_eroe_da_solo_resta_in_una_fascia_con_ogni_piano_sensato():
    for h, p in (("Yrsa", "pedana"), ("Harbek", "carico"), ("Dara", "carico"), ("Nala", "carico")):
        assert 60 <= D.misura((h,), 6000, piano={h: p})["vinti"] <= 86, h


def test_il_carro_copre_finche_il_capitano_non_si_muove():
    d = D.Duello(("Dara",), random.Random(1))
    d.d20 = lambda: 6  # 6 + 18 = 24: colpisce 21, non 25
    d.turno_eroe("Dara")
    assert d.vita == D.CAPITANO["pf"]
    d.mosso = True
    d.turno_eroe("Dara")
    assert d.vita == D.CAPITANO["pf"] - 20


def test_barriera_schivata_non_fa_danno_e_colpo_infuocato_dimezza():
    d = D.Duello(("Harbek",), random.Random(1))
    d.d20 = lambda: 20
    d.turno_eroe("Harbek")
    assert d.vita == D.CAPITANO["pf"] - 21
    d.turno_eroe("Harbek")
    assert d.vita == D.CAPITANO["pf"] - 21
    assert d.inc == 0


def test_la_suggestione_vuole_nove_quadretti():
    d = D.Duello(("Nala",), random.Random(1))
    d.d20 = lambda: 8  # 8 + 7 = 15, contro 16
    d.turno_eroe("Nala")
    assert d.sug == 2 and not d.via  # da 14 quadretti ne fa 4: e' ancora a 10
    d.turno_eroe("Nala")
    assert d.via and d.sug == 1
