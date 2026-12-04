"""`scripts/gpu_orchestra.py`: l'orchestratore dei motori GPU, provato a secco.

Nessuna rete e nessun servizio: adattatori finti, un esecutore finto al posto
dei comandi `kaggle`, token finti in una cartella temporanea. Un
guardiano rompe ogni socket, cosi' una chiamata di rete per sbaglio fa fallire
il test invece di partire.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import socket
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import gpu_orchestra as go  # noqa: E402

SEGRETO = "SEGRETO-FINTO-123456"


def _niente_rete(*a, **k):
    raise AssertionError("chiamata di rete nel test a secco")


class Base(unittest.TestCase):
    def setUp(self):
        self._rete = mock.patch.object(socket, "socket", _niente_rete)
        self._rete.start()
        self.addCleanup(self._rete.stop)
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.dir = Path(self._t.name)
        self.sleep_calls = []

    def dormi(self, s):
        self.sleep_calls.append(s)


class Finto(go.Motore):
    """Adattatore finto: il suo comportamento e' un copione."""

    def __init__(self, nome, vram=16, costo=0, stati=("in_corso",), invio="lanciato",
                 configurato=True, quota_min=600, durata_max=None, coda=True):
        self.nome = nome
        self.profilo = go.Profilo(vram_gb=vram, costo=costo, ha_coda=coda,
                                  quota_tipo="settimanale", quota_totale_min=quota_min,
                                  durata_max_min=durata_max)
        self._stati = list(stati)
        self._invio = invio
        self._ok = configurato
        self.chiamate = []

    def configurato(self, env):
        return (self._ok, [] if self._ok else ["manca il token"])

    def invia(self, lavoro, ctx):
        self.chiamate.append("invia")
        if self._invio != "lanciato":
            return go.Risposta(self._invio, nota="rifiutato")
        return go.Risposta("lanciato", handle={"id": self.nome + "-1"})

    def stato(self, handle, ctx):
        self.chiamate.append("stato")
        s = self._stati.pop(0) if len(self._stati) > 1 else self._stati[0]
        return s, ""

    def annulla(self, handle, ctx):
        self.chiamate.append("annulla")
        return True, ""

    def scarica(self, handle, dest, ctx):
        self.chiamate.append("scarica")
        Path(dest).mkdir(parents=True, exist_ok=True)
        (Path(dest) / "out.txt").write_text("ok")
        return True, ""


def lavoro(**kw):
    base = dict(nome="prova", vram_gb=12, durata_min=30, kernel="k.py", cieco=False,
                motore=None, attesa_coda_min=0.0)
    base.update(kw)
    return go.Lavoro(**base)


class Interfaccia(Base):
    def test_ogni_adattatore_ha_la_stessa_interfaccia(self):
        for nome, m in go.motori_predefiniti().items():
            self.assertEqual(m.nome, nome)
            for f in ("invia", "stato", "scarica", "annulla", "configurato"):
                self.assertTrue(callable(getattr(m, f)), (nome, f))
            self.assertIsInstance(m.profilo, go.Profilo)
        self.assertEqual(set(go.motori_predefiniti()), {"kaggle", "zerogpu"})

    def test_nessun_motore_predefinito_chiede_la_carta(self):
        """Jfs 03/12/2026: niente motori che chiedono la carta di credito (Modal e Lightning tolti)."""
        for nome, m in go.motori_predefiniti().items():
            self.assertEqual(m.profilo.costo, 0, nome)
        self.assertEqual(go.PREFERENZA, ["kaggle", "zerogpu"])

    def test_zerogpu_non_lancia_niente(self):
        for nome in ("zerogpu",):
            m = go.motori_predefiniti()[nome]
            r = m.invia(lavoro(), {"dir": self.dir, "env": {}, "esegui": None})
            self.assertEqual(r.esito, "non_implementato", nome)


