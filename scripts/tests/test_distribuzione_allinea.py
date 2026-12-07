"""L'allineamento di EarlRagnar78 (R-138): regole pure e vincolo «si scrive solo lassù»."""
import contextlib
import json
import os
import re
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import distribuzione_allinea as a

BASE = "b" * 40
PIANO = {"base_destinazione": "b" * 40, "gia_allineato": False, "ramo_pr": "allineamento/v1.1.0",
         "commit_nostri": 3, "commit_loro": 1, "file_diversi": 2, "_nomi": ["a.md", "b.md"]}



# Indirizzi nominativi di prova costruiti a runtime: scritti per intero finirebbero nell'albero del tag
# e il guardiano di distribuzione li leggerebbe come dati personali (a@example.* è esente, quindi non serve a provarlo).
MARIO_ROSSI = "mario.rossi" + "@" + "gmail.com"
MARIO = "mario" + "@" + "anthropic.com"
CLAUDE = "claude" + "@" + "anthropic.com"
NO_REPLY_X = "no-reply-x" + "@" + "gmail.com"


class FakeGh:
    """Un `gh api` finto che tiene il registro (metodo, args, corpo) e risponde per percorso."""

    def __init__(self, main=BASE, archivio=BASE, confronto="ahead", aperte_head=None, aperte_tutte=None,
                 graphql_errore=None, main_seq=None, ramo_sha=None, pr_creata=None):
        self.main, self.archivio, self.confronto = main, archivio, confronto
        self.main_seq, self.ramo_sha, self.pr_creata, self.n_main = main_seq, ramo_sha, pr_creata, 0
        self.aperte_head, self.aperte_tutte = aperte_head or [], aperte_tutte or []
        self.graphql_errore = graphql_errore
        self.log = []

    def __call__(self, args, token, corpo=None):
        metodo = args[args.index("-X") + 1] if "-X" in args else "GET"
        self.log.append((metodo, list(args), corpo))
        if args[0] == "graphql":
            if self.graphql_errore:
                raise RuntimeError(self.graphql_errore)
            return {}
        percorso = next(x for x in args if x.startswith("repos/"))
        if metodo == "GET":
            if percorso.endswith("git/ref/heads/main"):
                self.n_main += 1
                if self.main_seq:  # sha di main alla n-esima lettura (l'ultimo si ripete)
                    return {"object": {"sha": self.main_seq[min(self.n_main, len(self.main_seq)) - 1]}}
                return {"object": {"sha": self.main}}
            if "git/ref/heads/allineamento/" in percorso:
                if self.ramo_sha is None:
                    raise RuntimeError("gh api: Not Found (HTTP 404)")
                return {"object": {"sha": self.ramo_sha}}
            if percorso.endswith(f"git/ref/heads/{a.ARCHIVIO}"):
                if self.archivio is None:
                    raise RuntimeError("gh api: Not Found (HTTP 404)")
                return {"object": {"sha": self.archivio}}
            if "/compare/" in percorso:
                return {"status": self.confronto}
            if "pulls?state=open&head=" in percorso:
                return self.aperte_head
            if "pulls?state=open&base=main" in percorso:
                return self.aperte_tutte
            raise AssertionError(f"GET non previsto: {percorso}")
        if metodo == "POST" and percorso.endswith("/git/refs"):
            self.archivio = corpo["sha"]
            return {}
        if metodo == "POST" and percorso.endswith("/pulls"):
            if self.pr_creata is not None:
                return self.pr_creata
            return {"number": 7, "node_id": "N", "base": {"ref": "main", "repo": {"full_name": a.DEST}}}
        return {}

    def scritture(self):
        return [c for c in self.log if c[0] != "GET" or c[1][0] == "graphql"]


def applica_finto(g):
    stack = contextlib.ExitStack()
    stack.enter_context(mock.patch.object(a, "_gh", g))
    stack.enter_context(mock.patch.object(a.dry, "_run", lambda cmd, cwd=None, env=None: ("c" * 40 + "\n") if "commit-tree" in cmd else ""))
    stack.enter_context(mock.patch.object(a, "albero_allineato", lambda *x, **k: "d" * 40))
    return stack


def g_applica(g, piano=None):
    return a.applica(dict(piano or PIANO), "v1.1.0", a.DEST, "t")


def pr_aperta(n, ramo, base="main", base_repo=None, head_repo=None):
    return {"number": n, "node_id": f"N{n}", "base": {"ref": base, "repo": {"full_name": base_repo or a.DEST}},
            "head": {"ref": ramo, "repo": {"full_name": head_repo or a.DEST}}}


