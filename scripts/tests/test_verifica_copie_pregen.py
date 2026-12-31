"""Le schede dei sette pregen di ARC-08 hanno gli stessi numeri in ogni copia."""
import shutil
import tempfile
import unittest
from pathlib import Path

import verifica_copie_pregen as v

REPO = Path(__file__).resolve().parents[2]


def _copia(radice):
    for f in v.file_controllati(REPO):
        dest = radice / f.relative_to(REPO)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(f, dest)
    return radice


def _cambia(radice, nome_file, vecchio, nuovo):
    (f,) = [f for f in v.file_controllati(radice) if f.name.startswith(nome_file)]
    testo = f.read_text(encoding="utf-8")
    assert vecchio in testo, vecchio
    f.write_text(testo.replace(vecchio, nuovo, 1), encoding="utf-8")
    return f, testo[:testo.index(vecchio)].count("\n") + 1


DIVERGENZE = [
    ("ARC08-01", "**CA:** 26 (+1 Des", "**CA:** 25 (+1 Des", "Borin: CA 25"),
    ("ARC08-01", "contatto 15, colto alla sprovvista 15", "contatto 12, colto alla sprovvista 15", "Nala: contatto 12"),
    ("ARC08-15", "| 2 volte al giorno (dal 3°", "| 3 volte al giorno (dal 3°", "Borin: Postura Difensiva 3"),
    ("ARC08-15", "danni di scacciare 2d6+11", "danni di scacciare 2d6+14", "Harbek: scacciare 2d6+14"),
    # le celle delle tabelle di ARC08-15: intestazione sopra, valori sotto
    ("ARC08-15", "| **+14** | **+5** | **+17** |",
     "| **+14** | **+5** | **+16** |", "Harbek: Volontà 16"),
    ("ARC08-15", "| **142** | **26** |", "| **141** | **26** |", "Borin: pf 141"),
    ("ARC08-15", "| **20** | **14** | **16** | **102** |", "| **19** | **14** | **16** | **102** |", "Dara: CA 19"),
    ("ARC08-15", "| **84** | **18** | **14** |", "| **84** | **18** | **13** |", "Ragnhild: contatto 13"),
    ("ARC08-15", "| **15** | **+4** | **6 m · 4 q.** |", "| **14** | **+4** | **6 m · 4 q.** |", "Nala: sprovvista 14"),
    ("ARC08-15", "**9 m · 6 q.**", "**6 m · 4 q.**", "Yrsa: velocità 6"),
    # la tabella «Attacchi»: Arma | Tiro | Danni
    ("ARC08-15", "| +23/+18/+13 | 1d10+10 |", "| +22/+17/+12 | 1d10+10 |",
     "Yrsa: attacco (mischia) +22/+17/+12"),
    ("ARC08-15", "| +20/+15/+10 | 1d8+6 |", "| +19/+14/+9 | 1d8+6 |", "Dara: attacco (distanza) +19/+14/+9"),
    ("ARC08-15", "| +20/+15/+10 | 1d8+6 |", "| +20/+15/+10 | 1d8+7 |", "Dara: danni (distanza) 1d8+7"),
    ("ARC08-15", "| +17/+12/+7 | 1d6+5 |", "| +17/+12/+7 | 1d6+4 |", "Dara: danni (mischia) 1d6+4"),
    ("ARC08-15", "| +21/+16/+11 | 1d8+9 |", "| +20/+15/+10 | 1d8+9 |", "Borin: attacco (mischia) +20/+15/+10"),
    ("ARC08-15", "| +14/+9 | 1d6+3 |", "| +14/+9 | 1d6+4 |", "Nala: danni (mischia) 1d6+4"),
    ("ARC08-15", "| +13/+8 | 1d8+5 |", "| +13/+8 | 1d8+4 |", "Harbek: danni (mischia) 1d8+4"),
    ("ARC08-15", "| +5/+0 | 1d6−1 |", "| +5/+0 | 1d6−2 |", "Ragnhild: danni (mischia) 1d6-2"),
]


