"""`dm.py mappa-dipinta`: la pipeline ibrida delle mappe dipinte, rifacibile (R-288, ADR-0186).

Si prova su pitture sintetiche piccole, generate qui: niente rete, niente Kaggle, niente GPU, nessuna
immagine dipinta nel repo. I passi che usano OpenCV saltano, dichiarandolo, se la libreria manca
(ADR-0037: sta in `requirements-dev.txt`, canale testing di ADR-0099).

Le tre cose che il sottocomando non deve mai fare, e che hanno un test a testa:

1. spingere su Kaggle senza `--lancia`;
2. spingere se l'ultima richiesta di QUALUNQUE kernel del progetto è di meno di quattro ore fa;
3. registrare un lancio che non è partito.

Solo `unittest`: la CI non installa pytest.
"""
from __future__ import annotations

import base64
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))

import mappa_dipinta as MD  # noqa: E402
import mappa_dipinta_passi as P  # noqa: E402

ESP = REPO / "plans" / "esperimenti" / "pipeline-ibride-layout-mappe-2026-12-18"
CONTRATTO_CORONA = REPO / "07_il Portale Della Forgia Eterna" / "Mappe" / "contratti-json" / "ARC07-STANZA-DELLA-CORONA.json"

HA_CV2 = importlib.util.find_spec("cv2") is not None
HA_NUMPY = importlib.util.find_spec("numpy") is not None
HA_PIL = importlib.util.find_spec("PIL") is not None
HA_SKIMAGE = importlib.util.find_spec("skimage") is not None
SERVE_CV = unittest.skipUnless(HA_CV2 and HA_NUMPY and HA_PIL,
                               "opencv-python-headless, numpy o Pillow mancano (requirements-dev.txt): passi CPU saltati")

#: Contratto sintetico: 4 colonne per 5 righe, muro 🏰 in riga 0 e in colonna 3 (righe 1-2),
#: un oggetto in B3 (colonna 1, riga 2) e uno in C5 (colonna 2, riga 4).
CONTRATTO = {
    "map_size": [4, 5],
    "regions": [{"terrain": "🏰", "rect": [0, 0, 4, 1]}, {"terrain": "🏰", "rect": [3, 1, 1, 2]}],
    "structures": [{"type": "🚪", "at": [1, 0]}, {"type": "🪑", "at": [1, 2]}],
    "units": [{"token": "👑", "at": [2, 4]}],
}


def _ora(h: float = 0.0) -> datetime:
    return datetime(2026, 12, 21, 12, 0, tzinfo=timezone.utc) + timedelta(hours=h)


def _iso(d: datetime) -> str:
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


def _scrivi_registro(path: Path, righe: list[dict]) -> None:
    path.write_text("".join(json.dumps(r) + "\n" for r in righe), encoding="utf-8")


def _pittura(w=160, h=200, seme=1):
    import numpy as np
    rng = np.random.default_rng(seme)
    im = rng.integers(60, 200, size=(h, w, 3), dtype=np.uint8)
    return im


class TestParametri(unittest.TestCase):
    def test_il_json_ha_le_chiavi_che_la_pipeline_legge(self):
        p = MD.standard()
        for chiave in ("pittura", "ingresso", "colore", "muri", "contrasto", "strati", "misure"):
            self.assertIn(chiave, p)
        self.assertEqual(p["pittura"]["intervallo_ore_fra_richieste"], 4)
        self.assertEqual(p["colore"], {"modo": "locale", "sigma_px": 6.0})
        self.assertEqual(p["contrasto"]["modo"], "forte")
        self.assertEqual(p["strati"]["stile"], "marcata")
        self.assertEqual(len(p["misure"]["riferimento_ap"]), 5)

    def test_il_nome_del_file_di_uscita_si_compone_dai_parametri(self):
        self.assertEqual(MD.nome_uscita(MD.standard()), "corona-b-s0.6-seme0.png")

    def test_i_kernel_del_flusso_esistono_e_dichiarano_il_loro_id(self):
        for k in ("kernel_dettaglio", "kernel_colore"):
            cartella = MD.cartella_kernel(MD.standard(), k)
            meta = json.loads((cartella / "kernel-metadata.json").read_text(encoding="utf-8"))
            self.assertIn("/", meta["id"])


