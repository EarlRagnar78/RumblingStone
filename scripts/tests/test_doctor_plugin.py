"""R-313: il verificatore di ogni plugin e `dm.py doctor` per plugin."""
from __future__ import annotations

import atexit
import io
import json
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import dm  # noqa: E402
from dmcore import doctor_plugin as dp  # noqa: E402
from dmcore import integrazioni as ig  # noqa: E402


def _radice(hook: str | None = None, attivo: bool = True) -> Path:
    t = Path(tempfile.mkdtemp())
    atexit.register(shutil.rmtree, t, ignore_errors=True)
    shutil.copytree(ROOT / "plugin-esempio", t / "plugin-esempio", ignore=shutil.ignore_patterns("__pycache__"))
    if hook is not None:
        (t / "plugin-esempio" / "plugin.py").write_text(hook, encoding="utf-8")
    (t / ig.FILE).write_text(f'[plugin.esempio]\nattivo = {"true" if attivo else "false"}\n'
                             'cartella = "plugin-esempio"\n', encoding="utf-8")
    return t


def _stati(rapporto: dict) -> dict[str, str]:
    return {c["controllo"]: c["stato"] for c in rapporto["plugin"]["esempio"]["controlli"]}


class TestSano(unittest.TestCase):
    def test_sano_il_plugin_di_esempio_passa_e_dichiara_i_controlli_saltati(self):
        r = dp.raccogli(_radice(
            "def dm_verifica():\n"
            "    return [{'controllo': 'esempio.ok', 'stato': 'ok', 'motivo': 'tutto a posto', 'luogo': ''},\n"
            "            {'controllo': 'esempio.rete', 'stato': 'saltato', 'motivo': 'serve la rete', 'luogo': ''}]\n"))
        self.assertTrue(r["ok"])
        st = _stati(r)
        self.assertEqual(st["esempio.ok"], "ok")
        self.assertEqual(st["esempio.rete"], "saltato")
        self.assertEqual(r["saltati"], 1)

    def test_sano_un_plugin_spento_non_esegue_il_codice_e_lo_dice(self):
        t = _radice("open(%r, 'w').write('x')\n" % "segno", attivo=False)
        r = dp.raccogli(t)
        self.assertEqual(_stati(r), {"esempio.acceso": "saltato"})
        self.assertFalse((Path("segno")).exists())

    def test_sano_senza_dm_verifica_il_controllo_e_saltato(self):
        r = dp.raccogli(_radice("X = 1\n"))
        self.assertEqual(_stati(r)["esempio.dm_verifica"], "saltato")
        self.assertTrue(r["ok"])


class TestGuasto(unittest.TestCase):
    def test_guasto_un_errore_dell_hook_ha_il_luogo_dichiarato(self):
        r = dp.raccogli(_radice(
            "def dm_verifica():\n"
            "    return [{'controllo': 'esempio.porta', 'stato': 'errore', 'motivo': 'porta 8188 occupata',"
            " 'luogo': 'comfyui:8188'}]\n"))
        self.assertFalse(r["ok"])
        c = r["plugin"]["esempio"]["controlli"][-1]
        self.assertEqual((c["stato"], c["luogo"]), ("errore", "comfyui:8188"))
        self.assertEqual(r["plugin"]["esempio"]["stato"], "errore")

    def test_guasto_un_hook_che_lancia_e_un_errore_del_plugin_non_un_crollo(self):
        r = dp.raccogli(_radice("def dm_verifica():\n    raise RuntimeError('boom')\n"))
        self.assertFalse(r["ok"])
        self.assertIn("RuntimeError", r["plugin"]["esempio"]["controlli"][-1]["motivo"])

    def test_guasto_plugin_toml_fuori_contratto_indica_file_e_riga(self):
        t = _radice()
        f = t / "plugin-esempio" / "plugin.toml"
        f.write_text(f.read_text(encoding="utf-8").replace('canale = "unstable"', 'canale = "boh"'), encoding="utf-8")
        r = dp.raccogli(t)
        errore = next(c for c in r["plugin"]["esempio"]["controlli"] if c["stato"] == "errore")
        self.assertRegex(errore["luogo"], r"^plugin-esempio/plugin\.toml:\d+$")
        self.assertFalse(r["ok"])

    def test_guasto_controlli_malformati_e_stato_inventato_sono_errori(self):
        r = dp.raccogli(_radice("def dm_verifica():\n    return [{'controllo': 'a'}, "
                                "{'controllo': 'b', 'stato': 'forse'}, 'testo']\n"))
        stati = [c["stato"] for c in r["plugin"]["esempio"]["controlli"] if c["stato"] != "ok"]
        self.assertEqual(stati.count("errore"), 3)

    def test_guasto_un_plugin_che_non_si_carica_o_non_elencato(self):
        t = _radice("raise ImportError('manca una dipendenza')\n")
        self.assertIn("manca una dipendenza", dp.raccogli(t)["plugin"]["esempio"]["controlli"][-1]["motivo"])
        r = dp.raccogli(t, solo="altro")
        self.assertFalse(r["ok"])
        (t / ig.FILE).write_text("[plugin\n", encoding="utf-8")
        self.assertFalse(dp.raccogli(t)["ok"])


