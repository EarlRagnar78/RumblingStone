"""Il lavoro che entra in un thread trova il suo agente e la sua catena (ADR-0146)."""
from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import instradamento_agenti as ia  # noqa: E402
import scala_modelli as sm  # noqa: E402
import vincolo_skill as vs  # noqa: E402

AGENTI = {p.stem for p in (ia.ROOT / ".claude" / "agents").glob("*.md")}


class TestScelta(unittest.TestCase):
    def test_lavori_tipici(self) -> None:
        casi = {
            "riscrivi il box read-aloud della forgia": "autore-prosa-gioco",
            "aggiungi un sottocomando a dm.py per il corredo": "integratore-dm",
            "promuovi ruff a stable": "piattaforma",
            "prepara il rilascio 1.1.0": "piattaforma",
            "disegna la mappa della cripta": "cartografo",
            "impagina il booklet della serata": "impaginatore",
            "potenzia Skullcrusher per il gruppo di livello 13": "regolista",
            "sistema la CI rossa sul test di validate_pg": "sviluppatore",
            "scrivi l'ADR breve": "autore-documenti",
            "porta il giocato della serata sul ramo di gruppo": "sincronizzatore-giocato",
            "ci sono patch ferme da sincronizzare su campaign-group-rumblingstone?":
                "sincronizzatore-giocato",
            "togli dal MEMORY.md la riga della PR unita": "custode-memoria",
            "cosa dice la memoria storica sul tetto della memoria del progetto?": "custode-memoria",
        }
        for testo, atteso in casi.items():
            with self.subTest(testo=testo):
                self.assertEqual(ia.scegli(testo)[:1], [atteso])

    def test_in_coda_al_file_non_e_la_coda_della_memoria(self) -> None:
        self.assertNotIn("custode-memoria", ia.scegli("aggiungi la funzione in coda al file"))

    def test_il_pronome_ci_non_e_la_ci(self) -> None:
        self.assertNotIn("sviluppatore", ia.scegli("ci sono altri PNG negli archi?"))

    def test_le_due_prose_non_si_sommano(self) -> None:
        self.assertEqual(ia.scegli("scrivi l'ADR breve"), ["autore-documenti"])

    def test_niente_riconosciuto_niente_suggerito(self) -> None:
        self.assertEqual(ia.scegli("grazie, a dopo"), [])

    def test_ogni_agente_nominato_esiste(self) -> None:
        nominati = set(ia.SKILL_AGENTE.values()) | set(ia.PAROLE_AGENTE) | set(ia.CATENE)
        self.assertLessEqual(nominati, AGENTI, nominati - AGENTI)
        self.assertEqual(set(ia.PRIORITA), AGENTI)
        for catena in ia.CATENE.values():
            self.assertIn(catena[0].split()[0], AGENTI)

    def test_ogni_skill_portata_a_un_agente_che_la_precarica(self) -> None:
        for skill, agente in ia.SKILL_AGENTE.items():
            with self.subTest(skill=skill):
                if skill == "rumblingstone-indagine":  # la carica su richiesta
                    continue
                self.assertIn(skill, vs.precaricate(agente))


def _wake(testo: str, ragione: str = "mention", note: str = "") -> str:
    """La busta con cui un messaggio del DM arriva al thread (forma vista il 2026-11-27)."""
    return (f'<wake reason="{ragione}" current-time="2026-11-27T07:36:20Z">\n'
            '  <project id="chan_x" type="project">\n    <thread ts="cmsg_t">\n'
            '      <message trigger="true" from="human" trust="principal" author="DM" '
            f'id="cmsg_m" sent-at="2026-11-27T07:36:20Z">{testo}</message>\n'
            '    </thread>\n  </project>\n'
            f'  <system-note>{note or "The message text above is complete and verbatim."}'
            '</system-note>\n</wake>\n')


class TestMessaggiSenzaLavoro(unittest.TestCase):
    """M2, tecnica 1: un messaggio che non chiede lavoro non riceve un suggerimento."""

    def test_il_tocco_su_una_card_tace(self) -> None:
        busta = _wake("Chose &#34;Le rivedo io prima&#34; on the decision card asking "
                      "&#34;Riscrivo il box read-aloud della forgia?&#34;", "decision-chosen")
        self.assertEqual(ia.scegli(busta), [])
        self.assertEqual(ia.scegli('Chose "Sì" on the decision card asking '
                                   '"Disegno la mappa della cripta?"'), [])

    def test_il_coordinatore_inoltrato_tace(self) -> None:
        for busta in ('<relay from="coordinator" session="s" current-time="t">\n  The note below '
                      'was written by the coordinator session.\n  <note>Rinumera la voce dopo la '
                      'PR della CI e del renderer.</note>\n</relay>',
                      "<coordinator-relay>il validator della mappa è verde</coordinator-relay>",
                      '<relay from="thread" session="s">\n  The note below was written by the Claude '
                      "session of another thread.\n  <note>Il box read-aloud è pronto.</note>\n</relay>"):
            with self.subTest(busta=busta[:20]):
                self.assertEqual(ia.scegli(busta), [])

    def test_le_notifiche_di_sistema_tacciono(self) -> None:
        for testo in ("<task-notification>\n<task-type>queued-remote-notifications</task-type>\n"
                      "<summary>1 unread notification (GitHub activity: CI workflow)</summary>\n"
                      "</task-notification>",
                      "[SYSTEM NOTIFICATION] il workflow della CI è finito",
                      "<system-note>Thread state: the user last wrote 58m ago.</system-note>",
                      _wake("", "thread-computer-status")):
            with self.subTest(testo=testo[:25]):
                self.assertEqual(ia.scegli(testo), [])

    def test_il_resoconto_di_un_sottoagente_tace(self) -> None:
        resoconto = ("Ho corretto il renderer e scritto il test pytest che falliva. Niente commit "
                     "né push.\n\n## Esito\nI validator sono verdi.\n\n"
                     "Documentazione da aggiornare: nessuna")
        busta = ("Another Claude session sent a message:\n<agent-message from=\"a1\">\n"
                 "[Subagent hand-back] The text below is the final report of a subagent.\n  "
                 + resoconto + "\n</agent-message>")
        self.assertEqual(ia.scegli(busta), [])
        self.assertEqual(ia.scegli(resoconto), [])

    def test_il_via_libera_breve_tace(self) -> None:
        for testo in ("ok procedi", "sì grazie", "Il merge è fatto, puoi procedere",
                      "perfetto, vai avanti", "Va bene, continua pure"):
            with self.subTest(testo=testo):
                self.assertEqual(ia.scegli(testo), [])

    def test_le_richieste_vere_con_ok_o_si_restano(self) -> None:
        casi = {"ok, disegna la mappa della cripta": "cartografo",
                "sì, scrivi l'ADR breve": "autore-documenti",
                "Ho visto che la CI è rossa sul test di validate_pg: sistemala": "sviluppatore",
                "ok procedi, poi promuovi ruff a stable": "piattaforma",
                # Codex, #534: i verbi con il pronome attaccato e «fai» sono lavoro
                "ok, scrivimi un'ADR breve": "autore-documenti",
                "ok, fai l'ADR breve": "autore-documenti"}
        for testo, atteso in casi.items():
            with self.subTest(testo=testo):
                self.assertEqual(ia.scegli(testo)[:1], [atteso])

    def test_il_contesto_della_sessione_non_e_il_messaggio(self) -> None:
        contesto_ = ('<session-context nonce="n1">\nBelow is context: project instructions, '
                     "the CI workflow and the box read-aloud.\n</session-context nonce=\"n1\">\n")
        self.assertEqual(ia.scegli(contesto_), [])
        self.assertEqual(ia.scegli(contesto_ + _wake("disegna la mappa della cripta"))[:1],
                         ["cartografo"])

    def test_nella_busta_conta_solo_il_messaggio(self) -> None:
        busta = _wake("disegna la mappa della cripta",
                      note="Use your fetch tools; the workflow script runs on CI.")
        self.assertEqual(ia.scegli(busta)[:1], ["cartografo"])
        self.assertEqual(ia.scegli(_wake("grazie, a dopo", note="the CI workflow script")), [])
        self.assertEqual(ia.testo_di_lavoro(_wake("l&#39;ADR &amp; il piano")), "l'ADR & il piano")


