"""`scripts/scala_modelli.py`: registro della scala dei modelli per gli agenti.

L'hook non cambia mai il modello: scrive solo che gradino la scala
(haiku → sonnet → opus → fable) avrebbe scelto, e perché. Le trascrizioni dei
test hanno la forma di quelle vere in ~/.claude/projects: tool_use «Agent» con
subagent_type, e il tool_result che porta il resoconto dell'agente.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import scala_modelli as sm  # noqa: E402

SCRIPT = ROOT / "scripts" / "scala_modelli.py"


def uso(ident: str, agente: str) -> dict:
    return {"type": "assistant", "message": {"id": f"m{ident}", "content": [
        {"type": "tool_use", "id": ident, "name": "Agent",
         "input": {"subagent_type": agente, "prompt": "fai"}}]}}


def risultato(ident: str, testo: str, errore: bool = False) -> dict:
    return {"type": "user", "message": {"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": ident, "is_error": errore,
         "content": [{"type": "text", "text": testo}]}]}}


class TestScalaModelli(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.agenti = self.tmp / "agents"
        self.agenti.mkdir()
        (self.agenti / "regolista.md").write_text(
            "---\nname: regolista\nmodel: haiku\n---\ncorpo\n", encoding="utf-8")
        (self.agenti / "sviluppatore.md").write_text(
            "---\nname: sviluppatore\nskills:\n  - x\n---\n", encoding="utf-8")
        self.registro = self.tmp / "registro.jsonl"

    def trascrizione(self, *righe: dict) -> Path:
        f = self.tmp / "t.jsonl"
        f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in righe), encoding="utf-8")
        return f

    def hook(self, agente: str, trascrizione: Path | None, modello: str | None = None,
             grezzo: str | None = None) -> subprocess.CompletedProcess:
        dato = {"hook_event_name": "PreToolUse", "tool_name": "Agent",
                "tool_input": {"subagent_type": agente, "prompt": "fai",
                               **({"model": modello} if modello else {})},
                "transcript_path": str(trascrizione) if trascrizione else None}
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--hook", "--registro", str(self.registro),
             "--agenti", str(self.agenti)],
            input=grezzo if grezzo is not None else json.dumps(dato),
            capture_output=True, text=True, timeout=30)

    def righe(self) -> list[dict]:
        return [json.loads(r) for r in self.registro.read_text(encoding="utf-8").splitlines()]

    def test_modello_dal_frontmatter(self) -> None:
        self.assertEqual(sm.modello_dichiarato(self.agenti, "regolista"), "haiku")
        self.assertIsNone(sm.modello_dichiarato(self.agenti, "sviluppatore"))
        self.assertIsNone(sm.modello_dichiarato(self.agenti, "non-esiste"))

    def test_gradino(self) -> None:
        self.assertEqual(sm.gradino("claude-opus-5-5"), "opus")
        self.assertEqual(sm.gradino("sonnet"), "sonnet")
        self.assertIsNone(sm.gradino("inherit"))
        self.assertIsNone(sm.gradino(None))

    def test_ultima_esecuzione_con_rosso_sale_di_un_gradino(self) -> None:
        t = self.trascrizione(uso("a", "regolista"), risultato("a", "tutto bene"),
                              uso("b", "regolista"), risultato("b", "🔴 il test non passa"))
        uscita = self.hook("regolista", t)
        self.assertEqual(uscita.returncode, 0)
        self.assertEqual(uscita.stdout, "", "nessun updatedInput: solo registro")
        riga = self.righe()[-1]
        self.assertEqual(riga["agente"], "regolista")
        self.assertEqual(riga["partenza"], "haiku")
        self.assertEqual(riga["scelto"], "sonnet")
        self.assertIn("🔴", riga["motivo"])

    def test_errore_dello_strumento_conta_come_fallimento(self) -> None:
        t = self.trascrizione(uso("a", "regolista"), risultato("a", "boom", errore=True))
        self.hook("regolista", t)
        self.assertEqual(self.righe()[-1]["scelto"], "sonnet")

    def test_esecuzione_riuscita_resta_alla_partenza(self) -> None:
        t = self.trascrizione(uso("a", "regolista"), risultato("a", "🔴 prima"),
                              uso("b", "regolista"), risultato("b", "fatto, verde"))
        self.hook("regolista", t)
        riga = self.righe()[-1]
        self.assertEqual((riga["partenza"], riga["scelto"]), ("haiku", "haiku"))

    def test_altri_agenti_non_contano(self) -> None:
        t = self.trascrizione(uso("a", "cartografo"), risultato("a", "🔴 rotto"))
        self.hook("regolista", t)
        self.assertEqual(self.righe()[-1]["scelto"], "haiku")

    def test_al_piu_un_salto_e_mai_oltre_fable(self) -> None:
        self.assertEqual(sm.scala("opus", True), "fable")
        self.assertEqual(sm.scala("fable", True), "fable")
        self.assertEqual(sm.scala("haiku", True), "sonnet")
        self.assertEqual(sm.scala("haiku", False), "haiku")

    def test_senza_modello_dichiarato_vale_quello_chiesto_o_il_piu_basso(self) -> None:
        self.hook("sviluppatore", None, modello="opus")
        self.assertEqual(self.righe()[-1]["partenza"], "opus")
        self.assertEqual(self.righe()[-1]["chiesto"], "opus")
        self.hook("sviluppatore", None)
        self.assertEqual(self.righe()[-1]["partenza"], "haiku")

    def test_input_rotto_esce_0_senza_scrivere_niente_di_strano(self) -> None:
        uscita = self.hook("regolista", None, grezzo="non è json")
        self.assertEqual(uscita.returncode, 0)
        self.assertEqual(uscita.stdout, "")

    def test_riepilogo(self) -> None:
        t = self.trascrizione(uso("a", "regolista"), risultato("a", "🔴"))
        self.hook("regolista", t)
        self.hook("regolista", None)
        conti = sm.riepilogo(self.registro)
        self.assertEqual(conti["regolista"]["chiamate"], 2)
        self.assertEqual(conti["regolista"]["salite"], 1)
        uscita = subprocess.run([sys.executable, str(SCRIPT), "--riepilogo", "--registro", str(self.registro)],
                                capture_output=True, text=True)
        self.assertIn("regolista", uscita.stdout)

    def test_agganciato_come_hook_prima_di_agent(self) -> None:
        impostazioni = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
        gruppi = [g for g in impostazioni["hooks"]["PreToolUse"] if g["matcher"] == "Agent"]
        if not gruppi:  # l'aggancio in .claude/settings.json lo approva il DM
            self.skipTest("scala_modelli non ancora agganciato in .claude/settings.json")
        self.assertEqual(len(gruppi), 1)
        comando = gruppi[0]["hooks"][0]
        self.assertIn('scala_modelli.py" --hook', comando["command"])
        self.assertLessEqual(comando["timeout"], 5)

    def test_registro_ignorato_da_git(self) -> None:
        esito = subprocess.run(["git", "check-ignore", "-q", ".claude/.scala-modelli.jsonl"], cwd=ROOT)
        self.assertEqual(esito.returncode, 0)



class TestScalaDoppia(TestScalaModelli):
    """Sforzo prima del modello, un gradino per errore di fila, giù al minimo dopo una riuscita."""

    def setUp(self) -> None:
        super().setUp()
        (self.agenti / "cartografo.md").write_text(
            "---\nname: cartografo\nmodel: haiku\neffort: low\n---\n", encoding="utf-8")

    def test_sali_sforzo_poi_modello(self) -> None:
        self.assertEqual(sm.sali("haiku", "low", 0), ("haiku", "low"))
        self.assertEqual(sm.sali("haiku", "low", 1), ("haiku", "medium"))
        self.assertEqual(sm.sali("haiku", "low", 2), ("haiku", "high"))
        self.assertEqual(sm.sali("haiku", "low", 3), ("sonnet", "high"))
        self.assertEqual(sm.sali("haiku", None, 2), ("opus", None))
        self.assertEqual(sm.sali("fable", "high", 5), ("fable", "high"))

    def test_due_errori_di_fila_due_gradini(self) -> None:
        t = self.trascrizione(uso("a", "cartografo"), risultato("a", "x", errore=True),
                              uso("b", "cartografo"), risultato("b", "🔴 rotto"))
        self.assertEqual(self.hook("cartografo", t).returncode, 0)
        r = self.righe()[-1]
        self.assertEqual((r["scelto"], r["sforzo_scelto"]), ("haiku", "high"))
        self.assertEqual(r["fallimenti_di_fila"], 2)
        self.assertEqual(r["esito_precedente"], "fallita")

    def test_riuscita_torna_al_minimo(self) -> None:
        t = self.trascrizione(uso("a", "cartografo"), risultato("a", "x", errore=True),
                              uso("b", "cartografo"), risultato("b", "fatto"))
        self.hook("cartografo", t)
        r = self.righe()[-1]
        self.assertEqual((r["scelto"], r["sforzo_scelto"]), ("haiku", "low"))
        self.assertEqual(r["fallimenti_di_fila"], 0)

    def test_registro_condiviso(self) -> None:
        cond = self.tmp / "consumi"
        self.assertEqual(sm.registro_predefinito({}, cond), sm.REGISTRO_LOCALE)
        cond.mkdir()
        self.assertEqual(sm.registro_predefinito({}, cond), cond / "scala-modelli.jsonl")
        self.assertEqual(sm.registro_predefinito({"SCALA_MODELLI_REGISTRO": "/x/y"}, cond), Path("/x/y"))

    def test_riepilogo_misura_il_miglioramento(self) -> None:
        righe = [
            {"sessione": "s", "agente": "a", "partenza": "haiku", "scelto": "haiku",
             "esito_precedente": None},
            {"sessione": "s", "agente": "a", "partenza": "haiku", "scelto": "sonnet",
             "esito_precedente": "fallita"},
            {"sessione": "s", "agente": "a", "partenza": "haiku", "scelto": "haiku",
             "esito_precedente": "riuscita"},
            {"sessione": "s", "agente": "b", "partenza": "haiku", "scelto": "sonnet",
             "esito_precedente": "fallita"},
            {"sessione": "s", "agente": "b", "partenza": "haiku", "scelto": "sonnet",
             "esito_precedente": "fallita"},
        ]
        self.registro.write_text("".join(json.dumps(r) + "\n" for r in righe), encoding="utf-8")
        c = sm.riepilogo(self.registro)
        self.assertEqual(c["a"]["ripresa_senza_salire"], 1)
        self.assertEqual(c["a"]["fallita_di_nuovo"], 0)
        self.assertEqual(c["b"]["fallita_di_nuovo"], 1)


class TestCoordinamento(unittest.TestCase):
    def test_conti(self) -> None:
        giri = [
            {"tipo": "giro", "ora": "2026-12-04T00:00:00+00:00", "trovate": ["k"], "pendenti": []},
            {"tipo": "eseguite", "giro": "2026-12-04T00:00:00+00:00",
             "ora": "2026-12-04T00:04:00+00:00", "chiavi": ["k"]},
            {"tipo": "giro", "ora": "2026-12-04T00:20:00+00:00", "trovate": ["j"], "pendenti": []},
            {"tipo": "giro", "ora": "2026-12-04T01:20:00+00:00", "trovate": [], "pendenti": ["j"]},
        ]
        c = sm.coordinamento(giri, [{"ora": "2026-12-04T00:30:00+00:00", "tipo": "card"}])
        self.assertEqual(c["giri"], 3)
        self.assertEqual(c["giri_saltati"], 2)
        self.assertEqual(c["pendenti"], 1)
        self.assertEqual(c["giri_non_segnati"], 1)
        self.assertEqual(c["minuti_alla_segnatura"], 4.0)
        self.assertEqual(c["errori_a_mano"], {"card": 1})
        self.assertEqual(c["errori"], 5)

    def test_taglio(self) -> None:
        giri = [{"tipo": "giro", "ora": "2026-12-04T00:00:00+00:00", "trovate": [], "pendenti": ["x"]},
                {"tipo": "giro", "ora": "2026-12-04T09:00:00+00:00", "trovate": [], "pendenti": []}]
        t = sm.coordinamento_tagliato(giri, [], sm._quando("2026-12-04T08:00:00Z"))
        self.assertEqual(t["prima"]["pendenti"], 1)
        self.assertEqual(t["dopo"]["pendenti"], 0)

    def test_cli_json(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "giri.jsonl"
            f.write_text('{"tipo":"giro","ora":"2026-12-04T00:00:00Z","trovate":[],"pendenti":[]}\n',
                         encoding="utf-8")
            out = subprocess.run([sys.executable, str(SCRIPT), "--coordinamento", str(f), "--json"],
                                 capture_output=True, text=True, timeout=30)
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertEqual(json.loads(out.stdout)["tutto"]["giri"], 1)


class TestCorrezioniVerificatore(unittest.TestCase):
    def test_rosso_a_zero_non_e_fallimento(self) -> None:
        self.assertFalse(sm.ha_rosso("tutto bene\n🔴 aperti: 0"))
        self.assertTrue(sm.ha_rosso("🔴 rotto\n🔴 aperti: 1"))
        self.assertTrue(sm.ha_rosso("🔴 aperti: 10"))

    def test_mount_che_solleva_ripiega_sul_locale(self) -> None:
        class Rotto(type(Path())):
            def is_dir(self) -> bool:  # type: ignore[override]
                raise PermissionError("EACCES")
        self.assertEqual(sm.registro_predefinito({}, Rotto("/x")), sm.REGISTRO_LOCALE)

    def test_hook_con_registro_non_scrivibile_esce_zero(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            muro = Path(d) / "file"
            muro.write_text("", encoding="utf-8")
            out = subprocess.run([sys.executable, str(SCRIPT), "--hook", "--registro",
                                  str(muro / "sotto" / "r.jsonl")],
                                 input='{"tool_input": {"subagent_type": "x"}}',
                                 capture_output=True, text=True, timeout=30)
            self.assertEqual(out.returncode, 0)
            self.assertEqual(out.stdout, "")

    def test_saltati_coerenti(self) -> None:
        def giri(minuti: int) -> list[dict]:
            return [{"tipo": "giro", "ora": "2026-12-04T00:00:00+00:00", "trovate": [], "pendenti": []},
                    {"tipo": "giro", "ora": f"2026-12-04T{minuti // 60:02d}:{minuti % 60:02d}:00+00:00",
                     "trovate": [], "pendenti": []}]
        self.assertEqual(sm.coordinamento(giri(25), [])["giri_saltati"], 0)
        self.assertEqual(sm.coordinamento(giri(50), [])["giri_saltati"], 1)
        self.assertEqual(sm.coordinamento(giri(70), [])["giri_saltati"], 2)

    def test_ultimo_giro_non_ancora_dovuto(self) -> None:
        g = [{"tipo": "giro", "ora": "2026-12-04T00:00:00+00:00", "trovate": ["k"], "pendenti": []}]
        self.assertEqual(sm.coordinamento(g, [])["giri_non_segnati"], 0)

    def test_opzioni_senza_coordinamento(self) -> None:
        out = subprocess.run([sys.executable, str(SCRIPT), "--riepilogo", "--json"],
                             capture_output=True, text=True, timeout=30)
        self.assertEqual(out.returncode, 2)

if __name__ == "__main__":
    unittest.main()
