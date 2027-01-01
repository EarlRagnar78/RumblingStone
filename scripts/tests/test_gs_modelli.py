"""R-245, blocco 2: l'archetipo Avanzato del PF1e dà +1 al grado di sfida, l'avanzamento per dadi vita lo conta
la tabella dell'SRD, e un nome proprio («Volto Fantasma», «Assassini Spettrali») non è un modello."""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from dmcore import gs as GS  # noqa: E402
from dmcore import sistemi as S  # noqa: E402

T35 = S.dati("dnd35", "creature.costruzione")["gs"]


def uno(e: dict) -> F:
    assert "perche" not in e, e
    assert e["min"] == e["max"], e
    return e["min"]


def verifica(*nomi: str) -> dict:
    percorsi = [str(next((ROOT / "Bestiario").rglob(n))) for n in nomi]
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "verifica_scheda.py"), *percorsi, "--json"],
                       capture_output=True, text=True, check=False)
    return json.loads(r.stdout)


class TestGigante(unittest.TestCase):
    """Archetipo Gigante del PF1e (monster-advancement.md, «Giant (CR +1)»)."""

    def test_mezzorco_con_l_archetipo_vale_uno_in_piu(self):
        dove = "Large humanoid (orc), mezzorco, archetipo Gigante"
        self.assertEqual(uno(GS.atteso({"barbarian": 13}, 0, None, dove, T35)), 14)

    def test_gigante_delle_pietre_con_l_archetipo(self):
        base = {"gs": 8, "dv": 14, "tipo": "giant"}
        e = GS.atteso({"barbarian": 2}, 14, base, "Huge giant (earth), archetipo Gigante", T35, dichiarata=True)
        self.assertEqual((e["min"], e["max"]), (10, 11))

    def test_il_tipo_giant_da_solo_non_e_l_archetipo(self):
        self.assertIsNone(GS.modello("Huge giant (earth), CE", T35))


class TestAvanzato(unittest.TestCase):
    def test_orco_avanzato_con_nove_livelli_da_pg_vale_dieci(self):
        self.assertEqual(uno(GS.atteso({"cleric": 9}, 0, None, "Medium humanoid (orc), orco avanzato", T35)), 10)

    def test_senza_avanzato_vale_nove(self):
        self.assertEqual(uno(GS.atteso({"cleric": 9}, 0, None, "Medium humanoid (orc)", T35)), 9)

    def test_volto_fantasma_non_e_un_fantasma(self):
        e = GS.atteso({"rogue": 7, "assassin": 2}, 0, None, "Vreek del Volto Fantasma, Medium humanoid (orc)", T35)
        self.assertEqual(uno(e), 9)

    def test_un_vero_fantasma_resta_un_modello(self):
        self.assertIsNotNone(GS.modello("Fantasma di un orco", T35))


class TestSchede(unittest.TestCase):
    def test_ur_vrax_e_worg_non_hanno_voci(self):
        d = verifica("ur-vrax-voce-del-drago-cr10.md", "worg-cavalcatura-cr2.md")
        self.assertEqual((d["violazioni"], d["non_verificabili"]), ([], []))

    def test_vreek_ha_il_grado_di_sfida_ma_non_l_equipaggiamento(self):
        d = verifica("vreek-volto-fantasma-cr10.md")
        self.assertEqual(d["violazioni"], [])
        self.assertNotIn("numero.gs", {i["regola"] for i in d["non_verificabili"]})


if __name__ == "__main__":
    unittest.main()
