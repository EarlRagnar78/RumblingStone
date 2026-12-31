"""verifica_scheda: i punti potere delle classi psioniche (ADR-0126, lotto 9)."""
from __future__ import annotations

import io
import json
import sys
import tempfile
import tomllib
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import verifica_scheda as V  # noqa: E402

DATI = tomllib.loads((ROOT / "sistemi" / "dnd35" / "dati" / "psionici.toml").read_text(encoding="utf-8"))
ZARIM = ROOT / "Bestiario" / "villain" / "Zarim" / "zarim-illithid-luogotenente-cr12.md"
SETHRAX = ROOT / "Bestiario" / "villain" / "Sethrax_il_Velato" / "Sethrax.md"

SCHEDA = """# Mente
Sistema: D&D 3.5
**Razza/Classe**: Umano Psion 4
**Statistiche** For 10 Des 12 Cos 12 Int 18 Sag 10 Car 10
Punti potere {pp}
"""


def esegui(testo: str):
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "mente.md"
        p.write_text(testo, encoding="utf-8")
        viol, nv = V.psionici(p)
    return viol, nv


class Dati(unittest.TestCase):
    def test_tabelle_dell_srd(self):
        c = DATI["classi"]
        self.assertEqual(c["psion"]["punti_al_giorno"][:5], [2, 6, 11, 17, 25])
        self.assertEqual(c["psion"]["punti_al_giorno"][19], 343)
        self.assertEqual(c["psychic_warrior"]["punti_al_giorno"][:3], [0, 1, 3])
        self.assertEqual({k: len(v["punti_al_giorno"]) for k, v in c.items()}, {"psion": 20, "wilder": 20, "psychic_warrior": 20})
        self.assertEqual(DATI["bonus"]["tabella"]["18-19"][3], 8)    # Int 18, 4° livello: 8 punti in più

    def test_la_formula_regge_la_tabella(self):
        for fascia, valori in DATI["bonus"]["tabella"].items():
            a, b = (int(x) for x in fascia.split("-"))
            for punteggio in (a, b):
                for liv in range(1, 21):
                    self.assertEqual(valori[liv - 1], max(0, (punteggio // 2 - 5) * liv // 2), (punteggio, liv))


class Giudizio(unittest.TestCase):
    def test_punti_giusti(self):
        self.assertEqual(esegui(SCHEDA.format(pp=25)), ([], []))        # 17 + 8

    def test_un_punto_in_piu_o_in_meno(self):
        for pp in (24, 26):
            viol, _ = esegui(SCHEDA.format(pp=pp))
            self.assertEqual([(v["regola"], v["atteso"], v["ha"]) for v in viol],
                             [("numero.psionici.punti", 25, pp)])
            self.assertTrue({"file", "riga", "verifica", "regola", "atteso", "ha", "fonte"} <= set(viol[0]))

    def test_senza_la_caratteristica_non_si_giudica(self):
        testo = SCHEDA.format(pp=25).replace("Int 18", "Sag 10 ")
        viol, nv = esegui(testo)
        self.assertEqual((viol, len(nv)), ([], 1))

    def test_classe_di_prestigio_che_manifesta_non_si_giudica(self):
        viol, nv = esegui(SCHEDA.format(pp=40) + "Cerebremancer 3\n")
        self.assertEqual((viol, len(nv)), ([], 1))

    def test_numeri_vecchi_e_poteri_razziali(self):
        self.assertEqual(esegui(SCHEDA.format(pp=25) + "- era: punti potere 33\n"), ([], []))
        self.assertEqual(esegui("# Mostro\nSistema: D&D 3.5\nPunti potere 20\n"), ([], []))   # nessuna classe psionica

    def test_wilder_con_carisma(self):
        testo = SCHEDA.replace("Psion 4", "Wilder 2").replace("Int 18", "Car 14")
        viol, _ = esegui(testo.format(pp=5))      # 6 dalla tabella (Wilder 2°) + 2 da Car 14 → 8, non 5
        self.assertEqual([(v["atteso"], v["ha"]) for v in viol], [(DATI["classi"]["wilder"]["punti_al_giorno"][1] + 2, 5)])


class CasiDelVerificatore(unittest.TestCase):
    """I falsi positivi e negativi trovati dalla verifica indipendente."""

    def test_prestigi_che_manifestano_in_tutte_le_grafie(self):
        for extra in ("Elocator 3", "Elocater 3", "Psychic Theurge 2", "Ebon Saint 1"):
            viol, nv = esegui(SCHEDA.format(pp=99) + extra + "\n")
            self.assertEqual((viol, len(nv)), ([], 1), extra)

    def test_numeri_che_non_sono_la_riserva(self):
        for riga in ("Talenti: Psionic Talent (punti potere 2)", "Razza: Elan (power points 2 at 1st)",
                     "- Mind Thrust (PP 1)", "Tesoro: 50 gp, pp 12", "Tesoro: PP 120 mo"):
            viol, nv = esegui(SCHEDA.format(pp=25) + riga + "\n")
            self.assertFalse([v for v in viol if v["ha"] != 25], riga)

    def test_un_giudizio_per_classe_e_livello(self):
        viol, _ = esegui(SCHEDA.format(pp=26) + "PP 26\n")
        self.assertEqual(len(viol), 1)

    def test_scritture_italiane_e_con_parentesi(self):
        for riga in ("Punti Potere (PP): 99", "Punti potere al giorno: 99", "Punti potere totali: 99",
                     "PP/giorno: 99", "Power Points/Day: 99"):
            viol, _ = esegui(SCHEDA.format(pp=25).replace("Punti potere 25", riga))
            self.assertEqual([(v["atteso"], v["ha"]) for v in viol], [(25, 99)], riga)
        for classe in ("Psion di 4° livello", "Psion (livello 4)"):
            viol, _ = esegui(SCHEDA.format(pp=99).replace("Psion 4", classe))
            self.assertEqual([(v["atteso"], v["ha"]) for v in viol], [(25, 99)], classe)

    def test_la_caratteristica_non_viene_da_un_altra_creatura(self):
        testo = ("**Tordek** For 18 Des 10 Cos 14 Int 8 Sag 10 Car 10\n\n---\n\n**Mente** Psion 5\nPP 37\n")
        viol, nv = esegui("Sistema: D&D 3.5\n" + testo)
        self.assertEqual((viol, len(nv)), ([], 1))

    def test_una_nota_non_cambia_il_livello_e_il_blocco_era_si_salta(self):
        nota_ = SCHEDA.format(pp=25) + "> ⚠ Prerequisito: un Psion 7 manifesta poteri del 4° livello\n"
        self.assertEqual(esegui(nota_), ([], []))
        vecchio = SCHEDA.format(pp=25) + "- era:\n  - Psion 5, punti potere 33\n"
        self.assertEqual(esegui(vecchio), ([], []))

    def test_classe_nel_titolo(self):
        testo = "Sistema: D&D 3.5\n## Mente, Psion 4\nInt 18 Sag 10 For 10\nPP 26\n"
        viol, _ = esegui(testo)
        self.assertEqual([(v["atteso"], v["ha"]) for v in viol], [(25, 26)])

    def test_punti_in_piu_da_talento_razza_oggetto_non_si_giudicano(self):
        for extra in ("Talenti: Psionic Talent", "Razza: Duergar", "Oggetto: Skin of the Psion"):
            viol, nv = esegui(SCHEDA.format(pp=39) + extra + "\n")
            self.assertEqual((viol, len(nv)), ([], 1), extra)


class SulBestiario(unittest.TestCase):
    def _esegui(self, p: Path):
        buf = io.StringIO()
        with redirect_stdout(buf):
            V.main([str(p), "--json"])
        return json.loads(buf.getvalue())

    def test_schede_vere_giuste(self):
        d = self._esegui(ZARIM)
        self.assertFalse([x for x in d["violazioni"] + d["non_verificabili"] if x["verifica"] == "psionici"])

    def test_sethrax_ha_il_talento_psionico_e_non_si_giudica(self):
        # SRD psionico: Psionic Talent dà +2 punti potere al primo acquisto; la scheda scrive 37 = 25 + 12
        d = self._esegui(SETHRAX)
        self.assertFalse([x for x in d["violazioni"] if x["verifica"] == "psionici"])
        self.assertTrue([x for x in d["non_verificabili"] if x["verifica"] == "psionici"])

    def test_scheda_vera_sbagliata_di_un_punto(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / ZARIM.name
            p.write_text(ZARIM.read_text(encoding="utf-8").replace("punti potere 25", "punti potere 26"), encoding="utf-8")
            d = self._esegui(p)
        self.assertEqual([(x["atteso"], x["ha"]) for x in d["violazioni"] if x["verifica"] == "psionici"], [(25, 26)])


if __name__ == "__main__":
    unittest.main()
