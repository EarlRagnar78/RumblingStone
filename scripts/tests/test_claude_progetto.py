"""`scripts/claude-progetto.sh` porta la config Claude del repo nella cartella dei thread (ADR-0140).

Nei thread del progetto Claude parte nella cartella che contiene il clone:
senza questi file non vede CLAUDE.md, hook, skillOverrides né il server
`rumblingstone-tools`. I test lavorano su una copia minima del repo in una
cartella temporanea, mai sulla cartella che contiene il clone vero.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SCRIPT = ROOT / "scripts" / "claude-progetto.sh"


class TestClaudeProgetto(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.repo = self.tmp / "Repo Con Spazio"
        (self.repo / "scripts").mkdir(parents=True)
        (self.repo / ".claude" / "hooks").mkdir(parents=True)
        shutil.copy2(SCRIPT, self.repo / "scripts" / SCRIPT.name)
        shutil.copy2(ROOT / "scripts" / "mcp_server.py", self.repo / "scripts" / "mcp_server.py")
        shutil.copy2(ROOT / ".claude" / "settings.json", self.repo / ".claude" / "settings.json")
        shutil.copy2(ROOT / ".claude" / "hooks" / "session-start.sh",
                     self.repo / ".claude" / "hooks" / "session-start.sh")
        shutil.copy2(ROOT / ".mcp.json", self.repo / ".mcp.json")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp)

    def lancia(self, *argomenti: str) -> str:
        ambiente = {**os.environ, "HOME": str(self.casa), "RS_SALTA_SKILL": "1"}
        return subprocess.run(["bash", str(self.repo / "scripts" / SCRIPT.name), *argomenti],
                              capture_output=True, text=True, check=True, env=ambiente).stdout

    @property
    def casa(self) -> Path:
        casa = self.tmp / "casa"
        casa.mkdir(exist_ok=True)
        return casa

    def test_configurazione_anche_a_livello_utente(self) -> None:
        # Dal 22/11 i thread ignorano .claude/settings.json della cartella di
        # partenza: hook, plugin spenti e server MCP arrivano solo dal livello
        # utente (misura del 25/11, ADR-0146).
        (self.casa / ".claude.json").write_text(json.dumps({"altro": 1}), encoding="utf-8")
        self.lancia()
        utente = json.loads((self.casa / ".claude" / "settings.json").read_text(encoding="utf-8"))
        originale = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
        self.assertEqual(utente["enabledPlugins"], originale["enabledPlugins"])
        self.assertEqual(set(utente["hooks"]), set(originale["hooks"]))
        comando = utente["hooks"]["SessionStart"][0]["hooks"][0]["command"]
        self.assertNotIn("$CLAUDE_PROJECT_DIR", comando)
        ancorate = [r for r in utente["permissions"]["deny"] if r.startswith("Read(/")]
        self.assertTrue(ancorate and all(r.startswith(f"Read(/{self.repo}/") for r in ancorate),
                        "a livello utente le regole ancorate sono assolute (//percorso)")
        stato = json.loads((self.casa / ".claude.json").read_text(encoding="utf-8"))
        self.assertEqual(stato["altro"], 1, "il resto di ~/.claude.json resta com'è")
        argomento = stato["mcpServers"]["rumblingstone-tools"]["args"][0]
        self.assertTrue(Path(argomento).is_absolute() and Path(argomento).is_file())
        prima = (self.casa / ".claude" / "settings.json").read_text(encoding="utf-8")
        self.lancia()
        self.assertEqual((self.casa / ".claude" / "settings.json").read_text(encoding="utf-8"), prima)

    def _comandi(self, impostazioni: dict, evento: str) -> list[str]:
        return [h["command"] for g in impostazioni["hooks"].get(evento, []) for h in g["hooks"] if h.get("type") == "command"]

    def test_l_hook_di_collocazione_arriva_al_livello_utente_una_volta_sola(self) -> None:
        # R-139: nei thread gli hook vengono da ~/.claude/settings.json, non dal settings del repo.
        # `--hook-prompt` deve esserci, a percorso assoluto e senza duplicati, a ogni lancio.
        self.lancia()
        self.lancia()
        for destinazione in (self.casa / ".claude" / "settings.json", self.tmp / ".claude" / "settings.json"):
            with self.subTest(file=str(destinazione)):
                utente = json.loads(destinazione.read_text(encoding="utf-8"))
                prompt = self._comandi(utente, "UserPromptSubmit")
                collocatori = [c for c in prompt if c.endswith('piano_ripresa.py" --hook-prompt')]
                self.assertEqual(len(collocatori), 1, prompt)
                self.assertNotIn("$CLAUDE_PROJECT_DIR", collocatori[0])
                self.assertIn(str(self.repo), collocatori[0])
                self.assertEqual(len(prompt), len(set(prompt)), "nessun comando doppio")
                originale = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
                self.assertEqual(len(prompt), len(self._comandi(originale, "UserPromptSubmit")))

    def test_un_settings_nostro_vecchio_si_riallinea_al_repo(self) -> None:
        # Il difetto: il file utente nasce all'avvio del container e resta com'era; se il repo guadagna un hook
        # dopo, nei thread già avviati non parte. Rilanciare lo script (o l'avvio di sessione) lo riallinea.
        self.lancia()
        file = self.casa / ".claude" / "settings.json"
        vecchio = json.loads(file.read_text(encoding="utf-8"))
        vecchio["hooks"]["UserPromptSubmit"][0]["hooks"] = [
            h for h in vecchio["hooks"]["UserPromptSubmit"][0]["hooks"] if "--hook-prompt" not in h["command"]]
        file.write_text(json.dumps(vecchio, indent=2) + "\n", encoding="utf-8")
        self.assertFalse([c for c in self._comandi(json.loads(file.read_text(encoding="utf-8")), "UserPromptSubmit")
                          if "--hook-prompt" in c])
        self.lancia()
        nuovo = json.loads(file.read_text(encoding="utf-8"))
        self.assertEqual(len([c for c in self._comandi(nuovo, "UserPromptSubmit") if "--hook-prompt" in c]), 1)

    def test_il_rilancio_senza_build_conserva_le_skill_spente_e_non_riscrive_il_file(self) -> None:
        # L'avvio di sessione rilancia lo script con RS_SALTA_SKILL=1 (la build l'ha già fatta lui): le copie
        # annidate spente dalla build precedente restano, e un file già uguale non si tocca (mtime).
        self._skill_e_build(0)
        file = self.casa / ".claude" / "settings.json"
        prima = json.loads(file.read_text(encoding="utf-8"))["skillOverrides"]
        self.assertEqual(prima["Repo Con Spazio:skill-a"], "off")
        self.lancia()
        dopo = json.loads(file.read_text(encoding="utf-8"))["skillOverrides"]
        self.assertEqual(dopo, prima)
        for bersaglio in (file, self.tmp / ".claude" / "settings.json"):
            m = bersaglio.stat().st_mtime_ns
            self.lancia()
            self.assertEqual(bersaglio.stat().st_mtime_ns, m, f"{bersaglio} uguale: non si riscrive")

    def test_l_avvio_di_sessione_riallinea_la_configurazione_dei_thread(self) -> None:
        testo = (ROOT / ".claude" / "hooks" / "session-start.sh").read_text(encoding="utf-8")
        self.assertIn("RS_SALTA_SKILL=1", testo)
        self.assertIn("scripts/claude-progetto.sh", testo)
        self.assertIn(".generato-da-rumblingstone", testo, "solo dove lo script ha già scritto lui")

    def _skill_e_build(self, esito: int) -> dict:
        for nome in ("skill-a", "skill-b"):
            (self.repo / "skills" / nome).mkdir(parents=True)
            (self.repo / "skills" / nome / "SKILL.md").write_text("---\nname: x\n---\n", encoding="utf-8")
        (self.repo / "skills" / "senza-skill-md").mkdir()
        build = self.repo / "scripts" / "build-skills.sh"
        build.write_text(f"#!/usr/bin/env bash\nexit {esito}\n", encoding="utf-8")
        build.chmod(0o755)
        ambiente = {k: v for k, v in os.environ.items() if k != "RS_SALTA_SKILL"}
        ambiente["HOME"] = str(self.casa)
        subprocess.run(["bash", str(self.repo / "scripts" / SCRIPT.name)],
                       capture_output=True, text=True, check=True, env=ambiente)
        return json.loads((self.tmp / ".claude" / "settings.json").read_text(encoding="utf-8"))

    def test_skill_annidate_spente_dopo_la_build(self) -> None:
        # Le skill del repo entrano due volte: copie utente e copie annidate
        # «<repo>:<skill>» dal clone (misura del 27/11, -8.420 token a chiamata).
        impostazioni = self._skill_e_build(0)
        sostituzioni = impostazioni["skillOverrides"]
        self.assertEqual(sostituzioni["Repo Con Spazio:skill-a"], "off")
        self.assertEqual(sostituzioni["Repo Con Spazio:skill-b"], "off")
        self.assertNotIn("Repo Con Spazio:senza-skill-md", sostituzioni)
        originale = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
        for chiave, valore in originale["skillOverrides"].items():
            self.assertEqual(sostituzioni[chiave], valore, "quelle che c'erano restano")

    def test_build_fallita_non_spegne_le_skill_annidate(self) -> None:
        impostazioni = self._skill_e_build(1)
        self.assertFalse([k for k in impostazioni["skillOverrides"] if k.startswith("Repo Con Spazio:")])

    def test_impostazioni_utente_altrui_non_si_toccano(self) -> None:
        (self.casa / ".claude").mkdir()
        (self.casa / ".claude" / "settings.json").write_text("{}\n", encoding="utf-8")
        uscita = self.lancia()
        self.assertEqual((self.casa / ".claude" / "settings.json").read_text(encoding="utf-8"), "{}\n")
        self.assertIn("non sono nostre", uscita)

    def test_i_plugin_nuovi_dell_account_sono_spenti(self) -> None:
        piani = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
        for nome in ("superpowers", "agentic-council", "ai-mentor", "frontend-design", "skill-creator"):
            with self.subTest(plugin=nome):
                self.assertIs(piani["enabledPlugins"].get(f"{nome}@synced"), False)

    def test_scrive_i_tre_file_con_percorsi_che_esistono(self) -> None:
        self.lancia()
        claude_md = (self.tmp / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn("Repo Con Spazio/.claude/rules/", claude_md)
        self.assertIn("fase1.py", claude_md)
        self.assertLessEqual(len(claude_md.splitlines()), 10, "il CLAUDE.md resta corto (ADR-0140)")
        self.assertNotIn("@", claude_md, "rimanda, non incorpora")

        impostazioni = json.loads((self.tmp / ".claude" / "settings.json").read_text(encoding="utf-8"))
        originale = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
        self.assertEqual(impostazioni["skillOverrides"], originale["skillOverrides"])
        comando = impostazioni["hooks"]["SessionStart"][0]["hooks"][0]["command"]
        self.assertNotIn("$CLAUDE_PROJECT_DIR", comando)
        hook = Path(subprocess.run(["bash", "-c", f"printf %s {comando}"], capture_output=True,
                                   text=True, check=True).stdout)
        self.assertTrue(hook.is_file(), f"l'hook punta a un file che c'è: {comando}")

        ancorate = [r for r in impostazioni["permissions"]["deny"] if r.startswith("Read(/")]
        self.assertTrue(ancorate and all(r.startswith("Read(/Repo Con Spazio/") for r in ancorate),
                        "le regole Read ancorate puntano dentro il repo (ADR-0142)")

        mcp = json.loads((self.tmp / ".mcp.json").read_text(encoding="utf-8"))
        argomento = mcp["mcpServers"]["rumblingstone-tools"]["args"][0]
        self.assertTrue(Path(argomento).is_absolute() and Path(argomento).is_file())

    def test_non_tocca_un_claude_md_altrui_e_rilancio_idempotente(self) -> None:
        (self.tmp / "CLAUDE.md").write_text("mio\n", encoding="utf-8")
        self.lancia()
        self.assertEqual((self.tmp / "CLAUDE.md").read_text(encoding="utf-8"), "mio\n")
        prima = (self.tmp / ".claude" / "settings.json").read_text(encoding="utf-8")
        self.lancia()
        self.assertEqual((self.tmp / ".claude" / "settings.json").read_text(encoding="utf-8"), prima)
        marca = (self.tmp / ".claude" / ".generato-da-rumblingstone").read_text(encoding="utf-8").split()
        self.assertEqual(sorted(marca), [".mcp.json", "settings.json"])

    def test_agenti_del_repo_collegati_e_hook_di_vincolo_risolto(self) -> None:
        (self.repo / ".claude" / "agents").mkdir()
        (self.repo / ".claude" / "agents" / "x.md").write_text("---\nname: x\n---\n", encoding="utf-8")
        self.lancia()
        agenti = self.tmp / ".claude" / "agents"
        self.assertTrue(agenti.is_symlink(), "collegamento, così gli agenti restano quelli del repo")
        self.assertTrue((agenti / "x.md").is_file())
        self.lancia()  # il rilancio non rompe il collegamento
        self.assertTrue((agenti / "x.md").is_file())
        impostazioni = json.loads((self.tmp / ".claude" / "settings.json").read_text(encoding="utf-8"))
        comando = impostazioni["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
        self.assertNotIn("$CLAUDE_PROJECT_DIR", comando)
        self.assertIn('vincolo_skill.py" --hook', comando)
        claude_md = (self.tmp / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn("rumblingstone-narrative-style", claude_md)
        self.assertIn("ADR-0146", claude_md)

    def test_agenti_altrui_non_si_toccano(self) -> None:
        (self.repo / ".claude" / "agents").mkdir()
        (self.tmp / ".claude" / "agents").mkdir(parents=True)
        uscita = self.lancia()
        self.assertIn("non è un collegamento nostro", uscita)
        self.assertFalse((self.tmp / ".claude" / "agents").is_symlink())

    def test_il_repo_come_destinazione_non_scrive_niente(self) -> None:
        uscita = self.lancia(str(self.repo))
        self.assertIn("repo stesso", uscita)
        self.assertFalse((self.repo / "CLAUDE.md").exists())

    def test_l_hook_trova_il_repo_dal_suo_percorso(self) -> None:
        testo = (ROOT / ".claude" / "hooks" / "session-start.sh").read_text(encoding="utf-8")
        self.assertIn('cd "$(dirname "${BASH_SOURCE[0]}")/../.."', testo)
        self.assertNotIn('cd "${CLAUDE_PROJECT_DIR', testo)


if __name__ == "__main__":
    unittest.main()
