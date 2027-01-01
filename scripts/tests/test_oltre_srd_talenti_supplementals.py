"""R-406: i talenti 3.5 dei Supplementals, per nome. L'estrattore e il lettore sono quelli di R-404."""
from __future__ import annotations

import sys
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
CARTELLA = ROOT / "plans" / "esperimenti" / "r292-oltre-srd-nomi"
DATI = ROOT / "sistemi" / "dnd35" / "dati" / "talenti_nomi.toml"


class Supplementals(unittest.TestCase):
    def test_unearthed_arcana_entra_solo_per_nome(self):
        from dmcore import talenti as T
        with open(DATI, "rb") as f:
            voci = tomllib.load(f)["talenti_nomi"]
        ua = {n: v for n, v in voci.items() if v["libro"] == "3.5 Unearthed Arcana"}
        self.assertTrue(ua)
        for nome, v in ua.items():
            self.assertLessEqual(set(v), {"libro", "solo_nome", "stato", "fonti"}, nome)
            self.assertTrue(T.dati("dnd35")["talenti"][nome]["altro"], nome)

    def test_nessuna_voce_dei_talenti_35_resta_senza_nome(self):
        with open(CARTELLA / "misura.toml", "rb") as f:
            m = tomllib.load(f)
        for chiave, v in m.items():
            if chiave.startswith("talenti."):
                self.assertEqual(v["nel_repo"] + v.get("da_confermare", 0), v["voci"], chiave)

    def test_i_refusi_della_fonte_non_sono_talenti(self):
        from dmcore import talenti as T
        for sbagliato, giusto in (("Ability Enchancer", "Ability Enhancer"), ("Inatenttive", "Inattentive"),
                                  ("Vow of Decadance", "Vow of Decadence"),
                                  ("Weapon Group (Slings and Thrown Weapon", "Weapon Group (Slings and Thrown Weapons)")):
            self.assertNotIn(sbagliato, T.dati("dnd35")["talenti"])
            self.assertIn(giusto, T.dati("dnd35")["talenti"])

    def test_il_lettore_trova_ogni_nome_e_il_generatore_non_li_sceglie(self):
        from dmcore import talenti as T
        with open(DATI, "rb") as f:
            voci = tomllib.load(f)["talenti_nomi"]
        self.assertGreater(len(voci), 500)
        for nome in voci:
            self.assertEqual(T.nome_inglese("dnd35", nome), nome)
        import random
        self.assertFalse(set(voci) & set(T._ordine("dnd35", "bruto", random.Random(0))))


if __name__ == "__main__":
    unittest.main()
