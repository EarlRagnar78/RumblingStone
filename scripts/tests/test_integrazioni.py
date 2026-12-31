"""R-236: integrazioni.toml, il caricatore di plugin e gli hook pluggy."""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import shutil
import sys
import tempfile
import tomllib
import unittest
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import dm  # noqa: E402
import mcp_server  # noqa: E402
from dmcore import esecutore as e  # noqa: E402
from dmcore import integrazioni as ig  # noqa: E402
from dmcore import registro as reg  # noqa: E402

VENDOR = ROOT / "scripts" / "dmcore" / "_vendor"


def _radice(attivo: bool = False, extra: str = "") -> Path:
    """Una radice finta con integrazioni.toml e una copia del plugin di esempio."""
    t = Path(tempfile.mkdtemp())
    shutil.copytree(ROOT / "plugin-esempio", t / "plugin-esempio", ignore=shutil.ignore_patterns("__pycache__"))
    (t / ig.FILE).write_text(
        f'[plugin.esempio]\nattivo = {"true" if attivo else "false"}  # interruttore\n'
        f'cartella = "plugin-esempio"\n{extra}', encoding="utf-8")
    return t


class TestLibrerie(unittest.TestCase):
    def test_librerie_pluggy_e_fissato_con_sha256_per_file(self):
        dati = tomllib.loads((VENDOR / "LIBRERIE.toml").read_text(encoding="utf-8"))
        voce = dati["pluggy"]
        self.assertEqual(voce["versione"], "1.6.0")
        self.assertEqual(voce["licenza"], "MIT")
        self.assertTrue((VENDOR / voce["file_licenza"]).is_file())
        self.assertGreaterEqual(len(voce["file"]), 8)
        for rel, sha in voce["file"].items():
            f = VENDOR / rel
            self.assertTrue(f.is_file(), rel)
            self.assertEqual(hashlib.sha256(f.read_bytes()).hexdigest(), sha, f"{rel} non è quello fissato")

    def test_librerie_ogni_file_di_pluggy_e_elencato(self):
        voce = tomllib.loads((VENDOR / "LIBRERIE.toml").read_text(encoding="utf-8"))["pluggy"]
        veri = {f"pluggy/{p.name}" for p in (VENDOR / "pluggy").iterdir() if p.is_file()}
        self.assertEqual(veri, set(voce["file"]))


class TestElenco(unittest.TestCase):
    def test_il_file_del_repo_rispetta_lo_schema(self):
        self.assertEqual(ig.controlla(ROOT), [])

    def test_chiave_sconosciuta_tipo_sbagliato_e_cartella_mancante_hanno_la_riga(self):
        r = _radice(extra='colore = "blu"\n')
        d = ig.controlla(r)
        self.assertTrue(any("sconosciuta" in x["messaggio"] and x["riga"] == 4 for x in d), d)
        (r / ig.FILE).write_text('[plugin.esempio]\nattivo = "si"\ncartella = "plugin-esempio"\n', encoding="utf-8")
        self.assertTrue(any("boolean" in x["messaggio"] and x["riga"] == 2 for x in ig.controlla(r)))
        (r / ig.FILE).write_text('[plugin.esempio]\nattivo = true\ncartella = "plugins/non-c-e"\n', encoding="utf-8")
        self.assertTrue(any("non c'è" in x["messaggio"] for x in ig.controlla(r)))

    def test_il_nome_in_elenco_deve_essere_quello_del_plugin_toml(self):
        r = _radice()
        (r / ig.FILE).write_text('[plugin.altro]\nattivo = false\ncartella = "plugin-esempio"\n', encoding="utf-8")
        self.assertTrue(any("non «altro»" in x["messaggio"] for x in ig.controlla(r)))


