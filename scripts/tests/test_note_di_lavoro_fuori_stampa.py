"""R-362: le note `[INFERRED …]` restano nel sorgente e non vanno in stampa.

La build dice quante ne ha tolte e da quale file: una scelta aperta non si perde.
"""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dmcore import testo  # noqa: E402

SORGENTE = """## Uno
Il gufo ha 26 pf `[INFERRED — Quanti PF ha?; base: MM 3.5 [SRD: Owl]]`.
La porta è chiusa (`[INFERRED — Chiusa a chiave?; base: nessuna]`).
- `[INFERRED — Quanti sono?; base: nessuna]`
Una nota lunga che va a capo [INFERRED — Quale CD?;
base: nessuna] e la frase continua.
"""


class TestNoteFuoriStampa(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.f = Path(self._tmp.name) / "m.md"
        self.f.write_text(SORGENTE, encoding="utf-8")
        testo._NOTE_DETTE.clear()

    def tearDown(self):
        self._tmp.cleanup()

    def stampa(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            md = testo.leggi_per_la_stampa(self.f, {})
        return md, err.getvalue()

    def test_la_nota_sparisce_e_la_frase_resta(self):
        md, _ = self.stampa()
        self.assertNotIn("INFERRED", md)
        self.assertIn("Il gufo ha 26 pf.", md)
        self.assertIn("La porta è chiusa.", md)
        self.assertIn("e la frase continua.", md)
        self.assertNotRegex(md, r"(?m)^-\s*$")

    def test_la_build_dice_quante_e_da_dove(self):
        _, err = self.stampa()
        self.assertIn("4 note di lavoro", err)
        self.assertIn("m.md", err)

    def test_lo_dice_una_volta_sola(self):
        self.stampa()
        _, err = self.stampa()
        self.assertEqual(err, "")

    def test_il_sorgente_non_si_tocca(self):
        self.stampa()
        self.assertEqual(self.f.read_text(encoding="utf-8"), SORGENTE)


class TestNonToccaAltro(unittest.TestCase):
    def togli(self, md):
        with contextlib.redirect_stderr(io.StringIO()):
            return testo.togli_note_di_lavoro(md, "x.md")

    def test_un_anno_a_capo_non_e_un_elenco(self):
        md = self.togli("contro Fauci, nel\n  1372.\n`[INFERRED — boh]`\nfine\n")
        self.assertIn("1372.", md)

    def test_le_citazioni_vuote_altrove_restano(self):
        md = self.togli("> primo\n>\n> secondo\n\nCD 21 `[INFERRED — boh]`.\n")
        self.assertIn("> primo\n>\n> secondo", md)

    def test_la_riga_fatta_solo_della_nota_sparisce(self):
        md = self.togli("- uno\n- `[INFERRED — boh]`\n- due\n")
        self.assertEqual(md, "- uno\n- due\n")

    def test_la_marca_citata_in_una_frase_resta(self):
        md = "oggetti marcati `[INFERRED]`.\n"
        self.assertEqual(self.togli(md), md)


SCELTE = """## Scena 7 — Gli argani
Si grida. `[INFERRED — Il grido è «Agli argani!»?; base: A.5]`
La mappa è quella. `[INFERRED — Gli argani stanno dove dice la mappa?; base: M7-B]`
### A.3 La guardia (stile RHoD)
Ha lo scudo `[INFERRED — equipaggiamento: nessuna fonte]`.
Di nuovo la mappa. `[INFERRED — Gli argani stanno dove dice la mappa?; base: M7-B]`
"""


class TestScelteDaConfermare(unittest.TestCase):
    def appendice(self, tags):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "m.md"
            f.write_text(SCELTE, encoding="utf-8")
            man = {"chapters": [{"file": "m.md", "tag": x} for x in tags]}
            with contextlib.redirect_stderr(io.StringIO()), testo.raccogli_scelte() as scelte:
                testo.leggi_per_la_stampa(f, {})
            return testo.appendice_scelte(man, scelte)

    def test_il_volume_del_dm_le_elenca_con_la_scena(self):
        md = self.appendice(["dm"])
        self.assertIn("- Il grido è «Agli argani!»? (vedi «Scena 7 — Gli argani»)", md)
        self.assertIn("- Equipaggiamento: nessuna fonte (vedi «A.3 La guardia»)", md)
        self.assertNotIn("base:", md)
        self.assertNotIn("INFERRED", md)

    def test_la_stessa_domanda_sta_su_una_riga_con_le_due_scene(self):
        md = self.appendice(["dm"])
        self.assertEqual(md.count("dove dice la mappa?"), 1)
        self.assertIn("(vedi «Scena 7 — Gli argani», «A.3 La guardia»)", md)
        self.assertEqual(md.count("\n- "), 3)

    def test_il_volume_dei_giocatori_non_le_ha(self):
        self.assertEqual(self.appendice(["player", "player"]), "")


if __name__ == "__main__":
    unittest.main()
