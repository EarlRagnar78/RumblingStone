"""I mostri epici 3.5 dell'SRD nelle creature base (R-400): ogni intestazione è una creatura nei dati o
un'esclusione motivata, e il controllo delle schede le legge."""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import verifica_scheda as V  # noqa: E402
from dmcore import creature_base as CB  # noqa: E402
from dmcore import sistemi as S  # noqa: E402

DATI = ROOT / "sistemi/dnd35/dati/creature_base_epiche.toml"
ESTRATTORE = ROOT / "plans/esperimenti/regole-senza-omissioni-2026-11-12/estrai_creature_base.py"
FONTI = ("epic-monsters-a-e.md", "epic-monsters-g-w.md")
#: le 52 intestazioni «## » dei due file dell'SRD (solo nomi)
INTESTAZIONI = (
    "Abomination", "Anaxim", "Atropal", "Chichimec", "Dream Larva", "Hecatoncheires", "Infernal", "Phaethon",
    "Phane", "Xixecal", "Behemoth", "Brachyurus", "Colossus", "Demilich", "Devastation Vermin",
    "Dragon, Advanced", "Dragon,Epic", "Elemental,Primal",
    "Genius Loci", "Gibbering Orb", "Gloom", "Golem", "Ha-Naga", "Hagunemnon (Protean)", "Hoary Hunter",
    "Hunefer", "Lavawight", "Legendary Animal", "Leshay", "Living Vault", "Mercane", "Mu Spore",
    "Neh-Thalggu (Brain Collector)", "Paragon Creature", "Prismasaurus", "Pseudonatural Troll",
    "Creating a Pseudonatural Creature", "Ruin Swarm", "Shadow of the Void", "Shape of Fire", "Sirrush",
    "Three-Headed Sirrush", "Tayellah", "Thorciasid", "Titan,Elder", "Treant,Elder",
    "Umbral Blot (Blackball)", "Uvuudaum", "Vermiurge", "Winterwight", "Worm That Walks",
    "Creating a Worm That Walks",
)


def dati() -> dict:
    with DATI.open("rb") as f:
        return tomllib.load(f)


def cartella_epic() -> "Path | None":
    trovate = sorted(Path.home().glob(".cache/rumblingstone/srd/srd-v3.5-md-*/epic"))
    return trovate[-1] if trovate else None


class TestCopertura(unittest.TestCase):
    def test_ogni_intestazione_e_creatura_o_esclusione_motivata(self):
        d = dati()
        con_creature = {v["voce"] for v in d["creature_base_epiche"].values()}
        escluse = d["escluse"]
        self.assertEqual(len(INTESTAZIONI), 52)
        self.assertEqual(con_creature | set(escluse), set(INTESTAZIONI))
        self.assertEqual(con_creature & set(escluse), set())
        for nome, motivo in escluse.items():
            self.assertGreater(len(motivo), 10, nome)

    def test_conti(self):
        d = dati()
        self.assertEqual((len(d["creature_base_epiche"]), len(d["escluse"])), (58, 7))

    def test_il_plugin_le_fonde_senza_coprire_altre_voci(self):
        epiche = set(dati()["creature_base_epiche"])
        d = S.dati("dnd35", "creature.base")
        self.assertEqual(epiche & (set(d["creature_base"]) | set(d["creature_base_dndtools"])), set())
        self.assertTrue(epiche <= set(CB.tabella("dnd35")))

    def test_forma_e_solo_nomi_e_numeri(self):
        for nome, v in dati()["creature_base_epiche"].items():
            self.assertTrue({"taglia", "tipo", "dv", "dado", "naturale", "gs", "fonte", "voce"} <= set(v), nome)
            self.assertIn(v["fonte"], FONTI)
            for x in [v["taglia"], v["tipo"], v["voce"], *v.get("sottotipi", [])]:
                self.assertLess(len(x), 40, nome)

    def test_campione_riletto_sulla_fonte(self):
        e = dati()["creature_base_epiche"]
        # migliaia nei dadi vita, sigla «–» nella taglia, «Con —»
        self.assertEqual((e["xixecal"]["dv"], e["xixecal"]["naturale"], e["xixecal"]["gs"]), (72, 55, 36))
        self.assertNotIn("cos", e["anaxim"]["car"])
        self.assertEqual(e["devastation scorpion"]["attacchi"]["claw"], {"dado": "10d10", "n": 2})
        self.assertEqual(e["devastation beetle"]["attacchi"]["bite"], {"dado": "25d10", "n": 1})
        self.assertEqual(e["ruin swarm"]["naturale"], 2)                      # riga «Armor Class»
        self.assertEqual(e["chichimec"]["attacchi"]["wing"], {"dado": "2d6", "n": 2})
        self.assertEqual(e["prismatic dragon, old"]["attacchi"]["bite"], {"dado": "4d8", "n": 1})
        self.assertEqual((e["force dragon, adult"]["dv"], e["force dragon, adult"]["naturale"]), (45, 44))
        self.assertEqual(set(e["flesh colossus"]["car"]), {"for", "des"})
        self.assertEqual(e["treant, elder"]["vel"], 60)
        self.assertNotIn("vel", e["shape of fire"])

    def test_i_numeri_non_scritti_sono_dichiarati(self):
        d = dati()
        for nome in ("three-headed sirrush", "flesh colossus", "chichimec", "infernal", "prismatic dragon, old"):
            self.assertIn(nome, d["incerti"])
        self.assertTrue(set(d["incerti"]) <= set(d["creature_base_epiche"]))


