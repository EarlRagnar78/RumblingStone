"""`scripts/sveglia_coordinatore.py`: dai thread aperti alle azioni da fare.

Nessuna rete e nessuna chiamata a strumenti: file finti in una cartella temporanea.
"""
from __future__ import annotations

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import sveglia_coordinatore as sv  # noqa: E402

ORA = "2026-12-03T12:00:00Z"
PASSATO = int(datetime(2026, 12, 3, 9, 0, tzinfo=timezone.utc).timestamp())
FUTURO = int(datetime(2026, 12, 3, 15, 0, tzinfo=timezone.utc).timestamp())

PIANO = """# Piano

- [x] **R-101** Chiuso del tutto
  - Thread: Nodo chiuso · Visto: #200 · abc1234 · 2026-12-02 · Jfs
- [x] **R-102** Senza voce
  - Thread: Nodo senza voce · Visto: #201 · def5678 · 2026-12-02 · Jfs
- [x] **R-103** Senza Visto
  - Thread: Nodo senza visto
- [ ] **R-104** Aperto
  - Thread: Nodo aperto · Urgenza: high
- [ ] **R-105** In ordine
  - Thread: Nodo in ordine · Ordine: 2
- [ ] **R-106** Qualunque
  - Thread: Nodo qualunque
- [x] **R-107** Via PR
  - Thread: Nodo via pr · Visto: #300 · 1234abc · 2026-12-02 · Jfs
"""

MS = """# Memoria storica

### MS-0001 · una voce
- **PR:** #50
- **Nodo:** R-101

### MS-0002 · un'altra
- **PR:** #300, #301
- **Nodo:** nessuno
"""


def thread(tid, titolo, stato, **extra):
    d = {"id": tid, "title": titolo, "state": stato, "last_activity": "2026-12-03T11:00:00Z"}
    d.update(extra)
    return d


