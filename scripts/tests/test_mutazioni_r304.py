"""R-304: le prove nate dai mutanti sopravvissuti di `mutmut`.

Ogni classe copre un bersaglio: `dmcore.formule`, i parser YAML di R-301
(`dmcore.config`, `suggest_map`) e `tools_manifest.validate` di R-302. Il
rapporto, con i mutanti lasciati vivi e il motivo, è in
`plans/esperimenti/standard-vs-custom-2026-12-21/mutmut.md`.
"""
from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))

import suggest_map  # noqa: E402
import tools_manifest as TM  # noqa: E402
from dmcore import config  # noqa: E402
from dmcore import formule as F  # noqa: E402


def _cartella(test: unittest.TestCase) -> Path:
    d = tempfile.TemporaryDirectory()
    test.addCleanup(d.cleanup)
    return Path(d.name)


def _codepage_non_utf8():
    """Il portatile con la codepage di sistema non UTF-8: chi omette `encoding` si rompe."""
    return mock.patch("io.text_encoding", lambda encoding, stacklevel=2: encoding or "ascii")


def _radice_formule(test: unittest.TestCase, plugin: "dict[str, str]", eredi=()) -> Path:
    """Un repo minimo: un plugin per voce di `plugin` (il testo del suo formule.toml)."""
    root = _cartella(test)
    (root / "sistemi").mkdir()
    (root / "sistemi.toml").write_text("[progetto]\n", encoding="utf-8")
    (root / "sistemi" / "catalogo.toml").write_text("", encoding="utf-8")
    voci = {id_: f'"formule.regole" = {{ dati = ["sistemi/{id_}/formule.toml"] }}' for id_ in plugin}
    voci.update({id_: f'"formule.regole" = {{ eredita = "{da}", motivo = "x" }}' for id_, da in eredi})
    for id_, voce in voci.items():
        d = root / "sistemi" / id_
        d.mkdir()
        (d / "sistema.toml").write_text(f'id = "{id_}"\n[capacita]\n{voce}\n', encoding="utf-8")
        (d / "formule.toml").write_text(plugin.get(id_, ""), encoding="utf-8")
    return root


def _f(nome: str, espressione: str, ingressi: str = '["dv"]') -> str:
    return f'[formule.{nome}]\nespressione = "{espressione}"\ningressi = {ingressi}\n'


class FormuleChiuse(unittest.TestCase):
    def test_chiamata_fuori_lista_senza_parole_chiave_e_con_parole_chiave(self):
        self.assertIn("chiamata non ammessa: abs", F.controlla("abs(dv)", ("dv", "abs")))
        self.assertIn("chiamata non ammessa: max", F.controlla("max(dv, default=1)", ("dv",)))

    def test_gli_errori_dicono_quale_formula_e_quale_valore(self):
        f = F.Formula("prova", "dv + 1", ("dv",))
        for valori, pezzo in (({}, "ingressi"), ({"dv": 1.5}, "dv = 1.5")):
            with self.assertRaisesRegex(F.ErroreFormula, f"prova: .*{pezzo}"):
                f(**valori)
        with self.assertRaisesRegex(F.ErroreFormula, r"prova: risultato non intero \(bool\)"):
            F.Formula("prova", "dv > 1", ("dv",))(dv=3)

    def test_il_sistema_predefinito_e_d20(self):
        self.assertEqual(F.formule(), F.formule("d20"))
        self.assertTrue(all(v.fonte for v in F.formule().values()))


class FormuleDiUnaRadiceData(unittest.TestCase):
    def test_la_radice_passata_e_quella_letta(self):
        root = _radice_formule(self, {"x": _f("doppio", "dv * 2") + 'fonte = "inventata"\n'})
        f = F.formula("doppio", "x", root)
        self.assertEqual((f(dv=4), f.nome, f.fonte), (8, "doppio", "inventata"))
        self.assertEqual(list(F.formule("x", root)), ["doppio"])
        with self.assertRaisesRegex(F.ErroreFormula, "x: nessuna formula «triplo».*doppio"):
            F.formula("triplo", "x", root)

    def test_fonte_e_ingressi_mancanti(self):
        root = _radice_formule(self, {"x": '[formule.sette]\nespressione = "7"\n'})
        f = F.formula("sette", "x", root)
        self.assertEqual((f(), f.ingressi, f.fonte), (7, (), ""))
        self.assertEqual(F.problemi(root), [])

    def test_plugin_senza_formule(self):
        self.assertEqual(F.formule("x", _radice_formule(self, {"x": ""})), {})

    def test_una_formula_difettosa_non_si_carica(self):
        root = _radice_formule(self, {"x": _f("male", "a + b", "[]")})
        with self.assertRaisesRegex(F.ErroreFormula, "x: formula «male»: .*: a; .*: b"):
            F.formule("x", root)

    def test_problemi_guarda_ogni_plugin_e_ogni_formula(self):
        root = _radice_formule(
            self,
            {"a": "[formule.vuota]\ningressi = []\n" + _f("male", "zz"),
             "c": _f("peggio", "yy")},
            eredi=(("b", "a"),))
        self.assertEqual(F.problemi(root), [
            "a: formula «vuota» senza espressione",
            "a: formula «male»: nome non dichiarato negli ingressi: zz",
            "c: formula «peggio»: nome non dichiarato negli ingressi: yy",
        ])

    def test_problemi_non_si_ferma_al_primo_plugin_che_eredita(self):
        root = _radice_formule(self, {"z": _f("male", "zz")}, eredi=(("a", "z"),))
        self.assertEqual(len(F.problemi(root)), 1)

    def test_problemi_senza_formule_e_senza_ingressi(self):
        root = _radice_formule(self, {"a": "", "b": '[formule.sette]\nespressione = "7"\n'})
        self.assertEqual(F.problemi(root), [])


