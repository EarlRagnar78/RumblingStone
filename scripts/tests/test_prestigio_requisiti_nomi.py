"""R-401: i requisiti di prestigio che si riducono a nomi (divinità, lingua, regione, razza)."""
from __future__ import annotations

import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RADICE / "scripts"))
sys.path.insert(0, str(RADICE / "plans" / "esperimenti" / "regole-senza-omissioni-2026-11-12"))
import estrai_prestigio as E  # noqa: E402
from dmcore import prestigio as PR  # noqa: E402

#: somma dei `non_verificati` prima di R-401
PRIMA = 875


def _lst(classi: "dict[str, list[str]]") -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        libro = Path(tmp) / "un_libro"
        libro.mkdir()
        (libro / "x_classes.lst").write_text(
            "".join("\t".join([f"CLASS:{n}", "TYPE:PC.Prestige", *t]) + "\n" for n, t in classi.items()),
            encoding="utf-8")
        return E.da_pcgen(Path(tmp))


class Estrattore(unittest.TestCase):
    def test_divinita_lingua_regione(self):
        c = _lst({"a": ["PREDEITY:1,Tyr,Torm,Ilmater", "PRELANG:2,Celestial,Infernal", "PREREGION:1,Shaar"]})["a"]
        self.assertEqual(c["divinita"], ["tyr", "torm", "ilmater"])
        self.assertEqual(c["lingue"], [{"quanti": 2, "fra": ["celestial", "infernal"]}])
        self.assertEqual(c["regione"], ["shaar"])
        self.assertEqual(c["non_verificati"], 0)

    def test_quello_che_non_e_un_nome_resta_fuori(self):
        c = _lst({"a": ["PREDEITY:1,Y", "PREDEITY:1,PANTHEON.Mulhorandi", "!PREDEITY:1,Orcus", "PRELANG:4,ANY",
                        "PRERACE:1,RACETYPE=Dragon", "PRETEXT:Race: Any. Special: kill someone."]})["a"]
        self.assertFalse({"divinita", "lingue", "regione", "razza"} & set(c))
        self.assertEqual(c["non_verificati"], 6)

    def test_premult_di_soli_nomi(self):
        c = _lst({"a": ["PREMULT:1,[PREREGION:Anauroch],[PREREGION:The North]"],
                  "b": ["PREMULT:1,[PRERACE:1,Elf%,Half-Elf],[PRERACE:1,RACESUBTYPE=Elf]"],
                  "c": ["PREMULT:1,[PREREGION:Thay],[PRESKILL:1,Knowledge (Thay)=2]"]})
        self.assertEqual((c["a"]["regione"], c["a"]["non_verificati"]), (["anauroch", "the north"], 0))
        self.assertEqual((c["b"]["razza"], c["b"]["non_verificati"]), (["elf", "half-elf"], 0))
        self.assertEqual(c["c"]["non_verificati"], 1)          # regione **o** gradi: non è un nome

    def test_pretext(self):
        # un PRETEXT che è solo un nome si riduce; dentro un testo più lungo il nome entra e il conto resta
        c = _lst({"a": ["PRETEXT:Region - Spine of the World"], "b": ["PRETEXT:Human from Thay"],
                  "c": ["PRETEXT:Race: Drow. Language: Abyssal. Patron: Talos. Special: parole del manuale."]})
        self.assertEqual((c["a"]["regione"], c["a"]["non_verificati"]), (["spine of the world"], 0))
        self.assertEqual((c["b"]["regione"], c["b"]["razza"], c["b"]["non_verificati"]), (["thay"], ["human"], 0))
        self.assertEqual((c["c"]["razza"], c["c"]["lingue"], c["c"]["divinita"], c["c"]["non_verificati"]),
                         (["drow"], [{"quanti": 1, "fra": ["abyssal"]}], ["talos"], 1))
        self.assertNotIn("parole", repr(c["c"]))

    def test_le_lingue_dell_srd(self):
        c = E._da_voci([("Languages", "Draconic.")], "x")
        self.assertEqual((c["lingue"], c["non_verificati"]), ([{"quanti": 1, "fra": ["draconic"]}], 0))


class Dati(unittest.TestCase):
    def test_i_nomi_sono_nei_dati(self):
        self.assertEqual(PR.classe("hammer of moradin")["divinita"], ["moradin"])
        self.assertIn("draconic", PR.classe("dragon disciple")["lingue"][0]["fra"])
        self.assertIn("rashemen", {r for c in PR.requisiti()["prestigio"].values() for r in c.get("regione", ())})

    def test_il_conto_dei_non_verificati_cala(self):
        self.assertLess(sum(c["non_verificati"] for c in PR.requisiti()["prestigio"].values()), PRIMA - 60)

    def test_le_errata_stanno_sopra(self):
        # Player's Guide to Faerûn, errata p. 75: tolto il requisito di regione
        self.assertNotIn("regione", PR.classe("spellguard of silverymoon"))

    def test_solo_nomi(self):
        for n, c in PR.requisiti()["prestigio"].items():
            nomi = [*c.get("divinita", ()), *c.get("regione", ()), *(x for g in c.get("lingue", ()) for x in g["fra"])]
            for x in nomi:
                self.assertTrue(len(x.split()) <= 5 and not set(x) & set(".:;=[]%"), (n, x))

    def test_le_righe_corrette_a_mano_restano(self):
        self.assertEqual(PR.classe("deep diviner")["non_verificati"], 0)
        self.assertIn("arkalseif", PR.classe("deep diviner")["fonte"])


if __name__ == "__main__":
    unittest.main()
