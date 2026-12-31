"""R-161: script che i test non facevano girare davvero (coverage < 40% il 2026-12-05).

Ognuno parte come sottoprocesso con i suoi argomenti veri, su dati sintetici o
del repo, e scrive solo in una cartella temporanea. Misura prima: plans/copertura-ci-misura.json.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1]
RADICE = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))
MANIFEST = (RADICE / "07_il Portale Della Forgia Eterna" / "homebrew" / "sessione-notte-e-alba"
            / "ARC07-NOTTE-E-ALBA-GIOCATORI.manifest.json")


def lancia(script, *args):
    return subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)],
                          cwd=RADICE, capture_output=True, text=True, timeout=120)


class TestImportWatabou(unittest.TestCase):
    def test_un_dungeon_diventa_una_griglia(self):
        with tempfile.TemporaryDirectory() as d:
            src, out = Path(d) / "d.json", Path(d) / "mappa.md"
            src.write_text(json.dumps({"title": "Prova", "rects": [
                {"x": 0, "y": 0, "w": 4, "h": 3}, {"x": 4, "y": 1, "w": 3, "h": 1}],
                "doors": [{"x": 4, "y": 1}], "notes": [{"ref": "1", "text": "Sala", "pos": {"x": 1, "y": 1}}]}))
            r = lancia("import_watabou.py", src, "-o", out)
            self.assertEqual(r.returncode, 0, r.stderr)
            testo = out.read_text(encoding="utf-8")
            self.assertIn("⬜", testo)
            self.assertIn("Sala", testo)

    def test_senza_rects_e_un_errore(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "d.json"
            src.write_text("{}")
            self.assertNotEqual(lancia("import_watabou.py", src, "-o", Path(d) / "m.md").returncode, 0)


class TestExportBookletPdf(unittest.TestCase):
    def test_elenca_le_schede_senza_browser(self):
        r = lancia("export_booklet_pdf.py", "--list", MANIFEST)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("c1", r.stdout)


class TestVariantiStampa(unittest.TestCase):
    def test_interlinea_misura_il_corpo_del_volume_non_la_prima_pagina(self):
        # Il colophon in corpo minore apriva il volume, e la misura dava lo
        # stesso numero a ogni variante (fascicolo cieco del 15/12).
        import pymupdf
        import varianti_stampa as V
        riga = "Una riga di corpo abbastanza lunga da contare per la misura."
        with tempfile.TemporaryDirectory() as d:
            doc = pymupdf.open()
            pagina = doc.new_page()
            for i in range(6):
                pagina.insert_text((50, 80 + i * 10), riga, fontsize=8)
            for _ in range(3):
                pagina = doc.new_page()
                for i in range(30):
                    pagina.insert_text((50, 80 + i * 13), riga, fontsize=10)
            pdf = Path(d) / "v.pdf"
            doc.save(pdf)
            self.assertAlmostEqual(V.interlinea(pdf), 1.3, places=2)

    def test_fascicolo_senza_coppie_non_cade(self):
        import varianti_stampa as V
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "CIECO.pdf"
            self.assertEqual(V.fascicolo_cieco([], out, 1), {})
            self.assertFalse(out.exists())  # niente PDF a zero pagine

    def test_un_cieco_di_prima_non_sopravvive_a_un_fascicolo_vuoto(self):
        import varianti_stampa as V
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "CIECO.pdf"
            out.write_bytes(b"%PDF-vecchio")
            V.fascicolo_cieco([], out, 1)
            self.assertFalse(out.exists())

    def _main_con(self, coppie, chiave, vecchio=False, ritrovata=True):
        """main() con la compilazione e il campione finti: prova solo l'esito."""
        import varianti_stampa as V
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "out"
            misura = {"pagine": 10, "interlinea": 1.3, "testi_sotto_minimo": 0, "fuori_margine": 0,
                      "schede_spezzate": 0, "font_non_incorporati": 0, "rimandi_sbagliati": 0,
                      "pagine_leggi": [1]}

            def finta(mp, nome, valori, cartella):
                (cartella / f"{nome}.json").write_text(json.dumps(misura), encoding="utf-8")
                return cartella / f"{nome}.pdf"
            if vecchio:
                out.mkdir()
                (out / "CIECO.pdf").write_bytes(b"%PDF-vecchio")
            with mock.patch.object(V, "compila_variante", finta), \
                    mock.patch.object(V, "pagine_campione", return_value=coppie), \
                    mock.patch.object(V, "pagina_con", return_value=0 if ritrovata else None), \
                    mock.patch.object(V, "fascicolo_cieco", return_value=chiave) as fc:
                fc.side_effect = lambda c, o, s: (o.unlink(missing_ok=True), chiave)[1]
                rc = V.main([str(Path(d) / "x.manifest.json"), "--out", str(out)])
            return rc, (out / "CIECO.pdf").exists()

    def test_nessuna_coppia_in_ingresso_non_e_un_errore(self):
        rc, esiste = self._main_con([], {})
        self.assertEqual(rc, 0)

    def test_coppie_fornite_e_nessuna_ritrovata_e_un_errore_e_toglie_il_vecchio(self):
        rc, esiste = self._main_con(["ancora di testo"], {}, vecchio=True)
        self.assertEqual(rc, 1)
        self.assertFalse(esiste)

    def test_ancora_che_non_si_ritrova_nella_variante_e_un_errore(self):
        # La variante ha mandato a capo la riga altrove: nessuna coppia, e non va
        # dato per buono come «nessuna variante tenuta».
        rc, _ = self._main_con(["ancora"], {}, ritrovata=False)
        self.assertEqual(rc, 1)

    def test_coppie_ritrovate_esce_zero(self):
        rc, _ = self._main_con(["ancora"], {"1": {"sinistra": "base", "destra": "x", "ancora": "a"}})
        self.assertEqual(rc, 0)


@pytest.mark.scrive_nel_repo
class TestHypeHomebrew(unittest.TestCase):
    """hype_homebrew rigenera sempre 00-CRONOLOGIA.hb.md nel repo: lo si ripristina."""

    def test_recap_in_veste_homebrewery(self):
        crono = RADICE / "campaign" / "recaps" / "homebrew" / "00-CRONOLOGIA.hb.md"
        copia = crono.read_bytes() if crono.exists() else None
        try:
            with tempfile.TemporaryDirectory() as d:
                out = Path(d) / "r.hb.md"
                r = lancia("hype_homebrew.py", "--recap", "campaign/recaps/recap-2026-05-05.md", "--out", out)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertGreater(len(out.read_text(encoding="utf-8")), 200)
        finally:
            if copia is not None:
                crono.write_bytes(copia)


if __name__ == "__main__":
    unittest.main()