class TestOstile(unittest.TestCase):
    def test_ostile_un_percorso_fuori_dalle_cartelle_ammesse_non_si_carica(self):
        r = _radice(attivo=True)
        for cart in ("..", "../fuori", "/etc", "Bestiario", "scripts/dmcore", "plugin-esempio/../scripts"):
            with self.assertRaises(ig.ErroreCaricamento, msg=cart):
                ig.cartella_del_plugin(r, cart)

    def test_ostile_il_modulo_fuori_dalla_cartella_o_collegamento_non_si_carica(self):
        r = _radice(attivo=True)
        (r / "fuori.py").write_text("RISULTATO = 'caricato'\n", encoding="utf-8")
        p = r / "plugin-esempio"
        toml = (p / "plugin.toml").read_text(encoding="utf-8")
        (p / "plugin.toml").write_text(toml.replace('modulo = "plugin.py"', 'modulo = "../fuori.py"'),
                                       encoding="utf-8")
        with self.assertRaises(ig.ErroreCaricamento):
            ig.carica_modulo(r, "esempio", ig.leggi(r)["esempio"])
        (p / "plugin.toml").write_text(toml, encoding="utf-8")
        (p / "plugin.py").unlink()
        (p / "plugin.py").symlink_to(r / "fuori.py")
        with self.assertRaises(ig.ErroreCaricamento):
            ig.carica_modulo(r, "esempio", ig.leggi(r)["esempio"])

    def test_ostile_un_plugin_spento_o_non_in_elenco_non_esegue_codice(self):
        r = _radice(attivo=False)
        (r / "plugin-esempio" / "plugin.py").write_text(
            f"open({str(r / 'segno')!r}, 'w').write('eseguito')\n", encoding="utf-8")
        ig.gestore(r)
        self.assertFalse((r / "segno").exists())
        with self.assertRaises(ig.ErroreCaricamento):
            ig.carica_modulo(r, "esempio", ig.leggi(r)["esempio"])
        # un plugin con cartella ma senza voce in elenco non si trova nemmeno
        (r / ig.FILE).write_text("[plugin]\n", encoding="utf-8")
        ig.gestore(r)
        self.assertFalse((r / "segno").exists())

    def test_ostile_il_modulo_ha_un_nome_proprio_e_non_sostituisce_un_modulo_vero(self):
        r = _radice(attivo=True)
        (r / "plugin-esempio" / "plugin.py").write_text("import os\nX = 1\n", encoding="utf-8")
        prima = {k: sys.modules.get(k) for k in ("os", "json", "dm", "dmcore")}
        ig.gestore(r)
        self.assertEqual({k: sys.modules.get(k) for k in prima}, prima)
        self.assertIn("dm_plugin_esempio", sys.modules)
        sys.modules.pop("dm_plugin_esempio", None)

    def test_ostile_attivo_con_un_tipo_sbagliato_non_accende_niente(self):
        r = _radice()
        (r / "plugin-esempio" / "plugin.py").write_text(
            f"open({str(r / 'segno')!r}, 'w').write('eseguito')\n", encoding="utf-8")
        for valore in ('"no"', '"false"', "1", "[]"):
            (r / ig.FILE).write_text(f'[plugin.esempio]\nattivo = {valore}\ncartella = "plugin-esempio"\n',
                                     encoding="utf-8")
            ig.gestore(r)
            self.assertEqual(ig.voci_di_plugin(r), [], valore)
            with self.assertRaises(ig.ErroreCaricamento):
                ig.carica_modulo(r, "esempio", ig.leggi(r)["esempio"])
            self.assertFalse((r / "segno").exists(), valore)
            self.assertTrue(ig.controlla(r), valore)

    def test_ostile_il_nome_riservato_nucleo_e_la_cartella_fuori_formato_si_rifiutano(self):
        r = _radice()
        (r / ig.FILE).write_text('[plugin.nucleo]\nattivo = false\ncartella = "plugin-esempio"\n', encoding="utf-8")
        self.assertTrue(any("nucleo" in x["messaggio"] for x in ig.controlla(r)))
        for cart in ("plugins/./ev", "plugins//ev", "plugins/ev/", "plugins/évè", "plugins/a/b"):
            with self.assertRaises(ig.ErroreCaricamento, msg=cart):
                ig.cartella_del_plugin(r, cart)

    def test_ostile_un_modulo_che_lancia_un_errore_diventa_un_errore_di_caricamento(self):
        r = _radice(attivo=True)
        (r / "plugin-esempio" / "plugin.py").write_text("raise RuntimeError('rotto')\n", encoding="utf-8")
        with self.assertRaises(ig.ErroreCaricamento):
            ig.gestore(r)
        self.assertNotIn("dm_plugin_esempio", sys.modules)

    def test_ostile_un_modulo_con_dataclass_e_annotazioni_rinviate_si_carica(self):
        r = _radice(attivo=True)
        (r / "plugin-esempio" / "plugin.py").write_text(
            "from __future__ import annotations\nfrom dataclasses import dataclass\n"
            "@dataclass\nclass D:\n    x: int = 1\n", encoding="utf-8")
        ig.gestore(r)
        sys.modules.pop("dm_plugin_esempio", None)


