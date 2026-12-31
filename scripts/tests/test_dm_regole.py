"""`dm.py regole`: gli strumenti del lavoro sulle regole da un solo ingresso.

Come `dm.py bestiario` e `dm.py prosa`, il sottocomando non ha logica: passa gli
argomenti allo script. Gli estrattori restano in `plans/esperimenti/` (ADR-0099,
nessuna promozione) e NON si lanciano qui: scrivono i file di dati del plugin e
non conoscono `--help`, che per loro è un percorso.
"""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))

import dm  # noqa: E402

CONTRATTO = {
    "verifica": "scripts/verifica_scheda.py",
    "estrai-classi": "plans/esperimenti/classi-manuali-35-2026-11-12/estrai_classi.py",
    "estrai-liste": "plans/esperimenti/incantesimi-35-2026-11-12/estrai_liste_dndtools.py",
}


def _esegui(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *args], capture_output=True, text=True, cwd=REPO)


class TestDispatch(unittest.TestCase):
    def test_le_azioni_puntano_agli_script_veri(self):
        for azione, rel in CONTRATTO.items():
            with self.subTest(azione=azione):
                self.assertTrue((REPO / rel).exists())
                self.assertEqual((dm.SCRIPTS / dm.REGOLE[azione]).resolve(), (REPO / rel).resolve())

    def test_verifica_inoltra_i_flag_e_il_codice_d_uscita(self):
        diretto = _esegui("scripts/verifica_scheda.py", "--help")
        via_dm = _esegui("scripts/dm.py", "regole", "verifica", "--help")
        self.assertEqual(via_dm.returncode, diretto.returncode)
        self.assertEqual(
            "\n".join(r for r in via_dm.stdout.splitlines() if not r.startswith("[dm] → ")),
            diretto.stdout.rstrip("\n"),
        )

    def test_senza_azione_elenca_le_azioni_ed_esce_2(self):
        r = _esegui("scripts/dm.py", "regole")
        self.assertEqual(r.returncode, 2)
        for azione in CONTRATTO:
            self.assertIn(azione, r.stdout)

    def test_un_aiuto_non_lancia_gli_estrattori(self):
        # per loro `--help` sarebbe un percorso e riscriverebbero i dati
        for azione in ("estrai-classi", "estrai-liste"):
            with self.subTest(azione=azione):
                r = _esegui("scripts/dm.py", "regole", azione, "--help")
                self.assertEqual(r.returncode, 2)
                self.assertNotIn("→ sistemi/", r.stdout)

    def test_azione_sconosciuta_esce_non_zero(self):
        r = _esegui("scripts/dm.py", "regole", "inesistente")
        self.assertNotEqual(r.returncode, 0)


class TestRegistrazione(unittest.TestCase):
    def test_regole_e_nel_manifest_dei_tool(self):
        d = json.loads((REPO / "scripts" / "tools.manifest.json").read_text(encoding="utf-8"))
        dm_t = next(t for t in d["tools"] if t["id"] == "dm")
        self.assertIn("regole", dm_t["args"][0]["choices"])


if __name__ == "__main__":
    unittest.main()
