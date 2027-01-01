"""R-405: i talenti 3.5 di Eberron, per nome. L'estrattore e il lettore sono quelli di R-404."""
from __future__ import annotations

import sys
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
CARTELLA = ROOT / "plans" / "esperimenti" / "r292-oltre-srd-nomi"
DATI = ROOT / "sistemi" / "dnd35" / "dati" / "talenti_nomi.toml"


def _voci() -> dict:
    with open(DATI, "rb") as f:
        return tomllib.load(f)["talenti_nomi"]


class Eberron(unittest.TestCase):
    def test_l_indice_legge_anche_le_tabelle_rientrate(self):
        import importlib.util
        f = ROOT / "plans" / "esperimenti" / "incantesimi-35-2026-11-12" / "riscontri.py"
        spec = importlib.util.spec_from_file_location("riscontri", f)
        r = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(r)
        testo = ("    Aberrant                              Prerequisito\n"
                 "     Dragonmark                                                       testo\n"
                 "                                          altro\n"
                 "     Mystery                                                          testo\n"
                 "     [General]                (PGE p49)\n"
                 "    Voce Sola                             —\n"
                 "     [General]                (Eb p55)\n")
        self.assertEqual(r.indice_talenti(testo), {"aberrantdragonmarkmystery": [("PGE", 49)],
                                                   "vocesola": [("Eb", 55)]})

    def test_il_divario_del_gruppo_e_chiuso(self):
        with open(CARTELLA / "misura.toml", "rb") as f:
            v = tomllib.load(f)["talenti.eberron-35--3"]
        self.assertEqual(v["nel_repo"] + v.get("da_confermare", 0), v["voci"])

    def test_il_lettore_trova_i_nomi_nuovi_di_eberron(self):
        from dmcore import talenti as T
        eb = [n for n, v in _voci().items()
              if any("Eberron" in x["manuale"] or "Xen'drik" in x["manuale"] for x in v["fonti"])]
        self.assertGreater(len(eb), 100)
        for nome in eb:
            self.assertEqual(T.nome_inglese("dnd35", nome), nome)

    def test_nomi_puliti_e_requisiti_scritti_come_le_voci(self):
        voci = _voci()
        per_minuscolo = {n.lower(): n for n in voci}
        for nome, v in voci.items():
            self.assertTrue(nome.isprintable(), repr(nome))
            for richiesto in v.get("talenti", []):
                self.assertEqual(per_minuscolo.get(richiesto.lower(), richiesto), richiesto, nome)

    def test_nessuna_riga_porta_il_testo_dei_requisiti(self):
        ammessi = {"libro", "car", "bab", "lic", "classe", "gradi", "talenti", "capacita", "altri",
                   "non_scritti", "solo_nome", "stato", "fonti", "confermati_pcgen"}
        for nome, v in _voci().items():
            self.assertLessEqual(set(v), ammessi, nome)


if __name__ == "__main__":
    unittest.main()
