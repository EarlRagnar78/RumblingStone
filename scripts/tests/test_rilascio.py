"""Il rilascio è una PR (ADR-0100): release_plan.py sceglie tag e commit,
release_notes.py prende le note dal CHANGELOG. Su repo git temporanei, mai
sul repo reale; più due controlli sul repo vero (CHANGELOG e versione
d'accordo)."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import release_notes as rn  # noqa: E402
import release_plan as rp  # noqa: E402


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True,
                          capture_output=True, text=True).stdout.strip()


CHANGELOG = """# Changelog

## [Non rilasciato]

## [1.1.0] - 2026-11-01

### Aggiunto
- una cosa nuova

## [1.0.0] - 2026-10-23

- il primo
"""


class TestLeNote(unittest.TestCase):
    def test_la_versione_piu_recente_e_la_prima_con_un_numero(self):
        self.assertEqual(rp.newest_release(CHANGELOG), "1.1.0")
        self.assertIsNone(rp.newest_release("# C\n\n## [Non rilasciato]\n"))

    def test_la_sezione_si_ferma_alla_successiva(self):
        self.assertEqual(rn.section(CHANGELOG, "1.1.0"), "### Aggiunto\n- una cosa nuova")
        self.assertEqual(rn.section(CHANGELOG, "1.0.0"), "- il primo")
        self.assertIsNone(rn.section(CHANGELOG, "9.9.9"))

    def test_il_blocco_delle_impronte_resta(self):
        body = "vecchio testo" + rn.VERIFY + "\n\nabc  x.tar.gz"
        nuovo = rn.refreshed(body, "testo corretto")
        self.assertTrue(nuovo.startswith("testo corretto"))
        self.assertIn("abc  x.tar.gz", nuovo)
        self.assertIsNone(rn.refreshed(nuovo, "testo corretto"))


class TestIlPiano(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name)
        _git(self.repo, "init", "-q", "-b", "main")
        _git(self.repo, "config", "user.email", "t@t")
        _git(self.repo, "config", "user.name", "t")
        (self.repo / "scripts" / "dmcore").mkdir(parents=True)
        (self.repo / "skills").mkdir()
        self._scrivi("0.9.0", "skill 1")
        self.vecchio = self._commit("prima")

    def tearDown(self):
        self._tmp.cleanup()

    def _scrivi(self, versione, skill):
        (self.repo / rp.VERSION_FILE).write_text(f'__version__ = "{versione}"\n')
        (self.repo / "skills" / "S.md").write_text(skill)

    def _commit(self, msg):
        _git(self.repo, "add", "-A")
        _git(self.repo, "commit", "-qm", msg)
        return _git(self.repo, "rev-parse", "HEAD")

    def test_il_tag_va_sul_commit_che_alza_la_versione(self):
        self._scrivi("1.0.0", "skill 2")
        rilascio = self._commit("rilascio 1.0.0")
        (self.repo / "skills" / "S.md").write_text("skill 3, dopo")
        self._commit("dopo")
        p = rp.plan(str(self.repo), "1.0.0")
        self.assertEqual((p["release"], p["tag"], p["sha"]), ("true", "v1.0.0", rilascio))

    def test_se_i_pacchetti_non_cambiano_si_etichetta_la_testa(self):
        self._scrivi("1.0.0", "skill 2")
        self._commit("rilascio 1.0.0")
        (self.repo / "NOTE.md").write_text("solo documenti")
        testa = self._commit("documenti")
        self.assertEqual(rp.plan(str(self.repo), "1.0.0")["sha"], testa)

    def test_un_tag_esistente_vuol_dire_gia_rilasciata(self):
        self._scrivi("1.0.0", "skill 2")
        self._commit("rilascio 1.0.0")
        _git(self.repo, "tag", "v1.0.0")
        self.assertEqual(rp.plan(str(self.repo), "1.0.0")["release"], "false")
        self.assertEqual(rp.plan(str(self.repo), "1.0.0", explicit=True)["release"], "true")

    def test_una_versione_mai_scritta_si_ferma(self):
        with self.assertRaises(SystemExit):
            rp.plan(str(self.repo), "2.0.0")

    def test_workflow_cambiati_dopo_il_rilascio_lo_dice(self):
        self._scrivi("1.0.0", "skill 2")
        self._commit("rilascio 1.0.0")
        (self.repo / ".github" / "workflows").mkdir(parents=True)
        (self.repo / ".github" / "workflows" / "ci.yml").write_text("name: CI\n")
        (self.repo / "skills" / "S.md").write_text("skill 3, dopo")
        self._commit("workflow e skill dopo")
        self.assertEqual(rp.plan(str(self.repo), "1.0.0")["workflows_differ"], "true")


class TestLaCostruzioneERiproducibile(unittest.TestCase):
    """Misurato il 2026-10-23: due costruzioni dello stesso commit davano
    index.json diversi (l'ora di oggi e i domini da un set)."""

    def test_con_source_date_epoch_l_ora_e_fissa(self):
        import os
        import index_skills
        vecchio = os.environ.get("SOURCE_DATE_EPOCH")
        os.environ["SOURCE_DATE_EPOCH"] = "1761177600"
        try:
            self.assertEqual(index_skills._quando(), "2025-10-23T00:00:00+00:00")
        finally:
            if vecchio is None:
                del os.environ["SOURCE_DATE_EPOCH"]
            else:
                os.environ["SOURCE_DATE_EPOCH"] = vecchio

    def test_i_domini_escono_in_ordine(self):
        import index_skills
        testo = " ".join(kw for kws in index_skills.DOMAIN_KEYWORDS.values() for kw in kws)
        domini = index_skills.infer_domains_from_content("x.md", testo)
        self.assertEqual(domini, sorted(domini))
        self.assertGreater(len(domini), 1)


CHANGELOG_APERTO = """# Changelog

## [Non rilasciato]

### Aggiunto
- una cosa nuova

## [1.1.0] - 2026-11-01

- il primo
"""


class TestLaPrDiRilascio(unittest.TestCase):
    """R-296, ADR-0191: milestone.yml apre la PR di rilascio in bozza.

    Qui la parte che sta in release_plan.py: cosa si prepara e quando si salta.
    Il workflow ha il suo lato (ramo fisso, nessuna PR doppia) provato a secco
    con un `gh` finto nella PR che lo introduce.
    """

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name)
        _git(self.repo, "init", "-q", "-b", "main")
        _git(self.repo, "config", "user.email", "t@t")
        _git(self.repo, "config", "user.name", "t")
        (self.repo / "scripts" / "dmcore").mkdir(parents=True)
        (self.repo / "scripts" / "dmcore" / "__init__.py").write_text(
            '__version__ = "1.1.0"\n', encoding="utf-8")
        (self.repo / "CHANGELOG.md").write_text(CHANGELOG_APERTO, encoding="utf-8")
        _git(self.repo, "add", "-A")
        _git(self.repo, "commit", "-q", "-m", "x")
        _git(self.repo, "tag", "v1.1.0")

    def tearDown(self):
        self._tmp.cleanup()

    def test_non_rilasciato_passa_sotto_la_versione_e_ne_resta_una_vuota(self):
        nuovo = rp.prepare_changelog(CHANGELOG_APERTO, "1.2.0", "2026-12-20")
        self.assertIn("## [Non rilasciato]\n\n## [1.2.0] - 2026-12-20\n\n### Aggiunto", nuovo)
        self.assertEqual(rp.unreleased_body(nuovo), "")
        self.assertEqual(rp.newest_release(nuovo), "1.2.0")
        self.assertEqual(rn.section(nuovo, "1.2.0"), "### Aggiunto\n- una cosa nuova")

    def test_si_rifiuta_di_preparare_cio_che_non_va_rilasciato(self):
        with self.assertRaises(ValueError):
            rp.prepare_changelog(CHANGELOG_APERTO, "1.1.0", "2026-12-20")  # già c'è
        with self.assertRaises(ValueError):
            rp.prepare_changelog("# C\n\n## [Non rilasciato]\n\n## [1.1.0] - x\n", "1.2.0", "2026-12-20")
        with self.assertRaises(ValueError):
            rp.prepare_changelog(CHANGELOG_APERTO, "1.2", "2026-12-20")
        with self.assertRaises(ValueError):
            rp.prepare_changelog(CHANGELOG_APERTO, "1.2.0", "20/12/2026")

    def test_la_versione_nel_codice_si_alza(self):
        self.assertEqual(rp.bump_version('x\n__version__ = "1.1.0"\ny\n', "1.2.0"),
                         'x\n__version__ = "1.2.0"\ny\n')

    def test_prepara_tiene_changelog_e_versione_d_accordo(self):
        rp.prepare(str(self.repo), "1.2.0", "2026-12-20")
        changelog = (self.repo / "CHANGELOG.md").read_text(encoding="utf-8")
        codice = (self.repo / rp.VERSION_FILE).read_text(encoding="utf-8")
        self.assertEqual(rp.newest_release(changelog), "1.2.0")
        self.assertEqual(rp.current_version(codice), "1.2.0")

    def test_prepara_non_scrive_nulla_se_una_delle_due_fallisce(self):
        (self.repo / rp.VERSION_FILE).write_text("niente\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            rp.prepare(str(self.repo), "1.2.0", "2026-12-20")
        self.assertEqual((self.repo / "CHANGELOG.md").read_text(encoding="utf-8"), CHANGELOG_APERTO)

    def test_si_apre_solo_per_una_versione_nuova_con_righe(self):
        self.assertEqual(rp.decide(str(self.repo), "1.2.0")[0], "apri")

    def test_si_salta_se_il_tag_c_e_gia(self):
        azione, motivo = rp.decide(str(self.repo), "1.1.0")
        self.assertEqual(azione, "salta")
        self.assertIn("tag", motivo)

    def test_si_salta_se_la_pr_di_rilascio_e_gia_unita(self):
        rp.prepare(str(self.repo), "1.2.0", "2026-12-20")  # unita, ma il tag non c'è ancora
        azione, motivo = rp.decide(str(self.repo), "1.2.0")
        self.assertEqual(azione, "salta")
        self.assertIn("già", motivo)

    def test_si_salta_per_una_versione_sotto_l_ultima(self):
        rp.prepare(str(self.repo), "1.3.0", "2026-12-20")
        self.assertEqual(rp.decide(str(self.repo), "1.2.0")[0], "salta")

    def test_il_confronto_e_numerico_non_di_testo(self):
        rp.prepare(str(self.repo), "1.9.0", "2026-12-20")
        c = self.repo / "CHANGELOG.md"
        c.write_text(c.read_text(encoding="utf-8").replace(
            "## [Non rilasciato]\n", "## [Non rilasciato]\n\n- altro\n", 1), encoding="utf-8")
        self.assertEqual(rp.decide(str(self.repo), "1.10.0")[0], "apri")  # come testo 1.10 < 1.9
        self.assertEqual(rp.decide(str(self.repo), "1.9.0")[0], "salta")

    def test_si_salta_se_non_rilasciato_e_vuoto(self):
        (self.repo / "CHANGELOG.md").write_text(
            "# C\n\n## [Non rilasciato]\n\n## [1.1.0] - 2026-11-01\n", encoding="utf-8")
        azione, motivo = rp.decide(str(self.repo), "1.2.0")
        self.assertEqual(azione, "salta")
        self.assertIn("vuoto", motivo)

    def test_da_riga_di_comando(self):
        script = str(ROOT / "scripts" / "release_plan.py")
        out = subprocess.run([sys.executable, script, "--decidi", "1.2.0", "--radice", str(self.repo)],
                             capture_output=True, text=True, check=True).stdout
        self.assertIn("azione=apri", out)
        subprocess.run([sys.executable, script, "--prepara", "1.2.0", "--data", "2026-12-20",
                        "--radice", str(self.repo)], capture_output=True, text=True, check=True)
        self.assertIn("## [1.2.0] - 2026-12-20", (self.repo / "CHANGELOG.md").read_text(encoding="utf-8"))
        again = subprocess.run([sys.executable, script, "--prepara", "1.2.0", "--radice", str(self.repo)],
                               capture_output=True, text=True, check=False)
        self.assertEqual(again.returncode, 2)  # già preparata: non si prepara due volte


class TestMilestoneYmlApreLaPrSenzaDoppioni(unittest.TestCase):
    """Le garanzie del workflow stanno nel testo: le si blocca perché non si perdano."""

    def setUp(self):
        self.testo = (ROOT / ".github" / "workflows" / "milestone.yml").read_text(encoding="utf-8")

    def test_la_bozza_e_il_ramo_fisso(self):
        self.assertIn("-F draft=true", self.testo)
        self.assertIn('ramo="rilascio/v$versione"', self.testo)

    def test_non_ne_apre_una_se_ce_n_e_gia_una_o_se_e_stata_chiusa(self):
        self.assertIn('startswith("rilascio/")', self.testo)
        self.assertIn("state=all&head=", self.testo)

    def test_non_si_annulla_una_corsa_a_meta(self):
        self.assertIn("cancel-in-progress: false", self.testo)
        self.assertNotIn("cancel-in-progress: true", self.testo)

    def test_i_permessi_di_scrittura_stanno_solo_nel_job_del_rilascio(self):
        prima, dopo = self.testo.split("  rilascio:\n", 1)
        self.assertNotIn("contents: write", prima)
        self.assertIn("contents: write", dopo)
        self.assertIn("pull-requests: write", dopo)
        self.assertIn("actions: write", dopo)  # il ripiego lancia ci.yml

    def test_il_job_di_rilascio_parte_solo_da_main(self):
        self.assertIn("github.ref == 'refs/heads/main'", self.testo.split("  rilascio:\n", 1)[1])


class TestProvaASeccoDelWorkflow(unittest.TestCase):
    """Il passo «Apre la PR di rilascio» di milestone.yml, eseguito davvero con una
    milestone finta, un `gh` finto che registra le chiamate e un remoto git locale.
    Niente rete, niente PR vere. Prova che la PR è una sola, in bozza, e mai doppia."""

    GH = """#!/bin/bash
echo "$*" >> "$PROVA/gh.log"
case "$*" in
  *"state=open"*) cat "$PROVA/aperte.txt" ;;
  *"state=all&head="*) cat "$PROVA/esistenti.txt" ;;
  *"-f title"*) echo "https://example.invalid/pull/1" ;;
esac
"""

    def setUp(self):
        import yaml
        flusso = yaml.safe_load((ROOT / ".github" / "workflows" / "milestone.yml").read_text(encoding="utf-8"))
        passo = [x for x in flusso["jobs"]["rilascio"]["steps"] if x.get("name", "").startswith("Apre la PR")][0]
        self._tmp = tempfile.TemporaryDirectory()
        self.p = Path(self._tmp.name)
        (self.p / "passo.sh").write_text(passo["run"], encoding="utf-8")
        (self.p / "bin").mkdir()
        gh = self.p / "bin" / "gh"
        gh.write_text(self.GH, encoding="utf-8")
        gh.chmod(0o755)
        self.remoto = self.p / "remoto.git"
        _git(self.p, "init", "-q", "--bare", str(self.remoto))
        self.repo = self.p / "repo"
        (self.repo / "scripts" / "dmcore").mkdir(parents=True)
        (self.repo / "scripts" / "release_plan.py").write_text(
            (ROOT / "scripts" / "release_plan.py").read_text(encoding="utf-8"), encoding="utf-8")
        (self.repo / "scripts" / "dmcore" / "__init__.py").write_text('__version__ = "1.1.0"\n', encoding="utf-8")
        (self.repo / "CHANGELOG.md").write_text(CHANGELOG_APERTO, encoding="utf-8")
        _git(self.repo, "init", "-q", "-b", "main")
        _git(self.repo, "config", "user.email", "t@t")
        _git(self.repo, "config", "user.name", "t")
        _git(self.repo, "add", "-A")
        _git(self.repo, "commit", "-q", "-m", "x")
        _git(self.repo, "tag", "v1.1.0")
        _git(self.repo, "remote", "add", "origin", str(self.remoto))
        _git(self.repo, "push", "-q", "origin", "main")
        self.imposta(aperte="0", esistenti="0")

    def tearDown(self):
        self._tmp.cleanup()

    def imposta(self, aperte, esistenti):
        (self.p / "aperte.txt").write_text(aperte + "\n", encoding="utf-8")
        (self.p / "esistenti.txt").write_text(esistenti + "\n", encoding="utf-8")

    def lancia(self, pronte):
        import os
        (self.p / "gh.log").write_text("", encoding="utf-8")
        env = dict(os.environ, PROVA=str(self.p), PATH=f"{self.p / 'bin'}:{os.environ['PATH']}",
                   GITHUB_REPOSITORY="o/r", GITHUB_REPOSITORY_OWNER="o", RUNNER_TEMP=str(self.p),
                   GITHUB_STEP_SUMMARY=str(self.p / "riepilogo.md"), CON_APP="true", GH_TOKEN="x",
                   PRONTE=pronte)
        _git(self.repo, "checkout", "-q", "main")
        out = subprocess.run(["bash", "-e", str(self.p / "passo.sh")], cwd=self.repo, env=env,
                             capture_output=True, text=True, check=True)
        return out.stdout + out.stderr, (self.p / "gh.log").read_text(encoding="utf-8")

    def rami(self):
        return [r.removeprefix("refs/heads/") for r in _git(self.repo, "ls-remote", "--heads", "origin").split()[1::2]]

    def aperture(self, log):
        return sum(1 for riga in log.splitlines() if "-f title=" in riga)

    def test_una_milestone_pronta_apre_una_pr_in_bozza_sul_ramo_fisso(self):
        _, log = self.lancia("1.2.0")
        self.assertEqual(self.aperture(log), 1)
        self.assertIn("-F draft=true", log)
        self.assertIn("rilascio/v1.2.0", self.rami())
        self.assertIn("## [1.2.0] - ", _git(self.repo, "show", "origin/rilascio/v1.2.0:CHANGELOG.md"))
        self.assertIn('__version__ = "1.2.0"',
                      _git(self.repo, "show", "origin/rilascio/v1.2.0:scripts/dmcore/__init__.py"))

    def test_con_una_pr_di_rilascio_aperta_non_ne_apre_altre(self):
        self.imposta(aperte="1", esistenti="0")
        _, log = self.lancia("1.2.0 1.3.0")
        self.assertEqual(self.aperture(log), 0)
        self.assertNotIn("rilascio/v1.2.0", self.rami())

    def test_se_il_ramo_ha_gia_una_pr_anche_chiusa_non_la_riapre(self):
        self.imposta(aperte="0", esistenti="1")
        _, log = self.lancia("1.2.0")
        self.assertEqual(self.aperture(log), 0)
        self.assertNotIn("rilascio/v1.2.0", self.rami())

    def test_una_versione_gia_rilasciata_non_apre_niente(self):
        out, log = self.lancia("1.1.0")
        self.assertEqual(self.aperture(log), 0)
        self.assertIn("tag v1.1.0 esiste già", out)

    def test_una_corsa_interrotta_dopo_il_push_apre_la_pr_sul_ramo_che_c_e(self):
        self.lancia("1.2.0")
        self.imposta(aperte="0", esistenti="0")  # la PR non era stata aperta
        _, log = self.lancia("1.2.0")
        self.assertEqual(self.aperture(log), 1)
        self.assertEqual(self.rami().count("rilascio/v1.2.0"), 1)

    def test_due_corse_di_fila_con_la_pr_aperta_non_la_duplicano(self):
        _, primo = self.lancia("1.2.0")
        self.imposta(aperte="1", esistenti="1")  # ora GitHub la mostra
        _, secondo = self.lancia("1.2.0")
        self.assertEqual(self.aperture(primo) + self.aperture(secondo), 1)

    def test_con_piu_milestone_pronte_parte_la_prima_della_lista(self):
        self.lancia("1.2.0 1.3.0")
        self.assertIn("rilascio/v1.2.0", self.rami())
        self.assertNotIn("rilascio/v1.3.0", self.rami())


class TestSulRepoVero(unittest.TestCase):
    def test_il_changelog_e_la_versione_vanno_d_accordo(self):
        """La sezione più recente del CHANGELOG è la versione nel codice: chi
        apre una sezione nuova alza anche __version__, e viceversa."""
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        codice = (ROOT / rp.VERSION_FILE).read_text(encoding="utf-8")
        self.assertEqual(rp.newest_release(changelog), rp.current_version(codice))

    def test_la_sezione_non_rilasciata_ce(self):
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn("## [Non rilasciato]", changelog)


if __name__ == "__main__":
    unittest.main()
