"""R-348: la riga che introduce un elenco o una tabella, la voce che introduce un sotto-elenco
e il rombo di stacco non restano soli in colonna.

Si compila davvero una pagina a due colonne e si sposta il punto di rottura un
poco alla volta: a ogni passo si guarda dove sono finite le cose nel PDF.
"""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import export_booklet_typst as ex  # noqa: E402
import typst_motore  # noqa: E402

try:
    import pymupdf
except ImportError:
    pymupdf = None


class TestConversione(unittest.TestCase):
    def test_la_riga_che_apre_un_elenco(self):
        for md in ("**Portate:**\n\n- uno", "**Portate**:\n- uno", "Porta tre cose:\n\n1. uno",
                   "*Portate:*\n\n- uno", "> Porta:\n>\n> - uno"):
            self.assertIn("#attacco", ex.md_to_typ(md), md)

    def test_le_altre_righe_restano_come_sono(self):
        for md in ("Porta tre cose.\n\n- uno", "Disse:\n\nniente", "- uno:\n- due", "## Porta:\n\n- uno"):
            self.assertNotIn("#attacco", ex.md_to_typ(md), md)

    def test_attaccata_o_staccata_e_rientro(self):
        self.assertIn("#attacco(stretto: true)[", ex.md_to_typ("Porta:\n- uno"))
        self.assertIn("#attacco[", ex.md_to_typ("Porta:\n\n- uno"))
        self.assertIn("#attacco(rientro: true)[", ex.md_to_typ("Prima.\n\nPorta:\n\n- uno"))
        self.assertIn("#attacco[", ex.md_to_typ("## T\n\nPorta:\n\n- uno"))

    TABELLA = "| Clausola | Su Terros |\n|---|---|\n| paura | inerte |\n| colpi | inerte |"

    def test_la_riga_che_apre_una_tabella(self):
        for riga in ("La Trinità, clausola per clausola.", "**La Trinità, clausola per clausola.**",
                     "Le due tariffe:", "**Le due tariffe**:"):
            for stacco in ("\n\n", "\n", "\n\n<!-- tabella: colonna -->\n"):
                self.assertRegex(ex.md_to_typ(riga + stacco + self.TABELLA),
                                 r"(?m)^#tabella\(2,.* presenta: \[", riga)

    def test_non_ogni_riga_prima_di_una_tabella(self):
        for md in ("Un capoverso lungo " * 10 + "finisce qui.\n\n" + self.TABELLA,
                   "Senza punto\n\n" + self.TABELLA,
                   "Qui.\n\n<!-- nuova-pagina -->\n\n" + self.TABELLA):
            self.assertNotIn("presenta:", ex.md_to_typ(md), md)

    def test_la_voce_che_apre_un_sotto_elenco(self):
        md = "- prima\n- apre:\n  - sotto\n- dopo"
        typ = ex.md_to_typ(md)
        self.assertIn("#voce-che-apre(sopra: true, sotto: true)[- apre:]", typ)
        self.assertEqual(typ.count("#voce-che-apre"), 1)
        self.assertIn("[3. apre:]", ex.md_to_typ("1. a\n2. b\n3. apre:\n   - sotto"))
        self.assertNotIn("#voce-che-apre", ex.md_to_typ("- a\n- b\n\n  seguito\n- c"))

    def test_la_pagina_automatica_non_sposta_gli_attacchi(self):
        righe = "".join(f"| {n} | a | b | c |\n" for n in range(ex.RIGHE_TABELLA_FLOTTANTE + 1))
        typ = ex.md_to_typ("## Titolo\n\nL'elenco:\n\n- uno\n\n| a | b | c | d |\n|-|-|-|-|\n" + righe)
        self.assertIn("#page(columns: 1)[", typ.split("\n"))
        self.assertRegex(typ, r"(?m)^#attacco\[L.elenco:\]$")