class TestRegolaQuattroOre(unittest.TestCase):
    def test_registro_vuoto_si_puo(self):
        r = MD.regola_intervallo([], _ora(), ore=4)
        self.assertTrue(r["si_puo"])
        self.assertIsNone(r["ultimo"])

    def test_tre_ore_fa_non_si_puo_e_dice_quando(self):
        ev = [{"t": _iso(_ora(-3)), "slug": "a/b", "ev": "lancio"}]
        r = MD.regola_intervallo(ev, _ora(), ore=4)
        self.assertFalse(r["si_puo"])
        self.assertEqual(r["prossimo"], _iso(_ora(1)))
        self.assertEqual(r["ultimo"]["slug"], "a/b")

    def test_quattro_ore_e_un_minuto_si_puo(self):
        ev = [{"t": _iso(_ora(-4) - timedelta(minutes=1)), "slug": "a/b", "ev": "lancio"}]
        self.assertTrue(MD.regola_intervallo(ev, _ora(), ore=4)["si_puo"])

    def test_vale_per_tutto_il_progetto_non_per_kernel(self):
        ev = [{"t": _iso(_ora(-1)), "slug": "altro/kernel", "ev": "lancio"}]
        self.assertFalse(MD.regola_intervallo(ev, _ora(), ore=4)["si_puo"])

    def test_gli_stati_e_le_esecuzioni_non_sono_richieste(self):
        ev = [{"t": _iso(_ora(-1)), "slug": "a/b", "ev": "stato", "stato": "in_corso"},
              {"t": _iso(_ora(-1)), "slug": "a/b", "ev": "esecuzione", "inizio": _iso(_ora(-2)), "fine": _iso(_ora(-1))}]
        self.assertTrue(MD.regola_intervallo(ev, _ora(), ore=4)["si_puo"])

    def test_conta_l_ultimo_lancio_non_il_primo(self):
        ev = [{"t": _iso(_ora(-30)), "slug": "a/b", "ev": "lancio"}, {"t": _iso(_ora(-2)), "slug": "c/d", "ev": "lancio"}]
        self.assertFalse(MD.regola_intervallo(ev, _ora(), ore=4)["si_puo"])


