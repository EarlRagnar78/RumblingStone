"""La balista dell'assedio (SRD 3.5, Siege Engines) è una voce dell'arma, non un'arma fuori tabella (R-322 lotto 5)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dmcore import danno as D  # noqa: E402


class BalistaDAssedio(unittest.TestCase):
    def test_la_balista_pesante_e_la_ballista_srd(self):
        arma = D.arma_di("Distanza balista pesante perfetta +10 (3d8+2/19-20), incremento di gittata 36 m")
        self.assertIsNotNone(arma)
        self.assertEqual(arma["dado"], "3d8")              # SRD, Siege Engines: Ballista 3d8, critico 19-20
        self.assertEqual(arma["minaccia"], 19)
        self.assertEqual(arma["moltiplicatore"], 2)
        self.assertEqual(arma["impugnatura"], "distanza")
        self.assertEqual(arma["gittata"], "120 ft.")       # 36 m = 120 piedi, la gittata della tabella


if __name__ == "__main__":
    unittest.main()
