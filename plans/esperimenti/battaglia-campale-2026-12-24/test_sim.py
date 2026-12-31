"""Un test per regola. Ogni test cita file:riga e controlla che la riga citata dica
ancora quello: se il libretto si sposta, il test lo dice.

    python3 -m pytest -q plans/esperimenti/battaglia-campale-2026-12-24/
"""
import re
from pathlib import Path

import pytest

import sim

ARCO = Path(__file__).resolve().parents[3] / "08_La Battaglia Di Hammerfist"
FILE = {"18": "ARC08-18-LIBRETTO-BATTAGLIA-CAMPALE.md",
        "19": "ARC08-19-SEGRETI-DELL-ORDA.md",
        "D2": "ARC08-DEF-2-TRE-GIORNI-DI-SANGUE.md",
        "15": "ARC08-15-HANDOUTS-GIOCATORE.md"}


def cita(fonte, riga, frase):
    testo = (ARCO / FILE[fonte]).read_text(encoding="utf-8").splitlines()[riga - 1]
    assert frase in testo, f"{fonte}:{riga} non dice più «{frase}»"


class Dadi:
    """Dadi truccati: restituisce la sequenza data, poi 10."""
    def __init__(self, *v):
        self.v = list(v)

    def __call__(self, n):
        return self.v.pop(0) if self.v else min(10, n)


def battaglia(politica="bene", **par):
    return sim.Battaglia(politica=politica, seed=1, **par)


def settore(b, nome, nemici, tipo_au=None):
    s = b.sett[nome]
    s.campo = [sim.nemico(t) for t in nemici]
    for e in s.campo:
        e.nuovo = False
    return s


def test_tabella_rosso():
    cita("18", 286, "1 PFU"); cita("18", 287, "5-9"); cita("18", 288, "10 o più")
    assert [sim.fasce_rosso(m) for m in (-1, 0, 4, 5, 9, 10)] == [0, 1, 1, 2, 2, 3]


def test_tabella_bianco_contro_22_piu_au():
    cita("18", 235, "22 + l'AU"); cita("18", 289, "di 1-5"); cita("18", 291, "11 o più")
    assert [sim.fasce_bianco(k) for k in (0, 1, 5, 6, 10, 11)] == [0, 1, 1, 2, 2, 3]


def test_ordini():
    cita("18", 299, "**+4**"); cita("18", 301, "**−2** al bianco")
    assert sim.ORDINI["tenere"] == (None, 4)
    assert sim.ORDINI["caricare"] == (2, -2)


def test_reparti_nanici_e_dell_orda():
    cita("18", 615, "| 11 | 22 | 12 |"); cita("18", 616, "| 10 | 21 | 11 |")
    cita("18", 617, "| 9 | 18 | 9 |"); cita("18", 624, "| 13 | 23 | 10 |")
    cita("18", 625, "| 9 | 21 | 11 |"); cita("18", 626, "| 9 | 17 | 8 |")
    cita("18", 627, "| 10 | 20 | 10 |")
    assert sim.NANI["guardia"] == (11, 22, 12)
    assert (sim.nemico("hob", 3).au, sim.nemico("hob", 3).du, sim.nemico("hob", 3).pf) == (13, 23, 10)
    assert (sim.nemico("hob").au, sim.nemico("hob").du) == (12, 22)  # feroce, ferocia 2 del simulatore


def test_mazzo():
    cita("19", 204, "quattordici reparti")
    m = sim.mazzo(__import__("random").Random(1), 2)
    assert sorted(t.tipo for t in m).count("hob") == 6 and len(m) == 14


def test_bonus_eroi_dara_contro_orchi():
    cita("18", 631, "Dara **+20** (**+24** contro gli orchi")
    assert sim.bonus_eroe("Dara", "orchi") == 24
    assert sim.bonus_eroe("Dara", "hob") == 20
    assert sim.bonus_eroe("Borin", "orchi") == 21


def test_fronti_e_gorthak():
    cita("18", 71, "| 3 |"); cita("18", 73, "| 2 |"); cita("19", 234, "sale di uno")
    b = battaglia()
    assert [b.fronte(b.sett[n]) for n in sim.SETTORI] == [3, 3, 2, 2]
    b.gorthak_in_campo = True
    assert b.fronte(b.sett["Cancello"]) == 4


