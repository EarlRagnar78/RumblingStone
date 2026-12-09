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
        voci = coda if isinstance(coda, dict) else {n: "voce\n" for n in coda or []}
        for nome, contenuto in voci.items():  # coda come dict: nome file -> contenuto
            (cartella / f"{nome}.md").write_text(contenuto, encoding="utf-8")
        argv += ["--coda", str(cartella)]
        if sessioni:
            argv += ["--sessioni"] + [str(self.scrivi(f"s{i}.json", s)) for i, s in enumerate(sessioni)]
        if registro:
            argv += ["--registro", str(registro)]
        if not any(x == "--config" for x in extra):  # i test di prima del passo e non vogliono avvia, visto e collega
            argv += ["--config", str(self.scrivi("cfg-senza-passo-e.json", {"passo_e": False}))]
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


def pr(num, titolo, stato="draft", ci="SUCCESS", sid=None, **extra):
    sid = f"session_P{num}" if sid is None else sid
    d = {"repo": "x/y", "number": num, "title": titolo, "state": stato,
         "url": f"https://github.com/x/y/pull/{num}", "head_ref": "b", "base_ref": "main"}
    if ci is not None:
        d["ci_rollup_state"] = ci
    if sid:
        d["session_id"] = sid
    d.update(extra)
    return d


MIN25 = "2026-12-03T11:35:00Z"   # ORA 12:00: 25 minuti prima
MIN10 = "2026-12-03T11:50:00Z"   # 10 minuti prima


class TestVia(Base):
    def via(self, threads, prs, piano=None, extra=(), coda=None):
        codice, esito, err = self.lancia(threads, piano=piano, coda=coda,
                                         extra=["--prs", str(self.scrivi("prs.json", prs)), *extra])
        self.assertNotIsInstance(esito, str, err)
        return codice, esito, [a for a in esito["azioni"] if a["tipo"] == "via"]

    def test_abbina_cse_e_session_sul_suffisso(self):
        self.assertEqual(sv.suffisso_sessione("cse_01KdRg4J"), sv.suffisso_sessione("session_01KdRg4J"))
        self.assertIsNone(sv.suffisso_sessione(None))
        self.assertNotEqual(sv.suffisso_sessione("cse_AAA"), sv.suffisso_sessione("session_BBB"))

    def test_list_threads_reale_usa_thread_id_e_conserva_i_campi(self):
        reale = {"next_cursor": "x", "total": 1, "sessions": [{
            "created_at": "2026-11-29T09:45:14Z", "last_activity_at": "2026-12-03T16:52:38Z",
            "session_id": "cse_01KdRg4JMYnuttFd9J7XWZYP", "state": "working", "status": "active",
            "status_bucket": "working", "status_category": "review_ready", "thread_id": "cmsg_019syk",
            "title": "Valutare Serena"}]}
        t = sv.leggi_thread(json.dumps(reale))[0]
        self.assertEqual(t["id"], "cmsg_019syk")
        self.assertEqual(t["session_id"], "cse_01KdRg4JMYnuttFd9J7XWZYP")
        self.assertEqual(t["status_bucket"], "working")
        self.assertEqual(t["status_category"], "review_ready")
        self.assertEqual(t["ultima_attivita"], "2026-12-03T16:52:38Z")

    def test_pr_verde_senza_thread_e_del_piano(self):
        c, e, v = self.via([thread("c1", "Altro", "working")], {"pull_requests": [pr(610, "R-151: cifre", sid="session_ZZZ")]})
        self.assertEqual(c, 1)
        self.assertEqual(len(v), 1)
        a = v[0]
        self.assertEqual((a["thread"], a["thread_id"], a["pr"], a["ci"], a["nodo"]), ("(nessun thread)", None, 610, "SUCCESS", "R-151"))
        self.assertEqual(a["url"], "https://github.com/x/y/pull/610")
        self.assertEqual(a["posizione"], 1)
        self.assertIn("list_prs: #610 draft SUCCESS", a["prove"])
        self.assertIsNone(a["messaggio"])
        self.assertEqual(a["gesto"], "merge")
        self.assertFalse(a["consuma"])
        self.assertIn("PR verde senza thread: va in merge dal coordinatore (nessun messaggio)", a["motivo"])

    def test_pr_non_del_piano_senza_thread_e_saltata(self):
        c, e, v = self.via([thread("c1", "Altro", "working")], [pr(7, "Correzione refuso")])
        self.assertEqual(v, [])
        self.assertTrue(any("#7" in s["thread"] or "#7" in s["motivo"] for s in e["saltati"]))

    def test_pr_verde_con_thread_attivo_non_da_azione(self):
        t = thread("c1", "Attivo", "working", session_id="cse_AAA", last_activity=MIN10, status_bucket="working")
        c, e, v = self.via([t], [pr(5, "R-120: x", sid="session_AAA")])
        self.assertEqual(v, [])
        self.assertEqual(c, 0)
        self.assertTrue(any("#5" in s["motivo"] or "#5" in s["thread"] for s in e["saltati"]))

    def test_review_ready_fermo_25_min_con_ci_pending(self):
        t = thread("c1", "Fermo", "review_ready", session_id="cse_AAA", last_activity=MIN25)
        c, e, v = self.via([t], [pr(5, "R-120: x", ci="PENDING", sid="session_AAA")])
        self.assertEqual(len(v), 1)
        self.assertEqual(v[0]["thread"], "Fermo")
        self.assertEqual(v[0]["thread_id"], "c1")
        self.assertEqual(v[0]["attesa_min"], 25)
        self.assertEqual(v[0]["gesto"], "riavvia")
        self.assertIn("La tua PR è verde", v[0]["messaggio"])
        self.assertIn("25 minuti", v[0]["motivo"])
        self.assertIn("PENDING", v[0]["motivo"])

    def test_fermo_10_min_con_ci_pending_niente(self):
        t = thread("c1", "Fermo", "review_ready", session_id="cse_AAA", last_activity=MIN10)
        c, e, v = self.via([t], [pr(5, "R-120: x", ci="PENDING", sid="session_AAA")])
        self.assertEqual(v, [])
        self.assertEqual([a for a in e["azioni"] if a["tipo"] in ("risolvi", "manca")], [])

    def test_thread_blocked_con_ci_non_verde_resta_saltato(self):
        t = thread("c1", "Fermo", "blocked", session_id="cse_AAA", last_activity=MIN25)
        c, e, v = self.via([t], [pr(5, "R-120: x", ci="PENDING", sid="session_AAA")])
        self.assertEqual(v, [])
        self.assertEqual(c, 0)
        self.assertTrue(any("#5" in s["thread"] for s in e["saltati"]))

    def test_thread_blocked_da_poco_con_pr_verde_manca(self):
        t = thread("c1", "Fermo", "blocked", session_id="cse_AAA", last_activity=MIN10)
        c, e, v = self.via([t], [pr(5, "R-120: x", sid="session_AAA")])
        self.assertEqual(v, [])
        m = [a for a in e["azioni"] if a["tipo"] == "manca"]
        self.assertEqual(len(m), 1)
        self.assertEqual((m[0]["pr"], m[0]["url"]), (5, "https://github.com/x/y/pull/5"))
        self.assertIn("thread bloccato con PR verde: guarda tu se aspetta solo il via", " ".join(m[0]["mancano"]))
        self.assertEqual(c, 1)

    def test_thread_blocked_da_oltre_20_minuti_con_pr_verde_e_via_o_rispondi(self):
        # Jfs, 3/12 22:56: un thread che aspetta il via da più di 20 minuti non è «serve una persona»
        t = thread("c1", "Fermo", "blocked", session_id="cse_AAA", last_activity=MIN25)
        c, e, v = self.via([t], [pr(5, "R-120: x", sid="session_AAA")])
        self.assertEqual([(a["pr"], a["gesto"], a["etichetta"], a["attesa_min"]) for a in v], [(5, "merge", "via o rispondi", 25)])
        self.assertFalse([a for a in e["azioni"] if a["tipo"] == "manca"])

    def test_pr_merged_e_closed_ignorate_anche_maiuscole(self):
        for stato in ("merged", "CLOSED", "Merged"):
            c, e, v = self.via([thread("c1", "Altro", "working")], [pr(9, "R-130: x", stato=stato)])
            self.assertEqual(v, [], stato)

    def test_stato_open_maiuscolo_vale(self):
        c, e, v = self.via([thread("c1", "Altro", "working")], [pr(9, "R-130: x", stato="OPEN", ci="success")])
        self.assertEqual(len(v), 1)

    def test_review_ready_con_pr_aperta_e_via_non_risolvi(self):
        t = thread("c1", "Nodo chiuso", "review_ready", session_id="cse_AAA", last_activity=MIN25)
        c, e, v = self.via([t], [pr(200, "R-101: x", sid="session_AAA")], piano=PIANO)
        self.assertEqual(len(v), 1)
        self.assertEqual([a for a in e["azioni"] if a["tipo"] in ("risolvi", "manca")], [])
        # con la PR chiusa, invece, il thread si risolve come prima
        c, e, v = self.via([t], [pr(200, "R-101: x", stato="merged", sid="session_AAA")], coda=["nodo-chiuso"])
        self.assertEqual(v, [])
        self.assertTrue(any(a["tipo"] == "risolvi" for a in e["azioni"]))

    def test_ordine_per_ordine_del_nodo_poi_per_numero(self):
        piano = PIANO + "- [ ] **R-150** Primo\n  - Thread: Primo · Ordine: 1\n- [ ] **R-199** Senza ordine\n  - Thread: Senza ordine\n"
        prs = [pr(30, "R-106: a"), pr(20, "R-105: b"), pr(40, "R-150: c"), pr(10, "R-199: d")]
        c, e, v = self.via([thread("c1", "Altro", "working")], prs, piano=piano)
        self.assertEqual([a["pr"] for a in v], [40, 20, 10, 30])  # Ordine 1, 2, poi senza ordine per numero
        self.assertEqual([a["posizione"] for a in v], [1, 2, 3, 4])

    def test_testo_marca_la_prima_in_coda(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            sv.main(["--threads", str(self.scrivi("t.json", [thread("c1", "Altro", "working")])), "--ora", ORA,
                     "--prs", str(self.scrivi("p.json", [pr(1, "R-1: a"), pr(2, "R-2: b")]))])
        t = out.getvalue()
        self.assertIn("prima in coda", t)
        self.assertEqual(t.count("prima in coda"), 1)
        self.assertIn("dai il via / riavvia", t)

    def test_senza_prs_nulla_cambia(self):
        t = thread("c1", "Nodo chiuso", "review_ready", session_id="cse_AAA")
        c, e, _ = self.lancia([t], coda=["nodo-chiuso"])
        self.assertTrue(any(a["tipo"] == "risolvi" for a in e["azioni"]))
        self.assertFalse(any(a["tipo"] == "via" for a in e["azioni"]))

    def test_config_attesa_via_min(self):
        t = thread("c1", "Fermo", "review_ready", session_id="cse_AAA", last_activity=MIN10)
        cfg = self.scrivi("cfg.json", {"attesa_via_min": 5, "messaggio_via": "vai"})
        c, e, v = self.via([t], [pr(5, "R-120: x", ci="PENDING", sid="session_AAA")], extra=["--config", str(cfg)])
        self.assertEqual(len(v), 1)
        self.assertEqual(v[0]["messaggio"], "vai")

    def riavvia(self, **kw):
        t = thread("c1", "Fermo", "working", session_id="cse_AAA", last_activity=MIN25)
        return self.via([t], [pr(9, "R-130: x", ci="PENDING", sid="session_AAA")], **kw)

    def test_riavvia_a_gradino_b_consuma(self):
        c, e, v = self.riavvia(extra=["--registro", str(self.registro(0.80, 0.10))])
        self.assertEqual((v[0]["gesto"], v[0]["consuma"]), ("riavvia", True))
        self.assertIn("consuma: gradino b", v[0]["motivo"])

    def test_riavvia_con_gradino_non_valutabile_consuma(self):
        c, e, v = self.riavvia()
        self.assertTrue(v[0]["consuma"])
        self.assertIn("consuma: gradino non valutabile", v[0]["motivo"])

    def test_riavvia_a_gradino_0_non_consuma(self):
        c, e, v = self.riavvia(extra=["--registro", str(self.registro(0.10, 0.10))])
        self.assertFalse(v[0]["consuma"])
        self.assertNotIn("consuma:", v[0]["motivo"])

    def test_merge_non_consuma_anche_a_gradino_b(self):
        reg = self.registro(0.80, 0.10)
        c, e, v = self.via([thread("c1", "Altro", "working")], [pr(9, "R-130: x")], extra=["--registro", str(reg)])
        self.assertEqual((v[0]["gesto"], v[0]["consuma"]), ("merge", False))

    def test_riavvia_su_working_fermo_avverte_del_comando_lungo(self):
        c, e, v = self.riavvia()
        self.assertIn("controlla prima che non stia eseguendo un comando lungo", v[0]["motivo"])
        t = thread("c1", "Fermo", "review_ready", session_id="cse_AAA", last_activity=MIN25)
        c, e, v = self.via([t], [pr(9, "R-130: x", ci="PENDING", sid="session_AAA")])
        self.assertNotIn("comando lungo", v[0]["motivo"])

    def test_contenitore_vuoto_e_valido(self):
        for contenuto in ({"pull_requests": []}, []):
            c, e, v = self.via([thread("c1", "Altro", "working")], contenuto)
            self.assertEqual((c, v), (0, []))
        self.assertEqual(sv.leggi_prs("[]"), ([], False))
        with self.assertRaises(sv.ErroreInput):
            sv.leggi_prs('{"foo": 1}')

    def test_pr_senza_session_id_del_piano_manca(self):
        c, e, _ = self.lancia([thread("c1", "Altro", "working")], piano=None,
                              extra=["--prs", str(self.scrivi("p.json", [pr(9, "R-130: x", ci="SUCCESS", sid="")]))])
        self.assertFalse(any(a["tipo"] == "via" for a in e["azioni"]))
        m = [a for a in e["azioni"] if a["tipo"] == "manca" and a.get("pr") == 9]
        self.assertEqual(len(m), 1)
        self.assertIn("PR senza session_id: non so se un thread ci lavora", " ".join(m[0]["mancano"]))
        self.assertEqual(m[0]["url"], "https://github.com/x/y/pull/9")

    def test_nodo_con_confini(self):
        for titolo in ("PR-12: x", "R-12abc: x", "Fix R-1500x", "senza nodo"):
            c, e, v = self.via([thread("c1", "Altro", "working")], [pr(9, titolo, sid="session_ZZZ")])
            self.assertEqual(v, [], titolo)
        c, e, v = self.via([thread("c1", "Altro", "working")], [pr(9, "Fix (R-12) x", sid="session_ZZZ")])
        self.assertEqual(v[0]["nodo"], "R-12")

    def test_con_piano_il_nodo_deve_esistere(self):
        prs = [pr(9, "R-777: nodo che non c'e", sid="session_ZZZ"), pr(10, "R-106: nodo del piano", sid="session_YYY")]
        c, e, v = self.via([thread("c1", "Altro", "working")], prs, piano=PIANO)
        self.assertEqual([a["pr"] for a in v], [10])
        self.assertTrue(any("#9" in s["thread"] for s in e["saltati"]))
        # abbinata a un thread, la PR non del piano resta in gioco (specifica)
        t = thread("c2", "Fermo", "review_ready", session_id="cse_QQQ", last_activity=MIN25)
        c, e, v = self.via([t], [pr(11, "R-888: fuori piano", sid="session_QQQ")], piano=PIANO)
        self.assertEqual([a["pr"] for a in v], [11])

    def test_thread_con_category_review_ready_non_e_attivo(self):
        t = thread("c1", "Finito", "working", session_id="cse_AAA", last_activity=MIN10, status_bucket="working",
                   status_category="review_ready")
        c, e, v = self.via([t], [pr(5, "R-120: x", sid="session_AAA")])
        self.assertEqual(len(v), 1)

    def test_via_escluso_per_limite_d_uso(self):
        t = thread("c1", "Fermo", "failed", session_id="cse_AAA", last_activity=MIN25,
                   rate_limit_info={"status": "rejected", "resetsAt": PASSATO})
        c, e, v = self.via([t], [pr(5, "R-120: x", sid="session_AAA")])
        self.assertEqual(v, [])
        self.assertEqual([a["tipo"] for a in e["azioni"]], ["riprendi"])

    def test_troncato_thread_finito_senza_pr_visibile_manca(self):
        t = thread("c1", "Nodo chiuso", "review_ready", session_id="cse_AAA", last_activity=MIN25)
        altro = thread("c2", "Lavora", "working", session_id="cse_BBB", last_activity=MIN10)
        cat = thread("c3", "Categoria", "working", session_id="cse_CCC", last_activity=MIN25, status_category="review_ready")
        visibile = thread("c4", "Con PR", "done", session_id="cse_DDD", last_activity=MIN25)
        prs = {"pull_requests": [pr(5, "R-120: x", ci="PENDING", sid="session_DDD", state="merged")], "truncated": True}
        c, e, v = self.via([t, altro, cat, visibile], prs, piano=PIANO, coda=["nodo-chiuso", "con-pr"])
        m = {a["thread"]["title"]: a for a in e["azioni"] if a["tipo"] == "manca"}
        self.assertEqual(set(m), {"Nodo chiuso", "Categoria"})
        for a in m.values():
            self.assertIn("PR non visibile: list_prs troncato, rilancia list_prs con limit più alto", " ".join(a["mancano"]))
        self.assertFalse(any(a["tipo"] == "risolvi" and a["thread"]["title"] == "Nodo chiuso" for a in e["azioni"]))
        self.assertTrue(any(a["tipo"] == "risolvi" and a["thread"]["title"] == "Con PR" for a in e["azioni"]))
        # non troncato: nessun manca per PR non visibile
        prs["truncated"] = False
        c, e, v = self.via([t, cat], prs, piano=PIANO, coda=["nodo-chiuso"])
        self.assertFalse(any("non visibile" in " ".join(a.get("mancano", [])) for a in e["azioni"]))

    def test_help_porta_le_regole_del_via(self):
        r = subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "sveglia_coordinatore.py"), "--help"],
                           capture_output=True, text=True)
        for frase in ("limit 100", "20 minuti", "SUCCESS", "blocked", "troncato", "merge", "riavvia", "uno alla volta"):
            self.assertIn(frase, r.stdout, frase)
        self.assertIn("via", sv.__doc__.split("Uso:")[0])

    def test_pr_troncata_da_avviso(self):
        c, e, v = self.via([thread("c1", "Altro", "working")],
                           {"pull_requests": [pr(9, "R-130: x")], "truncated": True})
        self.assertTrue(any("troncat" in a for a in e["avvisi"]))

    def test_dati_reali_alle_17_20(self):
        threads = {"next_cursor": "x", "total": 1, "sessions": [{
            "created_at": "2026-11-29T09:45:14Z", "last_activity_at": "2026-12-03T16:52:38Z",
            "session_id": "cse_01KdRg4JfjBsscNFcrNiUehY", "state": "working", "status": "active",
            "status_bucket": "working", "status_category": "review_ready", "thread_id": "cmsg_019syk",
            "title": "R-151 cifre"}]}
        prs = {"pull_requests": [pr(610, "R-151: cifre delle armate allineate alle card di Jfs",
                                    sid="session_01KdRg4JfjBsscNFcrNiUehY", additions=49, deletions=28)], "truncated": True}
        c, e, v = self.via(threads, prs, extra=["--ora", "2026-12-03T17:20:00Z"])
        self.assertEqual(c, 1)
        self.assertEqual(v[0]["thread_id"], "cmsg_019syk")
        self.assertEqual(v[0]["attesa_min"], 27)


