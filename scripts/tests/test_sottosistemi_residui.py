"""R-221: i sottosistemi residui entrano nei dati solo come nomi e numeri, con la loro fonte.

Primo giro: le manovre dei Tome of Battle per nome (disciplina, tipo, livello), da due fonti
per dato o da una sola dichiarata (ADR-0126 addendum 2026-12-10, D-D). Nessuna descrizione
copiata: la chiave `desc` non deve esistere in nessuna voce.
"""
from __future__ import annotations

import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATI = ROOT / "sistemi" / "dnd35" / "dati" / "sottosistemi_residui.toml"

CHIAVI_AMMESSE = {"nome", "disciplina", "tipo", "livello", "fonti"}
FONTI_AMMESSE = {"dndtools", "pcgen"}
DISCIPLINE = {
    "Desert Wind", "Devoted Spirit", "Diamond Mind", "Iron Heart", "Setting Sun",
    "Shadow Hand", "Stone Dragon", "Tiger Claw", "White Raven",
}
TIPI = {"Strike", "Boost", "Counter", "Stance"}


class SottosistemiResiduiTob(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = tomllib.loads(DATI.read_text(encoding="utf-8"))
        cls.tob = cls.d["tob"]
        cls.m = cls.tob["manovre"]

    def test_le_nove_discipline_ci_sono_tutte(self):
        self.assertEqual({v["disciplina"] for v in self.m}, DISCIPLINE)

    def test_solo_nomi_numeri_e_fonti(self):
        for v in self.m:
            self.assertLessEqual(set(v), CHIAVI_AMMESSE, v.get("nome"))
            self.assertNotIn("desc", v)

    def test_tipo_e_livello_validi(self):
        for v in self.m:
            self.assertIn(v["tipo"], TIPI, v["nome"])
            self.assertTrue(1 <= v["livello"] <= 9, v["nome"])

    def test_nessun_duplicato_per_disciplina(self):
        chiavi = [(v["disciplina"], v["nome"]) for v in self.m]
        self.assertEqual(len(chiavi), len(set(chiavi)))

    def test_ogni_voce_ha_fonti_dichiarate(self):
        for v in self.m:
            self.assertTrue(v["fonti"], v["nome"])
            self.assertLessEqual(set(v["fonti"]), FONTI_AMMESSE, v["nome"])

    def test_il_conto_dichiarato_torna(self):
        conti = self.tob["conti"]
        due = [v for v in self.m if set(v["fonti"]) == FONTI_AMMESSE]
        una = [v for v in self.m if len(v["fonti"]) == 1]
        self.assertEqual(conti["voci"], len(self.m))
        self.assertEqual(conti["con_due_fonti"], len(due))
        self.assertEqual(conti["con_una_fonte"], len(una))
        self.assertEqual(conti["con_due_fonti"] + conti["con_una_fonte"], conti["voci"])

    def test_discordanze_sono_dichiarate_non_risolte_in_silenzio(self):
        # una voce su cui le due fonti non concordano non entra fra le voci: sta nell'elenco
        self.assertIsInstance(self.tob["discordanze"], list)
        nomi = {v["nome"] for v in self.m}
        for d in self.tob["discordanze"]:
            self.assertNotIn(d["nome"], nomi)

    def test_ancora_nota_burning_brand(self):
        # 2° livello, Desert Wind, boost: riscontrato su due fonti (dndtools e PCGen)
        trovate = [v for v in self.m if v["nome"] == "Burning Brand"]
        self.assertEqual(len(trovate), 1)
        v = trovate[0]
        self.assertEqual((v["disciplina"], v["tipo"], v["livello"]), ("Desert Wind", "Boost", 2))
        self.assertEqual(set(v["fonti"]), FONTI_AMMESSE)

    def test_fonti_dichiarate_nel_file(self):
        self.assertIn("dndtools", self.tob["fonti"])
        self.assertIn("pcgen", self.tob["fonti"])

    def test_non_coperti_dichiarati(self):
        # sottosistemi che questo giro non copre: restano scritti, non inventati
        non = self.d["non_coperti"]
        nomi = {x["sottosistema"] for x in non}
        self.assertEqual(nomi, {"truename", "patto", "ombra", "incarnum", "poteri_psionici_per_nome"})


if __name__ == "__main__":
    unittest.main()