def test_breccia_del_cancello_giorni_2_e_3():
    cita("19", 236, "il fronte del Cancello è 4"); cita("D2", 1656, "dall'alba il fronte del Cancello è 4")
    b = battaglia(); b.g = 2
    assert b.fronte(b.sett["Cancello"]) == 4
    b.g = 1
    assert b.fronte(b.sett["Cancello"]) == 3
    b = battaglia(breccia_cancello="solo_se_ceduto"); b.g = 2
    assert b.fronte(b.sett["Cancello"]) == 3


def test_macigni_due_a_d20_piu_9():
    cita("19", 233, "d20 + 9")
    b = battaglia(); b.d = Dadi(1, 17, 1, 16)   # reparto, dado, reparto, dado
    s = b.sett["Cancello"]
    b.macigni(s)
    # DU 22 + 1 (mura, giorno 1) + 1 (morale) = 24: 26 e 25 tolgono 1 PFU l'uno
    assert s.reparti[0].pf == 10


def test_capacita_orchi():
    cita("19", 40, "**+1** AU e **−2** DU"); cita("19", 41, "a 4 PFU o meno")
    e = sim.nemico("orchi", 3)  # orda terrificante: AU 9, DU 17 sul libretto
    assert (sim.au_di(e, [e]), sim.du_di(e, [e])) == (10, 15)
    e.nuovo, e.pf = False, 4
    assert (sim.au_di(e, [e]), sim.du_di(e, [e])) == (10, 17)


def test_formazione_tattica():
    cita("19", 42, "**+1** DU")
    a, c = sim.nemico("hob"), sim.nemico("hob")
    assert sim.du_di(a, [a]) == 22 and sim.du_di(a, [a, c]) == 23


def test_grimjaw_piu_uno():
    cita("19", 237, "**+1** ad AU e DU")
    e = sim.nemico("hob")
    assert sim.au_di(e, [e], grimjaw=True) == 13 and sim.du_di(e, [e], grimjaw=True) == 23


def test_sbilanciare():
    cita("19", 43, "**−2** al bianco")
    b = battaglia(); s = settore(b, "Mura", ["lupi"])
    u = s.reparti[0]
    assert b.bonus_bianco(s, u, "colpire", s.campo[0]) == b.bonus_bianco(s, u, "colpire", sim.nemico("hob")) - 2


def test_muro_di_scudi():
    cita("18", 616, "**+6** al bianco")
    b = battaglia(); s = b.sett["Mura"]
    assert b.bonus_bianco(s, s.reparti[0], "tenere", None) - b.bonus_bianco(s, s.reparti[0], "colpire", None) == 6


def test_merlature_e_primo_giorno():
    cita("18", 466, "dal secondo giorno")
    b = battaglia()
    assert b.muro(b.sett["Cancello"]) == 1
    b.g = 2
    assert b.muro(b.sett["Cancello"]) == 0 and b.muro(b.sett["Mura"]) == 1
    b.sett["Mura"].ha_ceduto = True
    assert b.muro(b.sett["Mura"]) == 0


def test_balestrieri_sulle_torri_e_balista():
    cita("18", 468, "d20 + 10")
    b = battaglia(); s = b.sett["Torre Ovest"]
    assert b.bonus_rosso(s, s.reparti[0], "colpire") == 2     # morale +1 e torre +1
    assert sim.BALISTA == 10


def test_morale_al_massimo_due_sui_dadi():
    cita("18", 418, "±2")
    b = battaglia(); b.morale = 4
    assert b.mor_dadi() == 2
    b.morale = -5
    assert b.mor_dadi() == -2


def test_morale_reparto_distrutto_e_breccia():
    cita("18", 424, "**−1**"); cita("18", 425, "**−2**")
    b = battaglia(); s = b.sett["Mura"]
    b.cede(s)
    b.applica_morale()
    assert b.morale == 1 and s.ha_ceduto        # 1 − 2 (breccia) + 2 (la riserva entra)


