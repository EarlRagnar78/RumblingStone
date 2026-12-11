"""riscontro_libro.py e il riscontro col libro in verifica_scheda (R-228).

Il libro (copia personale, con filigrana) non è nel repo e i test non lo usano: provano il
confronto su dati finti e il registro, che deve avere solo esito, pagina e ricetta.
"""
from __future__ import annotations

import re
import sys
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import riscontro_libro as RL  # noqa: E402
import verifica_scheda as V  # noqa: E402

ESITI = {"torna", "potenziato", "regola", "scarto", "non_letto"}


def _libro(tipo="Hobgoblin warrior 2", gs="1", **campi):
    base = {"ca": "18", "pf": "13", "dv": "2", "velocita": "20", "tipo": tipo,
            "str": "13", "dex": "13", "con": "14", "int": "10", "wis": "9", "cha": "8"}
    base.update(campi)
    return {"pagina": 1, "gs": gs, "campi": base}


def _scheda(tipo="Medium humanoid (goblinoid), Warrior 3, LE", gs="2", **campi):
    base = {"gs": gs, "ca": "19", "pf": "23", "tipo": tipo, "dv": "3", "velocita": "20",
            "str": "13", "dex": "13", "con": "14", "int": "10", "wis": "9", "cha": "8"}
    base.update(campi)
    return base


class Confronto(unittest.TestCase):
    def test_classi_del_libro(self):
        self.assertEqual(RL.classi_del_libro("Hobgoblin cleric 7/warpriest* 1 *See Complete Divine page 74"),
                         {"cleric": 7, "warpriest": 1})
        self.assertEqual(RL.classi_del_libro("Male human fighter 7"), {"fighter": 7})

    def test_classi_della_scheda_in_italiano(self):
        self.assertEqual(RL.classi_della_scheda("Medium humanoid (human), Guerriero 6 / Esperto 2, LG"),
                         {"fighter": 6, "expert": 2})

    def test_livello_in_piu_e_potenziato_non_scarto(self):
        esiti, ricetta = RL.confronta(_libro(), _scheda())
        self.assertEqual(esiti["velocita"], "torna")
        self.assertEqual(esiti["gs"], "potenziato")
        self.assertIn("(+1 livelli)", ricetta)

    def test_la_ca_con_la_stessa_destrezza_e_scarto_anche_se_i_livelli_crescono(self):
        esiti, _ = RL.confronta(_libro(), _scheda())
        self.assertEqual(esiti["ca"], "scarto")

    def test_la_ca_con_destrezza_diversa_e_potenziato(self):
        esiti, _ = RL.confronta(_libro(), _scheda(dex="15"))
        self.assertEqual(esiti["ca"], "potenziato")

    def test_stessi_livelli_numero_diverso_e_scarto(self):
        esiti, _ = RL.confronta(_libro(), _scheda(tipo="Medium humanoid, Warrior 2, LE", dv="2", ca="20"))
        self.assertEqual(esiti["ca"], "scarto")
        self.assertEqual(esiti["livelli"], "torna")

    def test_creatura_senza_classe_si_confronta_per_dadi_vita(self):
        esiti, ricetta = RL.confronta(_libro(tipo=None, dv="7"), _scheda(tipo="Medium outsider", dv="14"))
        self.assertEqual(esiti["livelli"], "potenziato")
        self.assertIn("+7 DV", ricetta)

    def test_senza_il_pdf_esce_zero(self):
        self.assertEqual(RL.main(["--pdf", "/non/esiste.pdf"]), 0)


class Registro(unittest.TestCase):
    def setUp(self):
        with RL.REGISTRO.open("rb") as f:
            self.voci = tomllib.load(f)["scheda"]

    def test_ogni_scheda_esiste_e_ha_solo_esito_pagina_ricetta(self):
        for file, v in self.voci.items():
            self.assertTrue((ROOT / file).exists(), file)
            self.assertEqual(set(v), {"libro", "pagina", "ricetta", "esito"}, file)
            self.assertGreater(v["pagina"], 0, file)
            self.assertLessEqual(set(v["esito"].values()), ESITI, file)

    def test_la_ricetta_non_e_testo_del_libro(self):
        schema = re.compile(r"^libro: [\w ,?]+ → scheda: [\w ,?]+( \(\+\d+ (livelli|DV)\))?$")
        for file, v in self.voci.items():
            self.assertRegex(v["ricetta"], schema, file)
            self.assertLess(len(v["ricetta"]), 100, file)

    def test_niente_filigrana_ne_ordine_nel_registro(self):
        testo = RL.REGISTRO.read_text(encoding="utf-8")
        self.assertNotRegex(testo, r"Order #|\(Order|@[\w.]+\.\w+")