class TestGuastoOstile(unittest.TestCase):
    def test_guasto_un_system_exit_nel_modulo_o_nell_hook_e_un_errore_del_plugin(self):
        for codice in ("raise SystemExit(0)\n", "def dm_verifica():\n    raise SystemExit(3)\n"):
            r = dp.raccogli(_radice(codice))
            self.assertFalse(r["ok"], codice)
            self.assertIn("SystemExit", r["plugin"]["esempio"]["controlli"][-1]["motivo"])

    def test_guasto_cio_che_il_plugin_stampa_non_rompe_il_json_ed_e_segnalato(self):
        t = _radice("print('rumore')\ndef dm_verifica():\n    print('altro')\n    return []\n")
        buf = io.StringIO()
        with redirect_stdout(buf):
            r = dp.raccogli(t)
        self.assertEqual(buf.getvalue(), "")
        self.assertEqual(r["plugin"]["esempio"]["stato"], "avviso")
        self.assertTrue(any("stampato" in c["motivo"] for c in r["plugin"]["esempio"]["controlli"]))

    def test_guasto_il_verdetto_del_doctor_viene_dopo_i_plugin_e_dice_l_errore(self):
        t = _radice("def dm_verifica():\n    return [{'controllo': 'x', 'stato': 'errore', 'motivo': 'm'}]\n")
        ig_root = ig.ROOT
        try:
            dp_raccogli = dp.raccogli
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = dm._doctor_testo(type("A", (), {"ci": True})(), [], dp_raccogli(t))
        finally:
            assert ig.ROOT == ig_root
        righe = buf.getvalue().splitlines()
        self.assertEqual(rc, 1)
        self.assertNotIn("[dm] doctor: tutto ok", righe)
        self.assertTrue(righe[-1].startswith("[dm] doctor: 1 errori di plugin"))

    def test_sano_un_plugin_con_soli_controlli_saltati_ha_stato_saltato(self):
        self.assertEqual(dp.raccogli(_radice(attivo=False))["plugin"]["esempio"]["stato"], "saltato")

    def test_json_le_chiavi_sono_le_stesse_anche_negli_errori_di_elenco(self):
        t = _radice()
        chiavi = set(dp.raccogli(t))
        self.assertEqual(set(dp.raccogli(t, solo="altro")), chiavi)
        (t / ig.FILE).write_text("[plugin\n", encoding="utf-8")
        self.assertEqual(set(dp.raccogli(t)), chiavi)


class TestContrattoDegliHook(unittest.TestCase):
    """R-309: nomi e firme degli hook si controllano con pluggy, non solo chiamando `dm_verifica`."""

    OK = ("def dm_verifica():\n"
          "    return [{'controllo': 'esempio.x', 'stato': 'ok', 'motivo': '', 'luogo': ''}]\n")

    def _errore_hook(self, codice: str) -> str:
        r = dp.raccogli(_radice(codice))
        self.assertFalse(r["ok"], codice)
        controlli = {c["controllo"]: c for c in r["plugin"]["esempio"]["controlli"]}
        self.assertEqual(controlli["esempio.hook"]["stato"], "errore")
        return controlli["esempio.hook"]["motivo"]

    def test_guasto_un_nome_di_hook_sbagliato_e_un_errore(self):
        self.assertIn("dm_verfica", self._errore_hook("def dm_verfica():\n    return []\n"))

    def test_guasto_un_nome_sbagliato_accanto_a_uno_giusto_e_un_errore(self):
        self.assertIn("dm_su_sessione_chiusaa",
                      self._errore_hook(self.OK + "def dm_su_sessione_chiusaa(esito):\n    pass\n"))

    def test_guasto_un_argomento_fuori_specifica_e_un_errore_anche_su_un_hook_non_chiamato(self):
        for hook in ("dm_su_sessione_chiusa(esito, extra)", "dm_su_spegnimento(extra)"):
            with self.subTest(hook=hook):
                self.assertIn("extra", self._errore_hook(self.OK + f"def {hook}:\n    pass\n"))


    def test_guasto_il_gestore_boccia_il_nome_sbagliato(self):
        with self.assertRaisesRegex(ig.pluggy.PluginValidationError, "dm_verfica"):
            ig.gestore(_radice("def dm_verfica():\n    return []\n"))


class TestJson(unittest.TestCase):
    def test_json_ha_la_forma_del_contratto(self):
        r = dp.raccogli(_radice("def dm_verifica():\n    return []\n"))
        self.assertEqual(set(r), {"versione", "ok", "errori", "avvisi", "saltati", "plugin"})
        self.assertEqual(r["versione"], 1)
        for p in r["plugin"].values():
            self.assertIn(p["stato"], ("ok", "avviso", "errore"))
            for c in p["controlli"]:
                self.assertEqual(set(c), set(dp.CAMPI))
                self.assertIn(c["stato"], dp.STATI)

    def test_json_doctor_del_repo_porta_la_sezione_plugin_e_il_filtro_per_nome(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            dm.main(["doctor", "--ci", "--json"])
        d = json.loads(buf.getvalue())
        self.assertIn("plugin", d)
        self.assertIn("esempio", d["plugin"])
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = dm.main(["doctor", "--plugin", "esempio", "--json"])
        self.assertEqual(rc, 0)
        self.assertEqual(list(json.loads(buf.getvalue())["plugin"]), ["esempio"])
        with redirect_stdout(io.StringIO()):
            self.assertEqual(dm.main(["doctor", "--plugin", "inesistente"]), 1)

    def test_json_il_testo_nomina_il_luogo(self):
        r = dp.raccogli(_radice("def dm_verifica():\n    return [{'controllo': 'x', 'stato': 'avviso', "
                                "'motivo': 'm', 'luogo': 'f.py:3'}]\n"))
        self.assertTrue(any("[f.py:3]" in riga for riga in dp.testo(r)))


if __name__ == "__main__":
    unittest.main()