def test_terza_tacca_e_breccia():
    cita("18", 444, "terza tacca")
    b = battaglia("niente", trappole=0); s = b.sett["Mura"]
    for _ in range(3):
        b.tacca(s)
    assert s.ceduto and b.brecce == [(1, "Mura")]


def test_trappola_annulla_una_tacca_solo_giorni_1_e_2():
    cita("18", 469, "annulla una tacca")
    b = battaglia("niente"); s = b.sett["Mura"]
    b.tacca(s)
    assert s.tacche == 0 and b.trappole == 3
    b.g = 3; b.tacca(s)
    assert s.tacche == 1 and b.trappole == 3


def test_riserva_entra_nel_settore_che_cede():
    cita("18", 94, "terzo reparto della schiera")
    b = battaglia(); s = b.sett["Cancello"]
    b.cede(s)
    assert len(s.reparti) == 3


def test_breccia_non_distrugge_i_reparti():
    cita("18", 444, "terza tacca")
    b = battaglia(); s = b.sett["Cancello"]
    b.cede(s)
    assert s.reparti[0].pf == 12


def test_notte():
    cita("18", 481, "**recupera 1 PFU**")
    b = battaglia(); s = b.sett["Mura"]
    s.reparti[0].pf, s.reparti[1].pf = 5, 0
    b.notte()
    assert (s.reparti[0].pf, s.reparti[1].pf) == (6, 0) and b.morale == 2


def test_area_uno_d4_piu_uno_e_ts():
    cita("18", 336, "**1d4+1 PFU**"); cita("18", 338, "d20 + 4")
    b = battaglia(); s = settore(b, "Mura", ["hob"])
    b.d = Dadi(3, 1)           # d4=3, TS fallito
    assert b.area(s, cd=22) == 4
    b.d = Dadi(3, 18)          # 18+4 = 22: riuscito, dimezza
    assert b.area(s, cd=22) == 2


def test_harbek_area_solo_barriera_e_colpo_infuocato():
    assert [n for n, _ in sim.AREA["Harbek"]] == ["barriera di lame", "colpo infuocato"]


def test_nala_senza_danni():
    assert "Nala" not in sim.AREA
    assert "area" not in battaglia().gesti_legali(battaglia().sett["Torre Est"])


def test_cure():
    cita("18", 340, "**1d4 PFU**"); cita("18", 342, "**1**")
    b = battaglia(); s = b.sett["Mura"]; s.reparti[0].pf = 3
    b.d = Dadi(4); b.cura(s, massa=True)
    assert s.reparti[0].pf == 7
    b.cura(s, massa=False)
    assert s.reparti[0].pf == 8


def test_sfidare_solo_col_comandante_nel_settore():
    cita("18", 348, "Sfidare")
    b = battaglia()
    assert "sfidare" not in b.gesti_legali(b.sett["Cancello"])
    b.gorthak_in_campo = True
    assert "sfidare" in b.gesti_legali(b.sett["Cancello"])


def test_duello_valori_schede_corrette():
    assert sim.GORTHAK[("Borin",)] == (11, 0, 100)
    assert sim.GORTHAK[("Borin", "Yrsa")] == (51, 48, 60)
    assert sim.GRIMJAW[("Borin", "Yrsa")] == (55, 21, 68)


def test_eroe_ferito():
    cita("18", 371, "**3d6 danni**"); cita("18", 371, "**−2**")
    b = battaglia(); h = b.eroi["Nala"]
    b.d = Dadi(6, 6, 6)
    b.ferisci(h)
    assert h.pf == 90 - 18 and h.ferito_al == b.tempo + 1


def test_grimjaw_entra_dove_ci_sono_piu_tacche():
    cita("19", 272, "più tacche ieri")
    b = battaglia()
    b.tacche_ieri = {"Cancello": 0, "Mura": 2, "Torre Ovest": 0, "Torre Est": 0}
    assert b.settore_di_grimjaw() == "Mura"
    b.tacche_ieri = {n: 0 for n in sim.SETTORI}
    assert b.settore_di_grimjaw() == "Torre Est"


def test_soffio_giorno_3_sulle_mura():
    cita("19", 304, "**1d4 PFU**")
    b = battaglia(); b.g = 3; b.d = Dadi(3, 2)
    b.soffio()
    assert [u.pf for u in b.sett["Mura"].reparti] == [8, 9]