class KaggleComandi(Base):
    def _ctx(self, risposte):
        chiamate = []

        def esegui(cmd, **kw):
            chiamate.append(cmd)
            for chiave, ris in risposte.items():
                if chiave in cmd:
                    return ris
            return 0, ""
        return {"dir": self.dir, "env": {"KAGGLE_USERNAME": "utentefinto", "KAGGLE_API_TOKEN": SEGRETO},
                "esegui": esegui, "chiamate": chiamate}

    def test_invio_con_acceleratore_e_slug(self):
        k = self.dir / "kernel.py"
        k.write_text("print(1)\n")
        ctx = self._ctx({"push": (0, "Kernel version 1 successfully pushed")})
        r = go.motori_predefiniti()["kaggle"].invia(lavoro(kernel=str(k)), ctx)
        self.assertEqual(r.esito, "lanciato")
        self.assertEqual(r.handle["slug"], "utentefinto/rs-gpu-orchestra-prova")
        cmd = ctx["chiamate"][0]
        self.assertEqual(cmd[:3], ["kaggle", "kernels", "push"])
        self.assertIn("--accelerator", cmd)
        meta = json.loads((self.dir / "kaggle" / "kernel-metadata.json").read_text())
        self.assertTrue(meta["is_private"])

    def test_stato_e_classificazione(self):
        m = go.motori_predefiniti()["kaggle"]
        for testo, atteso in (('has status "KernelWorkerStatus.QUEUED"', "coda"),
                              ('status "RUNNING"', "in_corso"),
                              ('status "COMPLETE"', "completo"),
                              ("Maximum weekly GPU quota reached", "quota"),
                              ('status "ERROR"', "errore")):
            ctx = self._ctx({"status": (0, testo)})
            self.assertEqual(m.stato({"slug": "u/s"}, ctx)[0], atteso, testo)

    def test_annulla_e_scarica(self):
        m = go.motori_predefiniti()["kaggle"]
        ctx = self._ctx({})
        self.assertTrue(m.annulla({"slug": "u/s"}, ctx)[0])
        self.assertTrue(m.scarica({"slug": "u/s"}, self.dir / "u", ctx)[0])
        self.assertEqual(ctx["chiamate"][0][:3], ["kaggle", "kernels", "delete"])
        self.assertEqual(ctx["chiamate"][1][:3], ["kaggle", "kernels", "output"])

    def test_non_configurato_senza_token(self):
        ok, motivi = go.motori_predefiniti()["kaggle"].configurato({"PATH": "/usr/bin"})
        self.assertFalse(ok)
        self.assertTrue(any("KAGGLE" in m for m in motivi))


