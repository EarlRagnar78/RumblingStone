"""Un verificatore del manifest deve stare in CI o nel registro delle misure.

Il manifest dice che cosa esiste (`tools_manifest --check`: ogni script è
dichiarato). Non dice che cosa gira. Due strumenti canale testing
(`verifica_talenti`, `verifica_scheda`, ADR-0124) sono nel manifest e non
erano in nessun passo di `.github/workflows/`: nessun controllo lo vedeva.

Questo test fissa la regola: un verificatore (un `--check`, o uno che dichiara
il suo canale testing o stable) sta in un workflow, o in `plans/eval/componenti.json`,
o in `ESENTI_CI` con una ragione scritta. Le eccezioni superflue fanno rosso
anche loro, così la lista non mente.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import tools_manifest as TM  # noqa: E402


def _tool(path: str, invocation: str = "python3 x --check", summary: str = "riassunto") -> dict:
    return {"id": Path(path).stem, "path": path, "language": "python",
            "invocation": invocation, "summary": summary}


MANIFEST = {"tools": [
    _tool("scripts/a_verifica.py"),                       # --check, va coperto
    _tool("scripts/b_misura.py", "python3 b", "Canale testing (ADR-0099)."),
    _tool("scripts/c_libreria.py", "python3 c --help", "solo una libreria"),  # non richiesto
    _tool("scripts/d_eccezione.py"),
]}


class TestQualiSonoVerificatori(unittest.TestCase):
    def test_check_o_canale_chiedono_copertura(self):
        richiesti = {t["path"] for t in MANIFEST["tools"] if TM.e_verificatore(t)}
        self.assertEqual(richiesti, {"scripts/a_verifica.py",
                                     "scripts/b_misura.py",
                                     "scripts/d_eccezione.py"})

    def test_una_libreria_senza_check_non_e_richiesta(self):
        self.assertFalse(TM.e_verificatore(MANIFEST["tools"][2]))


class TestFuoriDaCi(unittest.TestCase):
    def test_un_verificatore_senza_passo_e_orfano(self):
        orfani, superflue = TM.verificatori_fuori_ci(MANIFEST, "", "", esenti={"scripts/d_eccezione.py": "x" * 40})
        self.assertEqual(orfani, ["scripts/a_verifica.py", "scripts/b_misura.py"])
        self.assertEqual(superflue, [])

    def test_il_nome_nel_workflow_basta_anche_senza_cartella(self):
        wf = "run: python scripts/a_verifica.py --check\n"
        orfani, _ = TM.verificatori_fuori_ci(MANIFEST, wf, "", esenti={"scripts/d_eccezione.py": "x" * 40})
        self.assertNotIn("scripts/a_verifica.py", orfani)

    def test_il_nome_nel_registro_basta(self):
        reg = '{"comando": ["{python}", "scripts/b_misura.py"]}'
        orfani, _ = TM.verificatori_fuori_ci(MANIFEST, "", reg, esenti={"scripts/d_eccezione.py": "x" * 40})
        self.assertNotIn("scripts/b_misura.py", orfani)

    def test_un_nome_che_e_solo_parte_di_un_altro_non_conta(self):
        wf = "run: python scripts/xa_verifica.py\n"
        orfani, _ = TM.verificatori_fuori_ci(MANIFEST, wf, "", esenti={"scripts/d_eccezione.py": "x" * 40})
        self.assertIn("scripts/a_verifica.py", orfani)


class TestEccezioni(unittest.TestCase):
    def test_un_esente_con_ragione_non_e_orfano(self):
        orfani, superflue = TM.verificatori_fuori_ci(
            MANIFEST, "", "", esenti={"scripts/d_eccezione.py": "sta nel job di un altro repo, motivo scritto qui"})
        self.assertNotIn("scripts/d_eccezione.py", orfani)
        self.assertEqual(superflue, [])

    def test_un_esente_senza_ragione_e_superfluo(self):
        _, superflue = TM.verificatori_fuori_ci(MANIFEST, "", "", esenti={"scripts/d_eccezione.py": "boh"})
        self.assertTrue(any("ragione troppo corta" in s for s in superflue))

    def test_un_esente_che_non_esiste_e_superfluo(self):
        _, superflue = TM.verificatori_fuori_ci(MANIFEST, "", "", esenti={"scripts/fantasma.py": "x" * 40})
        self.assertTrue(any("fantasma.py" in s for s in superflue))

    def test_un_esente_gia_coperto_da_ci_e_superfluo(self):
        wf = "run: python scripts/d_eccezione.py\n"
        _, superflue = TM.verificatori_fuori_ci(MANIFEST, wf, "", esenti={"scripts/d_eccezione.py": "x" * 40})
        self.assertTrue(any("già in CI" in s for s in superflue))


class TestRepoReale(unittest.TestCase):
    def test_nel_repo_nessuna_eccezione_superflua(self):
        """Le eccezioni vere sono in ESENTI_CI e ognuna ha la sua ragione."""
        manifest = TM.load_manifest()
        wf = "\n".join(p.read_text(encoding="utf-8") for p in sorted((ROOT / ".github" / "workflows").glob("*.yml")))
        reg = (ROOT / "plans" / "eval" / "componenti.json").read_text(encoding="utf-8")
        _, superflue = TM.verificatori_fuori_ci(manifest, wf, reg)
        self.assertEqual(superflue, [])

    def test_i_due_verificatori_adr_0124_sono_richiesti(self):
        manifest = TM.load_manifest()
        richiesti = {t["path"] for t in manifest["tools"] if TM.e_verificatore(t)}
        self.assertIn("scripts/verifica_talenti.py", richiesti)
        self.assertIn("scripts/verifica_scheda.py", richiesti)

class TestRilieviDellaRevisione(unittest.TestCase):
    def test_check_negli_argomenti_dichiarati_basta(self):
        t = _tool("scripts/e_args.py", "python3 e", "riassunto")
        t["args"] = [{"name": "--check"}]
        self.assertTrue(TM.e_verificatore(t))

    def test_uno_script_shell_non_e_classificato(self):
        t = _tool("scripts/f.sh")
        t["language"] = "bash"
        self.assertFalse(TM.e_verificatore(t))

    def test_una_riga_di_commento_non_copre(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            wf = Path(d)
            (wf / "a.yaml").write_text("# scripts/a_verifica.py\n- run: python scripts/b_misura.py\n")
            old, TM.WORKFLOWS = TM.WORKFLOWS, wf
            try:
                testo = TM._workflows_text()
            finally:
                TM.WORKFLOWS = old
        self.assertIn("b_misura.py", testo)
        self.assertNotIn("a_verifica.py", testo)


if __name__ == "__main__":
    unittest.main()
