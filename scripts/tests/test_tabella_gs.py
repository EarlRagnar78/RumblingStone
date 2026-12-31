"""R-421: la tabella dei GS di monsters.md è generata dai dati dell'SRD e resta allineata."""
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_tabella_gs as g  # noqa: E402

CACHE = Path(os.environ.get("RUMBLINGSTONE_SRD_CACHE", Path.home() / ".cache/rumblingstone/srd"))


class TestTabellaGs(unittest.TestCase):
    def test_il_file_e_allineato_ai_dati(self):
        testo = g.BERSAGLIO.read_text(encoding="utf-8")
        self.assertEqual(testo, g.riscrivi(testo))

    def test_i_valori_vengono_dai_dati(self):
        righe = g.tabella_mostri()
        for gs, nome in (("20", "balor"), ("7", "hill giant"), ("5", "manticore"), ("1/4", "kobold")):
            riga = next(r for r in righe.splitlines() if r.startswith(f"| {gs} |"))
            self.assertIn(nome, riga)

    def test_un_valore_cambiato_a_mano_si_vede(self):
        testo = g.BERSAGLIO.read_text(encoding="utf-8")
        rotto = testo.replace("| 20 |", "| 15 |", 1)
        self.assertNotEqual(rotto, testo)
        self.assertNotEqual(rotto, g.riscrivi(rotto))

    @unittest.skipUnless(any(CACHE.glob("srd-v3.5-md-*")), "cache SRD assente")
    def test_i_valori_dichiarati_stanno_nell_srd(self):
        self.assertEqual(g.controlla_srd(next(CACHE.glob("srd-v3.5-md-*"))), [])


if __name__ == "__main__":
    unittest.main()
