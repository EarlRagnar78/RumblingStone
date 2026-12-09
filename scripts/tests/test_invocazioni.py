"""verifica_scheda: Warlock e Swordsage (ADR-0126, lotto 9, seconda parte)."""
from __future__ import annotations

import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import verifica_scheda as V  # noqa: E402

DATI = tomllib.loads((ROOT / "sistemi" / "dnd35" / "dati" / "invocazioni.toml").read_text(encoding="utf-8"))

SCHEDA = """# Artemis
**Sistema:** D&D 3.5
**Razza/Classe**: Umano Warlock {liv}
{riga}
"""


def esegui(testo: str):
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "scheda.md"
        p.write_text(testo, encoding="utf-8")
        return V.invocazioni(p)


class Dati(unittest.TestCase):
    def test_tabella_del_warlock(self):
        w = DATI["warlock"]
        self.assertEqual(w["fonti"], 2)
        for k in ("blast", "rd", "invocazioni_conosciute"):
            self.assertEqual(len(w[k]), 20)
        self.assertEqual((w["blast"][5], w["invocazioni_conosciute"][5], w["rd"][5]), (3, 4, 1))      # 6°
        self.assertEqual((w["blast"][12], w["invocazioni_conosciute"][12], w["rd"][12]), (6, 8, 3))    # 13°
        self.assertEqual(w["blast"][19], 9)

    def test_rd_con_la_formula_di_pcgen(self):
        for liv, rd in enumerate(DATI["warlock"]["rd"], 1):
            self.assertEqual(rd, (liv + 1) // 4 if liv >= 3 else 0)

    def test_swordsage_una_sola_fonte(self):
        s = DATI["swordsage"]
        self.assertEqual(s["fonti"], 1)
        self.assertEqual((s["manovre_conosciute"][0], s["manovre_pronte"][0], s["stanze"][0]), (6, 4, 1))
        self.assertEqual((s["manovre_conosciute"][1], s["stanze"][1]), (7, 2))      # 2°


class Warlock(unittest.TestCase):
    def test_giusto(self):
        v, n = esegui(SCHEDA.format(liv=13, riga="**Eldritch Blast:** 6d6"))
        self.assertEqual((v, n), ([], []))

    def test_dadi_sbagliati(self):
        v, _ = esegui(SCHEDA.format(liv=13, riga="**Eldritch Blast:** 7d6"))
        self.assertEqual([(x["atteso"], x["ha"]) for x in v], [(6, 7)])

    def test_dadi_in_piu_scritti_a_parte_non_contano(self):
        v, _ = esegui(SCHEDA.format(liv=13, riga="- Eldritch Blast 6d6 + 1d6 fuoco\n- Frigid Blast (Eldritch Blast +6d6 freddo)"))
        self.assertEqual(v, [])

    def test_invocazioni_sbagliate(self):
        v, _ = esegui(SCHEDA.format(liv=13, riga="**Invocazioni Known (7 totali, livello 13):**"))
        self.assertEqual([(x["atteso"], x["ha"]) for x in v], [(8, 7)])

    def test_talento_extra_invocation_non_giudica_il_conto(self):
        v, n = esegui(SCHEDA.format(liv=13, riga="Talenti: Extra Invocation\n**Invocazioni Known (7 totali):**"))
        self.assertEqual(v, [])
        self.assertEqual(len(n), 1)

    def test_extra_invocation_non_tocca_i_dadi(self):
        v, _ = esegui(SCHEDA.format(liv=13, riga="Talenti: Extra Invocation\n**Eldritch Blast:** 7d6"))
        self.assertEqual(len(v), 1)

    def test_classe_di_prestigio_non_si_giudica(self):
        v, n = esegui(SCHEDA.format(liv=13, riga="Eldritch Disciple 2\nEldritch Blast 9d6"))
        self.assertEqual(v, [])
        self.assertEqual(len(n), 1)

    def test_due_livelli_di_warlock(self):
        v, n = esegui(SCHEDA.format(liv=13, riga="Il rivale è Warlock 7\nEldritch Blast 4d6"))
        self.assertEqual(v, [])
        self.assertEqual(len(n), 1)

    def test_era_e_note_non_si_leggono(self):
        v, n = esegui(SCHEDA.format(liv=13, riga="- era: Eldritch Blast 7d6\n> Eldritch Blast 9d6"))
        self.assertEqual((v, len(n)), ([], 1))      # il numero «era:» tace, la nota si dichiara

    def test_senza_warlock_il_blast_e_dichiarato(self):
        v, n = esegui("# Orco\n**Sistema:** D&D 3.5\nEldritch Blast 3d6\n")
        self.assertEqual((v, len(n)), ([], 1))
        self.assertEqual(esegui("# Orco\n**Sistema:** D&D 3.5\nForza 10\n"), ([], []))

    def test_livello_fuori_tabella(self):
        v, n = esegui(SCHEDA.format(liv=25, riga="Eldritch Blast 9d6"))
        self.assertEqual((v, len(n)), ([], 1))

    def test_pf1e_non_si_giudica(self):
        self.assertEqual(esegui(SCHEDA.format(liv=13, riga="Eldritch Blast 7d6").replace("D&D 3.5", "Pathfinder 1e")), ([], []))


class Falsi(unittest.TestCase):
    """I rilievi del verificatore: niente falsi positivi, niente silenzi."""

    def test_danno_base_di_un_arma_non_e_il_blast(self):
        v, _ = esegui(SCHEDA.format(liv=13, riga="**Arma:** Spadone Danno Base 2d6"))
        self.assertEqual(v, [])

    def test_formula_di_progressione(self):
        v, n = esegui(SCHEDA.format(liv=13, riga="Eldritch Blast: 1d6 per 2 livelli"))
        self.assertEqual((v, len(n)), ([], 1))

    def test_blast_di_un_oggetto(self):
        v, n = esegui(SCHEDA.format(liv=13, riga="Bastone: Eldritch Blast 3d6 (CL 5)"))
        self.assertEqual((v, len(n)), ([], 1))

    def test_somma_di_dadi_non_si_giudica(self):
        v, n = esegui(SCHEDA.format(liv=13, riga="Eldritch Blast 4d6 + 2d6"))
        self.assertEqual((v, len(n)), ([], 1))

    def test_blocco_di_codice(self):
        v, n = esegui(SCHEDA.format(liv=13, riga="```\nEldritch Blast 3d6\n```"))
        self.assertEqual((v, n), ([], []))

    def test_nota_con_i_dadi_e_dichiarata(self):
        v, n = esegui(SCHEDA.format(liv=13, riga="> **Eldritch Blast:** 7d6"))
        self.assertEqual((v, len(n)), ([], 1))

    def test_tesoro_con_i_dadi_e_dichiarato(self):
        v, n = esegui(SCHEDA.format(liv=13, riga="Anello 2000 gp: Eldritch Blast 7d6"))
        self.assertEqual((v, len(n)), ([], 1))

    def test_invocazioni_con_due_punti(self):
        v, _ = esegui(SCHEDA.format(liv=13, riga="Invocazioni conosciute: 7"))
        self.assertEqual([(x["atteso"], x["ha"]) for x in v], [(8, 7)])

    def test_forma_sconosciuta_e_dichiarata(self):
        v, n = esegui(SCHEDA.format(liv=13, riga="Eldritch Blast (60 ft) 7d6"))
        self.assertEqual((v, len(n)), ([], 1))

    def test_livello_non_leggibile_e_dichiarato(self):
        v, n = esegui("# X\n**Sistema:** D&D 3.5\nUn Warlock di 13° livello\nEldritch Blast 7d6\n")
        self.assertEqual((v, len(n)), ([], 1))

    def test_livelli_1_e_20(self):
        for liv, dadi in ((1, 1), (20, 9)):
            v, n = esegui(SCHEDA.format(liv=liv, riga=f"Eldritch Blast {dadi}d6"))
            self.assertEqual((v, n), ([], []))

    def test_tabella_intera(self):
        w = DATI["warlock"]
        self.assertEqual(w["blast"], [1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 6, 7, 7, 7, 8, 8, 8, 9])
        self.assertEqual(w["invocazioni_conosciute"], [1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 7, 7, 8, 8, 9, 10, 10, 11, 11, 12])


class Swordsage(unittest.TestCase):
    def test_non_verificabile_dichiarato(self):
        v, n = esegui("# Shen\nSistema: D&D 3.5\nMonk 10 / Swordsage 2\n")
        self.assertEqual(v, [])
        self.assertEqual([(x["regola"], x["riga"]) for x in n], [("numero.invocazioni.swordsage", 3)])


if __name__ == "__main__":
    unittest.main()