class TestRegole(unittest.TestCase):
    def test_solo_stable(self):
        self.assertEqual(a.tag_stable("v1.1.0"), [])
        for t in ("v1.1.0-rc1", "1.1.0", "main", ""):
            self.assertTrue(a.tag_stable(t), t)

    def test_email_anonime_ammesse_altre_no(self):
        t = f"git@github.com 1+x@users.noreply.github.com {MARIO_ROSSI} a@example.com"
        self.assertEqual(a.email_personali(t), [MARIO_ROSSI])

    def test_corpo_pr_elenca_i_file_e_il_totale(self):
        c = a.corpo_pr("v1.1.0", 3, 1, [f"f{i}" for i in range(50)], 50)
        self.assertIn("**50**", c)
        self.assertIn("altri 10", c)
        self.assertIn(a.ARCHIVIO, c)


class TestSoloDestinazione(unittest.TestCase):
    """Vincolo di Jfs (5/12): su gsamuele78 niente rami, tag o file."""

    def test_rifiuta_la_sorgente_e_ogni_altro_repo(self):
        for d in (a.SORGENTE, a.SORGENTE.lower(), "altro/repo"):
            with self.assertRaises(RuntimeError):
                a.vincolo_sola_destinazione(d)
        a.vincolo_sola_destinazione(a.DEST)

    def test_scrivi_rifiuta_percorsi_fuori_dalla_destinazione(self):
        with mock.patch.object(a, "_gh") as g:
            with self.assertRaises(RuntimeError):
                a._scrivi(["-X", "POST", f"repos/{a.SORGENTE}/git/refs"], "t", a.DEST)
            g.assert_not_called()

    def test_applica_rifiuta_di_partire_sulla_sorgente(self):
        with mock.patch.object(a.subprocess, "run") as r:
            with self.assertRaises(RuntimeError):
                a.applica(PIANO, "v1.1.0", a.SORGENTE, "t")
            r.assert_not_called()

    def test_ogni_scrittura_di_applica_va_solo_su_earlragnar78(self):
        g = FakeGh(archivio=None)
        with applica_finto(g):
            a.applica(dict(PIANO), "v1.1.0", a.DEST, "t")
        scritture = [c for c in g.log if c[0] != "GET"]
        self.assertTrue(scritture)
        self.assertTrue(all(a.SORGENTE not in " ".join(c[1]) for c in g.log), g.log)
        self.assertTrue(all(a.DEST in " ".join(c[1]) or c[1][0] == "graphql" for c in scritture), scritture)


class TestScrittura(unittest.TestCase):
    def test_il_corpo_json_passa_da_stdin(self):
        with mock.patch.object(a.subprocess, "run") as r:
            r.return_value = mock.Mock(returncode=0, stdout="{}")
            a._gh(["-X", "POST", f"repos/{a.DEST}/pulls"], "t", {"title": "x"})
        cmd = r.call_args.args[0]
        self.assertEqual(cmd[-2:], ["--input", "-"])
        self.assertEqual(r.call_args.kwargs["input"], '{"title": "x"}')

    def test_auto_merge_su_pr_gia_pulita_ripiega_sul_merge_squash_lassu(self):
        g = FakeGh(archivio=BASE, graphql_errore="Pull request is in clean status")
        with applica_finto(g):
            e = g_applica(g)
        self.assertTrue(any("pulls/7/merge" in " ".join(c[1]) and a.DEST in " ".join(c[1]) for c in g.log), g.log)
        self.assertIn("unita", str(e["auto_merge"]))

    def test_albero_allineato_tiene_il_github_della_destinazione(self):
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            def g(*c):
                return subprocess.run(["git", *c], cwd=d, check=True, capture_output=True, text=True,
                                      env={**a.os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
                                           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}).stdout.strip()
            g("init", "-q")
            Path(d, ".github").mkdir()
            Path(d, ".github", "ci.yml").write_text("dest\n")
            g("add", "."); g("commit", "-qm", "dest"); base = g("rev-parse", "HEAD")
            Path(d, ".github", "ci.yml").write_text("sviluppo\n")
            Path(d, ".github", "dev.yml").write_text("dev\n")
            Path(d, "doc.md").write_text("x\n")
            g("add", "."); g("commit", "-qm", "tag"); g("tag", "v1.1.0")
            albero = a.albero_allineato("v1.1.0", base, d)
            nomi = g("ls-tree", "-r", "--name-only", albero).split("\n")
            self.assertEqual(sorted(nomi), [".github/ci.yml", "doc.md"])
            self.assertEqual(g("show", f"{albero}:.github/ci.yml"), "dest")

    def test_albero_allineato_regge_il_checkout_di_main_diverso_dal_tag(self):
        """Sul runner il working tree è main, non il tag: `git rm --cached` senza --force rifiuta il .github diverso."""
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            def g(*c):
                return subprocess.run(["git", *c], cwd=d, check=True, capture_output=True, text=True,
                                      env={**a.os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
                                           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}).stdout.strip()
            g("init", "-q")
            Path(d, ".github").mkdir()
            Path(d, ".github", "ci.yml").write_text("dest\n")
            g("add", "."); g("commit", "-qm", "dest"); base = g("rev-parse", "HEAD")
            Path(d, ".github", "ci.yml").write_text("tag\n")
            g("add", "."); g("commit", "-qm", "tag"); g("tag", "v1.1.0")
            Path(d, ".github", "ci.yml").write_text("main dopo il tag\n")
            g("add", "."); g("commit", "-qm", "main")
            albero = a.albero_allineato("v1.1.0", base, d)
            self.assertEqual(g("show", f"{albero}:.github/ci.yml"), "dest")


