"""R-307: il frontmatter delle skill rispetta la specifica Agent Skills.

I casi sono le sonde del confronto con `skills-ref`
(plans/esperimenti/standard-vs-custom-2026-12-21/), più quelli che le sonde non
hanno. Qui non serve `skills-ref`: serve `jsonschema`, che applica lo schema.
"""
from __future__ import annotations

import hashlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RADICE / "scripts"))
sys.path.insert(0, str(RADICE / "plans" / "esperimenti" / "standard-vs-custom-2026-12-21"))
import confronto_skills_ref as conf  # noqa: E402
import validate_skills as vs  # noqa: E402


AVVISO = "schema (avviso): "


def esito(cartella: str, testo: str) -> tuple[list[str], list[str]]:
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "skills" / cartella).mkdir(parents=True)
        (Path(d) / "skills" / cartella / "SKILL.md").write_text(testo, encoding="utf-8")
        return vs.check_skills(Path(d))


def bocciature(cartella: str, testo: str) -> list[str]:
    """Errori più avvisi dello schema: tutto ciò che dice «non valida»."""
    errori, avvisi = esito(cartella, testo)
    return errori + [a for a in avvisi if AVVISO in a]


def skill(extra: str = "", nome: str = "prova", descrizione: str = "Prova.") -> str:
    return f"---\nname: {nome}\ndescription: {descrizione}\n{extra}---\ncorpo\n"


class Sonde(unittest.TestCase):
    def test_ogni_sonda_non_valida_e_segnalata_e_ogni_valida_passa(self):
        for s in conf.SONDE:
            if s.spec is None:
                continue
            with self.subTest(s.id):
                segnalate = bocciature(s.cartella, s.testo)
                self.assertEqual(not segnalate, s.spec, segnalate)


class DoveLaSpecificaNonDice(unittest.TestCase):
    def test_la_chiave_doppia_e_un_errore_e_lo_dice(self):
        errori, _ = esito("prova", skill("description: Seconda.\n"))
        self.assertIn("chiave ripetuta", " ".join(errori))

    def test_la_chiave_doppia_annidata_e_un_errore(self):
        errori, _ = esito("prova", skill("metadata:\n  a: x\n  a: y\n"))
        self.assertIn("chiave ripetuta", " ".join(errori))

    def test_il_campo_sconosciuto_e_un_avviso_non_un_errore(self):
        errori, avvisi = esito("prova", skill("versione: 1\n"))
        self.assertEqual(errori, [])
        self.assertIn("versione", " ".join(avvisi))

    def test_la_descrizione_di_soli_spazi_e_un_errore(self):
        errori, _ = esito("prova", skill(descrizione="'   '"))
        self.assertEqual(len(errori), 1, errori)
        self.assertIn("description", errori[0])


