"""R-301: i due file YAML del DM si leggono con PyYAML, non con un parser a mano."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))

import suggest_map  # noqa: E402
from dmcore import config  # noqa: E402


class TestGroupYaml(unittest.TestCase):
    def _gruppo(self, testo: str) -> Path:
        d = Path(tempfile.mkdtemp())
        (d / "campaign").mkdir()
        (d / config.GROUP_FILE).write_text(testo, encoding="utf-8")
        return d

    def test_chiave_con_commenti_e_apici(self):
        d = self._gruppo("# nota\ngroup: 'mio-gruppo'  # fine riga\n")
        self.assertEqual(config.load_group(d), "mio-gruppo")

    def test_scrittura_e_lettura_tornano(self):
        d = Path(tempfile.mkdtemp())
        config.write_group(d, "altro")
        self.assertEqual(config.load_group(d), "altro")

    def test_un_nome_che_yaml_leggerebbe_come_altro_tipo_resta_una_stringa(self):
        # il nome passa la regex di gruppo_nuovo: true, null, 123 e 1e3 non devono cambiare tipo
        for nome in ("true", "null", "123", "1e3", "no"):
            with self.subTest(nome=nome):
                d = Path(tempfile.mkdtemp())
                config.write_group(d, nome)
                self.assertEqual(config.load_group(d), nome)

    def test_senza_file_e_none(self):
        self.assertIsNone(config.load_group(Path(tempfile.mkdtemp())))

    def test_chiave_vuota_o_mancante_e_errore(self):
        for testo in ("group:\n", "altro: x\n", ""):
            with self.assertRaises(config.ConfigError, msg=testo):
                config.load_group(self._gruppo(testo))

    def test_yaml_rotto_o_non_dizionario_e_errore(self):
        for testo in ("group: [a\n", "- a\n- b\n"):
            with self.assertRaises(config.ConfigError, msg=testo):
                config.load_group(self._gruppo(testo))


class TestTemplateMappe(unittest.TestCase):
    def test_tutti_i_template_si_leggono_e_hanno_i_campi(self):
        t = suggest_map.load_templates()
        self.assertGreaterEqual(len(t), 10)
        for d in t:
            for campo in ("name", "environment", "type", "size", "grid", "legend"):
                self.assertIn(campo, d, d["_file"])

    def test_le_chiavi_quotate_della_legenda_perdono_le_virgolette(self):
        d = suggest_map.leggi_template('legend:\n  "#": "muro"\n  ".": pavimento\n')
        self.assertEqual(d["legend"], {"#": "muro", ".": "pavimento"})

    def test_il_blocco_grid_non_porta_l_a_capo_finale(self):
        d = suggest_map.leggi_template("grid: |\n  # .\n  . #\n")
        self.assertEqual(d["grid"], "# .\n. #")

    def test_un_documento_che_non_e_un_dizionario_e_rifiutato(self):
        with self.assertRaises(ValueError):
            suggest_map.leggi_template("- a\n- b\n")


if __name__ == "__main__":
    unittest.main()
