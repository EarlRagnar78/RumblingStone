"""R-292 lotto 1: le condizioni di 3.5 e PF1e entrano nei dati come nomi e numeri."""
from __future__ import annotations

import re
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHIAVI = {
    "attacco", "ts", "prove", "ca", "ca_extra", "for", "des", "danni", "iniziativa", "prove_fisiche",
    "prove_vista", "ca_contro_altri", "prove_percezione_contrasto", "prove_reazione", "attacco_mischia", "ca_mischia", "ca_distanza", "mischia_contro",
    "for_effettiva", "des_effettiva", "fallimento_incantesimi_verbali", "perde_des_ca",
    "perde_des_ca_contro_altri", "velocita", "azioni", "non_corre", "indifeso", "privo_di_sensi",
    "ferita", "rotto", "fonte",
}


def _carica(sistema: str) -> dict:
    with open(ROOT / "sistemi" / sistema / "dati" / "condizioni.toml", "rb") as f:
        return tomllib.load(f)["condizioni"]


class Condizioni(unittest.TestCase):
    def test_conti(self):
        self.assertEqual(len(_carica("dnd35")), 38)
        self.assertEqual(len(_carica("pf1e")), 34)

    def test_solo_chiavi_ammesse_e_nessuna_descrizione(self):
        for s in ("dnd35", "pf1e"):
            for nome, v in _carica(s).items():
                self.assertFalse(set(v) - CHIAVI, f"{s}/{nome}: {set(v) - CHIAVI}")
                self.assertNotIn("desc", v)
                self.assertTrue(v.get("fonte"))

    def test_numeri_noti(self):
        a, b = _carica("dnd35"), _carica("pf1e")
        for dati in (a, b):
            self.assertEqual(dati["shaken"]["attacco"], -2)
            self.assertEqual(dati["fatigued"]["for"], -2)
            self.assertEqual(dati["exhausted"]["for"], -6)
            self.assertEqual(dati["stunned"]["ca"], -2)
            self.assertEqual(dati["prone"]["ca_distanza"], 4)
        # le discordanze 3.5/PF1e dichiarate nell'intestazione del file PF1e
        self.assertEqual(a["blinded"]["velocita"], "meta")
        self.assertNotIn("velocita", b["blinded"])
        self.assertNotIn("non_corre", a["exhausted"])
        self.assertTrue(b["exhausted"]["non_corre"])
        self.assertEqual(b["pinned"]["ca_extra"], -4)

    def test_nomi_come_nelle_fonti_se_la_cache_c_e(self):
        import os
        cache = os.environ.get("RS_SRD_CACHE")
        if not cache:
            self.skipTest("cache SRD non impostata (RS_SRD_CACHE)")
        testo = (Path(cache) / "basic-rules-and-legal" / "special-abilities-and-conditions.md").read_text(encoding="utf8")
        sezione = testo.split("## Conditions", 1)[1]
        nomi = {re.sub(r"[_*]", "", m).strip().lower() for m in re.findall(r"^\*\*_?(.+?):_?\*\*", sezione, re.M)}
        self.assertEqual(nomi, set(_carica("dnd35")))


if __name__ == "__main__":
    unittest.main()
