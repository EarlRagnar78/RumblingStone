"""`scripts/misura_contesto.py`: quanto contesto prende un thread, e se cresce.

Le fixture vengono da misure vere del 27/11: la tabella di `claude -p /context`
(Claude Code 2.1.332) e una trascrizione ridotta a poche righe con la forma di
quelle in ~/.claude/projects, comprese due skill_listing che si sovrappongono
(copie utente e copie annidate «RumblingStone:<skill>»).
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import misura_contesto as mc  # noqa: E402

FIX = Path(__file__).resolve().parent / "fixtures" / "contesto"
CONTEXT = FIX / "context-2.1.332.txt"
TRASCRIZIONE = FIX / "trascrizione-doppie.jsonl"
SCRIPT = ROOT / "scripts" / "misura_contesto.py"


def lancia(*argomenti: str, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), *argomenti], capture_output=True,
                          text=True, env=env)


class TestTabellaContext(unittest.TestCase):
    def test_legge_totale_e_categorie(self) -> None:
        dati = mc.leggi_context(CONTEXT.read_text(encoding="utf-8"))
        self.assertEqual(dati["totale"], 39400)
        self.assertEqual(dati["finestra"], 500000)
        self.assertEqual(dati["modello"], "claude-fable-5-2")
        self.assertEqual(dati["categorie"]["MCP tools (deferred)"], 75400)
        self.assertEqual(dati["categorie"]["MCP server instructions"], 87)
        self.assertEqual(dati["categorie"]["Skills"], 10000)
        self.assertNotIn("Tool", dati["categorie"], "si legge solo la prima tabella")
        self.assertEqual(dati["skill_doppie"], [])

    def test_formato_cambiato_esce_2(self) -> None:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        cambiato = tmp / "c.txt"
        cambiato.write_text(CONTEXT.read_text(encoding="utf-8").replace(
            "| Category | Tokens | Percentage |", "| Categoria | Token | Percentuale |"), encoding="utf-8")
        self.assertEqual(lancia("--da-file", str(cambiato)).returncode, 2)
        senza_totale = tmp / "t.txt"
        senza_totale.write_text(CONTEXT.read_text(encoding="utf-8").replace("**Tokens:**", "**Totale:**"),
                                encoding="utf-8")
        self.assertEqual(lancia("--da-file", str(senza_totale)).returncode, 2)

    def test_skill_doppie_nella_tabella_delle_skill(self) -> None:
        testo = CONTEXT.read_text(encoding="utf-8") + "| RumblingStone:dnd-35-srd | Project | ~240 |\n"
        self.assertEqual(mc.leggi_context(testo)["skill_doppie"], ["dnd-35-srd"])

    def test_json(self) -> None:
        uscita = lancia("--da-file", str(CONTEXT), "--json")
        self.assertEqual(uscita.returncode, 0, uscita.stderr)
        self.assertEqual(json.loads(uscita.stdout)["totale"], 39400)


class TestTettoAltreChiavi(unittest.TestCase):
    def test_aggiornare_il_tetto_non_cancella_le_chiavi_di_altri_strumenti(self) -> None:
        dati = {"totale": 10, "categorie": {"Skills": 5}}
        tetto = {"totale": 20, "categorie": {"Skills": 9}, "regole_fisse_caratteri": 13713}
        self.assertEqual(mc.nuovo_tetto(dati, tetto, False)["regole_fisse_caratteri"], 13713)


class TestTrascrizione(unittest.TestCase):
    def test_conti_della_trascrizione(self) -> None:
        dati = mc.leggi_trascrizione(TRASCRIZIONE)
        self.assertEqual(dati["chiamate"], 2, "lo stesso message.id si conta una volta")
        self.assertEqual(dati["contesto_prima"], 2 + 23101 + 36033)
        self.assertEqual(dati["contesto_ultima"], 4 + 7101 + 59134)
        self.assertEqual(dati["input"], 6)
        self.assertEqual(dati["cache_scrittura_1h"], 23101)
        self.assertEqual(dati["cache_scrittura_5m"], 7101)
        self.assertEqual(dati["cache_lettura"], 36033 + 59134)
        self.assertEqual(set(dati["allegati"]),
                         {"skill_listing", "mcp_instructions_delta", "deferred_tools_delta"})
        self.assertGreater(dati["allegati"]["skill_listing"], 0)
        self.assertEqual(dati["skill_doppie"], ["dnd-35-srd", "rumblingstone-plans"])

    def test_skill_listing_ripetuta_identica_non_e_doppia(self) -> None:
        # Una lista rimandata uguale (dopo una compattazione) non è un doppione:
        # conta solo lo stesso nome con e senza prefisso.
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        f = tmp / "t.jsonl"
        riga = json.dumps({"type": "attachment", "attachment": {
            "type": "skill_listing", "content": "- dnd-35-srd: x", "names": ["dnd-35-srd"]}})
        f.write_text(riga + "\n" + riga + "\n", encoding="utf-8")
        self.assertEqual(mc.leggi_trascrizione(f)["skill_doppie"], [])

    def test_check_su_trascrizione_con_doppie_esce_1(self) -> None:
        self.assertEqual(lancia("--trascrizione", str(TRASCRIZIONE)).returncode, 0)
        uscita = lancia("--trascrizione", str(TRASCRIZIONE), "--check")
        self.assertEqual(uscita.returncode, 1)
        self.assertIn("skill doppie", uscita.stdout)

    def test_ultima_trascrizione(self) -> None:
        casa = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, casa)
        cartella = casa / ".claude" / "projects" / "-x"
        cartella.mkdir(parents=True)
        vecchia, nuova = cartella / "a.jsonl", cartella / "b.jsonl"
        vecchia.write_text("", encoding="utf-8")
        shutil.copy2(TRASCRIZIONE, nuova)
        os.utime(vecchia, (1, 1))
        self.assertEqual(mc.ultima_trascrizione(casa), nuova)
        uscita = lancia("--ultima", "--json", env={**os.environ, "HOME": str(casa)})
        self.assertEqual(json.loads(uscita.stdout)["chiamate"], 2)


class TestTetto(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.tetto = self.tmp / "tetto.json"
        self.tetto.write_text((ROOT / "plans" / "contesto" / "tetto.json").read_text(encoding="utf-8"),
                              encoding="utf-8")

    def fixture(self, **cambi: str) -> Path:
        testo = CONTEXT.read_text(encoding="utf-8")
        for vecchio, nuovo in cambi.values():
            testo = testo.replace(vecchio, nuovo)
        f = self.tmp / "c.txt"
        f.write_text(testo, encoding="utf-8")
        return f

    def test_il_tetto_del_repo_viene_dalla_fixture_vera(self) -> None:
        tetto = json.loads((ROOT / "plans" / "contesto" / "tetto.json").read_text(encoding="utf-8"))
        self.assertIn("_cos_e", tetto)
        self.assertEqual(tetto["claude"], "2.1.332")
        self.assertEqual(tetto["data"], "2026-11-27")
        self.assertEqual(tetto["totale"], 39400)
        self.assertEqual(tetto["categorie"]["Skills"], 10000)
        self.assertNotIn("Free space", tetto["categorie"], "lo spazio libero non è un costo")

    def test_check_entro_il_cinque_per_cento(self) -> None:
        f = self.fixture(a=("| Skills | 10k |", "| Skills | 10.4k |"), b=("39.4k / 500k", "39.8k / 500k"))
        self.assertEqual(lancia("--da-file", str(f), "--check", "--tetto", str(self.tetto)).returncode, 0)

    def test_check_oltre_il_cinque_per_cento_esce_1(self) -> None:
        f = self.fixture(a=("| Skills | 10k |", "| Skills | 10.6k |"))
        uscita = lancia("--da-file", str(f), "--check", "--tetto", str(self.tetto))
        self.assertEqual(uscita.returncode, 1)
        self.assertIn("Skills", uscita.stdout)
        f = self.fixture(a=("39.4k / 500k", "41.5k / 500k"))
        self.assertEqual(lancia("--da-file", str(f), "--check", "--tetto", str(self.tetto)).returncode, 1)

    def test_aggiorna_tetto_abbassa_e_non_alza_senza_forza(self) -> None:
        f = self.fixture(a=("| Skills | 10k |", "| Skills | 2k |"),
                         b=("| System prompt | 10.7k |", "| System prompt | 12k |"))
        self.assertEqual(lancia("--da-file", str(f), "--aggiorna-tetto", "--tetto", str(self.tetto)).returncode, 0)
        tetto = json.loads(self.tetto.read_text(encoding="utf-8"))
        self.assertEqual(tetto["categorie"]["Skills"], 2000)
        self.assertEqual(tetto["categorie"]["System prompt"], 10700, "non si alza senza --forza")
        self.assertIn("_cos_e", tetto)
        lancia("--da-file", str(f), "--aggiorna-tetto", "--forza", "--tetto", str(self.tetto))
        tetto = json.loads(self.tetto.read_text(encoding="utf-8"))
        self.assertEqual(tetto["categorie"]["System prompt"], 12000)


class TestAvvio(unittest.TestCase):
    def test_avvio_con_un_claude_finto(self) -> None:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        finto = tmp / "claude"
        finto.write_text(
            "#!/usr/bin/env bash\n"
            f'if [ "$1" = "--version" ]; then echo "9.9.9 (Claude Code)"; exit 0; fi\n'
            f'pwd > "{tmp}/cwd"; cat "{CONTEXT}"\n', encoding="utf-8")
        finto.chmod(0o755)
        env = {**os.environ, "PATH": f"{tmp}{os.pathsep}{os.environ['PATH']}"}
        uscita = lancia("--avvio", "--cartella", str(tmp), "--json", env=env)
        self.assertEqual(uscita.returncode, 0, uscita.stderr)
        dati = json.loads(uscita.stdout)
        self.assertEqual(dati["claude"], "9.9.9")
        self.assertEqual(dati["totale"], 39400)
        self.assertEqual((tmp / "cwd").read_text(encoding="utf-8").strip(), str(tmp))

    def test_cartella_predefinita(self) -> None:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        repo = tmp / "Repo"
        repo.mkdir()
        self.assertEqual(mc.cartella_predefinita(repo), repo)
        (tmp / "CLAUDE.md").write_text("<!-- Generato da Repo/scripts/claude-progetto.sh -->\n",
                                       encoding="utf-8")
        self.assertEqual(mc.cartella_predefinita(repo), tmp)


if __name__ == "__main__":
    unittest.main()
