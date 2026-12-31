"""R-250: l'impugnatura delle armi dei libri PF1e e la Forza nel danno a distanza (`forza_distanza.toml`)."""
from __future__ import annotations

import sys
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from dmcore import danno as D  # noqa: E402

DATI = ROOT / "sistemi" / "pf1e" / "dati"


class TestImpugnatura(unittest.TestCase):
    def setUp(self):
        self.armi = tomllib.loads((DATI / "armi_manuali.toml").read_text(encoding="utf-8"))["armi_manuali"]

    def test_il_primo_gruppo_della_tabella_non_si_perde(self):
        # prima 17 armi erano senza impugnatura: il gruppo «Light Melee Weapons» sta nella cella di testa della tabella
        senza = sorted(a["nome"] for a in self.armi if "impugnatura" not in a)
        self.assertEqual(senza, ["brass knuckles", "jolting dart", "sea-knife"])
        per_nome = {a["nome"]: a["impugnatura"] for a in self.armi if "impugnatura" in a}
        self.assertEqual(per_nome["dogslicer"], "leggera")
        self.assertEqual(per_nome["madu (leather/steel)"], "leggera")
        self.assertEqual(per_nome["coat pistol"], "distanza")

    def test_le_armi_pesanti_della_technology_guide_sono_a_distanza(self):
        # «Two-Handed Ranged Weapons (Heavy Weaponry)»: a distanza, non «due mani» (che darebbe la Forza ×1,5)
        per_nome = {a["nome"]: a["impugnatura"] for a in self.armi if "impugnatura" in a}
        for nome in ("nuclear resonator", "plasmathrower", "rail gun", "vortex gun", "x-laser"):
            self.assertEqual(per_nome[nome], "distanza", nome)
            self.assertNotEqual(D.tabella("pf1e")["nomi"].get(nome, {}).get("impugnatura"), "due mani", nome)


class TestForzaADistanza(unittest.TestCase):
    def setUp(self):
        d = tomllib.loads((DATI / "forza_distanza.toml").read_text(encoding="utf-8"))["forza_distanza"]
        self.d = d
        self.armi = {a["nome"]: a for a in
                     tomllib.loads((DATI / "armi_manuali.toml").read_text(encoding="utf-8"))["armi_manuali"]}

    def test_ogni_nome_e_un_arma_a_distanza_dei_libri(self):
        for nome in self.d["lancio"] + self.d["nessuna"]:
            self.assertIn(nome, self.armi, nome)
            self.assertEqual(self.armi[nome].get("impugnatura"), "distanza", nome)
        self.assertFalse(set(self.d["lancio"]) & set(self.d["nessuna"]))

    def test_le_armi_della_technology_guide_restano_senza_regola(self):
        t = D.tabella("pf1e")["nomi"]
        for nome in ("laser pistol", "arc rifle", "rope dart", "autograpnel", "tube arrow shooter"):
            self.assertEqual(t[nome].get("impugnatura"), "ignota", nome)
            self.assertNotIn("forza_distanza", t[nome], nome)

    def test_le_armi_da_fuoco_non_hanno_forza_e_i_lanci_si(self):
        t = D.tabella("pf1e")["nomi"]
        for nome in ("musket", "pistol", "revolver", "rifle", "double crossbow"):
            self.assertEqual(t[nome].get("forza_distanza"), "nessuna", nome)
        for nome in self.d["lancio"]:
            self.assertEqual(t[nome].get("forza_distanza"), "lancio", nome)

    def test_il_3_5_non_cambia(self):
        t = D.tabella("dnd35")["nomi"]
        self.assertFalse(any("forza_distanza" in a for a in t.values()))


if __name__ == "__main__":
    unittest.main()
