"""R-307: prove del confronto fra `validate_skills.py` e `skills-ref` (unstable).

Le prime due classi non chiedono la libreria (il validatore di riferimento è un
finto); l'ultima gira solo se `skills-ref` è installato.
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import confronto_skills_ref as conf  # noqa: E402

try:
    import skills_ref  # noqa: F401
    HA_LIBRERIA = True
except ImportError:
    HA_LIBRERIA = False


def accetta_tutto(_cartella):
    return []


def scrivi_skill(radice: Path, nome: str, testo: str) -> None:
    (radice / "skills" / nome).mkdir(parents=True)
    (radice / "skills" / nome / "SKILL.md").write_text(testo, encoding="utf-8")


class Confronto(unittest.TestCase):
    def test_le_sonde_hanno_nomi_unici_e_un_controllo_buono(self):
        nomi = [s.id for s in conf.SONDE]
        self.assertEqual(len(nomi), len(set(nomi)))
        self.assertIn("minima", nomi)

    def test_il_nostro_validatore_gira_davvero_sulle_sonde(self):
        righe = {r.id: r for r in conf.confronta(accetta_tutto)}
        self.assertTrue(righe["minima"].nostro)
        self.assertFalse(righe["descrizione-oltre-1024"].nostro)
        self.assertTrue(righe["campo-sconosciuto"].nostro)
        self.assertFalse(righe["compatibilita-vuota"].nostro)
        self.assertFalse(righe["nome-accentato"].nostro)  # lo schema vuole ASCII
        self.assertFalse(righe["nome-accentato"].blocca)  # ma avvisa soltanto
        self.assertTrue(righe["descrizione-oltre-1024"].blocca)

    def test_la_differenza_e_fra_i_due_esiti_non_con_la_specifica(self):
        riga = conf.Riga("x", "r", spec=True, nostro=False, riferimento=False)
        self.assertFalse(riga.diverge)
        self.assertTrue(conf.Riga("y", "r", None, True, False).diverge)

    def test_un_errore_del_riferimento_non_ferma_il_giro(self):
        def rotto(_cartella):
            raise RuntimeError("boom")
        righe = conf.confronta(rotto)
        self.assertEqual(len(righe), len(conf.SONDE))
        self.assertFalse(any(r.riferimento for r in righe))
        self.assertIn("RuntimeError", righe[0].motivo)


class SkillVere(unittest.TestCase):
    def test_gli_errori_si_contano_sulla_skill_giusta(self):
        with tempfile.TemporaryDirectory() as d:
            radice = Path(d)
            scrivi_skill(radice, "a", "---\nname: a\ndescription: x\n---\n")
            scrivi_skill(radice, "a-b", "---\nname: altro\ndescription: x\n---\n")
            esiti = {s.nome: s for s in conf.skill_vere(accetta_tutto, radice)}
        self.assertEqual(esiti["a"].errori_nostri, [])
        self.assertEqual(len(esiti["a-b"].errori_nostri), 1)

    def test_un_errore_del_riferimento_arriva_al_conto_del_rapporto(self):
        with tempfile.TemporaryDirectory() as d:
            radice = Path(d)
            scrivi_skill(radice, "a", "---\nname: a\ndescription: x\n---\n")
            scrivi_skill(radice, "b", "---\nname: altro\ndescription: x\n---\n")
            vere = conf.skill_vere(lambda c: ["no"] if c.name == "a" else [], radice)
        testo = conf.rapporto([], vere, "0")
        self.assertIn("Bloccate da `check_skills`: 1.", testo)
        self.assertIn("Bocciate da skills-ref: 1.", testo)
        self.assertIn("- `a`: no", testo)

    def test_contro_la_specifica_ognuno_nella_sua_riga(self):
        righe = [conf.Riga("lasca", "r", False, True, False),
                 conf.Riga("severa", "r", True, True, False),
                 conf.Riga("muta", "r", None, True, True)]
        testo = conf.rapporto(righe, [], "0")
        self.assertIn("accettate dal nostro: `lasca`.", testo)
        self.assertIn("accettate da skills-ref: nessuna.", testo)
        self.assertIn("bocciate dal nostro: nessuna.", testo)
        self.assertIn("bocciate da skills-ref: `severa`.", testo)
        self.assertIn("| muta | r | non lo dice | valida | valida |", testo)

    def test_il_rapporto_dice_che_cosa_blocca_e_che_cosa_avvisa(self):
        righe = [conf.Riga("ferma", "r", False, False, False, blocca=True),
                 conf.Riga("dice", "r", False, False, False)]
        testo = conf.rapporto(righe, [], "0")
        self.assertIn("| ferma | r | non valida | non valida (blocca) |", testo)
        self.assertIn("| dice | r | non valida | non valida (avvisa) |", testo)
        self.assertIn("blocca (1): `ferma`.", testo)
        self.assertIn("avvisa soltanto (1): `dice`.", testo)

    def test_i_limiti_di_lunghezza_hanno_la_sonda_ai_due_lati(self):
        spec = {s.id: s.spec for s in conf.SONDE}
        for dentro, fuori in (("nome-64", "nome-65"),
                              ("descrizione-1024", "descrizione-oltre-1024"),
                              ("compatibilita-500", "compatibilita-oltre-500")):
            self.assertIs(spec[dentro], True)
            self.assertIs(spec[fuori], False)

    def test_il_rapporto_e_deterministico_e_conta_le_divergenze(self):
        righe = [conf.Riga("u", "regola | con barra", False, True, False, "no")]
        testo = conf.rapporto(righe, [conf.Skill("s", [], [])], "9.9")
        self.assertEqual(testo, conf.rapporto(righe, [conf.Skill("s", [], [])], "9.9"))
        self.assertIn("1 sonde su 1", testo)
        self.assertIn(r"regola \| con barra", testo)
        self.assertIn("skills-ref 9.9", testo)

    def test_senza_libreria_esce_3_e_dice_come_installare(self):
        originale = conf.carica_riferimento
        conf.carica_riferimento = lambda: None
        try:
            self.assertEqual(conf.main([]), 3)
        finally:
            conf.carica_riferimento = originale

    def test_check_boccia_un_rapporto_vecchio(self):
        originali = conf.carica_riferimento, conf.RAPPORTO
        with tempfile.TemporaryDirectory() as d:
            conf.carica_riferimento = lambda: (accetta_tutto, "0")
            conf.RAPPORTO = Path(d) / "r.md"
            try:
                self.assertEqual(conf.main(["--check"]), 1)
                self.assertEqual(conf.main(["--scrivi"]), 0)
                self.assertEqual(conf.main(["--check"]), 0)
            finally:
                conf.carica_riferimento, conf.RAPPORTO = originali


@unittest.skipUnless(HA_LIBRERIA, "skills-ref non installato (canale unstable)")
class ConLaLibreria(unittest.TestCase):
    def test_il_riferimento_accetta_la_minima_e_boccia_il_campo_sconosciuto(self):
        validate, _ = conf.carica_riferimento()
        righe = {r.id: r for r in conf.confronta(validate)}
        self.assertTrue(righe["minima"].riferimento)
        self.assertFalse(righe["campo-sconosciuto"].riferimento)

    def test_il_rapporto_committato_corrisponde(self):
        self.assertEqual(conf.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()
