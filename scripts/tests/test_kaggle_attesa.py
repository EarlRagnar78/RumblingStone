"""Prove di scripts/kaggle_attesa.py: senza rete, con `kaggle` finto e orologio finto."""
import json
import random
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import kaggle_attesa as ka  # noqa: E402

T0 = datetime(2026, 12, 5, 6, 0, tzinfo=timezone.utc)


def con_tmp(f):
    """Dà alla prova una cartella temporanea come `tmp_path`, senza pytest."""
    def corpo(self):
        with tempfile.TemporaryDirectory() as d:
            return f(self, Path(d))
    corpo.__name__ = f.__name__
    corpo.__doc__ = f.__doc__
    return corpo


def ev(minuti, slug, ev_, **kw):
    return {"t": ka._iso(T0 + timedelta(minutes=minuti)), "slug": slug, "ev": ev_, **kw}


def storia(code, durate, slug="k"):
    """Eventi di corse consecutive con le code e le durate date (minuti)."""
    out, t = [], 0
    for c, d in zip(code, durate):
        out += [ev(t, slug, "lancio"), ev(t + c, slug, "stato", stato="in_corso"),
                ev(t + c + d, slug, "stato", stato="completo")]
        t += c + d + 5
    return out


class TestCorse(unittest.TestCase):
    def test_coda_e_durata_dagli_stati(self):
        cs = ka.corse(storia([120], [30]))
        assert cs[0]["coda_min"] == 120 and cs[0]["durata_min"] == 30

    def test_esecuzione_esatta_non_ha_coda(self):
        e = [{"t": "2026-12-04T10:43:23Z", "slug": "k", "ev": "esecuzione",
              "inizio": "2026-12-04T08:33:35Z", "fine": "2026-12-04T10:43:23Z"}]
        c = ka.corse(e)[0]
        assert c["coda_min"] is None and round(c["durata_min"]) == 130

    def test_corsa_finita_senza_in_corso_non_inventa_tempi(self):
        e = [ev(0, "k", "lancio"), ev(30, "k", "stato", stato="errore")]
        c = ka.corse(e)[0]
        assert c["coda_min"] is None and c["durata_min"] is None and c["esito"] == "errore"

    def test_corsa_ancora_aperta_non_e_una_corsa(self):
        assert ka.corse([ev(0, "k", "lancio"), ev(5, "k", "stato", stato="coda")]) == []

    def test_slug_diversi_non_si_mescolano(self):
        e = storia([10], [5], "a") + storia([200], [50], "b")
        assert sorted(c["coda_min"] for c in ka.corse(sorted(e, key=lambda x: x["t"]))) == [10, 200]


class TestQuantile(unittest.TestCase):
    def test_vuoto_e_singolo(self):
        assert ka.quantile([], 0.5) is None and ka.quantile([7], 0.9) == 7

    def test_interpola(self):
        assert ka.quantile([0, 10], 0.5) == 5 and ka.quantile([1, 2, 3, 4, 5], 0.5) == 3


