"""R-312: il contratto di plugin.toml, lo schema, l'esempio e il validatore."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from dmcore import plugin_manifest as pm  # noqa: E402

ESEMPIO = ROOT / "plugin-esempio"
BUONO = (ESEMPIO / "plugin.toml").read_text(encoding="utf-8")


def _dm(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ROOT / "scripts" / "dm.py"), "plugin", *args],
                          capture_output=True, text=True, cwd=ROOT, timeout=120)


class TestSchemaEsempio(unittest.TestCase):
    def test_lo_schema_e_json_con_le_chiavi_del_contratto(self):
        s = pm.schema()
        self.assertEqual(s["type"], "object")
        for k in ("nome", "versione", "canale", "modulo"):
            self.assertIn(k, s["required"])

    def test_il_plugin_di_esempio_passa_il_validatore(self):
        self.assertEqual(pm.controlla(ESEMPIO), [])

    def test_l_esempio_spiega_ogni_chiave_dello_schema(self):
        dati = tomllib.loads(BUONO)
        for k in pm.schema()["properties"]:
            self.assertIn(k, dati, f"l'esempio non mostra «{k}»")
        righe = BUONO.splitlines()
        for i, r in enumerate(righe):
            if r.startswith(("[comandi.", "[[dipendenze_esterne")) or (
                    r and r[0].isalpha() and " = " in r and not righe[i - 1].startswith("[")
                    and not righe[i - 1][:1].isalpha()):
                prima = [x for x in righe[:i] if x.strip()][-1]
                self.assertTrue(prima.startswith("#"), f"riga {i + 1} senza commento sopra: {r}")

    def test_lo_schema_usa_solo_le_parole_che_il_validatore_conosce(self):
        note = {"$schema", "$id", "title", "description", "type", "required", "properties",
                "additionalProperties", "enum", "pattern", "items", "minLength",
                "minProperties", "propertyNames"}

        def giro(nodo):
            if isinstance(nodo, dict):
                for k, v in nodo.items():
                    if k in ("properties",):
                        for sub in v.values():
                            giro(sub)
                    else:
                        self.assertIn(k, note, f"parola dello schema non supportata: {k}")
                        if k in ("items", "additionalProperties", "propertyNames") and isinstance(v, dict):
                            giro(v)
                        if k == "type":
                            self.assertIsInstance(v, str)
        giro(pm.schema())

    def test_cli_schema_e_check(self):
        self.assertEqual(json.loads(_dm("--schema").stdout)["title"], pm.schema()["title"])
        r = _dm("--check", "plugin-esempio")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        dati = json.loads(_dm("--check", "plugin-esempio", "--json").stdout)
        self.assertTrue(dati["ok"])


class TestOstile(unittest.TestCase):
    def _difetti(self, testo: str) -> list[dict]:
        return pm.controlla_testo(testo, "x/plugin.toml")

    def test_ostile_una_chiave_sconosciuta_e_rifiutata_con_la_riga(self):
        d = self._difetti(BUONO.replace('versione = "0.1.0"', 'versione = "0.1.0"\ncolore = "blu"'))
        riga = BUONO.splitlines().index('versione = "0.1.0"') + 2
        self.assertIn((riga, "chiave sconosciuta «colore»"), [(x["riga"], x["messaggio"]) for x in d])
        self.assertEqual({x["file"] for x in d}, {"x/plugin.toml"})

    def test_ostile_un_tipo_sbagliato_e_rifiutato_con_la_riga(self):
        d = self._difetti(BUONO.replace("scrive = false", 'scrive = "no"'))
        riga = BUONO.splitlines().index("scrive = false") + 1
        self.assertEqual([(x["riga"], x["percorso"]) for x in d], [(riga, "comandi.saluta.scrive")])

    def test_ostile_valori_fuori_formato_o_fuori_elenco(self):
        d = self._difetti(BUONO.replace('canale = "unstable"', 'canale = "beta"')
                          .replace('versione = "0.1.0"', 'versione = "1.0"')
                          .replace('nome = "esempio"', 'nome = "Esempio"'))
        self.assertEqual(sorted(x["percorso"] for x in d), ["canale", "nome", "versione"])

    def test_ostile_chiavi_mancanti_e_comando_senza_scrive(self):
        d = self._difetti(BUONO.replace("scrive = false\n", ""))
        self.assertTrue(any("manca la chiave obbligatoria «scrive»" in x["messaggio"] for x in d))
        d = self._difetti("nome = \"solo_questo\"\n")
        mancanti = {x["messaggio"].split("«")[1].rstrip("»") for x in d if "manca" in x["messaggio"]}
        self.assertEqual(mancanti, {"versione", "descrizione", "canale", "modulo"})
        self.assertTrue(any("almeno un comando" in x["messaggio"] for x in d))

    def test_ostile_toml_rotto_dice_la_riga(self):
        d = self._difetti('nome = "a"\nversione = \n')
        self.assertEqual(len(d), 1)
        self.assertEqual(d[0]["riga"], 2)
        self.assertIn("TOML non valido", d[0]["messaggio"])

    def test_ostile_modulo_che_non_esiste_e_cartella_senza_manifest(self):
        with tempfile.TemporaryDirectory() as t:
            c = Path(t)
            self.assertIn("manca plugin.toml", pm.controlla(c)[0]["messaggio"])
            (c / "plugin.toml").write_text(BUONO, encoding="utf-8")
            d = pm.controlla(c)
            self.assertEqual([(x["percorso"], x["riga"]) for x in d],
                             [("modulo", BUONO.splitlines().index('modulo = "plugin.py"') + 1)])
            self.assertEqual(_dm("--check", t).returncode, 1)

    def test_ostile_la_seconda_dipendenza_sbagliata_ha_la_sua_riga(self):
        testo = BUONO.replace("[comandi.saluta]", '[[dipendenze_esterne]]\nnome = "x"\ntipo = "boh"\n\n[comandi.saluta]')
        d = self._difetti(testo)
        riga = testo.splitlines().index('tipo = "boh"') + 1
        self.assertEqual([(x["riga"], x["percorso"]) for x in d], [(riga, "dipendenze_esterne.1.tipo")])

    def test_ostile_una_stringa_su_piu_righe_non_inganna_il_localizzatore(self):
        testo = BUONO.replace('descrizione = "Plugin', 'descrizione = """Plugin\n[comandi.finto]\nx = 1\n"""\n#') \
                     .replace('canale = "unstable"', 'canale = "beta"')
        d = self._difetti(testo)
        riga = testo.splitlines().index('canale = "beta"') + 1
        self.assertEqual([(x["riga"], x["percorso"]) for x in d], [(riga, "canale")])

    def test_ostile_una_chiave_puntata_ha_la_sua_riga(self):
        testo = BUONO.replace("[comandi.saluta]", "[comandi.saluta]\nextra.z = 1")
        d = self._difetti(testo)
        riga = testo.splitlines().index("extra.z = 1") + 1
        self.assertEqual([(x["riga"], x["percorso"]) for x in d], [(riga, "comandi.saluta.extra")])

    def test_ostile_un_valore_con_a_capo_finale_non_passa_il_formato(self):
        d = self._difetti(BUONO.replace('versione = "0.1.0"', 'versione = "0.1.0\\n"'))
        self.assertEqual([x["percorso"] for x in d], ["versione"])

    def test_ostile_file_non_utf8_e_modulo_collegamento_simbolico(self):
        with tempfile.TemporaryDirectory() as t:
            c = Path(t)
            (c / "plugin.toml").write_bytes(b"\xff\xfe nome")
            self.assertIn("non si legge", pm.controlla(c)[0]["messaggio"])
            (c / "plugin.toml").write_text(BUONO, encoding="utf-8")
            (c / "fuori.py").write_text("x = 1\n", encoding="utf-8")
            (c / "plugin.py").symlink_to(c / "fuori.py")
            d = pm.controlla(c)
            self.assertEqual([x["percorso"] for x in d], ["modulo"])
            self.assertIn("collegamento simbolico", d[0]["messaggio"])

    def test_ostile_il_nome_di_un_comando_fuori_formato(self):
        d = self._difetti(BUONO.replace("[comandi.saluta]", "[comandi.Saluta]"))
        self.assertTrue(any(x["percorso"] == "comandi.Saluta" for x in d))


class TestConJsonschema(unittest.TestCase):
    def test_l_esito_coincide_con_jsonschema_quando_c_e(self):
        try:
            import jsonschema
        except ImportError:  # pragma: no cover
            self.skipTest("jsonschema non installato")
        casi = [BUONO, BUONO.replace("scrive = false", 'scrive = 1'),
                BUONO.replace('canale = "unstable"', 'canale = "x"'),
                BUONO + '\ncolore = "blu"\n', 'nome = "a"\n']
        for testo in casi:
            dati = tomllib.loads(testo)
            v = jsonschema.Draft202012Validator(pm.schema())
            atteso = not list(v.iter_errors(dati))
            self.assertEqual(not pm.controlla_testo(testo), atteso, testo[:60])


if __name__ == "__main__":
    unittest.main()
