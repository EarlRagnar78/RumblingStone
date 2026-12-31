"""R-311: il registro unico dei comandi (ADR-0193)."""
from __future__ import annotations

import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import dm  # noqa: E402
from dmcore import esecutore as e  # noqa: E402
from dmcore import registro as reg  # noqa: E402

AP = dm.costruisci_parser()
TOOLS = reg.tool_del_manifest()


def _voce(**kw):
    base = {"chiave": "prova", "tipo": "tool", "plugin": "nucleo", "riassunto": "x",
            "schema_ingresso": {"type": "object", "properties": {}},
            "schema_uscita": reg.SCHEMA_USCITA_BUSTA, "scrive": False}
    base.update(kw)
    return base


class TestCoincidenza(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = reg.costruisci(AP, TOOLS)

    def test_ogni_tool_e_ogni_comando_ha_una_voce(self):
        sub, _ = reg._sottoparser(AP)
        self.assertEqual(len(self.r), len(TOOLS) + len(sub))
        for t in TOOLS:
            self.assertIn(t["id"], self.r)
        for nome in sub:
            self.assertIn(f"dm {nome}", self.r)

    def test_il_registro_coincide_col_manifest_e_col_parser(self):
        esito = reg.verifica(self.r, AP, TOOLS)
        self.assertEqual(esito["errori"], [])

    def test_scrive_dei_tool_e_quello_del_manifest(self):
        for t in TOOLS:
            self.assertIs(self.r.get(t["id"])["scrive"], e._scrive(t), t["id"])

    def test_i_comandi_dichiarano_scrive_e_il_check_non_ha_avvisi(self):
        for v in self.r.voci():
            if v["tipo"] == "comando":
                self.assertIn(v["scrive"], (True, False), v["chiave"])
        esito = reg.verifica(self.r, AP, TOOLS)
        self.assertEqual((esito["errori"], esito["avvisi"]), ([], []))

    def test_un_sottocomando_che_inoltra_i_flag_lo_dichiara(self):
        self.assertTrue(self.r.get("dm asset")["schema_ingresso"].get("x-inoltra"))
        self.assertFalse(self.r.get("dm prep")["schema_ingresso"].get("x-inoltra", False))

    def test_lo_schema_dei_flag_di_un_comando_viene_dal_parser(self):
        prep = self.r.get("dm prep")["schema_ingresso"]["properties"]
        self.assertEqual(prep["el"]["type"], "integer")
        self.assertEqual(prep["refresh"]["type"], "boolean")

    def test_lo_schema_di_uscita_descrive_la_busta_vera(self):
        busta = e.esegui({"id": "x"}, [sys.executable, "-c", "pass"])
        self.assertLessEqual(set(reg.SCHEMA_USCITA_BUSTA["required"]), set(busta))
        self.assertLessEqual(set(busta), set(reg.SCHEMA_USCITA_BUSTA["properties"]))


class TestScostamenti(unittest.TestCase):
    def test_un_tool_nuovo_nel_manifest_non_nel_registro_e_un_errore(self):
        r = reg.costruisci(AP, TOOLS)
        nuovo = copy.deepcopy(TOOLS[0])
        nuovo["id"] = "tool_inventato"
        esito = reg.verifica(r, AP, [*TOOLS, nuovo])
        self.assertTrue(any("tool_inventato" in x for x in esito["errori"]))

    def test_una_voce_in_piu_nel_registro_e_un_errore(self):
        r = reg.costruisci(AP, TOOLS)
        r.aggiungi(_voce(chiave="orfana"))
        esito = reg.verifica(r, AP, TOOLS)
        self.assertTrue(any("orfana" in x for x in esito["errori"]))

    def test_uno_scrive_falsato_e_un_errore(self):
        r = reg.costruisci(AP, TOOLS)
        r.get(TOOLS[0]["id"])["scrive"] = not e._scrive(TOOLS[0])
        esito = reg.verifica(r, AP, TOOLS)
        self.assertTrue(any("«scrive»" in x for x in esito["errori"]))


class TestOstile(unittest.TestCase):
    def test_ostile_una_voce_doppia_e_rifiutata(self):
        r = reg.Registro()
        r.aggiungi(_voce())
        with self.assertRaisesRegex(reg.VoceNonValida, "già nel registro"):
            r.aggiungi(_voce(plugin="altro"))
        self.assertEqual(len(r), 1)

    def test_ostile_una_voce_senza_schema_e_rifiutata(self):
        r = reg.Registro()
        for cattiva in (_voce(schema_ingresso=None), _voce(schema_ingresso={}),
                        _voce(schema_uscita={"type": "object"}),
                        _voce(schema_uscita="busta")):
            with self.subTest(cattiva=str(cattiva)[:60]):
                with self.assertRaises(reg.VoceNonValida):
                    r.aggiungi(cattiva)
        senza = _voce()
        del senza["schema_ingresso"]
        with self.assertRaisesRegex(reg.VoceNonValida, "schema_ingresso"):
            r.aggiungi(senza)
        self.assertEqual(len(r), 0)

    def test_ostile_chiave_tipo_plugin_e_scrive_sbagliati_sono_rifiutati(self):
        r = reg.Registro()
        for cattiva in (_voce(chiave=""), _voce(chiave=5), _voce(tipo="magia"),
                        _voce(plugin=""), _voce(scrive="forse")):
            with self.subTest(cattiva=str(cattiva)[:60]):
                with self.assertRaises(reg.VoceNonValida):
                    r.aggiungi(cattiva)
        self.assertEqual(len(r), 0)


class TestRigaDiComando(unittest.TestCase):
    def _dm(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "scripts" / "dm.py"), "registro", *args],
                              capture_output=True, text=True, cwd=ROOT, timeout=120)

    def test_check_esce_0_sul_repo_com_e(self):
        r = self._dm("--check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("coincide col manifest", r.stdout)

    def test_json_e_solo_dati(self):
        dati = json.loads(self._dm("--json").stdout)
        self.assertEqual(dati["versione"], reg.VERSIONE_REGISTRO)
        self.assertEqual(len(dati["voci"]), len(TOOLS) + len(reg._sottoparser(AP)[0]))

    def test_json_con_check_dice_ok_e_i_conteggi(self):
        dati = json.loads(self._dm("--json", "--check").stdout)
        self.assertTrue(dati["ok"])
        self.assertEqual(dati["errori"], [])
        self.assertIsInstance(dati["n_voci"], int)


class TestSchemaDelleOpzioni(unittest.TestCase):
    def _schema(self):
        import argparse
        p = argparse.ArgumentParser(add_help=False)
        p.add_argument("--dato", action="append")
        p.add_argument("--vivo", action="store_true")
        p.add_argument("--n", type=int)
        return reg.schema_di_sottoparser(p)["properties"]

    def test_append_e_un_array_e_il_flag_resta_nello_schema(self):
        pr = self._schema()
        self.assertEqual(pr["dato"]["type"], "array")
        self.assertEqual(pr["dato"]["x-flag"], ["--dato"])
        self.assertEqual(pr["vivo"]["type"], "boolean")
        self.assertEqual(pr["n"]["type"], "integer")