class TestAbilita(unittest.TestCase):
    def test_abilita_e_disabilita_mettono_e_tolgono_i_comandi_dal_registro(self):
        r = _radice(attivo=False)
        ap = dm.costruisci_parser()
        spento = reg.costruisci(ap, voci_plugin=ig.voci_di_plugin(r))
        self.assertNotIn("esempio/saluta", spento)
        ig.imposta(r, "esempio", True)
        acceso = reg.costruisci(ap, voci_plugin=ig.voci_di_plugin(r))
        self.assertIn("esempio/saluta", acceso)
        self.assertEqual(acceso.get("esempio/saluta")["plugin"], "esempio")
        ig.imposta(r, "esempio", False)
        self.assertNotIn("esempio/saluta", reg.costruisci(ap, voci_plugin=ig.voci_di_plugin(r)))

    def test_abilita_lascia_commenti_e_resto_del_file(self):
        r = _radice(attivo=False)
        ig.imposta(r, "esempio", True)
        testo = (r / ig.FILE).read_text(encoding="utf-8")
        self.assertIn("attivo = true  # interruttore", testo)
        self.assertEqual(ig.controlla(r), [])
        with self.assertRaises(ig.ErroreCaricamento):
            ig.imposta(r, "inesistente", True)

    def test_abilita_scrittura_atomica_crlf_e_file_non_valido(self):
        r = _radice(attivo=False)
        f = r / ig.FILE
        f.write_bytes(f.read_bytes().replace(b"\n", b"\r\n"))
        ig.imposta(r, "esempio", True)
        self.assertIn(b"attivo = true  # interruttore\r\n", f.read_bytes())
        self.assertEqual([p.name for p in r.iterdir() if p.name.startswith(".integrazioni-")], [])
        f.write_text("[plugin.esempio]\nattivo = true\ncartella = \"fuori\"\n", encoding="utf-8")
        with self.assertRaises(ig.ErroreCaricamento):
            ig.imposta(r, "esempio", False)
        self.assertIn("attivo = true", f.read_text(encoding="utf-8"))
        f.write_text("[plugin.esempio]\ncartella = \"plugin-esempio\"\n", encoding="utf-8")
        with self.assertRaises(ig.ErroreCaricamento):
            ig.imposta(r, "esempio", True)
        f.unlink()
        with self.assertRaises(ig.ErroreCaricamento):
            ig.imposta(r, "esempio", True)

    def test_abilita_non_parte_in_sola_lettura(self):
        self.assertEqual(dm.main(["--sola-lettura", "integrazioni", "abilita", "esempio"]), 2)
        self.assertEqual(dm.main(["integrazioni", "abilita", "esempio", "--sola-lettura"]), 2)

    def test_abilita_gli_hook_di_un_plugin_acceso_rispondono(self):
        r = _radice(attivo=True)
        esiti = ig.gestore(r).hook.dm_verifica()
        self.assertEqual(len(esiti), 1)
        self.assertEqual(esiti[0][0]["controllo"], "esempio.sempre_ok")
        self.assertEqual(ig.gestore(_radice(attivo=False)).hook.dm_verifica(), [])


