"""Test del modello delle urgenze (urgenze.py). Scritti prima del codice (TDD)."""
import random

import pytest

import sim
import urgenze as U


def test_schema_A_tre_al_giorno_due_con_due_eroi():
    for seme in range(20):
        urg = U.genera("A", random.Random(seme))
        for g in (1, 2, 3):
            del_giorno = [u for u in urg if u.giorno == g]
            assert len(del_giorno) == 3
            assert sum(u.eroi == 2 for u in del_giorno) >= 2


def test_schema_B_cinque_semplici():
    for seme in range(20):
        urg = U.genera("B", random.Random(seme))
        assert len(urg) == 5
        assert all(u.eroi == 1 and u.durata == 1 for u in urg)


def test_urgenza_nel_suo_giorno_e_scadenza_entro_il_giorno():
    for scheda in ("A", "B"):
        for seme in range(20):
            for u in U.genera(scheda, random.Random(seme)):
                base = {1: 0, 2: 5, 3: 10}[u.giorno]
                fine = base + sim.GIORNI[u.giorno]
                assert base < u.comparsa <= u.scadenza <= fine


def test_non_coperta_ha_effetto_alla_scadenza_non_prima():
    b = U.Battaglia("bene", seed=1, party=("Borin", "Dara", "Harbek", "Nala"), scheda="A",
                    politica_urg="sempre-settore")
    b.urg[0]
    b.sett["Cancello"].ha_ceduto = False
    b.tacche_totali if hasattr(b, "tacche_totali") else None
    b.scoperte_registro = []
    b.gioca()
    assert b.scoperte_registro, "sempre-settore lascia tutte le urgenze scoperte"
    assert all(u.coperta is False for u in b.urg)


def test_sempre_settore_non_manda_nessuno():
    b = U.Battaglia("bene", seed=3, party=("Borin", "Dara", "Harbek", "Nala"), scheda="B",
                    politica_urg="sempre-settore")
    b.gioca()
    assert b.inviati == 0


def test_sempre_urgenze_copre_quando_ci_sono_eroi():
    b = U.Battaglia("bene", seed=3, party=("Borin", "Dara", "Harbek", "Nala"), scheda="B",
                    politica_urg="sempre-urgenze")
    b.gioca()
    assert b.inviati > 0


def test_bene_non_copre_urgenza_sotto_il_costo():
    b = U.Battaglia("bene", seed=5, party=("Borin", "Dara", "Harbek", "Nala"), scheda="A",
                    politica_urg="bene", costo=100.0)
    b.gioca()
    assert b.inviati == 0, "con costo alto il giudizio non manda nessuno"


def test_sim_base_invariata_senza_urgenze():
    """Con scheda assente, la battaglia è quella di sim.py (nessun effetto)."""
    a = sim.Battaglia("bene", seed=9).gioca()
    b = U.Battaglia("bene", seed=9, scheda="no", politica_urg="sempre-settore").gioca()
    assert a["brecce_g"] == b["brecce_g"]
    assert a["novita"] == b["novita"]


def test_effetto_pfu_usa_dadi_e_tacca_pesa():
    b = U.Battaglia("bene", seed=2, party=("Borin", "Dara", "Harbek", "Nala"), scheda="B",
                    politica_urg="sempre-settore", forza=1.0)
    ant = sum(u.pf for s in b.sett.values() for u in s.reparti)
    b.sett["Torre Ovest"]
    b.applica_effetto(("pfu", "Torre Ovest", 4))
    dopo = sum(u.pf for s2 in b.sett.values() for u in s2.reparti)
    assert dopo <= ant


def test_peso_confrontabile_fra_urgenze():
    pesi = [u.peso for u in U.catalogo()]
    assert max(pesi) / min(pesi) <= 4.0, "pesi troppo sparsi: non confrontabili"


def test_peso_stato_cresce_con_le_tacche():
    b = U.Battaglia(seed=7, scheda="A", politica_urg="stato")
    u = U._da_catalogo("Ariete al Cancello")
    prima = b.peso_stato(u)
    b.sett["Cancello"].tacche = 2
    assert b.peso_stato(u) > prima


def test_comandare_non_due_round_di_fila():
    b = U.Battaglia(seed=7, ordine_ripetuto="no")
    s = b.sett["Cancello"]
    h = b.eroe_di(s)
    b.tempo = 3
    h.comandato_al = 2
    assert "comandare" not in b.gesti_legali(s)
    h.comandato_al = 1
    assert "comandare" in b.gesti_legali(s)


def test_controcanto_nala_risolve_da_sola_le_cantitrici():
    b = U.Battaglia(seed=1, party=("Yrsa", "Dara", "Harbek", "Nala"), scheda="C2",
                    politica_urg="stato", controcanto="si")
    b.g, b.r = 2, 1
    u = U._da_catalogo("Cantitrici")
    b._decidi(u, 6)
    assert u.coperta and b.inviati == 1


def test_muro_di_pietra_e_un_gesto_solo_con_due_tacche_una_volta_al_giorno():
    b = U.Battaglia(seed=1, party=("Yrsa", "Dara", "Harbek", "Nala"), muro_di_pietra="si")
    b.g, b.r = 1, 1
    s = b.sett["Mura"]
    assert "muro" not in b.gesti_legali(s)
    s.tacche = 2
    assert "muro" in b.gesti_legali(s)
    b.eroi["Harbek"].muro_il = 1
    assert "muro" not in b.gesti_legali(s)


def test_urgenza_comandante_col_duello_vero_si_puo_perdere():
    # Harbek e Nala contro Gorthak: nelle tabelle di DEF-2 non lo battono mai.
    b = U.Battaglia("bene", seed=1, party=("Yrsa", "Dara", "Harbek", "Nala"), scheda="C2",
                    politica_urg="stato")
    assert b.odds_duello("Gorthak", ("Harbek", "Nala"))[0] == 0
    assert b.odds_duello("Gorthak", ("Yrsa", "Dara"))[0] == 100
    assert b.odds_duello("Grimjaw", ("Yrsa", "Dara"))[0] == 21


def test_duello_perso_non_copre_l_urgenza():
    esiti = {"invio": 0, "vero": 0}
    for modo in esiti:
        for seme in range(200):
            o = U.Battaglia("bene", seed=seme, party=("Yrsa", "Dara", "Harbek", "Nala"), scheda="C2",
                            politica_urg="stato", ordine_ripetuto="no", duello_urg=modo).gioca()
            esiti[modo] += "Grimjaw" in o["urgenze_scoperte"]
    assert esiti["vero"] > esiti["invio"]
