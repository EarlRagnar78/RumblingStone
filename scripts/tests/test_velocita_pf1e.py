"""R-223: la velocità a terra si giudica anche per il PF1e (razze del Core, armature, barbaro e monaco del PRD)."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import verifica_scheda as V  # noqa: E402
from dmcore import sistemi as S  # noqa: E402

SCHEDA = """# Prova [INFERRED]
**Sistema:** Pathfinder 1e | **Faction**: none | **CR**: 4

```statblocco
gs: 4
tipo: Medium humanoid ({razza}), {classe}, N
ca: 15
ca-dettaglio: contatto 11, colto alla sprovvista 14 ({ca})
pf: 30
pf-dado: {dadi}
ts: Temp +6, Rifl +2, Vol +2
attributi: For 16 Des 12 Cos 14 Int 10 Sag 12 Car 8
velocita: {velocita}
iniziativa: +1
attacchi:
  - Mischia spada lunga +7 (1d8+3/19-20)
voci:
  - Talenti: Attacco Poderoso, Incalzare
```
"""


def giudica(velocita, razza="human", classe="Fighter 4", ca="+1 Des", dadi="4d10+8"):
    with tempfile.TemporaryDirectory() as d:
        q = Path(d) / "prova-pf1e-cr4.md"
        q.write_text(SCHEDA.format(razza=razza, classe=classe, ca=ca, velocita=velocita, dadi=dadi), encoding="utf-8")
        if V.L.leggi(q) is None:
            raise AssertionError("la scheda di prova non si legge")
        v, n = V.velocita(q)
    return [(x["atteso"], x["ha"]) for x in v], [x["testo"] for x in n]


class TestDati(unittest.TestCase):
    def setUp(self):
        self.m = S.dati("pf1e", "creature.costruzione")["movimento"]

    def test_razze_armature_e_ridotta(self):
        core = {"dwarf": 20, "elf": 30, "gnome": 20, "half-elf": 30, "halfling": 20, "half-orc": 30, "human": 30}
        self.assertEqual({k: v for k, v in self.m["razze"].items() if k in core}, core)
        # R-225: le 29 razze dell'Advanced Race Guide (Svirfneblin: 20 dal «Base Speed» Slow della scheda di razza, R-252)
        self.assertEqual((self.m["razze"]["merfolk"], self.m["razze"]["oread"], self.m["razze"]["drow"]), (5, 20, 30))
        self.assertEqual(self.m["razze"]["svirfneblin"], 20)
        self.assertNotIn("svirfneblin", self.m["non_rallenta"])
        self.assertEqual(len(self.m["razze"]), 36)
        self.assertEqual(self.m["non_rallenta"], ["duergar", "dwarf", "merfolk", "oread"])
        a = self.m["armature"]
        self.assertEqual((a["hide"], a["chain shirt"]), ({"ca": 4, "des_max": 4, "categoria": "media"},
                                                          {"ca": 4, "des_max": 4, "categoria": "leggera"}))
        self.assertEqual(a["full plate"], {"ca": 9, "des_max": 1, "categoria": "pesante"})
        self.assertEqual((self.m["ridotta"]["20"], self.m["ridotta"]["30"], self.m["ridotta"]["60"]), (15, 20, 40))

    def test_classi(self):
        self.assertEqual(self.m["classi"]["barbarian"], {"piu": 10, "non_in": ["pesante"]})
        mon = self.m["classi"]["monk"]
        self.assertEqual((mon["per_livello"][2], mon["per_livello"][19], mon["scudo_toglie"]), (10, 60, True))

    def test_la_creatura_base_ha_la_velocita(self):
        base = S.dati("pf1e", "creature.base")["creature_base"]
        self.assertEqual((base["ogre"]["vel"], base["aboleth"]["vel"]), (40, 10))
        # senza armatura: «30 ft. (40 ft. without armor)» e «…; 60 ft., fly 60 ft. without armor»
        self.assertEqual((base["oni, kuwa"]["vel"], base["giant, rune"]["vel"], base["oni, void yai"]["vel"]), (40, 50, 60))

    def test_il_3_5_non_cambia(self):
        self.assertEqual(S.dati("dnd35", "creature.costruzione")["movimento"]["armature"]["hide"]["ca"], 3)


class TestVelocitaPF1e(unittest.TestCase):
    def test_umano_senza_armatura(self):
        self.assertEqual(giudica("9 m"), ([], []))
        self.assertEqual(giudica("6 m"), ([(30, 20)], []))

    def test_la_pelle_e_la_maglia_hanno_gli_stessi_numeri_ma_non_la_categoria(self):
        # PRD: giaco di maglia (+4, Des 4) leggero, armatura di pelle (+4, Des 4) media: si distinguono dal nome
        self.assertEqual(giudica("9 m", ca="+4 chain shirt, +1 Des"), ([], []))
        self.assertEqual(giudica("6 m", ca="+4 hide, +1 Des"), ([], []))

    def test_l_armatura_pesante_rallenta_e_il_nano_no(self):
        self.assertEqual(giudica("6 m", ca="+9 full plate, +1 Des"), ([], []))
        self.assertEqual(giudica("9 m", ca="+9 full plate, +1 Des"), ([(20, 30)], []))
        self.assertEqual(giudica("6 m", razza="dwarf", ca="+9 full plate, +1 Des"), ([], []))

    def test_il_monaco_perde_la_velocita_in_armatura_e_con_lo_scudo(self):
        m = {"classe": "Monk 9", "dadi": "9d8+18"}
        self.assertEqual(giudica("18 m", **m), ([], []))
        # PRD, «Weapon and Armor Proficiency»: «wearing armor, using a shield…» perde la velocità (`scudo_toglie`).
        # R-246: la riga della CA legge anche i nomi PF1e degli scudi («shield, heavy steel» con la virgola,
        # «heavy steel shield», «scudo pesante di acciaio»): il monaco con lo scudo perde la velocità
        self.assertEqual(giudica("18 m", ca="+2 scudo pesante di acciaio, +1 Des", **m), ([(30, 60)], []))
        self.assertEqual(giudica("9 m", ca="+2 heavy steel shield, +1 Des", **m), ([], []))
        self.assertEqual(giudica("9 m", ca="+2 shield, heavy steel, +1 Des", **m), ([], []))
        self.assertEqual(giudica("9 m", ca="+4 chain shirt, +1 Des", **m), ([], []))

    def test_il_barbaro(self):
        b = {"classe": "Barbarian 4", "dadi": "4d12+8"}
        self.assertEqual(giudica("12 m", **b), ([], []))
        self.assertEqual(giudica("9 m", **b), ([(40, 30)], []))
        self.assertEqual(giudica("6 m", ca="+9 full plate, +1 Des", **b), ([], []))

    def test_l_armatura_scritta_senza_nome_e_un_dubbio(self):
        # Mastro Tariq (Giardino PF1e): «+11 armatura» e «armatura completa +2» solo nell'equipaggiamento
        v, n = giudica("6 m", ca="+11 armatura, +3 scudo, +1 deviazione")
        self.assertEqual((v, len(n)), ([], 1))
        self.assertIn("senza dire quale", n[0])
        # la velocità piena con quella CA non si può dire sbagliata: il dubbio c'è lo stesso solo se è ridotta
        self.assertEqual(giudica("9 m", ca="+11 armatura, +3 scudo, +1 deviazione"), ([], []))


class TestSenzaVelocitaATerra(unittest.TestCase):
    """R-247: le creature del PRD con solo volo o nuoto non hanno `vel`, e la scheda resta non verificabile."""

    def test_le_73_creature_senza_vel_sono_quelle_che_non_camminano(self):
        base = S.dati("pf1e", "creature.base")["creature_base"]
        senza = sorted(k for k, v in base.items() if "vel" not in v)
        self.assertEqual(len(senza), 73)   # 70 + 3 dei libri (lotto 5 di R-292): elementale dell'aria mitico, haunter e feeder

        for nome in ("shadow", "wraith", "shark", "whale", "elemental, air, large",
                     "elemental, air, mythic", "frightful haunter", "feeder in the depths"):
            self.assertIn(nome, senza)
        for nome in ("aboleth", "abaia"):                    # chi cammina ha la sua velocità
            self.assertIn("vel", base[nome])


if __name__ == "__main__":
    unittest.main()
