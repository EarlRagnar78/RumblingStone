"""R-231: resistenza agli incantesimi, riduzione del danno e immunità dei tipi si giudicano anche per il PF1e (PRD)."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import verifica_scheda as V  # noqa: E402
from dmcore import sistemi as S  # noqa: E402
from tests.test_linguaggi_pf1e import SCHEDA  # noqa: E402


def giudica(coda, razza="human", classe="Barbarian 9", dadi="9d12+18", tipo=None):
    testo = SCHEDA.format(razza=razza, classe=classe, dadi=dadi, coda=coda)
    if tipo:
        testo = testo.replace("Medium humanoid", tipo, 1)
    with tempfile.TemporaryDirectory() as d:
        q = Path(d) / "prova-pf1e-cr4.md"
        q.write_text(testo, encoding="utf-8")
        if V.L.leggi(q) is None:
            raise AssertionError("la scheda di prova non si legge")
        v, n = V.difese(q)
    return [(x["regola"], x["atteso"]) for x in v], n


class TestDatiDifesePf1e(unittest.TestCase):
    def test_dati_dal_prd(self):
        d = S.dati("pf1e", "creature.costruzione")["difese"]
        self.assertEqual(d["ri"]["razze"], {"drow": 6, "svirfneblin": 11})
        self.assertEqual(d["ri"]["classi"], {"monk": {"dal": 13, "piu": 10}})
        self.assertEqual(d["rd"]["classi"]["barbarian"]["per_livello"],
                         [0, 0, 0, 0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5, 5])
        self.assertIn("sanguinamento", d["immunita"]["tipi"]["undead"])       # il PF1e aggiunge il sanguinamento
        self.assertNotIn("sanguinamento", S.dati("dnd35", "creature.costruzione")["difese"]["immunita"]["tipi"]["undead"])
        self.assertEqual(d["immunita"]["tipi"]["dragon"], ["sonno", "paralisi"])

    def test_il_3_5_non_cambia(self):
        d = S.dati("dnd35", "creature.costruzione")["difese"]
        self.assertEqual(d["rd"]["classi"]["barbarian"]["per_livello"][6], 1)  
        self.assertEqual(d["ri"]["razze"]["drow"], 11)


class TestDifesePf1e(unittest.TestCase):
    def test_il_barbaro_ha_la_rd_dal_7(self):
        v, _ = giudica("**RD** nessuna")
        self.assertEqual(v, [("numero.RD", 1)])
        self.assertEqual(giudica("**RD** 1/—"), ([], []))
        v, _ = giudica("**RD** 2/—")
        self.assertEqual(v, [("numero.RD", 1)])
        self.assertEqual(giudica("niente", classe="Barbarian 6", dadi="6d12+12"), ([], []))

    def test_il_monaco_ha_la_ri_dal_13(self):
        v, _ = giudica("niente", classe="Monk 13", dadi="13d8+26")
        self.assertEqual(v, [("numero.RI", 23)])
        self.assertEqual(giudica("**RI** 23", classe="Monk 13", dadi="13d8+26"), ([], []))
        self.assertEqual(giudica("niente", classe="Monk 12", dadi="12d8+24"), ([], []))

    def test_il_drow_ha_ri_6_piu_i_livelli(self):
        v, _ = giudica("niente", razza="drow", classe="Fighter 3", dadi="3d10+6")
        self.assertEqual(v, [("numero.RI", 9)])
        self.assertEqual(giudica("**RI** 9", razza="drow", classe="Fighter 3", dadi="3d10+6"), ([], []))

    def test_il_costrutto_con_intelligenza_resta_immune_alla_mente(self):
        coda = "Immune: veleno, sonno, paralisi, stordimento, malattia, effetti di morte, necromanzia, sanguinamento"
        v, _ = giudica(coda, classe="Fighter 3", dadi="3d10+6", tipo="Medium construct")
        self.assertEqual(len(v), 1)
        self.assertIn("influenza mentale", v[0][1])

    def test_i_non_morti_sono_immuni_al_sanguinamento(self):
        v, _ = giudica("Immune: influenza mentale, veleno, sonno, paralisi, stordimento, malattia, effetti di morte",
                       classe="Fighter 3", dadi="3d10+6", tipo="Medium undead")
        self.assertEqual(len(v), 1)
        self.assertEqual(v[0][0], "tratti.immunita")
        self.assertIn("sanguinamento", v[0][1])
        self.assertEqual(giudica("tratti dei non morti", classe="Fighter 3", dadi="3d10+6", tipo="Medium undead"),
                         ([], []))


if __name__ == "__main__":
    unittest.main()