class LoSchema(unittest.TestCase):
    def test_la_copia_e_byte_per_byte_quella_della_pr_169(self):
        dati = (RADICE / "scripts" / "schemas" / "skill_frontmatter.schema.json").read_bytes()
        self.assertEqual(hashlib.sha256(dati).hexdigest(),
                         "8f3d7da6389111dd35c161f285f237be0477a9b77479e86c1424f4421bbe28d0")

    def test_il_messaggio_e_in_italiano_e_nomina_il_campo(self):
        casi = (
            (skill("license: 1\n"), "campo `license`: deve essere un testo"),
            (skill("metadata: testo\n"), "campo `metadata`: deve essere una mappa"),
            (skill("metadata:\n  versione: 1.0\n"), "campo `metadata.versione`: deve essere un testo"),
            (skill("compatibility: ''\n"), "campo `compatibility`: vuoto"),
            (skill(f"compatibility: {'a' * 501}\n"), "campo `compatibility`: 501 caratteri, oltre i 500"),
            (skill(nome="Prova"), "campo `name`: 'Prova'"),
            ("---\nname: prova\n---\n", "campo `description`: manca"),
        )
        for testo, atteso in casi:
            with self.subTest(atteso):
                _, avvisi = esito("prova", testo)
                self.assertIn(f"skills/prova/SKILL.md: {AVVISO}{atteso}", "\n".join(avvisi))

    def test_due_campi_mancanti_due_errori_senza_doppioni(self):
        _, avvisi = esito("prova", "---\nlicense: MIT\n---\n")
        self.assertEqual(sum(AVVISO in a and "manca" in a for a in avvisi), 2, avvisi)

    def test_il_nome_accentato_lo_schema_non_lo_ammette(self):
        errori, avvisi = esito("nomè", skill(nome="nomè"))
        self.assertEqual((errori, len(avvisi)), ([], 1), avvisi)

    def test_in_metadata_numeri_e_date_non_passano(self):
        for valore in ("1.0", "true", "2026-02-03"):
            with self.subTest(valore):
                errori, avvisi = esito("prova", skill(f"metadata:\n  v: {valore}\n"))
                self.assertEqual((errori, len(avvisi)), ([], 1), avvisi)

    def test_un_campo_radice_non_stringa_e_un_avviso(self):
        errori, avvisi = esito("prova", skill("1: x\n"))
        self.assertEqual(errori, [])
        self.assertEqual(len(avvisi), 1, avvisi)

    def test_senza_jsonschema_un_avviso_solo_e_niente_exit(self):
        with tempfile.TemporaryDirectory() as d:
            for nome in ("a", "b"):
                (Path(d) / "skills" / nome).mkdir(parents=True)
                (Path(d) / "skills" / nome / "SKILL.md").write_text(
                    skill(nome=nome), encoding="utf-8")
            with mock.patch.dict(sys.modules, {"jsonschema": None}):
                errori, avvisi = vs.check_skills(Path(d))
        self.assertEqual(errori, [])
        self.assertEqual(len(avvisi), 1, avvisi)
        self.assertIn(AVVISO, avvisi[0])
        self.assertIn("pip install -r requirements.txt", avvisi[0])


class CheCosaBloccaEChiAvvisa(unittest.TestCase):
    def test_i_bloccanti_di_main_restano_errori(self):
        casi = {
            "senza frontmatter": "corpo\n",
            "name diverso": skill(nome="altro"),
            "description mancante": "---\nname: prova\n---\n",
            "description vuota": skill(descrizione="''"),
            "description di spazi": skill(descrizione="'   '"),
            "description oltre 1024": skill(descrizione="a" * 1025),
        }
        for nome, testo in casi.items():
            with self.subTest(nome):
                errori, _ = esito("prova", testo)
                self.assertEqual(len(errori), 1, errori)

    def test_description_non_testuale_avvisa_come_su_main(self):
        errori, avvisi = esito("prova", skill(descrizione="[a]"))
        self.assertEqual(errori, [])
        self.assertTrue(any(AVVISO in a for a in avvisi), avvisi)

    def test_una_violazione_solo_schema_lascia_exit_0_con_avviso(self):
        altri = ("check_schede", "check_links", "check_yaml_data", "check_agents_routing",
                 "check_orchestrazione", "check_regole_doro")
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "skills" / "prova").mkdir(parents=True)
            (Path(d) / "skills" / "prova" / "SKILL.md").write_text(
                skill("metadata: testo\n"), encoding="utf-8")
            with mock.patch.multiple(vs, **{n: mock.DEFAULT for n in altri}) as finti, \
                    mock.patch.object(sys, "argv", ["x", "--repo-root", d]), \
                    mock.patch("sys.stdout", new_callable=io.StringIO) as out:
                for f in finti.values():
                    f.return_value = []
                codice = vs.main()
        self.assertEqual(codice, 0, out.getvalue())
        self.assertIn(f"WARN  skills/prova/SKILL.md: {AVVISO}campo `metadata`", out.getvalue())