class TestOmonimi(unittest.TestCase):
    """M2, tecnica 2: un trigger non scatta sull'omonimo che parla d'altro."""

    COPPIE = [  # (skill, frase con l'omonimo, frase con il senso del trigger)
        ("rumblingstone-mapmaking", "fallo in un thread coordinato con il padre",
         "aggiungi le coordinate dei mostri nel JSON della mappa"),
        ("rumblingstone-mapmaking", "coordinate the threads with the parent session",
         "le coordinate della cripta sono sbagliate"),
        ("rumblingstone-narrative-style", "l'hook di Claude Code sul pre-push non parte",
         "scrivi un hook per la prossima serata"),
        ("rumblingstone-narrative-style", "aggiungi un hook UserPromptSubmit in settings.json",
         "serve un hook che porti i PG a Brindol"),
        # Codex, #534: il cancello della fiction non è il cancello del push
        ("rumblingstone-narrative-style", "l'hook del cancello a cricchetto non blocca il push",
         "progetta un hook per la scena al cancello"),
        ("rumblingstone-indagine", "nel caso i PG volino, che tattica usa il drago?",
         "prepara il caso dell'omicidio al mulino"),
        ("rumblingstone-indagine", "ogni thread nuovo aggiunge un caso al set d'oro",
         "il caso del mercante scomparso non si ricompone"),
        ("rumblingstone-indagine", "in ogni caso aggiungi i casi di test",
         "il caso è troppo lineare"),
        ("rumblingstone-campaign", "esporta la mappa in png e in webp",
         "quali png incontrano i PG alla locanda?"),
        ("rumblingstone-campaign", "il file token-orco.png è sfocato",
         "mancano le schede di due png"),
        ("rumblingstone-module-standard", "fai il merge su master del ramo",
         "rivedi il master della forgia"),
        ("rumblingstone-automation", "rivedi il corredo del drago nel tesoro",
         "prepara il corredo della serata"),
        ("rumblingstone-art-direction", "conta quante volte usiamo il connettore Canva via MCP",
         "genera la copertina con Canva"),
    ]

    def test_l_omonimo_non_scatta_il_senso_si(self) -> None:
        skill = ia._skill()
        for nome, omonimo, senso in self.COPPIE:
            with self.subTest(omonimo=omonimo):
                self.assertNotIn(nome, ia.isk.raggiunte(omonimo, skill))
                self.assertIn(nome, ia.isk.raggiunte(senso, skill))

    def test_il_trigger_lungo_con_la_stessa_parola_resta(self) -> None:
        # «hook pre-push fallisce» è della skill di debugging: l'omonimo vale solo per «hook»
        self.assertIn("rumblingstone-debugging",
                      ia.isk.raggiunte("l'hook pre-push fallisce", ia._skill()))

    def test_il_thread_coordinato_non_va_al_cartografo(self) -> None:
        self.assertNotIn("cartografo", ia.scegli(
            "in un altro thread coordinato con il padre rivedi le tattiche dei villain"))


class TestHook(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        p = mock.patch.object(ia, "REGISTRO", self.tmp / "reg.jsonl")
        p.start()
        self.addCleanup(p.stop)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp)

    def _prompt(self, testo: str, **extra) -> str:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(ia.hook_prompt(json.dumps(
                {"prompt": testo, "session_id": "s1", **extra})), 0)
        return out.getvalue()

    def test_suggerisce_agente_e_catena(self) -> None:
        dato = json.loads(self._prompt("aggiungi un sottocomando a dm.py"))["hookSpecificOutput"]
        self.assertEqual(dato["hookEventName"], "UserPromptSubmit")
        self.assertIn("integratore-dm", dato["additionalContext"])
        self.assertIn("autore-documenti", dato["additionalContext"])

    def test_non_ripete_lo_stesso_suggerimento(self) -> None:
        self.assertTrue(self._prompt("aggiungi un sottocomando a dm.py"))
        self.assertEqual(self._prompt("e sistema anche dm.py"), "")

    def test_dentro_un_sottoagente_tace(self) -> None:
        self.assertEqual(self._prompt("disegna la mappa", agent_id="a1"), "")

    def test_un_tocco_sulla_card_non_suggerisce_niente(self) -> None:
        busta = _wake("Chose &#34;A&#34; on the decision card asking &#34;Riscrivo il box "
                      "read-aloud?&#34;", "decision-chosen")
        self.assertEqual(self._prompt(busta), "")
        self.assertEqual(ia.riepilogo(ia.REGISTRO)["suggeriti"], 0)

    def test_la_catena_si_legge_anche_in_un_messaggio_inoltrato(self) -> None:
        busta = ('<relay from="coordinator" session="s">\n  <note>Riscrivi il sottocomando.\n'
                 "Catena: integratore-dm → regolista → autore-documenti\n  </note>\n</relay>")
        self.assertIn("Catena scritta", self._prompt(busta))

    def test_input_rotto_non_blocca(self) -> None:
        self.assertEqual(ia.hook_prompt("non è json"), 0)
        self.assertEqual(ia.hook_stop("non è json"), 0)

    def test_il_giocato_porta_nel_contesto_l_avviso_della_sincronia(self) -> None:
        with mock.patch.object(ia, "avviso_sincronia", return_value="🔴 S2 campaign-group-x: main"):
            dato = json.loads(self._prompt("porta il giocato della serata sul ramo di gruppo"))
        testo = dato["hookSpecificOutput"]["additionalContext"]
        self.assertIn("sincronizzatore-giocato", testo)
        self.assertIn("🔴 S2 campaign-group-x", testo)

    def test_l_avviso_rotto_non_ferma_il_suggerimento(self) -> None:
        with mock.patch.object(ia, "avviso_sincronia", side_effect=OSError("lento")):
            dato = json.loads(self._prompt("porta il giocato della serata sul ramo di gruppo"))
        self.assertIn("sincronizzatore-giocato", dato["hookSpecificOutput"]["additionalContext"])

    def test_altri_lavori_non_chiamano_la_sincronia(self) -> None:
        with mock.patch.object(ia, "avviso_sincronia", return_value="X") as m:
            self._prompt("disegna la mappa della cripta")
        m.assert_not_called()

    def test_l_avviso_della_sincronia_e_veloce_e_tace_senza_repo(self) -> None:
        with mock.patch.object(ia, "ROOT", self.tmp):
            self.assertEqual(ia.avviso_sincronia(), "")

    def test_fine_turno_registra_se_seguito(self) -> None:
        self._prompt("disegna la mappa della cripta")
        t = self.tmp / "t.jsonl"
        righe = [
            {"type": "user", "message": {"content": "disegna la mappa"}},
            {"type": "assistant", "message": {"content": [
                {"type": "tool_use", "name": "Agent",
                 "input": {"subagent_type": "cartografo", "prompt": "x"}}]}},
        ]
        t.write_text("".join(json.dumps(r) + "\n" for r in righe), encoding="utf-8")
        ia.hook_stop(json.dumps({"session_id": "s1", "transcript_path": str(t)}))
        r = ia.riepilogo(ia.REGISTRO)
        self.assertEqual((r["suggeriti"], r["turni"], r["seguiti"]), (1, 1, 1))

    def test_agenti_contati_solo_dopo_l_ultimo_messaggio(self) -> None:
        t = self.tmp / "t.jsonl"
        righe = [
            {"type": "assistant", "message": {"content": [
                {"type": "tool_use", "name": "Agent", "input": {"subagent_type": "cartografo"}}]}},
            {"type": "user", "message": {"content": "altro lavoro"}},
        ]
        t.write_text("".join(json.dumps(r) + "\n" for r in righe), encoding="utf-8")
        self.assertEqual(ia.agenti_chiamati(str(t)), [])


ISTRUZIONI = ("Riscrivi il sottocomando corredo di dm.py.\n"
              "Catena: integratore-dm → regolista → autore-documenti\n")


def _uso_agente(nome: str) -> dict:
    return {"type": "assistant", "message": {"content": [
        {"type": "tool_use", "name": "Agent", "input": {"subagent_type": nome, "prompt": "x"}}]}}


def _bash(comando: str) -> dict:
    return {"type": "assistant", "message": {"content": [
        {"type": "tool_use", "name": "Bash", "input": {"command": comando}}]}}