class Scheduler(Base):
    def setUp(self):
        super().setUp()
        self.quote = {}

    def test_filtra_per_vram(self):
        piccolo, grande = Finto("piccolo", vram=16), Finto("grande", vram=24, costo=1)
        sc = go.scegli(lavoro(vram_gb=20), [piccolo, grande], {}, {}, ora=1000.0)
        self.assertEqual([m.nome for m in sc.ordine], ["grande"])
        self.assertIn("VRAM", sc.scartati["piccolo"])

    def test_filtra_per_quota_residua(self):
        a, b = Finto("a", quota_min=10), Finto("b", quota_min=600)
        sc = go.scegli(lavoro(durata_min=30), [a, b], {}, {}, ora=1000.0)
        self.assertEqual([m.nome for m in sc.ordine], ["b"])
        self.assertIn("quota", sc.scartati["a"])

    def test_la_quota_usata_si_toglie_e_si_azzera_a_fine_periodo(self):
        a = Finto("a", quota_min=60)
        quote = {"a": {"usato_min": 50, "azzera_il": 2000.0}}
        self.assertEqual(go.scegli(lavoro(durata_min=30), [a], quote, {}, ora=1000.0).ordine, [])
        sc = go.scegli(lavoro(durata_min=30), [a], quote, {}, ora=3000.0)
        self.assertEqual([m.nome for m in sc.ordine], ["a"])

    def test_gratis_prima_del_pagamento_poi_coda_poi_preferenza(self):
        pagante = Finto("pagante", costo=1)
        lento = Finto("lento")
        veloce = Finto("veloce")
        coda = {"lento": 90.0, "veloce": 5.0}
        sc = go.scegli(lavoro(), [pagante, lento, veloce], {}, coda, ora=1000.0)
        self.assertEqual([m.nome for m in sc.ordine], ["veloce", "lento", "pagante"])

    def test_a_parita_vale_l_ordine_di_preferenza(self):
        a, b = Finto("a"), Finto("b")
        self.assertEqual([m.nome for m in go.scegli(lavoro(), [b, a], {}, {}, ora=1.0).ordine], ["b", "a"])

    def test_non_configurato_e_durata_massima(self):
        senza = Finto("senza", configurato=False)
        breve = Finto("breve", durata_max=1)
        buono = Finto("buono")
        sc = go.scegli(lavoro(durata_min=30), [senza, breve, buono], {}, {}, ora=1.0,
                       env={})
        self.assertEqual([m.nome for m in sc.ordine], ["buono"])
        self.assertIn("token", sc.scartati["senza"])
        self.assertIn("durata", sc.scartati["breve"])

    def test_motore_fisso_ignora_gli_altri(self):
        a, b = Finto("a"), Finto("b")
        sc = go.scegli(lavoro(motore="b"), [a, b], {}, {}, ora=1.0)
        self.assertEqual([m.nome for m in sc.ordine], ["b"])

    def test_motore_fisso_sconosciuto(self):
        with self.assertRaises(go.ErroreOrchestra):
            go.scegli(lavoro(motore="boh"), [Finto("a")], {}, {}, ora=1.0)


class Failover(Base):
    def lancia(self, motori, lav, stato=None):
        stato = stato if stato is not None else go.stato_vuoto()
        return go.esegui(lav, motori, stato, self.dir, env={}, dormi=self.dormi,
                         orologio=iter(range(0, 10 ** 6, 100)).__next__, intervallo_s=1)

    def test_passa_al_successivo_se_la_coda_e_troppo_lunga(self):
        lento = Finto("lento", stati=("coda",))
        buono = Finto("buono", stati=("in_corso",))
        stato = go.stato_vuoto()
        esito = self.lancia([lento, buono], lavoro(attesa_coda_min=0.5), stato)
        self.assertEqual(esito.codice, 0)
        self.assertEqual(esito.motore, "buono")
        self.assertIn("annulla", lento.chiamate)
        self.assertEqual([t["esito"] for t in stato["tentativi"]], ["coda_troppo_lunga", "in_corso"])
        self.assertTrue(stato["tentativi"][0]["annullato"])
        self.assertEqual(stato["job"]["motore"], "buono")

    def test_passa_al_successivo_su_errore_di_invio_e_su_quota(self):
        a = Finto("a", invio="quota")
        b = Finto("b", stati=("errore",))
        c = Finto("c", stati=("completo",))
        esito = self.lancia([a, b, c], lavoro())
        self.assertEqual(esito.motore, "c")
        self.assertNotIn("stato", a.chiamate)

    def test_nessun_motore_esce_2(self):
        esito = self.lancia([Finto("a", invio="errore")], lavoro())
        self.assertEqual(esito.codice, 2)
        self.assertIsNone(esito.motore)

    def test_una_sola_pubblicazione_per_motore(self):
        a = Finto("a")
        stato = go.stato_vuoto()
        self.lancia([a], lavoro(), stato)
        a2 = Finto("a")
        esito = self.lancia([a2], lavoro(), stato)
        self.assertEqual(esito.codice, 2)
        self.assertEqual(a2.chiamate, [])
        self.assertEqual(stato["tentativi"][-1]["esito"], "gia_pubblicato")

    def test_la_quota_stimata_si_scala_al_lancio(self):
        a = Finto("a")
        stato = go.stato_vuoto()
        self.lancia([a], lavoro(durata_min=30), stato)
        self.assertEqual(stato["quote"]["a"]["usato_min"], 30)

    def test_la_coda_osservata_resta_per_la_scelta_successiva(self):
        lento = Finto("lento", stati=("coda",))
        buono = Finto("buono")
        stato = go.stato_vuoto()
        self.lancia([lento, buono], lavoro(attesa_coda_min=0.5), stato)
        self.assertIn("lento", stato["coda_osservata_min"])

    def test_scarica_dal_motore_che_ha_lanciato(self):
        a = Finto("a", stati=("completo",))
        stato = go.stato_vuoto()
        self.lancia([a], lavoro(), stato)
        ok, dest = go.scarica(stato, {"a": a}, self.dir, env={}, dormi=self.dormi, attendi_min=0, intervallo_s=1)
        self.assertTrue(ok)
        self.assertTrue((Path(dest) / "out.txt").exists())
        self.assertEqual(stato["job"]["esito"], "scaricato")


