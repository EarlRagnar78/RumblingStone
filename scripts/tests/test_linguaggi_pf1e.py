"""R-224: i linguaggi automatici di razza e classe si giudicano anche per il PF1e (PRD, «Languages» delle razze del Core)."""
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
ca: 11
ca-dettaglio: contatto 11, colto alla sprovvista 10 (+1 Des)
pf: 30
pf-dado: {dadi}
ts: Temp +6, Rifl +2, Vol +2
attributi: For 16 Des 12 Cos 14 Int 10 Sag 12 Car 8
velocita: 9 m
iniziativa: +1
attacchi:
  - Mischia spada lunga +7 (1d8+3/19-20)
voci:
  - Talenti: Attacco Poderoso, Incalzare
```
{coda}
"""


def giudica(coda, razza="gnome", classe="Fighter 3", dadi="3d10+6"):
    with tempfile.TemporaryDirectory() as d:
        q = Path(d) / "prova-pf1e-cr4.md"
        q.write_text(SCHEDA.format(razza=razza, classe=classe, dadi=dadi, coda=coda), encoding="utf-8")
        if V.L.leggi(q) is None:
            raise AssertionError("la scheda di prova non si legge")
        v, n = V.linguaggi(q)
    return [(x["regola"], x["atteso"]) for x in v], n


class TestDati(unittest.TestCase):
    def test_razze_e_druido(self):
        d = S.dati("pf1e", "creature.costruzione")["linguaggi"]
        core = {k: v for k, v in d["razze"].items() if k in ("dwarf", "elf", "gnome", "half-elf", "halfling", "half-orc", "human")}
        self.assertEqual(core, {"dwarf": ["Common", "Dwarven"], "elf": ["Common", "Elven"],
                                      "gnome": ["Common", "Gnome", "Sylvan"], "half-elf": ["Common", "Elven"],
                                      "halfling": ["Common", "Halfling"], "half-orc": ["Common", "Orc"],
                                      "human": ["Common"]})
        self.assertEqual(d["classi"], {"druid": ["Druidic"]})
        for voci in list(d["razze"].values()) + list(d["classi"].values()):
            self.assertLessEqual(set(voci), set(d["nomi"]))

    def test_il_3_5_non_cambia(self):
        self.assertEqual(S.dati("dnd35", "creature.costruzione")["linguaggi"]["razze"]["gnome"], ["Common", "Gnome"])


class TestLinguaggiPF1e(unittest.TestCase):
    def test_il_gnomo_parla_anche_silvano(self):
        self.assertEqual(giudica("**Linguaggi** Comune, Gnomesco, Silvano"), ([], []))
        v, n = giudica("**Linguaggi** Comune, Gnomesco")          # nel 3.5 sarebbe giusto
        self.assertEqual(v, [("tratti.linguaggi", ["Common", "Gnome", "Sylvan"])])

    def test_lingue_in_inglese_e_a_scelta(self):
        self.assertEqual(giudica("**Languages**: Common, Dwarven, Giant", razza="dwarf"), ([], []))
        v, _ = giudica("**Linguaggi** Comune, Gigante", razza="dwarf")
        self.assertEqual(v, [("tratti.linguaggi", ["Common", "Dwarven"])])

    def test_il_druido_conosce_il_druidico(self):
        v, _ = giudica("**Linguaggi** Comune", razza="human", classe="Druid 3", dadi="3d8+6")
        self.assertEqual(v, [("tratti.linguaggi", ["Common", "Druidic"])])
        self.assertEqual(giudica("**Linguaggi** Comune, Druidico", razza="human", classe="Druid 3", dadi="3d8+6"),
                         ([], []))

    def test_una_razza_fuori_dal_core_non_si_giudica(self):
        self.assertEqual(giudica("**Linguaggi** Comune", razza="tiefling"), ([], []))


if __name__ == "__main__":
    unittest.main()
