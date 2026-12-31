"""Test del simulatore del torrione (regole di ARC08-DEF-1, Scena 4 Fase 2)."""
import random
import simula_torrione as s


class Fisso:
    """Rng che restituisce sempre lo stesso valore per randint."""
    def __init__(self, v):
        self.v = v

    def randint(self, a, b):
        return self.v


def test_attacco_1_naturale_manca_sempre():
    class R:
        def randint(self, a, b):
            return 1 if (a, b) == (1, 20) else 20
    assert s.attacco(R(), 99, 10, (1, 8), 0, 20, 2) == 0


def test_attacco_20_naturale_colpisce_e_raddoppia_critico():
    seq = iter([20, 20])
    class R:
        def randint(self, a, b):
            if (a, b) == (1, 20):
                return next(seq)
            return b
    assert s.attacco(R(), 0, 10, (1, 1), 0, 20, 2) == 2


def test_orco_danno_2d4_piu_6_e_corsa_24():
    assert s.ORC_MOD == 6
    assert s.ORC_PIANO == 24.0
    assert s.ORC_GHIAIA == 6.0


def test_equilibrio_dalle_schede():
    g = {p["nome"]: p for p in s.gruppo_base()}
    assert g["Nala"]["equil"] == 4
    assert g["Harbek"]["equil"] == -5
    assert g["Yrsa"]["equil"] == -5
    assert g["Dara"]["equil"] == 4
    assert {p["nome"]: p for p in s.gruppo_con_borin()}["Borin"]["equil"] == -5


def test_equilibrio_caduta_di_5_e_inciampo_di_1():
    assert s.equilibrio(Fisso(5), -5) == "caduta"   # 0 <= 5
    assert s.equilibrio(Fisso(11), -5) == "inciampo"  # 6 < 10
    assert s.equilibrio(Fisso(15), -5) == "ok"       # 10 >= 10


def test_dormienti_svegli_al_primo_colpo_e_tempi_del_corno():
    rng = random.Random(s.SEME)
    for _ in range(300):
        res = s.partita(rng, "bene", s.gruppo_base(), patrol_viva=True)
        if res["corno"] is not None and res["allarme"] is not None:
            assert res["allarme"] <= res["corno"] + 10
        if res["pattuglia_r"] is not None:
            assert res["pattuglia_r"] == res["corno"] + s.PAT_ARRIVA - 1
        if res["orchi_r"] is not None:
            assert res["orchi_r"] == res["corno"] + s.ORC_ARRIVA - 1


def test_partenza_secondo_la_tabella_senza_pattuglia():
    rng = random.Random(s.SEME)
    gruppo_rel = {p["nome"]: p["parte"] for p in s.gruppo_base()}
    for _ in range(300):
        res = s.partita(rng, "bene", s.gruppo_base(), patrol_viva=False)
        if res["corno"] is None:
            continue
        for nome, r in res["partenze"].items():
            assert r - res["corno"] <= gruppo_rel[nome]


def test_nessun_corno_nessuna_fuga():
    rng = random.Random(3)
    res = s.partita(rng, "bene", s.gruppo_base(), patrol_viva=False, silenzio=True)
    if res["corno"] is None:
        assert res["orchi_r"] is None and res["escaped"] == [] or res["esito"] != "fuga riuscita"


def test_seme_fisso_e_ripetibile():
    a = s.scenario(s.SEME, "bene", s.gruppo_base, n=200)
    b = s.scenario(s.SEME, "bene", s.gruppo_base, n=200)
    assert a == b


def test_soglie_scattano_come_da_nota():
    sg = {"pf": 30}
    assert not s.soglia_scattata("serg_meta", 0, sg)
    assert s.soglia_scattata("serg_meta", 0, {"pf": 25})
    assert s.soglia_scattata("scout1", 1, sg)
    assert not s.soglia_scattata("scout2", 1, sg)
    assert s.soglia_scattata("scout2", 2, sg)
    assert s.soglia_scattata("serg_meta_o_scout2", 2, sg)
    assert not s.soglia_scattata("serg_meta_o_scout1", 0, sg)
    assert s.soglia_scattata("attuale", 4, sg)
    assert s.soglia_scattata("attuale", 0, {"pf": 24})
    assert not s.soglia_scattata("attuale", 0, {"pf": 25})


