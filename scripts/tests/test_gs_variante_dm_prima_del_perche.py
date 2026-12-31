"""Lotto 2 di R-322 (B2, deathlock): una variante di grado di sfida decisa dal DM si riconosce anche
quando la regola non ha la creatura base, e il grado scritto è quello della riga del DM."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import verifica_scheda as V  # noqa: E402

SCHEDA = """# Deathlock

```statblocco
gs: 8
tipo: Medium undead HD 8d12 (52 HP)
pf: 52
pf-dado: 8d12
attributi: For 12 Des 16 Cos - Int 15 Sag 14 Car 16
```

> Grado di sfida diverso dalla regola: 8 contro il 3 del deathlock di Libris Mortis, scelta del DM (DM-canon 2026-05-05).
"""

SENZA_DM = SCHEDA.replace(" scelta del DM (DM-canon 2026-05-05).", " perché sì.")


def giudica(testo):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "deathlock-cr8.md"
        p.write_text(testo, encoding="utf-8")
        return V.grado_di_sfida(p)


class VarianteDelDm(unittest.TestCase):
    def test_variante_del_dm_non_e_non_verificabile(self):
        viol, nv = giudica(SCHEDA)
        self.assertEqual((viol, nv), ([], []))

    def test_senza_la_riga_del_dm_resta_non_verificabile(self):
        """Senza una decisione del DM scritta, la base mancante resta un dato da dichiarare."""
        viol, nv = giudica(SENZA_DM)
        self.assertEqual(viol, [])
        self.assertEqual(len(nv), 1, nv)


if __name__ == "__main__":
    unittest.main()