FIX = ROOT / "scripts" / "tests" / "fixtures" / "sveglia-2026-12-03"
ARCO07 = "cmsg_019sykApdKEBBe8D8NJyiFEGPY5CVYjvyFjbJqxCZvFTXh"
MISURARE = "cmsg_019sykApdKEBBe8D8NJyiFEGBL6zH6jvBhBcJwVn6DWXuU"


class TestDatiVeri3Dicembre(Base):
    """I dati della sera del 3/12: l'arco 07 fermo da nove ore con le scelte di Jfs, la #623 verde in attesa del via.
    La sveglia di prima non trovava nessuno dei due: l'arco 07 scriveva messaggi (quindi «attivo») e la #623 non
    era nell'elenco troncato di list_prs."""

    def esito(self, ora):
        argv = ["--threads", str(FIX / "threads.json"), "--prs", str(FIX / "prs.json"), "--git", str(FIX / "git.json"),
                "--letture", str(FIX / "letture"), "--ora", ora, "--json"]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            codice = sv.main(argv)
        return codice, json.loads(out.getvalue())

    def test_alle_22_57_arco_07_si_riavvia_e_la_623_aspetta_il_via(self):
        codice, e = self.esito("2026-12-03T22:57:00Z")
        self.assertEqual(codice, 1)
        riavvia = [a for a in e["azioni"] if a["tipo"] == "riavvia"]
        self.assertEqual([(a["pr"], a["thread"]["id"]) for a in riavvia], [(601, ARCO07)])
        via = [a for a in e["azioni"] if a["tipo"] == "via"]
        self.assertEqual([(a["pr"], a["thread_id"], a["gesto"], a["etichetta"]) for a in via],
                         [(623, MISURARE, "merge", "via o rispondi")])
        self.assertEqual(via[0]["posizione"], 1)
        self.assertNotIn(601, [a["pr"] for a in via])  # niente via per la PR di un thread da riavviare
        # alle 22:50 l'arco 07 ha scritto al coordinatore: la risposta di Jfs gli è arrivata
        self.assertFalse([a for a in e["azioni"] if a["tipo"] in ("inoltra", "chiudi")])

    def test_alle_20_le_scelte_di_jfs_non_erano_arrivate(self):
        _, e = self.esito("2026-12-03T20:00:00Z")
        inoltra = [a for a in e["azioni"] if a["tipo"] == "inoltra"]
        self.assertEqual(len(inoltra), 1)
        self.assertEqual(inoltra[0]["thread"]["id"], ARCO07)
        self.assertEqual(len(inoltra[0]["scelte"]), 4)
        self.assertIn("CD 25", inoltra[0]["messaggio"])
        self.assertEqual(inoltra[0]["chiave"], f"inoltra:{ARCO07}")
        self.assertFalse([a for a in e["azioni"] if a["tipo"] == "riproponi"])  # tutte e quattro hanno risposta


def msg(mid, quando, corpo, tid="cmsg_T"):
    return {"id": mid, "thread_id": tid, "created_at": quando,
            "body": corpo if isinstance(corpo, str) else json.dumps(corpo)}


def domanda(mid, quando, testo="Quale?", etichette=("Uno", "Due")):
    return msg(mid, quando, {"kind": "activity", "tool": "ask_decision",
                             "decision": {"question": testo, "options": [{"label": x} for x in etichette]}})


def risposta(mid, quando, card, i=1, **chi):
    return msg(mid, quando, {"kind": "activity", "tool": "decide", "decision_id": card, "option_index": i,
                             **(chi or {"chosen_by": "user_X"})})


class TestCarte(Base):
    def carte(self, messaggi, ora=ORA):
        t = [thread("cmsg_T", "Un thread", "working", last_activity="2026-12-03T11:55:00Z")]
        lett = self.scrivi("l.json", {"thread_id": "cmsg_T", "messages": messaggi})
        return self.lancia(t, piano=None, ms=None, extra=["--letture", str(lett), "--ora", ora])

    def test_card_senza_risposta_vecchia_si_ripropone(self):
        _, e, _ = self.carte([domanda("cmsg_A", "2026-12-03T11:00:00Z"), domanda("cmsg_B", "2026-12-03T11:50:00Z")])
        rip = [a for a in e["azioni"] if a["tipo"] == "riproponi"]
        self.assertEqual([a["card"] for a in rip], ["cmsg_A"])  # la B ha 10 minuti
        self.assertEqual(rip[0]["chiave"], "riproponi:cmsg_A")

    def test_card_chiusa_dal_thread_conta_come_risposta_ma_non_si_inoltra(self):
        _, e, _ = self.carte([domanda("cmsg_A", "2026-12-03T11:00:00Z"),
                              risposta("cmsg_R", "2026-12-03T11:05:00Z", "cmsg_A", closed_by="agent")])
        self.assertFalse([a for a in e["azioni"] if a["tipo"] in ("riproponi", "inoltra")])

    def test_risposta_recente_ha_ancora_tempo(self):
        _, e, _ = self.carte([domanda("cmsg_A", "2026-12-03T11:00:00Z"), risposta("cmsg_R", "2026-12-03T11:50:00Z", "cmsg_A")])
        self.assertFalse([a for a in e["azioni"] if a["tipo"] == "inoltra"])

    def test_dopo_la_risposta_il_thread_ha_scritto(self):
        _, e, _ = self.carte([domanda("cmsg_A", "2026-12-03T10:00:00Z"), risposta("cmsg_R", "2026-12-03T10:05:00Z", "cmsg_A"),
                              msg("cmsg_S", "2026-12-03T10:10:00Z", "Applico la scelta.")])
        self.assertFalse([a for a in e["azioni"] if a["tipo"] == "inoltra"])

    def test_un_messaggio_ricevuto_non_vale_come_ripartenza(self):
        _, e, _ = self.carte([domanda("cmsg_A", "2026-12-03T10:00:00Z"), risposta("cmsg_R", "2026-12-03T10:05:00Z", "cmsg_A", i=1),
                              msg("cmsg_C", "2026-12-03T11:00:00Z",
                                  {"kind": "activity", "tool": "send_message", "direction": "received", "content": "?"})])
        inoltra = [a for a in e["azioni"] if a["tipo"] == "inoltra"]
        self.assertEqual(len(inoltra), 1)
        self.assertEqual(inoltra[0]["scelte"][0]["scelta"], "Due")

    def test_i_messaggi_dopo_ora_non_esistono(self):
        _, e, _ = self.carte([domanda("cmsg_A", "2026-12-03T10:00:00Z"), risposta("cmsg_R", "2026-12-03T10:05:00Z", "cmsg_A"),
                              msg("cmsg_S", "2026-12-03T13:00:00Z", "Dopo.")])
        self.assertEqual(len([a for a in e["azioni"] if a["tipo"] == "inoltra"]), 1)


def ramo(pr, ultimo, avanti=3, ci="PENDING", **extra):
    return {"pr": pr, "head_ref": f"claude/r{pr}", "draft": True, "ci": ci, "ultimo_commit": ultimo,
            "avanti_di": avanti, "indietro_di": 0, **extra}


class TestRami(Base):
    def rami(self, threads, prs, rami):
        return self.lancia(threads, piano=None, ms=None,
                           extra=["--prs", str(self.scrivi("p.json", prs)), "--git", str(self.scrivi("g.json", {"rami": rami}))])

    def test_ramo_gia_su_main_si_chiude_mai_merge(self):
        t = [thread("cmsg_T", "T", "working", session_id="cse_X", last_activity="2026-12-03T11:00:00Z")]
        p = [{"number": 9, "state": "draft", "title": "R-104: x", "session_id": "session_X", "ci_rollup_state": "SUCCESS"}]
        _, e, _ = self.rami(t, p, [ramo(9, "2026-12-03T11:00:00Z", avanti=0, ci="SUCCESS")])
        self.assertEqual([(a["tipo"], a.get("pr")) for a in e["azioni"]], [("chiudi", 9)])
        self.assertIn("mai un merge", e["azioni"][0]["motivo"])

    def test_commit_recente_non_riavvia_e_resta_il_caso_ci_non_verde(self):
        t = [thread("cmsg_T", "T", "working", session_id="cse_X", last_activity="2026-12-03T11:00:00Z")]
        p = [{"number": 9, "state": "draft", "title": "R-104: x", "session_id": "session_X", "ci_rollup_state": "FAILURE"}]
        _, e, _ = self.rami(t, p, [ramo(9, "2026-12-03T11:30:00Z")])
        self.assertEqual([(a["tipo"], a.get("gesto")) for a in e["azioni"]], [("via", "riavvia")])

    def test_thread_che_aspetta_una_risposta_non_si_riavvia_per_i_commit(self):
        t = [thread("cmsg_T", "T", "working", session_id="cse_X", status_category="need_input",
                    last_activity="2026-12-03T11:55:00Z")]
        p = [{"number": 9, "state": "draft", "title": "R-104: x", "session_id": "session_X", "ci_rollup_state": "PENDING"}]
        _, e, _ = self.rami(t, p, [ramo(9, "2026-12-03T08:00:00Z")])
        self.assertFalse([a for a in e["azioni"] if a["tipo"] == "riavvia"])

    def test_pr_solo_in_git_prende_la_sessione_da_una_pr_chiusa_dello_stesso_ramo(self):
        t = [thread("cmsg_T", "T", "blocked", session_id="cse_X", last_activity="2026-12-03T11:59:00Z")]
        p = [{"number": 8, "state": "merged", "title": "R-104: a", "session_id": "session_X", "head_ref": "claude/r9"}]
        _, e, _ = self.rami(t, p, [ramo(9, "2026-12-03T11:00:00Z", ci="SUCCESS", title="R-104: b")])
        via = [a for a in e["azioni"] if a["tipo"] == "via"]
        self.assertEqual([(a["pr"], a["etichetta"]) for a in via], [(9, "via o rispondi")])

    def test_thread_bloccato_da_poco_resta_manca(self):
        t = [thread("cmsg_T", "T", "blocked", session_id="cse_X", last_activity="2026-12-03T11:59:00Z")]
        p = [{"number": 9, "state": "draft", "title": "R-104: x", "session_id": "session_X", "ci_rollup_state": "SUCCESS"}]
        _, e, _ = self.rami(t, p, [ramo(9, "2026-12-03T11:50:00Z", ci="SUCCESS")])
        self.assertEqual([a["tipo"] for a in e["azioni"]], ["manca"])


