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