class ConfrontoCieco(Base):
    def test_cieco_senza_motore_e_rifiutato(self):
        with self.assertRaises(go.ErroreOrchestra) as c:
            go.convalida_lavoro(lavoro(cieco=True, motore=None))
        self.assertIn("--motore", str(c.exception))

    def test_cieco_con_motore_non_ripiega(self):
        fisso = Finto("fisso", invio="errore")
        altro = Finto("altro")
        stato = go.stato_vuoto()
        esito = go.esegui(lavoro(cieco=True, motore="fisso"), [fisso, altro], stato, self.dir, env={},
                          dormi=self.dormi, orologio=iter(range(0, 10 ** 6, 100)).__next__, intervallo_s=1)
        self.assertEqual(esito.codice, 2)
        self.assertEqual(altro.chiamate, [])

    def test_cli_cieco_senza_motore_esce_2(self):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            codice = go.main(["--dir", str(self.dir), "lancia", "--cieco", "--kernel", "k.py"])
        self.assertEqual(codice, 2)
        self.assertIn("--motore", out.getvalue() + err.getvalue())


class Segreti(Base):
    def test_il_file_dei_token_si_legge(self):
        p = self.dir / "token.env"
        p.write_text(f"# commento\nKAGGLE_API_TOKEN={SEGRETO}\nKAGGLE_USERNAME=utentefinto\nALTRO=x\n")
        p.chmod(0o600)
        env = go.carica_token(p, radice_repo=ROOT)
        self.assertEqual(env["KAGGLE_API_TOKEN"], SEGRETO)
        self.assertNotIn("ALTRO", env)

    def test_permessi_larghi_rifiutati(self):
        p = self.dir / "token.env"
        p.write_text(f"KAGGLE_API_TOKEN={SEGRETO}\n")
        p.chmod(0o644)
        with self.assertRaises(go.ErroreOrchestra) as c:
            go.carica_token(p, radice_repo=ROOT)
        self.assertIn("0600", str(c.exception))
        self.assertNotIn(SEGRETO, str(c.exception))

    def test_file_dentro_il_repo_rifiutato(self):
        p = ROOT / "scripts" / "tests" / "_tmp_token_gpu.env"
        try:
            p.write_text(f"KAGGLE_API_TOKEN={SEGRETO}\n")
            p.chmod(0o600)
            with self.assertRaises(go.ErroreOrchestra):
                go.carica_token(p, radice_repo=ROOT)
        finally:
            p.unlink(missing_ok=True)

    def test_file_assente_non_e_un_errore(self):
        self.assertEqual(go.carica_token(self.dir / "non-c-e.env", radice_repo=ROOT), {})

    def test_cartella_di_stato_dentro_il_repo_rifiutata(self):
        with self.assertRaises(go.ErroreOrchestra):
            go.cartella_stato(str(ROOT / "plans"), radice_repo=ROOT)

    def test_ripulisci_toglie_i_valori(self):
        self.assertNotIn(SEGRETO, go.ripulisci(f"errore con {SEGRETO} dentro", [SEGRETO]))

    def test_stato_e_uscite_non_contengono_il_token(self):
        tok = self.dir / "t.env"
        tok.write_text(f"KAGGLE_API_TOKEN={SEGRETO}\nKAGGLE_USERNAME=utentefinto\n")
        tok.chmod(0o600)
        out = io.StringIO()
        with contextlib.redirect_stdout(out), mock.patch.dict(os.environ, {"RS_GPU_TOKEN_FILE": str(tok)}):
            go.main(["--dir", str(self.dir / "s"), "stato"])
        self.assertNotIn(SEGRETO, out.getvalue())
        self.assertIn("KAGGLE_API_TOKEN: presente", out.getvalue())
        for f in (self.dir / "s").glob("*"):
            self.assertNotIn(SEGRETO, f.read_text())


