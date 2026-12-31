"""R-216: la ricchezza di una scheda PF1e contro la Tabella 14-9 del PRD (due colonne), coi prezzi del PRD."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import verifica_scheda as V  # noqa: E402


def giudica(coda: str, classe: str = "Fighter 3", dadi: str = "3d10+6") -> "tuple[list, list]":
    from tests.test_difese import SCHEDA
    with tempfile.TemporaryDirectory() as t:
        q = Path(t) / "prova-cr4.md"
        q.write_text("**Sistema:** PF1e\n\n" + SCHEDA.format(
            coda=coda, titolo="Prova", tipo="Medium humanoid (human)", classe=classe, dadi=dadi), encoding="utf-8")
        return V.ricchezza(q)


class TestRicchezzaPF1e(unittest.TestCase):
    def test_sotto_la_tabella(self):
        # Fighter 3, classe da PG: colonna «eroico», 3° livello = 1.650 mo
        self.assertEqual(giudica("**Equipaggiamento** pugnale perfetto, 2 pozioni di cura ferite leggere"), ([], []))

    def test_sopra_la_tabella_col_prezzo_del_prd(self):
        # mantello della resistenza +2: 4.000 mo nel PRD, oltre le 1.650 mo del 3° livello
        v, n = giudica("**Equipaggiamento** mantello della resistenza +2")
        self.assertEqual(n, [])
        self.assertEqual([(x["regola"], x["atteso"], x["ha"]) for x in v],
                         [("equipaggiamento.valore", "al più 1650 mo", "almeno 4000 mo")])
        self.assertEqual(v[0]["fonte"], "pf1e")

    def test_la_colonna_dei_png_e_piu_bassa(self):
        # Warrior 3 (classe da PNG): «PNG base», 3° livello = 780 mo; il mantello +2 ne vale 4.000
        v, _ = giudica("**Equipaggiamento** mantello della resistenza +2", classe="Warrior 3")
        self.assertEqual([x["atteso"] for x in v], ["al più 780 mo"])

    def test_il_livello_alza_il_limite(self):
        self.assertEqual(giudica("**Equipaggiamento** mantello della resistenza +2", classe="Fighter 8", dadi="8d10+16"),
                         ([], []))

    def test_il_3_5_non_cambia(self):
        from tests.test_ricchezza import giudica as g35
        v, _ = g35("**Equipaggiamento** mantello della resistenza +2")
        self.assertEqual(v[0]["atteso"], "al più 2500 mo")


if __name__ == "__main__":
    unittest.main()