class AliasYaml(unittest.TestCase):
    def test_un_alias_e_un_errore_leggibile(self):
        errori, _ = esito("prova", skill("metadata:\n  a: &x y\n  b: *x\n"))
        self.assertEqual(len(errori), 1, errori)
        self.assertIn("skills/prova/SKILL.md: alias YAML", errori[0])

    def test_la_bomba_di_alias_si_ferma_nel_loader(self):
        righe = ["a0: &a0 [x, x, x, x, x, x, x, x, x]"]
        righe += [f"a{i}: &a{i} [{', '.join([f'*a{i - 1}'] * 9)}]" for i in range(1, 10)]
        with self.assertRaises(vs.FrontmatterRifiutato):
            vs.parse_frontmatter("---\n" + "\n".join(righe) + "\n---\n")


def _non_utf8(f: Path) -> None:
    f.write_bytes(b"---\nname: prova\ndescription: \xff\n---\n")


def _cartella(f: Path) -> None:
    f.mkdir()


def _link_rotto(f: Path) -> None:
    f.symlink_to(f.parent / "non-esiste")


class FileChePesanoSulLettore(unittest.TestCase):
    """Un .md che non si legge è un errore col percorso, non un traceback."""

    def _prova(self, percorso: str, guasta, controlli):
        for controllo in controlli:
            with self.subTest(percorso=percorso, guasto=guasta.__name__,
                              controllo=controllo.__name__), \
                    tempfile.TemporaryDirectory() as d:
                f = Path(d) / percorso
                f.parent.mkdir(parents=True)
                (Path(d) / "AGENTS.md").write_text("", encoding="utf-8")
                guasta(f)
                esito_ = controllo(Path(d))
                errori = esito_[0] if isinstance(esito_, tuple) else esito_
                self.assertTrue(any(percorso in e and "non si legge" in e for e in errori)
                                or (guasta is _link_rotto and controllo is vs.check_skills
                                    and any("missing SKILL.md" in e for e in errori)),
                                errori)

    def test_skill_md(self):
        for guasta in (_non_utf8, _cartella, _link_rotto):
            self._prova("skills/prova/SKILL.md", guasta,
                        (vs.check_skills, vs.check_schede, vs.check_links))

    def test_gli_altri_md(self):
        for guasta in (_non_utf8, _cartella, _link_rotto):
            self._prova("skills/prova/references/x.md", guasta, (vs.check_links,))
            self._prova("skills/ORCHESTRAZIONE.md", guasta,
                        (vs.check_links, vs.check_orchestrazione))
            self._prova("skills/REGOLE-DORO.md", guasta,
                        (vs.check_links, vs.check_regole_doro))


class CasiFuoriDalleSonde(unittest.TestCase):
    def test_campi_presenti_ma_vuoti(self):
        for riga in ("compatibility:\n", "metadata:\n", "allowed-tools:\n"):
            with self.subTest(riga):
                errori, avvisi = esito("prova", skill(riga))
                self.assertEqual((errori, len(avvisi)), ([], 1), avvisi)

    def test_chiavi_di_tipo_diverso_non_sono_ripetute(self):
        errori, _ = esito("prova", skill("metadata:\n  1: x\n  '1': y\n"))
        self.assertNotIn("chiave ripetuta", " ".join(errori))

    def test_un_yaml_che_fa_saltare_il_parser_diventa_un_errore_col_file(self):
        for riga in ("license: 2026-13-45\n", "license: !!bool abc\n"):
            with self.subTest(riga):
                errori, _ = esito("prova", skill(riga))
                self.assertIn("skills/prova/SKILL.md", " ".join(errori))

    def test_nome_non_stringa_non_fa_saltare_il_validatore(self):
        errori, _ = esito("123", skill(nome="123"))
        self.assertTrue(errori)

    def test_una_chiave_composta_e_un_errore_non_un_crash(self):
        errori, _ = esito("prova", skill("? [a]\n: b\n"))
        self.assertTrue(errori)

    def test_le_skill_del_repo_passano_senza_errori(self):
        errori, avvisi = vs.check_skills(RADICE)
        self.assertEqual(errori, [])
        self.assertEqual([a for a in avvisi if AVVISO in a], [])


