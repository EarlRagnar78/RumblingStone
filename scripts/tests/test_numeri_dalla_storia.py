"""R-359: i numeri di una scheda non si leggono dalle righe di storia.

«Boost log», «Benchmark», «era:» e i blocchi `<!-- storico -->` raccontano
numeri di prima o di confronto. Dara Occhiolesto ne e' il caso: CA 21 e i TS
base del ranger stanno nelle sue righe di storia, la CA di oggi e' 20.
"""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from dmcore import lettura_creatura as L  # noqa: E402
from dmcore.statblock import estrai  # noqa: E402
from dmcore.testo import senza_storia  # noqa: E402

DARA = (ROOT / "Bestiario/png/Dara_Occhiolesto.md").read_text(encoding="utf-8")

SCHEDA = """\
# Prova
Nano Medio, Ranger 8. **hp 98**; **AC 20**.
Boost log: GS 12 → 12 — cuoio +2 vale +5 (CA 21), pf 102, TS Temp +6, Rifl +6, Vol +2.
Boost log (2026-12-18): Volontà di Ferro al posto di Schivare: CA 21 → 20, HD 9d8+2d6.
Benchmark: PF T1-1 riga 12: CA 20 vs 27 / For 24, Des 10, Cos 14, Int 8, Sag 8, Car 15
- era: fino al 2026-11-26 BAB +3, Iniziativa Migliorata.
<!-- storico: fino al 2026-11-19 il blocco diceva CA 30 -->
<!-- storico -->
CA 33, BAB +9.
<!-- /storico -->
> **Boost log (2026-07-08)**: generato
> Robustezza; BAB +11.
"""


class SenzaStoria(unittest.TestCase):
    def test_toglie_la_storia_e_tiene_le_righe(self):
        out = senza_storia(SCHEDA)
        self.assertEqual(len(out.split("\n")), len(SCHEDA.split("\n")))
        for via in ("CA 21", "CA 30", "CA 33", "BAB", "9d8", "Cos 14", "Robustezza"):
            self.assertNotIn(via, out)
        self.assertIn("**hp 98**; **AC 20**.", out)

    def test_la_prosa_che_parla_di_boost_log_resta(self):
        self.assertEqual(senza_storia("Vedi il `Boost log:` in fondo, CA 20.\nEra il tuo cane."),
                         "Vedi il `Boost log:` in fondo, CA 20.\nEra il tuo cane.")


class BloccoVero(unittest.TestCase):
    """Rilievi del verificatore a freddo: la regola non mangia i valori di oggi."""

    def resta(self, md, *righe):
        out = senza_storia(md).split("\n")
        for r in righe:
            self.assertIn(r, out)

    def test_era_a_capo_di_paragrafo_e_una_frase(self):
        md = ("> Una bestia magica ha BAB pari ai DV (+10,\n"
              "> era +7) e dadi vita d10: 10d10+50 = 105 pf.\n"
              "> celestiale: RI 15.")
        self.assertEqual(senza_storia(md), md)
        md = "chi la riconosce sa che il sogno\nera una pianta. Nessun file lo dichiara: CA 20."
        self.assertEqual(senza_storia(md), md)
        md = "la CA che il dossier dava per quella che\nera: CA 20, pf 98."
        self.assertEqual(senza_storia(md), md)

    def test_era_in_testa_a_un_blocco_si_toglie(self):
        for md in ("x\n\nera: CA 30.", "x\n\nera (fino al 2026-11-20): CA 30.",
                   "x\n\nEra (17/11, corretto il 18/11): CA 30.", "- era nell'arco 08: CA 30.",
                   "> - era: CA 30."):
            self.assertNotIn("CA 30", senza_storia(md), md)

    def test_la_voce_sorella_e_la_riga_dopo_restano(self):
        self.resta("  - era: CA 30.\n  - **CA 20**\n", "  - **CA 20**")
        self.resta("- era: CA 30.\npf 98, come oggi.", "pf 98, come oggi.")
        self.resta("> era: CA 30.\n> **Difesa** CA 20", "> **Difesa** CA 20")
        self.resta("> Benchmark: Brindol.\n> Statblocco: CA 20.", "> Statblocco: CA 20.")
        self.resta("> - era: CA 30\n> - CA 20", "> - CA 20")
        self.assertNotIn("CA 31", senza_storia("- era: CA 30,\n  poi CA 31."))
        self.assertNotIn("CA 31", senza_storia("- era:\n  - CA 31"))
        self.assertNotIn("CA 31", senza_storia("  - era:\n    - CA 31"))
        self.assertNotIn("CA 31", senza_storia("Boost log: CA 30 e\npoi CA 31."))
        self.assertNotIn("BAB", senza_storia("> **Boost log**: x.\n> Metodo: y.\n> BAB +11."))

    def test_sezioni_tabelle_elenchi_numerati_ed_emoji(self):
        for md in ("## Boost log\n\nCA 30.", "### 📈 Benchmark\n- CA 30.", "📈 Boost log: CA 30.",
                   "1. Boost log: CA 30.", "| Boost log | CA 30 |"):
            self.assertNotIn("CA 30", senza_storia(md), md)
        self.resta("## Boost log\nCA 30.\n## Difesa\nCA 20.", "CA 20.")
        self.resta("## 12. Ricompense (benchmark Kingmaker)\nCA 20.", "CA 20.")
        self.resta("`Boost log:` obbligatorio, CA 20.", "`Boost log:` obbligatorio, CA 20.")


class Lettori(unittest.TestCase):
    def test_dara_ca_di_oggi_e_niente_ts_dalla_storia(self):
        sb, _ = estrai(DARA)
        self.assertNotEqual(sb.ca, "21")
        self.assertIn(sb.ca, ("", "20"))
        self.assertEqual(sb.ts, "")

    def test_estrai_non_legge_la_storia(self):
        sb, _ = estrai(SCHEDA)
        self.assertEqual((sb.pf, sb.ca, sb.ts), ("98", "20", ""))

    def test_il_lettore_delle_creature_non_legge_la_storia(self):
        self.assertIsNone(L.dalla_scheda(SCHEDA))
        self.assertIsNone(L.dadi_vita(SCHEDA))
        self.assertIsNone(L.BAB_SCRITTO.search(L.senza_note(SCHEDA)))
        self.assertEqual(L.talenti(SCHEDA), {})
        self.assertEqual(L.robustezza(SCHEDA, 8), 0)

    def test_i_verificatori_di_scheda_leggono_senza_storia(self):
        import verifica_scheda as V
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "prova.md"
            f.write_text("Boost log: CA 30.\nCA 20.\n", encoding="utf-8")
            self.assertEqual(V._leggi(f), "\nCA 20.\n")

    def test_la_scheda_letta_ha_il_testo_senza_storia_e_il_grezzo(self):
        t = ("# Prova\n```statblocco\ngs: 3\ntipo: humanoid, Warrior 4\npf: 26\nca: 15\n"
             "attributi: For 14, Des 12, Cos 14, Int 10, Sag 10, Car 8\n```\n"
             "Boost log: CA 21, BAB +9.\n")
        s = L.leggi_testo(t, Path("prova-cr3.md"))
        self.assertIsNone(s.bab)
        self.assertNotIn("CA 21", s.testo)
        self.assertEqual(s.grezzo, t)


if __name__ == "__main__":
    unittest.main()