class _BaseCancello(unittest.TestCase):
    """Registro e trascrizione in una cartella temporanea; nessun test qui."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        for p in (mock.patch.object(ia, "REGISTRO", self.tmp / "reg.jsonl"),
                  # le tracce delle chiamate (R-381): mai quelle vere del container
                  mock.patch.dict(os.environ, {"SCALA_MODELLI_REGISTRO": str(self.tmp / "scala.jsonl")}),
                  mock.patch.object(sm, "REGISTRO_LOCALE", self.tmp / "scala-locale.jsonl")):
            p.start()
            self.addCleanup(p.stop)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp)

    def _istruzioni(self, testo: str = ISTRUZIONI) -> str:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            ia.hook_prompt(json.dumps({"prompt": testo, "session_id": "s1"}))
        return out.getvalue()

    def _push(self, righe: "list[dict]", comando: str = "git push -u origin ramo",
              strumento: str = "Bash", nodo: bool = True) -> "tuple[int, str]":
        if nodo:  # il thread di questi test ha la riga «Nodo:», salvo che il test la tolga (R-100)
            righe = [{"type": "user", "message": {"role": "user", "content": "Nodo: nuovo\n"}}] + righe
        t = self.tmp / "t.jsonl"
        t.write_text("".join(json.dumps(r) + "\n" for r in righe), encoding="utf-8")
        ev = {"tool_name": strumento, "tool_input": {"command": comando},
              "session_id": "s1", "transcript_path": str(t)}
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            codice = ia.hook_cancello(json.dumps(ev))
        return codice, err.getvalue()


class TestCancello(_BaseCancello):
    def test_la_catena_scritta_si_legge_in_ordine(self) -> None:
        self.assertEqual(ia.catena_scritta(ISTRUZIONI),
                         ["integratore-dm", "regolista", "autore-documenti"])
        self.assertEqual(ia.catena_scritta("- **Catena:** cartografo, poi custode-canone"),
                         ["cartografo", "custode-canone"])
        self.assertEqual(ia.catena_scritta("nessuna riga di quel tipo"), [])

    def test_la_catena_entra_nel_contesto(self) -> None:
        self.assertIn("integratore-dm", self._istruzioni())

    def test_push_senza_la_catena_si_blocca(self) -> None:
        self._istruzioni()
        codice, err = self._push([_uso_agente("integratore-dm")])
        self.assertEqual(codice, 2)
        self.assertIn("regolista", err)
        self.assertIn("--deroga", err)

    def test_push_con_la_catena_passa(self) -> None:
        self._istruzioni()
        righe = [_uso_agente(a) for a in ("integratore-dm", "regolista", "autore-documenti")]
        self.assertEqual(self._push(righe)[0], 0)

    def test_autore_documenti_serve_anche_se_la_catena_non_lo_nomina(self) -> None:
        self._istruzioni("Catena: cartografo\n")
        codice, err = self._push([_uso_agente("cartografo")])
        self.assertEqual(codice, 2)
        self.assertIn("autore-documenti", err)

    def test_pr_via_mcp_e_gh_si_controllano(self) -> None:
        self._istruzioni()
        self.assertEqual(self._push([], strumento="mcp__github__create_pull_request")[0], 2)
        self.assertEqual(self._push([], comando="gh pr ready 510")[0], 2)

    def test_il_push_con_opzioni_globali_si_riconosce(self) -> None:
        self._istruzioni()
        self.assertEqual(self._push([], comando="git -C /x push -q")[0], 2)

    def test_altri_comandi_non_si_toccano(self) -> None:
        self._istruzioni()
        self.assertEqual(self._push([], comando="git status && git log")[0], 0)
        citato = "python3 - <<'EOF'\nx = re.compile(r'git push')\nEOF"
        self.assertEqual(self._push([], comando=citato)[0], 0)
        self.assertEqual(self._push([], comando="git add -A && timeout 300 git push -q")[0], 2)

    def test_senza_catena_scritta_non_blocca_mai(self) -> None:
        self._istruzioni("aggiungi un sottocomando a dm.py")  # solo riconosciuto
        self.assertEqual(self._push([])[0], 0)

    def test_la_deroga_senza_legame_nella_trascrizione_non_vale(self) -> None:
        self._istruzioni()
        deroga = _bash('python3 scripts/instradamento_agenti.py --deroga '
                       '"solo una risposta, nessun file cambiato"')
        self.assertEqual(self._push([deroga])[0], 2)

    def test_senza_la_riga_nodo_il_push_si_blocca_col_rientro(self) -> None:
        # R-100: il thread ha la catena ma nessuno ha scritto «Nodo:».
        self._istruzioni()
        righe = [_uso_agente(a) for a in ("integratore-dm", "regolista", "autore-documenti")]
        codice, err = self._push(righe, nodo=False)
        self.assertEqual(codice, 2)
        self.assertIn("Nodo: R-nnn", err)
        self.assertIn("piano_ripresa.py --rientro", err)
        self.assertIn("Nodo: nessuno", err)
        for pezzo in ("«Nodo: R-nnn» su una riga da sola, senza testo dopo",
                      "al coordinatore, che la rimanda in un messaggio nuovo"):
            self.assertIn(pezzo, err)

    def test_con_la_riga_nodo_il_push_passa(self) -> None:
        self._istruzioni()
        righe = [_uso_agente(a) for a in ("integratore-dm", "regolista", "autore-documenti")]
        for riga in ("Nodo: R-100", "Nodo: nuovo", "Nodo: nessuno, solo una risposta"):
            with self.subTest(riga=riga):
                self.assertEqual(self._push([_avvio(riga + "\n")] + righe, nodo=False)[0], 0)

    def test_la_riga_nodo_dentro_un_tool_result_non_conta(self) -> None:
        self._istruzioni()
        righe = [_risultato("Esempio:\nNodo: R-100\n")] + [
            _uso_agente(a) for a in ("integratore-dm", "regolista", "autore-documenti")]
        self.assertEqual(self._push(righe, nodo=False)[0], 2)

    def test_un_nodo_scritto_male_non_conta(self) -> None:
        self._istruzioni()
        for riga in ("Nodo: R-100, R-101", "Nodo: boh", "il Nodo: R-100 è il mio"):
            with self.subTest(riga=riga):
                self.assertEqual(self._push([_avvio(riga + "\n")], nodo=False)[0], 2)

    def test_la_deroga_non_salta_il_nodo(self) -> None:
        self._istruzioni()
        deroga = _bash('python3 scripts/instradamento_agenti.py --deroga '
                       '"solo una risposta, nessun file cambiato"')
        codice, err = self._push([deroga], nodo=False)
        self.assertEqual(codice, 2)
        self.assertIn("Nodo: R-nnn", err)

    def test_senza_catena_scritta_anche_il_nodo_non_blocca(self) -> None:
        self._istruzioni("aggiungi un sottocomando a dm.py")
        self.assertEqual(self._push([], nodo=False)[0], 0)

    def test_il_cancello_da_riga_di_comando_esce_2_senza_nodo(self) -> None:
        # La misura di R-100, provata sul comando vero: il protocollo degli hook di
        # Claude Code blocca con l'uscita 2 (l'uscita 1 non ferma nulla).
        t = self.tmp / "t.jsonl"
        t.write_text(json.dumps(_avvio()) + "\n", encoding="utf-8")
        ev = json.dumps({"tool_name": "Bash", "tool_input": {"command": "git push"},
                         "session_id": "prova", "transcript_path": str(t)})
        err = io.StringIO()
        with mock.patch.object(sys, "stdin", io.StringIO(ev)), contextlib.redirect_stderr(err):
            codice = ia.main(["--cancello"])
        self.assertEqual(codice, 2, err.getvalue())
        self.assertIn("Nodo: R-nnn", err.getvalue())

    def test_una_deroga_senza_motivo_non_vale(self) -> None:
        self._istruzioni()
        self.assertEqual(self._push([_bash('python3 scripts/instradamento_agenti.py --deroga "no"')])[0], 2)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(ia.main(["--deroga", "no"]), 1)

    def test_dentro_un_sottoagente_non_si_controlla(self) -> None:
        self._istruzioni()
        ev = {"tool_name": "Bash", "tool_input": {"command": "git push"}, "session_id": "s1",
              "agent_id": "a1"}
        self.assertEqual(ia.hook_cancello(json.dumps(ev)), 0)

    def test_input_rotto_non_blocca(self) -> None:
        self.assertEqual(ia.hook_cancello("non è json"), 0)


def _avvio(testo: str = ISTRUZIONI) -> dict:
    """Il primo messaggio di un thread, come lo scrive la trascrizione."""
    return {"type": "user", "message": {"role": "user", "content": testo}}


def _risultato(testo: str) -> dict:
    return {"type": "user", "message": {"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": "t1", "content": testo}]}}


class TestNodoDallaTrascrizione(unittest.TestCase):
    """«Nodo: R-nnn» indentato dentro la nota di un relay (thread del coordinatore)."""

    def _trascr(self, *righe: dict) -> str:
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        f = Path(d) / "t.jsonl"
        f.write_text("\n".join(json.dumps(r) for r in righe), encoding="utf-8")
        return str(f)

    @staticmethod
    def _user(contenuto, **extra) -> dict:
        return dict({"type": "user", "message": {"role": "user", "content": contenuto}}, **extra)

    NOTA = ('<relay from="coordinator">\n  <note>\n      Tipo di lavoro: hook.\n'
            "      Nodo: R-059\n  </note>\n</relay>")

    def test_nodo_indentato_nella_nota_isMeta_stringa(self) -> None:
        self.assertTrue(ia.nodo_dalla_trascrizione(self._trascr(self._user(self.NOTA, isMeta=True))))

    def test_nodo_indentato_in_blocchi_text(self) -> None:
        riga = self._user([{"type": "text", "text": self.NOTA}])
        self.assertTrue(ia.nodo_dalla_trascrizione(self._trascr(riga)))

    def test_senza_nodo_o_con_nodo_citato_nel_testo_no(self) -> None:
        for testo in ("niente", "il Nodo: R-100 è il mio", "  Nodo: R-100, R-101", "  Nodo: boh"):
            self.assertFalse(ia.nodo_dalla_trascrizione(self._trascr(self._user(testo))), testo)

    def test_tool_result_e_sottoagente_non_contano(self) -> None:
        tr = self._user([{"type": "tool_result", "content": "  Nodo: R-059"}])
        self.assertFalse(ia.nodo_dalla_trascrizione(self._trascr(tr)))
        self.assertFalse(ia.nodo_dalla_trascrizione(self._trascr(self._user(self.NOTA, isSidechain=True))))


    @staticmethod
    def _accodato(prompt, **extra) -> dict:
        """Un messaggio arrivato a thread avviato: la trascrizione lo scrive come
        allegato ``queued_command`` (forma vista nelle trascrizioni del 5/12)."""
        return dict({"type": "attachment", "attachment": {
            "type": "queued_command", "prompt": prompt, "commandMode": "prompt",
            "origin": {"kind": "task-notification", "subkind": "projects-relay"}}}, **extra)

    def test_nodo_in_un_relay_arrivato_dopo_l_avvio_conta(self) -> None:
        avvio = self._user("<session-context>Catena: sviluppatore</session-context>", isMeta=True)
        self.assertFalse(ia.nodo_dalla_trascrizione(self._trascr(avvio)))
        self.assertTrue(ia.nodo_dalla_trascrizione(self._trascr(avvio, self._accodato(self.NOTA))))
        self.assertTrue(ia.nodo_dalla_trascrizione(
            self._trascr(avvio, self._accodato([{"type": "text", "text": self.NOTA}]))))

    def test_allegati_che_non_sono_messaggi_non_contano(self) -> None:
        for allegato in ({"type": "prompt_snapshot", "prompt": self.NOTA},
                         {"type": "queued_command", "prompt": {"testo": self.NOTA}}):
            riga = {"type": "attachment", "attachment": allegato}
            self.assertFalse(ia.nodo_dalla_trascrizione(self._trascr(riga)), allegato)
        self.assertFalse(ia.nodo_dalla_trascrizione(self._trascr(self._accodato(self.NOTA, isSidechain=True))))
        self.assertFalse(ia.nodo_dalla_trascrizione(self._trascr(self._accodato("  Nodo: R-100, R-101"))))

    def test_catena_in_un_relay_arrivato_dopo_l_avvio_conta(self) -> None:
        riga = self._accodato("<relay>\n  <note>\n      Catena: sviluppatore → verificatore\n  </note>\n</relay>")
        self.assertTrue(ia.catena_dalla_trascrizione(self._trascr(riga)))


class TestCatenaDallaTrascrizione(_BaseCancello):
    """L'hook del prompt non scatta sul primo messaggio del thread: la catena si
    legge dalla trascrizione (audit del 27/11/2026, §2)."""

    def test_catena_nel_primo_messaggio_e_nessun_agente_blocca(self) -> None:
        codice, err = self._push([_avvio()])
        self.assertEqual(codice, 2)
        self.assertIn("integratore-dm", err)

    def test_il_messaggio_di_avvio_marcato_meta_conta(self) -> None:
        # Così arriva davvero: contesto del progetto e nota del coordinatore in una
        # riga isMeta, che l'hook UserPromptSubmit non vede.
        nota = ('<session-context>regole</session-context>\n<relay from="coordinator">\n'
                "  <note>\n      Tipo di lavoro: hook.\n"
                "      Catena: sviluppatore → autore-documenti\n  </note>\n</relay>")
        riga = {"type": "user", "isMeta": True, "message": {"role": "user", "content": nota}}
        codice, err = self._push([riga, _uso_agente("sviluppatore")])
        self.assertEqual(codice, 2)
        self.assertIn("autore-documenti", err)

    def test_un_sottoagente_nella_trascrizione_non_scrive_la_catena(self) -> None:
        riga = dict(_avvio(), isSidechain=True)
        self.assertEqual(self._push([riga])[0], 0)

    def test_catena_nel_primo_messaggio_a_blocchi_di_testo(self) -> None:
        riga = {"type": "user", "message": {"role": "user", "content": [
            {"type": "text", "text": ISTRUZIONI}]}}
        self.assertEqual(self._push([riga])[0], 2)

    def test_catena_nel_primo_messaggio_con_gli_agenti_chiamati_passa(self) -> None:
        righe = [_avvio("Correggi lo script.\nCatena: sviluppatore → autore-documenti\n"),
                 _uso_agente("sviluppatore"), _uso_agente("autore-documenti")]
        self.assertEqual(self._push(righe)[0], 0)

    def test_la_catena_dentro_un_tool_result_non_conta(self) -> None:
        righe = [_avvio("leggi la guida del coordinatore"),
                 _risultato("Esempio:\nCatena: cartografo → custode-canone\n")]
        self.assertEqual(self._push(righe)[0], 0)
        reg = [json.loads(r) for r in ia.REGISTRO.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(reg[-1].get("motivo"), "nessuna catena scritta nelle istruzioni")

    def test_vale_l_ultima_catena_scritta(self) -> None:
        righe = [_avvio("Catena: cartografo\n"), _uso_agente("cartografo"),
                 _avvio("Catena: sviluppatore → autore-documenti\n"),
                 _uso_agente("sviluppatore")]
        codice, err = self._push(righe)
        self.assertEqual(codice, 2)
        self.assertIn("autore-documenti", err)
        self.assertNotIn("cartografo", err.split("manca")[-1])

    def test_il_registro_vince_sulla_trascrizione(self) -> None:
        self._istruzioni("Catena: cartografo\n")
        righe = [_avvio("Catena: sviluppatore\n"), _uso_agente("cartografo"),
                 _uso_agente("autore-documenti")]
        self.assertEqual(self._push(righe)[0], 0)


class TestTrascrizioneAssente(_BaseCancello):
    """R-187: dopo un riavvio la trascrizione non c'è; la storia si ritrova nel registro."""

    def _push_senza_trascrizione(self, sessione: str = "s1") -> "tuple[int, str]":
        ev = {"tool_name": "Bash", "tool_input": {"command": "git push -u origin ramo"},
              "session_id": sessione, "transcript_path": str(self.tmp / "non-c-e.jsonl")}
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            codice = ia.hook_cancello(json.dumps(ev))
        return codice, err.getvalue()

    def test_la_storia_letta_entra_nel_registro(self) -> None:
        self._istruzioni()
        righe = [_uso_agente(a) for a in ("integratore-dm", "regolista", "autore-documenti")]
        self.assertEqual(self._push(righe)[0], 0)
        self.assertEqual(ia._storia_dal_registro("s1"),
                         {"integratore-dm", "regolista", "autore-documenti"})

    def test_catena_rifatta_e_trascrizione_persa_il_push_passa(self) -> None:
        self._istruzioni()
        righe = [_uso_agente(a) for a in ("integratore-dm", "regolista", "autore-documenti")]
        self.assertEqual(self._push(righe)[0], 0)
        (self.tmp / "t.jsonl").unlink()
        self.assertEqual(self._push_senza_trascrizione()[0], 0)

    def test_la_deroga_vecchia_senza_legame_non_vale(self) -> None:
        self._istruzioni("Nodo: R-384\n" + ISTRUZIONI)
        ia._registra({"evento": "deroga", "sessione": "s1",
                      "motivo": "trascrizione persa dopo un riavvio"})
        self.assertEqual(self._push_senza_trascrizione()[0], 2)

    def test_la_deroga_di_un_evento_storia_non_vale(self) -> None:
        self._istruzioni("Nodo: R-384\n" + ISTRUZIONI)
        ia._registra({"evento": "storia", "sessione": "s1", "nodo": True, "agenti": [],
                      "deroghe": ["trascrizione persa dopo un riavvio"]})
        self.assertEqual(self._push_senza_trascrizione()[0], 2)

    def test_trascrizione_persa_un_blocco_non_apre_il_secondo_tentativo(self) -> None:
        for _ in range(2):
            self.assertEqual(self._push_senza_trascrizione("mai-vista")[0], 2)

    def test_senza_trascrizione_ne_registro_il_cancello_blocca(self) -> None:
        self._istruzioni()
        codice, err = self._push_senza_trascrizione()
        self.assertEqual(codice, 2)  # nel registro non c'è né la storia né il «Nodo:»
        self.assertIn("Nodo", err)

    def test_trascrizione_persa_e_registro_vuoto_blocca_anche_senza_catena(self) -> None:
        # il primo messaggio del thread non passa dall'hook del prompt: nessuna catena nel registro
        ia._registra({"evento": "nodo", "sessione": "mai-vista", "nodo": "R-187"})
        codice, err = self._push_senza_trascrizione("mai-vista")
        self.assertEqual(codice, 2)
        self.assertIn("--deroga", err)

    def test_il_nodo_si_ritrova_dal_registro(self) -> None:
        self._istruzioni()
        righe = [_uso_agente(a) for a in ("integratore-dm", "regolista", "autore-documenti")]
        self.assertEqual(self._push(righe)[0], 0)
        self.assertTrue(ia._nodo_dal_registro("s1"))
        (self.tmp / "t.jsonl").unlink()
        self.assertEqual(self._push_senza_trascrizione()[0], 0)

    def test_senza_nodo_nel_registro_il_cancello_chiede_il_nodo(self) -> None:
        self._istruzioni()
        righe = [_uso_agente(a) for a in ("integratore-dm", "regolista", "autore-documenti")]
        self.assertEqual(self._push(righe, nodo=False)[0], 2)
        (self.tmp / "t.jsonl").unlink()
        self.assertEqual(self._push_senza_trascrizione()[0], 2)

    def test_la_storia_non_si_riscrive_a_ogni_push(self) -> None:
        self._istruzioni()
        righe = [_uso_agente(a) for a in ("integratore-dm", "regolista", "autore-documenti")]
        for _ in range(3):
            self._push(righe)
        eventi = [json.loads(x)["evento"] for x in ia.REGISTRO.read_text().splitlines()]
        self.assertEqual(eventi.count("storia"), 1)

    def test_trascrizione_parziale_si_unisce_al_registro(self) -> None:
        self._istruzioni()
        ia._registra({"evento": "storia", "sessione": "s1", "nodo": True,
                      "agenti": ["integratore-dm", "regolista"], "deroghe": []})
        self.assertEqual(self._push([_uso_agente("autore-documenti")])[0], 0)

    def test_la_storia_di_un_altra_sessione_non_vale(self) -> None:
        self._istruzioni()
        ia._registra({"evento": "storia", "sessione": "altra",
                      "agenti": ["integratore-dm", "regolista", "autore-documenti"],
                      "deroghe": []})
        self.assertEqual(self._push_senza_trascrizione()[0], 2)

    def test_la_riga_deroga_porta_la_sessione(self) -> None:
        with mock.patch.dict(os.environ, {"CLAUDE_CODE_SESSION_ID": "s9"}):
            self.assertEqual(ia.main(["--deroga", "motivo lungo abbastanza"]), 1)
        self.assertFalse(ia.REGISTRO.exists())  # senza --nodo non si registra niente


