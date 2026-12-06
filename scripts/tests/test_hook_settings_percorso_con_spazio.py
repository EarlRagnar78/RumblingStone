"""Gli hook di `.claude/settings.json` partono anche se il percorso del repo ha uno spazio.

`$CLAUDE_PROJECT_DIR` senza virgolette si spezza in due parole alla prima
spazio e nessun hook parte (E0, PIANO-MISURA-AGENTI-E-AUTOMATISMI §3). Il test
non guarda la logica degli hook: sostituisce ogni script con uno stub che scrive
un marcatore, esegue ogni `command` con `bash -c` e verifica che lo stub sia
stato raggiunto. Un secondo controllo boccia ogni comando futuro che usi la
variabile senza virgolette.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SETTINGS = sorted((ROOT / ".claude").glob("settings*.json"))
VARIABILE = "CLAUDE_PROJECT_DIR"
SCRIPT_NEL_COMANDO = re.compile(r'\$' + VARIABILE + r'/([^\s"]+)')
SENZA_VIRGOLETTE = re.compile(r'(?<!")\$\{?' + VARIABILE + r'\}?')


def comandi(percorso: Path) -> list[str]:
    cfg = json.loads(percorso.read_text(encoding="utf-8"))
    return [h["command"]
            for gruppi in cfg.get("hooks", {}).values()
            for gruppo in gruppi
            for h in gruppo.get("hooks", [])
            if h.get("type") == "command"]


class TestHookPercorsoConSpazio(unittest.TestCase):
    def test_ci_sono_comandi_da_provare(self) -> None:
        self.assertTrue(SETTINGS and any(comandi(p) for p in SETTINGS))

    def test_ogni_comando_raggiunge_lo_script_con_uno_spazio_nel_percorso(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "Repo Con Spazio"
            repo.mkdir()
            registro = Path(tmp) / "raggiunti.log"
            tutti = [c for p in SETTINGS for c in comandi(p)]
            for comando in tutti:
                trovato = SCRIPT_NEL_COMANDO.search(comando.replace('"', ''))
                self.assertIsNotNone(trovato, comando)
                stub = repo / trovato.group(1)
                stub.parent.mkdir(parents=True, exist_ok=True)
                corpo = ('import sys, pathlib\n'
                         f'open({str(registro)!r}, "a").write(" ".join(sys.argv) + "\\n")\n'
                         if stub.suffix == ".py"
                         else f'#!/bin/sh\necho "$0 $@" >> "{registro}"\n')
                stub.write_text(corpo, encoding="utf-8")
                stub.chmod(0o755)
            for comando in tutti:
                with self.subTest(comando=comando):
                    registro.write_text("", encoding="utf-8")
                    r = subprocess.run(["bash", "-c", comando], capture_output=True, text=True,
                                       env={**os.environ, VARIABILE: str(repo)}, input="{}")
                    self.assertNotIn(r.returncode, (127, 126, 2), r.stderr)
                    stub = SCRIPT_NEL_COMANDO.search(comando.replace('"', '')).group(1)
                    self.assertIn(str(repo / stub), registro.read_text(encoding="utf-8"),
                                  f"lo script non è stato raggiunto: {r.stderr.strip()}")

    def test_nessun_comando_usa_la_variabile_senza_virgolette(self) -> None:
        for percorso in SETTINGS:
            for comando in comandi(percorso):
                with self.subTest(file=percorso.name, comando=comando):
                    self.assertIsNone(SENZA_VIRGOLETTE.search(comando),
                                      f'usa ${VARIABILE} senza virgolette: scrivi "${VARIABILE}/..."')


if __name__ == "__main__":
    unittest.main()