@unittest.skipUnless(cartella_epic(), "fonte SRD non in cache")
class TestFonte(unittest.TestCase):
    def test_le_intestazioni_sono_quelle_della_fonte(self):
        lette = []
        for f in FONTI:
            lette += re.findall(r"^## +(.+?) *$", (cartella_epic() / f).read_text("utf-8"), re.M)
        self.assertEqual(tuple(lette), INTESTAZIONI)

    def test_il_file_e_quello_che_l_estrattore_scrive(self):
        r = subprocess.run([sys.executable, "-I", str(ESTRATTORE), "epic", str(cartella_epic())],
                           capture_output=True, text=True, check=True)
        self.assertEqual(r.stdout, DATI.read_text("utf-8"))


SCHEDA = """# Prova
**Faction**: prova | **CR**: 25 | **Source**: SRD *Adamantine Golem* | **Status**: prova

```statblocco
gs: 25
tipo: Huge construct, N
ca: 37
ca-dettaglio: (-2 taglia, -1 Des, {naturale} naturale)
pf: 337
pf-dado: 54d10+40
ts: Temp +18, Rifl +17, Vol +18
attributi: For 51 Des 9 Cos — Int — Sag 11 Car 1
attacchi:
  - Mischia schianto +58 ({danno}+20)
```
"""


class TestLettore(unittest.TestCase):
    """`verifica_scheda` legge la base epica che la scheda dichiara."""

    def giudica(self, naturale="+30", danno="6d10") -> "set[str]":
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "prova.md"
            p.write_text(SCHEDA.format(naturale=naturale, danno=danno), encoding="utf-8")
            return {x["regola"] for x in V.creatura_base(p)[0] + V.danno(p)[0]}

    def test_lettore_la_dichiarazione_trova_la_creatura_epica(self):
        self.assertEqual(CB.dichiarata("SRD *Adamantine Golem*")[0], "adamantine golem")
        self.assertEqual(CB.dichiarata("SRD *Elder Treant* + Druido 2")[0], "treant, elder")

    def test_lettore_scheda_giusta_e_scheda_sbagliata(self):
        self.assertEqual(self.giudica(), set())
        self.assertIn("numero.CA.naturale", self.giudica(naturale="+20"))
        self.assertIn("numero.danno.dado", self.giudica(danno="4d10"))


if __name__ == "__main__":
    unittest.main()
