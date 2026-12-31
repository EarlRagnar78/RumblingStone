"""componenti: un master in due parti, STORIA e un file REGOLE per edizione.

La storia richiama le regole con `<!-- regole: id -->`; il file di regole le dà
nei blocchi di ADR-0074. La storia non porta numeri di sistema.
"""
from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import componenti as comp  # noqa: E402


def _b(nome, testo):
    return f"<!-- blocco: {nome} -->\n{testo}<!-- /blocco -->\n"


class TestLaComposizione(unittest.TestCase):

    def test_il_numero_entra_nella_cella_che_lo_usa(self):
        md, errori = comp.componi("| la luce<!-- regole: s-l --> costa |\n", _b("s-l", "(CD 18)\n"))
        self.assertEqual((md, errori), ("| la luce (CD 18) costa |\n", []))

    def test_punteggiatura_senza_spazio_e_blocco_vuoto_in_linea(self):
        md, errori = comp.componi("caduto<!-- regole: s-a -->.<!-- regole: s-b -->\n",
                                  _b("s-a", ": 97 pf\n") + _b("s-b", ""))
        self.assertEqual((md, errori), ("caduto: 97 pf.\n", []))

    def test_su_riga_sua_resta_un_capoverso_in_linea_diventa_una_riga(self):
        regole = _b("s-a", "uno\ndue\n") + _b("s-b", "tre\nquattro\n")
        md, errori = comp.componi("<!-- regole: s-a -->\n| x<!-- regole: s-b --> |\n", regole)
        self.assertEqual((md, errori), ("uno\ndue\n| x tre quattro |\n", []))

    def test_slot_senza_blocco(self):
        _, errori = comp.componi("a<!-- regole: s-a -->\n", "")
        self.assertEqual(errori, ["slot senza regola: s-a"])

    def test_slot_su_riga_sua_con_blocco_vuoto(self):
        _, errori = comp.componi("<!-- regole: s-a -->\n", _b("s-a", ""))
        self.assertEqual(errori, ["slot senza regola: s-a"])

    def test_blocco_non_usato_id_doppio_richiamo_doppio(self):
        storia = "a<!-- regole: s-a --> b<!-- regole: s-a -->\n"
        regole = _b("s-a", "x\n") + _b("s-a", "y\n") + _b("s-z", "z\n")
        _, errori = comp.componi(storia, regole)
        self.assertEqual(errori, ["id doppio nelle regole: s-a", "richiamo doppio nella storia: s-a",
                                  "regola senza richiamo: s-z"])

    def test_barra_in_una_cella(self):
        _, errori = comp.componi("| a<!-- regole: s-a --> |\n", _b("s-a", "x | y\n"))
        self.assertEqual(errori, ["barra in una cella: s-a"])

    def test_le_schede_vanno_in_appendice_in_ordine_di_numero(self):
        regole = _b("a10-c", "dieci\n") + _b("a4-g", "quattro\n")
        md, errori = comp.componi("fine\n\n---\n", regole, appendice=True)
        self.assertEqual(errori, [])
        self.assertIn("## APPENDICE A", md)
        self.assertLess(md.index("quattro"), md.index("dieci"))
        self.assertNotIn("quattro", comp.componi("fine\n", regole)[0])


class TestINumeriDiSistema(unittest.TestCase):

    def test_sono_segnalati(self):
        for riga in ("Volontà CD 18", "**CD** 15", "DC 20", "CA 24", "**97** pf", "pf: 61", "GS 15",
                     "EL 16,4", "APL+4", "tira 13d6", "un d20", "+2 a colpire", "−2 a colpire",
                     "+5 al tiro", "+2 ai TS", "Riflessi +2", "arco +15/+10/+5", "+4 sui tiri salvezza",
                     "attacco **+17**"):
            with self.subTest(riga=riga):
                self.assertEqual([n for n, _, _ in comp.numeri_di_sistema(f"x\n{riga}\n")], [2])

    def test_i_fatti_di_scena_passano(self):
        for riga in ("la volta a 40 m", "entro 6 m", "al round 12", "il 2026-10-19", "+2 al morale",
                     "l'orda −3", "(A.4), §10", "10 guardie", "5 PG", "metà dei pf",
                     "<!-- regole: s7-el3 -->", "ARC08-DEF-2"):
            with self.subTest(riga=riga):
                self.assertEqual(comp.numeri_di_sistema(riga), [])

    def test_l_apparato_non_va_in_stampa_e_non_si_guarda(self):
        testo = "<!-- apparato -->\n> CD 18\n<!-- /apparato -->\nCD 12\n"
        self.assertEqual([n for n, _, _ in comp.numeri_di_sistema(testo)], [4])


class TestIlControlloDelleStorie(unittest.TestCase):

    def setUp(self):
        self._d = tempfile.TemporaryDirectory()
        self.addCleanup(self._d.cleanup)
        self.d = Path(self._d.name)

    def scrivi(self, nome, testo):
        p = self.d / nome
        p.write_text(testo, encoding="utf-8")
        return p

    def lancia(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            codice = comp.main([str(a) for a in argv])
        return codice, out.getvalue()

    def test_storia_pulita_e_ogni_edizione_completa(self):
        s = self.scrivi("X-STORIA.md", "a<!-- regole: s-a -->\n")
        self.scrivi("X-REGOLE-dnd35.md", _b("s-a", "(CD 1)\n"))
        self.scrivi("X-REGOLE-pf1e.md", _b("s-a", ""))
        self.assertEqual(self.lancia("--storie", s)[0], 0)

    def test_slot_mancante_in_una_sola_edizione(self):
        s = self.scrivi("X-STORIA.md", "a<!-- regole: s-a -->\n")
        self.scrivi("X-REGOLE-dnd35.md", _b("s-a", "y\n"))
        self.scrivi("X-REGOLE-pf1e.md", "")
        codice, out = self.lancia("--storie", s)
        self.assertEqual(codice, 1)
        self.assertIn("X-REGOLE-pf1e.md: slot senza regola: s-a", out)
        self.assertNotIn("X-REGOLE-dnd35.md", out)

    def test_numero_nella_storia_con_file_e_riga(self):
        s = self.scrivi("X-STORIA.md", "uno\nCD 18\n")
        self.scrivi("X-REGOLE-dnd35.md", "")
        codice, out = self.lancia("--storie", s)
        self.assertEqual(codice, 1)
        self.assertIn("X-STORIA.md:2", out)

    def test_storia_senza_regole(self):
        s = self.scrivi("X-STORIA.md", "uno\n")
        self.assertEqual(self.lancia("--storie", s)[0], 1)

    def test_componi_scrive_e_non_scrive_se_manca_un_blocco(self):
        s = self.scrivi("X-STORIA.md", "a<!-- regole: s-a -->\n")
        r = self.scrivi("X-REGOLE-dnd35.md", _b("s-a", "b\n"))
        u = self.d / "volume.md"
        self.assertEqual(self.lancia("--componi", s, "--regole", r, "-o", u)[0], 0)
        self.assertEqual(u.read_text(encoding="utf-8"), "a b\n")
        u.unlink()
        r.write_text("", encoding="utf-8")
        self.assertEqual(self.lancia("--componi", s, "--regole", r, "-o", u)[0], 1)
        self.assertFalse(u.exists())


if __name__ == "__main__":
    unittest.main()
