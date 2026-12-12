"""R-260: il fantasma su un animale si giudica: base dichiarata, un solo modello, GS 8 a 11 dadi vita."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEDA = ROOT / "Bestiario" / "mostri" / "ghost-lion-spettrale-cr8.md"


def verifica(p: Path) -> dict:
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "verifica_scheda.py"), str(p), "--json"],
                       capture_output=True, text=True, check=False)
    return json.loads(r.stdout)


class FantasmaSuAnimale(unittest.TestCase):
    def test_il_grado_di_sfida_del_leone_fantasma_si_verifica(self):
        d = verifica(SCHEDA)
        self.assertEqual(d["violazioni"], [])
        self.assertEqual([v for v in d["non_verificabili"] if v["regola"] == "numero.gs"], [])

    def test_un_grado_sbagliato_diventa_una_violazione(self):
        """Prova a contrario: base 5 + 1 (3 dadi vita in più) + 2 del fantasma = 8; il 9 non torna."""
        testo = SCHEDA.read_text(encoding="utf-8")
        self.assertIn("gs: 8\n", testo)
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / SCHEDA.name
            p.write_text(testo.replace("gs: 8\n", "gs: 9\n", 1), encoding="utf-8")
            d = verifica(p)
        self.assertEqual([v["regola"] for v in d["violazioni"]], ["numero.gs"])



if __name__ == "__main__":
    unittest.main()
