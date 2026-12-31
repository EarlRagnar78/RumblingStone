"""R-314: i permessi di scrittura dei comandi si dichiarano, si applicano e si provano."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import dm  # noqa: E402
from dmcore import permessi, registro  # noqa: E402

AP = dm.costruisci_parser()
REGISTRO = registro.costruisci(AP)
DICHIARATI_FALSI = sorted(k.removeprefix("dm ") for k, v in
                          ((v["chiave"], v) for v in REGISTRO.voci())
                          if v["tipo"] == "comando" and v["scrive"] is False)
#: gli argomenti con cui la prova lancia ogni comando che dichiara di non scrivere
ARGOMENTI_DI_PROVA = {
    "api": ["api", "--check"],
    "doctor": ["doctor", "--ci"],
    "plugin": ["plugin", "--check", "plugin-esempio"],
    "regola": ["regola"],
    "registro": ["registro", "--check"],
    "sistemi": ["sistemi", "--check"],
}


def _dm(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ROOT / "scripts" / "dm.py"), *args],
                          capture_output=True, text=True, cwd=ROOT, timeout=300)


class TestDichiarazioni(unittest.TestCase):
    def test_ogni_comando_di_dm_dichiara_se_scrive(self):
        for v in REGISTRO.voci():
            if v["tipo"] == "comando":
                self.assertIn(v["scrive"], (True, False), v["chiave"])

    def test_la_tabella_non_ha_comandi_che_non_esistono(self):
        esistenti = {v["chiave"].removeprefix("dm ") for v in REGISTRO.voci() if v["tipo"] == "comando"}
        self.assertEqual(set(permessi.SCRIVE_COMANDI), esistenti)

    def test_registro_check_boccia_un_comando_senza_dichiarazione(self):
        senza = {k: v for k, v in permessi.SCRIVE_COMANDI.items() if k != "doctor"}
        with mock.patch.dict(permessi.SCRIVE_COMANDI, senza, clear=True):
            esito = registro.verifica(registro.costruisci(AP), AP)
        self.assertTrue(any("senza «scrive» dichiarato" in x and "doctor" in x for x in esito["errori"]))

    def test_i_comandi_provati_sono_quelli_che_dichiarano_di_non_scrivere(self):
        self.assertEqual(DICHIARATI_FALSI, sorted(ARGOMENTI_DI_PROVA))


class TestDichiarazioneFalsa(unittest.TestCase):
    """Un comando che dichiara di non scrivere e scrive deve far fallire la prova."""

    def test_dichiarazione_falsa_di_un_comando_che_scrive_e_colta(self):
        with tempfile.TemporaryDirectory() as t:
            rc, file = permessi.misura_comando(
                permessi.comando_python("-c", "open('prodotto.txt','w').write('x')"), t)
            self.assertEqual((rc, file), (0, ["prodotto.txt"]))
            difetto = permessi.controlla_dichiarazione("plugin finto", False, file)
            self.assertIn("dichiara di non scrivere", difetto)
            self.assertIn("prodotto.txt", difetto)
            self.assertIsNone(permessi.controlla_dichiarazione("plugin finto", True, file))

    def test_dichiarazione_falsa_vede_anche_un_file_modificato_o_cancellato(self):
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "a.txt").write_text("1", encoding="utf-8")
            (Path(t) / "b.txt").write_text("1", encoding="utf-8")
            _, file = permessi.misura_comando(permessi.comando_python(
                "-c", "open('a.txt','w').write('2'); import os; os.remove('b.txt')"), t)
            self.assertEqual(file, ["a.txt", "b.txt"])

    def test_dichiarazione_falsa_non_scatta_per_un_comando_che_non_scrive(self):
        with tempfile.TemporaryDirectory() as t:
            rc, file = permessi.misura_comando(permessi.comando_python("-c", "print(1)"), t)
            self.assertEqual((rc, file), (0, []))
            self.assertIsNone(permessi.controlla_dichiarazione("x", False, file))

    def test_dichiarazione_falsa_nei_comandi_veri_del_repo(self):
        for nome in DICHIARATI_FALSI:
            with self.subTest(comando=nome):
                rc, file = permessi.misura_comando(
                    permessi.comando_python(str(ROOT / "scripts" / "dm.py"), *ARGOMENTI_DI_PROVA[nome]),
                    ROOT, git=True)
                self.assertIsNone(permessi.controlla_dichiarazione(f"dm {nome}", False, file))
                self.assertIn(rc, (0, 1), f"dm {nome} è uscito con {rc}")


class TestFotoDiGit(unittest.TestCase):
    def test_la_foto_vede_nomi_con_accenti_virgolette_e_spazi(self):
        with tempfile.TemporaryDirectory() as t:
            subprocess.run(["git", "init", "-q"], cwd=t, check=True)
            nomi = ["città nuova.txt", 'con"virgolette.txt', "con spazi.txt"]
            for n in nomi:
                (Path(t) / n).write_text("1", encoding="utf-8")
            prima = permessi.istantanea_git(t)
            self.assertEqual(sorted(prima), sorted(nomi))
            self.assertNotIn("assente", prima.values())
            (Path(t) / nomi[0]).write_text("2", encoding="utf-8")
            self.assertEqual(permessi.toccati(prima, permessi.istantanea_git(t)), [nomi[0]])


class TestSolaLettura(unittest.TestCase):
    def test_sola_lettura_rifiuta_un_comando_che_scrive_e_dice_perche(self):
        r = _dm("--sola-lettura", "prep")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("scrive file", r.stderr)
        self.assertIn("in sola lettura non parte", r.stderr)

    def test_sola_lettura_vale_anche_dopo_il_sottocomando_e_abbreviato(self):
        for argv in (("prep", "--sola-lettura"), ("--sola", "prep"), ("prep", "--sola")):
            r = _dm(*argv)
            self.assertEqual(r.returncode, 2, f"{argv}: {r.stdout}{r.stderr}")
            self.assertIn("in sola lettura non parte", r.stderr)
        r = _dm("registro", "--check", "--sola-lettura")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_sola_lettura_lascia_partire_un_comando_che_non_scrive(self):
        r = _dm("--sola-lettura", "registro", "--check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("coincide col manifest", r.stdout)

    def test_sola_lettura_rifiuta_ogni_comando_che_scrive(self):
        for nome, (scrive, _) in permessi.SCRIVE_COMANDI.items():
            with self.subTest(comando=nome):
                rifiuto = permessi.rifiuto_di_sottocomando(nome)
                self.assertEqual(rifiuto is not None, scrive)

    def test_sola_lettura_rifiuta_un_comando_senza_dichiarazione(self):
        self.assertIn("non dichiara", permessi.rifiuto_sola_lettura({"chiave": "dm nuovo", "scrive": None}))


if __name__ == "__main__":
    unittest.main()
