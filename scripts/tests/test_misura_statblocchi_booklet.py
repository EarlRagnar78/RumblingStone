"""Il censimento delle schede non scambia la riga di un potere per una creatura."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from misura_statblocchi_booklet import censisci  # noqa: E402

class TestTabellaDeiPoteri(unittest.TestCase):
    def test_la_riga_di_un_potere_non_e_una_scheda(self):
        md = ("| Potere | Quando | Cosa fa |\n|---|---|---|\n"
              "| Postura | 1 volta | CA 30, pf 168, Tempra +19, danni +22 (1d8+10) |\n")
        self.assertEqual(censisci(md), [])

    def test_la_riga_di_una_tabella_di_creature_resta_una_scheda(self):
        md = ("| Nome | Numeri |\n|---|---|\n"
              "| Orco | CA 30, pf 168, Tempra +19 |\n")
        self.assertEqual([f for f, _ in censisci(md)], ["tabella"])


if __name__ == "__main__":
    unittest.main()