class GruppoYaml(unittest.TestCase):
    def test_si_riscrive_sopra_un_gruppo_gia_scritto(self):
        d = _cartella(self)
        config.write_group(d, "primo")
        config.write_group(d, "secondo")
        self.assertEqual(config.load_group(d), "secondo")

    def test_il_file_ha_la_riga_chiave_valore(self):
        d = _cartella(self)
        testo = config.write_group(d, "mio").read_text(encoding="utf-8")
        self.assertIn("\ngroup: mio\n", testo)

    def test_utf8_anche_se_la_codepage_non_lo_e(self):
        d = _cartella(self)
        with _codepage_non_utf8():
            config.write_group(d, "però")
            self.assertEqual(config.load_group(d), "però")

    def test_gli_errori_dicono_il_file_e_il_difetto(self):
        d = _cartella(self)
        (d / "campaign").mkdir()
        for testo, pezzo in (("group: [a\n", "YAML non valido"), ("- a\n", "non list"), ("group:\n", "'group'")):
            (d / config.GROUP_FILE).write_text(testo, encoding="utf-8")
            with self.assertRaisesRegex(config.ConfigError, f"group.yaml: .*{pezzo}"):
                config.load_group(d)


class TemplateMappe(unittest.TestCase):
    def _carica(self, file: "dict[str, str]"):
        d = _cartella(self)
        for nome, testo in file.items():
            (d / nome).write_text(testo, encoding="utf-8")
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(suggest_map, "TEMPLATES_DIR", d), contextlib.redirect_stdout(out), \
                contextlib.redirect_stderr(err):
            return suggest_map.load_templates(), out.getvalue(), err.getvalue()

    def test_ogni_template_porta_file_e_id(self):
        t, _, _ = self._carica({"ponte.yaml": "name: Ponte\n"})
        self.assertEqual(t, [{"name": "Ponte", "_file": "ponte.yaml", "_id": "ponte"}])

    def test_un_template_rotto_si_salta_e_si_dice_su_stderr(self):
        t, out, err = self._carica({"a.yaml": "- a\n", "b.yaml": "name: B\n"})
        self.assertEqual([x["_id"] for x in t], ["b"])
        self.assertEqual(out, "")
        self.assertRegex(err, "a.yaml: .*dizionario")

    def test_utf8_anche_se_la_codepage_non_lo_e(self):
        with _codepage_non_utf8():
            t, _, err = self._carica({"c.yaml": "name: Città\n"})
        self.assertEqual(([x["name"] for x in t], err), (["Città"], ""))


class ValidazioneDelManifest(unittest.TestCase):
    #: Nessun requisito di forma: qui si provano solo le regole che lo schema non dice.
    LIBERO: dict = {}

    def _errori(self, *voci, schema=None):
        return TM.validate({"tools": list(voci)}, self.LIBERO if schema is None else schema)

    def test_senza_jsonschema_esce_con_2_e_dice_come_installarlo(self):
        err = io.StringIO()
        with mock.patch.dict(sys.modules, {"jsonschema": None}), contextlib.redirect_stderr(err), \
                self.assertRaises(SystemExit) as uscita:
            self._errori()
        self.assertEqual(uscita.exception.code, 2)
        self.assertIn("pip install -r requirements.txt", err.getvalue())

    def test_il_difetto_di_schema_dice_tool_e_campo(self):
        schema = {"type": "object", "properties": {"a": {"type": "array", "items": {"type": "integer"}}},
                  "required": ["id"]}
        errori = self._errori({"id": "mio", "a": ["x"]}, {"a": []}, schema=schema)
        self.assertEqual(errori, ["mio: a/0: 'x' is not of type 'integer'",
                                  "<voce #1>: (radice): 'id' is a required property"])

    def test_una_voce_che_non_e_un_oggetto_non_ferma_le_altre(self):
        errori = self._errori("x", {"id": "due", "path": "non/esiste.py"}, schema={"type": "object"})
        self.assertEqual(errori, ["<voce #0>: (radice): 'x' is not of type 'object'",
                                  "due: path inesistente 'non/esiste.py'"])

    def test_id_duplicato(self):
        self.assertEqual(self._errori({"id": "a"}, {"id": "b"}, {"id": "a"}), ["a: id duplicato"])

    def test_le_tre_regole_su_use_case(self):
        venti = "Quale mappa usare??"[:-1].ljust(19, "x") + "?"
        self.assertEqual(len(venti), 20)
        self.assertEqual(self._errori({"id": "a", "use_case": venti}), [])
        self.assertEqual(self._errori({"id": "a", "use_case": venti[1:]}),
                         ["a: use_case troppo corto per dire qualcosa"])
        senza = "Frase lunga abbastanza senza domanda"
        self.assertEqual(self._errori({"id": "a", "use_case": senza}),
                         ["a: use_case non e' una domanda (manca il punto interrogativo)"])
        self.assertEqual(self._errori({"id": "a", "use_case": venti, "summary": f" {venti} "}),
                         ["a: use_case e' una copia del summary"])


if __name__ == "__main__":
    unittest.main()
