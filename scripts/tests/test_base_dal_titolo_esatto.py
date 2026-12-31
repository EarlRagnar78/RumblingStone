"""La base dichiarata dal titolo (R-322, lotto B3): vale solo se il titolo è il nome esatto della base.

Decisione di metodo: il titolo «Myconid Sovereign (sovrano miconide)» dichiara la base «myconid sovereign»;
«Ogre Frantumacrani» e «Flind (Gnoll Elite — MM II)» non dichiarano la base «ogre» o «gnoll», perché il
titolo non è il suo nome esatto (un nome proprio, un archetipo). Il grado di sfida di una base dichiarata
avanza per dadi vita e taglia (SRD, «Improving Monsters»); di una base solo trovata per nome no.
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import verifica_scheda as V  # noqa: E402

BESTIARIO = Path(__file__).resolve().parents[2] / "Bestiario" / "mostri"


def giudica_copia(nome_file, sostituzioni=(), come=None):
    """La scheda reale del Bestiario copiata in una cartella a parte, con le sostituzioni (testo → testo)."""
    testo = (BESTIARIO / nome_file).read_text(encoding="utf-8")
    for vecchio, nuovo in sostituzioni:
        assert vecchio in testo, vecchio
        testo = testo.replace(vecchio, nuovo, 1)
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / (come or nome_file)
        p.write_text(testo, encoding="utf-8")
        return V.grado_di_sfida(p)


class TitoloEsatto(unittest.TestCase):
    def test_sovrano_miconide_avanzato_per_dadi_vita_e_taglia_e_legale(self):
        """Base myconid sovereign (GS 7, 6 DV, Grande): 14 DV (+2 per pianta, ogni 4 DV), taglia uguale → GS 9."""
        self.assertEqual(giudica_copia("myconid-sovereign-cr7.md"), ([], []))

    def test_guardia_miconide_sale_di_taglia_e_di_dadi(self):
        """Base myconid guard (GS 4, 4 DV, Media): 8 DV (+1) e Grande (+1) → GS 6."""
        self.assertEqual(giudica_copia("myconid-guard-cr6.md"), ([], []))

    def test_guardia_miconide_con_un_grado_sbagliato_si_vede(self):
        v, _ = giudica_copia("myconid-guard-cr6.md", [("gs: 6", "gs: 7")])
        self.assertEqual([(x["atteso"], x["ha"]) for x in v], [("da 5 a 6", "7")])

    def test_il_titolo_dichiara_la_base_col_suo_nome_intero(self):
        """«Ogre Skullcrusher» è la base «ogre skullcrusher», non «ogre»."""
        testo = (BESTIARIO / "ogre-skullcrusher-cr5.md").read_text(encoding="utf-8")
        self.assertEqual(V._base_dal_titolo_esatto(testo, "dnd35")[0], "ogre skullcrusher")
        self.assertEqual(giudica_copia("ogre-skullcrusher-cr5.md"), ([], []))

    def test_nome_proprio_non_dichiara_la_base(self):
        """Un titolo che contiene «ogre» ma non è il nome di una base non dichiara nessun ogre."""
        v, nv = giudica_copia("ogre-skullcrusher-cr5.md", [("# Ogre Skullcrusher", "# Ogre Frantumacrani")],
                              come="ogre-frantumacrani-cr5.md")
        self.assertEqual(v, [])
        self.assertEqual(len(nv), 1)
        self.assertNotIn("contro i", nv[0]["testo"])

    def test_archetipo_nel_titolo_non_dichiara_la_base(self):
        """«Flind (Gnoll Elite — MM II)»: il titolo nomina un archetipo, non la base «gnoll»."""
        v, nv = giudica_copia("flind-cr3.md")
        self.assertEqual(v, [])
        self.assertEqual(len(nv), 1)
        self.assertNotIn("contro i", nv[0]["testo"])

    def test_altra_base_nella_fonte_blocca_il_titolo(self):
        """Titolo «Myconid Guard» con una riga Source che nomina un'altra base: il titolo non dichiara nulla."""
        testo = (BESTIARIO / "myconid-guard-cr6.md").read_text(encoding="utf-8").replace(
            "**Source**: Myconid Guard, Monster Manual II", "**Source**: SRD Myconid Sovereign, p.12")
        self.assertIsNone(V._base_dal_titolo_esatto(testo, "dnd35"))
        vera = (BESTIARIO / "myconid-guard-cr6.md").read_text(encoding="utf-8")
        self.assertEqual(V._base_dal_titolo_esatto(vera, "dnd35")[0], "myconid guard")


if __name__ == "__main__":
    unittest.main()
