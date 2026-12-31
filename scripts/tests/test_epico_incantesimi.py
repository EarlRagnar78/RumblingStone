"""R-398: i fattori degli incantesimi epici, controllati col conto che la fonte stessa dà.

CD di Spellcraft = (semi + fattori) x moltiplicatori - mitiganti. Se un numero si perde per strada
(un trattino che non è un meno, un separatore delle migliaia) il conto non torna.
Dove non torna per la fonte, la voce lo dichiara in `discorde`.
"""
from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_epico_oggetti import epico  # noqa: E402


def incantesimi() -> dict:
    return {x["nome"]: x for x in epico()["incantesimi"]}


def conto(x: dict) -> int:
    su = sum(s["cd"] for s in x["semi"]) + sum(f for f in x["fattori_cd"] if f > 0)
    return su * math.prod(x["moltiplicatori_cd"]) + sum(f for f in x["fattori_cd"] if f < 0)


class Mitiganti(unittest.TestCase):
    def test_il_meno_tipografico_non_perde_il_numero(self):
        i = incantesimi()
        self.assertIn(-3, i["Dragon Strike"]["fattori_cd"])
        self.assertIn(-133, i["Create Living Vault"]["fattori_cd"])

    def test_le_migliaia_non_perdono_il_numero(self):
        i = incantesimi()
        self.assertIn(-1600, i["Create Living Vault"]["fattori_cd"])
        self.assertIn(-1200, i["Verdigris Tsunami"]["fattori_cd"])


class Conto(unittest.TestCase):
    def test_il_conto_torna_o_la_voce_dice_perche_no(self):
        """CD dai fattori, 9.000 mo per punto di CD, PE = costo/25: tutto torna, oppure c'è `discorde`."""
        for nome, x in incantesimi().items():
            with self.subTest(nome):
                torna = (conto(x) == x["cd_spellcraft"], x["sviluppo_mo"] == 9000 * x["cd_spellcraft"],
                         x["sviluppo_xp"] == x["sviluppo_mo"] // 25)
                self.assertEqual(all(torna), "discorde" not in x, (torna, x.get("discorde")))

    def test_momento_mori_resta_86_e_lo_dice(self):
        m = incantesimi()["Momento Mori"]
        self.assertEqual((m["cd_spellcraft"], m["sviluppo_mo"], m["sviluppo_xp"], conto(m)), (86, 774000, 30960, 85))
        self.assertIn("85", m["discorde"])

    def test_le_contraddizioni_dichiarate_sono_queste(self):
        self.assertEqual(sorted(n for n, x in incantesimi().items() if "discorde" in x),
                         ["Create Living Vault", "Demise Unseen", "Dreamscape", "Eclipse", "Epic Spell Reflection",
                          "Kinetic Control", "Momento Mori", "Origin of Species: Achaierai", "Raise Island"])


class CopiaSrdEdErrata(unittest.TestCase):
    def test_il_refuso_che_perde_il_moltiplicatore(self):
        """La copia SRD scrive «permanent 5 DC)» invece di «(x5 DC)»."""
        for nome in ("Epic Repulsion", "Eternal Freedom"):
            self.assertEqual(incantesimi()[nome]["moltiplicatori_cd"], [5], nome)

    def test_dragon_strike_senza_il_piu_20_delle_errata(self):
        self.assertEqual(incantesimi()["Dragon Strike"]["fattori_cd"], [10, 24, -187, -240, -3])

    def test_i_rituali_aggiunti_dalle_errata(self):
        i = incantesimi()
        for nome in ("Origin of Species: Achaierai", "Raise Island", "Epic Spell Reflection", "Pestilence"):
            self.assertTrue(i[nome]["rituale"], nome)


if __name__ == "__main__":
    unittest.main()
