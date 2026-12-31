"""R-322: l'ogre skullcrusher (Races of Faerûn, CR 5) ha la sua base nella tabella dndtools.

La scheda Bestiario/mostri/ogre-skullcrusher-cr5.md non cambia: il titolo «Ogre Skullcrusher» è
il nome esatto della base «ogre skullcrusher», quindi il verificatore conta i DV dalla tabella."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RADICE / "scripts"))
import verifica_scheda as V  # noqa: E402
from dmcore import creature_base as CB  # noqa: E402

SCHEDA = RADICE / "Bestiario" / "mostri" / "ogre-skullcrusher-cr5.md"


class SkullcrusherBase(unittest.TestCase):
    def test_base_nella_tabella_con_i_numeri_della_fonte(self):
        voce = CB.tabella("dnd35")["ogre skullcrusher"]
        self.assertEqual(voce["taglia"], "Large")
        self.assertEqual(voce["tipo"], "giant")
        self.assertEqual(voce["dv"], 8)
        self.assertEqual(voce["dado"], 8)
        self.assertEqual(voce["naturale"], 2)
        self.assertEqual(voce["gs"], 5)
        self.assertEqual(voce["car"]["for"], 25)
        self.assertEqual(voce["car"]["des"], 11)
        self.assertEqual(voce["car"]["cos"], 17)
        self.assertEqual(voce["avanza"], "classe")

    def test_il_titolo_della_scheda_dichiara_la_base(self):
        trovata = V._base_dal_titolo_esatto(SCHEDA.read_text(encoding="utf-8"), "dnd35")
        self.assertIsNotNone(trovata)
        self.assertEqual(trovata[0], "ogre skullcrusher")

    def test_scheda_senza_violazioni_con_la_base(self):
        viol, _nv = V.creatura_base(SCHEDA)
        self.assertEqual(viol, [], viol)


if __name__ == "__main__":
    unittest.main()
