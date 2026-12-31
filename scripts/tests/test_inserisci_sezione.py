"""La voce `inserisci:percorso` in `sezioni` mette un file nel punto del volume.

Serve a mettere una mappa accanto alla scena in cui si gioca, senza aprire un
capitolo nuovo (ARC-08, stampa): il percorso è relativo al master.
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dmcore.testo import leggi_per_la_stampa  # noqa: E402


class TestInserisciSezione(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        (self.dir / "master.md").write_text(
            "## Uno\nprimo\n### Scena A\nprima scena\n## Due\nsecondo\n", encoding="utf-8")
        (self.dir / "mappe").mkdir()
        (self.dir / "mappe" / "frammento.md").write_text(
            "<!-- pagina: una-colonna -->\n\n![MAPPA X](mappe/x.jpg)\n\n<!-- /pagina -->\n", encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def test_il_file_entra_nel_punto_indicato(self):
        md = leggi_per_la_stampa(self.dir / "master.md", {},
                                 ["Uno", "inserisci:mappe/frammento.md", "Due"])
        self.assertLess(md.index("primo"), md.index("MAPPA X"))
        self.assertLess(md.index("MAPPA X"), md.index("secondo"))

    def test_puo_stare_prima_di_una_sottosezione(self):
        md = leggi_per_la_stampa(self.dir / "master.md", {},
                                 ["testa:Uno", "inserisci:mappe/frammento.md", "Scena A", "Due"])
        self.assertLess(md.index("MAPPA X"), md.index("prima scena"))
        self.assertNotIn("Due", md[:md.index("secondo")].split("MAPPA X")[0][-3:])

    def test_senza_inserisci_il_risultato_non_cambia(self):
        self.assertEqual(
            leggi_per_la_stampa(self.dir / "master.md", {}, ["Uno", "Due"]),
            leggi_per_la_stampa(self.dir / "master.md", {}, ["Uno", "Due"]))
        self.assertNotIn("MAPPA X", leggi_per_la_stampa(self.dir / "master.md", {}, ["Uno", "Due"]))

    def test_file_mancante_ferma_la_stampa(self):
        with self.assertRaises(FileNotFoundError):
            leggi_per_la_stampa(self.dir / "master.md", {}, ["Uno", "inserisci:non-c-e.md"])


class TestSenzaImmagini(unittest.TestCase):
    """`senza-immagini:Titolo` stampa il testo della sezione e non le figure."""

    def test_restano_le_parole_spariscono_immagini_e_salti(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "m.md"
            f.write_text("## Appendice\nregola\n\n![M](a.svg)\n\n<!-- nuova-pagina -->\n\n"
                         "coda\n## Altro\n![N](b.svg)\n", encoding="utf-8")
            md = leggi_per_la_stampa(f, {}, ["senza-immagini:Appendice", "Altro"])
        self.assertIn("regola", md)
        self.assertIn("coda", md)
        self.assertNotIn("a.svg", md)
        self.assertNotIn("nuova-pagina", md)
        self.assertIn("b.svg", md)


class TestIndiceMappe(unittest.TestCase):
    def test_la_direttiva_diventa_l_indice_delle_figure(self):
        import export_booklet_typst as ex
        typ = ex.md_to_typ("prima\n\n<!-- indice-mappe -->\n")
        self.assertIn("#indice-mappe()", typ)


class TestOccorrenza(unittest.TestCase):
    """Un titolo che torna uguale nel master (ARC-08: «Scalare lo scontro» quattro volte)
    si prende per occorrenza: `testa:Scalare lo scontro@2` è la seconda."""

    def setUp(self):
        from dmcore.testo import estrai_sezioni
        self.estrai = estrai_sezioni
        self.md = ("## Uno\n### Scalare lo scontro\nprima\n## Due\n"
                   "### Scalare lo scontro\nseconda\n")

    def test_la_seconda_occorrenza(self):
        out = self.estrai(self.md, ["testa:Scalare lo scontro@2"])
        self.assertIn("seconda", out)
        self.assertNotIn("prima", out)

    def test_senza_occorrenza_resta_ambiguo(self):
        with self.assertRaises(ValueError):
            self.estrai(self.md, ["testa:Scalare lo scontro"])

    def test_occorrenza_fuori_range_ferma(self):
        with self.assertRaises(ValueError):
            self.estrai(self.md, ["testa:Scalare lo scontro@3"])



class TestTitoloNudo(unittest.TestCase):
    """`titolo-nudo:X` stampa la sezione senza «X» in testa al titolo."""

    def test_la_sigla_sparisce_dal_titolo_e_il_testo_resta(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "m.md"
            f.write_text("### HANDOUT 2 — DARA, *Morte*\nHANDOUT 2 — nel testo.\n", encoding="utf-8")
            md = leggi_per_la_stampa(f, {}, ["titolo-nudo:HANDOUT 2 —"])
        self.assertIn("### DARA, *Morte*", md)
        self.assertIn("HANDOUT 2 — nel testo.", md)


class TestTitoloNudoConOccorrenza(unittest.TestCase):
    def test_vale_anche_con_at_n(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "m.md"
            f.write_text("## HANDOUT 2 — A\nuno\n## HANDOUT 2 — A\ndue\n", encoding="utf-8")
            md = leggi_per_la_stampa(f, {}, ["titolo-nudo:HANDOUT 2 —@2"])
        self.assertIn("## A", md)
        self.assertNotIn("HANDOUT", md)


class TestPesiDelleColonne(unittest.TestCase):
    def test_la_direttiva_da_le_larghezze_alla_tabella_che_segue(self):
        import export_booklet_typst as ex
        md = ("<!-- colonne: 1.4 1 3 1.2 -->\n| a | b | c | d |\n|---|---|---|---|\n| 1 | 2 | 3 | 4 |\n\n"
              "| a | b |\n|---|---|\n| 1 | 2 |\n")
        typ = ex.md_to_typ(md)
        self.assertEqual(typ.count("pesi: (1.4fr, 1fr, 3fr, 1.2fr)"), 1)


if __name__ == "__main__":
    unittest.main()