class TestCopiePregen(unittest.TestCase):
    def copia(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return _copia(Path(tmp.name))

    def test_le_copie_di_oggi_coincidono(self):
        self.assertEqual(v.confronta(REPO), [])

    def test_una_copia_divergente_e_rossa_con_file_e_riga(self):
        for file, vecchio, nuovo, atteso in DIVERGENZE:
            with self.subTest(atteso):
                radice = self.copia()
                f, riga = _cambia(radice, file, vecchio, nuovo)
                difetti = v.confronta(radice)
                self.assertTrue(any(atteso in d and f"{f.name}:{riga}:" in d for d in difetti), difetti)
                self.assertEqual(v.main(["--radice", str(radice)]), 1)

    def test_le_tabelle_dei_sei_danno_tutti_i_valori_della_scheda(self):
        """Nessun campo delle schede di ARC08-15 sparisce dal confronto."""
        base = {"pf", "CA", "contatto", "sprovvista", "velocità", "Tempra", "Riflessi", "Volontà",
                "attacco (mischia)", "danni (mischia)"}
        righe = v._leggi(REPO / v.ARCO / "ARC08-15-HANDOUTS-GIOCATORE.md")
        for nome in v.PREGEN.keys() - v.SENZA_HANDOUT:
            attesi = base | ({"attacco (distanza)", "danni (distanza)"} if nome == "Dara" else set())
            with self.subTest(nome):
                letti = {c for _, c, _v in v.dichiarati(nome, v.sezioni(righe, nome))}
                self.assertEqual(attesi - letti, set())

    def test_la_tabella_attacchi_legge_tiro_e_danni_della_prima_arma(self):
        righe = list(enumerate([
            "| Arma | Tiro | Danni | Critico | Contro orchi e goblinoidi | Note |",
            "|---|---|---|---|---|---|",
            "| *Arco Lungo* | +20/+15/+10 | 1d8+6 | ×3 | +27/+22/+17, 1d8+12 | Entro 9 m: +21, 1d8+7 |",
            "| *Ascia da Mano* | +17/+12/+7 | 1d6+5 | — | +24, 1d6+11 |  |",
            "| *Pugnali* | +14 | 1d4+3 | — | +15 |  |",
        ], 1))
        self.assertEqual(v.dichiarati("Dara", righe), [
            (3, "attacco (distanza)", "+20/+15/+10"), (3, "danni (distanza)", "1d8+6"),
            (4, "attacco (mischia)", "+17/+12/+7"), (4, "danni (mischia)", "1d6+5")])

    def test_il_titolo_a_distanza_dice_la_tabella_a_distanza(self):
        """Le tabelle «Mischia» e «A distanza» di una scheda si leggono per il loro titolo."""
        righe = list(enumerate([
            "##### Mischia",
            "| Arma | Tiro | Danni | Critico | Contro orchi e goblinoidi | Note |",
            "|---|---|---|---|---|---|",
            "| *Stocco Affilato +1* | +14/+9 | 1d6+3 | 15-20/×2 | +15/+10 | — |",
            "##### A distanza",
            "| Arma | Tiro | Danni | Critico | Contro orchi e goblinoidi | Note |",
            "|---|---|---|---|---|---|",
            "| *Pugnali da Lancio +1* (8) | +14 | 1d4+3 | 19-20/×2 | +15 | Azione standard |",
        ], 1))
        self.assertEqual(v.dichiarati("Nala", righe), [
            (4, "attacco (mischia)", "+14/+9"), (4, "danni (mischia)", "1d6+3"),
            (8, "attacco (distanza)", "+14"), (8, "danni (distanza)", "1d4+3")])

    def test_le_note_sotto_le_tabelle_non_sono_la_scheda(self):
        self.assertEqual(v.numeri("Yrsa", "- **Attacco**: in mischia con *Ascia +3*, critico ×3. Attacco base +12."), [])
        self.assertEqual(v.numeri("Yrsa", "- **Velocità**: 6 m senza gli *Stivali*. **Iniziativa**: Destrezza +1."), [])
        # la riga della carta dei poteri si legge ancora
        self.assertIn(("attacco (mischia)", "+23/+18/+13"),
                      v.numeri("Yrsa", "| **Attacco base** | sempre | +23/+18/+13, danni 1d10+10 |"))

    def test_la_storia_non_conta(self):
        radice = self.copia()
        _cambia(radice, "ARC08-01", "**Lingue:** Comune, Nanico.",
                "**Lingue:** Comune, Nanico.\n<!-- storico -->**CA:** 20<!-- /storico -->\nBoost log: **CA:** 19.")
        self.assertEqual(v.confronta(radice), [])
        self.assertEqual(v.main(["--radice", str(radice)]), 0)

    def test_una_scheda_che_sparisce_e_un_difetto(self):
        radice = self.copia()
        _cambia(radice, "ARC08-15", "### HANDOUT 3 — HARBEK RUNAFORTE", "### HANDOUT 3 — UN NANO")
        self.assertTrue(any("Harbek" in d and "scheda non trovata" in d for d in v.confronta(radice)))