class Controllo(Base):
    PAGINA_A = """<html><body><p>Starter: $30 / month free credits</p>
    <p>Welcome to our site</p><p>10 GPU concurrency</p></body></html>"""
    PAGINA_B = """<html><body><p>Starter: $20 / month free credits</p>
    <p>Welcome to our site</p><p>10 GPU concurrency</p></body></html>"""

    def fonti(self):
        return [go.Fonte(id="kaggle-quote", motore="kaggle", url="https://esempio.invalid/prezzi", tipo="pagina"),
                go.Fonte(id="skypilot-release", motore=None, url="https://esempio.invalid/release", tipo="release"),
                go.Fonte(id="gpufinder", motore=None, url="https://esempio.invalid/api", tipo="catalogo",
                         cautela="API pubblica, affidabilita e licenza dei dati da verificare")]

    def fetch(self, pagine):
        def f(url):
            if url not in pagine:
                raise OSError("irraggiungibile")
            return pagine[url]
        return f

    def test_la_prima_lettura_e_una_base_senza_proposte(self):
        rapp = go.controllo_settimanale(self.fonti(), self.fetch({"https://esempio.invalid/prezzi": self.PAGINA_A,
                                        "https://esempio.invalid/release": json.dumps({"tag_name": "v0.10.0"})}),
                                        {}, oggi="2026-12-07")
        self.assertEqual(rapp["proposte"], [])
        self.assertIn("kaggle-quote", rapp["osservazioni"])
        self.assertEqual(rapp["osservazioni"]["skypilot-release"]["versione"], "v0.10.0")

    def test_un_cambio_di_quota_diventa_una_proposta_su_card(self):
        prima = go.controllo_settimanale(self.fonti(), self.fetch({"https://esempio.invalid/prezzi": self.PAGINA_A,
                                         "https://esempio.invalid/release": json.dumps({"tag_name": "v0.10.0"})}),
                                         {}, oggi="2026-11-30")["osservazioni"]
        dopo = go.controllo_settimanale(self.fonti(), self.fetch({"https://esempio.invalid/prezzi": self.PAGINA_B,
                                        "https://esempio.invalid/release": json.dumps({"tag_name": "v0.11.0"})}),
                                        prima, oggi="2026-12-07")
        tipi = {p["fonte"]: p for p in dopo["proposte"]}
        self.assertIn("kaggle-quote", tipi)
        self.assertIn("$20", " ".join(tipi["kaggle-quote"]["aggiunte"]))
        self.assertIn("$30", " ".join(tipi["kaggle-quote"]["rimosse"]))
        self.assertIn("skypilot-release", tipi)
        for p in dopo["proposte"]:
            self.assertEqual(p["azione"], "card")

    def test_senza_cambi_nessuna_proposta(self):
        pag = {"https://esempio.invalid/prezzi": self.PAGINA_A,
               "https://esempio.invalid/release": json.dumps({"tag_name": "v0.10.0"})}
        prima = go.controllo_settimanale(self.fonti(), self.fetch(pag), {}, oggi="a")["osservazioni"]
        dopo = go.controllo_settimanale(self.fonti(), self.fetch(pag), prima, oggi="b")
        self.assertEqual(dopo["proposte"], [])

    def test_fonte_irraggiungibile_e_detta_non_letta(self):
        rapp = go.controllo_settimanale(self.fonti(), self.fetch({}), {}, oggi="a")
        self.assertEqual(set(rapp["non_lette"]), {"kaggle-quote", "skypilot-release"})
        self.assertIn("gpufinder", rapp["saltate"])

    def test_il_catalogo_con_cautela_e_letto_solo_su_richiesta(self):
        pag = {"https://esempio.invalid/prezzi": self.PAGINA_A,
               "https://esempio.invalid/api": json.dumps([{"gpu": "T4", "prezzo": 0.3}])}
        senza = go.controllo_settimanale(self.fonti(), self.fetch(pag), {}, oggi="a")
        self.assertIn("gpufinder", senza["saltate"])
        con = go.controllo_settimanale(self.fonti(), self.fetch(pag), {}, oggi="a", con_cautela=True)
        self.assertIn("gpufinder", con["osservazioni"])
        self.assertIn("verificare", con["osservazioni"]["gpufinder"]["cautela"])

    def test_non_cambia_niente(self):
        stato = go.stato_vuoto()
        copia = json.dumps(stato, sort_keys=True)
        go.controllo_settimanale(self.fonti(), self.fetch({"https://esempio.invalid/prezzi": self.PAGINA_B}),
                                 {"kaggle-quote": {"righe": []}}, oggi="a")
        self.assertEqual(json.dumps(stato, sort_keys=True), copia)

    def test_cli_senza_salva_non_scrive_il_file_delle_osservazioni(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), mock.patch.object(go, "scarica_testo", self.fetch({})):
            codice = go.main(["--dir", str(self.dir / "s"), "controllo-settimanale"])
        self.assertIn(codice, (0, 1))
        self.assertFalse((self.dir / "s" / "stato.json").exists())

    def test_cli_con_salva_scrive_solo_le_osservazioni(self):
        pag = {u: self.PAGINA_A for u in go.FONTI_URL}
        pag.update({u: json.dumps({"tag_name": "v1"}) for u in go.FONTI_URL if "skypilot" in u})
        with contextlib.redirect_stdout(io.StringIO()), mock.patch.object(go, "scarica_testo", self.fetch(pag)):
            go.main(["--dir", str(self.dir / "s"), "controllo-settimanale", "--salva"])
        st = json.loads((self.dir / "s" / "stato.json").read_text())
        self.assertTrue(st["osservazioni"])
        self.assertEqual(st["tentativi"], [])
        self.assertEqual(st["job"]["motore"], None)


class Cli(Base):
    def corri(self, *args, env=None):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
                mock.patch.dict(os.environ, env or {"RS_GPU_TOKEN_FILE": str(self.dir / "assente.env")}):
            codice = go.main(["--dir", str(self.dir / "s")] + list(args))
        return codice, out.getvalue() + err.getvalue()

    def test_scegli_senza_motori_configurati(self):
        codice, testo = self.corri("scegli", "--vram", "12", "--durata-min", "30")
        self.assertEqual(codice, 2)
        self.assertIn("kaggle", testo)

    def test_lancia_senza_motori_esce_2_e_rimanda_a_colab(self):
        k = self.dir / "k.py"
        k.write_text("print(1)\n")
        codice, testo = self.corri("lancia", "--kernel", str(k))
        self.assertEqual(codice, 2)
        self.assertIn("Colab", testo)

    def test_scarica_senza_lancio(self):
        codice, _ = self.corri("scarica")
        self.assertEqual(codice, 1)


if __name__ == "__main__":
    unittest.main()