class TestPittura(unittest.TestCase):
    """`pittura`: stampa il comando, e spinge solo con `--lancia` e a regola rispettata."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.reg = Path(self._tmp.name) / "kaggle-attesa.jsonl"
        self.chiamate: list[list[str]] = []
        self.addCleanup(self._tmp.cleanup)

    def _esegui(self, rc=0):
        def f(cmd):
            self.chiamate.append(list(cmd))
            return rc, "Kernel version 1 successfully pushed"
        return f

    def _pittura(self, **kw):
        out = io.StringIO()
        rc = MD.pittura(MD.standard(), kernel="v5", registro=self.reg, adesso=_ora(), esegui=self._esegui(kw.pop("rc", 0)),
                        scrivi_riga=lambda s: out.write(s + "\n"), **kw)
        return rc, out.getvalue()

    def test_senza_lancia_non_spinge_mai_e_stampa_il_comando(self):
        rc, testo = self._pittura(lancia=False)
        self.assertEqual(self.chiamate, [])
        self.assertEqual(rc, 0)
        self.assertIn("kaggle kernels push -p", testo)
        self.assertIn("v5-1024", testo)
        self.assertFalse(self.reg.exists())

    def test_senza_lancia_dice_anche_se_la_regola_e_rispettata(self):
        _scrivi_registro(self.reg, [{"t": _iso(_ora(-1)), "slug": "x/y", "ev": "lancio"}])
        rc, testo = self._pittura(lancia=False)
        self.assertEqual(self.chiamate, [])
        self.assertIn("non prima di", testo)

    def test_con_lancia_e_regola_rotta_non_spinge_e_non_registra(self):
        _scrivi_registro(self.reg, [{"t": _iso(_ora(-1)), "slug": "x/y", "ev": "lancio"}])
        antes = self.reg.read_text(encoding="utf-8")
        rc, testo = self._pittura(lancia=True)
        self.assertEqual(self.chiamate, [])
        self.assertNotEqual(rc, 0)
        self.assertEqual(self.reg.read_text(encoding="utf-8"), antes)
        self.assertIn("4 ore", testo)

    def test_con_lancia_e_regola_rispettata_spinge_e_registra_il_lancio(self):
        rc, testo = self._pittura(lancia=True)
        self.assertEqual(rc, 0)
        self.assertEqual(len(self.chiamate), 1)
        self.assertEqual(self.chiamate[0][:3], ["kaggle", "kernels", "push"])
        self.assertTrue(self.chiamate[0][-1].endswith("kaggle/v5-1024"))
        eventi = [json.loads(r) for r in self.reg.read_text(encoding="utf-8").splitlines()]
        self.assertEqual([e["ev"] for e in eventi], ["lancio"])
        self.assertEqual(eventi[0]["slug"], "gianfrancosamuele/rs-r288-p4")
        self.assertIn("kaggle kernels output", testo)

    def test_se_il_push_fallisce_non_si_registra(self):
        rc, _ = self._pittura(lancia=True, rc=1)
        self.assertNotEqual(rc, 0)
        self.assertFalse(self.reg.exists())

    def test_il_kernel_sconosciuto_e_un_errore(self):
        with self.assertRaises(ValueError):
            MD.pittura(MD.standard(), kernel="v9", registro=self.reg, adesso=_ora(), esegui=self._esegui(),
                       scrivi_riga=lambda s: None, lancia=False)


class TestCannyDelKernel(unittest.TestCase):
    @unittest.skipUnless(HA_NUMPY and HA_PIL, "numpy o Pillow mancano")
    def test_il_canny_incorporato_nel_kernel_si_legge_e_si_confronta(self):
        import numpy as np
        from PIL import Image
        c = (np.arange(64, dtype=np.uint8).reshape(8, 8) * 3).astype(np.uint8)
        buf = io.BytesIO()
        Image.fromarray(c).convert("RGB").save(buf, "PNG")
        testo = 'x = 1\nCANNY = "%s"\ny = 2\n' % base64.b64encode(buf.getvalue()).decode()
        letto = P.canny_incorporato(testo)
        self.assertTrue((letto == c).all())
        self.assertIsNone(P.canny_incorporato("niente qui"))

    def test_i_kernel_veri_portano_lo_stesso_canny(self):
        if not (HA_NUMPY and HA_PIL):
            self.skipTest("numpy o Pillow mancano")
        a = P.canny_incorporato((ESP / "kaggle" / "v3-1024" / "rs-r288-p4.py").read_text(encoding="utf-8"))
        b = P.canny_incorporato((ESP / "kaggle" / "v5-1024" / "rs-r288-p4.py").read_text(encoding="utf-8"))
        self.assertEqual(a.shape, (1328, 1024))
        self.assertTrue((a == b).all())


@SERVE_CV
class TestPassiCpu(unittest.TestCase):
    def test_celle_muro_dal_contratto(self):
        self.assertEqual(P.celle_muro(CONTRATTO, "🏰"),
                         {(0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (3, 2)})

    def test_canny_azzera_la_rosa_dei_venti_scalata(self):
        import numpy as np
        from PIL import Image
        pianta = Image.fromarray(np.where(np.indices((300, 300)).sum(0) % 2 == 0, 255, 0).astype("uint8")).convert("RGB")
        rit, can = P.canny_da_pianta(pianta, ritaglio=(0, 0, 300, 300), dimensione=(768, 992), soglie=(100, 200), sfocatura=3,
                                     rosa=(28, 142, 636, 760), base_rosa=(768, 992))
        self.assertEqual(rit.size, (768, 992))
        self.assertEqual(can.shape, (992, 768))
        self.assertEqual(int((np.asarray(can)[28:142, 636:760] > 0).sum()), 0)

    def test_trasferisci_colore_locale_tiene_la_luminosita_del_dettaglio(self):
        import cv2
        import numpy as np
        det, col = _pittura(seme=1), _pittura(seme=2)
        r = P.trasferisci_colore(det, col, "locale", 6.0)
        self.assertEqual(r.shape, det.shape)
        l_det = cv2.cvtColor(det, cv2.COLOR_BGR2LAB)[..., 0].astype(int)
        l_r = cv2.cvtColor(r, cv2.COLOR_BGR2LAB)[..., 0].astype(int)
        self.assertLessEqual(int(np.abs(l_det - l_r).mean()), 2)

    def test_trasferisci_colore_con_misure_diverse_e_un_errore(self):
        with self.assertRaises(ValueError):
            P.trasferisci_colore(_pittura(160, 200), _pittura(100, 100), "locale", 6.0)

    def test_trasferisci_colore_modo_sconosciuto(self):
        with self.assertRaises(ValueError):
            P.trasferisci_colore(_pittura(), _pittura(), "boh", 6.0)

    def test_composita_muri_prende_le_celle_muro_dall_altra_pittura(self):
        import numpy as np
        a, b = _pittura(seme=1), _pittura(seme=2)
        r = P.composita_muri(a, b, CONTRATTO, "🏰")
        h, w = a.shape[:2]
        self.assertTrue((r[: h // 5, :] == b[: h // 5, :]).all())        # riga 0: tutta muro
        self.assertTrue((r[h // 5 * 3:, :] == a[h // 5 * 3:, :]).all())  # righe 3-4: pavimento
        self.assertTrue((r[h // 5: h // 5 * 3, : w // 4 * 3] == a[h // 5: h // 5 * 3, : w // 4 * 3]).all())
        self.assertTrue((r[h // 5: h // 5 * 3, w // 4 * 3:] == b[h // 5: h // 5 * 3, w // 4 * 3:]).all())
        self.assertFalse(np.shares_memory(r, a))

    def test_post_contrasto_forte_e_deterministico_e_cambia_l_immagine(self):
        import numpy as np
        par = MD.standard()["contrasto"]
        im = _pittura()
        r1, r2 = P.post_contrasto(im, "forte", par), P.post_contrasto(im, "forte", par)
        self.assertTrue((r1 == r2).all())
        self.assertEqual(r1.shape, im.shape)
        self.assertGreater(int(np.abs(r1.astype(int) - im.astype(int)).mean()), 0)
        with self.assertRaises(ValueError):
            P.post_contrasto(im, "strano", par)

    def test_i_passi_sono_identici_a_quelli_dell_esperimento(self):
        """Il porting non cambia un pixel: stessi byte degli script di `plans/esperimenti/`."""
        import cv2
        import numpy as np
        par = MD.standard()
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            a, b = _pittura(seme=3), _pittura(seme=4)
            cv2.imwrite(str(d / "a.png"), a)
            cv2.imwrite(str(d / "b.png"), b)
            (d / "c.json").write_text(json.dumps(CONTRATTO), encoding="utf-8")

            def esperimento(script, *args):
                subprocess.run([sys.executable, str(ESP / script), *map(str, args)], check=True, capture_output=True, cwd=REPO)
            esperimento("trasferisci_colore.py", d / "a.png", d / "b.png", d / "loc.png", "locale", 6)
            esperimento("composita_muri.py", d / "loc.png", d / "b.png", d / "c.json", d / "comp.png")
            esperimento("post_contrasto_locale.py", d / "comp.png", d / "fin.png", "forte")
            loc = P.trasferisci_colore(a, b, "locale", 6.0)
            comp = P.composita_muri(loc, b, CONTRATTO, "🏰")
            fin = P.post_contrasto(comp, "forte", par["contrasto"])
            for nome, mio in (("loc", loc), ("comp", comp), ("fin", fin)):
                self.assertTrue((cv2.imread(str(d / (nome + ".png"))) == mio).all(), nome)
            self.assertIsInstance(fin, np.ndarray)


@SERVE_CV
class TestStrati(unittest.TestCase):
    def test_gli_strati_aggiungono_margini_e_non_toccano_la_pittura(self):
        import numpy as np
        par = MD.standard()["strati"]
        im = _pittura(768, 960, seme=5)      # 768 px: i tratti non si scalano (K = 1)
        out = P.strati(im, CONTRATTO, par, stile="marcata", chiavi_area=[])
        m = par["margine_px"]
        self.assertEqual(out.size[0], 768 + 2 * m)
        self.assertGreater(out.size[1], 960 + m)
        a = np.asarray(out.convert("RGB"))
        # il centro di una cella interna (colonna 1, riga 4, nord in alto) è ancora la pittura
        cx, cy = m + 192 + 96, m + 192 * 3 + 96
        self.assertTrue((a[cy, cx] == im[cy - m, cx - m][::-1]).all())
        # una linea di griglia interna è chiara (nucleo bianco-crema)
        gx = m + round(1 * (768 - 1) / 4)
        self.assertGreater(int(a[m + 70, gx].mean()), 200)

    def test_stile_sconosciuto(self):
        with self.assertRaises(ValueError):
            P.strati(_pittura(), CONTRATTO, MD.standard()["strati"], stile="boh", chiavi_area=[])

    def test_le_chiavi_dalla_stanza_della_corona_sono_nove(self):
        self.assertTrue(CONTRATTO_CORONA.is_file())
        ch = P.chiavi(json.loads(CONTRATTO_CORONA.read_text(encoding="utf-8")))
        self.assertEqual(len(ch), 9)
        self.assertEqual([c[0] for c in ch], list(range(1, 10)))


@SERVE_CV
class TestMisure(unittest.TestCase):
    def _con_oggetti(self, C=4, R=5, lato=96):
        import numpy as np
        rng = np.random.default_rng(0)
        im = np.full((R * lato, C * lato, 3), 120, dtype=np.uint8)
        im += rng.integers(0, 3, im.shape, dtype=np.uint8)
        for (x, y) in ((1, 2), (2, 4)):    # le celle oggetto: tessitura fitta e colore diverso
            blocco = rng.integers(0, 255, (lato - 20, lato - 20, 3), dtype=np.uint8)
            im[y * lato + 10: y * lato + lato - 10, x * lato + 10: x * lato + lato - 10] = blocco
        return im

    def test_il_gate_passa_sugli_oggetti_giusti_e_boccia_il_controllo(self):
        import cv2
        par = MD.standard()["misure"]["gate_oggetti"]
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "im.png"
            cv2.imwrite(str(f), self._con_oggetti())
            r = P.gate_oggetti(cv2.imread(str(f)), CONTRATTO, par, controllo=False)
            self.assertTrue(r["passa"], r)
            self.assertGreaterEqual(r["auc"], par["soglia_auc"])
            c = P.gate_oggetti(cv2.imread(str(f)), CONTRATTO, par, controllo=True)
            self.assertFalse(c["passa"], c)

    def test_muri_pavimento_conta_le_celle(self):
        r = P.muri_pavimento(self._con_oggetti(), CONTRATTO, "🏰", MD.standard()["misure"]["muri_pavimento"]["margine_relativo"])
        self.assertEqual((r["celle_muro"], r["celle_pavimento"]), (6, 14))
        self.assertIn("delta_luminosita", r)

    @unittest.skipUnless(HA_SKIMAGE, "scikit-image manca (requirements-dev.txt)")
    def test_misura_mappa_e_confronto_con_gli_intervalli_ap(self):
        m = P.misura_mappa(self._con_oggetti(), MD.standard()["misure"])
        for k in ("saturazione", "valore", "rms", "colori_90", "bordi", "otsu"):
            self.assertIn(k, m)
        c = P.confronta_intervalli(m, MD.standard()["misure"]["riferimento_ap"])
        self.assertEqual(set(c), {"saturazione", "valore", "rms", "colori_90", "bordi", "otsu"})
        self.assertEqual(c["rms"]["intervallo"], [0.166, 0.217])
        self.assertIn(c["rms"]["dentro"], (True, False))

    def test_confronto_intervalli_dentro_e_fuori(self):
        rif = {"a": {"rms": 0.2, "saturazione": 0.1, "valore": 0.5, "colori_90": 60, "bordi": 0.1, "otsu": 0.2},
               "b": {"rms": 0.3, "saturazione": 0.3, "valore": 0.6, "colori_90": 90, "bordi": 0.2, "otsu": 0.3}}
        m = {"rms": 0.25, "saturazione": 0.5, "valore": 0.55, "colori_90": 70, "bordi": 0.1, "otsu": 0.1}
        c = P.confronta_intervalli(m, rif)
        self.assertTrue(c["rms"]["dentro"])
        self.assertFalse(c["saturazione"]["dentro"])
        self.assertFalse(c["otsu"]["dentro"])
        self.assertTrue(c["bordi"]["dentro"])


class TestMancanzaDiLibreria(unittest.TestCase):
    def test_la_libreria_mancante_ha_un_messaggio_che_dice_cosa_fare(self):
        with self.assertRaises(P.LibreriaMancante) as cm:
            P.libreria("modulo_che_non_esiste_xyz", "pip install -r requirements-dev.txt")
        self.assertIn("requirements-dev.txt", str(cm.exception))


class TestCli(unittest.TestCase):
    def _lancia(self, *args, tramite_dm=False, registro=None):
        env = dict(os.environ)
        env["KAGGLE_ATTESA_REGISTRO"] = str(registro or "/nonexistent-dir-per-prova/kaggle.jsonl")
        script = [str(REPO / "scripts" / "dm.py"), "mappa-dipinta"] if tramite_dm else [str(REPO / "scripts" / "mappa_dipinta.py")]
        return subprocess.run([sys.executable, *script, *args], capture_output=True, text=True, cwd=REPO, env=env)

    def test_piano_elenca_i_passi_in_ordine_e_cio_che_non_fa(self):
        r = self._lancia("piano", tramite_dm=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        t = r.stdout
        ordine = [t.index(x) for x in ("prepara", "pittura", "colore", "muri", "contrasto", "strati", "misure")]
        self.assertEqual(ordine, sorted(ordine))
        self.assertIn("NON fa", t)
        self.assertIn("voto cieco", t)

    def test_pittura_da_dm_senza_lancia_non_spinge_e_non_scrive_il_registro(self):
        with tempfile.TemporaryDirectory() as d:
            reg = Path(d) / "k.jsonl"
            r = self._lancia("pittura", "--kernel", "v4", tramite_dm=True, registro=reg)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("kaggle kernels push -p", r.stdout)
            self.assertFalse(reg.exists())

    def test_azione_sconosciuta(self):
        r = self._lancia("boh")
        self.assertNotEqual(r.returncode, 0)

    @SERVE_CV
    def test_cpu_da_riga_di_comando_su_pitture_sintetiche(self):
        import cv2
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            cv2.imwrite(str(d / "v5.png"), _pittura(160, 200, seme=1))
            cv2.imwrite(str(d / "v3.png"), _pittura(160, 200, seme=2))
            (d / "c.json").write_text(json.dumps(CONTRATTO), encoding="utf-8")
            r = self._lancia("cpu", "--dettaglio", str(d / "v5.png"), "--colore", str(d / "v3.png"),
                             "--contratto", str(d / "c.json"), "--uscita", str(d / "out"))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            for nome in ("1-colore.png", "2-muri.png", "3-contrasto.png", "4-strati.png"):
                self.assertTrue((d / "out" / nome).is_file(), nome)

    @SERVE_CV
    def test_misure_salta_il_passo_ap_se_mancano_le_pagine_e_lo_dice(self):
        import cv2
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            cv2.imwrite(str(d / "p.png"), _pittura(384, 480, seme=1))
            (d / "c.json").write_text(json.dumps(CONTRATTO), encoding="utf-8")
            r = self._lancia("misure", "--pittura", str(d / "p.png"), "--contratto", str(d / "c.json"),
                             "--pagine-ap", str(d / "non-ci-sono"))
            self.assertIn("pagine AP non trovate", r.stdout)
            self.assertIn("gate_oggetti", r.stdout)
            self.assertIn("muri_pavimento", r.stdout)


if __name__ == "__main__":
    unittest.main()