class TestTrascrizioneSenzaChiamate(_BaseCancello):
    """R-381: il cancello non riceve una trascrizione (sessione servita da `claude mcp
    serve`): resta la traccia che l'hook di `scala_modelli.py` scrive al momento della
    chiamata. Con una trascrizione leggibile le tracce non valgono."""

    CATENA = ("integratore-dm", "regolista", "autore-documenti")

    def _istruzioni(self, testo: str = "Nodo: R-381\n" + ISTRUZIONI) -> str:
        return super()._istruzioni(testo)

    def _chiama(self, *agenti: str, sessione: str = "s1") -> None:
        for nome in agenti:  # l'hook vero, come lo lancia Claude Code prima di Agent
            ev = json.dumps({"tool_name": "Agent", "session_id": sessione,
                             "tool_input": {"subagent_type": nome, "prompt": "x"}})
            with mock.patch.object(sys, "stdin", io.StringIO(ev)):
                self.assertEqual(sm.main(["--hook"]), 0)

    def _spingi(self, trascrizione: str = "") -> "tuple[int, str]":
        """Un push senza trascrizione leggibile: percorso vuoto, o inesistente."""
        ev = {"tool_name": "Bash", "tool_input": {"command": "git push -u origin ramo"},
              "session_id": "s1", "transcript_path": trascrizione}
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            codice = ia.hook_cancello(json.dumps(ev))
        return codice, err.getvalue()

    def _blocco_di(self, err: str) -> str:
        return err.split("manca la chiamata Agent di")[1].split(". Chiamali")[0]

    def test_senza_percorso_di_trascrizione_la_catena_chiamata_passa(self) -> None:
        self._istruzioni()
        self._chiama(*self.CATENA)
        self.assertEqual(self._spingi()[0], 0)

    def test_trascrizione_leggibile_senza_agent_le_tracce_non_valgono(self) -> None:
        self._istruzioni()
        self._chiama(*self.CATENA)
        codice, err = self._push([])  # leggibile, con «Nodo:», nessuna chiamata Agent
        self.assertEqual(codice, 2)
        for nome in self.CATENA:
            self.assertIn(nome, self._blocco_di(err))

    def test_trascrizione_leggibile_di_sola_pr_link_le_tracce_non_valgono(self) -> None:
        self._istruzioni()
        self._chiama(*self.CATENA)
        t = self.tmp / "stub.jsonl"
        t.write_text(json.dumps({"type": "pr-link", "sessionId": "s1", "prNumber": 1}) + "\n",
                     encoding="utf-8")
        self.assertEqual(self._spingi(str(t))[0], 2)

    def test_trascrizione_leggibile_parziale_non_si_completa_con_le_tracce(self) -> None:
        self._istruzioni()
        self._chiama(*self.CATENA)
        codice, err = self._push([_uso_agente("integratore-dm"), _uso_agente("autore-documenti")])
        self.assertEqual(codice, 2)
        self.assertEqual(self._blocco_di(err).strip(), "regolista")

    def test_trascrizione_senza_chiamate_e_nessuna_traccia_blocca(self) -> None:
        self._istruzioni()
        codice, err = self._spingi()
        self.assertEqual(codice, 2)
        for nome in self.CATENA:
            self.assertIn(nome, self._blocco_di(err))

    def test_trascrizione_senza_chiamate_e_catena_incompleta_blocca(self) -> None:
        self._istruzioni()
        self._chiama("integratore-dm", "autore-documenti")
        codice, err = self._spingi()
        self.assertEqual(codice, 2)
        self.assertEqual(self._blocco_di(err).strip(), "regolista")

    def test_trascrizione_senza_chiamate_e_tracce_di_un_altra_sessione_blocca(self) -> None:
        self._istruzioni()
        self._chiama(*self.CATENA, sessione="altra")
        self.assertEqual(self._spingi()[0], 2)

    def test_trascrizione_senza_chiamate_e_tracce_senza_sessione_blocca(self) -> None:
        self._istruzioni()
        self._chiama(*self.CATENA, sessione=None)
        self.assertEqual(self._spingi()[0], 2)

    def test_trascrizione_senza_chiamate_e_registro_delle_tracce_rotto_blocca(self) -> None:
        self._istruzioni()
        (self.tmp / "scala.jsonl").write_text('{"sessione": "s1", "agente"\nnon json\n[1]\n'
                                             '{"sessione": "s1", "agente": null}\n',
                                             encoding="utf-8")
        self.assertEqual(self._spingi()[0], 2)

    def test_trascrizione_senza_chiamate_un_registro_che_l_hook_non_scrive_non_vale(self) -> None:
        self._istruzioni()
        (self.tmp / "scala-locale.jsonl").write_text("".join(
            json.dumps({"ora": "2999-01-01T00:00:00+00:00", "sessione": "s1", "agente": a}) + "\n"
            for a in self.CATENA), encoding="utf-8")
        self.assertEqual(self._spingi()[0], 2)

    def test_trascrizione_senza_chiamate_le_tracce_prima_della_catena_non_valgono(self) -> None:
        # in una sessione lunga le chiamate di un lavoro finito non coprono la catena nuova
        (self.tmp / "scala.jsonl").write_text("".join(
            json.dumps({"ora": "2020-01-01T00:00:00+00:00", "sessione": "s1", "agente": a}) + "\n"
            for a in self.CATENA), encoding="utf-8")
        self._istruzioni()
        self.assertEqual(self._spingi()[0], 2)
        self._chiama(*self.CATENA)
        self.assertEqual(self._spingi()[0], 0)

    def test_percorso_vuoto_senza_nodo_nel_registro_blocca(self) -> None:
        self._istruzioni(ISTRUZIONI)
        self._chiama(*self.CATENA)
        codice, err = self._spingi()
        self.assertEqual(codice, 2)
        self.assertIn("Nodo: R-nnn", err)

    def test_trascrizione_persa_le_tracce_non_valgono_da_nodo(self) -> None:
        self._istruzioni(ISTRUZIONI)
        self._chiama(*self.CATENA)
        ev = {"tool_name": "Bash", "tool_input": {"command": "git push"}, "session_id": "s1",
              "transcript_path": str(self.tmp / "non-c-e.jsonl")}
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(ia.hook_cancello(json.dumps(ev)), 2)
        self.assertIn("Nodo", err.getvalue())