def test_palla_di_fuoco():
    cita("19", 235, "d20 + 5 contro 16")
    b = battaglia(); s = b.sett["Mura"]
    b.d = Dadi(1, 4, 11)       # reparto, d4, TS 11+5 = 16: dimezza
    b.palla(s)
    assert s.reparti[0].pf == 9


def test_punto_eroe_non_per_i_pg_del_dm():
    b = battaglia()
    assert set(b.eroi) == {"Borin", "Dara", "Harbek", "Nala"}
    assert all(h.punto for h in b.eroi.values())


def test_tabella_manca():
    assert sim.schiere(("Yrsa", "Dara", "Harbek", "Ragnhild")) == {
        "Cancello": "Yrsa", "Mura": "Harbek", "Torre Ovest": "Dara", "Torre Est": "Ragnhild"}
    assert sim.schiere(("Borin", "Dara", "Yrsa", "Ragnhild"))["Mura"] == "Ragnhild"


@pytest.mark.parametrize("politica", ["bene", "caso", "niente"])
def test_battaglia_intera_riproducibile(politica):
    a = sim.Battaglia(politica=politica, seed=7).gioca()
    c = sim.Battaglia(politica=politica, seed=7).gioca()
    assert a == c and a["round"] == 14


def test_mina_spenta_di_default_non_cambia_la_battaglia():
    # evento di novità spento: la battaglia di base resta quella di sempre
    assert sim.PARAMETRI["mina"] == "no"
    a = sim.Battaglia(politica="bene", seed=7).gioca()
    b = sim.Battaglia(politica="bene", seed=7, mina="no").gioca()
    assert a == b


def test_mina_pesa_al_giorno_3_sulla_torre_est():
    # ARC08-DEF-2 r.2337-2353: torre non fermata = balista muta, 1d4 PFU ai reparti, una tacca, morale −2
    cita("D2", 2505, "Se nessuno scende")
    b = sim.Battaglia(politica="niente", seed=7, mina="pesa", p_fermata=0.0)
    b.g = 3
    b.applica_mina()
    for nome in sim.TORRI:
        assert b.sett[nome].muta is True
        assert b.sett[nome].tacche == 1
    assert b.delta_morale == -4


def test_worg_spento_di_default():
    # ARC08-01 r.1267 (CANONE, 50 worg rider); ARC08-19 §4: ogni settore ha già un reparto di lupi
    assert sim.PARAMETRI["worg"] == "no"
    a = sim.Battaglia(politica="bene", seed=7).gioca()
    b = sim.Battaglia(politica="bene", seed=7, worg="no").gioca()
    assert a == b


def test_worg_fianco_porta_il_lupo_in_testa_al_settore_senza_eroe():
    b = sim.Battaglia(politica="niente", seed=7, worg="fianco")
    s = b.sett["Torre Est"]
    s.coda = [sim.Nemico("hob", 10, 20, 10), sim.Nemico("lupi", 9, 19, 10)]
    b.applica_worg(s)
    assert s.coda[0].tipo == "lupi"


def test_rampa_spenta_di_default_e_fronte_piu_uno_se_intatta():
    # ARC08-DEF-2 r.1523-1541, r.1559: la rampa del Muro Est resta se il Coro non la fa crollare
    assert sim.PARAMETRI["rampa"] == "no"
    b = sim.Battaglia(politica="niente", seed=7, rampa="intatta", p_rampa_rotta=0.0)
    b.g = 3
    b.applica_rampa()
    assert b.rampa_intatta is True
    assert b.fronte(b.sett["Mura"]) == sim.FRONTE["Mura"] + 1


def test_bestia_e_fumo_spenti_di_default():
    assert sim.PARAMETRI["bestia"] == "no" and sim.PARAMETRI["fumo"] == "no"
    a = sim.Battaglia(politica="bene", seed=7).gioca()
    b = sim.Battaglia(politica="bene", seed=7, bestia="no", fumo="no").gioca()
    assert a == b