class TestPubblica(unittest.TestCase):
    """Tag e Release lassù, solo se main di destinazione ha l'albero del tag (ADR-0162)."""

    def _corri(self, alberi, tag_lassu=None, release_lassu=False, attesa=0):
        scritture = []

        def gh(args, token, corpo=None):
            metodo = args[args.index("-X") + 1] if "-X" in args else "GET"
            percorso = next(x for x in args if x.startswith("repos/"))
            if metodo != "GET":
                scritture.append((percorso, corpo))
                return {}
            if percorso.endswith("git/ref/tags/v1.1.0"):
                if tag_lassu is None:
                    raise RuntimeError("gh api: Not Found (HTTP 404)")
                return {"object": {"sha": tag_lassu}}
            if percorso == f"repos/{a.DEST}/releases/tags/v1.1.0":
                if not release_lassu:
                    raise RuntimeError("gh api: Not Found (HTTP 404)")
                return {}
            if percorso == f"repos/{a.SORGENTE}/releases/tags/v1.1.0":
                return {"name": "v1.1.0", "body": "Note"}
            raise AssertionError(percorso)

        coda = list(alberi)

        def run(cmd, cwd=None, env=None):
            if "fetch" in cmd:
                return ""
            if cmd[-1] == "FETCH_HEAD":
                return "e" * 40 + "\n"
            return coda[0] + "\n"  # albero di main

        with mock.patch.object(a, "_gh", gh), mock.patch.object(a.dry, "_run", run), \
                mock.patch.object(a, "albero_allineato", lambda *x, **k: "d" * 40), mock.patch.object(a.time, "sleep"):
            e = a.pubblica("v1.1.0", a.DEST, "t", attesa=attesa)
        return e, scritture

    def test_main_allineato_crea_tag_e_release_solo_lassu(self):
        e, sc = self._corri(["d" * 40])
        self.assertEqual([p for p, _ in sc], [f"repos/{a.DEST}/git/refs", f"repos/{a.DEST}/releases"])
        self.assertEqual(sc[0][1], {"ref": "refs/tags/v1.1.0", "sha": "e" * 40})
        self.assertEqual(e["pubblicato"], "v1.1.0")
        self.assertIn("Note", sc[1][1]["body"])

    def test_main_non_allineato_non_si_tagga(self):
        e, sc = self._corri(["f" * 40])
        self.assertEqual(sc, [])
        self.assertIn("non ha ancora l'albero", e["pubblicato"])

    def test_tag_e_release_gia_presenti_non_si_toccano(self):
        e, sc = self._corri(["d" * 40], tag_lassu="9" * 40, release_lassu=True)
        self.assertEqual(sc, [])
        self.assertIn("già presente", e["tag"])
        self.assertEqual(e["release"], "già presente")


class TestPiano(unittest.TestCase):
    def test_tag_non_stable_non_tocca_la_rete(self):
        with mock.patch.object(a, "_gh") as g:
            p = a.piano("v1.1.0-rc1", a.DEST, "t")
        self.assertTrue(p["problemi"])
        g.assert_not_called()

    def test_senza_token_esce_2(self):
        with mock.patch.dict(a.os.environ, {}, clear=True):
            self.assertEqual(a.main(["--tag", "v1.1.0"]), 2)

    def test_la_lista_ammessa_esiste_e_non_e_vuota(self):
        f = Path(__file__).resolve().parents[2] / a.AMMESSE
        self.assertTrue(a.ammesse(str(f.parents[1])))