class FuoriDalleSonde(unittest.TestCase):
    """Casi trovati dal revisore fuori dalle sonde."""

    def test_non_validi(self):
        for testo in (
            "---\nname: prova\ndescription: ok --- " + "a" * 2000 + "\n---\n",
            "---\nname: prova\ndescription: x\n# ---\nallowed-tools: [Read]\n---\n",
            "---\nname: prova\ndescription: ok ---\ndescription: due\n---\n",
            "---\nname: prova\ndescription: abc --- def\n",
            "---\nname: prova\ndescription: x\n----\n",
            "--- {name: prova, description: x}\n---\n",
            "---\nname: prova\ndescription: x\nmetadata:\n  1: x\n---\n",
            "---\nname: prova\ndescription: x\nmetadata:\n  true: x\n---\n",
        ):
            with self.subTest(testo=testo[:60]):
                self.assertTrue(bocciature("prova", testo))

    def test_validi(self):
        for testo in (
            "---\nname: prova\ndescription: \"usa --- qui\"\n---\n",
            "---\nname: prova\n# --- sezione ---\ndescription: x\n---\ncorpo\n",
        ):
            with self.subTest(testo=testo):
                self.assertEqual(bocciature("prova", testo), [])


class FonteDelloSchema(unittest.TestCase):
    def test_la_copia_dichiara_la_fonte(self):
        fonte = json.loads(vs.FONTE_SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(fonte["sha256_schema"],
                         hashlib.sha256(vs.SCHEMA_FRONTMATTER.read_bytes()).hexdigest())
        self.assertTrue(fonte["commit"] and fonte["data_commit"] and fonte["licenza"])

    def test_avvisa_se_la_fonte_cambia(self):
        fonte = {"sha256_schema": hashlib.sha256(b"S").hexdigest(),
                 "sha256_specifica": hashlib.sha256(b"P").hexdigest(),
                 "url": {"pr": "pr", "main": "main", "spec": "spec"}}
        for pagine, attesi in (
            ({"pr": b"S", "main": None, "spec": b"P"}, 0),
            ({"pr": b"S2", "main": None, "spec": b"P"}, 1),
            ({"pr": b"S", "main": b"S2", "spec": b"P"}, 1),
            ({"pr": b"S", "main": None, "spec": b"P2"}, 1),
        ):
            with self.subTest(pagine=pagine):
                self.assertEqual(len(vs.avvisi_fonte(fonte, pagine.__getitem__)), attesi)


class TerzoGiro(unittest.TestCase):
    """I crash trovati al terzo giro: la verifica a schema non ferma mai il controllo."""

    def _esegui(self, frontmatter_extra: str, agents: bytes = b""):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "skills" / "prova").mkdir(parents=True)
            (Path(d) / "skills" / "prova" / "SKILL.md").write_text(
                skill(frontmatter_extra), encoding="utf-8")
            (Path(d) / "AGENTS.md").write_bytes(agents)
            return subprocess.run(
                [sys.executable, str(RADICE / "scripts" / "validate_skills.py"),
                 "--repo-root", d, "--json"], capture_output=True, timeout=60)

    def test_intero_enorme_avvisa(self):
        errori, avvisi = esito("prova", skill("license: 0x" + "f" * 5000 + "\n"))
        self.assertEqual(errori, [])
        self.assertIn("confronto non riuscito", avvisi[0])

    def test_surrogato_isolato_non_fa_cadere_la_stampa(self):
        for extra in ('"\\ud800": 1\n', 'metadata: {"\\ud800": 1}\n'):
            with self.subTest(extra):
                r = self._esegui(extra)
                self.assertNotIn(b"Traceback", r.stderr)
                json.loads(r.stdout)

    def test_agents_non_leggibile(self):
        r = self._esegui("", agents=b"\xff")
        self.assertNotIn(b"Traceback", r.stderr)
        self.assertIn("AGENTS.md: non si legge", r.stdout.decode())

    def test_jsonschema_o_schema_rotto_avvisa(self):
        with mock.patch.object(vs, "SCHEMA_FRONTMATTER", Path("/non/esiste.json")):
            errori, avvisi = esito("prova", skill())
        self.assertEqual(errori, [])
        self.assertIn(AVVISO, avvisi[0])


if __name__ == "__main__":
    unittest.main()