def test_bestia_toglie_pfu_a_un_settore_al_round_2():
    b = sim.Battaglia(politica="niente", seed=7, bestia="si")
    b.g, b.r = 2, 2
    prima = sum(u.pf for s in b.sett.values() for u in s.reparti)
    b.applica_bestia()
    dopo = sum(u.pf for s in b.sett.values() for u in s.reparti)
    assert 1 <= prima - dopo <= 4


def test_fumo_toglie_due_al_cancello_nel_g2_round_3():
    b = sim.Battaglia(politica="niente", seed=7, fumo="si")
    b.g, b.r = 2, 3
    s = b.sett["Cancello"]
    base = sim.Battaglia(politica="niente", seed=7).bonus_rosso(s, s.reparti[0], "colpire")
    assert b.bonus_rosso(s, s.reparti[0], "colpire") == base - 2


def test_breccia_senza_riserva_toglie_due_di_morale():
    b = battaglia(); b.riserva = []
    b.cede(b.sett["Mura"])
    b.applica_morale()
    assert b.morale == -1


def test_eroe_del_settore_caduto_rinforza_un_altro():
    """Card DM 24/12: il settore resta perduto, il giocatore continua altrove."""
    b = battaglia()
    b.g, b.r = 1, 1
    b.cede(b.sett["Mura"])
    nome = b.eroe_di(b.sett["Mura"]).nome
    torre = b.sett["Cancello"]
    torre.campo = [sim.nemico("hob")]
    inflitti, tracce, prima = {"Cancello": 0}, [], b.decisioni
    b.rinforza(set(), inflitti, tracce)
    assert b.decisioni == prima + 1 and tracce[0][2].nome == nome


ORDA_NEI_TESTI = {"hobgoblin": "hob", "guerrieri hobgoblin": "guer", "orchi": "orchi",
                  "lupi e goblin": "lupi", "lupi e goblin (worg riders)": "lupi"}


def test_numeri_dell_orda_terrificante_in_tutti_i_master():
    """Dal 25/12 l'orda è terrificante (ferocia 3). Il 26 la tabella del bianco di DEF-1 §0-bis
    era ancora ai numeri di prima: nessun controllo la leggeva."""
    n = {t: sim.nemico(t, 3) for t in sim.ORDA}
    visti = 0
    for f in sorted(ARCO.glob("*.md")):
        testo = f.read_text(encoding="utf-8")
        # righe «| hobgoblin | AU | DU | PFU |»
        for nome, au, du, pfu in re.findall(r"^\|\s*\**([a-z() ]+?)\**\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|", testo, re.M):
            if nome in ORDA_NEI_TESTI:
                e = n[ORDA_NEI_TESTI[nome]]; visti += 1
                assert (int(au), int(du), int(pfu)) == (e.au, e.du, e.pf), f"{f.name}: {nome}"
        # in prosa «guerrieri hobgoblin (AU 9, DU 21»
        for nome, au, du in re.findall(r"\b(guerrieri(?:\s+hobgoblin)?|hobgoblin|orchi|lupi e goblin)\s*\(AU (\d+), DU (\d+)", testo):
            e = n["guer" if nome.startswith("guerrieri") else ORDA_NEI_TESTI[nome]]; visti += 1
            assert (int(au), int(du)) == (e.au, e.du), f"{f.name}: {nome}"
    assert visti >= 8
    # la tabella del bianco: 22 + AU, +1 col sergente, +1 col corno
    righe = {"1-2": 0, "3-4, col sergente": 1, "3-4, senza il sergente": 0,
             "5, col corno e col sergente": 2, "5, col corno senza il sergente": 1}
    testo = (ARCO / "ARC08-DEF-1-OMBRA-SULLA-MONTAGNA.md").read_text(encoding="utf-8")
    for riga, piu in righe.items():
        celle = re.search(rf"^\| {re.escape(riga)} \|(.*)\|$", testo, re.M).group(1).split("|")
        lupi, hob = (re.sub(r"[* ]", "", c) for c in celle)
        assert int(lupi) == 22 + n["lupi"].au + piu, f"DEF-1, round {riga}, lupi"
        assert hob == "—" or int(hob) == 22 + n["hob"].au + piu, f"DEF-1, round {riga}, hobgoblin"
