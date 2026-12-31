"""Test della battaglia media (battaglia_media.py): le regole di ARC08-08 e l'obiettivo, 6-8 su 10."""
import random

import pytest

import battaglia_media as B
import duello_capitano as D


def partita(pol=1, dado=lambda n: 10, **cfg):
    return B.Partita(random.Random(1), pol, cfg, dado)


@pytest.mark.parametrize("m,n", [(-1, 0), (0, 1), (4, 1), (5, 2), (9, 2), (10, 3)])
def test_tabella_del_rosso(m, n):
    assert B.rosso(m) == n


@pytest.mark.parametrize("m,n", [(0, 0), (1, 1), (5, 1), (6, 2), (10, 2), (11, 3)])
def test_tabella_del_bianco(m, n):
    assert B.bianco(m) == n


def test_le_probabilita_del_duello_sono_quelle_misurate():
    for h, p in B.DUELLO.items():
        assert abs(D.misura(h, 10000)["vinti"] - 100 * p) <= 2, h


@pytest.mark.parametrize("pol", [.6, .7])
def test_vincibile_da_sei_a_otto_su_dieci(pol):
    assert 60 <= B.misura(pol, 4000)["vinte"] <= 80


def test_meno_di_quattro_e_una_tacca_e_il_muro_la_evita():
    p = partita(gesti=False, duello=False)
    ordini = dict.fromkeys(B.EROI, "T")
    p.settore("mulino", 0, 0, {}, set(), ordini, set(), False)
    p.settore("granaio", 0, 0, {}, set(), ordini, set(), True)
    assert p.tacche == dict(mulino=1, granaio=0)


def test_tre_tacche_e_il_settore_cede():
    p = partita(gesti=False, duello=False)
    p.tacche["mulino"] = 2
    p.settore("mulino", 0, 0, {}, set(), dict.fromkeys(B.EROI, "T"), set(), False)
    assert "mulino" in p.ceduto and p.morale == 0


def test_urgenza_nala_basta_da_sola():
    p = partita()
    for n in (1, 2, 3):
        p.round(n)
    assert p.urgenza and p.usi.get(("Nala", "comb"), 0) + p.usi.get(("Nala", "com"), 0) + p.usi[("Nala", "canto")] == 2


def test_urgenza_mancata_toglie_due_di_morale():
    p = partita(pol=0)
    p.r.sample = lambda *a: []
    p.morale = 2
    for s in p.campo:
        p.sold.update(dict.fromkeys(B.EROI, 99))
    p.round(3)
    assert p.urgenza is False and p.morale in (0, -2)  # -2 se nello stesso round cede un settore


def test_il_duello_una_volta_sola_e_vinto_da_due_di_morale():
    p = partita(urgenza=99)
    p.r.random = lambda: 0.0  # sceglie bene, vince il duello
    p.sold.update(dict.fromkeys(B.EROI, 99))
    for n in (1, 2, 3, 4):
        p.round(n)
    assert p.duello is True and p.capitano == "cacciato" and p.morale == 4
    p.round(5)
    assert p.duello is True and p.morale == 4


def test_chi_va_all_urgenza_non_sfida_nello_stesso_round():
    p = partita(pol=0, urgenza=4)
    p.r.sample = lambda *a: list(B.EROI[:3])
    p.r.random = lambda: 0.0  # la sfida parte appena c'e' qualcuno libero
    visti = []
    p.chi_sfida = lambda liberi: visti.append(list(liberi)) or liberi[0]
    p.bene = lambda: False
    p.round(4)
    assert visti == [["Nala"]]
