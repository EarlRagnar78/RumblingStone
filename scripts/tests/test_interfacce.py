"""R-315: MCP, REST e riga di comando nascono dal registro."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import dm  # noqa: E402
from dmcore import esecutore as e  # noqa: E402
from dmcore import interfacce as ifc  # noqa: E402
from dmcore import registro as reg  # noqa: E402

AP = dm.costruisci_parser()
R = reg.costruisci(AP)


def _voce_finta(chiave: str = "plugin_finto", scrive: bool = False) -> dict:
    return {"chiave": chiave, "tipo": "tool", "plugin": "finto", "riassunto": "Un comando di prova",
            "schema_ingresso": {"type": "object", "properties": {"x": {"type": "string"}}, "required": ["x"]},
            "schema_uscita": reg.SCHEMA_USCITA_BUSTA, "scrive": scrive, "esponibile_mcp": True}


class TestGenerazione(unittest.TestCase):
    def test_il_catalogo_mcp_generato_e_identico_a_quello_del_manifest(self):
        vivo = [e.descrittore(n, t) for n, t in sorted(e.carica().items())]
        self.assertEqual(ifc.catalogo_mcp(R), vivo)

    def test_openapi_ha_una_rotta_per_tool_esposto_con_busta_e_schema(self):
        doc = ifc.openapi(R)
        self.assertEqual(doc["openapi"], "3.1.0")
        self.assertEqual(sum(p.startswith("/v1/tool/") for p in doc["paths"]), len(ifc.catalogo_mcp(R)))
        self.assertEqual(set(ifc.PERCORSI_FISSI) - set(doc["paths"]), set())
        rotta = doc["paths"]["/v1/tool/state_apply"]["post"]
        self.assertIs(rotta["x-scrive"], True)
        self.assertIn("403", rotta["responses"])
        self.assertEqual(rotta["responses"]["200"]["content"]["application/json"]["schema"], reg.SCHEMA_USCITA_BUSTA)

    def test_openapi_json_nel_repo_e_quello_che_il_registro_genera(self):
        self.assertEqual((ROOT / "docs" / "tools" / "openapi.json").read_text(encoding="utf-8"),
                         ifc.openapi_testo(R))

    def test_il_server_mcp_elenca_i_tool_dal_registro(self):
        import mcp_server
        server = mcp_server.Server(e.carica())
        atteso = ifc.catalogo_mcp(ifc.registro_di_catalogo(e.visibile(e.carica(), False)))
        self.assertEqual(server.tools_list({})["tools"], atteso)

    def test_check_interfacce_da_riga_di_comando_esce_0(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "dm.py"), "registro", "--check-interfacce", "--json"],
                           capture_output=True, text=True, cwd=ROOT, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        dati = json.loads(r.stdout)
        self.assertTrue(dati["ok"])
        self.assertEqual(dati["mcp"], dati["rotte_tool"])


class TestVoceNuova(unittest.TestCase):
    def test_voce_nuova_compare_in_mcp_e_in_rest_senza_altro_codice(self):
        r = reg.costruisci(AP)
        prima = (len(ifc.catalogo_mcp(r)), len(ifc.openapi(r)["paths"]))
        r.aggiungi(_voce_finta())
        self.assertEqual((len(ifc.catalogo_mcp(r)), len(ifc.openapi(r)["paths"])), (prima[0] + 1, prima[1] + 1))
        mcp = next(d for d in ifc.catalogo_mcp(r) if d["name"] == "plugin_finto")
        self.assertEqual(mcp["inputSchema"]["required"], ["x"])
        self.assertTrue(mcp["annotations"]["readOnlyHint"])
        self.assertIn("/v1/tool/plugin_finto", ifc.openapi(r)["paths"])

    def test_voce_nuova_che_scrive_porta_l_avviso_e_il_403(self):
        r = reg.costruisci(AP)
        r.aggiungi(_voce_finta("plugin_che_scrive", scrive=True))
        mcp = next(d for d in ifc.catalogo_mcp(r) if d["name"] == "plugin_che_scrive")
        self.assertIn("--allow-write", mcp["description"])
        self.assertFalse(mcp["annotations"]["readOnlyHint"])
        self.assertIn("403", ifc.openapi(r)["paths"]["/v1/tool/plugin_che_scrive"]["post"]["responses"])

    def test_voce_nuova_non_esponibile_non_compare(self):
        r = reg.costruisci(AP)
        v = _voce_finta("interna")
        v["esponibile_mcp"] = False
        r.aggiungi(v)
        self.assertNotIn("interna", [d["name"] for d in ifc.catalogo_mcp(r)])


class TestDisallineamento(unittest.TestCase):
    def test_il_check_boccia_un_openapi_vecchio_o_mancante(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "openapi.json"
            self.assertTrue(any("manca" in x for x in ifc.controlla(R, AP, f)))
            f.write_text("{}\n", encoding="utf-8")
            errori = ifc.controlla(R, AP, f)
            self.assertTrue(any("non coincide col registro" in x for x in errori), errori)

    def test_il_check_boccia_un_tool_del_nucleo_che_il_manifest_non_ha(self):
        r = reg.costruisci(AP)
        r.aggiungi({**_voce_finta("tool_solo_nel_registro"), "plugin": reg.PLUGIN_NUCLEO})
        errori = ifc.controlla(r, AP)
        self.assertTrue(any("catalogo MCP" in x and "tool_solo_nel_registro" in x for x in errori), errori)

    def test_un_tool_di_plugin_non_rompe_il_confronto_col_manifest(self):
        r = reg.costruisci(AP)
        r.aggiungi(_voce_finta("tool_di_plugin"))
        errori = ifc.controlla(r, AP)
        self.assertFalse(any("catalogo MCP" in x for x in errori), errori)

    def test_nome_mcp_di_voce_di_plugin_senza_campi_nuovi_e_ripulito(self):
        n = ifc.nome_mcp(_voce_finta("mappe/rende.oggetti:è-x y"))
        self.assertRegex(n, r"^[A-Za-z0-9_]{1,64}$")
        self.assertLessEqual(len(ifc.nome_mcp(_voce_finta("a" * 200))), 64)

    def test_due_voci_con_lo_stesso_nome_mcp_sono_un_errore(self):
        r = reg.costruisci(AP)
        r.aggiungi(_voce_finta("a/b"))
        r.aggiungi(_voce_finta("a_b"))
        self.assertTrue(any("stesso nome MCP" in x for x in ifc.controlla(r, AP)))
        with self.assertRaises(reg.VoceNonValida):
            ifc.openapi(r)

    def test_emit_openapi_non_parte_in_sola_lettura(self):
        for argv in (["--sola-lettura", "registro", "--emit-openapi"],
                     ["registro", "--emit-openapi", "--sola-lettura"],
                     ["registro", "--emit-openapi", "--check"]):
            self.assertEqual(dm.main(argv), 2, argv)

    def test_il_check_boccia_un_sottocomando_senza_voce(self):
        r = reg.Registro()
        for v in R.voci():
            if v["chiave"] != "dm doctor":
                r.aggiungi(v)
        errori = ifc.controlla(r, AP)
        self.assertTrue(any("sottocomandi di dm.py" in x and "doctor" in x for x in errori), errori)


if __name__ == "__main__":
    unittest.main()
