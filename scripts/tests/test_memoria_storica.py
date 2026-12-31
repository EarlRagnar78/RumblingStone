"""Test di memoria_storica.py (ADR-0127): la storia che esce dalla memoria corta."""
from __future__ import annotations

import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import memoria_storica as ms  # noqa: E402

TESTO = """# Memoria storica

Intestazione con un esempio che non è una voce: ### MS-9999 · finto

## Voci

### MS-0001 · 2026-10-19 · Duello con Skullcrusher

- **Data:** 2026-10-19
- **PR:** #257 #242
- **ADR:** —
- **Temi:** arc07 skullcrusher
- **Origine:** memoria del progetto
- **Testo:** Virata al posto di Ghermire; la presa in bocca è di Fauci (PR #242).

### MS-0002 · 2026-10-23 · Città della valle

- **Data:** 2026-10-23
- **PR:** —
- **ADR:** ADR-0102
- **Temi:** mappe citta
- **Origine:** memoria del progetto
- **Testo:** Rethmar capitale, Channathgate la più popolosa.
"""


class TestLettura(unittest.TestCase):
    def setUp(self):
        self.voci = ms.leggi(TESTO)

    def test_legge_le_voci_e_i_campi(self):
        self.assertEqual([v.id for v in self.voci], ["MS-0001", "MS-0002"])
        self.assertEqual(self.voci[0].pr, {257, 242})
        self.assertEqual(self.voci[1].adr, {102})
        self.assertEqual(self.voci[1].temi, ["mappe", "citta"])

    def test_filtri(self):
        self.assertEqual([v.id for v in ms.filtra(self.voci, pr=242)], ["MS-0001"])
        self.assertEqual([v.id for v in ms.filtra(self.voci, adr=102)], ["MS-0002"])
        self.assertEqual([v.id for v in ms.filtra(self.voci, tema="ARC07")], ["MS-0001"])
        self.assertEqual([v.id for v in ms.filtra(self.voci, da="2026-10-20")], ["MS-0002"])
        self.assertEqual([v.id for v in ms.filtra(self.voci, a="2026-10-20")], ["MS-0001"])

    def test_le_parole_non_badano_ad_accenti_e_maiuscole(self):
        self.assertEqual([v.id for v in ms.filtra(self.voci, ["citta", "CHANNATHGATE"])], ["MS-0002"])
        self.assertEqual(ms.filtra(self.voci, ["citta", "Fauci"]), [])

    def test_il_numero_della_pr_non_prende_un_prefisso(self):
        self.assertEqual(ms.filtra(self.voci, pr=24), [])


class TestCancello(unittest.TestCase):
    def test_file_in_forma_passa(self):
        self.assertEqual(ms.controlla(TESTO, "vedi MEMORIA-STORICA.md"), [])

    def test_numeri_fuori_sequenza(self):
        e = ms.controlla(TESTO.replace("MS-0002", "MS-0003"), None)
        self.assertTrue(any("fuori sequenza" in x for x in e), e)

    def test_campo_mancante_e_data_sbagliata(self):
        rotto = TESTO.replace("- **Temi:** mappe citta\n", "").replace("2026-10-23 · Città", "23/10 · Città")
        e = ms.controlla(rotto, None)
        self.assertTrue(any("Temi" in x for x in e), e)
        self.assertTrue(any("AAAA-MM-GG" in x for x in e), e)

    def test_il_changelog_deve_portare_al_file(self):
        e = ms.controlla(TESTO, "nessun collegamento")
        self.assertTrue(any("CHANGELOG" in x for x in e), e)

    def test_il_file_vero_e_in_forma(self):
        self.assertEqual(ms.main(["--check"]), 0)


class TestRiga(unittest.TestCase):
    def test_json_e_data_non_valida(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "M.md"
            f.write_text(TESTO, encoding="utf-8")
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(ms.main(["--file", str(f), "--json", "--pr", "257"]), 0)
            self.assertIn('"id": "MS-0001"', out.getvalue())
            self.assertEqual(ms.main(["--file", str(f), "--da", "19/10"]), 2)


def _git(d: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(d), *a], check=True, capture_output=True, text=True,
                          env={"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                               "GIT_COMMITTER_EMAIL": "t@t", "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
                               "HOME": str(d), "GIT_CONFIG_NOSYSTEM": "1"}).stdout