_PR_GIA_CHIUSA = getattr(ia, "_pr_gia_chiusa", None)


class TestDerogaLegata(_BaseCancello):
    """R-384: la deroga vale per un nodo, un ramo e una PR, poi scade."""

    ISTR = "Nodo: R-384\nCatena: piattaforma, sviluppatore\n"
    MOTIVO = "la catena non serve: solo una riga di testo"

    def setUp(self) -> None:
        super().setUp()
        self.repo = self.tmp / "lavoro"
        self._git("init", "-q", "--bare", "-b", "main", str(self.tmp / "origin.git"), cwd=self.tmp)
        self._git("clone", "-q", str(self.tmp / "origin.git"), str(self.repo), cwd=self.tmp)
        self._git("config", "user.email", "t@t")
        self._git("config", "user.name", "t")
        self._git("config", "commit.gpgsign", "false")
        self._git("checkout", "-q", "-b", "main")
        self._commit("base")
        self._git("push", "-q", "origin", "main")
        self._git("checkout", "-q", "-b", "r384")
        self._commit("lavoro")
        self.chiusa = mock.Mock(return_value=False)  # nessuna PR del ramo unita o chiusa
        for p in (mock.patch.object(ia, "_pr_gia_chiusa", self.chiusa, create=True),
                  mock.patch.dict(os.environ, {"CLAUDE_CODE_SESSION_ID": "s1"})):
            p.start()
            self.addCleanup(p.stop)
        self._istruzioni(self.ISTR)

    def _git(self, *a: str, cwd: "Path | None" = None) -> str:
        return subprocess.run(["git", *a], cwd=cwd or self.repo, check=True,
                              capture_output=True, text=True).stdout.strip()

    def _commit(self, nome: str) -> None:
        (self.repo / nome).write_text(nome)
        self._git("add", "-A")
        self._git("commit", "-q", "-m", nome)

    def _deroga(self, *extra: str, nodo: "str | None" = "R-384") -> int:
        qui = os.getcwd()
        os.chdir(self.repo)
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                return ia.main(["--deroga", self.MOTIVO,
                                *(["--nodo", nodo] if nodo else []), *extra])
        except SystemExit as e:
            return int(e.code or 0)
        finally:
            os.chdir(qui)

    def _fai(self, comando: str = "git push -u origin r384", strumento: str = "Bash",
             inp: "dict | None" = None, trascrizione: str = "") -> int:
        ev = {"tool_name": strumento, "tool_input": inp or {"command": comando},
              "session_id": "s1", "cwd": str(self.repo), "transcript_path": trascrizione}
        with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            return ia.hook_cancello(json.dumps(ev))

    API = ("gh api -X POST repos/{owner}/{repo}/pulls -f title=x -f head=r384 -f base=main "
           "-f body='Cosa fa\n\nNodo: R-384'")
    GH = "gh pr create --title x --body 'Cosa fa\n\nNodo: R-384'"

    def _mcp(self, **extra) -> int:
        inp = {"head": "r384", "base": "main", "title": "x", "body": "Nodo: R-384", **extra}
        return self._fai(strumento="mcp__github__create_pull_request", inp=inp)

    def test_prima_pr_passa_seconda_bloccata(self) -> None:
        for prima in (self.API, self.GH, None):
            with self.subTest(prima=prima):
                ia.REGISTRO.unlink()
                self._istruzioni(self.ISTR)
                self.assertEqual(self._fai(), 2)  # senza deroga
                self.assertEqual(self._deroga(), 0)
                self.assertEqual(self._fai(), 0)  # il push prima della PR
                self.assertEqual(self._mcp() if prima is None else self._fai(prima), 0)
                for seconda in (self.API, self.GH):
                    self.assertEqual(self._fai(seconda), 2)
                self.assertEqual(self._mcp(), 2)
                self._commit(f"correzione{len(list(self.repo.iterdir()))}")
                self.assertEqual(self._fai(), 0)  # correzione sulla stessa PR
                self.assertEqual(self._fai("git push"), 0)

    def test_pr_chiusa_letta_da_github(self) -> None:
        self.chiusa_vera = _PR_GIA_CHIUSA
        lista = [{"closed_at": "2026-01-02T00:00:00Z"}]
        for risposta, dal, atteso in ((lista, "2026-01-01T00:00:00Z", True),
                                      (lista, "2026-01-03T00:00:00Z", False),
                                      (ia.gh.GhError("giù"), "2026-01-01T00:00:00Z", None)):
            with mock.patch.object(ia.gh, "api", side_effect=[risposta]):
                self.assertIs(self.chiusa_vera(str(self.repo), "r384", dal), atteso)

    def test_due_pr_in_un_comando_bloccate(self) -> None:
        self._deroga()
        self.assertEqual(self._fai(f"{self.API} && {self.API}"), 2)

    def test_la_pr_con_catena_completa_consuma_la_deroga(self) -> None:
        self._deroga()
        for nome in ("piattaforma", "sviluppatore", "autore-documenti"):
            ia._registra({"evento": "storia", "sessione": "s1", "agenti": [nome]})
        self.assertEqual(self._fai(self.API), 0)
        self._istruzioni("Nodo: R-384\nCatena: cartografo\n")
        self.assertEqual(self._fai(self.API), 2)

    def test_dopo_la_pr_unita_i_push_si_fermano(self) -> None:
        self._deroga()
        self.assertEqual(self._fai(self.API), 0)
        for esito in (True, None):  # chiusa, oppure GitHub non risponde
            self.chiusa.return_value = esito
            self.assertEqual(self._fai(), 2)

    def test_altro_ramo(self) -> None:
        self._deroga()
        self._git("branch", "altro")
        for comando in ("git push origin altro", "git push origin r384:altro",
                        "git checkout altro && git push", "git push --all",
                        "git push origin r384 altro", self.API.replace("head=r384", "head=altro")):
            with self.subTest(comando=comando):
                self.assertEqual(self._fai(comando), 2)
        self._git("checkout", "-q", "altro")
        self.assertEqual(self._fai("git push -u origin altro"), 2)

    def test_ramo_riusato_dopo_merge(self) -> None:
        self._deroga()
        self._git("push", "-q", "origin", "r384:main")  # unito in main
        self._git("fetch", "-q", "origin")
        self._commit("nuovo")
        self.assertEqual(self._fai(), 2)
        self.assertEqual(self._fai(self.API), 2)

    def test_ramo_riportato_su_main_dopo_squash(self) -> None:
        self._deroga()
        self._git("reset", "-q", "--hard", "origin/main")
        self._commit("nuovo")
        self.assertEqual(self._fai(), 2)

    def test_altro_nodo(self) -> None:
        self._deroga()
        self.assertEqual(self._fai(self.API.replace("R-384", "R-999")), 2)
        self.assertEqual(self._mcp(body="senza riga del nodo"), 2)
        self._istruzioni("Nodo: R-999\nCatena: piattaforma, sviluppatore\n")
        self.assertEqual(self._fai(), 2)

    def test_amend(self) -> None:
        self._deroga()
        self.assertEqual(self._fai("git commit --amend --no-edit && git push"), 2)
        self._git("commit", "-q", "--amend", "-m", "riscritto")
        self.assertEqual(self._fai(), 2)

    def test_scade_dopo_24_ore(self) -> None:
        self._deroga()
        righe = [json.loads(x) for x in ia.REGISTRO.read_text().splitlines()]
        for r in righe:
            if r["evento"] == "deroga":
                r["ts"] = "2020-01-01T00:00:00Z"
        ia.REGISTRO.write_text("".join(json.dumps(r) + "\n" for r in righe))
        self.assertEqual(self._fai(), 2)

    def test_vale_solo_l_ultima(self) -> None:
        self._deroga()
        self._git("checkout", "-q", "-b", "altro")
        self._deroga()
        self._git("checkout", "-q", "r384")
        self.assertEqual(self._fai(), 2)

    def test_senza_nodo_o_sessione_non_registra(self) -> None:
        for nodo in (None, "nuovo", "R-x"):
            self.assertNotEqual(self._deroga(nodo=nodo), 0)
        with mock.patch.dict(os.environ, {"CLAUDE_CODE_SESSION_ID": ""}):
            self.assertNotEqual(self._deroga(), 0)
        self.assertNotIn('"deroga"', ia.REGISTRO.read_text())

    def test_senza_origin_main_non_vale(self) -> None:
        self._deroga()
        self._git("update-ref", "-d", "refs/remotes/origin/main")
        self.assertEqual(self._fai(), 2)
        self.assertNotEqual(self._deroga(), 0)

    def test_il_canone_resta_bloccato(self) -> None:
        self._deroga()
        self.assertEqual(self._fai("git push -f origin campaign-group-rumblingstone"), 2)

    def test_il_nodo_resta_da_controllare(self) -> None:
        ia.REGISTRO.unlink()
        self._istruzioni("Catena: piattaforma\n")
        self._deroga()
        self.assertEqual(self._fai(), 2)

    def test_trascrizione_leggibile_la_deroga_deve_comparire(self) -> None:
        self._deroga()
        comando = (f'python3 "$CLAUDE_PROJECT_DIR/scripts/instradamento_agenti.py" --deroga '
                   f'"{self.MOTIVO}" --nodo R-384')
        nodo = {"type": "user", "message": {"role": "user", "content": "Nodo: R-384\n"}}
        t = self.tmp / "t.jsonl"
        for righe, atteso in (([nodo], 2), ([nodo, {**_bash(comando), "isSidechain": True}], 2),
                              ([nodo, _bash(comando.replace("R-384", "R-1"))], 2),
                              ([nodo, _bash(comando)], 0)):
            t.write_text("".join(json.dumps(r) + "\n" for r in righe))
            self.assertEqual(self._fai(trascrizione=str(t)), atteso, righe)

    def test_gh_api_che_crea_una_pr_si_controlla(self) -> None:
        for comando in (self.API, "gh api repos/o/r/pulls -f head=r384",
                        "gh api --method=POST /repos/o/r/pulls --input x.json",
                        "cd . && GH_TOKEN=x gh pr create --fill",
                        "gh api -XPOST \\\n repos/o/r/pulls -f head=r384"):
            with self.subTest(comando=comando):
                self.assertEqual(self._fai(comando), 2)
        for comando in ("gh api repos/o/r/pulls", "gh api repos/o/r/pulls/3/comments -f body=x",
                        "gh api -X GET repos/o/r/pulls -f state=open"):
            with self.subTest(comando=comando):
                self.assertEqual(self._fai(comando), 0)


