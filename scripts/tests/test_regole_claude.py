"""`.claude/rules/rs-*.md` ricavate da AGENTS.md senza perdere nulla (ADR-0141)."""
from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import regole_claude as rc  # noqa: E402


class TestRegoleClaude(unittest.TestCase):
    def test_le_regole_su_disco_sono_allineate_ad_agents(self) -> None:
        esito = subprocess.run([sys.executable, str(ROOT / "scripts" / "regole_claude.py"), "--check"],
                               capture_output=True, text=True)
        self.assertEqual(esito.returncode, 0, esito.stderr)

    def test_nessuna_riga_di_agents_va_persa(self) -> None:
        testo = rc.AGENTS.read_text(encoding="utf-8")
        self.assertEqual("".join(c for _, c in rc.sezioni(testo)), testo)
        regole = rc.regole(testo)
        corpi = "".join(regole.values())
        for titolo, corpo in rc.sezioni(testo):
            self.assertIn(corpo, corpi, f"sezione persa: {titolo!r}")

    def test_una_sezione_nuova_senza_regola_ferma_tutto(self) -> None:
        testo = rc.AGENTS.read_text(encoding="utf-8") + "\n## Sezione nuova\n\ntesto\n"
        with self.assertRaises(SystemExit):
            rc.regole(testo)

    def test_il_nucleo_vale_sempre_le_altre_solo_sui_loro_file(self) -> None:
        self.assertEqual(rc.carica("scripts/dm.py"), ["rs-nucleo.md"])
        arco = rc.carica("07_il Portale Della Forgia Eterna/ARC07-DEF-1-PIANO-TERRA-TERROS.md")
        self.assertIn("rs-campagna.md", arco)
        self.assertNotIn("rs-strumenti-esterni.md", arco)

    def test_i_contenuti_di_gioco_hanno_la_loro_regola_fuori_dal_nucleo(self) -> None:
        regole = rc.regole(rc.AGENTS.read_text(encoding="utf-8"))
        nucleo, gioco = regole["rs-nucleo.md"], regole["rs-contenuti-gioco.md"]
        self.assertIn("paths:", gioco)
        self.assertIn("## For AI Agents: Key DO / DON'T", gioco)
        self.assertIn("| Domanda della self-check |", gioco)
        self.assertNotIn("Key DO / DON'T", nucleo)
        self.assertNotIn("| Domanda della self-check |", nucleo)
        # il nucleo conserva G5 e G6 e rimanda al titolo della tabella
        self.assertIn("`G5`", nucleo)
        self.assertIn("`G6`", nucleo)
        self.assertIn("La self-check della prosa (G4)", nucleo)

    def test_la_regola_di_gioco_entra_coi_file_di_gioco_non_con_gli_script(self) -> None:
        self.assertNotIn("rs-contenuti-gioco.md", rc.carica("scripts/dm.py"))
        self.assertIn("rs-contenuti-gioco.md", rc.carica("campaign/state.md"))


class TestTettoRegoleFisse(unittest.TestCase):
    def test_la_misura_conta_solo_le_regole_senza_paths(self) -> None:
        nuove = {"rs-a.md": "---\npaths:\n  - x\n---\nzzzz", "rs-b.md": "abc"}
        self.assertEqual(rc.caratteri_fissi(nuove), 3)

    def test_oltre_il_tetto_segnala_e_dentro_no(self) -> None:
        self.assertTrue(rc.oltre_il_tetto(101, {"regole_fisse_caratteri": 100}))
        self.assertFalse(rc.oltre_il_tetto(100, {"regole_fisse_caratteri": 100}))
        self.assertFalse(rc.oltre_il_tetto(5, {}))

    def test_il_tetto_si_abbassa_e_si_alza_solo_con_forza(self) -> None:
        vecchio = {"totale": 7, "regole_fisse_caratteri": 100}
        self.assertEqual(rc.nuovo_tetto(80, vecchio, False)["regole_fisse_caratteri"], 80)
        self.assertEqual(rc.nuovo_tetto(120, vecchio, False)["regole_fisse_caratteri"], 100)
        self.assertEqual(rc.nuovo_tetto(120, vecchio, True)["regole_fisse_caratteri"], 120)
        self.assertEqual(rc.nuovo_tetto(80, {}, False)["regole_fisse_caratteri"], 80)
        self.assertEqual(rc.nuovo_tetto(80, vecchio, False)["totale"], 7)  # le altre chiavi restano

    def test_check_tetto_da_riga_di_comando(self) -> None:
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "tetto.json"
            cmd = [sys.executable, str(ROOT / "scripts" / "regole_claude.py"), "--tetto-file", str(f)]
            f.write_text(json.dumps({"regole_fisse_caratteri": 10}), encoding="utf-8")
            self.assertEqual(subprocess.run(cmd + ["--check-tetto"], capture_output=True).returncode, 1)
            subprocess.run(cmd + ["--aggiorna-tetto"], capture_output=True)
            self.assertEqual(json.loads(f.read_text())["regole_fisse_caratteri"], 10)  # non si alza
            subprocess.run(cmd + ["--aggiorna-tetto", "--forza"], capture_output=True)
            self.assertGreater(json.loads(f.read_text())["regole_fisse_caratteri"], 10)
            self.assertEqual(subprocess.run(cmd + ["--check-tetto"], capture_output=True).returncode, 0)

    def test_il_tetto_del_repo_regge(self) -> None:
        esito = subprocess.run([sys.executable, str(ROOT / "scripts" / "regole_claude.py"), "--check-tetto"],
                               capture_output=True, text=True)
        self.assertEqual(esito.returncode, 0, esito.stdout + esito.stderr)


if __name__ == "__main__":
    unittest.main()
