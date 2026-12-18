"""Una tabella che ci sta in una colonna non si spezza fra due colonne (R-289).

Il voto cieco di Jfs del 18/12 (coppie 1 e 24) bocciava una tabella a metà
colonna e a metà nella vicina. Il test compila il tema con una tabella bassa
messa a metà colonna e legge dal PDF in quale metà della pagina cadono le sue
righe: devono stare tutte nella stessa.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import typst_motore  # noqa: E402

try:
    import pymupdf
except ImportError:  # pragma: no cover
    pymupdf = None

QUI = Path(__file__).parent


def _tabella(righe: int) -> str:
    celle = ", ".join(f'[riga{i}a testo], [riga{i}b altro], [riga{i}c ancora]'
                      for i in range(righe))
    return f'#tabella(3, [A], [B], [C], {celle})\n'


@unittest.skipIf(pymupdf is None or not typst_motore.disponibile(), "servono typst e PyMuPDF")
class TestTabellaColonna(unittest.TestCase):

    def _colonne_di_inizio(self, riempimento: int, righe: int) -> set[float]:
        import export_booklet_typst as ex
        typ = QUI / f"_tmp_tab_{riempimento}_{righe}.typ"
        pdf = typ.with_suffix(".pdf")
        corpo = " ".join(["riempimento"] * riempimento)
        typ.write_text('#import "../typst/tema-rumblingstone.typ": *\n#set page(columns: 2)\n'
                       f"{corpo}\n\n{_tabella(righe)}", encoding="utf-8")
        self.addCleanup(typ.unlink, missing_ok=True)
        self.addCleanup(pdf.unlink, missing_ok=True)
        esito = ex.compila("typst", typ, pdf)[0]
        self.assertEqual(esito.returncode, 0, esito.stderr[-800:])
        # la prima cella di ogni riga comincia sempre alla stessa x se la tabella
        # è intera (in una colonna o a tutta pagina), e in due x se si spezza
        # fra la colonna di sinistra e quella di destra
        return {round(x0) for pagina in pymupdf.open(pdf)
                for x0, _, _, _, parola, *_ in pagina.get_text("words") if parola.endswith("a") and parola.startswith("riga")}

    def test_tabella_a_tre_colonne_non_si_spezza_fra_le_colonne(self):
        inizi = self._colonne_di_inizio(riempimento=400, righe=12)
        self.assertEqual(len(inizi), 1, f"la tabella comincia in più colonne: {sorted(inizi)}")

    def test_tabella_alta_scavalca_o_scorre_senza_perdere_righe(self):
        import export_booklet_typst as ex
        typ = QUI / "_tmp_tab_alta.typ"
        pdf = typ.with_suffix(".pdf")
        typ.write_text('#import "../typst/tema-rumblingstone.typ": *\n#set page(columns: 2)\n' + _tabella(60),
                       encoding="utf-8")
        self.addCleanup(typ.unlink, missing_ok=True)
        self.addCleanup(pdf.unlink, missing_ok=True)
        self.assertEqual(ex.compila("typst", typ, pdf)[0].returncode, 0)
        testo = " ".join(p.get_text() for p in pymupdf.open(pdf))
        for i in range(60):
            self.assertIn(f"riga{i}a", testo)


if __name__ == "__main__":
    unittest.main()