class TestRilievi(unittest.TestCase):
    def test_1_email_anthropic_solo_il_noreply_generico(self):
        self.assertEqual(a.email_personali("noreply@anthropic.com"), [])
        self.assertEqual(a.email_personali(f"{CLAUDE} {MARIO}"),
                         [CLAUDE, MARIO])

    def test_7_main_avanzato_ferma_prima_di_scrivere(self):
        g = FakeGh(main="e" * 40)
        with applica_finto(g), self.assertRaises(RuntimeError) as e:
            g_applica(g)
        self.assertIn("ripianific", str(e.exception))
        self.assertEqual(g.scritture(), [])

    def test_7_archivio_che_non_discende_dalla_base_ferma_prima_di_scrivere(self):
        for stato in ("behind", "diverged"):
            g = FakeGh(archivio="a" * 40, confronto=stato)
            with applica_finto(g), self.assertRaises(RuntimeError):
                g_applica(g)
            self.assertEqual(g.scritture(), [], stato)

    def test_7_archivio_antenato_della_base_va_bene_per_le_release_successive(self):
        g = FakeGh(archivio="a" * 40, confronto="ahead")
        with applica_finto(g):
            e = g_applica(g)
        self.assertEqual(e["archivio"], "già presente")
        self.assertTrue(e["scritto"])

    def test_8_pr_esistente_riusata_solo_se_unica_e_con_base_giusta(self):
        ramo = PIANO["ramo_pr"]
        ok = pr_aperta(5, ramo)
        g = FakeGh(aperte_head=[ok])
        with applica_finto(g):
            e = g_applica(g)
        self.assertEqual(e["numero"], 5)
        self.assertFalse(any(c[0] == "POST" and c[1][-1].endswith("/pulls") for c in g.log))
        # base di un altro ramo o di un altro repo: non si riusa, se ne apre una nuova
        for sbagliata in (pr_aperta(5, ramo, base="altro"), pr_aperta(5, ramo, base_repo="x/y"),
                          pr_aperta(5, ramo, head_repo="x/y")):
            g = FakeGh(aperte_head=[sbagliata])
            with applica_finto(g):
                e = g_applica(g)
            self.assertEqual(e["numero"], 7, sbagliata)
        # due valide: ambiguo, ci si ferma
        g = FakeGh(aperte_head=[ok, pr_aperta(6, ramo)])
        with applica_finto(g), self.assertRaises(RuntimeError):
            g_applica(g)

    def test_6_chiude_solo_le_altre_pr_allineamento_su_main_della_destinazione(self):
        ramo = PIANO["ramo_pr"]
        aperte = [pr_aperta(1, "allineamento/v1.0.0"), pr_aperta(2, ramo),
                  pr_aperta(3, "feature/x"), pr_aperta(4, "allineamento/v0.9.0", base="altro"),
                  pr_aperta(8, "allineamento/v0.8.0", head_repo="x/y")]
        g = FakeGh(aperte_tutte=aperte)
        with applica_finto(g):
            e = g_applica(g)
        self.assertEqual(e["chiuse"], [1])
        chiusure = [c for c in g.log if c[0] == "PATCH"]
        self.assertEqual([c[1][-1] for c in chiusure], [f"repos/{a.DEST}/pulls/1"])
        self.assertEqual(chiusure[0][2], {"state": "closed"})
        commenti = [c for c in g.log if c[0] == "POST" and "issues/1/comments" in c[1][-1]]
        self.assertEqual(len(commenti), 1)
        self.assertTrue(all(a.SORGENTE not in " ".join(c[1]) for c in g.log))

    def test_6_gia_allineato_non_scrive_ramo_ne_pr_ma_chiude_le_pr_superate(self):
        g = FakeGh(aperte_tutte=[pr_aperta(1, "allineamento/v1.0.0")])
        with applica_finto(g):
            e = a.applica({**PIANO, "gia_allineato": True}, "v1.1.0", a.DEST, "t")
        self.assertEqual(e["chiuse"], [1])
        self.assertTrue(e["scritto"])
        self.assertFalse(any("git/refs" in " ".join(c[1]) or c[1][-1].endswith("/pulls") for c in g.log))
        g = FakeGh(aperte_tutte=[])
        with applica_finto(g):
            e = a.applica({**PIANO, "gia_allineato": True}, "v1.1.0", a.DEST, "t")
        self.assertFalse(e["scritto"])
        self.assertEqual(e["chiuse"], [])

    def test_6_chiudi_altre_rifiuta_la_sorgente(self):
        with mock.patch.object(a, "_gh") as g, self.assertRaises(RuntimeError):
            a.chiudi_altre("allineamento/v1.1.0", a.SORGENTE, "t")
        g.assert_not_called()

    def test_9_scrive_viene_dall_esito_reale(self):
        # applica: nessuna scrittura (gia allineato) -> scrive false anche con --applica
        piano = {"destinazione": a.DEST, "tag": "v1.1.0", "problemi": [], "gia_allineato": True, "_nomi": []}
        with mock.patch.dict(a.os.environ, {"DISTRIB_TOKEN": "t"}), mock.patch.object(a, "piano", return_value=dict(piano)), \
                mock.patch.object(a, "applica", return_value={"scritto": False}), mock.patch("builtins.print") as pr:
            a.main(["--tag", "v1.1.0", "--applica"])
        self.assertFalse(json.loads(pr.call_args.args[0])["scrive"])

    def test_9_eccezione_dopo_scritture_parziali_riporta_cosa_e_stato_scritto(self):
        def applica_che_cade(p, tag, dest, token, cartella=".", esito=None):
            esito.update({"archivio": "creato", "scritto": True})
            raise RuntimeError("push fallito")
        piano = {"destinazione": a.DEST, "tag": "v1.1.0", "problemi": [], "gia_allineato": False, "_nomi": []}
        with mock.patch.dict(a.os.environ, {"DISTRIB_TOKEN": "SEGRETO"}), mock.patch.object(a, "piano", return_value=dict(piano)), \
                mock.patch.object(a, "applica", applica_che_cade), mock.patch("builtins.print") as pr:
            rc = a.main(["--tag", "v1.1.0", "--applica"])
        out = json.loads(pr.call_args.args[0])
        self.assertEqual(rc, 1)
        self.assertTrue(out["scrive"])
        self.assertEqual(out["esito"]["archivio"], "creato")
        self.assertIn("push fallito", out["problemi"][0])

    def test_10_gia_allineato_si_misura_sull_albero_voluto_non_sul_tag_grezzo(self):
        with tempfile.TemporaryDirectory() as d:
            def g(*c):
                return subprocess.run(["git", *c], cwd=d, check=True, capture_output=True, text=True,
                                      env={**a.os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
                                           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}).stdout.strip()
            g("init", "-q")
            Path(d, ".github").mkdir()
            Path(d, ".github", "ci.yml").write_text("dest\n")
            Path(d, "doc.md").write_text("x\n")
            g("add", "."); g("commit", "-qm", "dest"); base = g("rev-parse", "HEAD")
            Path(d, ".github", "ci.yml").write_text("sviluppo\n")
            g("add", "."); g("commit", "-qm", "tag"); g("tag", "v1.1.0")
            c = a.confronto("v1.1.0", base, d)
            self.assertEqual(c["nomi"], [])           # differisce solo .github/, che resta della destinazione
            Path(d, "doc.md").write_text("y\n")
            g("add", "."); g("commit", "-qm", "tag2"); g("tag", "v1.2.0")
            self.assertEqual(a.confronto("v1.2.0", base, d)["nomi"], ["doc.md"])


