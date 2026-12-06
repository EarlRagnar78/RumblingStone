"""`scripts/contatore_token.py`: il contatore dei token e il verdetto sui thread.

Nessuna rete: istantanee finte di `get_session` in una cartella temporanea.
Il mercoledì 2026-12-02 alle 07:00 UTC è il reset settimanale di riferimento.
"""
from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import contatore_token as ct  # noqa: E402

PRIMA = "2026-12-01T12:00:00Z"   # martedì, settimana precedente
DOPO = "2026-12-02T10:00:00Z"    # mercoledì, dopo il reset
ADESSO = "2026-12-03T12:00:00Z"
RESET = {"rateLimitType": "five_hour", "status": "allowed", "resetsAt": 1796000000, "isUsingOverage": False}


def sessione(sid="s1", costo=10.0, titolo="T", stato="running", creata=None, rl=None, detail=None):
    ext = {"usage": {"input_tokens": 100, "output_tokens": 50, "cache_read_tokens": 1000,
                     "cache_write_tokens": 200, "cost_usd": costo},
           "context_usage": {"used_tokens": 5000, "max_tokens": 200000}}
    if rl:
        ext["rate_limit_info"] = rl
    ccr = {"id": sid, "title": titolo, "session_status": stato, "updated_at": ADESSO,
           "external_metadata": ext}
    if creata:
        ccr["created_at"] = creata
    if detail:
        ccr["post_turn_summary"] = {"status_detail": detail}
    return {"ccr": ccr}


def registra(tmp_path, sess, ora, nome="r.jsonl"):
    f = tmp_path / f"in-{abs(hash((ora, json.dumps(sess))))}.json"
    f.write_text(json.dumps(sess), encoding="utf-8")
    reg = tmp_path / nome
    assert ct.main(["registra", str(f), "--registro", str(reg), "--ora", ora]) == 0
    return reg


def verdetto(tmp_path, capsys, n, ora=ADESSO, reg=None):
    capsys.readouterr()
    rc = ct.main(["verdetto", str(n), "--registro", str(reg), "--ora", ora, "--json"])
    return rc, json.loads(capsys.readouterr().out)


def fresco(ora=ADESSO, status="allowed"):
    return {**RESET, "status": status}


class _Cattura:
    """Fa le veci di `capsys`: raccoglie stdout e stderr dal setUp in poi."""

    def __init__(self, caso):
        self.out, self.err = io.StringIO(), io.StringIO()
        vecchi = sys.stdout, sys.stderr
        sys.stdout, sys.stderr = self.out, self.err
        caso.addCleanup(self._ripristina, vecchi)

    @staticmethod
    def _ripristina(vecchi):
        sys.stdout, sys.stderr = vecchi

    def readouterr(self):
        r = SimpleNamespace(out=self.out.getvalue(), err=self.err.getvalue())
        for b in (self.out, self.err):
            b.seek(0)
            b.truncate()
        return r


