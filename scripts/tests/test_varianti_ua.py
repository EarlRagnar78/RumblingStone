"""R-408: le varianti di classe di Unearthed Arcana come opzioni spente, nomi e numeri."""
from __future__ import annotations

import contextlib
import importlib.util
import io
import os
import sys
import tomllib
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import regola_consulta as cli  # noqa: E402

DATI = ROOT / "sistemi" / "dnd35" / "dati"


def _toml(nome):
    return tomllib.loads((DATI / nome).read_text(encoding="utf-8"))


def _voci():
    return _toml("varianti_ua.toml")["varianti_classe"]


def _estrattore():
    p = ROOT / "plans" / "esperimenti" / "r408-varianti-ua" / "estrai_varianti_ua.py"
    spec = importlib.util.spec_from_file_location("estrai_varianti_ua", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Dati(unittest.TestCase):
    def test_conti_per_gruppo(self):
        self.assertEqual(dict(Counter(x["gruppo"] for x in _voci())), {
            "totem del barbaro": 10, "ira del barbaro": 2, "variante del bardo": 1,
            "stile di combattimento del monaco": 8, "privilegio alternativo": 13, "specialista mago": 24})

    def test_tutte_spente_e_solo_nomi_e_numeri(self):
        ammesse = {"nome", "classe", "specialista", "gruppo", "pagina", "sostituisce", "concede", "spenta"}
        for x in _voci():
            self.assertIs(x["spenta"], True, x["nome"])
            self.assertEqual(set(x) - ammesse, set(), x["nome"])
            self.assertTrue(x["classe"], x["nome"])

    def test_nessuna_classe_dei_manuali_duplicata(self):
        # «hunter» è anche una classe di un altro manuale: contano le sole classi di Unearthed Arcana
        classi = {n for f in ("classi_manuali", "classi_nomi") for n, x in _toml(f + ".toml")[f].items()
                  if x.get("libro") == "Unearthed Arcana"}
        self.assertIn("battle sorcerer", classi)
        self.assertEqual({x["nome"].lower() for x in _voci()} & classi, set())

    def test_voci_note(self):
        v = {x["nome"]: x for x in _voci()}
        ape = v["Ape"]
        self.assertEqual((ape["classe"], ape["pagina"]), ("Barbarian", 48))
        self.assertIn({"nome": "Climb (Full)", "livello": 5}, ape["concede"])
        self.assertIn("Uncanny Dodge", ape["sostituisce"])
        self.assertIn({"nome": "Spring Attack", "livello": 6}, v["Cobra Strike"]["concede"])
        r = v["Resistance to Energy"]
        self.assertEqual((r["classe"], r["specialista"], r["sostituisce"]), ("Wizard", "Abjurer", ["Summon Familiar"]))
        self.assertEqual(v["Sneak Attack Fighter"]["sostituisce"], ["Bonus Feats"])


class Lettore(unittest.TestCase):
    def test_regola_le_mostra_spente(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = cli.main(["varianti-classe", "Ape", "--sistema", "dnd35"])
        self.assertEqual(rc, 0)
        self.assertIn("spenta: sì", out.getvalue())

    def test_pf1e_non_le_ha(self):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(["varianti-classe", "--sistema", "pf1e"]), 3)


class Estrattore(unittest.TestCase):
    RIGA = ("Ape\t\tKEY:Totem Barbarian ~ Ape\tCATEGORY:ACF\tDESC:testo\tTYPE:Totem Barbarian.BarbarianTrapSense\t"
            "ABILITY:Barbarian Class Feature|AUTOMATIC|Ape Totem ~ Climb (Full)|PREVARGTEQ:BarbarianLVL,5\t"
            "SOURCEPAGE:p.48")

    def test_una_riga_lst_diventa_una_voce_senza_testo(self):
        self.assertEqual(_estrattore().voce(self.RIGA), {
            "nome": "Ape", "classe": "Barbarian", "gruppo": "totem del barbaro", "pagina": 48,
            "sostituisce": ["Trap Sense"], "concede": [{"nome": "Climb (Full)", "livello": 5}], "spenta": True})

    def test_le_righe_base_e_quelle_non_acf_si_saltano(self):
        e = _estrattore()
        self.assertIsNone(e.voce("Rage\tKEY:Rage Choice ~ Rage\tCATEGORY:ACF\tTYPE:Internal.RageChoice"))
        self.assertIsNone(e.voce("Lore\tCATEGORY:Special Ability\tTYPE:SpecialQuality"))

    def test_il_toml_e_quello_che_l_estrattore_produce(self):
        d = os.environ.get("RS_PCGEN")
        if not d:
            self.skipTest("clone PCGen non impostato (RS_PCGEN)")
        self.assertEqual(_estrattore().main([d, "--check"]), 0)


if __name__ == "__main__":
    unittest.main()