class TestBozzePerScelta(Base):
    """ADR-0166, terzo aggiornamento: PR in bozza per scelta del DM e CI letta dal ramo."""

    def giro(self, threads, prs, rami=None, cfg=None):
        extra = ["--prs", str(self.scrivi("p.json", prs))]
        if rami is not None:
            extra += ["--git", str(self.scrivi("g.json", {"rami": rami}))]
        if cfg is not None:
            extra += ["--config", str(self.scrivi("cfg.json", cfg))]
        codice, esito, err = self.lancia(threads, piano=None, ms=None, extra=extra)
        self.assertNotIsInstance(esito, str, err)
        return esito

    def fermo(self, stato="review_ready"):
        return [thread("c1", "Fermo", stato, session_id="cse_AAA", last_activity=MIN25)]

    def test_default_contiene_le_tre_bozze_di_jfs(self):
        self.assertEqual(sv.DEFAULT["bozze_per_scelta"], [424, 559, 601])

    def test_bozza_per_scelta_non_riceve_il_via_e_finisce_nei_saltati(self):
        e = self.giro(self.fermo(), [pr(601, "R-147: arco 07", sid="session_AAA")])
        self.assertEqual([a for a in e["azioni"] if a["tipo"] == "via"], [])
        self.assertTrue(any("bozze_per_scelta" in s["motivo"] for s in e["saltati"]))

    def test_bozza_per_scelta_senza_thread_non_va_in_merge(self):
        e = self.giro([thread("c9", "Altro", "working")], [pr(424, "R-051: serata", sid="session_ZZZ")])
        self.assertEqual([a for a in e["azioni"] if a["tipo"] == "via"], [])

    def test_bozza_per_scelta_ferma_si_riavvia_lo_stesso(self):
        # il riavvia dei rami (working senza commit da 90 minuti) resta; il `via` con gesto riavvia no
        t = [thread("cmsg_T", "T", "working", session_id="cse_X", last_activity="2026-12-03T11:00:00Z")]
        p = [{"number": 601, "state": "draft", "title": "R-147: x", "session_id": "session_X", "ci_rollup_state": "PENDING"}]
        e = self.giro(t, p, rami=[ramo(601, "2026-12-03T08:00:00Z")])
        self.assertEqual([(a["tipo"], a.get("pr")) for a in e["azioni"]], [("riavvia", 601)])

    def test_bozza_per_scelta_gia_su_main_si_chiude_lo_stesso(self):
        t = [thread("cmsg_T", "T", "working", session_id="cse_X", last_activity="2026-12-03T11:00:00Z")]
        p = [{"number": 559, "state": "draft", "title": "R-104: x", "session_id": "session_X", "ci_rollup_state": "SUCCESS"}]
        e = self.giro(t, p, rami=[ramo(559, "2026-12-03T11:00:00Z", avanti=0, ci="SUCCESS")])
        self.assertEqual([(a["tipo"], a.get("pr")) for a in e["azioni"]], [("chiudi", 559)])

    def test_uscita_dalla_bozza_riporta_il_via(self):
        e = self.giro(self.fermo(), [pr(601, "R-147: arco 07", stato="open", sid="session_AAA")])
        via = [a for a in e["azioni"] if a["tipo"] == "via"]
        self.assertEqual([(a["pr"], a["gesto"]) for a in via], [(601, "merge")])

    def test_elenco_vuoto_in_config_riporta_il_via(self):
        e = self.giro(self.fermo(), [pr(601, "R-147: arco 07", sid="session_AAA")], cfg={"bozze_per_scelta": []})
        self.assertEqual([a["pr"] for a in e["azioni"] if a["tipo"] == "via"], [601])

    def test_ci_del_ramo_vince_su_list_prs(self):
        p = [pr(5, "R-120: x", ci="SUCCESS", sid="session_AAA")]
        e = self.giro(self.fermo(), p, rami=[ramo(5, "2026-12-03T08:00:00Z", ci="FAILURE")])
        via = [a for a in e["azioni"] if a["tipo"] == "via"]
        self.assertFalse([a for a in via if a.get("gesto") == "merge"])
        prove = [x for a in e["azioni"] for x in a.get("prove", [])]
        self.assertIn("git: CI FAILURE (list_prs diceva SUCCESS): vale quella del ramo", prove)

    def test_ci_del_ramo_verde_promuove_list_prs_vecchia(self):
        p = [pr(5, "R-120: x", ci="PENDING", sid="session_AAA")]
        e = self.giro(self.fermo(), p, rami=[ramo(5, "2026-12-03T08:00:00Z", ci="SUCCESS")])
        via = [a for a in e["azioni"] if a["tipo"] == "via"]
        self.assertEqual([(a["pr"], a["ci"], a["gesto"]) for a in via], [(5, "SUCCESS", "merge")])

    def test_ramo_senza_ci_lascia_quella_di_list_prs(self):
        p = [pr(5, "R-120: x", ci="SUCCESS", sid="session_AAA")]
        e = self.giro(self.fermo(), p, rami=[ramo(5, "2026-12-03T08:00:00Z", ci="")])
        via = [a for a in e["azioni"] if a["tipo"] == "via"]
        self.assertEqual([(a["pr"], a["ci"]) for a in via], [(5, "SUCCESS")])


