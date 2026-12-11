"""R-249: i nomi italiani dei talenti mitici PF1e (Golarion Insider) e i nomi italiani degli incantesimi con la barra."""
from __future__ import annotations

import sys
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from dmcore import sistemi as S  # noqa: E402
from dmcore import talenti as T  # noqa: E402

DATI = ROOT / "sistemi" / "pf1e" / "dati"


class TestTalentiMitici(unittest.TestCase):
    def setUp(self):
        self.mitici = tomllib.loads((DATI / "talenti_mitici_it.toml").read_text(encoding="utf-8"))["talenti_mitici_it"]
        self.talenti = tomllib.loads((DATI / "talenti.toml").read_text(encoding="utf-8"))["talenti"]

    def test_159_nomi_ognuno_su_un_talento_mitico_del_prd(self):
        self.assertEqual(len(self.mitici), 159)
        for en, it in self.mitici.items():
            self.assertTrue(en.endswith(", Mythic"), en)
            self.assertIn(en, self.talenti, en)
            self.assertTrue(it.endswith("(Mitico)") or "Mitic" in it, it)

    def test_il_lessico_non_li_aveva_e_nessun_nome_si_sovrappone(self):
        for en in self.mitici:
            self.assertFalse(self.talenti[en].get("it"), f"{en} ha già un nome italiano")
        self.assertEqual(len(set(self.mitici.values())), len(self.mitici))

    def test_il_nome_intero_distingue_il_mitico_dal_talento_di_base(self):
        self.assertEqual(T.nome_inglese("pf1e", "Acrobatico (Mitico)"), "Acrobatic, Mythic")
        self.assertEqual(T.nome_inglese("pf1e", "Acrobatico"), "Acrobatic")
        self.assertEqual(T.italiano("pf1e", "Acrobatic, Mythic"), "Acrobatico (Mitico)")
        # la scelta fra parentesi continua a leggersi senza la scelta
        self.assertEqual(T.nome_inglese("pf1e", "Incantesimi focalizzati (invocazione)"), "Spell Focus")

    def test_il_3_5_non_cambia(self):
        self.assertEqual(T.nome_inglese("dnd35", "Acrobatico"), "Acrobatic")
        self.assertNotIn("talenti_mitici_it", S.dati("dnd35", "creature.talenti"))

    def test_i_talenti_pf1e_con_nome_italiano(self):
        d = T.dati("pf1e")["talenti"]
        self.assertEqual((sum(1 for v in d.values() if v.get("it")), len(d)), (1219, 1227))


class TestIncantesimiConLaBarra(unittest.TestCase):
    """Il PRD scrive «Blindness/Deafness», il lessico «Blindness-Deafness»: il confronto ignora la punteggiatura."""

    def test_otto_nomi_in_piu(self):
        nomi = S.dati("pf1e", "creature.liste_incantesimi")["nomi_it"]
        for en, it in (("Blindness/Deafness", "Cecità/Sordità"), ("Geas/Quest", "Costrizione/Cerca"),
                       ("Curse, Major", "Maledizione Maggiore"), ("Jury-Rig", "Riparazione di Fortuna"),
                       ("Remove Blindness/Deafness", "Rimuovi Cecità/Sordità")):
            self.assertEqual(nomi[en], it)
        self.assertEqual(len(nomi), 1488)


if __name__ == "__main__":
    unittest.main()