class TestHook(unittest.TestCase):
    """pluggy portato in _vendor fa quello che ci serve: più plugin, wrapper, errore di un hook."""

    def _gestore(self):
        pm = ig.pluggy.PluginManager("dm")
        pm.add_hookspecs(ig.Specifiche)
        return pm

    def test_hook_piu_plugin_rispondono_in_ordine_e_un_wrapper_vede_l_esito(self):
        visti = []

        class A:
            @ig.hookimpl
            def dm_verifica(self):
                return ["a"]

        class B:
            @ig.hookimpl(tryfirst=True)
            def dm_verifica(self):
                return ["b"]

        class W:
            @ig.hookimpl(wrapper=True)
            def dm_verifica(self):
                esito = yield
                visti.append(list(esito))
                return esito

        pm = self._gestore()
        for n, o in (("a", A()), ("b", B()), ("w", W())):
            pm.register(o, name=n)
        self.assertEqual(pm.hook.dm_verifica(), [["b"], ["a"]])
        self.assertEqual(visti, [[["b"], ["a"]]])

    def test_hook_un_errore_in_un_plugin_arriva_a_chi_chiama(self):
        class Rotto:
            @ig.hookimpl
            def dm_su_sessione_chiusa(self, esito):
                raise RuntimeError("plugin rotto")

        pm = self._gestore()
        pm.register(Rotto(), name="rotto")
        with self.assertRaises(RuntimeError):
            pm.hook.dm_su_sessione_chiusa(esito={})

    def test_hook_un_argomento_che_la_specifica_non_ha_e_rifiutato(self):
        class Sbagliato:
            @ig.hookimpl
            def dm_registra(self, inesistente):
                return None

        pm = self._gestore()
        with self.assertRaises(ig.pluggy.PluginValidationError):
            pm.register(Sbagliato(), name="sbagliato")
            pm.check_pending()


class TestRiga(unittest.TestCase):
    def test_il_comando_del_repo_esce_0(self):
        self.assertEqual(dm.main(["integrazioni", "--check"]), 0)
        self.assertEqual(dm.main(["integrazioni"]), 0)


class TestCommentiConEsempio(unittest.TestCase):
    """R-318: ogni chiave di integrazioni.toml ha un commento con un esempio."""

    def test_commenti_il_file_del_repo_spiega_ogni_chiave(self):
        self.assertEqual(ig.controlla_commenti(ROOT), [])
        self.assertEqual(ig.chiavi_dello_schema(), ["attivo", "cartella"])

    def test_commenti_una_chiave_senza_esempio_esce_con_il_suo_nome(self):
        r = _radice()
        testo = (r / ig.FILE).read_text(encoding="utf-8")
        self.assertEqual([d["percorso"] for d in ig.controlla_commenti(r)], ["attivo", "cartella"])
        (r / ig.FILE).write_text("# Esempio: attivo = true\n" + testo, encoding="utf-8")
        difetti = ig.controlla_commenti(r)
        self.assertEqual([d["percorso"] for d in difetti], ["cartella"])
        self.assertIn("«cartella»", difetti[0]["messaggio"])

    def test_commenti_un_esempio_che_non_e_un_assegnamento_non_vale(self):
        r = _radice()
        (r / ig.FILE).write_text("# Esempio: attivo\n# Esempio: cartella = \n", encoding="utf-8")
        self.assertEqual(len(ig.controlla_commenti(r)), 2)

    def test_commenti_da_riga_di_comando_esce_0_e_1(self):
        self.assertEqual(dm.main(["integrazioni", "--check-commenti"]), 0)


if __name__ == "__main__":
    unittest.main()


class TestSpegniERiaccendi(unittest.TestCase):
    """Spegnere e riaccendere un plugin riporta il registro com'era (R-317, domanda di Jfs del 22/12)."""

    def test_spegni_e_riaccendi_riporta_il_registro_identico(self):
        r = _radice(attivo=True)
        ap = dm.costruisci_parser()
        prima = reg.costruisci(ap, voci_plugin=ig.voci_di_plugin(r)).voci()
        testo_toml = (r / "plugin-esempio" / "plugin.toml").read_text(encoding="utf-8")
        ig.imposta(r, "esempio", False)
        ig.imposta(r, "esempio", True)
        dopo = reg.costruisci(ap, voci_plugin=ig.voci_di_plugin(r)).voci()
        self.assertEqual(prima, dopo)
        self.assertEqual(testo_toml, (r / "plugin-esempio" / "plugin.toml").read_text(encoding="utf-8"))

    def test_spegni_chiama_l_hook_di_spegnimento_e_un_guasto_non_ferma_l_interruttore(self):
        r = _radice(attivo=True)
        py = r / "plugin-esempio" / "plugin.py"
        py.write_text(py.read_text(encoding="utf-8") + "\n\ndef dm_su_spegnimento():\n    raise RuntimeError('boom')\n"
                      "\n\ndef dm_su_accensione():\n    pass\n", encoding="utf-8")
        avviso = ig.al_cambio_di_stato(r, "esempio", "dm_su_spegnimento")
        self.assertIn("boom", avviso)
        ig.imposta(r, "esempio", False)
        self.assertFalse(ig.acceso(ig.leggi(r)["esempio"]))
        self.assertIsNone(ig.al_cambio_di_stato(r, "esempio", "dm_su_accensione"))   # spento: niente

    def test_strumenti_spenti_escono_dal_registro_e_dal_catalogo(self):
        ap = dm.costruisci_parser()
        con = reg.costruisci(ap, appartenenza={"sistemi": ("immagini", True)})
        senza = reg.costruisci(ap, appartenenza={"sistemi": ("immagini", False)})
        self.assertEqual(con.get("sistemi")["plugin"], "immagini")
        self.assertNotIn("sistemi", senza)
        self.assertEqual(len(con) - len(senza), 1)


