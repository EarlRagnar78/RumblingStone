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


def _uso(uid: str, nome: str, **input_: str) -> dict:
    return {"type": "assistant", "message": {"id": "m" + uid, "content": [
        {"type": "tool_use", "id": uid, "name": nome, "input": input_}]}}


def _esito(uid: str, contenuto) -> dict:
    return {"type": "user", "message": {"content": [
        {"type": "tool_result", "tool_use_id": uid, "content": contenuto}]}}


def _scrivi(percorso: Path, righe: list[dict]) -> Path:
    percorso.parent.mkdir(parents=True, exist_ok=True)
    percorso.write_text("\n".join(json.dumps(r) for r in righe) + "\n", encoding="utf-8")
    return percorso


class TestUscite(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.traccia = _scrivi(self.tmp / "p" / "a.jsonl", [
            _uso("t1", "Bash", command="python3 scripts/fase1.py x && python3 scripts/memoria_custode.py verifica"),
            _esito("t1", "a" * 100),
            _uso("t2", "Bash", command="cd /r && python3 scripts/memoria_custode.py verifica"),
            _esito("t2", [{"type": "text", "text": "b" * 300}]),
            _uso("t3", "Bash", command="python3 scripts/fase1.py scripts/x.py"),
            _esito("t3", "c" * 50),
            _uso("t4", "mcp__rumblingstone-tools__memoria_storica", query="x"),
            _esito("t4", "d" * 40),
            _uso("t5", "Bash", command="ls -la"),
            _esito("t5", "e" * 999),
            _uso("t6", "Read", file_path="/x"),
        ])
        _scrivi(self.tmp / "p" / "sub" / "b.jsonl", [
            _uso("t7", "Bash", command="python3 scripts/memoria_storica.py --tema T"),
            _esito("t7", "f" * 60),
        ])

    def test_associa_script_e_somma_i_caratteri(self) -> None:
        r = {x["script"]: x for x in mc.leggi_uscite([self.traccia])}
        self.assertEqual(set(r), {"memoria_custode", "fase1", "memoria_storica"})
        c = r["memoria_custode"]
        self.assertEqual((c["caratteri"], c["chiamate"], c["massimo"], c["media"]), (400, 2, 300, 200))
        self.assertEqual(c["token"], 100)
        self.assertEqual(r["fase1"]["caratteri"], 50, "fase1 conta solo quando e' solo")

    def test_tool_mcp_e_ordine(self) -> None:
        r = mc.leggi_uscite([self.traccia])
        self.assertEqual([x["caratteri"] for x in r], sorted((x["caratteri"] for x in r), reverse=True))
        self.assertEqual(r[0]["script"], "memoria_custode")
        self.assertEqual({x["script"]: x["caratteri"] for x in r}["memoria_storica"], 40)

    def test_cartella_ricorsiva(self) -> None:
        r = {x["script"]: x for x in mc.leggi_uscite(mc.trascrizioni_sotto(self.tmp))}
        self.assertEqual(r["memoria_storica"]["caratteri"], 100)
        self.assertEqual(r["memoria_storica"]["chiamate"], 2)

    def test_cli_testo_json_e_limite(self) -> None:
        u = lancia("--uscite", str(self.tmp), "--limite", "1")
        self.assertEqual(u.returncode, 0, u.stderr)
        self.assertIn("limite inferiore", u.stdout.splitlines()[0])
        self.assertIn("memoria_custode", u.stdout)
        self.assertNotIn("fase1", u.stdout)
        u = lancia("--uscite", str(self.tmp), "--limite", "0", "--json")
        dati = json.loads(u.stdout)
        self.assertIn("limite inferiore", dati["avvertenza"])
        self.assertEqual(len(dati["uscite"]), 3)
        u = lancia("--uscite", str(self.traccia), "--json")
        self.assertEqual(json.loads(u.stdout)["uscite"][0]["script"], "memoria_custode")

    def test_senza_trascrizioni_esce_2(self) -> None:
        vuota = self.tmp / "vuota"
        vuota.mkdir()
        self.assertEqual(lancia("--uscite", str(vuota)).returncode, 2)


class TestAttribuzione(unittest.TestCase):
    """Un script è attribuito solo se il comando lo ESEGUE, non se lo nomina."""

    def attr(self, comando: str):
        return mc._script_di({"name": "Bash", "input": {"command": comando}})

    def test_lettura_non_e_esecuzione(self) -> None:
        for c in ("sed -n 1,40p scripts/verifica_px.py", "cat -n scripts/sveglia_coordinatore.py",
                  "git add scripts/x.py && git commit -m y", "grep -n foo scripts/x.py | head",
                  "python3 -m pytest scripts/tests/test_x.py", "pytest scripts/tests/test_misura_contesto.py",
                  "python3 -c 'print(1)'", "ls scripts/"):
            self.assertEqual(self.attr(c), (None, False), c)

    def test_esecuzioni_riconosciute(self) -> None:
        for c in ("python3 scripts/y.py a b", "python3 -I -u ./scripts/y.py", "python scripts/y.py",
                  "bash scripts/y.py", "cd /r && python3 scripts/y.py", "FOO=1 python3 scripts/y.py",
                  "cd /r && FOO=1 timeout 60 python3 scripts/y.py", "python3 scripts/y.py | head -50",
                  "python3 scripts/y.py 2>&1 | tail", "cat f | python3 scripts/y.py",
                  "python3 /home/u/RumblingStone/scripts/y.py", "(cd r && python3 scripts/y.py)",  # <!-- validate-docs: ignore -->
                  "scripts/y.py --x", "./scripts/y.py"):
            self.assertEqual(self.attr(c), ("y", False), c)

    def test_catena_va_al_primo_e_si_dichiara(self) -> None:
        self.assertEqual(self.attr("python3 scripts/a.py && python3 scripts/b.py"), ("a", True))
        self.assertEqual(self.attr("python3 scripts/a.py; python3 scripts/b.py || true"), ("a", True))
        self.assertEqual(self.attr("python3 scripts/a.py | python3 scripts/b.py"), ("a", True))

    def test_fase1_conta_solo_da_sola(self) -> None:
        self.assertEqual(self.attr("python3 scripts/fase1.py scripts/x.py"), ("fase1", False))
        self.assertEqual(self.attr("python3 scripts/fase1.py x && python3 scripts/y.py"), ("y", False))

    def test_in_catena_nella_classifica_e_nell_avvertenza(self) -> None:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        t = _scrivi(tmp / "a.jsonl", [
            _uso("1", "Bash", command="python3 scripts/a.py && python3 scripts/b.py"), _esito("1", "x" * 10),
            _uso("2", "Bash", command="python3 scripts/a.py"), _esito("2", "x" * 10),
            _uso("3", "Bash", command="sed -n 1,3p scripts/a.py"), _esito("3", "x" * 500)])
        r = {x["script"]: x for x in mc.leggi_uscite([t])}
        self.assertEqual(set(r), {"a"})
        self.assertEqual((r["a"]["chiamate"], r["a"]["in_catena"], r["a"]["caratteri"]), (2, 1, 20))
        self.assertIn("catena", mc.AVVERTENZA_USCITE)


class TestUsciteLimiteEScarti(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        righe = []
        for i in range(12):
            righe += [_uso(f"u{i}", "Bash", command=f"python3 scripts/s{i:02d}.py"), _esito(f"u{i}", "x" * (100 - i))]
        self.traccia = _scrivi(self.tmp / "a.jsonl", righe)

    def test_testo_di_default_taglia_e_avvisa_in_testa_e_in_coda(self) -> None:
        u = lancia("--uscite", str(self.traccia))
        righe = u.stdout.splitlines()
        self.assertEqual(u.returncode, 0, u.stderr)
        avviso = "Mostrati 10 di 12 script (--limite 0 per tutti)"
        self.assertIn(avviso, righe[:4])
        self.assertEqual(righe[-1], avviso)

    def test_nessun_avviso_se_tutto_e_mostrato(self) -> None:
        self.assertNotIn("Mostrati", lancia("--uscite", str(self.traccia), "--limite", "0").stdout)
        self.assertNotIn("Mostrati", lancia("--uscite", str(self.traccia), "--limite", "12").stdout)

    def test_json_default_senza_tetto_e_json_valido_con_avviso_su_stderr(self) -> None:
        u = lancia("--uscite", str(self.traccia), "--json")
        self.assertEqual(len(json.loads(u.stdout)["uscite"]), 12)
        self.assertNotIn("Mostrati", u.stderr)
        u = lancia("--uscite", str(self.traccia), "--json", "--limite", "3")
        dati = json.loads(u.stdout)
        self.assertEqual((len(dati["uscite"]), dati["script_totali"], dati["mostrati"]), (3, 12, 3))
        self.assertIn("Mostrati 3 di 12 script", u.stderr)

    def test_limite_negativo_esce_2(self) -> None:
        u = lancia("--uscite", str(self.traccia), "--limite", "-1")
        self.assertEqual(u.returncode, 2)
        self.assertIn("--limite", u.stderr)

    def test_scarti_contati_nel_testo_e_nel_json(self) -> None:
        cattiva = self.tmp / "b.jsonl"
        cattiva.write_text('{"tool_use": rotto\n[1, "tool_"]\n"tool_x"\n', encoding="utf-8")
        stato: dict = {}
        mc.leggi_uscite([self.traccia, cattiva, self.tmp / "manca.jsonl"], stato)
        self.assertEqual(stato, {"file_letti": 2, "file_scartati": 1, "righe_scartate": 3})
        u = lancia("--uscite", str(self.tmp), "--json", "--limite", "0")
        dati = json.loads(u.stdout)
        self.assertEqual((dati["file_letti"], dati["file_scartati"], dati["righe_scartate"]), (2, 0, 3))
        self.assertIn("3 righe scartate", lancia("--uscite", str(self.tmp)).stdout)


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
