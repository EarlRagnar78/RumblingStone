"""R-255: sei schede del Bestiario scrivono le voci della CA e la verifica le controlla davvero (ADR-0126)."""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

SCHEDE = ("Salvatore.md", "Sonjak.md", "Xal_thor.md", "Conte_Valerius.md", "Azarr_Kul.md", "xilthra-velssin-cr13.md")


def verifica(nome: str) -> dict:
    p = next((ROOT / "Bestiario").rglob(nome))
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "verifica_scheda.py"), str(p), "--json"],
                       capture_output=True, text=True, check=False)
    return json.loads(r.stdout)


class TestVociDellaCA(unittest.TestCase):
    def test_la_ca_si_giudica_e_non_ha_scarti(self):
        for nome in SCHEDE:
            with self.subTest(scheda=nome):
                d = verifica(nome)
                self.assertEqual([v["regola"] for v in d["violazioni"] if v["regola"].startswith("numero.CA")], [])
                self.assertEqual([x["regola"] for x in d["non_verificabili"] if x["regola"] == "numero.CA"], [])

    def test_un_numero_sbagliato_dopo_le_voci_diventa_una_violazione(self):
        """Prova a contrario: con le voci scritte, un +1 in più nella CA non passa."""
        import tempfile
        p = next((ROOT / "Bestiario").rglob("Salvatore.md"))
        testo = p.read_text(encoding="utf-8").replace("\nca: 22\n", "\nca: 23\n", 1)
        with tempfile.TemporaryDirectory() as t:
            q = Path(t) / "Salvatore.md"
            q.write_text(testo, encoding="utf-8")
            r = subprocess.run([sys.executable, str(ROOT / "scripts" / "verifica_scheda.py"), str(q), "--json"],
                               capture_output=True, text=True, check=False)
        self.assertTrue([v for v in json.loads(r.stdout)["violazioni"] if v["regola"] == "numero.CA"])

    def test_lo_scudo_della_fede_e_la_pietra_di_ioun_non_sono_uno_scudo(self):
        """SRD: scudo della fede = +2 di deviazione, +1 ogni sei livelli (+4 al 12°); pietra rosa polvere = +1 di intuizione."""
        from dmcore import classe_armatura as CA
        voci = CA.leggi("(+8 armatura, +5 scudo pesante +3, +2 Des, +4 scudo della fede, +1 pietra di Ioun rosa polvere)")
        tipi = {v.testo.strip(): v.tipo for v in voci}
        self.assertEqual(tipi["+4 scudo della fede"], "deviazione")
        self.assertEqual(tipi["+1 pietra di Ioun rosa polvere"], "intuizione")

    def test_il_ruolo_di_azarr_kul_e_dichiarato_e_non_dipende_dalle_parole_chiave(self):
        """Il ruolo del catalogo è indovinato dal testo (`guess_role`) solo se la scheda non lo dichiara:
        con una riga in più nei primi 500 caratteri Azarr Kul era passato da villain a boss."""
        import re as _re
        p = next((ROOT / "Bestiario").rglob("Azarr_Kul.md"))
        self.assertRegex(p.read_text(encoding="utf-8")[:600], r"\*\*Role\*\*:\s*villain")
        cat = (ROOT / "scripts" / "monster_catalog.yaml").read_text(encoding="utf-8")
        m = _re.search(r"role: (\S+)\n(?:(?!\n  - id:).)*?source_file: \"Bestiario/villain/Azarr_Kul/Azarr_Kul/Azarr_Kul.md\"", cat, _re.S)
        self.assertIsNotNone(m)
        self.assertEqual(m.group(1), "villain")


if __name__ == "__main__":
    unittest.main()