class CaEClasse(unittest.TestCase):
    def test_ca_diversa_con_le_voci_elencate_e_una_regola(self):
        libro = _libro(ca="15", tipo="Hobgoblin monk 4")
        s = _scheda(tipo="Medium humanoid (goblinoid), Monk 7, LE", ca="19",
                    ca_dettaglio="touch 17, flat-footed 17 (+2 Des, +2 Sag, +2 bonus del monaco, +2 bracciali, +1 anello)")
        esiti, _ = RL.confronta(libro, s)
        self.assertEqual(esiti["ca"], "regola")

    def test_ca_diversa_senza_voci_resta_uno_scarto(self):
        libro = _libro(ca="15", tipo="Hobgoblin monk 4")
        s = _scheda(tipo="Medium humanoid (goblinoid), Monk 4, LE", ca="19", dv="4", ca_dettaglio="touch 17, flat-footed 16")
        esiti, _ = RL.confronta(libro, s)
        self.assertEqual(esiti["ca"], "scarto")

    def test_popolano_diventa_combattente_a_pari_livelli(self):
        libro = _libro(tipo="Human commoner 1", dv="1", ca="12")
        s = _scheda(tipo="Warrior 1", dv="1", ca="15")
        esiti, ricetta = RL.confronta(libro, s)
        self.assertEqual(esiti["livelli"], "potenziato")
        self.assertIn("commoner 1 → scheda: warrior 1", ricetta)


class ChiusuraSulLibro(unittest.TestCase):
    def test_chiude_solo_la_velocita_che_torna(self):
        f = "Bestiario/mostri/hobgoblin-regular-warrior3-cr2.md"
        voci = [{"file": f, "riga": 17, "verifica": "velocita", "fonte": "srd", "regola": "numero.velocita", "testo": "x"},
                {"file": f, "riga": 11, "verifica": "numeri", "fonte": "srd", "regola": "numero.CA", "testo": "y"}]
        restano, chiuse = V.dal_libro(voci)
        self.assertEqual([v["regola"] for v in restano], ["numero.CA"])
        self.assertEqual([v["regola"] for v in chiuse], ["numero.velocita"])
        self.assertTrue(chiuse[0]["fonte"].startswith("libro RHoD p."))

    def test_una_scheda_fuori_dal_registro_non_cambia(self):
        voce = {"file": "Bestiario/mostri/altro.md", "riga": 1, "verifica": "velocita", "fonte": "srd",
                "regola": "numero.velocita", "testo": "z"}
        self.assertEqual(V.dal_libro([voce]), ([voce], []))


class DannoEGsDallaRicetta(unittest.TestCase):
    """Una creatura del libro avanzata di DV, taglia e modello (R-228, ADR-0182)."""

    def _bestia(self, **campi):
        base = {"categoria": "magical beast", "taglia": "Large", "dv": "10", "dadi": ["2d6", "1d8"]}
        base.update(campi)
        return {"pagina": 1, "gs": "7", "campi": base}

    def test_gs_dai_dv_dalla_taglia_e_dal_modello(self):
        lib = self._bestia()
        # +2 DV non cambiano il GS (1 ogni 3), il mezzo-drago dà +2
        self.assertEqual(RL.gs_da_ricetta(lib, {"dv": "12", "taglia": "Grande", "tipo": "Large dragon (half-dragon), LE"}), 9)
        # +9 DV (+3), taglia Enorme (+1), mezzo-drago (+2)
        self.assertEqual(RL.gs_da_ricetta(lib, {"dv": "19", "taglia": "Enorme", "tipo": "Huge dragon (half-dragon), LE"}), 13)
        # senza modello e senza DV in più il GS è quello del libro
        self.assertEqual(RL.gs_da_ricetta(lib, {"dv": "10", "taglia": "Grande", "tipo": "Large magical beast"}), 7)

    def test_gs_non_si_dice_se_la_base_non_e_una_bestia_magica(self):
        lib = self._bestia(categoria="humanoid")
        self.assertIsNone(RL.gs_da_ricetta(lib, {"dv": "12", "taglia": "Grande", "tipo": "x"}))

    def test_danno_del_libro_alla_taglia_della_scheda_e_artigli_del_modello(self):
        lib = self._bestia()
        grande = {"taglia": "Grande", "tipo": "Large dragon (half-dragon)", "dadi": ["2d6", "1d8", "1d6"]}
        self.assertEqual(RL.danno_da_ricetta(lib, grande), "torna")
        enorme = {"taglia": "Enorme", "tipo": "Huge dragon (half-dragon)", "dadi": ["3d6", "2d6", "1d8"]}
        self.assertEqual(RL.danno_da_ricetta(lib, enorme), "torna")

    def test_un_dado_diverso_e_uno_scarto(self):
        lib = self._bestia()
        strano = {"taglia": "Grande", "tipo": "Large dragon (half-dragon)", "dadi": ["2d8", "1d8", "1d6"]}
        self.assertEqual(RL.danno_da_ricetta(lib, strano), "scarto")

    def test_il_registro_chiude_danno_e_gs_solo_se_tornano(self):
        f = "Bestiario/mostri/razorfiend-green-cr9.md"
        voci = [{"file": f, "riga": 3, "verifica": "grado_di_sfida", "fonte": "srd", "regola": "numero.gs", "testo": "a"},
                {"file": f, "riga": 18, "verifica": "numeri", "fonte": "srd", "regola": "numero.danno", "testo": "b"},
                {"file": f, "riga": 11, "verifica": "numeri", "fonte": "srd", "regola": "numero.CA", "testo": "c"}]
        restano, chiuse = V.dal_libro(voci)
        self.assertEqual(sorted(v["regola"] for v in chiuse), ["numero.danno", "numero.gs"])
        self.assertEqual([v["regola"] for v in restano], ["numero.CA"])


if __name__ == "__main__":
    unittest.main()