class TestContatoreToken(unittest.TestCase):
    def setUp(self):
        cartella = tempfile.TemporaryDirectory()
        self.addCleanup(cartella.cleanup)
        self.tmp = Path(cartella.name)
        self.cap = _Cattura(self)

    # ---------------------------------------------------------------- parser

    def test_parser_json_puro(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        s = ct.leggi_sessioni(json.dumps(sessione("a")))
        assert [x["ccr"]["id"] for x in s] == ["a"]

    def test_parser_avvolto_in_testo(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        testo = ('Risultato di get_session:\n<other-session nonce="x" untrusted="true">\n'
                 + json.dumps(sessione("b", titolo="con {graffe} dentro")) + '\n</other-session nonce="x">\n')
        s = ct.leggi_sessioni(testo)
        assert s[0]["ccr"]["id"] == "b"
        assert s[0]["ccr"]["title"] == "con {graffe} dentro"

    def test_parser_lista_e_jsonl(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        lista = json.dumps([sessione("a"), sessione("b")])
        assert [x["ccr"]["id"] for x in ct.leggi_sessioni(lista)] == ["a", "b"]
        jsonl = json.dumps(sessione("c")) + "\n" + json.dumps(sessione("d")) + "\n"
        assert [x["ccr"]["id"] for x in ct.leggi_sessioni(jsonl)] == ["c", "d"]

    def test_parser_senza_json_o_senza_id(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        with self.assertRaises(ct.ErroreInput):
            ct.leggi_sessioni("niente di niente")
        with self.assertRaises(ct.ErroreInput):
            ct.leggi_sessioni('{"foo": 1}')

    def test_riga_registro_campi(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        r = ct.riga_registro(sessione("a", costo=3.5, rl=RESET,
                                      detail="You've hit your weekly limit · resets Dec 2, 7am (UTC)"),
                             ct._ora(ADESSO))
        assert r["cost_usd"] == 3.5 and r["cache_write_tokens"] == 200
        assert r["contesto_usato"] == 5000 and r["contesto_max"] == 200000
        assert r["rate_limit"]["status"] == "allowed"
        assert r["limite_settimanale"] is True and r["limite_reset"] == "2026-12-02T07:00:00Z"

    def test_ultimo_reset(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        assert ct._iso(ct.ultimo_reset(ct._ora("2026-12-02T06:59:00Z"))) == "2026-11-25T07:00:00Z"
        assert ct._iso(ct.ultimo_reset(ct._ora("2026-12-02T07:00:00Z"))) == "2026-12-02T07:00:00Z"
        assert ct._iso(ct.ultimo_reset(ct._ora("2026-12-06T23:00:00Z"))) == "2026-12-02T07:00:00Z"

    def test_registra_crea_la_cartella_e_accoda(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        reg = tmp_path / "non" / "ancora" / "r.jsonl"
        f = tmp_path / "s.json"
        f.write_text(json.dumps(sessione("a")), encoding="utf-8")
        assert ct.main(["registra", str(f), "--registro", str(reg), "--ora", DOPO]) == 0
        assert ct.main(["registra", str(f), "--registro", str(reg), "--ora", ADESSO]) == 0
        assert len(reg.read_text().splitlines()) == 2

    def test_registra_errore_di_input(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        f = tmp_path / "x.json"
        f.write_text("vuoto", encoding="utf-8")
        assert ct.main(["registra", str(f), "--registro", str(tmp_path / "r.jsonl")]) == 2

    # ---------------------------------------------------------------- spesa della settimana

    def test_differenza_con_istantanee_prima_e_dopo_il_reset(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        reg = registra(tmp_path, sessione("a", costo=100), PRIMA)
        registra(tmp_path, sessione("a", costo=130), DOPO)
        registra(tmp_path, sessione("a", costo=145), ADESSO)
        sp = ct.spesa_settimana(ct.leggi_registro(reg), ct._ora(ADESSO))
        self.assertAlmostEqual(sp["totale"]["cost_usd"], 45)
        assert sp["totale"]["output_tokens"] == 0  # l'usage finto non cambia: nessun token nuovo
        assert sp["sovrastimate"] == 0 and sp["inizio_settimana"] == "2026-12-02T07:00:00Z"

    def test_sessione_creata_dopo_il_reset_conta_per_intero(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        reg = registra(tmp_path, sessione("n", costo=20, creata="2026-12-02T09:00:00Z"), ADESSO)
        sp = ct.spesa_settimana(ct.leggi_registro(reg), ct._ora(ADESSO))
        assert sp["totale"]["cost_usd"] == 20 and sp["sovrastimate"] == 0

    def test_sessione_vista_la_prima_volta_dopo_il_reset_e_sovrastima(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        reg = registra(tmp_path, sessione("v", costo=500, creata="2026-11-01T00:00:00Z"), ADESSO)
        sp = ct.spesa_settimana(ct.leggi_registro(reg), ct._ora(ADESSO))
        assert sp["totale"]["cost_usd"] == 500 and sp["sovrastimate"] == 1
        assert ct.main(["stato", "--registro", str(reg), "--ora", ADESSO]) == 0
        assert "sovrastima" in capsys.readouterr().out

    def test_creata_sconosciuta_e_sovrastima(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        reg = registra(tmp_path, sessione("x", costo=5), ADESSO)
        assert ct.spesa_settimana(ct.leggi_registro(reg), ct._ora(ADESSO))["sovrastimate"] == 1

    def test_sessione_ferma_prima_del_reset_non_conta(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        reg = registra(tmp_path, sessione("a", costo=100), PRIMA)
        assert ct.spesa_settimana(ct.leggi_registro(reg), ct._ora(ADESSO))["totale"]["cost_usd"] == 0

    def test_stato_json(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        reg = registra(tmp_path, sessione("a", costo=60, creata="2026-12-02T09:00:00Z", rl=RESET), ADESSO)
        capsys.readouterr()
        assert ct.main(["stato", "--registro", str(reg), "--ora", ADESSO, "--json"]) == 0
        d = json.loads(capsys.readouterr().out)
        assert d["totale"]["cost_usd"] == 60 and d["percentuale"] == 20.0
        assert d["finestra_5h"]["status"] == "allowed" and "Euristica" in d["avvertenza"]

    # ---------------------------------------------------------------- verdetto

    def test_attendi_finestra_non_allowed(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        reg = registra(tmp_path, sessione("a", costo=1, creata="2026-12-02T09:00:00Z", rl=fresco(status="rejected")), ADESSO)
        rc, v = verdetto(tmp_path, capsys, 4, reg=reg)
        assert rc == 3 and v["decisione"] == "ATTENDI" and "rejected" in v["motivo"]

    def test_attendi_istantanea_vecchia(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        reg = registra(tmp_path, sessione("a", costo=1, creata="2026-12-02T09:00:00Z", rl=fresco()), "2026-12-03T11:00:00Z")
        rc, v = verdetto(tmp_path, capsys, 4, reg=reg)  # 60 minuti fa
        assert rc == 3 and "va rifatta" in v["motivo"]

    def test_attendi_senza_istantanea_di_finestra(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        reg = registra(tmp_path, sessione("a", costo=1, creata="2026-12-02T09:00:00Z"), ADESSO)
        rc, v = verdetto(tmp_path, capsys, 4, reg=reg)
        assert rc == 3 and "nessuna istantanea" in v["motivo"]

    def test_attendi_registro_assente(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        rc, v = verdetto(tmp_path, capsys, 2, reg=tmp_path / "manca.jsonl")
        assert rc == 3 and v["decisione"] == "ATTENDI"

    def test_attendi_limite_settimanale(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        reg = registra(tmp_path, sessione("a", costo=1, creata="2026-12-02T09:00:00Z", rl=fresco(),
                                          detail="You've hit your weekly limit · resets Dec 9, 7am (UTC)"), ADESSO)
        rc, v = verdetto(tmp_path, capsys, 4, reg=reg)
        assert rc == 3 and "limite settimanale" in v["motivo"]

    def test_limite_della_settimana_scorsa_non_conta(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        reg = registra(tmp_path, sessione("a", costo=1, creata="2026-12-02T09:00:00Z", rl=fresco(),
                                          detail="You've hit your weekly limit · resets Dec 2, 7am (UTC)"), ADESSO)
        rc, v = verdetto(tmp_path, capsys, 2, reg=reg)
        assert rc == 0 and v["k"] == 2

    def test_attendi_k_zero(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        reg = registra(tmp_path, sessione("a", costo=200, creata="2026-12-02T09:00:00Z", rl=fresco()), ADESSO)
        rc, v = verdetto(tmp_path, capsys, 4, reg=reg)  # 200 + 31,6 > 210
        assert rc == 3 and v["k"] == 0 and "soglia" in v["motivo"]

    def test_avvia_uno_alla_volta(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        reg = registra(tmp_path, sessione("a", costo=160, creata="2026-12-02T09:00:00Z", rl=fresco()), ADESSO)
        rc, v = verdetto(tmp_path, capsys, 4, reg=reg)  # 160 + 31,6 <= 210 < 160 + 63,2
        assert rc == 0 and v["k"] == 1 and "uno alla volta" in v["riga"]

    def test_avvia_k_insieme_con_tetti(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        for i, (spesa, n, k) in enumerate([(100, 4, 3), (100, 2, 2), (50, 4, 4), (0, 9, 4), (100, 1, 1)]):
            with self.subTest(spesa=spesa, n=n, k=k):
                reg = registra(tmp_path, sessione("a", costo=spesa, creata="2026-12-02T09:00:00Z", rl=fresco()),
                               ADESSO, nome=f"r{i}.jsonl")
                rc, v = verdetto(tmp_path, capsys, n, reg=reg)
                self.assertEqual((rc, v["k"], v["decisione"]), (0, k, "AVVIA"))
                self.assertIn("Euristica", v["avvertenza"])

    def test_verdetto_testo_dichiara_l_euristica(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        reg = registra(tmp_path, sessione("a", costo=0, creata="2026-12-02T09:00:00Z", rl=fresco()), ADESSO)
        capsys.readouterr()
        assert ct.main(["verdetto", "3", "--registro", str(reg), "--ora", ADESSO]) == 0
        out = capsys.readouterr().out
        assert out.startswith("AVVIA 3 thread insieme") and "non una lettura della quota" in out

    def test_soglia_70_dei_300_da_k4_a_k3(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        for i, (spesa, k) in enumerate([(0, 4), (90, 3)]):  # 90 + 3*31,6 = 184,8 <= 210 < 90 + 4*31,6 = 216,4
            with self.subTest(spesa=spesa, k=k):
                reg = registra(tmp_path, sessione("a", costo=spesa, creata="2026-12-02T09:00:00Z", rl=fresco()),
                               ADESSO, nome=f"s{i}.jsonl")
                rc, v = verdetto(tmp_path, capsys, 4, reg=reg)
                self.assertEqual((rc, v["k"], v["soglia"]), (0, k, 0.70))
                self.assertIn("70%", v["soglia_fonte"])

    def test_verdetto_n_non_valido(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        assert ct.main(["verdetto", "0", "--registro", str(tmp_path / "r.jsonl")]) == 2

    # ---------------------------------------------------------------- calibra

    def test_calibra_senza_segnale(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        reg = registra(tmp_path, sessione("a", costo=50), ADESSO)
        assert ct.main(["calibra", "--registro", str(reg)]) == 3

    def test_calibra_propone_e_scrive(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        registra(tmp_path, sessione("a", costo=100, creata="2026-12-02T08:00:00Z"), DOPO)
        reg = registra(tmp_path, sessione("a", costo=380, creata="2026-12-02T08:00:00Z",
                                          detail="You've hit your weekly limit · resets Dec 9, 7am (UTC)"), ADESSO)
        cfg = tmp_path / "consumi.json"
        cfg.write_text(json.dumps({"budget_settimanale_usd": 300, "soglia": 0.7}), encoding="utf-8")
        capsys.readouterr()
        assert ct.main(["calibra", "--registro", str(reg), "--config", str(cfg)]) == 0
        prop = json.loads(capsys.readouterr().out.splitlines()[0])
        assert prop["budget_settimanale_usd"] == 380
        assert json.loads(cfg.read_text())["budget_settimanale_usd"] == 300  # non scrive da solo
        assert ct.main(["calibra", "--registro", str(reg), "--config", str(cfg), "--scrivi"]) == 0
        scritto = json.loads(cfg.read_text())
        assert scritto["budget_settimanale_usd"] == 380 and scritto["soglia"] == 0.7

    def test_configurazione_del_repo_ha_i_valori_attesi(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        cfg = json.loads((ROOT / "plans" / "contesto" / "consumi.json").read_text(encoding="utf-8"))
        assert cfg["budget_settimanale_usd"] == 300 and "INFERRED" in cfg["budget_fonte"]
        assert cfg["soglia"] == 0.70 and cfg["max_thread"] == 4 and cfg["rate_limit_max_eta_minuti"] == 30
        assert {k: v for k, v in cfg.items() if k in ct.DEFAULT and not k.endswith("fonte")} == \
            {k: v for k, v in ct.DEFAULT.items() if not k.endswith("fonte")}

    # ---------------------------------------------------------------- copia per il coordinatore

    def test_installa_e_check_copia(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        dest = tmp_path / "mnt"
        assert ct.main(["--installa", str(dest)]) == 0
        copia = dest / "contatore_token.py"
        prima = copia.read_text(encoding="utf-8").splitlines()[0]
        assert prima.startswith("# copia di scripts/contatore_token.py, sha256 ")
        assert ct.main(["--check-copia", str(copia)]) == 0
        copia.write_text(copia.read_text(encoding="utf-8") + "\n# toccata\n", encoding="utf-8")
        assert ct.main(["--check-copia", str(copia)]) == 1

    def test_check_copia_vecchia_o_senza_intestazione(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        vecchia = tmp_path / "v.py"
        corpo = b"print('vecchio')\n"
        import hashlib
        vecchia.write_bytes((ct.INTESTAZIONE + hashlib.sha256(corpo).hexdigest() + "\n").encode() + corpo)
        assert ct.main(["--check-copia", str(vecchia)]) == 1  # coerente ma diversa dal sorgente
        nuda = tmp_path / "n.py"
        nuda.write_text("x = 1\n", encoding="utf-8")
        assert ct.main(["--check-copia", str(nuda)]) == 1
        assert ct.main(["--check-copia", str(tmp_path / "manca.py")]) == 2

    def test_la_copia_gira_da_sola(self):
        tmp_path, capsys = self.tmp, self.cap  # noqa: F841
        import subprocess
        dest = tmp_path / "mnt"
        ct.main(["--installa", str(dest)])
        f = tmp_path / "s.json"
        f.write_text(json.dumps(sessione("a", costo=10, creata="2026-12-02T09:00:00Z", rl=RESET)), encoding="utf-8")
        reg = tmp_path / "c" / "r.jsonl"
        cp = str(dest / "contatore_token.py")
        assert subprocess.run([sys.executable, "-I", cp, "registra", str(f), "--registro", str(reg), "--ora", ADESSO]).returncode == 0
        r = subprocess.run([sys.executable, "-I", cp, "verdetto", "4", "--registro", str(reg), "--ora", ADESSO],
                           capture_output=True, text=True)
        assert r.returncode == 0 and r.stdout.startswith("AVVIA 4")


FIXTURE = ROOT / "scripts" / "tests" / "fixtures" / "stream_json_rate_limit.jsonl"
RESET_5H = 1796291400   # 2026-12-03T09:50:00Z
RESET_7D = 1796799600   # 2026-12-09T07:00:00Z
OSSERVATA = "2026-12-03T06:00:00Z"
PRESTO = "2026-12-03T06:10:00Z"


def evento(w, f, scritto=OSSERVATA, reset5=RESET_5H, reset7=RESET_7D, stato="allowed"):
    return json.dumps({"type": "rate_limit_event", "rate_limit_info": {
        "status": stato, "resetsAt": reset5, "rateLimitType": "five_hour", "isUsingOverage": False,
        "unifiedWindows": {"five_hour": {"utilization": f, "resetsAt": reset5, "status": stato},
                           "seven_day": {"utilization": w, "resetsAt": reset7, "status": stato}}},
        "session_id": "x", "written_at": scritto})


class TestFinestre(unittest.TestCase):
    """R-152: le due finestre del piano, il verdetto sulle soglie e il gradino di pausa."""

    def setUp(self):
        cartella = tempfile.TemporaryDirectory()
        self.addCleanup(cartella.cleanup)
        self.tmp = Path(cartella.name)
        self.cap = _Cattura(self)
        self.reg = self.tmp / "r.jsonl"

    def leggi(self, w, f, scritto=OSSERVATA, ora=PRESTO, **kw):
        sorgente = self.tmp / f"ev-{w}-{f}-{scritto}.jsonl".replace(":", "")
        sorgente.write_text(evento(w, f, scritto, **kw) + "\n", encoding="utf-8")
        self.cap.readouterr()
        self.assertEqual(ct.main(["finestre", str(sorgente), "--registro", str(self.reg), "--ora", ora]), 0)

    def verdetto(self, n=4, ora=PRESTO):
        self.cap.readouterr()
        rc = ct.main(["verdetto", str(n), "--registro", str(self.reg), "--ora", ora, "--json"])
        return rc, json.loads(self.cap.readouterr().out)

    def gradino(self, ora=PRESTO):
        self.cap.readouterr()
        rc = ct.main(["gradino", "--registro", str(self.reg), "--ora", ora, "--json"])
        return rc, json.loads(self.cap.readouterr().out)

    # ------------------------------------------------------------ lettura

    def test_lettura_da_trace_reale_ridotta(self):
        l = ct.leggi_finestre(FIXTURE.read_text(encoding="utf-8"))
        self.assertEqual((l["five_hour"], l["seven_day"]), (0.31, 0.11))  # l'ultimo evento, non il primo (0,27)
        self.assertEqual((l["five_hour_reset"], l["seven_day_reset"]), ("2026-12-03T09:50:00Z", "2026-12-09T07:00:00Z"))
        self.assertEqual(l["osservata"], "2026-12-03T06:46:03.246Z")

    def test_finestre_scrive_la_riga_del_registro(self):
        self.assertEqual(ct.main(["finestre", str(FIXTURE), "--registro", str(self.reg), "--ora", "2026-12-03T06:50:00Z"]), 0)
        riga = json.loads(self.reg.read_text(encoding="utf-8"))
        self.assertEqual({k: riga[k] for k in ("ora", "tipo", "five_hour", "five_hour_reset", "seven_day", "seven_day_reset", "fonte")},
                         {"ora": "2026-12-03T06:50:00Z", "tipo": "finestre", "five_hour": 0.31,
                          "five_hour_reset": "2026-12-03T09:50:00Z", "seven_day": 0.11,
                          "seven_day_reset": "2026-12-09T07:00:00Z", "fonte": "stream_json_rate_limit.jsonl"})

    def test_lettura_da_testo_con_json_dentro_e_da_get_session(self):
        testo = "log del thread\nrisposta: " + evento(0.4, 0.5) + " fine\n"
        self.assertEqual(ct.leggi_finestre(testo)["seven_day"], 0.4)
        rl = json.loads(evento(0.2, 0.3))["rate_limit_info"]
        snap = json.dumps(sessione("a", rl=rl))
        l = ct.leggi_finestre(snap)
        self.assertEqual((l["seven_day"], l["five_hour"]), (0.2, 0.3))

    def test_get_session_senza_utilization_non_e_una_lettura(self):
        self.assertIsNone(ct.leggi_finestre(json.dumps(sessione("a", rl=RESET))))

    def test_file_senza_evento_esce_2_e_non_scrive(self):
        vuoto = self.tmp / "v.jsonl"
        vuoto.write_text('{"type":"result"}\n', encoding="utf-8")
        self.assertEqual(ct.main(["finestre", str(FIXTURE), str(vuoto), "--registro", str(self.reg)]), 2)
        self.assertFalse(self.reg.exists())  # tutto o niente
        self.assertIn("rate_limit_event", self.cap.readouterr().err)

    def test_le_righe_finestre_non_rompono_le_sessioni(self):
        reg = registra(self.tmp, sessione("a", costo=50, creata="2026-12-02T09:00:00Z", rl=fresco()), ADESSO, nome="r.jsonl")
        with reg.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"ora": ADESSO, "tipo": "finestre", "five_hour": 0.1, "seven_day": 0.1}) + "\n")
        self.cap.readouterr()
        self.assertEqual(ct.main(["stato", "--registro", str(reg), "--ora", ADESSO, "--json"]), 0)
        d = json.loads(self.cap.readouterr().out)
        self.assertEqual(d["totale"]["cost_usd"], 50)
        self.assertEqual(ct.main(["calibra", "--registro", str(reg)]), 3)

    # ------------------------------------------------------------ sonda

    def comando_fixture(self, uscita=0):
        return f"{sys.executable} -c \"import sys;sys.stdout.write(open(sys.argv[1]).read());sys.exit({uscita})\" {FIXTURE}"

    def test_sonda_simulata_registra(self):
        rc = ct.main(["sonda", "--registro", str(self.reg), "--ora", PRESTO, "--comando", self.comando_fixture()])
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(self.reg.read_text(encoding="utf-8"))["five_hour"], 0.31)
        self.assertTrue(list(self.tmp.glob("sonda-*.jsonl")))  # l'uscita grezza resta accanto al registro

    def test_sonda_claude_manca(self):
        rc = ct.main(["sonda", "--registro", str(self.reg), "--comando", "claude-che-non-esiste -p x"])
        self.assertEqual(rc, 2)
        self.assertIn("non trovato", self.cap.readouterr().err)
        self.assertFalse(self.reg.exists())

    def test_sonda_fallisce_senza_lettura(self):
        rc = ct.main(["sonda", "--registro", str(self.reg), "--comando", f"{sys.executable} -c \"import sys;sys.exit(3)\""])
        self.assertEqual(rc, 2)
        self.assertIn("senza rate_limit_event", self.cap.readouterr().err)

    def test_sonda_uscita_non_zero_ma_con_lettura_registra(self):
        rc = ct.main(["sonda", "--registro", str(self.reg), "--ora", PRESTO, "--comando", self.comando_fixture(uscita=1)])
        self.assertEqual(rc, 0)
        self.assertIn("uscito con 1", self.cap.readouterr().err)

    def test_sonda_timeout(self):
        rc = ct.main(["sonda", "--registro", str(self.reg), "--timeout", "0.3",
                      "--comando", f"{sys.executable} -c \"import time;time.sleep(5)\""])
        self.assertEqual(rc, 2)
        self.assertIn("non ha risposto", self.cap.readouterr().err)

    # ------------------------------------------------------------ verdetto

    def test_verdetto_decide_sulle_finestre(self):
        self.leggi(0.11, 0.31)
        rc, v = self.verdetto(4)
        self.assertEqual((rc, v["ramo"], v["decisione"]), (0, "finestre", "AVVIA"))
        self.assertEqual(v["k"], 2)  # cinque ore: floor((0,75-0,31)/0,15) = 2
        self.assertEqual(v["tetti"], {"richiesti": 4, "max_thread": 4, "settimana": 19, "cinque_ore": 2})

    def test_verdetto_testo_dice_il_ramo(self):
        self.leggi(0.11, 0.31)
        self.cap.readouterr()
        self.assertEqual(ct.main(["verdetto", "4", "--registro", str(self.reg), "--ora", PRESTO]), 0)
        self.assertIn("Ramo: finestre misurate", self.cap.readouterr().out)

    def test_lettura_vecchia_ricade_sull_euristica_e_lo_dice(self):
        self.leggi(0.95, 0.95)  # una lettura che da sola direbbe ATTENDI
        rc, v = self.verdetto(4, ora="2026-12-03T06:31:00Z")  # 31 minuti dopo
        self.assertEqual(v["ramo"], "euristica")
        self.assertIn("lettura delle finestre assente o vecchia: euristica sul costo", v["motivo"])
        self.assertIn("Euristica", v["avvertenza"])

    def test_lettura_assente_euristica_anche_se_avvia(self):
        reg = registra(self.tmp, sessione("a", costo=0, creata="2026-12-02T09:00:00Z", rl=fresco()), ADESSO, nome="s.jsonl")
        self.cap.readouterr()
        self.assertEqual(ct.main(["verdetto", "2", "--registro", str(reg), "--ora", ADESSO, "--json"]), 0)
        v = json.loads(self.cap.readouterr().out)
        self.assertEqual((v["ramo"], v["k"]), ("euristica", 2))
        self.assertIn("assente o vecchia", v["motivo"])

    def test_lettura_con_finestra_gia_azzerata_non_comanda(self):
        self.leggi(0.95, 0.95)
        rc, v = self.verdetto(4, ora="2026-12-03T10:00:00Z")  # dopo il reset delle 09:50
        self.assertEqual(v["ramo"], "euristica")

    def test_verdetto_bordi_delle_soglie(self):
        # (settimana, cinque ore, richiesti, k atteso): 0,70 e 0,75 sono già ATTENDI
        casi = [(0.69, 0.10, 4, 0), (0.67, 0.10, 4, 1), (0.64, 0.10, 4, 2), (0.10, 0.60, 4, 0),
                (0.10, 0.45, 4, 1), (0.10, 0.74, 4, 0), (0.10, 0.30, 4, 2), (0.0, 0.15, 4, 3),
                (0.0, 0.0, 9, 3), (0.0, 0.0, 1, 1), (0.70, 0.10, 4, 0), (0.10, 0.75, 4, 0),
                # B4: costo a 5 ore 0,20, bordo esatto: 0,55 -> (0,75-0,55)/0,20 = 1, 0,56 -> 0
                (0.0, 0.55, 4, 1), (0.0, 0.56, 4, 0), (0.0, 0.35, 4, 2), (0.0, 0.1501, 4, 2)]
        for i, (w, f, n, k) in enumerate(casi):
            with self.subTest(w=w, f=f, n=n):
                self.reg.unlink(missing_ok=True)
                self.leggi(w, f)
                rc, v = self.verdetto(n)
                self.assertEqual((v["k"], rc), (k, 0 if k else 3), v["motivo"])
                self.assertEqual(v["ramo"], "finestre")

    def test_attendi_alle_soglie_dice_motivo_e_reset_in_utc(self):
        self.leggi(0.70, 0.80)
        rc, v = self.verdetto(4)
        self.assertEqual(rc, 3)
        self.assertIn("settimana è a 0.70", v["motivo"])
        self.assertIn("reset 2026-12-09T07:00:00Z", v["motivo"])
        self.assertIn("finestra di 5 ore è a 0.80", v["motivo"])
        self.assertIn("reset 2026-12-03T09:50:00Z", v["motivo"])

    def test_attendi_se_una_finestra_non_e_allowed(self):
        self.leggi(0.10, 0.10, stato="rejected")
        rc, v = self.verdetto(4)
        self.assertEqual(rc, 3)
        self.assertIn("rejected", v["motivo"])

    # ------------------------------------------------------------ gradino

    def test_gradini_ai_bordi(self):
        casi = [(0.69, 0.74, "0", 0), (0.70, 0.10, "a", 3), (0.10, 0.75, "a", 3), (0.74, 0.79, "a", 3),
                (0.75, 0.10, "b", 4), (0.10, 0.80, "b", 4), (0.10, 0.89, "b", 4),
                (0.10, 0.90, "c", 5), (0.99, 0.90, "c", 5), (0.0, 0.0, "0", 0)]
        for w, f, g, rc_atteso in casi:
            with self.subTest(w=w, f=f):
                self.reg.unlink(missing_ok=True)
                self.leggi(w, f)
                rc, d = self.gradino()
                self.assertEqual((d["gradino"], rc), (g, rc_atteso))

    def test_gradino_b_stampa_il_reset_da_usare_per_send_later(self):
        self.leggi(0.10, 0.80)
        rc, d = self.gradino()
        self.assertEqual(d["reset"], "2026-12-03T09:50:00Z")
        self.cap.readouterr()
        self.assertEqual(ct.main(["gradino", "--registro", str(self.reg), "--ora", PRESTO]), 4)
        self.assertIn("fino a 2026-12-03T09:50:00Z UTC", self.cap.readouterr().out)
        self.reg.unlink()
        self.leggi(0.76, 0.80)  # tutte e due a b: si aspetta la più lontana (la settimana)
        self.assertEqual(self.gradino()[1]["reset"], "2026-12-09T07:00:00Z")

    def test_gradino_senza_lettura_valida_esce_2(self):
        self.assertEqual(ct.main(["gradino", "--registro", str(self.reg)]), 2)
        self.leggi(0.9, 0.9)
        self.assertEqual(self.gradino(ora="2026-12-03T07:00:00Z")[0], 2)  # 60 minuti: vecchia

    # ------------------------------------------------------------ configurazione e copia

    def test_configurazione_con_fonte_per_ogni_chiave_nuova(self):
        cfg = json.loads((ROOT / "plans" / "contesto" / "consumi.json").read_text(encoding="utf-8"))
        for k, v in {"soglia_settimana": 0.70, "soglia_cinque_ore": 0.75, "gradino_b_margine": 0.05,
                     "gradino_c_cinque_ore": 0.90, "finestre_eta_max_min": 30, "costo_thread_settimana": 0.03,
                     "costo_thread_cinque_ore": 0.20, "margine_reset_s": 60,
                     "sonda_timeout_s": 120}.items():
            self.assertEqual(cfg[k], v, k)
            self.assertTrue(cfg[k + "_fonte"] if k != "finestre_eta_max_min" else cfg["finestre_eta_max_fonte"], k)
        self.assertIn("INFERRED", cfg["costo_thread_settimana_fonte"])
        self.assertIn("INFERRED", cfg["costo_thread_cinque_ore_fonte"])
        self.assertEqual(cfg["soglia"], 0.70)  # quella dell'euristica resta
        for k in ("margine_reset_s", "sonda_timeout_s", "sonda_comando", "costo_thread_cinque_ore", "registro"):
            self.assertIn("INFERRED", cfg[k + "_fonte"], k)
            self.assertGreater(len(cfg[k + "_fonte"]), 40, k)
        self.assertIn("0,0225", cfg["costo_thread_settimana_fonte"])
        self.assertEqual(ct.DEFAULT["costo_thread_cinque_ore"], 0.20)

    def test_la_copia_gira_con_i_comandi_nuovi(self):
        import subprocess
        dest = self.tmp / "mnt"
        self.assertEqual(ct.main(["--installa", str(dest)]), 0)
        cp = str(dest / "contatore_token.py")
        self.assertEqual(ct.main(["--check-copia", cp]), 0)
        env = [sys.executable, "-I", cp]
        r = subprocess.run(env + ["finestre", str(FIXTURE), "--registro", str(self.reg), "--ora", "2026-12-03T06:50:00Z"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        r = subprocess.run(env + ["gradino", "--registro", str(self.reg), "--ora", "2026-12-03T06:55:00Z"], capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout.startswith("gradino 0")), (0, True), r.stderr)

    # ---------------------------------------------------------------- correzioni della lettura a freddo

    def test_osservata_nel_futuro_si_scarta(self):
        self.leggi(0.95, 0.95, scritto="2026-12-03T08:30:00Z", ora=PRESTO)  # registrata alle 06:50 con osservata alle 08:30
        rc, v = self.verdetto(4, ora="2026-12-03T06:55:00Z")
        self.assertEqual(v["ramo"], "euristica")
        self.assertIn("futuro", v["motivo"])
        rc, g = self.gradino(ora="2026-12-03T06:55:00Z")
        self.assertEqual(rc, 2)

    def test_check_copia_da_una_copia_non_e_verificabile(self):
        import subprocess
        dest = self.tmp / "mnt"
        self.assertEqual(ct.main(["--installa", str(dest)]), 0)
        copia = dest / "contatore_token.py"
        r = subprocess.run([sys.executable, "-I", str(copia), "--check-copia", str(copia)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("non verificabile", r.stdout + r.stderr)
        copia.write_text(copia.read_text(encoding="utf-8") + "\n# a mano\n", encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(copia), "--check-copia", str(copia)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout)  # la modifica a mano si vede anche senza sorgente

    def test_aiuto_con_sequenza_e_sonda_che_consuma(self):
        import subprocess
        sc = str(ROOT / "scripts" / "contatore_token.py")
        r = subprocess.run([sys.executable, "-I", sc, "-h"], capture_output=True, text=True)
        for parola in ("list_threads", "get_session", "sonda", "gradino", "sveglia", "Codici d'uscita"):
            self.assertIn(parola, r.stdout)
        r = subprocess.run([sys.executable, "-I", sc, "sonda", "-h"], capture_output=True, text=True)
        self.assertIn("consuma", r.stdout)


if __name__ == "__main__":
    unittest.main()