class Base(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.d = Path(self._t.name)
        self.addCleanup(self._t.cleanup)

    def scrivi(self, nome, contenuto):
        p = self.d / nome
        p.write_text(contenuto if isinstance(contenuto, str) else json.dumps(contenuto), encoding="utf-8")
        return p

    def lancia(self, threads, piano=PIANO, ms=MS, coda=None, sessioni=(), registro=None, extra=()):
        argv = ["--threads", str(self.scrivi("t.json", threads)), "--ora", ORA, "--json"]
        if piano is not None:
            argv += ["--piano", str(self.scrivi("piano.md", piano))]
        if ms is not None:
            argv += ["--memoria-storica", str(self.scrivi("ms.md", ms))]
        cartella = self.d / "coda"
        cartella.mkdir(exist_ok=True)
        for nome in coda or []:
            (cartella / f"{nome}.md").write_text("voce\n", encoding="utf-8")
        argv += ["--coda", str(cartella)]
        if sessioni:
            argv += ["--sessioni"] + [str(self.scrivi(f"s{i}.json", s)) for i, s in enumerate(sessioni)]
        if registro:
            argv += ["--registro", str(registro)]
        argv += list(extra)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            codice = sv.main(argv)
        return codice, (json.loads(out.getvalue()) if out.getvalue().strip().startswith("{") else out.getvalue()), err.getvalue()


    def registro(self, w, f, osservata="2026-12-03T11:50:00Z", rf=FUTURO, rw=FUTURO + 86400):
        iso = lambda t: datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        riga = {"tipo": "finestre", "ora": osservata, "osservata": osservata, "seven_day": w, "five_hour": f}
        if rw is not None:
            riga["seven_day_reset"] = iso(rw)
        if rf is not None:
            riga["five_hour_reset"] = iso(rf)
        return self.scrivi("reg.jsonl", json.dumps(riga) + "\n")



class TestRisolvi(Base):
    def test_risolvi_con_tutte_le_prove(self):
        codice, e, _ = self.lancia([thread("c1", "Nodo chiuso", "done")])
        self.assertEqual(codice, 1)
        a = e["azioni"][0]
        self.assertEqual(a["tipo"], "risolvi")
        self.assertTrue(any("MS-0001" in p for p in a["prove"]))
        self.assertTrue(any("Visto" in p for p in a["prove"]))

    def test_voce_con_solo_pr_e_nodo_nessuno_non_vale(self):
        _, e, _ = self.lancia([thread("c2", "Nodo via pr", "review_ready")])
        a = e["azioni"][0]
        self.assertEqual(a["tipo"], "manca")
        self.assertTrue(any("solo PR, nessun nodo citato" in m for m in a["mancano"]), a["mancano"])

    def test_manca_la_voce_di_memoria(self):
        _, e, _ = self.lancia([thread("c3", "Nodo senza voce", "done")])
        a = e["azioni"][0]
        self.assertEqual(a["tipo"], "manca")
        self.assertTrue(any("memoria storica" in m for m in a["mancano"]))

    def test_coda_sostituisce_la_voce(self):
        _, e, _ = self.lancia([thread("c3", "Nodo senza voce", "done")], coda=["nodo-senza-voce"])
        self.assertEqual(e["azioni"][0]["tipo"], "risolvi")

    def test_manca_il_visto(self):
        _, e, _ = self.lancia([thread("c4", "Nodo senza visto", "done")], coda=["nodo-senza-visto"])
        a = e["azioni"][0]
        self.assertEqual(a["tipo"], "manca")
        self.assertTrue(any("Visto" in m for m in a["mancano"]))

    def test_nodo_non_chiuso_non_si_risolve(self):
        _, e, _ = self.lancia([thread("c5", "Nodo aperto", "done")], coda=["nodo-aperto"])
        a = e["azioni"][0]
        self.assertEqual(a["tipo"], "manca")
        self.assertTrue(any("non [x]" in m for m in a["mancano"]))

    def test_thread_senza_nodo_serve_la_coda(self):
        _, e, _ = self.lancia([thread("c6", "Orfano", "done")])
        self.assertEqual(e["azioni"][0]["tipo"], "manca")
        _, e, _ = self.lancia([thread("c6", "Orfano", "done")], coda=["orfano"])
        self.assertEqual(e["azioni"][0]["tipo"], "risolvi")

    def test_senza_piano_si_dice(self):
        _, e, _ = self.lancia([thread("c6", "Orfano", "done")], piano=None, ms=None)
        self.assertTrue(any("piano non è stato dato" in m for m in e["azioni"][0]["mancano"]))

    def test_working_e_gia_risolti_si_lasciano(self):
        codice, e, _ = self.lancia([thread("w", "Nodo chiuso", "working"),
                                    thread("r", "Nodo chiuso", "done", resolved=True)])
        self.assertEqual(codice, 0)
        self.assertEqual(e["azioni"], [])
        self.assertEqual(len(e["saltati"]), 1)


class TestRiprendi(Base):
    def sess(self, reset, status="rejected", sid="sess-1"):
        return {"ccr": {"id": sid, "title": "Fermo", "session_status": "idle",
                        "external_metadata": {"rate_limit_info": {"status": status, "resetsAt": reset}}}}

    def test_reset_passato_riprendi(self):
        _, e, _ = self.lancia([thread("f", "Fermo", "failed", session_id="sess-1")], sessioni=[self.sess(PASSATO)])
        a = e["azioni"][0]
        self.assertEqual(a["tipo"], "riprendi")
        self.assertIn("messaggio", a)

    def test_reset_futuro_programma_con_ora_utc(self):
        _, e, _ = self.lancia([thread("f", "Fermo", "stopped", session_id="sess-1")], sessioni=[self.sess(FUTURO)])
        a = e["azioni"][0]
        self.assertEqual(a["tipo"], "programma")
        self.assertEqual(a["quando"], "2026-12-03T15:01:00Z")

    def test_abbinamento_per_titolo(self):
        _, e, _ = self.lancia([thread("f", "Fermo", "failed")], sessioni=[self.sess(PASSATO, sid="altro")])
        self.assertEqual(e["azioni"][0]["tipo"], "riprendi")

    def test_limite_dal_testo_del_dettaglio(self):
        s = {"ccr": {"id": "sess-1", "title": "x", "post_turn_summary":
                     {"status_detail": "You've hit your weekly limit · resets Dec 9, 7am (UTC)"}}}
        _, e, _ = self.lancia([thread("f", "Fermo", "failed", session_id="sess-1")], sessioni=[s])
        a = e["azioni"][0]
        self.assertEqual(a["tipo"], "programma")
        self.assertEqual(a["quando"], "2026-12-09T07:01:00Z")

    def test_limite_senza_reset_manca(self):
        _, e, _ = self.lancia([thread("f", "Fermo", "failed", last_error="usage limit reached")])
        self.assertEqual(e["azioni"][0]["tipo"], "manca")

    def test_fallito_per_altro_non_si_riprende(self):
        codice, e, _ = self.lancia([thread("f", "Fermo", "failed", last_error="boom")])
        self.assertEqual(codice, 0)
        self.assertEqual(len(e["saltati"]), 1)

    def test_status_allowed_non_e_un_limite(self):
        codice, _, _ = self.lancia([thread("f", "Fermo", "failed", session_id="sess-1")],
                                   sessioni=[self.sess(PASSATO, status="allowed")])
        self.assertEqual(codice, 0)


class TestGradino(Base):
    def azioni(self, w, f, **kw):
        ts = [thread("n", "Nodo qualunque", "working"), thread("u", "Nodo aperto", "working"),
              thread("o", "Nodo in ordine", "working"), thread("r", "Rev", "review_ready")]
        _, e, _ = self.lancia(ts, registro=self.registro(w, f, **kw), coda=["rev"])
        return e

    def test_bordi_dei_gradini(self):
        casi = [(0.69, 0.10, "0"), (0.70, 0.10, "a"), (0.10, 0.75, "a"), (0.10, 0.80, "b"),
                (0.75, 0.10, "b"), (0.10, 0.89, "b"), (0.10, 0.90, "c")]
        for w, f, atteso in casi:
            with self.subTest(w=w, f=f):
                self.assertEqual(self.azioni(w, f)["gradino"]["gradino"], atteso)

    def test_pausa_solo_ai_non_urgenti(self):
        e = self.azioni(0.10, 0.80)
        pause = [a for a in e["azioni"] if a["tipo"] == "pausa"]
        self.assertEqual([a["thread"]["id"] for a in pause], ["n"])
        self.assertEqual(pause[0]["quando"], "2026-12-03T15:01:00Z")
        urgenti = {s["thread"] for s in e["saltati"]}
        self.assertTrue({"Nodo aperto", "Nodo in ordine"} <= urgenti)

    def test_emergenza_al_gradino_c(self):
        e = self.azioni(0.10, 0.92)
        self.assertEqual([a["tipo"] for a in e["azioni"] if a["thread"]["id"] == "n"], ["emergenza"])

    def test_gradino_a_non_ferma_nessuno(self):
        e = self.azioni(0.72, 0.10)
        self.assertFalse([a for a in e["azioni"] if a["tipo"] in ("pausa", "emergenza")])

    def test_lettura_vecchia_nessuna_pausa_e_avviso(self):
        e = self.azioni(0.10, 0.95, osservata="2026-12-03T10:00:00Z")
        self.assertIsNone(e["gradino"])
        self.assertTrue(e["avvisi"])
        self.assertFalse([a for a in e["azioni"] if a["tipo"] in ("pausa", "emergenza")])

    def test_senza_registro_avviso(self):
        _, e, _ = self.lancia([thread("n", "Nodo qualunque", "working")])
        self.assertTrue(e["avvisi"])

    def test_concordanza_con_contatore_token(self):
        try:
            import contatore_token as ct
        except ImportError:
            self.skipTest("contatore_token non importabile")
        cfg = dict(ct.DEFAULT)
        c = dict(sv.DEFAULT)
        for k in ("soglia_settimana", "soglia_cinque_ore", "gradino_b_margine", "gradino_c_cinque_ore",
                  "finestre_eta_max_min"):
            self.assertEqual(cfg[k], c[k], k)
        for w in (0.0, 0.69, 0.70, 0.74, 0.75, 0.80, 0.89, 0.90, 0.99):
            for f in (0.0, 0.74, 0.75, 0.79, 0.80, 0.89, 0.90, 1.0):
                e = self.azioni(w, f)
                atteso = ct.sul_gradino({"seven_day": w, "five_hour": f}, cfg)["gradino"]
                with self.subTest(w=w, f=f):
                    self.assertEqual(e["gradino"]["gradino"], atteso)


class TestIngressi(Base):
    def test_threads_con_chiave_e_testo_con_json_dentro(self):
        t = {"threads": [thread("c1", "Nodo chiuso", "done")]}
        codice, _, _ = self.lancia(t)
        self.assertEqual(codice, 1)
        codice, _, _ = self.lancia("Ecco i thread:\n" + json.dumps(t) + "\nfine")
        self.assertEqual(codice, 1)

    def test_stato_sconosciuto_esce_2(self):
        codice, _, err = self.lancia([thread("x", "X", "dormiente")])
        self.assertEqual(codice, 2)
        self.assertIn("dormiente", err)

    def test_file_mancante_esce_2(self):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(sv.main(["--threads", str(self.d / "non-c-e.json")]), 2)

    def test_senza_azioni_esce_0_e_testo(self):
        out = io.StringIO()
        p = self.scrivi("t.json", [thread("w", "Nodo qualunque", "working")])
        with contextlib.redirect_stdout(out):
            self.assertEqual(sv.main(["--threads", str(p), "--ora", ORA]), 0)
        self.assertIn("Nessuna azione", out.getvalue())

    def test_urgenti_da_riga_di_comando(self):
        reg = TestGradino.registro(self, 0.10, 0.80)
        _, e, _ = self.lancia([thread("n", "Nodo qualunque", "working")], registro=reg, extra=["--urgenti", "R-106"])
        self.assertEqual(e["azioni"], [])


def piano_con(*nodi):
    """nodi: (stato, id, titolo_nodo, campi) -> testo del piano."""
    righe = ["# Piano", ""]
    for stato, nid, tit, campi in nodi:
        righe.append(f"- [{stato}] **{nid}** {tit}")
        righe.append("  - " + " · ".join(f"{k}: {v}" for k, v in campi.items()))
    return "\n".join(righe) + "\n"


def rl_sess(rl, sid="sess-1", titolo="Fermo", dettaglio=None):
    ccr = {"id": sid, "title": titolo, "session_status": "idle", "external_metadata": {"rate_limit_info": rl}}
    if dettaglio:
        ccr["post_turn_summary"] = {"status_detail": dettaglio}
    return {"ccr": ccr}


def finestre_rl(tipo=None, **kw):
    """rate_limit_info con unifiedWindows: kw = five_hour=(status, reset), seven_day=(status, reset), top=reset."""
    uw = {}
    for nome in ("five_hour", "seven_day"):
        if nome in kw:
            st, r = kw[nome]
            uw[nome] = {"utilization": 0.5, "status": st, "resetsAt": r}
    rl = {"status": "rejected", "unifiedWindows": uw}
    if tipo:
        rl["rateLimitType"] = tipo
    if "top" in kw:
        rl["resetsAt"] = kw["top"]
    return rl


class TestCorrezioni(Base):
    """Le correzioni della lettura a freddo (B1-B6, M1-M13)."""

    def un_thread_fermo(self, rl, dettaglio=None, **extra):
        return self.lancia([thread("f", "Fermo", "failed", session_id="sess-1", **extra)],
                           sessioni=[rl_sess(rl, dettaglio=dettaglio)], registro=extra.pop("registro", None))

    # ---- B1: sotto gradino la ripresa non parte

    def test_b1_sotto_gradino_b_riprendi_diventa_attendi(self):
        reg = self.registro(0.10, 0.80)
        _, e, _ = self.lancia([thread("f", "Fermo", "failed", session_id="sess-1")], registro=reg,
                              sessioni=[rl_sess({"status": "rejected", "resetsAt": PASSATO})])
        a = e["azioni"][0]
        self.assertEqual(a["tipo"], "attendi")
        self.assertIn("gradino b", a["motivo"])

    def test_b1_sotto_gradino_a_attendi_e_a_zero_riprendi(self):
        for w, atteso in ((0.72, "attendi"), (0.10, "riprendi")):
            with self.subTest(w=w):
                _, e, _ = self.lancia([thread("f", "Fermo", "failed", session_id="sess-1")],
                                      registro=self.registro(w, 0.10),
                                      sessioni=[rl_sess({"status": "rejected", "resetsAt": PASSATO})])
                self.assertEqual(e["azioni"][0]["tipo"], atteso)

    def test_b1_programma_usa_il_piu_tardo_dei_due_reset(self):
        r_thread = FUTURO  # 15:00
        for rf_gradino, atteso in ((FUTURO + 7200, "2026-12-03T17:01:00Z"), (FUTURO - 3600, "2026-12-03T15:01:00Z")):
            with self.subTest(gradino=rf_gradino):
                _, e, _ = self.lancia([thread("f", "Fermo", "stopped", session_id="sess-1")],
                                      registro=self.registro(0.10, 0.80, rf=rf_gradino),
                                      sessioni=[rl_sess({"status": "rejected", "resetsAt": r_thread})])
                a = e["azioni"][0]
                self.assertEqual((a["tipo"], a["quando"]), ("programma", atteso))

    # ---- B2/M4: il reset del thread viene dalla finestra che limita

    def prova_reset(self, rl, dettaglio=None):
        _, e, _ = self.lancia([thread("f", "Fermo", "failed", session_id="sess-1")],
                              sessioni=[rl_sess(rl, dettaglio=dettaglio)])
        return e["azioni"][0]

    def test_b2_conta_la_finestra_non_allowed(self):
        rl = finestre_rl(five_hour=("allowed", PASSATO), seven_day=("rejected", FUTURO + 86400), top=PASSATO)
        a = self.prova_reset(rl)
        self.assertEqual((a["tipo"], a["quando"]), ("programma", "2026-12-04T15:01:00Z"))

    def test_b2_senza_stati_conta_il_rate_limit_type(self):
        rl = finestre_rl("seven_day", five_hour=("allowed", PASSATO), seven_day=("allowed", FUTURO + 86400), top=PASSATO)
        a = self.prova_reset(rl)
        self.assertEqual((a["tipo"], a["quando"]), ("programma", "2026-12-04T15:01:00Z"))

    def test_b2_finestra_ignota_si_usa_il_massimo_dei_reset(self):
        rl = finestre_rl(five_hour=("allowed", PASSATO), seven_day=("allowed", FUTURO))
        a = self.prova_reset(rl)
        self.assertEqual((a["tipo"], a["quando"]), ("programma", "2026-12-03T15:01:00Z"))

    def test_b2_testo_e_json_discordi_manca_con_i_due_valori(self):
        rl = finestre_rl(five_hour=("rejected", FUTURO))
        a = self.prova_reset(rl, dettaglio="You've hit your weekly limit · resets Dec 9, 7am (UTC)")
        self.assertEqual(a["tipo"], "manca")
        testo = " ".join(a["mancano"])
        self.assertIn("2026-12-03T15:00:00Z", testo)
        self.assertIn("2026-12-09T07:00:00Z", testo)

    def test_b2_testo_e_json_concordi_vanno(self):
        rl = finestre_rl(five_hour=("rejected", FUTURO))
        a = self.prova_reset(rl, dettaglio="You've hit your limit · resets Dec 3, 3pm (UTC)")
        self.assertEqual(a["tipo"], "programma")

    # ---- B3: senza nodo e' urgente

    def test_b3_thread_senza_nodo_e_urgente(self):
        reg = self.registro(0.10, 0.80)
        _, e, _ = self.lancia([thread("o", "Orfano", "working")], registro=reg)
        self.assertEqual(e["azioni"], [])
        self.assertIn("senza nodo", e["saltati"][0]["motivo"])

    def test_b3_non_urgenti_a_mano(self):
        reg = self.registro(0.10, 0.80)
        _, e, _ = self.lancia([thread("o", "Orfano", "working")], registro=reg, extra=["--non-urgenti", "Orfano"])
        self.assertEqual(e["azioni"][0]["tipo"], "pausa")
        _, e, _ = self.lancia([thread("o", "Orfano", "working")], registro=reg,
                              extra=["--non-urgenti", "o", "--urgenti", "Orfano"])
        self.assertEqual(e["azioni"], [])

    # ---- B5: l'avvio

    def test_b5_avvio_per_gradino(self):
        for w, f, avvio in ((0.10, 0.10, True), (0.72, 0.10, False), (0.10, 0.80, False), (0.10, 0.92, False)):
            with self.subTest(w=w, f=f):
                _, e, _ = self.lancia([thread("n", "Nodo qualunque", "working")], registro=self.registro(w, f))
                self.assertIs(e["avvio"], avvio)
                self.assertTrue(e["avvio_motivo"])

    def test_b5_non_valutabile_fallisce_chiuso(self):
        _, e, _ = self.lancia([thread("n", "Nodo qualunque", "working")], registro=self.registro(0.1, 0.1, osservata="2026-12-03T10:00:00Z"))
        self.assertIs(e["avvio"], False)

    def test_b5_il_testo_dice_nessun_avvio(self):
        reg = self.registro(0.10, 0.80)
        p = self.scrivi("t.json", [thread("n", "Nodo qualunque", "working")])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            sv.main(["--threads", str(p), "--ora", ORA, "--registro", str(reg)])
        self.assertIn("NESSUN AVVIO: ", out.getvalue())

    # ---- B6: l'aiuto

    def test_b6_aiuto_con_azioni_strumenti_e_sequenza(self):
        r = subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "sveglia_coordinatore.py"), "-h"],
                           capture_output=True, text=True)
        for parola in ("set_thread_resolved", "message_thread", "send_later", "interrupt_session",
                       "list_threads", "get_session", "gradino", "Codici d'uscita"):
            self.assertIn(parola, r.stdout)
        self.assertIn("\n  risolvi", r.stdout)  # RawDescription: le righe non si riflussano

    # ---- M1, M2, M3

    def piano_uno(self, campi, stato="x", nid="R-201", titolo="Il thread"):
        return piano_con((stato, nid, "Nodo", {"Thread": titolo, **campi}))

    def test_m1_uno_sha_ha_almeno_una_lettera(self):
        ms = "### MS-0001\n- **PR:** #1\n- **Nodo:** R-201\n"
        for visto, atteso in (("1234567 · 2026-12-02", "manca"), ("#9 · abc1234 · x", "risolvi"),
                              ("2026120 · x", "manca")):
            with self.subTest(visto=visto):
                _, e, _ = self.lancia([thread("t", "Il thread", "done")], piano=self.piano_uno({"Visto": visto}), ms=ms)
                self.assertEqual(e["azioni"][0]["tipo"], atteso)

    def test_m2_voce_senza_campo_nodo_vale_per_pr(self):
        ms = "### MS-0001\n- **PR:** #300\n"
        _, e, _ = self.lancia([thread("t", "Il thread", "done")],
                              piano=self.piano_uno({"Visto": "#300 · abc1234 · x"}), ms=ms)
        self.assertEqual(e["azioni"][0]["tipo"], "risolvi")

    def test_m2_voce_con_altro_nodo_non_vale(self):
        ms = "### MS-0001\n- **PR:** #300\n- **Nodo:** R-999\n"
        _, e, _ = self.lancia([thread("t", "Il thread", "done")],
                              piano=self.piano_uno({"Visto": "#300 · abc1234 · x"}), ms=ms)
        self.assertEqual(e["azioni"][0]["tipo"], "manca")

    def test_m3_piu_nodi_per_lo_stesso_thread(self):
        piano = piano_con(("x", "R-201", "A", {"Thread": "Il thread", "Visto": "#1 · abc1234"}),
                          ("x", "R-202", "B", {"Thread": "Il thread", "Visto": "#1 · abc1234"}))
        _, e, _ = self.lancia([thread("t", "Il thread", "done")], piano=piano, coda=["il-thread"])
        a = e["azioni"][0]
        self.assertEqual(a["tipo"], "manca")
        self.assertTrue(any("più nodi per questo thread" in m for m in a["mancano"]))

    # ---- M5, M6, M7

    def test_m5_il_margine_vale_anche_per_riprendi(self):
        for scarto, atteso in ((30, "programma"), (61, "riprendi")):
            with self.subTest(scarto=scarto):
                ora = int(datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc).timestamp())
                _, e, _ = self.lancia([thread("f", "Fermo", "failed", session_id="sess-1")],
                                      sessioni=[rl_sess({"status": "rejected", "resetsAt": ora - scarto})])
                self.assertEqual(e["azioni"][0]["tipo"], atteso)

    def test_m6_pausa_senza_reset_manca(self):
        reg = self.registro(0.10, 0.80, rf=None, rw=None)
        _, e, _ = self.lancia([thread("n", "Nodo qualunque", "working")], registro=reg)
        self.assertEqual(e["azioni"][0]["tipo"], "manca")

    def test_m7_blocked_va_nei_saltati(self):
        codice, e, _ = self.lancia([thread("b", "Nodo chiuso", "blocked")])
        self.assertEqual(codice, 0)
        self.assertIn("bloccato, serve una persona", e["saltati"][0]["motivo"])

    # ---- M9: la config

    def test_m9_config_con_altri_nomi(self):
        piano = ("- [x] **ISS-7** Titolo\n  - Filone: Altro thread · Prova: #5 · abc1234 · x\n")
        ms = "### VOCE-1\n- **PR:** #5\n- **Nodo:** ISS-7\n"
        cfg = self.scrivi("cfg.json", {"id_nodo_regex": r"ISS-\d+", "campo_thread": "Filone", "campo_visto": "Prova",
                                       "prefisso_ms": "VOCE-", "campi_piano": ["Filone", "Prova"]})
        _, e, _ = self.lancia([thread("t", "Altro thread", "done")], piano=piano, ms=ms, extra=["--config", str(cfg)])
        self.assertEqual(e["azioni"][0]["tipo"], "risolvi", e["azioni"][0])

    def test_m9_il_messaggio_di_ripresa_e_in_config(self):
        cfg = self.scrivi("cfg.json", {"messaggio_ripresa": "Riparti."})
        _, e, _ = self.lancia([thread("f", "Fermo", "failed", session_id="sess-1")], extra=["--config", str(cfg)],
                              sessioni=[rl_sess({"status": "rejected", "resetsAt": PASSATO})])
        self.assertEqual(e["azioni"][0]["messaggio"], "Riparti.")

    # ---- M12, M13

    def test_m12_registro_dalla_config(self):
        reg = self.registro(0.10, 0.80)
        cfg = self.scrivi("cfg.json", {"registro": str(reg)})
        _, e, _ = self.lancia([thread("n", "Nodo qualunque", "working")], extra=["--config", str(cfg)])
        self.assertEqual(e["gradino"]["gradino"], "b")

    def test_m12_senza_registro_avviso_forte_e_nessun_avvio(self):
        _, e, _ = self.lancia([thread("n", "Nodo qualunque", "working")])
        self.assertIs(e["avvio"], False)
        self.assertTrue(any("ATTENZIONE" in a for a in e["avvisi"]))

    def test_m13_osservata_nel_futuro_si_scarta(self):
        _, e, _ = self.lancia([thread("n", "Nodo qualunque", "working")],
                              registro=self.registro(0.10, 0.95, osservata="2026-12-03T12:30:00Z"))
        self.assertIsNone(e["gradino"])
        self.assertTrue(any("futuro" in a for a in e["avvisi"]))

    # ---- minori

    def test_minore_rate_limiting_non_e_un_limite(self):
        _, e, _ = self.lancia([thread("f", "Fermo", "failed", last_error="rate limiting applied to retries")])
        self.assertEqual(e["azioni"], [])

    def test_minore_reset_senza_fuso_manca(self):
        _, e, _ = self.lancia([thread("f", "Fermo", "failed", last_error="You've hit your limit · resets 3pm")])
        a = e["azioni"][0]
        self.assertEqual(a["tipo"], "manca")
        self.assertTrue(any("fuso" in m for m in a["mancano"]))

    def test_minore_titolo_ambiguo_manca(self):
        s = [rl_sess({"status": "rejected", "resetsAt": PASSATO}, sid="a", titolo="Fermo"),
             rl_sess({"status": "rejected", "resetsAt": PASSATO}, sid="b", titolo="Fermo")]
        _, e, _ = self.lancia([thread("f", "Fermo", "failed")], sessioni=s)
        a = e["azioni"][0]
        self.assertEqual(a["tipo"], "manca")
        self.assertTrue(any("ambigu" in m for m in a["mancano"]))

    def test_m8_copia_che_si_controlla_da_sola_non_e_verificabile(self):
        subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "sveglia_coordinatore.py"),
                        "--installa", str(self.d / "bin")], capture_output=True, text=True, check=True)
        copia = self.d / "bin" / "sveglia_coordinatore.py"
        r = subprocess.run([sys.executable, "-I", str(copia), "--check-copia", str(copia)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("non verificabile", r.stdout + r.stderr)
        # dal sorgente, una copia vecchia (ma coerente) e' rilevata
        corpo = b"print('vecchio')\n"
        import hashlib
        vecchia = self.d / "v.py"
        vecchia.write_bytes((sv.INTESTAZIONE + hashlib.sha256(corpo).hexdigest() + "\n").encode() + corpo)
        r = subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "sveglia_coordinatore.py"),
                            "--check-copia", str(vecchia)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout)


class TestCopia(Base):
    def test_installa_check_e_gira_isolata(self):
        r = subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "sveglia_coordinatore.py"),
                            "--installa", str(self.d / "bin")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        copia = self.d / "bin" / "sveglia_coordinatore.py"
        self.assertTrue(copia.read_text().startswith(sv.INTESTAZIONE))
        r = subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "sveglia_coordinatore.py"),
                            "--check-copia", str(copia)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)  # dal sorgente: la copia corrisponde
        r = subprocess.run([sys.executable, "-I", str(copia), "--check-copia", str(copia)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2, r.stdout)  # da se stessa: non verificabile (M8)
        t = self.scrivi("t.json", [thread("c1", "Orfano", "done")])
        r = subprocess.run([sys.executable, "-I", str(copia), "--threads", str(t), "--ora", ORA],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("manca", r.stdout)
        copia.write_text(copia.read_text() + "\n# a mano\n")
        r = subprocess.run([sys.executable, "-I", str(copia), "--check-copia", str(copia)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)


if __name__ == "__main__":
    unittest.main()
