"""R-261: gli attacchi naturali del modello mezzo-immondo si sommano a quelli della base (SRD, «Half-Fiend»)."""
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


class AttacchiDelMezzoImmondo(unittest.TestCase):
    def test_artigli_e_morso_del_segugio_mezzo_immondo_si_giudicano(self):
        d = verifica(SCHEDA)
        self.assertEqual([v for v in d["violazioni"] if v["regola"].startswith("numero.danno")], [])
        self.assertEqual([v for v in d["non_verificabili"] if v["regola"] == "numero.danno"], [])

    def test_un_dado_sbagliato_diventa_una_violazione(self):
        """Prova a contrario: l'artiglio di un mezzo-immondo Medio è 1d4; 1d6 non torna."""
        testo = SCHEDA.read_text(encoding="utf-8")
        self.assertIn("artiglio +7 (1d4+3)", testo)
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / SCHEDA.name
            p.write_text(testo.replace("artiglio +7 (1d4+3)", "artiglio +7 (1d6+3)", 1), encoding="utf-8")
            d = verifica(p)
        self.assertEqual([v["regola"] for v in d["violazioni"]], ["numero.danno.dado"])

    def test_il_morso_della_base_resta_se_e_piu_grande(self):
        """Il morso del segugio (1d8) vince su quello del modello (1d6): con 1d6 la scheda scenderebbe sotto la regola."""
        testo = SCHEDA.read_text(encoding="utf-8")
        self.assertIn("morso +2 (1d8+1", testo)
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / SCHEDA.name
            p.write_text(testo.replace("morso +2 (1d8+1", "morso +2 (1d6+1", 1), encoding="utf-8")
            d = verifica(p)
        self.assertEqual([v["regola"] for v in d["violazioni"]], ["numero.danno.dado"])


if __name__ == "__main__":
    unittest.main()