class TestDivisioneInPlugin(unittest.TestCase):
    """Il criterio con cui i tool stanno in un plugin si verifica (R-317, domanda di Jfs del 22/12)."""

    @staticmethod
    def _radice_con_tool(strumenti: list[str], importa: dict[str, str] | None = None,
                         rete: dict[str, bool] | None = None) -> Path:
        t = Path(tempfile.mkdtemp())
        (t / "scripts").mkdir()
        (t / "plugins" / "p").mkdir(parents=True)
        tools = []
        for n in ("a", "b", "c"):
            corpo = f"import {importa[n]}\n" if importa and n in importa else "pass\n"
            (t / "scripts" / f"{n}.py").write_text(corpo, encoding="utf-8")
            tools.append({"id": n, "path": f"scripts/{n}.py", "external_bins": [],
                          "side_effects": {"network": bool((rete or {}).get(n, True))}})
        (t / "scripts" / "tools.manifest.json").write_text(json.dumps({"tools": tools}), encoding="utf-8")
        elenco = ", ".join(f'"{x}"' for x in strumenti)
        (t / "plugins" / "p" / "plugin.toml").write_text(
            'nome = "p"\nversione = "0.1.0"\ndescrizione = "Plugin di prova per il criterio."\n'
            f'canale = "unstable"\nmodulo = "plugin.py"\nstrumenti = [{elenco}]\n', encoding="utf-8")
        (t / "plugins" / "p" / "plugin.py").write_text("", encoding="utf-8")
        (t / ig.FILE).write_text('[plugin.p]\nattivo = true\ncartella = "plugins/p"\n', encoding="utf-8")
        return t

    def test_un_plugin_coerente_non_ha_errori_e_i_candidati_sono_i_tool_con_la_stessa_ragione(self):
        r = ig.controlla_divisione(self._radice_con_tool(["a", "b"]))
        self.assertEqual(r["errori"], [])
        self.assertEqual(r["candidati"], ["c"])

    def test_un_tool_importato_da_fuori_dal_plugin_e_un_errore(self):
        r = ig.controlla_divisione(self._radice_con_tool(["a"], importa={"c": "a"}))
        self.assertTrue(any("«c» importa «a»" in e and "si rompe" in e for e in r["errori"]), r)

    def test_un_tool_senza_ragione_per_stare_nel_plugin_e_un_errore(self):
        r = ig.controlla_divisione(self._radice_con_tool(["a", "b"], rete={"b": False}))
        self.assertTrue(any("«b» non usa la rete" in e for e in r["errori"]), r)

    def test_un_tool_che_non_c_e_nel_manifest_e_un_errore(self):
        r = ig.controlla_divisione(self._radice_con_tool(["a", "fantasma"]))
        self.assertTrue(any("«fantasma»" in e and "non è nel manifest" in e for e in r["errori"]), r)

    def test_il_repo_rispetta_il_criterio(self):
        self.assertEqual(ig.controlla_divisione()["errori"], [])


HOMEBREWERY = {"setup": ("homebrewery_setup", "setup.sh"), "start": ("homebrewery_start", "start.sh"),
               "docker": ("homebrewery_docker", "setup-docker.sh"),
               "docker-stop": ("homebrewery_docker_stop", "stop-docker.sh")}