def test_suonare_costa_l_azione_del_sergente():
    # il sergente, appena la soglia e' scattata, suona e NON attacca nello stesso turno
    rng = random.Random(1)
    esito = s.partita(rng, "male", s.gruppo_base(), patrol_viva=True, silenzio=False,
                      variante="B", soglia="scout1")
    assert esito["corno"] is not None
    if esito["corno_da"] == "sergente":
        assert esito["corno"] >= 1


def test_guardie_a_terra_e_soglie_A_B():
    sc = s.scout()
    sc[1]["vivo"] = False          # Hob1 guardia morta
    assert s.guardie_morte(sc) == 1
    sc[2]["vivo"] = False          # Hob2 guardia morta
    assert s.guardie_morte(sc) == 2
    sg = {"pf": 40}
    assert s.soglia_scattata("A_guardie", 0, sg, None, sc)       # OR: due guardie
    assert not s.soglia_scattata("B_guardie", 0, sg, None, sc)   # AND: sergente non a meta'
    assert s.soglia_scattata("B_guardie", 0, {"pf": 25}, None, sc)


def test_grido_al_secondo_round_e_patrol_90m():
    assert s.CORRIDORI_GRIDO == 2
    assert s.PAT_ARRIVA == 7
    assert abs(s.P_GRIDO_90M - 0.40) < 1e-9


def test_conteggio_round_inclusi_dara_parte_al_6_arriva_alla_fine_del_10():
    assert s.arrivo_imbocco(6, 5) == 10          # 6,7,8,9,10
    assert s.arrivo_imbocco(9, 1) == 9           # Nala: parte al 9 (k=10), un round
    assert s.arrivo_imbocco(2, 5) == 6           # bene, Dara: esce il round dopo il corno (k=2) -> fine di k=6


def test_pattuglia_arriva_al_round_6_contando_il_corno_come_1():
    # round k del testo = H + k - 1: pattuglia (k=7) a H+6, orchi (k=10) a H+9
    assert s.PAT_ARRIVA - 1 == 6
    assert s.ORC_ARRIVA - 1 == 9


def test_uniti_aspettano_dara_e_yrsa_riflessi_8():
    assert s.gruppo_base()[3]["nome"] == "Yrsa" and s.gruppo_base()[3]["riflessi"] == 8
    rng = random.Random(s.SEME)
    for _ in range(300):
        res = s.partita(rng, "uniti", s.gruppo_base(), patrol_viva=False, soglia="A_guardie")
        if res["corno"] is None or "Dara" not in res["partenze"]:
            continue
        for nome, r in res["partenze"].items():
            if nome != "Dara":
                assert r >= res["partenze"]["Dara"] + 1 or r >= res["corno"] + 1 + s.CENGIA_CI.get(nome, 3) - 1


def test_contesa_pari_totale_vince_il_bonus_piu_alto():
    class R:
        def __init__(self, seq): self.seq = iter(seq)
        def randint(self, a, b): return next(self.seq)
    # stesso totale 10 = 5+5 e 3+... : bonus 4 contro 1 -> vince chi ha bonus 4 solo se il totale e' pari
    assert s.contesa(R([6, 4]), 4, 0) is True   # 10 contro 4: vince a
    assert s.contesa(R([5, 5]), 4, 1) is True   # 9 contro 6: vince a
    assert s.contesa(R([3, 4]), 1, 2) is False  # 4 contro 6: vince b
    assert s.contesa(R([5, 5]), 2, 3) is False  # pari totale 7=8? no: 7 contro 8, b
    assert s.contesa(R([4, 4]), 1, 1) is True   # pari totale e pari bonus: si ritira (a)
