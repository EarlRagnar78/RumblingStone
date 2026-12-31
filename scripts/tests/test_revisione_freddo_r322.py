"""Revisione a freddo di R-322: sette difetti corretti, ciascuno con un test (ciò che non si legge dà None)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))

import verifica_talenti as V  # noqa: E402
from dmcore import danno as D  # noqa: E402

PC = {"gradi": {}, "divinita": "Silvanus", "razza": "Dwarf (Shield)", "regione": "The North",
      "classi": {"druid": 9}}


class PreraceNonSiLegge(unittest.TestCase):          # difetto 1
    def test_lista_di_razze_separate_da_virgole(self):
        pc = dict(PC, razza="Elf", regione=None)
        self.assertTrue(V.giudica_pcgen("PREMULT:1,[PRERACE:1,Dwarf,Elf]", pc, {})[0])

    def test_sottorazza_nel_pcg_soddisfa_la_razza_base(self):
        pc = dict(PC, razza="Dwarf (Shield)", regione=None)
        self.assertTrue(V.giudica_pcgen("PREMULT:1,[PRERACE:1,Dwarf]", pc, {})[0])

    def test_racesubtype_e_racetype_non_si_leggono(self):
        pc = dict(PC, regione=None)
        self.assertIsNone(V.giudica_pcgen("PREMULT:1,[RACESUBTYPE=Shield]", pc, {}))
        self.assertIsNone(V.giudica_pcgen("PREMULT:1,[PRERACETYPE:1,Humanoid]", pc, {}))

    def test_jolly_nella_razza_non_si_legge(self):
        pc = dict(PC, regione=None)
        self.assertIsNone(V.giudica_pcgen("PREMULT:1,[PRERACE:1,%]", pc, {}))


class PreclassNonSiLegge(unittest.TestCase):          # difetto 2
    def test_jolly_di_classe_non_si_legge(self):
        self.assertIsNone(V.giudica_pcgen("PRECLASS:1,Classe%=5", PC, {"druid": 9}))

    def test_spellcaster_non_si_legge(self):
        self.assertIsNone(V.giudica_pcgen("PRECLASS:1,SPELLCASTER(.Arcane)=3", PC, {"wizard": 5}))


class DatoAssente(unittest.TestCase):                 # difetto 3
    def test_regione_none_e_dato_assente(self):
        pc = dict(PC, regione="None", razza="Elf")
        self.assertIsNone(V.giudica_pcgen("PREMULT:1,[PRERACE:1,Elf],[PREREGION:Dalelands]", pc, {}))

    def test_divinita_none_e_dato_assente(self):
        self.assertIsNone(V.giudica_pcgen("PREDEITY:1,Tyr", dict(PC, divinita="None"), {}))

    def test_articolo_the_non_conta(self):
        pc = dict(PC, regione="The North", razza="Human")
        self.assertTrue(V.giudica_pcgen("PREMULT:1,[PREMULT:2,[PRERACE:1,Human],[PREREGION:North]]", pc, {})[0])


class GiudizioDopoLeGuardie(unittest.TestCase):       # difetto 4
    def test_senza_classi_il_pcgen_non_produce_violazioni(self):
        f = V.leggi(REPO / "Bestiario/png/avarthel-druido-cr9.md")
        f["livelli"] = {}
        viol, _ = V.verifica(f)
        self.assertEqual([v for v in viol if v["talento"] == "Strong Soul"], [])


class SoloLaBalistaSRD(unittest.TestCase):           # difetto 6
    def test_balista_leggera_non_e_la_balista_srd(self):
        self.assertIsNone(D.arma_di("balista leggera +5 (2d6)"))

    def test_balista_pesante_resta_la_balista_srd(self):
        self.assertEqual(D.arma_di("Distanza balista pesante perfetta")["dado"], "3d8")


class ClassiDueVersi(unittest.TestCase):              # difetto 7
    def test_pcg_con_meno_classi_della_scheda_non_vale(self):
        self.assertIsNone(V.pcgen_della_scheda(dict(PC, classi={"druid": 9}), {"druid": 9, "fighter": 1}))

    def test_pcg_con_classi_in_piu_non_vale(self):
        self.assertIsNone(V.pcgen_della_scheda(dict(PC, classi={"druid": 9, "fighter": 1}), {"druid": 9}))


class DadoDellaBalista(unittest.TestCase):
    def test_il_dado_della_macchina_d_assedio_non_scala_con_il_servente(self):
        from dmcore import danno
        for tipo in ("Gigante Grande", "Umanoide Medio", "Umanoide Piccolo"):
            with self.subTest(tipo=tipo):
                self.assertEqual(danno.giudica("Distanza balista pesante +0 (3d8/19-20)", 0, tipo=tipo), ([], []))


if __name__ == "__main__":
    unittest.main()


class PassoDiDadoFuoriTabella(unittest.TestCase):
    def test_shuriken_minuscolo_resta_non_verificabile(self):
        scarti, nv = D.giudica("Distanza shuriken +0 (1/19-20)", 0, tipo="Tiny humanoid")
        self.assertTrue(any("passo" in x["nota"] for x in nv))
        self.assertEqual([s for s in scarti if s["campo"] == "danno.dado"], [])
