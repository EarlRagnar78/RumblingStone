"""R-352 · un blocco chiuso male non si porta via mezzo booklet.

Il caso vero: apertura `<!-- apparato -->` da sola sulla riga, chiusura con del
testo dopo. La regola dei blocchi la saltava e tagliava fino alla chiusura
isolata successiva: 55 pagine diventate 21, con tutti i controlli verdi.
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dmcore import testo  # noqa: E402

MISTA = ("# Scena\n<!-- apparato -->\nnota del repo\n<!-- /apparato --> La tenda misura 13 m.\n\n"
         "## La soglia\n\nIl fuoco.\n\n<!-- apparato -->\naltra nota\n<!-- /apparato -->\n\nFine.\n")


DIFETTOSI = [
    (MISTA, 4),
    ("a\n<!-- storico -->\nb\n", 2),                                      # mai chiuso
    ("a\n<!-- /apparato -->\n", 2),                                       # chiusura orfana
    ("<!-- apparato -->\n<!-- apparato -->\nx\n<!-- /apparato -->\n", 2),  # annidato
    ("a <!-- storico -->b\nc\n<!-- /storico -->\n", 3),                   # apre in riga, chiude sola
]
BUONI = [
    "a\n<!-- apparato -->\nx\n<!-- /apparato -->\nb\n",
    "a<!-- storico --> v1\nv2 <!-- /storico -->.\n",
    "> <!-- storico -->v1<!-- /storico -->\n",
    "La marca `<!-- apparato -->` si cita.\n",
    "<!-- storico -->\n<!-- apparato -->\nx\n<!-- /apparato -->\n<!-- /storico -->\n",
]


class TestBlocchiNonChiusi(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.dir = Path(d.name)
        (self.dir / "m.md").write_text(MISTA, encoding="utf-8")

    def test_il_taglio_si_ferma_alla_prima_chiusura(self):
        for nome in ("apparato", "storico", "consegna"):
            with self.subTest(nome):
                out = testo.togli_storico(MISTA.replace("apparato", nome))
                for resta in ("La tenda misura", "## La soglia", "Il fuoco."):
                    self.assertIn(resta, out)
                self.assertNotIn("nota del repo", out)
                self.assertNotIn("altra nota", out)

    def test_marca_citata_non_taglia_e_non_chiude(self):
        md = ("<!-- apparato -->\nchiude con `<!-- /apparato -->` sulla riga\nSEGRETO DM\n"
              "<!-- /apparato -->\nfine")
        self.assertEqual(testo.togli_storico(md), "fine")
        self.assertEqual(testo.difetti_blocchi(md), [])

    def test_marca_citata_non_apre(self):
        md = ("La marca `<!-- storico -->` si cita.\n\nQuesto paragrafo resta.\n\n"
              "<!-- storico -->\nvia\n<!-- /storico -->\nFine.\n")
        out = testo.togli_storico(md)
        for resta in ("`<!-- storico -->` si cita.", "Questo paragrafo resta.", "Fine."):
            self.assertIn(resta, out)
        self.assertNotIn("via", out)
        self.assertEqual(testo.difetti_blocchi(md), [])
        in_linea = md.replace("<!-- storico -->\nvia\n<!-- /storico -->", "A <!-- storico -->via <!-- /storico -->B.")
        out = testo.togli_storico(in_linea)
        self.assertIn("Questo paragrafo resta.", out)
        self.assertIn("A B.", out)
        self.assertEqual(testo.difetti_blocchi(in_linea), [])

    def test_marca_dentro_un_codice_in_linea_piu_lungo(self):
        md = "Si scrive `<!-- storico: riga -->` o ``<!-- apparato --> x <!-- /apparato -->``.\n"
        self.assertEqual(testo.togli_storico(md), md)

    def test_codice_in_linea_a_capo(self):
        md = "Vedi `git show\nX` e le parti fra `<!-- storico -->` e `<!-- apparato -->`.\n"
        self.assertEqual(testo.difetti_blocchi(md), [])
        # un apice spaiato non nasconde la marca sola della riga dopo
        md = "Un apice ` spaiato\n<!-- apparato -->\nSEGRETO `x`\n<!-- /apparato -->\nfine\n"
        self.assertNotIn("SEGRETO", testo.togli_storico(md))

    def test_blocchi_incrociati(self):
        md = ("<!-- storico -->\n<!-- apparato -->\nx\n<!-- /storico -->\n"
              "<!-- /apparato -->\n")
        self.assertIn(4, [n for n, d in testo.difetti_blocchi(md) if "incroci" in d])

    def test_titolo_seguito_da_una_marca_con_il_punto(self):
        for marca in ("[CANONE — DM 2026-07-31]", "(ADR-0007)"):
            with self.subTest(marca):
                self.assertEqual(testo.difetti_blocchi(f"## La soglia\n{marca}. Testo.\n"), [])

    def test_difetti_con_la_riga(self):
        for md, riga in DIFETTOSI:
            with self.subTest(md=md):
                self.assertIn(riga, [n for n, _ in testo.difetti_blocchi(md)])

    def test_forme_buone(self):
        for md in BUONI:
            with self.subTest(md=md):
                self.assertEqual(testo.difetti_blocchi(md), [])

    def test_titolo_che_non_arriva_in_stampa(self):
        md = "# A\n<!-- apparato -->\n## Via\n<!-- /apparato -->\n## Resta [CANONE — DM 2026-07-31]\n"
        self.assertEqual(testo.difetti_blocchi(md), [])
        with mock.patch.object(testo, "togli_storico", lambda m: m if "\n" not in m else "# A\n"):
            righe = [n for n, d in testo.difetti_blocchi(md) if "non arriva" in d]
        self.assertEqual(righe, [5])

    def test_la_lettura_per_la_stampa_si_ferma(self):
        with self.assertRaisesRegex(testo.BloccoNonChiuso, r"m\.md:4"):
            testo.leggi_per_la_stampa(self.dir / "m.md", {})

    def test_apertura_e_chiusura_si_fermano(self):
        for f in (testo.con_apertura, testo.con_chiusura):
            with self.subTest(f.__name__), self.assertRaises(testo.BloccoNonChiuso):
                f("# T\n\ncorpo\n", MISTA)

    def test_validate_booklets_boccia_il_manifest(self):
        import validate_booklets as v
        mp = self.dir / "x.manifest.json"
        mp.write_text(json.dumps({"title": "x", "chapters": [{"file": "m.md"}]}), encoding="utf-8")
        errori, _ = v.controlla_manifest(mp, v.carica_schema())
        self.assertTrue(any("m.md:4" in e for e in errori), errori)


if __name__ == "__main__":
    unittest.main()