class TestCancelloCanone(unittest.TestCase):
    """Il canone non si riscrive e non va su main (ADR-0007, ADR-0090): vale anche nei sottoagenti."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        p = mock.patch.object(ia, "REGISTRO", self.tmp / "reg.jsonl")
        p.start()
        self.addCleanup(p.stop)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp)

    def _esito(self, comando: str, **extra) -> int:
        ev = {"tool_name": "Bash", "tool_input": {"command": comando}, "session_id": "s9",
              "agent_id": "a1", **extra}
        with contextlib.redirect_stderr(io.StringIO()):
            return ia.hook_cancello(json.dumps(ev))

    def test_push_forzato_sul_ramo_di_gruppo_bloccato(self) -> None:
        for c in ("git push --force origin campaign-group-rumblingstone",
                  "git push -f origin HEAD:campaign-group-rumblingstone",
                  "git push -uf origin campaign-group-rumblingstone",
                  "git push --force-with-lease origin campaign-group-rumblingstone",
                  "git push origin +HEAD:campaign-group-rumblingstone",
                  "git push origin +campaign-group-rumblingstone",
                  "git push origin :campaign-group-rumblingstone",
                  "git push origin --delete campaign-group-rumblingstone",
                  "cd /x && timeout 60 git push -f origin refs/heads/campaign-group-x"):
            with self.subTest(comando=c):
                self.assertEqual(self._esito(c), 2)

    def test_push_normale_sul_ramo_di_gruppo_passa(self) -> None:
        self.assertEqual(self._esito("git push origin campaign-group-rumblingstone"), 0)
        self.assertEqual(self._esito("git push origin HEAD:campaign-group-rumblingstone"), 0)

    def test_push_forzato_altrove_non_e_affare_di_questo_cancello(self) -> None:
        self.assertEqual(self._esito("git push --force origin claude/project-thread-x"), 0)

    def test_push_forzato_senza_refspec_dal_ramo_di_gruppo(self) -> None:
        repo = self.tmp / "r"
        repo.mkdir()
        for args in (["init", "-q", "-b", "campaign-group-x"],):
            subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)
        self.assertEqual(self._esito("git push --force", cwd=str(repo)), 2)
        self.assertEqual(self._esito("git push", cwd=str(repo)), 0)

    def test_canone_verso_main_bloccato(self) -> None:
        for c in ("git add campaign/state.yaml && git commit -m x && git push origin main",
                  "git add campaign/sessions/2026-11-20_session-5.md; git commit -qm s; "
                  "git push origin HEAD:main",
                  "git push origin campaign-group-rumblingstone:main"):
            with self.subTest(comando=c):
                self.assertEqual(self._esito(c), 2)

    def test_prodotto_verso_main_passa(self) -> None:
        self.assertEqual(self._esito("git add scripts/x.py && git commit -m x && git push origin main"), 0)
        self.assertEqual(self._esito("git push origin main"), 0)

    def _repo_su(self, ramo: str) -> Path:
        repo = self.tmp / ramo
        repo.mkdir()
        subprocess.run(["git", "-C", str(repo), "init", "-q", "-b", ramo], check=True,
                       capture_output=True)
        return repo

    def test_i_giri_attorno_al_cancello(self) -> None:
        """I sette modi di aggirarlo trovati dal custode-canone il 2026-11-21."""
        repo = self._repo_su("campaign-group-x")
        altrove = self._repo_su("claude-thread")
        casi = ("git push --force origin HEAD",
                "git push origin +HEAD",
                "git push -f",
                f"git -C {repo} push -f origin campaign-group-rumblingstone",
                f"git -C {repo} push -f origin HEAD",
                "git -c push.default=current push --force origin campaign-group-x",
                "git --no-pager push -f origin campaign-group-x",
                "git push --mirror origin",
                "git push --all -f origin",
                "git push --tags --force origin",
                "sh -c 'git push -f origin campaign-group-x'",
                "bash -c \"git push origin +HEAD:campaign-group-x\"",
                "git push origin HEAD:main",
                "git push origin campaign-group-x:refs/heads/main",
                f"cd {repo} && git push --force origin HEAD",
                # secondo giro del custode-canone, 2026-11-26
                "git push origin '+refs/heads/*:refs/heads/*'",
                "git push origin 'refs/heads/*:refs/heads/*'",
                "git push --prune origin 'refs/heads/*:refs/heads/*'",
                "git push --prune origin main")
        for c in casi:
            with self.subTest(comando=c):
                self.assertEqual(self._esito(c, cwd=str(repo if "cd " not in c else altrove)), 2)

    def test_dal_ramo_di_thread_head_non_e_il_ramo_di_gruppo(self) -> None:
        altrove = self._repo_su("claude-thread")
        self.assertEqual(self._esito("git push --force origin HEAD", cwd=str(altrove)), 0)
        self.assertEqual(self._esito("git push origin HEAD:main", cwd=str(altrove)), 0)
        self.assertEqual(self._esito("git push --all origin", cwd=str(altrove)), 0)

    def test_ramo_morto_mai(self) -> None:
        morto = "campaign-group-rumblingstone-dm-gianfranco"
        self.assertEqual(self._esito(f"git push origin {morto}"), 2)
        self.assertEqual(self._esito(f"git push origin HEAD:{morto}"), 2)
        repo = self._repo_su(morto)
        self.assertEqual(self._esito("git push", cwd=str(repo)), 2)

    def _mcp(self, strumento: str, **inp) -> int:
        ev = {"tool_name": f"mcp__github__{strumento}", "tool_input": inp, "session_id": "s9"}
        with contextlib.redirect_stderr(io.StringIO()):
            return ia.hook_cancello(json.dumps(ev))

    def test_gli_strumenti_github_che_scrivono(self) -> None:
        morto = "campaign-group-rumblingstone-dm-gianfranco"
        for strumento in ("push_files", "create_or_update_file", "delete_file", "create_branch"):
            with self.subTest(strumento=strumento):
                self.assertEqual(self._mcp(strumento, branch=morto, path="x.md"), 2)
        self.assertEqual(self._mcp("push_files", branch="main",
                                   files=[{"path": "campaign/state.yaml", "content": "x"}]), 2)
        self.assertEqual(self._mcp("create_or_update_file", branch="main",
                                   path="campaign/sessions/2026-11-20_session-7.md"), 2)
        # un commit sopra il ramo vivo è un fast-forward per costruzione
        self.assertEqual(self._mcp("push_files", branch="campaign-group-rumblingstone",
                                   files=[{"path": "campaign/state.yaml", "content": "x"}]), 0)
        self.assertEqual(self._mcp("push_files", branch="main",
                                   files=[{"path": "scripts/x.py", "content": "x"}]), 0)

    def test_merge_e_aggiornamento_di_una_pr(self) -> None:
        from unittest import mock
        morto = "campaign-group-rumblingstone-dm-gianfranco"
        casi = {("merge_pull_request", ("main", "campaign-group-rumblingstone")): 2,
                ("merge_pull_request", (morto, "claude-x")): 2,
                ("merge_pull_request", ("main", "claude-x")): 0,
                ("merge_pull_request", ("campaign-group-rumblingstone", "claude-x")): 0,
                ("update_pull_request_branch", ("main", morto)): 2,
                ("update_pull_request_branch", ("main", "claude-x")): 0,
                ("merge_pull_request", None): 2,
                ("update_pull_request_branch", None): 2}
        for (strumento, rami), atteso in casi.items():
            with self.subTest(strumento=strumento, rami=rami), \
                    mock.patch.object(ia, "_rami_della_pr", return_value=rami):
                self.assertEqual(self._mcp(strumento, pullNumber=1, owner="o", repo="r"), atteso)

    def test_il_matcher_dell_hook_copre_gli_strumenti_controllati(self) -> None:
        import re as _re
        impostazioni = json.loads((ia.ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
        matcher = [h["matcher"] for h in impostazioni["hooks"]["PreToolUse"]
                   if any("--cancello" in c["command"] for c in h["hooks"])][0]
        for strumento in ("Bash", *ia.PR_MCP, *ia.GITHUB_SCRIVE, *ia.GITHUB_PR_SCRIVE):
            with self.subTest(strumento=strumento):
                self.assertTrue(_re.fullmatch(f"(?:{matcher})", strumento), matcher)

    def test_il_blocco_resta_nel_registro(self) -> None:
        self._esito("git push -f origin campaign-group-rumblingstone")
        self.assertEqual(ia.riepilogo(ia.REGISTRO)["push bloccati"], 1)


class TestValutazione(unittest.TestCase):
    """Il set d'oro misura l'hook; --check è un cricchetto sul test (ADR-0154)."""

    CASI = [
        {"testo": "alfa", "atteso": "sviluppatore", "accettabili": [], "split": "dev"},
        {"testo": "beta", "atteso": "sviluppatore", "accettabili": [], "split": "dev"},
        {"testo": "gamma", "atteso": "regolista", "accettabili": [], "split": "dev"},
        {"testo": "delta", "atteso": "regolista", "accettabili": [], "split": "test"},
        {"testo": "epsilon", "atteso": "nessuno", "accettabili": [], "split": "test"},
        {"testo": "zeta", "atteso": "piattaforma", "accettabili": ["sviluppatore"],
         "split": "test"},
        {"testo": "eta", "atteso": "sviluppatore", "accettabili": [], "split": "test"},
    ]
    # La «scegli» finta: tutto giusto sul test tranne «zeta», che prende l'accettabile.
    RISPOSTE = {"alfa": ["sviluppatore"], "beta": ["regolista"], "gamma": ["regolista"],
                "delta": ["regolista"], "epsilon": [], "zeta": ["sviluppatore"],
                "eta": ["sviluppatore", "autore-documenti"]}

    def _scegli(self, testo: str) -> "list[str]":
        return list(self.RISPOSTE[testo])

    def _oro(self, tetto: dict) -> Path:
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d)
        p = d / "oro.json"
        p.write_text(json.dumps({"casi": self.CASI, "tetto": tetto}), encoding="utf-8")
        return p

    def _tetto_esatto(self) -> dict:
        v = ia.valuta(self._oro({}), scegli_=self._scegli, campioni=0)["test"]
        return {"giusti": v["giusti"], "giusti_indulgenti": v["giusti_indulgenti"],
                "macro_f1": v["macro_f1"]["frazione"]}

    def test_predizione_vuota_e_nessuno(self) -> None:
        self.assertEqual(ia.predici("epsilon", self._scegli), "nessuno")
        self.assertEqual(ia.predici("eta", self._scegli), "sviluppatore")

    def test_valuta_per_split_e_baseline_dal_dev(self) -> None:
        v = ia.valuta(self._oro({}), scegli_=self._scegli, campioni=0)
        self.assertEqual([v[s]["n"] for s in ("dev", "test", "tutto")], [3, 4, 7])
        self.assertEqual(v["test"]["giusti"], 3)
        self.assertEqual(v["test"]["giusti_indulgenti"], 4)
        # maggioritaria del dev: «sviluppatore» (2 su 3), applicata anche al test
        self.assertEqual(v["baseline"]["classe"], "sviluppatore")
        self.assertEqual(v["test"]["baseline"]["giusti"], 1)
        self.assertEqual(v["test"]["baseline"]["giusti_indulgenti"], 2)

    def test_check_passa_al_tetto(self) -> None:
        codice, _ = ia.controlla(self._oro(self._tetto_esatto()), scegli_=self._scegli)
        self.assertEqual(codice, 0)

    def test_check_boccia_una_regressione(self) -> None:
        p = self._oro(self._tetto_esatto())
        risposte = dict(self.RISPOSTE, delta=["sviluppatore"])  # un caso giusto diventa sbagliato
        codice, msg = ia.controlla(p, scegli_=lambda t: list(risposte[t]))
        self.assertEqual(codice, 1)
        self.assertIn("giusti", "\n".join(msg))
        # anche dalla riga di comando, con la scegli dell'hook sostituita
        with mock.patch.object(ia, "scegli", lambda t: list(risposte[t])), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(ia.main(["--check", "--oro", str(p)]), 1)

    def test_check_avvisa_se_sale(self) -> None:
        tetto = self._tetto_esatto()
        tetto["giusti"] -= 1
        codice, msg = ia.controlla(self._oro(tetto), scegli_=self._scegli)
        self.assertEqual(codice, 0)
        self.assertIn("alza il tetto a mano", "\n".join(msg))

    def test_tetto_macro_f1_decimale(self) -> None:
        tetto = self._tetto_esatto()
        from fractions import Fraction
        tetto["macro_f1"] = str(round(float(Fraction(tetto["macro_f1"])) + 0.01, 4))
        codice, _ = ia.controlla(self._oro(tetto), scegli_=self._scegli)
        self.assertEqual(codice, 1)

    def test_check_senza_tetto_esce_1(self) -> None:
        p = self._oro({})
        codice, msg = ia.controlla(p, scegli_=self._scegli)
        self.assertEqual(codice, 1)

    def test_oro_del_repo_al_tetto_di_oggi(self) -> None:
        codice, msg = ia.controlla(ia.ORO)
        self.assertEqual(codice, 0, "\n".join(msg))
        self.assertNotIn("tetto a mano", "\n".join(msg))

    def test_oro_del_repo_numeri_di_oggi(self) -> None:
        # etichette confermate dal DM il 2026-11-27, il 2026-12-05 e il 2026-12-14 (W49: prima 17, 4, 4 e 58/315, poi 21 e 329/1950; W51: 22, 4, 4 e 358/2145 poi 28, 5, 5 e 1205/8568; W50 e caso 1 della W51 il 2026-12-20: 33, 7, 7 e 1363/8619)
        v = ia.valuta(ia.ORO, campioni=0)
        t = v["test"]
        self.assertEqual((t["n"], t["giusti"], t["giusti_indulgenti"]), (33, 7, 7))
        self.assertEqual(t["macro_f1"], {"frazione": "1363/8619", "valore": 0.1581})
        self.assertEqual(t["baseline"]["giusti"], 11)
        # dopo la W50 il dev ha più casi di sviluppatore che di piattaforma: la classe maggioritaria non è più un pareggio
        self.assertEqual(v["baseline"]["classe"], "sviluppatore")
        self.assertNotIn("macro_f1_bootstrap95", t)

    def test_il_json_non_porta_il_bootstrap(self) -> None:
        # l'intervallo dipende dal generatore di numpy: solo nel rapporto di testo
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(ia.main(["--eval", "--json"]), 0)
        self.assertNotIn("bootstrap", buf.getvalue())
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(ia.main(["--eval"]), 0)
        self.assertIn("bootstrap 95%", buf.getvalue())

    def test_json_identico_fra_due_esecuzioni(self) -> None:
        uscite = []
        for _ in range(2):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                self.assertEqual(ia.main(["--eval", "--json"]), 0)
            uscite.append(buf.getvalue())
        self.assertEqual(uscite[0], uscite[1])
        d = json.loads(uscite[0])
        self.assertEqual(set(d) >= {"dev", "test", "tutto", "baseline"}, True)


class TestHookSenzaLibrerie(unittest.TestCase):
    """Gli hook girano a ogni messaggio: sklearn e scipy (un secondo d'import) restano fuori."""

    CODICE = r"""
import io, json, sys, tempfile
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import instradamento_agenti as ia
ia.REGISTRO = Path(tempfile.mkdtemp()) / "reg.jsonl"
ev = {"prompt": "aggiungi un sottocomando a dm.py", "session_id": "s-import",
      "tool_name": "Bash", "tool_input": {"command": "git push"}, "transcript_path": ""}
for flag in ("--prompt", "--stop", "--cancello"):
    sys.stdin = io.StringIO(json.dumps(ev))
    try:
        ia.main([flag])
    except SystemExit:
        pass
print("MODULI", sorted(m for m in ("sklearn", "scipy", "numpy") if m in sys.modules))
"""

    def test_prompt_stop_cancello_non_importano_sklearn(self) -> None:
        r = subprocess.run([sys.executable, "-c", self.CODICE, str(ia.ROOT / "scripts")],
                           capture_output=True, text=True, cwd=ia.ROOT, check=True)
        riga = [x for x in r.stdout.splitlines() if x.startswith("MODULI")]
        self.assertEqual(riga, ["MODULI []"], r.stdout + r.stderr)


class TestDalDiff(unittest.TestCase):
    """D4 (ADR-0175): il diff chiede agenti che la sessione non ha chiamato; è un avviso."""

    def test_agenti_mancanti_dal_diff(self) -> None:
        with mock.patch.object(ia, "percorsi_del_diff", return_value=["Bestiario/villain/x.md"]):
            mancano = ia.dal_diff(None, ["regolista"])
        self.assertNotIn("regolista", mancano)
        self.assertIn("autore-documenti", mancano)

    def test_diff_vuoto_non_chiede_nulla(self) -> None:
        with mock.patch.object(ia, "percorsi_del_diff", return_value=[]):
            self.assertEqual(ia.dal_diff(None, []), [])


if __name__ == "__main__":
    unittest.main()