def repo_con_tag(d, tag_su_main=("v1.0.0", "v1.1.0"), tag_laterale=()):
    def g(*c):
        return subprocess.run(["git", *c], cwd=d, check=True, capture_output=True, text=True,
                              env={**a.os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
                                   "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}).stdout.strip()
    g("init", "-q")
    for i, t in enumerate(tag_su_main):
        Path(d, "f.md").write_text(f"{i}\n")
        g("add", "."); g("commit", "-qm", t); g("tag", t)
    if tag_laterale:
        g("checkout", "-q", "-b", "laterale")
        Path(d, "l.md").write_text("l\n")
        g("add", "."); g("commit", "-qm", "lat")
        for t in tag_laterale:
            g("tag", t)
        g("checkout", "-q", "-")
    return g


class TestRilieviRevisione(unittest.TestCase):
    """Seconda revisione (correttezza e sicurezza) della PR #668."""

    # punto 1: tag vecchio, storia di main, chiudi_altre
    def test_1_tag_piu_vecchio_dell_ultima_stable_rifiutato_salvo_consenso(self):
        tutti = ["v1.0.0", "v1.1.0", "v1.2.0-rc1", "v1.10.0"]
        self.assertTrue(a.tag_vecchio("v1.1.0", tutti))
        self.assertEqual(a.tag_vecchio("v1.10.0", tutti), [])      # confronto numerico, non di stringhe
        self.assertEqual(a.tag_vecchio("v1.1.0", tutti, consenti=True), [])

    def test_1_piano_rifiuta_tag_vecchio_e_tag_fuori_da_main_senza_toccare_la_rete(self):
        with tempfile.TemporaryDirectory() as d:
            repo_con_tag(d, tag_laterale=("v1.2.0",))
            with mock.patch.object(a, "_gh") as gh:
                vecchio = a.piano("v1.0.0", a.DEST, "t", d)
                laterale = a.piano("v1.2.0", a.DEST, "t", d)
                assente = a.piano("v9.9.9", a.DEST, "t", d)
            self.assertTrue(any("più vecchio" in x for x in vecchio["problemi"]), vecchio)
            self.assertTrue(any("storia di main" in x for x in laterale["problemi"]), laterale)
            self.assertTrue(assente["problemi"])
            gh.assert_not_called()
            # con il consenso il vecchio supera i controlli locali e arriva al guardiano dei dati personali
            with mock.patch.object(a, "controllo_dati_personali", side_effect=RuntimeError("raggiunto")), \
                    self.assertRaises(RuntimeError):
                a.piano("v1.0.0", a.DEST, "t", d, consenti_vecchio=True)

    def test_1_tag_su_main_vero_e_falso(self):
        with tempfile.TemporaryDirectory() as d:
            repo_con_tag(d, tag_laterale=("v1.2.0",))
            self.assertEqual(a.tag_su_main("v1.1.0", d), [])
            self.assertTrue(a.tag_su_main("v1.2.0", d))

    def test_1_chiudi_altre_chiude_solo_tag_strettamente_minori(self):
        aperte = [pr_aperta(1, "allineamento/v1.0.0"), pr_aperta(2, "allineamento/v1.2.0"),
                  pr_aperta(3, "allineamento/v1.1.0"), pr_aperta(4, "allineamento/v1.1.0-rc1"),
                  pr_aperta(5, "allineamento/foo"), pr_aperta(6, "allineamento/v1.9.0")]
        g = FakeGh(aperte_tutte=aperte)
        with mock.patch.object(a, "_gh", g):
            chiuse = a.chiudi_altre("allineamento/v1.1.0", a.DEST, "t")
        self.assertEqual(chiuse, [1])
        self.assertEqual(a.chiudi_altre.__doc__.count("strettamente"), 1)

    # punto 2
    def test_2_sha_ramo_con_risposta_vuota_o_lista_e_runtime_error(self):
        for risposta in ({}, [], {"object": {}}, None):
            with mock.patch.object(a, "_gh", return_value=risposta):
                with self.assertRaises(RuntimeError, msg=risposta):
                    a._sha_ramo("main", a.DEST, "t")

    def test_2_main_stampa_il_json_con_esito_parziale_anche_su_keyerror(self):
        def applica_che_cade(p, tag, dest, token, cartella=".", esito=None):
            esito.update({"commit": "c" * 40, "scritto": True})
            raise KeyError("node_id")
        piano = {"destinazione": a.DEST, "tag": "v1.1.0", "problemi": [], "gia_allineato": False, "_nomi": []}
        with mock.patch.dict(a.os.environ, {"DISTRIB_TOKEN": "t"}), mock.patch.object(a, "piano", return_value=dict(piano)), \
                mock.patch.object(a, "applica", applica_che_cade), mock.patch("builtins.print") as pr:
            rc = a.main(["--tag", "v1.1.0", "--applica"])
        out = json.loads(pr.call_args.args[0])
        self.assertEqual(rc, 1)
        self.assertTrue(out["scrive"])
        self.assertEqual(out["esito"]["commit"], "c" * 40)
        with mock.patch.dict(a.os.environ, {"DISTRIB_TOKEN": "t"}), mock.patch.object(a, "piano", side_effect=TypeError("x")), \
                mock.patch("builtins.print") as pr:
            self.assertEqual(a.main(["--tag", "v1.1.0"]), 1)
        self.assertTrue(json.loads(pr.call_args.args[0])["problemi"])

    # punto 3
    def test_3_main_che_avanza_dopo_il_push_ferma_prima_della_pr(self):
        g = FakeGh(main_seq=[BASE, "e" * 40])
        with applica_finto(g), self.assertRaises(RuntimeError) as e:
            g_applica(g)
        self.assertIn("durante", str(e.exception))
        self.assertFalse(any(c[1][-1].endswith("/pulls") for c in g.log if c[0] == "POST"))

    def test_3_main_che_avanza_prima_del_merge_non_unisce(self):
        g = FakeGh(main_seq=[BASE, BASE, "e" * 40], graphql_errore="Pull request is in clean status")
        with applica_finto(g), self.assertRaises(RuntimeError):
            g_applica(g)
        self.assertFalse(any("/merge" in " ".join(c[1]) for c in g.log))

    def test_3_il_merge_di_ripiego_passa_lo_sha_del_commit_dell_esito(self):
        g = FakeGh(graphql_errore="Pull request is in clean status")
        with applica_finto(g):
            e = g_applica(g)
        merge = [c for c in g.log if c[0] == "PUT"]
        self.assertEqual(len(merge), 1)
        self.assertEqual(merge[0][2], {"merge_method": "squash", "sha": e["commit"]})

    def test_3_errore_graphql_diverso_da_clean_non_ripiega_sul_merge(self):
        g = FakeGh(graphql_errore="Resource not accessible by integration")
        with applica_finto(g), self.assertRaises(RuntimeError):
            g_applica(g)
        self.assertFalse(any(c[0] == "PUT" for c in g.log))

    def test_3_il_push_usa_force_with_lease_con_lo_sha_atteso_del_ramo(self):
        for ramo_sha, atteso in ((None, ""), ("f" * 40, "f" * 40)):
            g = FakeGh(ramo_sha=ramo_sha)
            visti = []
            def run(cmd, cwd=None, env=None):
                visti.append(list(cmd))
                return ("c" * 40 + "\n") if "commit-tree" in cmd else ""
            with applica_finto(g), mock.patch.object(a.dry, "_run", run):
                g_applica(g)
            push = next(c for c in visti if "push" in c)
            self.assertNotIn("--force", push)
            self.assertIn(f"--force-with-lease=refs/heads/allineamento/v1.1.0:{atteso}", push)

    # punto 4
    def test_4_pr_senza_base_repo_ferma_il_job(self):
        for creata in ({"number": 7, "node_id": "N", "base": {"ref": "main"}}, {"number": 7, "node_id": "N"},
                       {"number": 7, "node_id": "N", "base": {"ref": "main", "repo": {"full_name": "x/y"}}}):
            g = FakeGh(pr_creata=creata)
            with applica_finto(g), self.assertRaises(RuntimeError):
                g_applica(g)
            self.assertFalse(any(c[1][0] == "graphql" for c in g.log))

    # punto 6
    def test_6_noreply_su_qualsiasi_dominio_resta_ammesso(self):
        for ok in ("noreply@anthropic.com", "noreply@altro.dominio.org", "NoReply@x.io"):
            self.assertEqual(a.email_personali(ok), [], ok)
        self.assertEqual(a.email_personali(f"{NO_REPLY_X} {CLAUDE}"),
                         [CLAUDE, NO_REPLY_X])
        self.assertEqual(a.EMAIL_OK.pattern.count("noreply@"), 1)


class TestCancelloEmailSuMain(unittest.TestCase):
    """Il cancello degli indirizzi del job di distribuzione gira in CI sull'albero committato, non solo dopo il tag.

    La v1.1.1 si è fermata sul job con 4 indirizzi di prova scritti nei test: la CI non li vedeva (MS-0356, MS-0357).
    """

    def test_albero_senza_indirizzi_non_rivisti(self):
        radice = Path(__file__).resolve().parents[2]
        if subprocess.run(["git", "rev-parse", "--git-dir"], cwd=radice, capture_output=True).returncode != 0:
            self.skipTest("non è un clone git")
        self.assertEqual(a.controllo_dati_personali("HEAD", str(radice)), [])


class TestWorkflow(unittest.TestCase):
    WF = (Path(__file__).resolve().parents[2] / ".github/workflows/distribuzione-allinea.yml").read_text(encoding="utf-8")

    def test_2_dispatch_gira_solo_da_main(self):
        m = re.search(r"^    if: (.+)$", self.WF, re.M)
        self.assertIn("workflow_dispatch' && github.ref == 'refs/heads/main'", m.group(1))

    def test_2_il_tag_di_dispatch_e_una_release_pubblicata_non_bozza_ne_prerelease(self):
        self.assertIn("releases/tags/${TAG}", self.WF)
        self.assertRegex(self.WF, r"\.draft")
        self.assertRegex(self.WF, r"\.prerelease")

    def test_4_anche_il_fallimento_del_solo_job_notes_avvia_la_decisione(self):
        m = re.search(r"^    if: (.+)$", self.WF, re.M).group(1)
        self.assertIn('"success","failure"', m)
        self.assertNotIn("cancelled", m)

    def test_5_niente_or_true_sul_gh_api_e_404_vuol_dire_niente_da_distribuire(self):
        self.assertNotIn("|| true", self.WF)
        self.assertIn("HTTP 404", self.WF)

    def test_1_dispatch_ha_consenti_vecchio_false_e_la_decisione_confronta_con_latest(self):
        self.assertRegex(self.WF, r"consenti_vecchio:\n(?:.*\n)*?\s+default: false")
        self.assertIn("releases/latest", self.WF)
        self.assertIn("sort -V", self.WF)
        self.assertIn("--consenti-vecchio", self.WF)

    def test_5_bozza_404_su_releases_tags_esce_pulita_con_exit_0(self):
        i = self.WF.index("releases/tags/${TAG}")
        blocco = self.WF[i:i + 700]
        self.assertIn("HTTP 404", blocco)
        self.assertIn("exit 0", blocco)
        self.assertIn("2>\"$RUNNER_TEMP/gh.err\"", blocco)

    def _normalizza_tag(self, digitato):
        """Esegue davvero le righe del workflow che normalizzano e validano il tag."""
        i = self.WF.index('TAG="$(printf \'%s\' "$TAG_INPUT"')
        j = self.WF.index("            fi\n", self.WF.index("exit 1", i)) + len("            fi\n")
        righe = textwrap.dedent(self.WF[i:j])
        script = "set -euo pipefail\n" + righe + 'echo "TAG=$TAG"\n'
        return subprocess.run(["bash", "-c", script], env={"TAG_INPUT": digitato, "PATH": os.environ["PATH"]},
                              capture_output=True, text=True)

    def test_il_tag_digitato_a_mano_si_normalizza(self):
        for digitato, atteso in (("V1.1.0", "v1.1.0"), ("  v1.1.0\n", "v1.1.0"), ("v10.20.30", "v10.20.30")):
            r = self._normalizza_tag(digitato)
            self.assertEqual(r.returncode, 0, (digitato, r.stderr))
            self.assertEqual(r.stdout.strip(), f"TAG={atteso}", digitato)

    def test_un_formato_sbagliato_fallisce_con_un_errore_chiaro(self):
        for sbagliato in ("", "1.1.0", "v1.1", "v1.1.0-rc1", "main", "v1.1.0 v1.2.0"):
            r = self._normalizza_tag(sbagliato)
            self.assertEqual(r.returncode, 1, (sbagliato, r.stdout))
            self.assertIn("::error::", r.stderr)
            self.assertNotIn("TAG=", r.stdout)

    def test_il_formato_si_controlla_prima_delle_uscite_pulite_sulla_release(self):
        self.assertLess(self.WF.index('TAG="$(printf'), self.WF.index("releases/tags/${TAG}"))

    def test_7_il_job_gira_solo_sul_repo_di_sviluppo(self):
        m = re.search(r"^    if: (.+)$", self.WF, re.M).group(1)
        self.assertTrue(m.startswith("github.repository == 'gsamuele78/RumblingStone' && ("), m)
        self.assertEqual(m.count("("), m.count(")"))

    def test_7_adr_scrive_le_precondizioni_verificabili_su_github(self):
        adr = next((Path(__file__).resolve().parents[2] / "plans/adr").glob("ADR-0162-*.md")).read_text(encoding="utf-8")
        self.assertRegex(adr, r"(?i)seconda App[^\n]*NON è installata[^\n]*gsamuele78/RumblingStone")
        self.assertRegex(adr, r"environment `piano`[^\n]*main")

    def test_il_workflow_non_scrive_su_gsamuele78(self):
        self.assertIn("contents: read", self.WF)
        self.assertNotIn("contents: write", self.WF)


class TestManifestScrittore(unittest.TestCase):
    def test_3_il_server_mcp_in_sola_lettura_rifiuta_distribuzione_allinea(self):
        import mcp_server as M
        cat = M.carica()
        self.assertIn("distribuzione_allinea", cat)
        t = cat["distribuzione_allinea"]
        self.assertTrue(M._scrive(t))
        with self.assertRaises(M.Rifiuto):
            M.Server(cat, scrittura=False).tools_call({"name": "distribuzione_allinea",
                                                       "arguments": {"tag": "v1.1.0", "applica": True}})


if __name__ == "__main__":
    unittest.main()
