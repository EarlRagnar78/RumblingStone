"""Le citazioni rientrate (`   > …`) diventano riquadri, mai segni «>» stampati.

R-170: nei PDF dell'arco 07 erano rimasti 38 segni `>` letterali. Nascevano
da citazioni markdown rientrate sotto una voce d'elenco, che il motore di
testo riconosceva solo a inizio riga: la voce o il paragrafo le assorbiva
come continuazione e il `>` finiva stampato in mezzo alla frase.
"""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))

from export_booklet_typst import md_to_typ  # noqa: E402

# Un `>` di citazione che sopravvive: a inizio riga o dopo uno spazio, e
# seguito da spazio o fine riga. Le frecce di Typst (`=>`, `->`) non contano.
_SEGNO = re.compile(r"(?:^|\s)>(?=\s|$)", re.M)


def _segni(typ: str) -> list[str]:
    return [r for r in typ.splitlines() if _SEGNO.search(r)]


class CitazioniRientrate(unittest.TestCase):
    def test_citazione_attaccata_alla_voce_di_elenco(self):
        # DEF-1 §… «① Thorik — la presa»: il read-aloud segue la voce senza riga vuota.
        md = ("- **① Thorik — la presa.**\n"
              "  > *Le mani nude sulla Corona, come\n"
              "  > stringere il fianco di una montagna.*\n"
              "- **② Tordek — il ritmo.**\n")
        out = md_to_typ(md)
        self.assertEqual(_segni(out), [])
        self.assertIn("#leggi[", out)
        self.assertIn("stringere il fianco di una montagna", out)
        self.assertIn("- #strong[① Thorik — la presa.]", out)

    def test_citazione_rientrata_dopo_riga_vuota(self):
        # 01-REGIA-SERATA, la nota «Cosa si dice e cosa no» dentro il punto 1.
        md = ("1. **Le Carte dei Doni si consegnano DOPO**, e solo a chi ha donato.\n"
              "\n"
              "   > ⚖️ **Cosa si dice e cosa no.** Si dicono il perché e il prezzo:\n"
              "   > senza i primi due i giocatori scelgono al buio.\n"
              "2. **I tre tirano Volontà CD 18.**\n")
        out = md_to_typ(md)
        self.assertEqual(_segni(out), [])
        self.assertIn("#nota[", out)
        self.assertIn("senza i primi due i giocatori scelgono al buio", out)

    def test_citazione_rientrata_con_righe_vuote_interne(self):
        # DEF-5 §9, la copertina «Lo Stato dei Custodi».
        md = ("   > **Lo Stato dei Custodi** — *il giorno in cui siete tornati*\n"
              "   >\n"
              "   > Siete partiti in quattro.\n")
        out = md_to_typ(md)
        self.assertEqual(_segni(out), [])
        self.assertEqual(out.count("#nota["), 1)
        self.assertIn("Siete partiti in quattro.", out)

    def test_paragrafo_non_assorbe_la_citazione_che_segue(self):
        md = ("Un paragrafo che va\n"
              "a capo.\n"
              "  > *Il read-aloud subito sotto.*\n")
        out = md_to_typ(md)
        self.assertEqual(_segni(out), [])
        self.assertIn("#leggi[", out)
        self.assertIn("Il read-aloud subito sotto.", out)

    def test_la_citazione_non_fa_ripartire_la_numerazione(self):
        # Il riquadro a colonna 0 chiude l'elenco di Typst: la voce dopo
        # porta il suo numero esplicito, o ripartirebbe da 1 (ERRATA-ARC08).
        md = ("1. **L'eco che risponde**:\n"
              "   > *E la montagna risponde.*\n"
              "\n"
              "2. **Il veterano**:\n"
              "   > *Il vecchio si guarda l'ascia.*\n"
              "3. **Il terzo.**\n")
        out = md_to_typ(md).splitlines()
        voci = [r for r in out if r.startswith(("+ ", "2. ", "3. "))]
        self.assertEqual([v.split(" ", 1)[0] for v in voci], ["+", "2.", "3."])

    def test_un_paragrafo_in_mezzo_non_fa_ripartire_la_numerazione(self):
        # Anche un blocco che non è un riquadro chiude l'elenco di Typst: la
        # voce dopo porta il numero del sorgente (rilievo di Sourcery, #663).
        md = ("1. uno\n"
              "\n"
              "Un paragrafo fra le voci.\n"
              "\n"
              "2. due\n")
        out = md_to_typ(md).splitlines()
        self.assertIn("2. due", out)

    def test_elenco_senza_citazioni_resta_automatico(self):
        out = md_to_typ("1. uno\n1. due\n1. tre\n")
        self.assertEqual(out.count("+ "), 3)

    def test_il_maggiore_dentro_la_frase_resta(self):
        # Un confronto scritto nel testo non è una citazione.
        out = md_to_typ("La CD sale se il danno è > 10.\n")
        self.assertIn("> 10", out)


if __name__ == "__main__":
    unittest.main()