class TestPluginHomebrewery(unittest.TestCase):
    """Il secondo pilota di R-236: gli script di Homebrewery sono tool di un plugin."""

    def test_i_quattro_tool_sono_del_plugin_acceso_e_scrivono(self):
        appartenenza = ig.appartenenza()
        r = reg.costruisci(dm.costruisci_parser())
        for tool, script in HOMEBREWERY.values():
            self.assertEqual(appartenenza.get(tool), ("homebrewery", True), tool)
            voce = r.get(tool)
            self.assertEqual((voce["plugin"], voce["scrive"]), ("homebrewery", True), tool)

    def test_disabilita_e_abilita_homebrewery_toglie_e_rimette_i_tool(self):
        t = Path(tempfile.mkdtemp())
        shutil.copy(ROOT / ig.FILE, t / ig.FILE)
        shutil.copytree(ROOT / "plugins", t / "plugins", ignore=shutil.ignore_patterns("__pycache__"))
        ids = {tool for tool, _ in HOMEBREWERY.values()}
        ap = dm.costruisci_parser()
        for acceso in (False, True):
            ig.imposta(t, "homebrewery", acceso)
            self.assertEqual(ids & ig.tool_spenti(t), set() if acceso else ids)
            r = reg.costruisci(ap, appartenenza=ig.appartenenza(t))
            self.assertEqual({i for i in ids if i in r}, ids if acceso else set())

    def test_i_tool_toccano_la_macchina_e_non_sono_nel_catalogo_anche_a_plugin_acceso(self):
        """`side_effects.system`: MCP e API non li lanciano mai, nemmeno con --allow-write."""
        ids = {tool for tool, _ in HOMEBREWERY.values()}
        per_id = {t["id"]: t for t in reg.tool_del_manifest()}
        for i in ids:
            self.assertIs(per_id[i]["side_effects"].get("system"), True, i)
        self.assertFalse(ids & set(e.carica()))
        r = reg.costruisci(dm.costruisci_parser())
        for i in ids:
            self.assertFalse(r.get(i)["esponibile_mcp"], i)

    def test_mcp_rifiuta_anche_con_allow_write_e_non_lancia_niente(self):
        server = mcp_server.Server(e.carica(), scrittura=True, timeout=5)
        with mock.patch.object(e.subprocess, "run") as run:
            for tool, _ in HOMEBREWERY.values():
                r = server.gestisci({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                     "params": {"name": tool, "arguments": {}}})
                self.assertIn("tool sconosciuto", r["error"]["message"], tool)
            # la via indiretta: il tool `dm` non accetta l'azione che `hype` chiede
            busta = e.chiama(e.carica(), "dm", {"comando": "hype", "action": "docker"}, scrittura=True)
            self.assertEqual(busta["errore"], "rifiuto")
        run.assert_not_called()

    def test_dm_hype_acceso_lancia_lo_stesso_comando_di_prima(self):
        for azione, (_, script) in HOMEBREWERY.items():
            with mock.patch.object(dm.subprocess, "call", return_value=0) as call, \
                    contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(dm.main(["hype", azione, "--extra"]), 0)
            call.assert_called_once_with(["bash", str(dm.SCRIPTS / "homebrew-local" / script), "--extra"],
                                         cwd=dm.REPO)

    def test_dm_hype_spento_non_lancia_niente_e_dice_come_riaccendere(self):
        spento = {tool: ("homebrewery", False) for tool, _ in HOMEBREWERY.values()}
        for azione in HOMEBREWERY:
            err = io.StringIO()
            with mock.patch.object(ig, "appartenenza", return_value=spento), \
                    mock.patch.object(dm.subprocess, "call") as call, contextlib.redirect_stderr(err):
                self.assertEqual(dm.main(["hype", azione]), 2)
            call.assert_not_called()
            self.assertIn("«homebrewery» è spento", err.getvalue())
            self.assertIn("dm.py integrazioni abilita homebrewery", err.getvalue())

    def test_dm_hype_in_sola_lettura_e_rifiutato(self):
        with mock.patch.object(dm.subprocess, "call") as call, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(dm.main(["--sola-lettura", "hype", "docker-stop"]), 2)
        call.assert_not_called()
