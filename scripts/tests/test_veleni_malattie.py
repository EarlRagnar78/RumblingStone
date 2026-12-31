"""R-292 lotto 4: veleni, malattie e maledizioni di 3.5 e PF1e come nomi e numeri."""
from __future__ import annotations

import importlib.util
import os
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHIAVI = {"nome", "via", "cd", "ts", "danno_iniziale", "danno_secondario", "incubazione", "danno",
          "insorgenza", "frequenza", "cura", "prezzo_mo"}


def _dati(sistema):
    with open(ROOT / "sistemi" / sistema / "dati" / "veleni_malattie.toml", "rb") as f:
        return tomllib.load(f)


def _estrattore():
    p = ROOT / "plans" / "esperimenti" / "r292-veleni-malattie" / "estrai_veleni_malattie.py"
    spec = importlib.util.spec_from_file_location("estrai_veleni_malattie", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class VeleniMalattie(unittest.TestCase):
    def test_conti(self):
        d35, dpf = _dati("dnd35"), _dati("pf1e")
        self.assertEqual((len(d35["veleni"]), len(d35["malattie"])), (28, 10))
        self.assertEqual((len(dpf["veleni"]), len(dpf["malattie"]), len(dpf["maledizioni"])), (160, 46, 11))

    def test_chiavi_e_nomi_unici(self):
        for s in ("dnd35", "pf1e"):
            for gruppo, voci in _dati(s).items():
                nomi = [v["nome"].lower() for v in voci]
                self.assertEqual(len(nomi), len(set(nomi)), f"{s}/{gruppo}: nome doppio")
                for v in voci:
                    self.assertFalse(set(v) - CHIAVI, f"{s}/{v['nome']}")

    def test_numeri_noti_dell_srd(self):
        v = {x["nome"]: x for x in _dati("dnd35")["veleni"]}
        self.assertEqual((v["Nitharit"]["via"], v["Nitharit"]["cd"], v["Nitharit"]["prezzo_mo"]), ("contact", 13, 650))
        m = {x["nome"].lower(): x for x in _dati("dnd35")["malattie"]}
        self.assertEqual(m["blinding sickness"]["cd"], 16)
        self.assertIn("devil chills", m)  # senza il rimando di nota 3
        self.assertEqual(m["demon fever"]["danno"], "1d6 Con")

    def test_il_toml_e_quello_che_l_estrattore_produce(self):
        srd, prd = os.environ.get("RS_SRD_CACHE"), os.environ.get("RS_PRD_CACHE")
        if not (srd and prd):
            self.skipTest("cache SRD e PRD non impostate (RS_SRD_CACHE, RS_PRD_CACHE)")
        e = _estrattore()
        g = e.veleni_malattie_35(Path(srd))
        self.assertEqual((len(g["veleni"]), len(g["malattie"])), (28, 10))
        p = e.veleni_malattie_pf1e(Path(prd))
        self.assertEqual((len(p["veleni"]), len(p["malattie"]), len(p["maledizioni"])), (160, 46, 11))


if __name__ == "__main__":
    unittest.main()