class TestPrDalMerge(unittest.TestCase):
    """ADR-0137: una voce scritta con «PR: —» si trova col numero del merge che l'ha portata."""

    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.d = Path(self.t.name)
        _git(self.d, "init", "-q", "-b", "main")
        f = self.d / "plans" / "MEMORIA-STORICA.md"
        f.parent.mkdir()
        f.write_text(TESTO, encoding="utf-8")
        _git(self.d, "add", ".")
        _git(self.d, "commit", "-qm", "inizio")
        _git(self.d, "checkout", "-qb", "ramo")
        f.write_text(TESTO + "\n### MS-0003 · 2026-11-18 · Voce senza numero\n\n- **Data:** 2026-11-18\n"
                     "- **PR:** —\n- **ADR:** —\n- **Temi:** prova\n- **Origine:** riga in `plans/CHANGELOG.md`\n- **Testo:** x\n",
                     encoding="utf-8")
        _git(self.d, "commit", "-qam", "voce")
        _git(self.d, "checkout", "-q", "main")
        _git(self.d, "merge", "-q", "--no-ff", "ramo", "-m", "Merge pull request #501 from x/ramo")
        self.f = f

    def tearDown(self):
        self.t.cleanup()

    def test_la_mappa_viene_dal_merge(self):
        m = ms.pr_dai_merge(self.d, self.f)
        self.assertEqual(m, {"MS-0003": {501}})

    def test_la_riga_di_comando_trova_la_voce_senza_numero(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(ms.main(["--file", str(self.f), "--pr", "501", "--elenco"]), 0)
        self.assertEqual(out.getvalue().split()[0], "MS-0003")
        out = io.StringIO()
        with redirect_stdout(out):
            ms.main(["--file", str(self.f), "--pr", "501", "--elenco", "--senza-git"])
        self.assertEqual(out.getvalue().strip(), "Nessuna voce trovata.")

    def test_senza_git_la_mappa_e_vuota(self):
        self.assertEqual(ms.pr_dai_merge(self.d / "non-esiste", self.f), {})


class TestConfrontaMemoria(unittest.TestCase):
    def test_trova_cio_che_il_repo_non_ha(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            _git(d, "init", "-q", "-b", "main")
            (d / "a.md").write_text("PR #123 e ADR-0042 stanno qui, e la #9990", encoding="utf-8")
            _git(d, "add", ".")
            _git(d, "commit", "-qm", "x")
            mem = d / "mem"
            mem.mkdir()
            (mem / "MEMORY.md").write_text("- #123 e ADR-0042 noti\n- #999 solo in memoria\n- una regola in prosa\n",
                                           encoding="utf-8")
            (mem / "nota-x.md").write_text("---\nname: nota-x\n---\nniente gettoni\n", encoding="utf-8")
            r = ms.confronta_memoria(mem, d, storica="cita nota-x")
            self.assertEqual(r["righe"], 4)
            self.assertEqual(r["righe_con_gettoni"], 2)
            self.assertEqual([s["mancano"] for s in r["righe_scoperte"]], [["#999"]])
            self.assertEqual(r["note_citate"], 1)


class TestTettoMemoria(unittest.TestCase):
    """ADR-0139: la memoria del 2026-11-19 era a 16.878 byte; il tetto esce 1 prima del limite."""

    def _mem(self, d: Path, testo: str) -> Path:
        (d / "MEMORY.md").write_text(testo, encoding="utf-8")
        return d

    def test_sotto_e_sopra_il_tetto(self):
        with tempfile.TemporaryDirectory() as t:
            d = self._mem(Path(t), "- una regola\n")
            self.assertEqual(ms.main(["--tetto-memoria", str(d)]), 0)
            self._mem(d, "- riga lunga " + "x" * 200 + "\n" + "- corta\n" * 10)
            buf = io.StringIO()
            with redirect_stdout(buf):
                self.assertEqual(ms.main(["--tetto-memoria", str(d), "--tetto", "100"]), 1)
            self.assertIn("r.1 (", buf.getvalue())

    def test_conta_byte_non_caratteri(self):
        with tempfile.TemporaryDirectory() as t:
            d = self._mem(Path(t), "è" * 60)  # 60 caratteri, 120 byte
            r = ms.misura_memoria(d, tetto=100)
            self.assertEqual(r["byte"], 120)
            self.assertTrue(r["sopra_tetto"])
            self.assertFalse(r["sopra_limite"])

    def test_la_memoria_oltre_il_limite_lo_dice(self):
        with tempfile.TemporaryDirectory() as t:
            d = self._mem(Path(t), "x" * (ms.LIMITE_MEMORIA + 1))
            buf = io.StringIO()
            with redirect_stdout(buf):
                self.assertEqual(ms.main(["--tetto-memoria", str(d)]), 1)
            self.assertIn("OLTRE IL LIMITE", buf.getvalue())

    def test_manca_memory_md(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(ms.main(["--tetto-memoria", t]), 2)


def _file_finto(cartella: Path, n: int) -> Path:
    """Un file di n voci MS-0001... con titoli «Voce k» e una parola comune."""
    righe = ["# Memoria storica\n", "## Voci\n"]
    for k in range(1, n + 1):
        righe.append(
            f"### MS-{k:04d} · 2026-10-19 · Voce {k}\n\n- **Data:** 2026-10-19\n- **PR:** —\n"
            f"- **ADR:** —\n- **Temi:** prova{' rara' if k == 3 else ''}\n"
            f"- **Origine:** memoria del progetto\n- **Testo:** comune {k}.\n")
    f = cartella / "storica.md"
    f.write_text("\n".join(righe), encoding="utf-8")
    return f


def _lancia(*argv):
    """(codice, stdout, stderr) di main()."""
    from contextlib import redirect_stderr
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        codice = ms.main(list(argv))
    return codice, out.getvalue(), err.getvalue()


class TestTettoDiUscita(unittest.TestCase):
    """R-117: un tetto di default sul numero di voci, con paginazione semplice."""

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.dir = Path(self._t.name)
        self.f25 = _file_finto(self.dir, 25)
        self.base = ["--file", str(self.f25), "--senza-git"]

    def test_la_chiusura_nomina_il_file_letto(self):
        """Le voci del gruppo hanno numeri propri: citare il file di main le confonderebbe (R-383)."""
        _, out, _ = _lancia(*self.base, "--limite", "1", "--elenco")
        self.assertNotIn("(plans/MEMORIA-STORICA.md)", out)
        una = ms.leggi(self.f25.read_text(encoding="utf-8"))[0]
        _, out, _ = _lancia(*self.base, "--id", una.id)
        self.assertIn(f"({self.f25})", out)
        _, out, _ = _lancia("--senza-git", "--id", "MS-0001")
        self.assertIn("(plans/MEMORIA-STORICA.md)", out)

    def test_il_testo_mostra_le_dieci_piu_recenti_in_ordine_crescente(self):
        c, out, _ = _lancia(*self.base)
        self.assertEqual(c, 0)
        ids = re.findall(r"^### (MS-\d{4})", out, re.M)
        self.assertEqual(ids, [f"MS-{k:04d}" for k in range(16, 26)])
        self.assertIn("mostrate 10 di 25 voci trovate (pagina 1 di 3, le più recenti prima)", out)
        self.assertIn("--pagina 2", out)
        self.assertIn("--limite 0", out)

    def test_limite_zero_le_mostra_tutte_senza_riga_di_taglio(self):
        c, out, _ = _lancia(*self.base, "--limite", "0")
        self.assertEqual(len(re.findall(r"^### MS-", out, re.M)), 25)
        self.assertIn(f"— 25 voci ({self.f25})", out)
        self.assertNotIn("mostrate", out)

    def test_pagina_due(self):
        c, out, _ = _lancia(*self.base, "--pagina", "2")
        ids = re.findall(r"^### (MS-\d{4})", out, re.M)
        self.assertEqual(ids, [f"MS-{k:04d}" for k in range(6, 16)])
        self.assertIn("pagina 2 di 3", out)

    def test_ultima_pagina_ha_il_resto(self):
        c, out, _ = _lancia(*self.base, "--pagina", "3")
        ids = re.findall(r"^### (MS-\d{4})", out, re.M)
        self.assertEqual(ids, [f"MS-{k:04d}" for k in range(1, 6)])
        self.assertIn("mostrate 5 di 25", out)

    def test_pagina_oltre_la_fine(self):
        c, out, _ = _lancia(*self.base, "--pagina", "9")
        self.assertEqual(c, 0)
        self.assertNotIn("### MS-", out)
        self.assertIn("oltre la fine", out)
        self.assertIn("3 pagine", out)

    def test_elenco_di_default_50(self):
        f = _file_finto(self.dir, 60)
        c, out, _ = _lancia("--file", str(f), "--senza-git", "--elenco")
        righe = [r for r in out.splitlines() if r.startswith("MS-")]
        self.assertEqual(len(righe), 50)
        self.assertTrue(righe[0].startswith("MS-0011"))
        self.assertTrue(righe[-1].startswith("MS-0060"))
        self.assertIn("mostrate 50 di 60 voci trovate (pagina 1 di 2", out)

    def test_json_valido_tagliato_e_senza_avviso(self):
        # Il server MCP accoda lo stderr allo stdout: un avviso lì romperebbe il
        # JSON. Come gh --json, il segnale del taglio è la lunghezza dell'array.
        c, out, err = _lancia(*self.base, "--json")
        dati = json.loads(out)
        self.assertEqual(len(dati), 10)
        self.assertEqual(dati[0]["id"], "MS-0016")
        self.assertEqual(dati[-1]["id"], "MS-0025")
        self.assertEqual(err, "")

    def test_json_con_elenco_ha_il_tetto_del_json(self):
        c, out, err = _lancia(*self.base, "--json", "--elenco")
        self.assertEqual(len(json.loads(out)), 10)
        self.assertEqual(err, "")

    def test_json_senza_taglio_non_avvisa(self):
        c, out, err = _lancia(*self.base, "--json", "--limite", "0")
        self.assertEqual(len(json.loads(out)), 25)
        self.assertEqual(err, "")

    def test_limite_negativo_o_pagina_zero_escono_due(self):
        c, _, err = _lancia(*self.base, "--limite", "-1")
        self.assertEqual(c, 2)
        self.assertIn("limite", err)
        c, _, err = _lancia(*self.base, "--pagina", "0")
        self.assertEqual(c, 2)
        self.assertIn("pagina", err)

    def test_un_filtro_sotto_il_tetto_non_taglia(self):
        c, out, _ = _lancia(*self.base, "rara")
        self.assertEqual(len(re.findall(r"^### MS-", out, re.M)), 1)
        self.assertIn(f"— 1 voce ({self.f25})", out)
        self.assertNotIn("mostrate", out)
        c, out, _ = _lancia(*self.base, "rara", "--elenco")
        self.assertNotIn("mostrate", out)
        righe = [r for r in out.splitlines() if r.startswith("MS-")]
        self.assertEqual(len(righe), 1)
        self.assertTrue(righe[0].startswith("MS-0003"))

    def test_il_limite_si_sceglie(self):
        c, out, _ = _lancia(*self.base, "--elenco", "--limite", "3")
        self.assertEqual([r[:7] for r in out.splitlines() if r.startswith("MS-")],
                         ["MS-0023", "MS-0024", "MS-0025"])
        self.assertIn("pagina 1 di 9", out)
        self.assertNotIn("--elenco per l'indice", out)

    def test_ultima_pagina_non_suggerisce_la_successiva(self):
        c, out, _ = _lancia(*self.base, "--pagina", "3")
        self.assertIn("— mostrate 5 di 25 voci trovate (pagina 3 di 3, le più recenti prima); "
                      "nessuna voce più vecchia, --limite 0 per tutte, --elenco per l'indice", out)
        self.assertNotIn("--pagina 4", out)

    def test_la_coda_intera_della_prima_pagina(self):
        c, out, _ = _lancia(*self.base)
        self.assertIn("— mostrate 10 di 25 voci trovate (pagina 1 di 3, le più recenti prima); "
                      "--pagina 2 per le precedenti, --limite 0 per tutte, --elenco per l'indice", out)

    def test_limite_zero_con_pagina_due_esce_due(self):
        c, out, err = _lancia(*self.base, "--limite", "0", "--pagina", "2")
        self.assertEqual(c, 2)
        self.assertIn("--pagina vale solo con un tetto (--limite N)", err)
        self.assertEqual(out, "")

    def test_avviso_in_testa_nel_testo_e_nell_elenco(self):
        c, out, _ = _lancia(*self.base)
        self.assertTrue(out.startswith("Mostrate 10 di 25 voci (le più recenti): "
                                       "--pagina 2 per le precedenti, --limite 0 per tutte.\n"))
        c, out, _ = _lancia(*self.base, "--elenco", "--limite", "5")
        self.assertTrue(out.startswith("Mostrate 5 di 25 voci (le più recenti): "))
        c, out, _ = _lancia(*self.base, "--pagina", "3")
        self.assertTrue(out.startswith("Mostrate 5 di 25 voci (pagina 3 di 3): nessuna voce più vecchia"))

    def test_json_non_ha_avviso_in_testa(self):
        c, out, _ = _lancia(*self.base, "--json")
        self.assertTrue(out.startswith("["))

    def test_il_plurale(self):
        f = _file_finto(self.dir, 3)
        c, out, _ = _lancia("--file", str(f), "--senza-git", "--limite", "1", "--pagina", "3")
        self.assertIn("mostrate 1 di 3 voci trovate (pagina 3 di 3", out)
        self.assertIn("Mostrate 1 di 3 voci", out)
        c, out, _ = _lancia("--file", str(f), "--senza-git", "--limite", "1", "--pagina", "9")
        self.assertIn("3 pagine da 1", out)
        c, out, _ = _lancia("--file", str(f), "--senza-git", "--limite", "3", "--pagina", "2")
        self.assertIn("1 pagina da 3", out)

    def test_limite_uguale_al_totale_non_taglia(self):
        c, out, _ = _lancia(*self.base, "--limite", "25")
        self.assertEqual(len(re.findall(r"^### MS-", out, re.M)), 25)
        self.assertIn(f"— 25 voci ({self.f25})", out)
        self.assertNotIn("ostrate", out)

    def test_json_pagina_oltre_la_fine_e_array_vuoto(self):
        c, out, err = _lancia(*self.base, "--json", "--pagina", "9")
        self.assertEqual(c, 0)
        self.assertEqual(json.loads(out), [])
        self.assertEqual(err, "")

    def test_id_con_il_tetto(self):
        c, out, _ = _lancia(*self.base, "--id", "MS-0003", "--limite", "1")
        self.assertEqual(re.findall(r"^### (MS-\d+)", out, re.M), ["MS-0003"])
        self.assertNotIn("ostrate", out)

    def test_elenco_con_zero_voci(self):
        c, out, _ = _lancia(*self.base, "--elenco", "parolachenonce")
        self.assertEqual(c, 0)
        self.assertEqual(out.strip(), "Nessuna voce trovata.")

    def test_check_e_gli_altri_rami_non_vedono_limite_e_pagina(self):
        f = _file_finto(self.dir, 2)
        # --check non confronta col changelog su un file finto: esce 0 o 1 ma mai 2.
        c, _, err = _lancia("--file", str(f), "--check", "--pagina", "0", "--limite", "-1")
        self.assertNotEqual(c, 2, err)
        mem = self.dir / "mem"
        mem.mkdir()
        (mem / "MEMORY.md").write_text("- riga\n", encoding="utf-8")
        c, _, err = _lancia("--file", str(f), "--tetto-memoria", str(mem), "--pagina", "0")
        self.assertEqual(c, 0, err)
        c, _, err = _lancia("--file", str(f), "--confronta-memoria", str(mem), "--limite", "-3")
        self.assertEqual(c, 0, err)


if __name__ == "__main__":
    unittest.main()
