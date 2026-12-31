"""R-258: un modello dell'SRD applicato nel .pcg si somma alla razza (hell hound mezzo-immondo)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEDA = ROOT / "Bestiario" / "mostri" / "hell-hound-mezzoimmondo-cr4.md"


def verifica(p: Path) -> dict:
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "verifica_scheda.py"), str(p), "--json"],
                       capture_output=True, text=True, check=False)
    return json.loads(r.stdout)


class ModelloNelPcg(unittest.TestCase):
    def test_il_mezzo_immondo_del_pcg_si_giudica_e_torna(self):
        d = verifica(SCHEDA)
        regola = "numero.caratteristiche.fonte"
        self.assertEqual([v for v in d["violazioni"] if v["regola"] == regola], [])
        self.assertEqual([v for v in d["non_verificabili"] if v["regola"] == regola], [])

    def test_un_punteggio_sbagliato_diventa_una_violazione(self):
        """Prova a contrario: con For 17 → 18 il conto (11 + 2 della razza + 4 del modello) non torna."""
        testo = SCHEDA.read_text(encoding="utf-8")
        self.assertIn("For 17", testo)
        with tempfile.TemporaryDirectory() as t:
            q = Path(t) / SCHEDA.name
            q.write_text(testo.replace("For 17", "For 18", 1), encoding="utf-8")
            d = verifica(q)
        self.assertTrue([v for v in d["violazioni"] if v["regola"] == "numero.caratteristiche.fonte"])


if __name__ == "__main__":
    unittest.main()