class TestProssimo(unittest.TestCase):
    def sd(self, code):
        return [{"coda_min": c} for c in code]

    def test_pochi_dati_resta_il_fisso(self):
        r = ka.prossimo(self.sd([100, 200]), "coda", 0, random.Random(1))
        assert 18 <= r["minuti"] <= 22 and "ne servono 3" in r["motivo"]

    def test_coda_lunga_allunga_l_intervallo(self):
        r = ka.prossimo(self.sd([240, 260, 280]), "coda", 0, random.Random(1))
        assert 50 <= r["minuti"] <= 60  # un quarto di 260 = 65, tetto 60

    def test_coda_corta_accorcia(self):
        r = ka.prossimo(self.sd([20, 24, 30]), "coda", 0, random.Random(1))
        assert 5 <= r["minuti"] <= 8

    def test_minimo_rispettato(self):
        r = ka.prossimo(self.sd([1, 1, 1]), "coda", 0, random.Random(1))
        assert r["minuti"] >= ka.MINIMO_MIN

    def test_gia_oltre_tutti_i_campioni(self):
        r = ka.prossimo(self.sd([30, 40, 50]), "coda", 200, random.Random(1))
        assert "altrettanto" in r["motivo"] and r["minuti"] <= ka.MASSIMO_MIN

    def test_condizionale_sul_trascorso(self):
        # chi ha già aspettato 100 min è nei campioni 150 e 300: residuo mediano 125
        r = ka.prossimo(self.sd([30, 150, 300]), "coda", 100, random.Random(1))
        assert round(r["stima_residua_min"]) == 125

    def test_quota_e_finito_non_si_guarda_piu(self):
        assert ka.prossimo([], "quota", 0)["minuti"] is None
        assert ka.prossimo([], "completo", 0)["minuti"] is None
        assert ka.prossimo([], "errore", 0)["minuti"] is None

    def test_in_corso_usa_le_durate(self):
        cs = [{"durata_min": d} for d in (60, 62, 64)]
        r = ka.prossimo(cs, "in_corso", 0, random.Random(1))
        assert 13 <= r["minuti"] <= 18

    def test_jitter_dentro_il_dieci_per_cento(self):
        v = {ka.prossimo(self.sd([100, 100, 100]), "coda", 0, random.Random(s))["minuti"] for s in range(30)}
        assert len(v) > 5 and all(27 <= x <= 33 for x in v)


class TestRegistro(unittest.TestCase):
    @con_tmp
    def test_riga_rotta_non_ferma(self, tmp_path):
        p = tmp_path / "r.jsonl"
        p.write_text('{non json\n' + json.dumps(ev(0, "k", "lancio")) + "\n[1,2]\n")
        assert len(ka.leggi(p)) == 1

    @con_tmp
    def test_manca_il_file(self, tmp_path):
        assert ka.leggi(tmp_path / "no.jsonl") == []

    @con_tmp
    def test_percorso_predefinito(self, tmp_path):
        assert ka.registro_predefinito({"KAGGLE_ATTESA_REGISTRO": "/x/y"}) == Path("/x/y")
        assert ka.registro_predefinito({}, condiviso=tmp_path) == tmp_path / "kaggle-attesa.jsonl"
        assert ka.registro_predefinito({}, condiviso=tmp_path / "no") == ka.REGISTRO_LOCALE

    @con_tmp
    def test_semina_da_riepilogo(self, tmp_path):
        r = tmp_path / "riepilogo.json"
        r.write_text(json.dumps([{"inizio": "2026-12-04T05:25:15Z", "fine": "2026-12-04T05:51:35Z"}, {"x": 1}]))
        reg = tmp_path / "r.jsonl"
        assert ka.semina(r, "k", reg) == 1
        assert round(ka.corse(ka.leggi(reg))[0]["durata_min"]) == 26


class TestKaggle(unittest.TestCase):
    def finto(self, *risposte):
        it = iter(risposte)
        return lambda cmd: next(it)

    def test_stato_letto_da_kaggle(self):
        s, _ = ka.stato_kaggle("k", self.finto((0, 'k has status "KernelWorkerStatus.QUEUED"')))
        assert s == "coda"

    def test_errore_del_cli_e_ignoto(self):
        assert ka.stato_kaggle("k", self.finto((1, "boom")))[0] == "ignoto"

    @con_tmp
    def test_osserva_scrive_lo_stato(self, tmp_path):
        reg = tmp_path / "r.jsonl"
        ka.osserva("k", reg, self.finto((0, "RUNNING")), T0)
        assert ka.leggi(reg)[0]["stato"] == "in_corso"

    @con_tmp
    def test_consiglia_dopo_un_lancio(self, tmp_path):
        reg = tmp_path / "r.jsonl"
        for e in storia([240, 250, 260], [20, 20, 20]) + [ev(1000, "k2", "lancio")]:
            ka.scrivi(reg, e)
        c = ka.consiglia("k2", reg, T0 + timedelta(minutes=1010), random.Random(2))
        assert c["stato"] == "coda" and c["trascorso_min"] == 10 and c["minuti"] > 40


