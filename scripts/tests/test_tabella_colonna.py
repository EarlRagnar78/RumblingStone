"""Una tabella da una a tre colonne resta in colonna, salvo la guardia dei 12 cm (R-291).

La regola (card di Jfs del 18/12, «Come gli AP, con guardia 12 cm»): una tabella
da tre colonne o meno resta in colonna, e può spezzarsi fra le due colonne come
nei volumi degli AP. Scavalca solo se in colonna è più alta di 12 cm e a tutta
pagina ci sta come float (non oltre 20 cm).

Il test compila il tema e misura, dal PDF, se il testo che segue la tabella
riparte subito dopo quello che la precede (la tabella è uscita dal flusso) o se
la tabella occupa la colonna.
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

# In centimetri: se il testo dopo la tabella riparte entro questa distanza da
# quello prima, la tabella è uscita dal flusso (scavalca).
SALTO_MAX_FLOAT = 1.0


def _tabella(righe: int) -> str:
    celle = ", ".join(f'[riga{i}a testo], [riga{i}b altro], [riga{i}c ancora]'
                      for i in range(righe))
    return f'#tabella(3, [A], [B], [C], {celle})\n'


@unittest.skipIf(pymupdf is None or not typst_motore.disponibile(), "servono typst e PyMuPDF")
class TestTabellaColonna(unittest.TestCase):

    def _scavalca(self, riempimento: int, righe: int) -> bool:
        """True se la tabella è uscita dal flusso: il testo che la segue in
        colonna riparte subito dopo il testo che la precede. Se è in colonna, la
        distanza fra i due segnaposti è almeno l'altezza della tabella."""
        import export_booklet_typst as ex
        typ = QUI / f"_tmp_tab_{riempimento}_{righe}.typ"
        pdf = typ.with_suffix(".pdf")
        corpo = " ".join(["riempimento"] * riempimento)
        typ.write_text('#import "../typst/tema-rumblingstone.typ": *\n#set page(columns: 2)\n'
                       f"{corpo} inizio\n\n{_tabella(righe)}\nfine\n", encoding="utf-8")
        self.addCleanup(typ.unlink, missing_ok=True)
        self.addCleanup(pdf.unlink, missing_ok=True)
        esito = ex.compila("typst", typ, pdf)[0]
        self.assertEqual(esito.returncode, 0, esito.stderr[-800:])
        y: dict[str, float] = {}
        for pagina in pymupdf.open(pdf):
            for x0, y0, _, _, parola, *_ in pagina.get_text("words"):
                if parola in ("inizio", "fine"):
                    y.setdefault(parola, pagina.number * 1000 + y0)
        self.assertEqual(set(y), {"inizio", "fine"})
        return (y["fine"] - y["inizio"]) / 28.35 < SALTO_MAX_FLOAT

    def test_tabella_bassa_a_tre_colonne_resta_in_colonna(self):
        # scelta di Jfs, 2026-12-18: da tre colonne non scavalca più se è bassa
        self.assertFalse(self._scavalca(riempimento=0, righe=12))

    def test_tabella_in_colonna_alta_piu_di_12_cm_scavalca(self):
        # 24 righe sono circa 14 cm in colonna e meno a tutta pagina
        self.assertTrue(self._scavalca(riempimento=0, righe=24))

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