class TestGiri(Base):
    def giro(self, giri, ora=ORA, threads=None, *altro):
        t = threads or [thread("cmsg_T", "Finito", "done", last_activity="2026-12-03T11:00:00Z")]
        return self.lancia(t, piano=None, ms=None, coda=["finito"],
                           extra=["--giri", str(giri), "--scrivi-giro", "--ora", ora, *altro])

    def righe(self, giri):
        return [json.loads(r) for r in giri.read_text().splitlines()]

    def test_primo_giro_scrive_la_riga_senza_titoli(self):
        giri = self.d / "giri.jsonl"
        codice, e, _ = self.giro(giri)
        self.assertEqual(codice, 1)
        self.assertIn("primo giro", " ".join(e["avvisi"]))
        r = self.righe(giri)
        self.assertEqual(r, [{"tipo": "giro", "ora": "2026-12-03T12:00:00Z", "trovate": ["risolvi:cmsg_T"], "pendenti": []}])
        self.assertNotIn("Finito", giri.read_text())

    def test_azione_non_segnata_eseguita_torna_al_giro_dopo(self):
        giri = self.d / "giri.jsonl"
        self.giro(giri)
        _, e, _ = self.giro(giri, "2026-12-03T12:20:00Z")
        ne = [a for a in e["azioni"] if a["tipo"] == "non_eseguita"]
        self.assertEqual([a["chiave"] for a in ne], ["risolvi:cmsg_T"])
        self.assertEqual(self.righe(giri)[-1]["pendenti"], ["risolvi:cmsg_T"])
        self.assertEqual(sv.main(["--check-giri", str(giri), "--ora", "2026-12-03T12:25:00Z"]), 1)

    def test_azione_segnata_eseguita_non_torna(self):
        giri = self.d / "giri.jsonl"
        self.giro(giri)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(sv.main(["--giri", str(giri), "--eseguite", "risolvi:cmsg_T=stato:cmsg_T", "--ora", "2026-12-03T12:01:00Z"]), 0)
            self.assertEqual(sv.main(["--check-giri", str(giri), "--ora", "2026-12-03T12:30:00Z"]), 0)
        _, e, _ = self.giro(giri, "2026-12-03T12:20:00Z")
        self.assertFalse([a for a in e["azioni"] if a["tipo"] == "non_eseguita"])

    def test_eseguite_rifiuta_una_chiave_che_il_giro_non_ha(self):
        giri = self.d / "giri.jsonl"
        self.giro(giri)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(sv.main(["--giri", str(giri), "--eseguite", "via:#1"]), 2)

    def test_una_pendente_si_segna_eseguita_e_il_check_torna_0(self):
        giri = self.d / "giri.jsonl"
        self.giro(giri)
        self.giro(giri, "2026-12-03T12:20:00Z")
        self.assertEqual(self.righe(giri)[-1]["pendenti"], ["risolvi:cmsg_T"])
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(sv.main(["--giri", str(giri), "--eseguite", "risolvi:cmsg_T=stato:cmsg_T", "--ora", "2026-12-03T12:21:00Z"]), 0)
            self.assertEqual(sv.main(["--check-giri", str(giri), "--ora", "2026-12-03T12:25:00Z"]), 0)

    def test_eseguite_fuori_da_trovate_e_pendenti_resta_rifiutata(self):
        giri = self.d / "giri.jsonl"
        self.giro(giri)
        self.giro(giri, "2026-12-03T12:20:00Z")
        with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(sv.main(["--giri", str(giri), "--eseguite", "risolvi:cmsg_T=stato:cmsg_T,via:#1=pr:1"]), 2)
        self.assertEqual(self.righe(giri)[-1]["tipo"], "giro")

    def test_oltre_40_minuti_fra_due_giri_e_allarme(self):
        giri = self.d / "giri.jsonl"
        self.giro(giri)
        _, e, _ = self.giro(giri, "2026-12-03T12:41:00Z")
        self.assertEqual(e["azioni"][0]["tipo"], "allarme")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(sv.main(["--check-giri", str(giri), "--ora", "2026-12-03T13:30:00Z"]), 1)

    def test_check_giri_registro_vuoto_esce_1(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(sv.main(["--check-giri", str(self.d / "nessuno.jsonl")]), 1)

    def test_accetta_giri_rifiuta_testo_e_campi_estranei(self):
        giri = self.d / "ricevuti.jsonl"
        buona = json.dumps({"tipo": "giro", "ora": ORA, "trovate": ["via:#623"], "pendenti": []})
        cattive = [json.dumps({"tipo": "giro", "ora": ORA, "trovate": ["via di Mario Rossi"], "pendenti": []}),
                   json.dumps({"tipo": "giro", "ora": ORA, "trovate": [], "pendenti": [], "email": "x@y"}),
                   "non json"]
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            for c in cattive:
                self.assertEqual(sv.main(["--giri", str(giri), "--accetta-giri", buona + "\n" + c]), 2)
            self.assertFalse(giri.exists())
            self.assertEqual(sv.main(["--giri", str(giri), "--accetta-giri", buona]), 0)
            self.assertEqual(sv.main(["--check-giri", str(giri), "--ora", "2026-12-03T12:10:00Z"]), 0)


if __name__ == "__main__":
    unittest.main()


class TestStatoCompito(Base):
    """R-160: un thread working senza Stato del compito recente, o che ha eluso il hook, riceve `stato`."""

    def lancia_stato(self, threads, voci):
        reg = self.scrivi("stato.jsonl", "".join(json.dumps(v) + "\n" for v in voci))
        _, esito, _ = self.lancia(threads, extra=["--stato-compito", str(reg), "--non-urgenti", "a,b"])
        return [x for x in esito["azioni"] if x["tipo"] == "stato"], esito

    def test_senza_stato_si_segnala(self):
        az, _ = self.lancia_stato([thread("a", "A", "working", session_id="s1")], [])
        self.assertEqual(len(az), 1)
        self.assertIn("nessuno Stato", az[0]["motivo"])
        self.assertEqual(az[0]["chiave"], "stato:a")

    def test_stato_recente_non_si_segnala(self):
        az, _ = self.lancia_stato([thread("a", "A", "working", session_id="s1")],
                                  [{"ora": "2026-12-03T11:30:00Z", "sessione": "s1", "evento": "stato"}])
        self.assertEqual(az, [])

    def test_stato_vecchio_si_segnala(self):
        az, _ = self.lancia_stato([thread("a", "A", "working", session_id="s1")],
                                  [{"ora": "2026-12-03T08:00:00Z", "sessione": "s1", "evento": "stato"}])
        self.assertEqual(len(az), 1)
        self.assertIn("più vecchio", az[0]["motivo"])

    def test_eluso_dopo_lo_stato_si_segnala(self):
        az, _ = self.lancia_stato([thread("a", "A", "working", session_id="s1")],
                                  [{"ora": "2026-12-03T11:30:00Z", "sessione": "s1", "evento": "stato"},
                                   {"ora": "2026-12-03T11:40:00Z", "sessione": "s1", "evento": "eluso"}])
        self.assertEqual(az[0]["elusi"], 1)

    def test_lo_stato_di_un_altra_sessione_non_conta(self):
        az, _ = self.lancia_stato([thread("a", "A", "working", session_id="s1")],
                                  [{"ora": "2026-12-03T11:30:00Z", "sessione": "s2", "evento": "stato"}])
        self.assertEqual(len(az), 1)

    def test_stato_con_sessione_remota_si_abbina(self):
        # il registro scrive l'uuid locale in «sessione» e il cse_ in «sessione_remota»
        az, _ = self.lancia_stato([thread("a", "A", "working", session_id="cse_X1")],
                                  [{"ora": "2026-12-03T11:30:00Z", "sessione": "1b62d190-uuid", "evento": "stato",
                                    "sessione_remota": "cse_X1"}])
        self.assertEqual(az, [])

    def test_sessione_remota_si_abbina_sul_suffisso(self):
        az, _ = self.lancia_stato([thread("a", "A", "working", session_id="session_X1")],
                                  [{"ora": "2026-12-03T11:30:00Z", "sessione": "u", "evento": "stato",
                                    "sessione_remota": "cse_X1"}])
        self.assertEqual(az, [])

    def test_sessione_remota_di_un_altro_thread_non_conta(self):
        az, _ = self.lancia_stato([thread("a", "A", "working", session_id="cse_X1")],
                                  [{"ora": "2026-12-03T11:30:00Z", "sessione": "u", "evento": "stato",
                                    "sessione_remota": "cse_X2"}])
        self.assertEqual(len(az), 1)

    def test_eluso_con_sessione_remota_si_abbina(self):
        az, _ = self.lancia_stato([thread("a", "A", "working", session_id="cse_X1")],
                                  [{"ora": "2026-12-03T11:30:00Z", "sessione": "u", "evento": "stato",
                                    "sessione_remota": "cse_X1"},
                                   {"ora": "2026-12-03T11:40:00Z", "sessione": "u", "evento": "eluso",
                                    "sessione_remota": "cse_X1"}])
        self.assertEqual(az[0]["elusi"], 1)

    def test_senza_session_id_va_in_saltati(self):
        az, esito = self.lancia_stato([thread("a", "A", "working")], [])
        self.assertEqual(az, [])
        self.assertTrue(any("session_id" in s["motivo"] for s in esito["saltati"]))

    def test_thread_non_working_si_lascia(self):
        az, _ = self.lancia_stato([thread("b", "B", "blocked", session_id="s1")], [])
        self.assertEqual(az, [])

    def test_riga_illeggibile_e_un_avviso(self):
        reg = self.scrivi("stato.jsonl", "non json\n")
        _, esito, _ = self.lancia([thread("a", "A", "working", session_id="s1")],
                                  extra=["--stato-compito", str(reg)])
        self.assertTrue(any("stato-compito" in x for x in esito["avvisi"]))


class TestEluso(Base):
    """R-160: un «eluso» del hook dello Stato è un allarme che entra fra le azioni trovate del giro."""

    def lancia_eluso(self, threads, voci):
        reg = self.scrivi("stato.jsonl", "".join(json.dumps(v) + "\n" for v in voci))
        _, esito, _ = self.lancia(threads, extra=["--stato-compito", str(reg), "--non-urgenti", "a,b"])
        return [x for x in esito["azioni"] if x["tipo"] == "eluso"], esito

    def test_eluso_recente_e_un_azione_con_chiave(self):
        az, _ = self.lancia_eluso([thread("a", "A", "working", session_id="s1")],
                                  [{"ora": "2026-12-03T11:30:00Z", "sessione": "s1", "evento": "stato"},
                                   {"ora": "2026-12-03T11:40:00Z", "sessione": "s1", "evento": "eluso",
                                    "id": "20261203T114000-s1"}])
        self.assertEqual(len(az), 1)
        self.assertEqual(az[0]["chiave"], "eluso:a")
        self.assertEqual(az[0]["ids"], ["20261203T114000-s1"])
        self.assertNotIn("eluso", sv.NON_GESTI)

    def test_eluso_resta_allarme_anche_dopo_uno_stato(self):
        az, _ = self.lancia_eluso([thread("a", "A", "working", session_id="s1")],
                                  [{"ora": "2026-12-03T11:00:00Z", "sessione": "s1", "evento": "eluso"},
                                   {"ora": "2026-12-03T11:30:00Z", "sessione": "s1", "evento": "stato"}])
        self.assertEqual(len(az), 1)

    def test_eluso_vale_anche_per_un_thread_bloccato(self):
        az, _ = self.lancia_eluso([thread("b", "B", "blocked", session_id="s1")],
                                  [{"ora": "2026-12-03T11:40:00Z", "sessione": "s1", "evento": "eluso"}])
        self.assertEqual(len(az), 1)

    def test_eluso_vecchio_non_e_piu_allarme(self):
        az, _ = self.lancia_eluso([thread("a", "A", "working", session_id="s1")],
                                  [{"ora": "2026-12-01T08:00:00Z", "sessione": "s1", "evento": "eluso"}])
        self.assertEqual(az, [])


# ---------------------------------------------------------------- i thread fermi di qualunque età (R-140, R-070)

PIANO_FERMI = PIANO + """- [ ] **R-110** Con dipendenze chiuse
  - Dip: R-101, R-107
- [ ] **R-111** Dal messaggio
"""


def msg_f(tid, quando, corpo, mid="m1", autore="agent"):
    return {"id": mid, "thread_id": tid, "created_at": quando, "author": autore,
            "body": corpo if isinstance(corpo, str) else json.dumps(corpo)}


class TestThreadFermi(Base):
    """I casi del censimento del 5/12 (CENSIMENTO-THREAD-FERMI.md): nessun thread resta ad aspettare in eterno."""

    def lancia_fermi(self, threads, letture=None, extra=(), piano=PIANO_FERMI, coda=None):
        ex = list(extra)
        if letture:
            cart = self.d / "letture"
            cart.mkdir(exist_ok=True)
            for i, (tid, messaggi) in enumerate(letture.items()):
                (cart / f"{i}.json").write_text(json.dumps({"thread_id": tid, "messages": messaggi}), encoding="utf-8")
            ex += ["--letture", str(cart)]
        return self.lancia(threads, piano=piano, coda=coda, extra=ex)

    def tipi(self, e, tid):
        return [a["tipo"] for a in e["azioni"] if (a.get("thread") or {}).get("id") == tid]

    def test_lavoro_dichiarato_prosegue_e_non_si_risolve(self):
        # «Dare una tattica al re»: review_ready con voce di coda, ma dichiara lavoro che resta
        t = thread("re", "Dare una tattica al re", "review_ready", last_activity="2026-12-03T09:00:00Z")
        lett = {"re": [msg_f("re", "2026-12-03T09:00:00Z", "Fatto il §12.\n\nStato: pronto a proseguire con "
                                                        "scheda statblocco, §13-§15 e box.")]}
        _, e, _ = self.lancia_fermi([t], lett, coda=["dare-una-tattica-al-re"])
        self.assertEqual(self.tipi(e, "re"), ["prosegui"])
        self.assertIn("Stato: pronto a proseguire", e["azioni"][0]["prove"][0])
        self.assertTrue(e["azioni"][0]["messaggio"])

    def test_resta_vuoto_si_risolve(self):
        t = thread("ok", "Finito", "done", last_activity="2026-12-03T09:00:00Z")
        lett = {"ok": [msg_f("ok", "2026-12-03T09:00:00Z", "Stato:\n- Fatto: tutto\n- Resta: niente")]}
        _, e, _ = self.lancia_fermi([t], lett, coda=["finito"])
        self.assertEqual(self.tipi(e, "ok"), ["risolvi"])

    def test_resta_dal_registro_stato_compito(self):
        t = thread("rg", "Finito", "done", session_id="session_RG", last_activity="2026-12-03T09:00:00Z")
        reg = self.scrivi("stato.jsonl", json.dumps({"ora": "2026-12-03T09:00:00Z", "sessione": "session_RG",
                                                     "evento": "stato", "resta": ["box", "§13"]}) + "\n")
        _, e, _ = self.lancia_fermi([t], extra=["--stato-compito", str(reg)], coda=["finito"])
        self.assertEqual(self.tipi(e, "rg"), ["prosegui"])

    def test_resta_dal_registro_con_sessione_remota(self):
        t = thread("rg", "Finito", "done", session_id="cse_RG", last_activity="2026-12-03T09:00:00Z")
        reg = self.scrivi("stato.jsonl", json.dumps({"ora": "2026-12-03T09:00:00Z", "sessione": "uuid-locale",
                                                     "sessione_remota": "cse_RG", "evento": "stato",
                                                     "resta": ["box"]}) + "\n")
        _, e, _ = self.lancia_fermi([t], extra=["--stato-compito", str(reg)], coda=["finito"])
        self.assertEqual(self.tipi(e, "rg"), ["prosegui"])

    def test_letture_date_ma_non_di_questo_thread_non_risolve(self):
        # con --letture, un thread risolvibile senza la sua lettura non si chiude: il lavoro dichiarato non si vede
        t = thread("re", "Dare una tattica al re", "review_ready", last_activity="2026-12-03T09:00:00Z")
        altro = thread("x", "Altro", "done", last_activity="2026-12-03T09:00:00Z")
        lett = {"x": [msg_f("x", "2026-12-03T09:00:00Z", "Resta: niente")]}
        _, e, _ = self.lancia_fermi([t, altro], lett, coda=["dare-una-tattica-al-re", "altro"])
        self.assertEqual(self.tipi(e, "re"), ["manca"])
        self.assertEqual(self.tipi(e, "x"), ["risolvi"])

    def test_impegno_detto_senza_riga_stato_prosegue(self):
        # il thread dei prompt aspetta Kaggle: «Continuo a controllare … ti scrivo la tabella»
        t = thread("kg", "Riscrivere i prompt", "review_ready", last_activity="2026-12-03T09:00:00Z")
        lett = {"kg": [msg_f("kg", "2026-12-03T09:00:00Z", "F3K4 è in coda su Kaggle. Continuo a controllare "
                                                        "ogni 30-45 minuti e ti scrivo la tabella a fine corsa.")]}
        _, e, _ = self.lancia_fermi([t], lett, coda=["riscrivere-i-prompt"])
        self.assertEqual(self.tipi(e, "kg"), ["prosegui"])

    def test_stato_senza_lavoro_e_un_impegno_non_prosegue(self):
        # con una riga Stato che non dice di proseguire, l'impegno nel testo non conta
        t = thread("ok", "Finito", "done", last_activity="2026-12-03T09:00:00Z")
        lett = {"ok": [msg_f("ok", "2026-12-03T09:00:00Z", "Ti scrivo per dire che è unita.\nStato: chiuso")]}
        _, e, _ = self.lancia_fermi([t], lett, coda=["finito"])
        self.assertEqual(self.tipi(e, "ok"), ["risolvi"])

    def test_aspetta_una_pr_non_unita_non_si_risolve(self):
        t = thread("ms", "Chiudere le regole", "review_ready", last_activity="2026-12-03T09:00:00Z")
        lett = {"ms": [msg_f("ms", "2026-12-03T09:00:00Z", "Ricevuto: la #670 aspetta la #673 e il tuo avviso.")]}
        _, e, _ = self.lancia_fermi([t], lett, coda=["chiudere-le-regole"])
        self.assertEqual(self.tipi(e, "ms"), [])
        self.assertTrue(any("#673" in s["motivo"] for s in e["saltati"]))

    def test_lavoro_dichiarato_recente_ha_ancora_tempo(self):
        t = thread("re", "Dare una tattica al re", "review_ready", last_activity="2026-12-03T11:55:00Z")
        lett = {"re": [msg_f("re", "2026-12-03T11:55:00Z", "Resta: i box")]}
        _, e, _ = self.lancia_fermi([t], lett, coda=["dare-una-tattica-al-re"])
        self.assertEqual(self.tipi(e, "re"), [])
        self.assertTrue(any("ha ancora tempo" in s["motivo"] for s in e["saltati"]))

    def test_card_aperta_non_si_chiude(self):
        t = thread("cd", "Finito", "done", last_activity="2026-12-03T09:00:00Z")
        lett = {"cd": [msg_f("cd", "2026-12-03T09:00:00Z", {"tool": "ask_decision", "decision": {"question": "A o B?"}},
                           mid="card1")]}
        _, e, _ = self.lancia_fermi([t], lett, coda=["finito"])
        self.assertNotIn("risolvi", self.tipi(e, "cd"))
        self.assertIn("riproponi", self.tipi(e, "cd"))

    def test_pr_attesa_unita_sblocca(self):
        # il vecchio thread delle catene: aspettava una PR che poi è entrata (citata dalla memoria storica)
        t = thread("ct", "Comporre le catene", "done", last_activity="2026-12-02T08:00:00Z")
        lett = {"ct": [msg_f("ct", "2026-12-02T08:00:00Z", "Chiudo appena entra la #300: aspetto il merge della #300.")]}
        _, e, _ = self.lancia_fermi([t], lett)
        self.assertEqual(self.tipi(e, "ct"), ["sbloccato"])
        self.assertIn("#300", e["azioni"][0]["prove"][0])

    def test_pr_attesa_non_unita_aspetta_e_dopo_24_ore_e_fermo_da(self):
        t = thread("ct", "Comporre le catene", "done", last_activity="2026-12-02T08:00:00Z")
        lett = {"ct": [msg_f("ct", "2026-12-02T08:00:00Z", "Aspetto il merge della #999.")]}
        _, e, _ = self.lancia_fermi([t], lett)
        self.assertEqual(self.tipi(e, "ct"), ["fermo_da"])
        self.assertTrue(any("#999" in s["motivo"] for s in e["saltati"]))

    def test_blocked_con_dipendenze_chiuse_sblocca(self):
        p = PIANO_FERMI.replace("  - Dip: R-101, R-107", "  - Thread: Aspetta le dipendenze · Dip: R-101, R-107")
        t = thread("bl", "Aspetta le dipendenze", "blocked", last_activity="2026-12-03T08:00:00Z")
        _, e, _ = self.lancia_fermi([t], piano=p)
        self.assertEqual(self.tipi(e, "bl"), ["sbloccato"])

    def test_fallito_da_ore_senza_limite_si_riprende(self):
        # «Preparare la sessione del 30 novembre», «Completare le regole»: failed/stopped da giorni senza limite
        t1 = thread("f1", "Preparare la sessione", "failed", last_error="boom", last_activity="2026-12-01T10:00:00Z")
        t2 = thread("f2", "Completare le regole", "stopped", last_activity="2026-12-03T09:00:00Z")
        _, e, _ = self.lancia_fermi([t1, t2])
        for tid in ("f1", "f2"):
            a = next(a for a in e["azioni"] if a["thread"]["id"] == tid)
            self.assertEqual((a["tipo"], a["perche"], a["r070"]), ("riprendi", "senza_limite", True))
            self.assertEqual(a["chiave"], f"riprendi:{tid}")

    def test_blocked_da_piu_di_un_giorno_e_fermo_da(self):
        t = thread("bx", "Serve Jfs", "blocked", last_activity="2026-12-02T06:00:00Z")
        codice, e, _ = self.lancia_fermi([t])
        self.assertEqual(codice, 1)
        a = next(a for a in e["azioni"] if a["tipo"] == "fermo_da")
        self.assertEqual((a["thread"]["id"], a["eta_ore"], a["aspetta"]), ("bx", 30.0, "una persona"))
        self.assertEqual(e["fermi"][0]["id"], "bx")

    def test_fermo_con_un_gesto_non_e_fermo_da(self):
        t = thread("f1", "Preparare la sessione", "failed", last_activity="2026-12-01T10:00:00Z")
        _, e, _ = self.lancia_fermi([t])
        self.assertNotIn("fermo_da", self.tipi(e, "f1"))
        self.assertEqual(e["fermi"][0]["azioni"], ["riprendi"])

    def test_scrivi_giro_registra_i_gesti_nuovi(self):
        giri = self.d / "giri.jsonl"
        t = thread("bx", "Serve Jfs", "blocked", last_activity="2026-12-02T06:00:00Z")
        self.lancia_fermi([t], extra=["--giri", str(giri), "--scrivi-giro"])
        riga = json.loads(giri.read_text().splitlines()[-1])
        self.assertIn("fermo_da:bx", riga["trovate"])

    def test_piu_file_di_thread_si_uniscono(self):
        vecchio = self.scrivi("t-vecchio.json", [thread("f1", "Preparare la sessione", "stopped",
                                                         last_activity="2026-12-01T10:00:00Z"),
                                                  thread("w1", "Lavora", "stopped", last_activity="2026-12-03T08:00:00Z")])
        nuovo = self.scrivi("t-nuovo.json", [thread("w1", "Lavora", "working", last_activity="2026-12-03T11:59:00Z")])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            sv.main(["--threads", str(vecchio), str(nuovo), "--ora", ORA, "--json"])
        e = json.loads(out.getvalue())
        self.assertEqual({f["id"] for f in e["fermi"]}, {"f1"})  # w1 è working nell'istantanea più recente
        self.assertIn("riprendi:f1", [a["chiave"] for a in e["azioni"]])

    def test_nodo_dalla_riga_nodo_dei_messaggi(self):
        t = thread("nm", "Senza campo Thread", "blocked", last_activity="2026-12-01T10:00:00Z")
        lett = {"nm": [msg_f("nm", "2026-12-01T10:00:00Z", "Parto.\nNodo: R-111\nCatena: x")]}
        _, e, _ = self.lancia_fermi([t], lett)
        f = e["fermi"][0]
        self.assertEqual((f["nodi"], f["fonte_nodo"]), (["R-111"], "riga «Nodo:» nei messaggi del thread"))

    def test_nodo_dal_titolo_della_pr(self):
        t = thread("np", "Senza campo Thread", "blocked", session_id="session_NP", last_activity="2026-12-01T10:00:00Z")
        prs = [{"number": 9, "title": "R-111: qualcosa", "state": "MERGED", "session_id": "cse_NP"}]
        _, e, _ = self.lancia_fermi([t], extra=["--prs", str(self.scrivi("p.json", prs))])
        self.assertEqual((e["fermi"][0]["nodi"], e["fermi"][0]["fonte_nodo"]), (["R-111"], "titolo della PR #9"))

    # i rilievi di Sourcery sulla #678

    def test_in_lavorazione_non_vuoto_prosegue(self):
        t = thread("il", "Finito", "done", last_activity="2026-12-03T09:00:00Z")
        lett = {"il": [msg_f("il", "2026-12-03T09:00:00Z", "Stato:\n- Fatto: a\n- In lavorazione: la CI")]}
        _, e, _ = self.lancia_fermi([t], lett, coda=["finito"])
        self.assertEqual(self.tipi(e, "il"), ["prosegui"])

    def test_resta_vuoto_recente_batte_il_registro(self):
        t = thread("rv", "Finito", "done", session_id="session_RV", last_activity="2026-12-03T09:00:00Z")
        reg = self.scrivi("stato.jsonl", json.dumps({"ora": "2026-12-03T08:00:00Z", "sessione": "session_RV",
                                                     "evento": "stato", "resta": ["box"]}) + "\n")
        lett = {"rv": [msg_f("rv", "2026-12-03T09:00:00Z", "Stato:\n- Resta: niente")]}
        _, e, _ = self.lancia_fermi([t], lett, extra=["--stato-compito", str(reg)], coda=["finito"])
        self.assertEqual(self.tipi(e, "rv"), ["risolvi"])

    def test_risolvi_senza_letture_lo_dice(self):
        t = thread("ok", "Finito", "done", last_activity="2026-12-03T09:00:00Z")
        _, e, _ = self.lancia_fermi([t], coda=["finito"])
        a = next(a for a in e["azioni"] if a["tipo"] == "risolvi")
        self.assertTrue(any("senza --letture" in p for p in a["prove"]))

    def test_attesa_in_un_messaggio_precedente_non_si_risolve(self):
        t = thread("ms", "Chiudere le regole", "review_ready", last_activity="2026-12-03T09:00:00Z")
        lett = {"ms": [msg_f("ms", "2026-12-03T08:00:00Z", "Aspetto il merge della #673.", mid="m1"),
                       msg_f("ms", "2026-12-03T09:00:00Z", "Corretto un refuso.", mid="m2")]}
        _, e, _ = self.lancia_fermi([t], lett, coda=["chiudere-le-regole"])
        self.assertNotIn("risolvi", self.tipi(e, "ms"))

    def test_blocked_che_aspetta_una_pr_non_unita_non_si_sblocca_per_le_dip(self):
        p = PIANO_FERMI.replace("  - Dip: R-101, R-107", "  - Thread: Aspetta le dipendenze · Dip: R-101, R-107")
        t = thread("bl", "Aspetta le dipendenze", "blocked", last_activity="2026-12-03T08:00:00Z")
        lett = {"bl": [msg_f("bl", "2026-12-03T08:00:00Z", "Aspetto il merge della #999.")]}
        _, e, _ = self.lancia_fermi([t], lett, piano=p)
        self.assertNotIn("sbloccato", self.tipi(e, "bl"))

    def test_piu_nodi_non_si_sblocca_per_le_dip(self):
        p = PIANO_FERMI.replace("  - Dip: R-101, R-107", "  - Thread: Due nodi · Dip: R-101, R-107")
        p = p.replace("- [ ] **R-111** Dal messaggio", "- [ ] **R-111** Dal messaggio\n  - Thread: Due nodi")
        t = thread("dn", "Due nodi", "blocked", last_activity="2026-12-03T08:00:00Z")
        _, e, _ = self.lancia_fermi([t], piano=p)
        self.assertNotIn("sbloccato", self.tipi(e, "dn"))

    def test_censimento_contiene_il_fermo_da(self):
        t = thread("bx", "Serve Jfs", "blocked", last_activity="2026-12-02T06:00:00Z")
        _, e, _ = self.lancia_fermi([t])
        self.assertEqual(e["fermi"][0]["azioni"], ["fermo_da"])

    def test_vince_la_riga_nodo_piu_recente(self):
        t = thread("nm", "Senza campo Thread", "blocked", last_activity="2026-12-01T10:00:00Z")
        lett = {"nm": [msg_f("nm", "2026-12-01T09:00:00Z", "Nodo: R-110", mid="m1"),
                       msg_f("nm", "2026-12-01T10:00:00Z", "Nodo: R-111", mid="m2")]}
        _, e, _ = self.lancia_fermi([t], lett)
        self.assertEqual(e["fermi"][0]["nodi"], ["R-111"])

    def test_istantanea_vuota_si_unisce(self):
        vuota = self.scrivi("t-vuota.json", {"sessions": []})
        piena = self.scrivi("t-piena.json", [thread("f1", "Preparare", "stopped", last_activity="2026-12-01T10:00:00Z")])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            sv.main(["--threads", str(piena), str(vuota), "--ora", ORA, "--json"])
        self.assertEqual({f["id"] for f in json.loads(out.getvalue())["fermi"]}, {"f1"})

    def test_ora_illeggibile_non_scalza_una_leggibile(self):
        buono = thread("w1", "Lavora", "stopped", last_activity="2026-12-03T08:00:00Z")
        rotto = thread("w1", "Lavora", "working", last_activity="non-una-data")
        uniti = sv.unisci_thread([sv.leggi_thread(json.dumps([buono])), sv.leggi_thread(json.dumps([rotto]))])
        self.assertEqual(uniti[0]["state"], "stopped")

    def test_azioni_nuove_nell_aiuto(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
            sv.main(["--help"])
        for tipo in ("prosegui", "sbloccato", "fermo_da"):
            self.assertIn(f"\n  {tipo}", out.getvalue())


class TestDirtyESaltati(TestBozzePerScelta):
    """R-152, seguito del 6/12: una PR dirty o con soli check saltati non riceve mai il via (es. #559)."""

    def test_pr_dirty_verde_non_riceve_il_via(self):
        p = [pr(5, "R-120: x", stato="open", ci="SUCCESS", sid="session_AAA")]
        e = self.giro(self.fermo(), p, rami=[ramo(5, "2026-12-03T08:00:00Z", ci="SUCCESS", mergeable_state="dirty")])
        self.assertEqual([a for a in e["azioni"] if a["tipo"] == "via"], [])
        self.assertTrue(any("dirty" in s["motivo"] for s in e["saltati"]))

    def test_pr_dirty_ferma_non_riceve_neanche_il_riavvia_del_via(self):
        p = [pr(5, "R-120: x", stato="open", ci="PENDING", sid="session_AAA")]
        e = self.giro(self.fermo(), p, rami=[ramo(5, "2026-12-03T08:00:00Z", ci="PENDING", mergeable_state="dirty")])
        self.assertEqual([a for a in e["azioni"] if a["tipo"] == "via"], [])

    def test_soli_check_saltati_non_sono_verdi(self):
        p = [pr(5, "R-120: x", stato="open", ci="SUCCESS", sid="session_AAA")]
        e = self.giro(self.fermo(), p, rami=[ramo(5, "2026-12-03T08:00:00Z", ci="SALTATI", mergeable_state="clean")])
        self.assertFalse([a for a in e["azioni"] if a["tipo"] == "via" and a.get("gesto") == "merge"])

    def test_pr_clean_verde_riceve_ancora_il_via(self):
        p = [pr(5, "R-120: x", stato="open", ci="SUCCESS", sid="session_AAA")]
        e = self.giro(self.fermo(), p, rami=[ramo(5, "2026-12-03T08:00:00Z", ci="SUCCESS", mergeable_state="clean")])
        self.assertEqual([(a["pr"], a["gesto"]) for a in e["azioni"] if a["tipo"] == "via"], [(5, "merge")])


class TestGitVuoto(unittest.TestCase):
    """Rilievo di Sourcery sulla #692: senza PR aperte rami_git scrive {"rami": []} e la sveglia lo accetta."""

    def test_elenco_vuoto_e_valido(self):
        self.assertEqual(sv.leggi_git('{"rami": []}'), {})

    def test_testo_senza_rami_resta_un_errore(self):
        with self.assertRaises(sv.ErroreInput):
            sv.leggi_git('{"altro": 1}')

PIANO_NODI = """# Piano

- [ ] **R-201** Scrivere gli specchietti degli artefatti dei personaggi
  - Resp: sviluppatore
- [ ] **R-202** Misurare la qualità della prosa in automatico
  - Resp: sviluppatore
- [x] **R-203** Chiudere le regole
  - Thread: Chiudere le regole · Visto: #400 · abc1234 · 2026-12-02 · Jfs
"""


class TestCodaDelThread(Base):
    """R-140: la voce di coda si trova per titolo (nome file normalizzato), per «Origine: thread «Titolo»»
    e porta il nodo che dichiara. Un'Origine senza il titolo esatto non combacia per indovinamento."""

    def risolvi(self, titolo, coda, piano=PIANO_NODI, stato="done"):
        _, e, _ = self.lancia([thread("d1", titolo, stato)], piano=piano, ms=None, coda=coda)
        return [a for a in e["azioni"] if a["thread"]["id"] == "d1"], e

    def test_file_chiamato_col_titolo_si_trova(self):
        az, _ = self.risolvi("Scrivere gli specchietti degli artefatti PG", {"Scrivere gli specchietti degli artefatti PG": "voce\n"})
        self.assertEqual([a["tipo"] for a in az], ["risolvi"])
        self.assertTrue(any("file di coda" in p for p in az[0]["prove"]))

    def test_nome_con_maiuscole_e_accenti_si_normalizza(self):
        az, _ = self.risolvi("Misurare in automatico la qualità della prosa", {"Misurare in automatico la qualità della prosa": "voce\n"})
        self.assertEqual([a["tipo"] for a in az], ["risolvi"])

    def test_origine_con_titolo_tra_virgolette_abbina(self):
        voce = "# x\n- **Origine:** thread «Riprovare la ripresa a freddo del piano» (nodo R-127), testa 9b45\n"
        az, _ = self.risolvi("Riprovare la ripresa a freddo del piano", {"provare-la-ripresa-a-freddo-del-piano": voce})
        self.assertEqual([a["tipo"] for a in az], ["risolvi"])

    def test_origine_senza_titolo_esatto_non_abbina(self):
        voce = "- **Origine:** thread della prova di trascrizione locale della serata (card del 13/11)\n"
        az, _ = self.risolvi("Provare la trascrizione locale della serata", {"trascrizione-serata": voce})
        self.assertEqual([a["tipo"] for a in az], ["manca"])

    def coda_di(self, voci):
        cartella = Path(tempfile.mkdtemp(dir=self.d))
        for nome, contenuto in voci.items():
            (cartella / f"{nome}.md").write_text(contenuto, encoding="utf-8")
        return sv.file_di_coda(cartella)

    def test_origine_che_cita_un_thread_padre_non_assegna_il_nodo_al_padre(self):
        voce = "- **Origine:** nata dal thread «Scrivere il capitolo» (nodo R-9)\n"
        voci = self.coda_di({"Rifinire il capitolo due": voce})
        self.assertNotIn("scrivere-il-capitolo", voci)
        self.assertIn("rifinire-il-capitolo-due", voci)
        az, _ = self.risolvi("Scrivere il capitolo", {"Rifinire il capitolo due": voce})
        self.assertEqual([a["tipo"] for a in az], ["manca"])

    def test_origine_con_piu_titoli_sulla_riga_ne_vale_uno(self):
        voce = "- **Origine:** thread «Primo» e anche thread «Secondo»\n"
        voci = self.coda_di({"voce": voce})
        self.assertIn("primo", voci)
        self.assertNotIn("secondo", voci)

    def test_il_file_col_nome_esatto_vince_sempre(self):
        alfa = "voce senza nodo\n"
        zeta = "- **Origine:** thread «Alfa» (nodo R-201)\n"
        voci = self.coda_di({"Alfa": alfa, "Zeta": zeta})
        self.assertEqual(voci["alfa"]["file"], "Alfa")
        voci = self.coda_di({"Aaa": "- **Origine:** thread «Zeta» (nodo R-201)\n", "Zeta": "x\n"})
        self.assertEqual(voci["zeta"]["file"], "Zeta")

    def test_il_file_esatto_prende_i_nodi_dell_altro_se_non_ne_ha(self):
        voci = self.coda_di({"Alfa": "voce\n", "Zeta": "- **Origine:** thread «Alfa» (nodo R-201)\n"})
        self.assertEqual((voci["alfa"]["file"], voci["alfa"]["nodi"]), ("Alfa", ["R-201"]))

    def test_thread_nell_origine_senza_distinzione_di_maiuscole(self):
        voci = self.coda_di({"voce": "- **Origine:** Thread «Beta gamma»\n"})
        self.assertIn("beta-gamma", voci)

    def test_titolo_di_una_card_non_e_un_thread(self):
        voce = "- **Origine:** sulla card «Provare la trascrizione» Jfs ha scelto A\n"
        az, _ = self.risolvi("Provare la trascrizione", {"altro-nome": voce})
        self.assertEqual([a["tipo"] for a in az], ["manca"])

    def test_senza_voce_resta_manca_con_la_richiesta(self):
        az, _ = self.risolvi("Un thread senza voce", {"altro": "voce\n"})
        self.assertEqual(az[0]["tipo"], "manca")
        self.assertTrue(any("file di coda" in m for m in az[0]["mancano"]))

    def test_nodo_dalla_riga_nodo_della_voce(self):
        voce = "# v\n\n- **Nodo:** R-201\n- **Testo:** fatto\n"
        t = thread("b1", "Scrivere gli specchietti", "blocked", last_activity="2026-12-03T08:00:00Z")
        _, e, _ = self.lancia([t], piano=PIANO_NODI, ms=None, coda={"scrivere-gli-specchietti": voce})
        self.assertEqual(e["fermi"][0]["nodi"], ["R-201"])
        self.assertEqual(e["fermi"][0]["fonte_nodo"], "voce di coda del thread")
        self.assertEqual(e["senza_nodo"], [])

    def test_nodo_dall_origine_vale_piu_di_quello_generico_del_file(self):
        voce = "- **Origine:** thread «Misurare la prosa» (nodo R-202)\n- **Nodo**: R-201\n"
        t = thread("b1", "Misurare la prosa", "blocked", last_activity="2026-12-03T08:00:00Z")
        _, e, _ = self.lancia([t], piano=PIANO_NODI, ms=None, coda={"voce-qualunque": voce})
        self.assertEqual(e["fermi"][0]["nodi"], ["R-202"])

    def test_nodo_della_voce_non_nel_piano_si_ignora(self):
        voce = "- **Nodo:** R-999\n"
        t = thread("b1", "Scrivere gli specchietti", "blocked", last_activity="2026-12-03T08:00:00Z")
        _, e, _ = self.lancia([t], piano=PIANO_NODI, ms=None, coda={"scrivere-gli-specchietti": voce})
        self.assertEqual(e["fermi"][0]["nodi"], [])
        self.assertEqual([s["id"] for s in e["senza_nodo"]], ["b1"])

    def test_nodo_in_prosa_nel_corpo_non_conta(self):
        voce = "- **Testo:** Nodo: R-201 libero su main, e R-202 anche\n"
        t = thread("b1", "Scrivere gli specchietti", "blocked", last_activity="2026-12-03T08:00:00Z")
        _, e, _ = self.lancia([t], piano=PIANO_NODI, ms=None, coda={"scrivere-gli-specchietti": voce})
        self.assertEqual(e["fermi"][0]["nodi"], [])

    def test_il_campo_thread_del_piano_vince_sulla_voce(self):
        voce = "- **Nodo:** R-201\n"
        t = thread("b1", "Chiudere le regole", "blocked", last_activity="2026-12-03T08:00:00Z")
        _, e, _ = self.lancia([t], piano=PIANO_NODI, ms=None, coda={"chiudere-le-regole": voce})
        self.assertEqual(e["fermi"][0]["nodi"], ["R-203"])

    def test_done_con_nodo_aperto_dalla_voce_si_risolve_lo_stesso(self):
        # la voce di coda era la prova prima di dare il nodo: non peggiora
        voce = "- **Nodo:** R-201\n"
        az, _ = self.risolvi("Scrivere gli specchietti", {"scrivere-gli-specchietti": voce})
        self.assertEqual([a["tipo"] for a in az], ["risolvi"])
        self.assertTrue(any("R-201" in p and "voce di coda" in p for p in az[0]["prove"]), az[0]["prove"])

    def test_file_vuoto_e_leggimi_non_contano(self):
        az, _ = self.risolvi("Un thread", {"un-thread": "", "LEGGIMI": "x\n"})
        self.assertEqual([a["tipo"] for a in az], ["manca"])


class TestSenzaNodo(Base):
    """R-140: ogni thread non risolto senza nodo è elencato con la proposta, e la proposta è solo un suggerimento."""

    def vai(self, threads, piano=PIANO_NODI, **kw):
        return self.lancia(threads, piano=piano, ms=None, **kw)

    def test_thread_senza_nodo_elencato_con_il_nodo_piu_simile(self):
        t = thread("w1", "Scrivere gli specchietti degli artefatti PG", "working")
        _, e, _ = self.vai([t])
        (s,) = e["senza_nodo"]
        self.assertEqual((s["id"], s["state"]), ("w1", "working"))
        self.assertEqual(s["proposta"]["tipo"], "nodo_esistente")
        self.assertEqual(s["proposta"]["nodo"], "R-201")
        self.assertGreaterEqual(s["proposta"]["punteggio"], 0.5)

    def test_sotto_soglia_propone_un_nodo_nuovo(self):
        t = thread("w1", "Capire perché la release non è arrivata sul fork", "working")
        _, e, _ = self.vai([t])
        p = e["senza_nodo"][0]["proposta"]
        self.assertEqual(p["tipo"], "nodo_nuovo")
        self.assertIsNone(p.get("nodo"))
        self.assertIn("PR sul piano", p["testo"])

    def test_thread_con_nodo_o_risolto_non_e_elencato(self):
        ts = [thread("a", "Chiudere le regole", "done"),
              thread("b", "Chiuso e basta", "done", resolved=True)]
        _, e, _ = self.vai(ts, coda=["chiuso-e-basta", "chiudere-le-regole"])
        self.assertEqual(e["senza_nodo"], [])

    def test_senza_piano_non_si_elenca_niente(self):
        t = thread("w1", "Scrivere gli specchietti", "working")
        _, e, _ = self.lancia([t], piano=None, ms=None)
        self.assertEqual(e["senza_nodo"], [])

    def test_il_testo_dice_i_senza_nodo_e_non_scrive_sul_piano(self):
        piano = self.scrivi("piano.md", PIANO_NODI)
        prima = piano.read_text(encoding="utf-8")
        t = thread("w1", "Scrivere gli specchietti degli artefatti PG", "working")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            sv.main(["--threads", str(self.scrivi("t.json", [t])), "--piano", str(piano), "--ora", ORA])
        self.assertIn("Senza nodo (1)", out.getvalue())
        self.assertIn("R-201", out.getvalue())
        self.assertEqual(piano.read_text(encoding="utf-8"), prima)

    def test_non_cambia_il_codice_d_uscita(self):
        t = thread("w1", "Capire altro", "working")
        codice, e, _ = self.vai([t])
        self.assertEqual((codice, e["azioni"]), (0, []))


class TestSenzaNodoDaPiuGiri(Base):
    """R-140 (d): un thread non risolto senza nodo in due giri di fila è un errore (`--check-nodi`)."""

    def giro(self, giri, ora, threads, piano=PIANO_NODI):
        _, e, _ = self.lancia(threads, piano=piano, ms=None, extra=["--giri", str(giri), "--scrivi-giro", "--ora", ora])
        return e

    def righe(self, giri):
        return [json.loads(r) for r in giri.read_text().splitlines()]

    def check(self, giri, ora="2026-12-03T12:30:00Z"):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = sv.main(["--check-nodi", str(giri), "--ora", ora])
        return rc, out.getvalue()

    def test_la_riga_del_giro_elenca_i_thread_senza_nodo_per_id(self):
        giri = self.d / "giri.jsonl"
        self.giro(giri, "2026-12-03T12:00:00Z", [thread("cmsg_A", "Capire altro", "working")])
        self.assertEqual(self.righe(giri)[0]["senza_nodo"], ["thread:cmsg_A"])
        self.assertNotIn("Capire", giri.read_text())

    def test_due_giri_con_lo_stesso_thread_senza_nodo_fallisce(self):
        giri = self.d / "giri.jsonl"
        t = [thread("cmsg_A", "Capire altro", "working")]
        self.giro(giri, "2026-12-03T12:00:00Z", t)
        e = self.giro(giri, "2026-12-03T12:20:00Z", t)
        self.assertTrue(e["senza_nodo"][0]["da_piu_giri"])
        rc, out = self.check(giri)
        self.assertEqual(rc, 1)
        self.assertIn("cmsg_A", out)

    def test_il_primo_giro_non_fallisce(self):
        giri = self.d / "giri.jsonl"
        e = self.giro(giri, "2026-12-03T12:00:00Z", [thread("cmsg_A", "Capire altro", "working")])
        self.assertFalse(e["senza_nodo"][0]["da_piu_giri"])
        self.assertEqual(self.check(giri)[0], 0)

    def test_un_registro_che_non_c_e_non_fallisce(self):
        self.assertEqual(self.check(self.d / "nessuno.jsonl")[0], 0)

    def test_il_giro_prima_senza_il_campo_non_conta_come_storia(self):
        giri = self.d / "giri.jsonl"
        giri.write_text(json.dumps({"tipo": "giro", "ora": "2026-12-03T11:40:00Z", "trovate": [], "pendenti": []}) + "\n")
        self.giro(giri, "2026-12-03T12:00:00Z", [thread("cmsg_A", "Capire altro", "working")])
        self.assertEqual(self.check(giri)[0], 0)

    def test_il_thread_che_trova_un_nodo_al_secondo_giro_non_fallisce(self):
        giri = self.d / "giri.jsonl"
        self.giro(giri, "2026-12-03T12:00:00Z", [thread("cmsg_A", "Chiudere le regole", "working")], piano="# Piano\n")
        e = self.giro(giri, "2026-12-03T12:20:00Z", [thread("cmsg_A", "Chiudere le regole", "working")])
        self.assertEqual(e["senza_nodo"], [])
        self.assertEqual(self.check(giri)[0], 0)

    def test_il_thread_risolto_al_secondo_giro_si_ignora(self):
        giri = self.d / "giri.jsonl"
        self.giro(giri, "2026-12-03T12:00:00Z", [thread("cmsg_A", "Capire altro", "working")])
        e = self.giro(giri, "2026-12-03T12:20:00Z", [thread("cmsg_A", "Capire altro", "done", resolved=True)])
        self.assertEqual(e["senza_nodo"], [])
        self.assertEqual(self.check(giri)[0], 0)

    def test_un_altro_thread_senza_nodo_non_eredita_la_storia(self):
        giri = self.d / "giri.jsonl"
        self.giro(giri, "2026-12-03T12:00:00Z", [thread("cmsg_A", "Capire altro", "working")])
        self.giro(giri, "2026-12-03T12:20:00Z", [thread("cmsg_B", "Capire un'altra cosa", "working")])
        self.assertEqual(self.check(giri)[0], 0)

    def test_check_nodi_guarda_solo_gli_ultimi_due_giri(self):
        giri = self.d / "giri.jsonl"
        t = [thread("cmsg_A", "Capire altro", "working")]
        self.giro(giri, "2026-12-03T11:00:00Z", t)
        self.giro(giri, "2026-12-03T11:20:00Z", t)
        self.giro(giri, "2026-12-03T11:40:00Z", [thread("cmsg_B", "Capire un'altra cosa", "working")])
        self.assertEqual(self.check(giri)[0], 0)

    def test_un_ultimo_giro_senza_il_campo_non_nasconde_la_ripetizione(self):
        giri = self.d / "giri.jsonl"
        t = [thread("cmsg_A", "Capire altro", "working")]
        self.giro(giri, "2026-12-03T11:00:00Z", t)
        self.giro(giri, "2026-12-03T11:20:00Z", t)
        with giri.open("a") as f:
            f.write(json.dumps({"tipo": "giro", "ora": "2026-12-03T11:40:00Z", "trovate": [], "pendenti": []}) + "\n")
        rc, out = self.check(giri)
        self.assertEqual(rc, 1)
        self.assertIn("cmsg_A", out)

    def test_la_storia_per_da_piu_giri_salta_il_giro_senza_il_campo(self):
        giri = self.d / "giri.jsonl"
        t = [thread("cmsg_A", "Capire altro", "working")]
        self.giro(giri, "2026-12-03T11:00:00Z", t)
        with giri.open("a") as f:
            f.write(json.dumps({"tipo": "giro", "ora": "2026-12-03T11:20:00Z", "trovate": [], "pendenti": []}) + "\n")
        e = self.giro(giri, "2026-12-03T11:40:00Z", t)
        self.assertTrue(e["senza_nodo"][0]["da_piu_giri"])

    def test_ora_vuota_o_illeggibile_e_rifiutata(self):
        base = {"tipo": "giro", "trovate": [], "pendenti": []}
        for ora in ("", "   ", None, "non-una-data"):
            with self.assertRaises(sv.ErroreInput, msg=repr(ora)):
                sv.valida_riga_giro({**base, "ora": ora})
        with self.assertRaises(sv.ErroreInput):
            sv.valida_riga_giro({"tipo": "eseguite", "ora": ORA, "giro": "", "chiavi": []})

    def test_a_parita_di_ora_conta_l_ultimo_nell_ordine_del_file(self):
        r1 = {"tipo": "giro", "ora": "2026-12-03T12:00:00Z", "trovate": ["a:1"], "pendenti": [], "senza_nodo": ["thread:A"]}
        r2 = {"tipo": "giro", "ora": "2026-12-03T12:00:00Z", "trovate": ["b:2"], "pendenti": [], "senza_nodo": ["thread:B"]}
        self.assertEqual(sv.stato_giri([r1, r2])[0]["trovate"], ["b:2"])
        self.assertEqual(sv.senza_nodo_del_giro([r1, r2]), {"thread:B"})
        giri = self.d / "giri.jsonl"
        giri.write_text(json.dumps(r1) + "\n" + json.dumps(r2) + "\n")
        rc, out = self.check(giri)  # due giri alla stessa ora, elenchi diversi: nessuna ripetizione
        self.assertEqual(rc, 0)

    def test_il_testo_segnala_l_errore(self):
        giri = self.d / "giri.jsonl"
        t = [thread("cmsg_A", "Capire altro", "working")]
        self.giro(giri, "2026-12-03T12:00:00Z", t)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            sv.main(["--threads", str(self.scrivi("t.json", t)), "--piano", str(self.scrivi("p.md", PIANO_NODI)),
                     "--giri", str(giri), "--ora", "2026-12-03T12:20:00Z"])
        self.assertIn("ERRORE", out.getvalue())
        self.assertIn("più di un giro", out.getvalue())

    def test_la_riga_con_senza_nodo_e_valida_e_quella_storta_no(self):
        riga = {"tipo": "giro", "ora": ORA, "trovate": [], "pendenti": [], "senza_nodo": ["thread:x1"]}
        self.assertEqual(sv.valida_riga_giro(riga), riga)
        with self.assertRaises(sv.ErroreInput):
            sv.valida_riga_giro({**riga, "senza_nodo": ["Capire altro"]})
        with self.assertRaises(sv.ErroreInput):
            sv.valida_riga_giro({"tipo": "eseguite", "giro": ORA, "ora": ORA, "chiavi": [], "senza_nodo": []})



# ---------------------------------------------------------------- R-140, passo e

PIANO_E = """# Piano

- [x] **R-201** Base fatta
  - Padre: A · Resp: `sviluppatore` · Dip: — · Visto: #10 · abc1234 · 2026-12-01 · Jfs · Milestone: v1.2.0
- [ ] **R-202** Pronto con Dip fatte
  - Padre: B · Resp: `sviluppatore` con `autore-documenti` · Dip: R-201 · Milestone: v1.2.0
- [ ] **R-203** Aspetta un altro
  - Padre: B · Resp: `sviluppatore` · Dip: R-202 · Milestone: v1.2.0
- [ ] **R-204** Lo sceglie Jfs
  - Padre: B · Resp: Jfs su card · Dip: —
- [ ] **R-205** Già su main, manca il Visto
  - Padre: C · Resp: `sviluppatore` · Dip: —
- [ ] **R-206** Ha già un thread
  - Padre: C · Resp: `sviluppatore` · Dip: — · Thread: Thread del nodo sei
- [ ] **R-207** Pronto con Ordine
  - Padre: Z · Resp: `regolista` · Dip: — · Ordine: 1
"""
MS_E = """### MS-0100 · voce
- **PR:** #77
- **Nodo:** R-205
"""


class TestPassoE(Base):
    def e(self, threads, piano=PIANO_E, ms=MS_E, extra=(), prs=None):
        reg = self.scrivi("reg-basso.jsonl", json.dumps({"tipo": "finestre", "ora": "2026-12-03T11:50:00Z",
                                                        "osservata": "2026-12-03T11:50:00Z", "seven_day": 0.1, "five_hour": 0.1}) + "\n")
        ex = ["--config", str(self.scrivi("cfg.json", {"passo_e": True, "avvia_max_paralleli": 4})), "--registro", str(reg)]
        if prs is not None:
            ex += ["--prs", str(self.scrivi("prs.json", prs))]
        c, esito, err = self.lancia(threads, piano=piano, ms=ms, extra=[*ex, *extra])
        self.assertNotIsInstance(esito, str, err)
        return c, esito

    def tipi(self, e, tipo):
        return [a for a in e["azioni"] if a["tipo"] == tipo]

    def test_avvia_solo_i_nodi_pronti_in_ordine(self):
        c, e = self.e([thread("c1", "Thread del nodo sei", "working")])
        avvia = self.tipi(e, "avvia")
        # R-207 ha Ordine, poi per ondata B (R-202); R-203 aspetta R-202, R-204 è di Jfs, R-205 è un `visto`, R-206 ha un thread
        self.assertEqual([a["nodo"] for a in avvia], ["R-207", "R-202"])
        self.assertEqual(avvia[1]["catena"], ["sviluppatore", "autore-documenti"])
        self.assertIn("\nNodo: R-202\n", avvia[1]["istruzioni"])
        self.assertEqual(avvia[0]["chiave"], "avvia:R-207")
        self.assertEqual((e["piano"]["pronti"], e["piano"]["lavorano"]), (2, 1))

    def test_avvia_rispetta_i_posti_e_il_gradino(self):
        quattro = [thread(f"w{i}", f"Lavoro {i}", "working") for i in range(4)]
        c, e = self.e(quattro)
        self.assertEqual(self.tipi(e, "avvia"), [])
        self.assertTrue(any("nessun avvio" in s["motivo"] for s in e["saltati"]))
        reg = self.d / "reg.jsonl"
        reg.write_text(json.dumps({"tipo": "finestre", "ora": "2026-12-03T11:50:00Z", "osservata": "2026-12-03T11:50:00Z",
                                   "seven_day": 0.9, "five_hour": 0.1}) + "\n")
        c, e = self.e([thread("c1", "Altro", "done")], extra=["--registro", str(reg)])
        self.assertEqual(self.tipi(e, "avvia"), [])

    def test_avvia_non_riparte_dopo_un_avvio_recente_nel_registro(self):
        giri = self.d / "giri.jsonl"
        giri.write_text(json.dumps({"tipo": "giro", "ora": "2026-12-03T11:40:00Z", "trovate": ["avvia:R-207"], "pendenti": []}) + "\n"
                        + json.dumps({"tipo": "eseguite", "giro": "2026-12-03T11:40:00Z", "ora": "2026-12-03T11:45:00Z",
                                      "chiavi": ["avvia:R-207"], "prove": {"avvia:R-207": "msg:cmsg_nuovo"}}) + "\n")
        c, e = self.e([thread("c1", "Altro", "done")], extra=["--giri", str(giri)])
        self.assertNotIn("R-207", [a["nodo"] for a in self.tipi(e, "avvia")])

    def test_visto_per_il_nodo_con_pr_su_main(self):
        c, e = self.e([thread("c1", "Altro", "done")])
        v = self.tipi(e, "visto")
        self.assertEqual([(a["nodo"], a["prs"], a["chiave"]) for a in v], [("R-205", [77], "visto:R-205")])
        self.assertNotIn("R-205", [a["nodo"] for a in self.tipi(e, "avvia")])

    def test_collega_nodo_esistente_nuovo_e_superato(self):
        t = [thread("c1", "Pronto con Dip fatte", "working"),
             thread("c2", "Argomento senza parole in comune", "working"),
             thread("c3", "Vecchio lavoro finito", "done", last_activity="2026-12-01T00:00:00Z")]
        c, e = self.e(t)
        col = {a["thread"]["id"]: a for a in self.tipi(e, "collega")}
        self.assertEqual(col["c1"]["modo"], "esistente")
        self.assertEqual(col["c1"]["nodo"], "R-202")
        self.assertEqual(col["c2"]["modo"], "nuovo")
        self.assertEqual(col["c2"]["nodo_proposto"], "R-208")
        self.assertEqual(col["c3"]["modo"], "superato")
        self.assertIn("Nodo: R-208", col["c2"]["messaggio"])

    def test_collega_una_pr_senza_nodo(self):
        t = [thread("c1", "Lavoro sconosciuto", "working", session_id="cse_PPP")]
        c, e = self.e(t, prs={"pull_requests": [pr(30, "Sistemare una cosa", sid="session_PPP", stato="open", ci="PENDING")]})
        self.assertEqual([a["chiave"] for a in self.tipi(e, "collega")], ["collega:c1"])  # il thread copre la sua PR

    def test_collega_non_propone_un_numero_preso_da_una_pr_aperta(self):
        # 9/12: la sveglia proponeva R-184 e R-186 già presi da main e da #729. Un id nel titolo o nella riga
        # «Nodo:» del corpo di una PR aperta (da --git) è preso anche se la PR sul piano non è unita.
        t = [thread("c2", "Argomento senza parole in comune", "working")]
        prs = {"pull_requests": [pr(40, "R-209: piano", sid="session_Q40", stato="open")]}
        rami = [dict(ramo(40, "2026-12-03T11:50:00Z", ci="PENDING"), nodi=[]),
                dict(ramo(41, "2026-12-03T11:50:00Z", ci="PENDING"), nodi=["R-208"], title="docs(piano): nodo nuovo")]
        c, e = self.e(t, prs=prs, extra=["--git", str(self.scrivi("g.json", {"rami": rami}))])
        proposti = {a.get("pr") or a["thread"]["id"]: a.get("nodo_proposto") for a in self.tipi(e, "collega")}
        self.assertEqual(proposti, {"c2": "R-210"})  # prima: R-208, e la #41 chiedeva un nodo che ha già

    def test_collega_conta_il_numero_del_corpo_anche_se_e_il_piu_alto(self):
        # il numero del corpo da solo deve bastare: titolo R-209, corpo R-230 → il prossimo libero è R-231
        t = [thread("c2", "Argomento senza parole in comune", "working")]
        prs = {"pull_requests": [pr(40, "R-209: piano", sid="session_Q40", stato="open")]}
        rami = [dict(ramo(40, "2026-12-03T11:50:00Z", ci="PENDING"), nodi=[]),
                dict(ramo(41, "2026-12-03T11:50:00Z", ci="PENDING"), nodi=["R-230"], title="docs(piano): nodo nuovo")]
        c, e = self.e(t, prs=prs, extra=["--git", str(self.scrivi("g.json", {"rami": rami}))])
        proposti = {a.get("pr") or a["thread"]["id"]: a.get("nodo_proposto") for a in self.tipi(e, "collega")}
        self.assertEqual(proposti, {"c2": "R-231"})

    def test_collega_tiene_il_numero_che_il_thread_ha_gia_prenotato(self):
        # il thread ha aperto la PR col numero proposto (titolo o corpo), non ancora unita: la proposta resta
        # quella, non scala al numero dopo
        for titolo, nodi in (("R-208: piano, nodo nuovo", []), ("docs(piano): nodo nuovo", ["R-208"])):
            with self.subTest(titolo=titolo):
                t = [thread("c2", "Argomento senza parole in comune", "working", session_id="cse_C2")]
                prs = {"pull_requests": [pr(50, titolo, sid="session_C2", stato="open")]}
                rami = [dict(ramo(50, "2026-12-03T11:50:00Z", ci="PENDING"), nodi=nodi)]
                c, e = self.e(t, prs=prs, extra=["--git", str(self.scrivi("g.json", {"rami": rami}))])
                proposti = {a.get("pr") or a["thread"]["id"]: a.get("nodo_proposto") for a in self.tipi(e, "collega")}
                self.assertEqual(proposti, {"c2": "R-208"})

    def test_prs_con_git_scarta_nodi_che_non_sono_una_lista_di_stringhe(self):
        prs = [{"number": 1, "state": "open"}, {"number": 2, "state": "open"}]
        fuori = sv.prs_con_git(prs, {1: {"nodi": "R-208"}, 2: {"nodi": ["R-209", 7, None]}})
        self.assertEqual([p["nodi"] for p in fuori], [[], ["R-209"]])

    def test_la_coda_salta_la_pr_che_aspetta_jfs(self):
        t = [thread("c1", "Uno", "done", session_id="cse_AAA"), thread("c2", "Due", "done", session_id="cse_BBB")]
        prs = {"pull_requests": [pr(713, "R-202: uno", sid="session_AAA", stato="open"),
                                 pr(714, "R-203: due", sid="session_BBB", stato="open")]}
        c, e = self.e(t, prs=prs, extra=[])
        self.assertEqual([a["pr"] for a in self.tipi(e, "via")], [713, 714])
        cfg = self.scrivi("cfg2.json", {"passo_e": False, "aspetta_jfs": [713]})
        c, e = self.e(t, prs=prs, extra=["--config", str(cfg)])
        via = self.tipi(e, "via")
        self.assertEqual([(a["pr"], a["posizione"]) for a in via], [(714, 1)])
        self.assertIn("jfs:#713", e["sospese"])

    def test_milestone_avanzamento_ed_eccezioni(self):
        cfg = self.scrivi("cfg3.json", {"passo_e": False, "milestone_rilasciate": ["v1.2.0"]})
        c, e = self.e([thread("c1", "Altro", "done")], extra=["--config", str(cfg)])
        self.assertEqual(e["milestone"], {"v1.2.0": {"nodi_fatti": 1, "nodi_totali": 3}})
        ecc = {x["nodo"]: x["motivo"] for x in e["milestone_eccezioni"]}
        self.assertIn("già rilasciata", ecc["R-202"])
        self.assertIn("senza Milestone", ecc["R-204"])

    def test_senza_campo_milestone_nessuna_eccezione(self):
        c, e = self.e([thread("c1", "Altro", "done")], piano=PIANO)
        self.assertEqual((e["milestone"], e["milestone_eccezioni"]), ({}, []))


class TestProveDelleAzioni(Base):
    def giro(self, giri, ora, threads, **kw):
        return self.lancia(threads, piano=None, ms=None, coda=kw.get("coda", ["finito"]),
                           extra=["--giri", str(giri), "--scrivi-giro", "--ora", ora])

    def segna(self, giri, chiavi, ora):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            return sv.main(["--giri", str(giri), "--eseguite", chiavi, "--ora", ora]), err.getvalue()

    def righe(self, giri):
        return [json.loads(r) for r in giri.read_text().splitlines()]

    def test_una_chiave_senza_prova_e_rifiutata_e_non_scrive(self):
        giri = self.d / "giri.jsonl"
        self.giro(giri, ORA, [thread("cmsg_T", "Finito", "done")])
        n = len(self.righe(giri))
        codice, err = self.segna(giri, "risolvi:cmsg_T", "2026-12-03T12:01:00Z")
        self.assertEqual(codice, 2)
        self.assertIn("senza prova", err)
        self.assertEqual(len(self.righe(giri)), n)

    def test_prova_di_tipo_sbagliato_e_prova_malformata_rifiutate(self):
        giri = self.d / "giri.jsonl"
        self.giro(giri, ORA, [thread("cmsg_T", "Finito", "done")])
        self.assertEqual(self.segna(giri, "risolvi:cmsg_T=pr:3", "2026-12-03T12:01:00Z")[0], 2)
        self.assertEqual(self.segna(giri, "risolvi:cmsg_T=fatto", "2026-12-03T12:01:00Z")[0], 2)

    def test_la_prova_va_nel_registro_e_senza_effetto_torna_non_provata(self):
        giri = self.d / "giri.jsonl"
        t = [thread("cmsg_T", "Finito", "done", last_activity="2026-12-03T11:00:00Z")]
        self.giro(giri, ORA, t)
        self.assertEqual(self.segna(giri, "risolvi:cmsg_T=stato:cmsg_T", "2026-12-03T12:01:00Z")[0], 0)
        self.assertEqual(self.righe(giri)[-1]["prove"], {"risolvi:cmsg_T": "stato:cmsg_T"})
        # 20 minuti dopo il thread è ancora aperto: la «chiusa» non ha lasciato effetto
        codice, e, _ = self.giro(giri, "2026-12-03T12:20:00Z", t)
        np = [a for a in e["azioni"] if a["tipo"] == "non_provata"]
        self.assertEqual([a["chiave"] for a in np], ["np_risolvi:cmsg_T"])
        self.assertEqual(e["prove"]["fallite"], 1)
        self.assertEqual(self.righe(giri)[-1]["non_provate"], ["np_risolvi:cmsg_T"])
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(sv.main(["--check-giri", str(giri), "--ora", "2026-12-03T12:25:00Z"]), 1)

    def test_con_effetto_la_prova_vale(self):
        giri = self.d / "giri.jsonl"
        t = [thread("cmsg_T", "Finito", "done", last_activity="2026-12-03T11:00:00Z")]
        self.giro(giri, ORA, t)
        self.segna(giri, "risolvi:cmsg_T=stato:cmsg_T", "2026-12-03T12:01:00Z")
        chiuso = [thread("cmsg_T", "Finito", "done", last_activity="2026-12-03T11:00:00Z", resolved=True)]
        _, e, _ = self.giro(giri, "2026-12-03T12:20:00Z", chiuso)
        self.assertEqual(e["prove"]["verificate"], 1)
        self.assertEqual([a for a in e["azioni"] if a["tipo"] == "non_provata"], [])

    def test_prova_troppo_fresca_e_in_verifica(self):
        giri = self.d / "giri.jsonl"
        t = [thread("cmsg_T", "Finito", "done", last_activity="2026-12-03T11:00:00Z")]
        self.giro(giri, ORA, t)
        self.segna(giri, "risolvi:cmsg_T=stato:cmsg_T", "2026-12-03T12:19:00Z")
        _, e, _ = self.giro(giri, "2026-12-03T12:20:00Z", t)
        self.assertEqual(e["prove"]["in_verifica"], 1)

    def test_messaggio_al_thread_vale_se_il_thread_si_muove(self):
        giri = self.d / "giri.jsonl"
        t = [thread("cmsg_T", "Fermo", "blocked", last_activity="2026-12-03T10:00:00Z")]
        giri.write_text(json.dumps({"tipo": "giro", "ora": ORA, "trovate": ["sbloccato:cmsg_T"], "pendenti": []}) + "\n")
        self.segna(giri, "sbloccato:cmsg_T=msg:cmsg_T", "2026-12-03T12:01:00Z")
        _, e, _ = self.giro(giri, "2026-12-03T12:20:00Z", t)
        self.assertEqual(e["prove"]["fallite"], 1)
        mosso = [thread("cmsg_T", "Fermo", "working", last_activity="2026-12-03T12:10:00Z")]
        _, e, _ = self.giro(giri, "2026-12-03T12:21:00Z", mosso)
        self.assertEqual(e["prove"]["verificate"], 1)

    def test_salto_con_motivo_non_e_eseguita(self):
        giri = self.d / "giri.jsonl"
        self.giro(giri, ORA, [thread("cmsg_T", "Finito", "done")])
        self.assertEqual(self.segna(giri, "risolvi:cmsg_T=salto:aspetta-jfs", "2026-12-03T12:01:00Z")[0], 0)
        _, e, _ = self.giro(giri, "2026-12-03T12:20:00Z", [thread("cmsg_T", "Finito", "done")])
        self.assertEqual(e["prove"]["saltate"], 1)

    def test_misura_conta_ripetute_e_prove(self):
        giri = self.d / "giri.jsonl"
        t = [thread("cmsg_T", "Finito", "done", last_activity="2026-12-03T11:00:00Z")]
        self.giro(giri, ORA, t)
        self.giro(giri, "2026-12-03T12:20:00Z", t)
        self.segna(giri, "risolvi:cmsg_T=stato:cmsg_T", "2026-12-03T12:21:00Z")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(sv.main(["--misura", str(giri)]), 0)
        riga = [r for r in out.getvalue().splitlines() if r.startswith("2026-12-03")][0].split()
        self.assertEqual(riga[:6], ["2026-12-03", "2", "2", "1", "1", "0"])  # giri, trovate, ripetute, con prova, senza

    def test_il_registro_rifiuta_testo_in_avanzamento(self):
        with self.assertRaises(sv.ErroreInput):
            sv.valida_riga_giro({"tipo": "giro", "ora": ORA, "trovate": [], "pendenti": [], "avanzamento": {"piano": "molto"}})
        sv.valida_riga_giro({"tipo": "giro", "ora": ORA, "trovate": [], "pendenti": [], "avanzamento": {"piano": {"nodi": 3}}})


class TestRilieviDellaRevisione(Base):
    """Regressioni dai rilievi della revisione indipendente di R-140."""

    def righe_giro(self, giri, trovate, claims, ora_eseg="2026-12-03T12:01:00Z"):
        giri.write_text(json.dumps({"tipo": "giro", "ora": ORA, "trovate": trovate, "pendenti": []}) + "\n"
                        + json.dumps({"tipo": "eseguite", "giro": ORA, "ora": ora_eseg, "chiavi": list(claims),
                                      "prove": claims}) + "\n")

    def giro(self, giri, threads, prs=None, ora="2026-12-03T12:20:00Z"):
        extra = ["--giri", str(giri), "--scrivi-giro", "--ora", ora]
        if prs is not None:
            extra += ["--prs", str(self.scrivi("p.json", prs))]
        c, e, err = self.lancia(threads, piano=None, ms=None, coda=["x"], extra=extra)
        self.assertNotIsInstance(e, str, err)
        return e

    def test_prova_stato_vale_se_il_thread_e_risolto_anche_senza_attivita_nuova(self):
        giri = self.d / "g.jsonl"
        self.righe_giro(giri, ["collega:T"], {"collega:T": "stato:T"})
        e = self.giro(giri, [thread("T", "Vecchio", "done", last_activity="2026-12-03T11:00:00Z", resolved=True)])
        self.assertEqual((e["prove"]["verificate"], e["prove"]["fallite"]), (1, 0))

    def test_via_con_prova_pr_vuole_la_pr_unita_non_il_thread_che_si_muove(self):
        giri = self.d / "g.jsonl"
        self.righe_giro(giri, ["via:#5"], {"via:#5": "pr:5"})
        t = [thread("c1", "Uno", "working", session_id="cse_AAA", last_activity="2026-12-03T12:10:00Z")]
        e = self.giro(giri, t, {"pull_requests": [pr(5, "R-1: x", sid="session_AAA", stato="open")]})
        self.assertEqual(e["prove"]["fallite"], 1)
        e = self.giro(giri, t, {"pull_requests": [pr(5, "R-1: x", sid="session_AAA", stato="merged")]}, "2026-12-03T12:21:00Z")
        self.assertEqual(e["prove"]["verificate"], 1)

    def test_senza_elenco_delle_pr_via_non_e_verificabile_ne_vero(self):
        giri = self.d / "g.jsonl"
        self.righe_giro(giri, ["via:#5"], {"via:#5": "pr:5"})
        e = self.giro(giri, [thread("c1", "Uno", "working")])
        self.assertEqual((e["prove"]["verificate"], e["prove"]["fallite"], e["prove"]["non_verificabili"]), (0, 0, 1))

    def test_thread_assente_dall_elenco_non_conta_come_risolto(self):
        giri = self.d / "g.jsonl"
        self.righe_giro(giri, ["risolvi:X"], {"risolvi:X": "stato:X"})
        e = self.giro(giri, [thread("Y", "Altro", "working")])
        self.assertEqual((e["prove"]["verificate"], e["prove"]["non_verificabili"]), (0, 1))

    def test_una_non_provata_rifatta_non_fa_la_cascata_np_np(self):
        giri = self.d / "g.jsonl"
        t = [thread("X", "Aperto", "done", last_activity="2026-12-03T11:00:00Z")]
        self.righe_giro(giri, ["risolvi:X"], {"risolvi:X": "stato:X"})
        e = self.giro(giri, t)
        self.assertEqual([a["chiave"] for a in e["azioni"] if a["tipo"] == "non_provata"], ["np_risolvi:X"])
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(sv.main(["--giri", str(giri), "--eseguite", "np_risolvi:X=stato:X", "--ora", "2026-12-03T12:21:00Z"]), 0)
        e = self.giro(giri, t, ora="2026-12-03T12:40:00Z")
        chiavi = [a["chiave"] for a in e["azioni"] if a["tipo"] in ("non_provata", "non_eseguita")]
        self.assertEqual(chiavi, ["np_risolvi:X"])  # niente np_np_, niente doppione non_eseguita

    def test_parse_eseguite_prove_e_salti(self):
        self.assertEqual(sv.parse_eseguite("a:1=salto:non-serve,b:2=msg:T"), {"a:1": "salto:non-serve", "b:2": "msg:T"})
        with self.assertRaises(sv.ErroreInput):
            sv.parse_eseguite("a:1")
        with self.assertRaises(sv.ErroreInput):  # la virgola nel motivo non è ammessa: un motivo, senza spazi né virgole
            sv.parse_eseguite("a:1=salto:non-serve,gia-fatto")

    def test_milestone_json_storto_e_un_errore_pulito(self):
        giri = self.d / "g.jsonl"
        self.righe_giro(giri, [], {})
        brutto = self.scrivi("m.json", "[1]")
        c, e, err = self.lancia([thread("c1", "A", "done")], piano=None, ms=None, coda=["a"], extra=["--milestone", str(brutto)])
        self.assertEqual(c, 2)


class TestSchedaPerJfs(Base):
    """Jfs 9/12: ciò che aspetta lui si riporta al coordinatore su card, con la consigliata, non si salta in silenzio."""

    def lancia_pr(self, extra_cfg=None, messaggi=None, giri=None, ora=ORA):
        t = [thread("c1", "Uno", "blocked", session_id="cse_AAA", last_activity="2026-12-03T10:00:00Z"),
             thread("c2", "Due", "done", session_id="cse_BBB")]
        prs = {"pull_requests": [pr(713, "R-202: uno", sid="session_AAA", stato="open"),
                                 pr(714, "R-203: due", sid="session_BBB", stato="open")]}
        extra = ["--prs", str(self.scrivi("p.json", prs)),
                 "--config", str(self.scrivi("c.json", {"passo_e": False, **(extra_cfg or {})}))]
        if messaggi:
            cart = self.d / "let"
            cart.mkdir(exist_ok=True)
            (cart / "c1.json").write_text(json.dumps({"thread_id": "c1", "messages": messaggi}))
            extra += ["--letture", str(cart)]
        if giri:
            extra += ["--giri", str(giri)]
        # ora diversa da ORA: vale lancia() che fissa ORA, quindi la si passa dopo (l'ultimo --ora vince)
        extra += ["--ora", ora]
        c, e, err = self.lancia(t, piano=None, ms=None, coda=["due"], extra=extra)
        self.assertNotIsInstance(e, str, err)
        return e

    def test_card_senza_risposta_porta_opzioni_e_consigliata_al_coordinatore(self):
        dec = {"question": "Quale?", "options": [{"label": "Uno", "consequence": "a"}, {"label": "Due", "consequence": "b"}],
               "recommended": 1, "reason": "perché sì"}
        m = msg("cmsg_A", "2026-12-03T09:00:00Z", {"kind": "activity", "tool": "ask_decision", "decision": dec}, "c1")
        e = self.lancia_pr(messaggi=[m])
        rip = [a for a in e["azioni"] if a["tipo"] == "riproponi"]
        self.assertEqual(len(rip), 1)
        self.assertEqual((rip[0]["consigliata"], rip[0]["destinatario"], rip[0]["motivo_consigliata"]),
                         ("Due", "coordinatore", "perché sì"))
        self.assertEqual([o["label"] for o in rip[0]["opzioni"]], ["Uno", "Due"])
        self.assertEqual(e["attesa_jfs"][0]["consigliata"], "Due")

    def test_pr_in_aspetta_jfs_senza_card_genera_la_scheda_e_la_coda_passa_oltre(self):
        e = self.lancia_pr({"aspetta_jfs": [713]})
        rip = [a for a in e["azioni"] if a["tipo"] == "riproponi"]
        self.assertEqual([(a["chiave"], a["generata"], a["consigliata"]) for a in rip], [("riproponi:#713", True, "Sì, merge")])
        self.assertEqual([(a["pr"], a["posizione"]) for a in e["azioni"] if a["tipo"] == "via"], [(714, 1)])

    def test_la_stessa_scheda_non_si_riporta_a_ogni_giro_ma_nel_riepilogo(self):
        giri = self.d / "g.jsonl"
        giri.write_text(json.dumps({"tipo": "giro", "ora": "2026-12-03T11:40:00Z", "trovate": ["riproponi:#713"], "pendenti": []}) + "\n"
                        + json.dumps({"tipo": "eseguite", "giro": "2026-12-03T11:40:00Z", "ora": "2026-12-03T11:45:00Z",
                                      "chiavi": ["riproponi:#713"], "prove": {"riproponi:#713": "msg:cmsg_card"}}) + "\n")
        e = self.lancia_pr({"aspetta_jfs": [713]}, giri=giri)
        self.assertEqual([a for a in e["azioni"] if a["tipo"] == "riproponi"], [])
        self.assertTrue(any("già portata a Jfs" in s["motivo"] for s in e["saltati"]))
        self.assertEqual([x["chiave"] for x in e["attesa_jfs"]], ["riproponi:#713"])  # il riepilogo la elenca sempre
        e = self.lancia_pr({"aspetta_jfs": [713]}, giri=giri, ora="2026-12-03T18:00:00Z")  # oltre le 6 ore
        self.assertEqual([a["chiave"] for a in e["azioni"] if a["tipo"] == "riproponi"], ["riproponi:#713"])