@unittest.skipIf(pymupdf is None or not typst_motore.disponibile(), "servono typst e PyMuPDF")
class TestInColonna(unittest.TestCase):
    TESTA = ('#import "/scripts/typst/tema-rumblingstone.typ": *\n'
             '#set page(width: 12cm, height: 8cm, columns: 2, margin: 1cm)\n'
             '#set text(size: 10pt)\n')

    def _pdf(self, corpo: str) -> list[dict]:
        """Per ogni colonna di ogni pagina: il testo e le immagini, dall'alto."""
        with tempfile.TemporaryDirectory(dir=ROOT) as d:
            typ, pdf = Path(d) / "t.typ", Path(d) / "t.pdf"
            typ.write_text(self.TESTA + corpo, encoding="utf-8")
            e = typst_motore.compila(typ, pdf, root=ROOT, font=ROOT / "scripts" / "fonts",
                                     pacchetti=ROOT / "scripts" / "typst" / "packages")
            self.assertTrue(e.ok, e.errore)
            colonne = []
            for pagina in pymupdf.open(pdf):
                mezzo = pagina.rect.width / 2
                pezzi = [((w[0] + w[2]) / 2, w[1], w[4]) for w in pagina.get_text("words")]
                disegni = pagina.get_image_info() or [{"bbox": r["rect"]} for r in pagina.get_drawings()]
                pezzi += [((b["bbox"][0] + b["bbox"][2]) / 2, b["bbox"][1], "<rombo>") for b in disegni]
                for destra in (False, True):
                    colonne.append([p[2] for p in sorted(pezzi, key=lambda p: p[1])
                                    if (p[0] > mezzo) == destra])
        return colonne

    def test_la_riga_sta_col_primo_punto(self):
        for n in range(1, 16):
            corpo = ex.md_to_typ("riempi\n\n" * n + "**Portate:**\n\n- primo\n- secondo\n- terzo")
            colonna = next(c for c in self._pdf(corpo) if "Portate:" in c)
            self.assertIn("primo", colonna, f"{n} righe di riempimento")

    def test_la_riga_sta_con_la_tabella(self):
        for n in range(1, 16):
            corpo = ex.md_to_typ("riempi\n\n" * n + "**Portate tre cose.**\n\n"
                                 "| Nome | Peso |\n|---|---|\n| primo | 1 |\n| secondo | 2 |")
            colonna = next(c for c in self._pdf(corpo) if "Portate" in c)
            self.assertIn("primo", colonna, f"{n} righe di riempimento")

    def test_la_riga_sta_con_la_tabella_che_scavalca(self):
        md = ("**Portate tre cose.**\n\n| Nome | Peso | Uso | Nota |\n|-|-|-|-|\n"
              "| primo | 1 | a | b |\n| secondo | 2 | c | d |")
        for n in range(1, 16):
            corpo = ex.md_to_typ("riempi\n\n" * n + md)
            colonna = next(c for c in self._pdf(corpo) if "Portate" in c)
            self.assertIn("Nome", colonna, f"{n} righe di riempimento")
            self.assertLess(colonna.index("Portate"), colonna.index("Nome"))

    def test_la_voce_sta_col_suo_sotto_elenco(self):
        for n in range(1, 16):
            corpo = ex.md_to_typ("riempi\n\n" * n + "- zero\n- apre questo:\n  - figlio\n- poi")
            colonna = next(c for c in self._pdf(corpo) if "questo:" in c)
            self.assertIn("figlio", colonna, f"{n} righe di riempimento")

    def test_il_rombo_ha_testo_sopra_e_sotto(self):
        visti = 0
        for n in range(1, 40):
            corpo = ex.md_to_typ("riempi\n\n" * n + "sopra\n\n---\n\nsotto")
            for colonna in self._pdf(corpo):
                if "<rombo>" in colonna:
                    visti += 1
                    i = colonna.index("<rombo>")
                    self.assertTrue(colonna[:i] and set(colonna[i:]) - {"<rombo>"},
                                    f"{n} righe di riempimento: {colonna}")
        self.assertGreater(visti, 10)

    def test_sotto_un_titolo_a_tutta_pagina(self):
        # la colonna comincia più in basso del margine: il caso del Drappo, p. 18
        titolo = '#place(top, float: true, scope: "parent", block(height: 2cm, width: 100%)[titolo])\n\n'
        for n in range(1, 14):
            corpo = titolo + ex.md_to_typ("riempi\n\n" * n + "sopra\n\n---\n\nsotto")
            for colonna in self._pdf(corpo):
                colonna = [x for x in colonna if x != "titolo"]
                if "<rombo>" in colonna:
                    self.assertTrue(colonna.index("<rombo>"), f"{n} righe di riempimento: {colonna}")


if __name__ == "__main__":
    unittest.main()