class TestAttendi(unittest.TestCase):
    @con_tmp
    def test_ciclo_completo_e_intervalli_dal_registro(self, tmp_path):
        reg = tmp_path / "r.jsonl"
        for e in storia([240, 250, 260], [20, 20, 20]):
            ka.scrivi(reg, e)
        ka.scrivi(reg, ev(2000, "n", "lancio"))
        orologio = [T0 + timedelta(minutes=2000)]
        risposte = iter(["QUEUED", "QUEUED", "RUNNING", "RUNNING", "COMPLETE"])
        dormite = []

        def dormi(s):
            dormite.append(s / 60)
            orologio[0] += timedelta(seconds=s)

        r = ka.attendi("n", reg, 40, esegui=lambda c: (0, next(risposte)), dormi=dormi,
                       ora=lambda: orologio[0], rng=random.Random(3), scrivi_riga=lambda *_: None)
        assert r["stato"] == "completo" and len(dormite) == 4
        assert dormite[0] > 40 and dormite[-1] < 10  # coda lunga: rado; in corso con durata corta: fitto

    @con_tmp
    def test_si_ferma_al_limite_e_riferisce(self, tmp_path):
        reg = tmp_path / "r.jsonl"
        ka.scrivi(reg, ev(0, "n", "lancio"))
        r = ka.attendi("n", reg, 0.1, esegui=lambda c: (0, "QUEUED"), dormi=lambda s: None,
                       ora=lambda: T0, rng=random.Random(1), scrivi_riga=lambda *_: None)
        assert "riferire" in r["motivo"]

    @con_tmp
    def test_finito_senza_lancio_registrato_si_ferma(self, tmp_path):
        reg = tmp_path / "r.jsonl"
        r = ka.attendi("n", reg, 1, esegui=lambda c: (0, "COMPLETE"), dormi=lambda s: None,
                       ora=lambda: T0, rng=random.Random(1), scrivi_riga=lambda *_: None)
        assert r["stato"] == "completo"

    @con_tmp
    def test_errore_del_cli_si_riferisce_senza_continuare(self, tmp_path):
        reg = tmp_path / "r.jsonl"
        ka.scrivi(reg, ev(0, "n", "lancio"))
        dormite = []
        r = ka.attendi("n", reg, 1, esegui=lambda c: (1, "boom"), dormi=dormite.append,
                       ora=lambda: T0, rng=random.Random(1), scrivi_riga=lambda *_: None)
        assert r["stato"] == "ignoto" and "boom" in r["motivo"] and not dormite

    @con_tmp
    def test_quota_si_ferma_subito(self, tmp_path):
        reg = tmp_path / "r.jsonl"
        ka.scrivi(reg, ev(0, "n", "lancio"))
        r = ka.attendi("n", reg, 5, esegui=lambda c: (0, "GPU quota limit reached"), dormi=lambda s: 1 / 0,
                       ora=lambda: T0, scrivi_riga=lambda *_: None)
        assert r["stato"] == "quota"


class TestSimula(unittest.TestCase):
    def test_adattivo_batte_il_fisso_sui_controlli_senza_perdere_in_ritardo(self):
        r = ka.simula(ka.corse_sintetiche(60))["politiche"]
        assert r["adattivo"]["controlli_medi"] < r["fisso_20"]["controlli_medi"]
        assert r["adattivo"]["ritardo_medio_min"] < r["fisso_60"]["ritardo_medio_min"]

    def test_deterministica(self):
        assert ka.simula(ka.corse_sintetiche(20)) == ka.simula(ka.corse_sintetiche(20))

    def test_riepilogo_vuoto(self):
        assert ka.riepilogo([]) == {"corse": 0, "coda": {"n": 0}, "durata": {"n": 0}}


if __name__ == "__main__":
    unittest.main()
