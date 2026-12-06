"""stato_compito.py: la percentuale del nodo si calcola e il blocco Stato non si aggira (R-160).

Le prove di mutazione provano a eludere la regola: blocco vuoto, percentuale inventata,
nodo sbagliato, blocco mancante, turno che lavora senza dichiarare. Solo `unittest`.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "stato_compito.py"
sys.path.insert(0, str(REPO / "scripts"))
import stato_compito as sc  # noqa: E402

PIANO = """# Piano

- [~] **R-900** Nodo di prova
  - Resp: Jfs · Dip: — · Dal: 2026-12-05 · Fonte: prova
  - Criteri:
    - [x] il primo è spuntato · `true`
    - [x] il secondo è spuntato ma il comando fallisce · `false`
    - [ ] il terzo no
    - [x] il quarto senza comando
  - Chiusura: fatto.
  - Misura: `true`
- [ ] **R-901** Senza criteri
  - Resp: Jfs · Dip: — · Dal: 2026-12-05 · Fonte: prova
  - Chiusura: fatto.
  - Misura: `true`
"""

BUONO = dict(fatto="scritto il calcolo e i test", in_corso="l'hook Stop", resta="la CI e la documentazione",
             bloccato="niente")


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        (self.d / "piano.md").write_text(PIANO, encoding="utf-8")
        self.reg = self.d / "reg.jsonl"
        self.env = {**os.environ, "STATO_COMPITO_REGISTRO": str(self.reg), "CLAUDE_CODE_SESSION_ID": "sess-prova"}

    def tearDown(self):
        self.tmp.cleanup()

    def run_(self, *args, stdin=""):
        return subprocess.run([sys.executable, str(SCRIPT), "--piano", str(self.d / "piano.md"), *args],
                              capture_output=True, text=True, env=self.env, input=stdin, cwd=self.d)

    def dichiara(self, nodo="R-900", **kw):
        c = {**BUONO, **kw}
        extra = ["--percento", str(c.pop("percento"))] if "percento" in c else []
        return self.run_("dichiara", nodo, "--fatto", c["fatto"], "--in-corso", c["in_corso"], "--resta", c["resta"],
                         "--bloccato", c["bloccato"], *extra)


class Calcolo(Base):
    def test_caselle_senza_esecuzione(self):
        x = sc.calcola(PIANO, "R-900")
        self.assertEqual((x["fatti"], x["totale"], x["percento"], x["dichiarati"]), (3, 4, 75, 1))

    def test_esecuzione_vince_sulla_casella(self):
        x = sc.calcola(PIANO, "R-900", esegui=True, cwd=self.d)
        self.assertEqual((x["fatti"], x["percento"]), (2, 50))
        self.assertEqual(len(x["falliti"]), 1)

    def test_nodo_senza_criteri_non_calcolabile(self):
        x = sc.calcola(PIANO, "R-901")
        self.assertTrue(x["esiste"])
        self.assertIsNone(x["percento"])

    def test_nodo_inesistente(self):
        self.assertFalse(sc.calcola(PIANO, "R-999")["esiste"])

    def test_i_criteri_non_rompono_il_lettore_del_piano(self):
        import piano_ripresa as pr
        punti = pr.leggi(PIANO)
        self.assertEqual([p["id"] for p in punti], ["R-900", "R-901"])
        self.assertEqual(punti[0]["campi"]["Misura"], "`true`")


class Dichiara(Base):
    def test_blocco_e_registro(self):
        r = self.dichiara()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Stato: R-900 · 75% (3/4 criteri)", r.stdout)
        voce = json.loads(self.reg.read_text().splitlines()[-1])
        self.assertEqual((voce["evento"], voce["percento"], voce["sessione"]), ("stato", 75, "sess-prova"))

    def test_registro_porta_la_sessione_remota(self):
        # la lista dei thread conosce il cse_ della sessione, non l'uuid locale: senza, la sveglia non abbina
        self.env["CLAUDE_CODE_REMOTE_SESSION_ID"] = "cse_PROVA"
        self.assertEqual(self.dichiara().returncode, 0)
        voce = json.loads(self.reg.read_text().splitlines()[-1])
        self.assertEqual((voce["sessione"], voce["sessione_remota"]), ("sess-prova", "cse_PROVA"))

    def test_senza_sessione_remota_il_campo_manca(self):
        self.env.pop("CLAUDE_CODE_REMOTE_SESSION_ID", None)
        self.assertEqual(self.dichiara().returncode, 0)
        self.assertNotIn("sessione_remota", json.loads(self.reg.read_text().splitlines()[-1]))

    # mutazioni: ogni prova è un modo di aggirare la regola
    def test_campi_vuoti_rifiutati(self):
        for k in ("fatto", "in_corso", "resta"):
            self.assertEqual(self.dichiara(**{k: "…"}).returncode, 1, k)

    def test_percentuale_inventata_rifiutata(self):
        r = self.dichiara(percento=90)
        self.assertEqual(r.returncode, 1)
        self.assertIn("non si scrive a mano", r.stderr)
        self.assertEqual(json.loads(self.reg.read_text().splitlines()[-1])["evento"], "scarto")

    def test_percentuale_giusta_accettata(self):
        self.assertEqual(self.dichiara(percento=75).returncode, 0)

    def test_resta_niente_sotto_cento_rifiutato(self):
        self.assertEqual(self.dichiara(resta="niente").returncode, 1)

    def test_nodo_inesistente_rifiutato(self):
        self.assertEqual(self.dichiara(nodo="R-999").returncode, 1)

    def test_bloccato_vuoto_rifiutato(self):
        self.assertEqual(self.dichiara(bloccato=" ").returncode, 1)


class Verifica(Base):
    def corpo(self, stato, nodo="R-900"):
        return f"Riassunto.\n\nNodo: {nodo}\nChiude: no\n\n{stato}\n"

    def blocco(self, testa="Stato: R-900 · 75% (3/4 criteri)", **kw):
        c = {**BUONO, **kw}
        return (f"{testa}\n- Fatto: {c['fatto']}\n- In lavorazione: {c['in_corso']}\n- Resta: {c['resta']}\n"
                f"- Bloccato su: {c['bloccato']}")

    def test_valido(self):
        self.assertEqual(sc.verifica_testo(self.corpo(self.blocco()), PIANO), [])

    def test_blocco_mancante(self):
        self.assertTrue(sc.verifica_testo("Nodo: R-900\n", PIANO))

    def test_blocco_vuoto(self):
        e = sc.verifica_testo(self.corpo(self.blocco(fatto="", in_corso="tbd")), PIANO)
        self.assertGreaterEqual(len(e), 2)

    def test_percentuale_inventata(self):
        e = sc.verifica_testo(self.corpo(self.blocco("Stato: R-900 · 100% (4/4 criteri)")), PIANO)
        self.assertTrue(any("calcolata 75%" in x for x in e))

    def test_percentuale_calcolata_eseguendo(self):
        e = sc.verifica_testo(self.corpo(self.blocco()), PIANO, esegui=True, cwd=self.d)
        self.assertTrue(any("calcolata 50%" in x for x in e))

    def test_nodo_sbagliato(self):
        e = sc.verifica_testo(self.corpo(self.blocco(), nodo="R-901"), PIANO)
        self.assertTrue(any("dichiara «Nodo: R-901»" in x for x in e))

    def test_nodo_senza_criteri_esige_criteri(self):
        b = self.blocco("Stato: R-901 · non calcolabile")
        self.assertTrue(sc.verifica_testo(self.corpo(b, "R-901"), PIANO))
        self.assertEqual(sc.verifica_testo(self.corpo(b, "R-901"), PIANO, esigi_criteri=False), [])

    def test_cli(self):
        (self.d / "c.md").write_text(self.corpo(self.blocco()), encoding="utf-8")
        self.assertEqual(self.run_("verifica", str(self.d / "c.md")).returncode, 0)
        (self.d / "c.md").write_text("Nodo: R-900\n", encoding="utf-8")
        self.assertEqual(self.run_("verifica", str(self.d / "c.md")).returncode, 1)


def trascrizione(d: Path, usi: list, nome="t.jsonl", testo_finale="") -> Path:
    righe = [{"type": "user", "message": {"content": "fai il lavoro"}}]
    for i, (nome_s, inp, ok) in enumerate(usi):
        righe.append({"type": "assistant", "message": {"content": [{"type": "tool_use", "id": f"u{i}", "name": nome_s,
                                                                     "input": inp}]}})
        righe.append({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": f"u{i}",
                                                               "is_error": not ok}]}})
    if testo_finale:
        righe.append({"type": "assistant", "message": {"content": [{"type": "text", "text": testo_finale}]}})
    p = d / nome
    p.write_text("\n".join(json.dumps(r) for r in righe), encoding="utf-8")
    return p


class HookStop(Base):
    def hook(self, t):
        return self.run_("hook-stop", stdin=json.dumps({"transcript_path": str(t), "session_id": "sess-prova"}))

    def test_turno_che_legge_passa(self):
        t = trascrizione(self.d, [("Read", {"file_path": "x"}, True), ("Bash", {"command": "git status"}, True)])
        self.assertEqual(self.hook(t).returncode, 0)

    def test_turno_che_lavora_senza_stato_blocca(self):
        t = trascrizione(self.d, [("Bash", {"command": "git commit -m x"}, True)])
        r = self.hook(t)
        self.assertEqual(r.returncode, 2)
        self.assertIn("dichiara", r.stderr)

    def test_messaggio_al_coordinatore_conta_come_lavoro(self):
        t = trascrizione(self.d, [("mcp__hearthbot__message_coordinator", {"text": "x"}, True)])
        self.assertEqual(self.hook(t).returncode, 2)

    def test_dichiara_riuscito_passa(self):
        t = trascrizione(self.d, [("Edit", {}, True),
                                  ("Bash", {"command": "python3 scripts/stato_compito.py dichiara R-900 --fatto a"}, True)])
        self.assertEqual(self.hook(t).returncode, 0)

    def test_dichiara_fallito_non_basta(self):
        t = trascrizione(self.d, [("Edit", {}, True),
                                  ("Bash", {"command": "python3 scripts/stato_compito.py dichiara R-900 --fatto a"}, False)])
        self.assertEqual(self.hook(t).returncode, 2)

    def test_dichiara_di_un_turno_vecchio_non_vale(self):
        t = trascrizione(self.d, [("Bash", {"command": "python3 scripts/stato_compito.py dichiara R-900"}, True)])
        righe = t.read_text().splitlines() + [json.dumps({"type": "user", "message": {"content": "altro"}}),
                                              json.dumps({"type": "assistant", "message": {"content": [
                                                  {"type": "tool_use", "id": "z", "name": "Write", "input": {}}]}})]
        t.write_text("\n".join(righe))
        self.assertEqual(self.hook(t).returncode, 2)

    def test_tetto_poi_eluso_registrato(self):
        t = trascrizione(self.d, [("Write", {}, True)])
        codici = [self.hook(t).returncode for _ in range(4)]
        self.assertEqual(codici, [2, 2, 2, 0])
        self.assertEqual(json.loads(self.reg.read_text().splitlines()[-1])["evento"], "eluso")
        per = sc.riassunto_registro(sc.leggi_registro(self.reg), sc.dt.datetime.now(sc.dt.timezone.utc), 2)
        self.assertEqual(per["sess-prova"]["elusi"], 1)
        self.assertFalse(per["sess-prova"]["recente"])

    def test_trascrizione_illeggibile_passa(self):
        self.assertEqual(self.hook(self.d / "manca.jsonl").returncode, 0)


def git(d: Path, *args) -> str:
    return subprocess.run(["git", *args], cwd=d, capture_output=True, text=True, check=True).stdout


def repo_di_prova(d: Path) -> Path:
    """Un repo che si fa riconoscere come questo progetto (ha scripts/stato_compito.py), con origin/main."""
    r = d / "repo"
    (r / "scripts").mkdir(parents=True)
    (r / "scripts" / "stato_compito.py").write_text("# segnaposto\n", encoding="utf-8")
    git(r, "init", "-q", "-b", "main")
    git(r, "-c", "user.name=p", "-c", "user.email=p@p", "add", ".")
    git(r, "-c", "user.name=p", "-c", "user.email=p@p", "commit", "-qm", "inizio")
    git(r, "update-ref", "refs/remotes/origin/main", "HEAD")
    return r


def commit(r: Path, msg: str) -> None:
    git(r, "-c", "user.name=p", "-c", "user.email=p@p", "add", "-A")
    git(r, "-c", "user.name=p", "-c", "user.email=p@p", "commit", "-qm", msg)


class Elusi(Base):
    """La valvola resta, ma l'eluso diventa un file nel ramo che la CI boccia finché non è sanato."""

    def setUp(self):
        super().setUp()
        self.r = repo_di_prova(self.d)

    def eluso(self, cwd):
        t = trascrizione(self.d, [("Write", {}, True)])
        ev = json.dumps({"transcript_path": str(t), "session_id": "sess-prova", "cwd": str(cwd)})
        return [self.run_("hook-stop", stdin=ev).returncode for _ in range(4)]

    def push(self, comando, sessione="sess-prova", cwd=None):
        ev = {"tool_name": "Bash", "tool_input": {"command": comando}, "session_id": sessione,
              "cwd": str(cwd or self.d)}
        return self.run_("hook-push", stdin=json.dumps(ev))

    def test_eluso_scrive_il_file_nel_repo_con_id_e_nodo(self):
        self.assertEqual(self.dichiara().returncode, 0)
        self.assertEqual(self.eluso(self.r), [2, 2, 2, 0])
        voce = json.loads(self.reg.read_text().splitlines()[-1])
        self.assertRegex(voce["id"], sc.RE_ID)
        self.assertEqual(voce["nodo"], "R-900")
        f = self.r / sc.ELUSI / f"{voce['id']}.json"
        self.assertEqual(json.loads(f.read_text())["nodo"], "R-900")

    def test_push_scrive_il_file_mancante_e_si_ferma_finche_non_e_committato(self):
        self.assertEqual(self.eluso(self.d), [2, 2, 2, 0])  # cwd fuori dal repo: nessun file
        self.assertFalse((self.r / sc.ELUSI).exists())
        r = self.push(f"cd {self.r} && git push -u origin ramo")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("committa", r.stderr)
        self.assertEqual(len(list((self.r / sc.ELUSI).glob("*.json"))), 1)
        commit(self.r, "R-160: eluso")
        self.assertEqual(self.push(f"git -C {self.r} push").returncode, 0)

    def test_file_cancellato_non_si_riscrive_ma_resta_nella_storia(self):
        self.eluso(self.r)
        commit(self.r, "eluso")
        for f in (self.r / sc.ELUSI).glob("*.json"):
            f.unlink()
        commit(self.r, "via il file")
        self.assertEqual(self.push(f"cd {self.r} && git push").returncode, 0)
        aperti, _ = sc.elusi_aperti(self.r, "origin/main")
        self.assertEqual(len(aperti), 1)

    def test_eluso_di_un_altra_sessione_non_ferma(self):
        self.eluso(self.d)
        self.assertEqual(self.push(f"cd {self.r} && git push", sessione="altra").returncode, 0)

    def test_comando_senza_push_passa(self):
        self.eluso(self.d)
        self.assertEqual(self.push(f"cd {self.r} && git status").returncode, 0)

    def test_repo_del_comando(self):
        self.assertEqual(sc.repo_del_comando("git -C /a/b push", "/x"), Path("/a/b"))
        self.assertEqual(sc.repo_del_comando("cd /a && make && cd /c && git push", "/x"), Path("/c"))
        self.assertEqual(sc.repo_del_comando("cd b && git push", "/x"), Path("/x/b"))
        self.assertEqual(sc.repo_del_comando("git push", "/x"), Path("/x"))

    def test_sanatoria(self):
        self.eluso(self.r)
        commit(self.r, "eluso")
        i = json.loads(self.reg.read_text().splitlines()[-1])["id"]
        self.assertEqual(sc.elusi_aperti(self.r, "origin/main")[0], [i])
        self.assertTrue(sc.sana(self.r, i, "boh"))
        self.assertTrue(sc.sana(self.r, "20261205T000000-nonce", "un motivo abbastanza lungo da valere"))
        self.assertEqual(sc.sana(self.r, i, "il thread era fermo su una card di Jfs senza uscita"), [])
        commit(self.r, "sanato")
        aperti, sanati = sc.elusi_aperti(self.r, "origin/main")
        self.assertEqual(aperti, [])
        self.assertEqual(sanati[0]["id"], i)

    def test_cli_elusi_su_un_intervallo_vuoto(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "elusi", "--base", "HEAD"], capture_output=True, text=True,
                           cwd=REPO)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class Sourcery(Base):
    """I rilievi di Sourcery sulla #652, verificati sul codice: ognuno una prova che prima falliva."""

    def eluso_committato(self):
        r = repo_di_prova(self.d)
        i = "20261205T000000-sess-0a1b2c"
        f = r / sc.ELUSI / f"{i}.json"
        f.parent.mkdir(parents=True)
        f.write_text("{}", encoding="utf-8")
        commit(r, "eluso")
        return r, i

    # A. la sanatoria deve dire il suo id e un motivo vero
    def test_sanatoria_incompleta_non_chiude(self):
        r, i = self.eluso_committato()
        s = r / sc.ELUSI / f"{i}.sanato.json"
        for contenuto in ("{}", json.dumps({"id": "altro", "motivo": "un motivo abbastanza lungo da valere"}),
                          json.dumps({"id": i, "motivo": "boh"}), json.dumps({"id": i, "motivo": 12345678901234567890}),
                          "[]"):
            s.write_text(contenuto, encoding="utf-8")
            self.assertEqual(sc.elusi_aperti(r, "origin/main")[0], [i], contenuto)
        s.write_text(json.dumps({"id": i, "motivo": "il thread era fermo su una card di Jfs"}), encoding="utf-8")
        self.assertEqual(sc.elusi_aperti(r, "origin/main")[0], [])

    # B. sana non scrive seguendo un symlink
    def test_sana_rifiuta_symlink(self):
        r, i = self.eluso_committato()
        bersaglio = self.d / "bersaglio.txt"
        bersaglio.write_text("intatto", encoding="utf-8")
        (r / sc.ELUSI / f"{i}.sanato.json").symlink_to(bersaglio)
        e = sc.sana(r, i, "il thread era fermo su una card di Jfs")
        self.assertTrue(e)
        self.assertEqual(bersaglio.read_text(), "intatto")

    def test_sana_rifiuta_cartella_symlink_fuori_dal_repo(self):
        r, i = self.eluso_committato()
        fuori = self.d / "fuori"
        fuori.mkdir()
        (fuori / f"{i}.json").write_text("{}", encoding="utf-8")
        import shutil
        shutil.rmtree(r / sc.ELUSI)
        (r / sc.ELUSI).symlink_to(fuori)
        self.assertTrue(sc.sana(r, i, "il thread era fermo su una card di Jfs"))
        self.assertFalse((fuori / f"{i}.sanato.json").exists())

    def test_sanatoria_symlink_non_chiude(self):
        r, i = self.eluso_committato()
        vera = self.d / "vera.json"
        vera.write_text(json.dumps({"id": i, "motivo": "il thread era fermo su una card di Jfs"}), encoding="utf-8")
        (r / sc.ELUSI / f"{i}.sanato.json").symlink_to(vera)
        self.assertEqual(sc.elusi_aperti(r, "origin/main")[0], [i])

    # C. l'eluso si cerca nel ramo che si pusha, non in tutti i rami
    def test_push_riscrive_l_eluso_che_sta_solo_in_un_altro_ramo(self):
        r = repo_di_prova(self.d)
        git(r, "checkout", "-qb", "altro")
        self.eluso(r)
        commit(r, "eluso su altro")
        git(r, "checkout", "-q", "main")
        for f in (r / sc.ELUSI).glob("*.json"):
            f.unlink()
        self.assertFalse((r / sc.ELUSI).exists() and list((r / sc.ELUSI).glob("*.json")))
        p = self.push(f"cd {r} && git push")
        self.assertEqual(p.returncode, 2, p.stderr)
        self.assertEqual(len(list((r / sc.ELUSI).glob("*.json"))), 1)

    def eluso(self, cwd):
        t = trascrizione(self.d, [("Write", {}, True)])
        ev = json.dumps({"transcript_path": str(t), "session_id": "sess-prova", "cwd": str(cwd)})
        return [self.run_("hook-stop", stdin=ev).returncode for _ in range(4)]

    def push(self, comando):
        ev = {"tool_name": "Bash", "tool_input": {"command": comando}, "session_id": "sess-prova", "cwd": str(self.d)}
        return self.run_("hook-push", stdin=json.dumps(ev))

    # D. git push dopo un a capo
    def test_push_dopo_un_a_capo(self):
        self.assertTrue(sc.RE_PUSH.search("cd repo\ngit push origin x"))
        self.assertEqual(sc.repo_del_comando("cd /a\ngit push", "/x"), Path("/a"))
        self.assertTrue(sc.MUTANTI_BASH.search("make\ngit commit -m x"))

    # E. registro non scrivibile: il hook Stop deve poter uscire
    def test_registro_non_scrivibile_non_blocca_per_sempre(self):
        self.env["STATO_COMPITO_REGISTRO"] = "/dev/null/non/si/scrive.jsonl"
        r = repo_di_prova(self.d)
        t = trascrizione(self.d, [("Write", {}, True)])
        ev = json.dumps({"transcript_path": str(t), "session_id": "sess-prova", "cwd": str(r)})
        codici = [self.run_("hook-stop", stdin=ev).returncode for _ in range(4)]
        self.assertEqual(codici[-1], 0, codici)
        self.assertNotIn(2, codici[1:], codici)

    # F. «Bloccato su» non accetta segnaposto
    def test_bloccato_segnaposto_rifiutato(self):
        for b in ("tbd", "...", "ecc", "boh", "-", "x"):
            self.assertEqual(self.dichiara(bloccato=b).returncode, 1, b)
        for b in ("niente", "Niente.", "in attesa della card di Jfs sul piano"):
            self.assertEqual(self.dichiara(bloccato=b).returncode, 0, b)

    # G. nodi: R-nnn esistente, «nuovo», «nessuno»
    def test_nodo_inventato_rifiutato(self):
        for n in ("foo", "R-abc", "tutto"):
            self.assertEqual(self.dichiara(nodo=n).returncode, 1, n)
        for n in ("nuovo", "nessuno"):
            self.assertEqual(self.dichiara(nodo=n, resta="la verifica del padre").returncode, 0, n)

    # H. fatti/totale devono tornare
    def test_conteggio_dei_criteri_falso_rifiutato(self):
        b = "Stato: R-900 · 75% (1/2 criteri)\n- Fatto: {fatto}\n- In lavorazione: {in_corso}\n- Resta: {resta}\n- Bloccato su: niente"
        e = sc.verifica_testo("Nodo: R-900\n\n" + b.format(**BUONO), PIANO)
        self.assertTrue(any("3/4" in x for x in e), e)
        senza = b.replace(" (1/2 criteri)", "").format(**BUONO)
        self.assertTrue(sc.verifica_testo("Nodo: R-900\n\n" + senza, PIANO))

    # I. id unici nello stesso secondo
    def test_nuovo_id_non_collide(self):
        ora = sc.dt.datetime(2026, 12, 5, 10, 0, 0, tzinfo=sc.dt.timezone.utc)
        a, b = sc.nuovo_id("sess-prova", ora), sc.nuovo_id("sess-prova", ora)
        self.assertNotEqual(a, b)
        self.assertRegex(a, sc.RE_ID)
        self.assertRegex("20261205T000000-nonce", sc.RE_ID)

    # J. strumenti e comandi che scrivono
    def test_mutanti(self):
        self.assertTrue(sc.MUTANTI_STRUMENTI.search("MultiEdit"))
        self.assertTrue(sc.MUTANTI_STRUMENTI.search("NotebookEdit"))
        for c in ("git -C /r commit -m x", "git -c user.name=a commit -m x", "cd x && git -C y push", "git merge x"):
            self.assertTrue(sc.MUTANTI_BASH.search(c), c)
        self.assertFalse(sc.MUTANTI_BASH.search("git status"))
        self.assertTrue(sc.RE_PUSH.search("git -C /r push"))

    # K. il manifest espone i posizionali e i comandi
    def test_manifest_mcp(self):
        m = json.loads((REPO / "scripts" / "tools.manifest.json").read_text(encoding="utf-8"))
        t = next(x for x in (m if isinstance(m, list) else m["tools"]) if x["id"] == "stato_compito")
        nomi = {a["name"]: a for a in t["args"]}
        sotto = next(a for a in t["args"] if a["type"] == "subcommand")
        self.assertTrue({"sana", "elusi", "calcola", "dichiara", "verifica"} <= set(sotto["choices"]))
        for n in ("nodo", "file", "id"):
            self.assertIn(n, nomi)
        self.assertIn("sana", t["side_effects"]["mcp_vietati"])


