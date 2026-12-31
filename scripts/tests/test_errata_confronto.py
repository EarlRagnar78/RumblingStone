"""Le errata ufficiali stanno davvero nei dati (ADR-0206, R-434)."""
from __future__ import annotations

import sys
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import errata_srd as E  # noqa: E402

DATI = ROOT / "sistemi" / "dnd35" / "dati"


def dati(nome: str) -> dict:
    return tomllib.loads((DATI / nome).read_text(encoding="utf-8"))


class Applicate(unittest.TestCase):
    def test_ogni_correzione_e_nei_dati(self):
        self.assertEqual(E.mancanti(ROOT), [])

    def test_applicare_due_volte_non_cambia_niente(self):
        rel = "sistemi/dnd35/dati/oggetti.toml"
        testo = (ROOT / rel).read_text(encoding="utf-8")
        self.assertEqual(E.applica(testo, rel), testo)

    def test_una_riga_scomparsa_si_segnala(self):
        with self.assertRaises(E.ErrataNonApplicabile):
            E.applica("niente", "sistemi/dnd35/dati/oggetti.toml")


class Numeri(unittest.TestCase):
    def test_liste_e_talenti_dei_supplementi(self):
        druido = dati("liste_incantesimi_manuali.toml")["liste_manuali"]["druid"]
        self.assertNotIn("Embrace the Wild", druido["3"])
        self.assertIn("Monstrous Regeneration", druido["5"])
        self.assertEqual(dati("talenti.toml")["talenti"]["Sidestep Charge"]["tipi"], ["General"])
        manuali = dati("talenti_manuali.toml")["talenti_manuali"]
        self.assertIn("[PRERACE:1,Fey'ri],[PREREGION:Delimbiyr Vale]", str(manuali["Magic in the Blood"]["altro"][-1]))
        self.assertIn("[PREREGION:Underdark (Old Shanatar)]", manuali["Arcane Schooling"]["altro"][-1])

    def test_muri(self):
        muri = next(t for t in dati("ambienti.toml")["tabelle"] if t["nome"] == "Walls")
        scalare = {r[0]: r[-1] for r in muri["righe"]}
        self.assertEqual((scalare["Masonry"], scalare["Superior masonry"],
                          scalare["Hewn stone"], scalare["Unworked stone"]),
                         ("20", "25", "25", "15"))

    def test_collane(self):
        prezzi = dati("oggetti.toml")["oggetti"]
        testo = str(prezzi)
        self.assertIn("'necklace of fireballs type v': 5850", testo)
        self.assertIn("'necklace of fireballs type vii': 8700", testo)

    def test_zombie_ha_la_riduzione_del_danno(self):
        self.assertEqual(dati("modelli.toml")["modelli"]["zombie"]["rd"], "5/slashing")

    def test_taglie(self):
        base = dati("creature_base.toml")["creature_base"]
        self.assertEqual(base["gelatinous cube"]["taglia"], "Large")
        self.assertEqual(base["deinonychus"]["taglia"], "Medium")
        self.assertEqual(base["megaraptor"]["taglia"], "Large")


if __name__ == "__main__":
    unittest.main()