class HookSubagente(Base):
    def hook(self, t):
        return subprocess.run([sys.executable, str(SCRIPT), "hook-subagent"], capture_output=True, text=True,
                              env=self.env, input=json.dumps({"agent_transcript_path": str(t)}))

    def test_subagente_che_legge_passa(self):
        t = trascrizione(self.d, [("Grep", {}, True)], testo_finale="trovato")
        self.assertEqual(self.hook(t).returncode, 0)

    def test_subagente_che_scrive_senza_stato_blocca(self):
        t = trascrizione(self.d, [("Edit", {}, True)], testo_finale="fatto tutto")
        self.assertEqual(self.hook(t).returncode, 2)

    def test_subagente_con_stato_fuori_piano_passa(self):
        s = ("Stato: nessuno (lavoro di prova) · non calcolabile\n- Fatto: ho corretto il file\n"
             "- In lavorazione: niente\n- Resta: la verifica del padre\n- Bloccato su: niente")
        t = trascrizione(self.d, [("Edit", {}, True)], testo_finale=s)
        r = self.hook(t)
        self.assertEqual(r.returncode, 0, r.stderr)


class PianoVero(unittest.TestCase):
    def test_r160_ha_i_criteri(self):
        x = sc.calcola((REPO / sc.PIANO).read_text(encoding="utf-8"), "R-160")
        self.assertTrue(x["esiste"])
        self.assertGreater(x["totale"], 0)


if __name__ == "__main__":
    unittest.main()
