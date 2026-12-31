"""verifica_mappe: la verifica standard delle mappe, un comando solo.

Riusa collaudo_mappe, qualita_mappe e sovrapposizione_372_1372; qui si prova
soltanto cio' che decide lei: corpus, cosa blocca, cosa avvisa, gli exit.
"""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(SCRIPTS / "tests"))
import verifica_mappe as V  # noqa: E402
from test_collaudo_mappe import STANZA, _master  # noqa: E402

PULITA = ["@north N", "@tipo tattica interni"]
# un nemico raggiungibile solo attraversando l'acqua
NUOTO = ["🏰🏰🏰🏰🏰🏰🏰", "🏰🔵⬜🟦⬜🔴🏰", "🏰🏰🏰🏰🏰🏰🏰"]


def _esegui(*argomenti) -> tuple[int, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        codice = V.main([str(a) for a in argomenti])
    return codice, out.getvalue() + err.getvalue()


class TestVerifica(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)

    def _mappa(self, direttive=PULITA, righe=STANZA, nome="m.md") -> Path:
        return _master(self.tmp, nome, righe, direttive)

    def test_una_mappa_pulita_esce_zero(self):
        codice, testo = _esegui(self._mappa())
        self.assertEqual(codice, 0, testo)
        self.assertIn("0 bloccanti", testo)

    def test_un_errore_del_collaudo_blocca_e_la_deroga_lo_toglie(self):
        codice, testo = _esegui(self._mappa(["@tipo tattica interni"]))
        self.assertEqual(codice, 1, testo)
        self.assertIn("nord/mancante", testo)
        derogata = self._mappa(["@tipo tattica interni",
                                "@deroga nord/mancante ; schema interno senza orientamento"])
        self.assertEqual(_esegui(derogata)[0], 0)

    def test_un_percorso_difficile_blocca_e_la_deroga_lo_toglie(self):
        codice, testo = _esegui(self._mappa(righe=NUOTO))
        self.assertEqual(codice, 1, testo)
        self.assertIn("percorso/solo-a-nuoto", testo)
        derogata = self._mappa(PULITA + ["@deroga percorso/solo-a-nuoto ; il fossato e' voluto"], NUOTO)
        self.assertEqual(_esegui(derogata)[0], 0)

    def test_un_errore_di_qualita_blocca(self):
        codice, testo = _esegui(self._mappa(PULITA + ["@mark 1 ; Z40 ; nessuno"]))
        self.assertEqual(codice, 1, testo)
        self.assertIn("direttive/fuori-griglia", testo)

    def test_le_soglie_non_calibrate_avvisano_soltanto(self):
        campo = ["⬜" * 16 for _ in range(16)]
        campo[1] = "⬜🔵" + "⬜" * 14
        codice, testo = _esegui(self._mappa(righe=campo))
        self.assertEqual(codice, 0, testo)
        self.assertIn("m1/copertura", testo)

    def test_le_quattro_regole_di_percorso_bloccano_tutte(self):
        self.assertEqual({c for c in V.C.CLASSE if V.blocca_collaudo(V.C.CLASSE[c], c)
                          and c.startswith("percorso/")},
                         {"percorso/solo-a-nuoto", "percorso/solo-nel-pericolo",
                          "percorso/solo-nel-folto", "percorso/solo-sul-ciglio"})

    def test_il_json_e_deterministico(self):
        p = self._mappa(["@tipo tattica interni"])
        uno, due = self.tmp / "1.json", self.tmp / "2.json"
        _esegui(p, "--json", uno)
        _esegui(p, "--json", due)
        self.assertEqual(uno.read_bytes(), due.read_bytes())
        dati = json.loads(uno.read_text(encoding="utf-8"))
        self.assertEqual(dati["schema"], "map_check/1")
        self.assertEqual([r["codice"] for r in dati["bloccanti"]], ["nord/mancante"])

    def test_file_mancante_o_illeggibile_esce_due(self):
        self.assertEqual(_esegui(self.tmp / "non-esiste.md")[0], 2)
        rotto = self.tmp / "rotto.md"
        rotto.write_bytes(b"\xff\xfe\x00")
        self.assertEqual(_esegui(rotto)[0], 2)

    def test_un_json_non_scrivibile_esce_due(self):
        self.assertEqual(_esegui(self._mappa(), "--json", self.tmp / "no" / "r.json")[0], 2)

    def test_dipendenze_mancanti_esce_due(self):
        with mock.patch.object(V.C, "_dipendenze", side_effect=ImportError):
            codice, testo = _esegui(self._mappa())
        self.assertEqual(codice, 2)
        self.assertIn("requirements-dev.txt", testo)

    def test_un_file_senza_mappe_lette_esce_due(self):
        buona = self._mappa().read_text(encoding="utf-8")
        casi = {
            "vuoto": "",
            "readme": "# Leggimi\n\nNessuna mappa qui.\n",
            "non_chiuso": buona.rstrip().removesuffix("```"),
            "tilde": buona.replace("```", "~~~"),
            "bom": "\ufeff" + buona[buona.index("```"):],
            "spaiato": "```\n" + buona,
            # una mappa letta non assolve la griglia che si perde accanto
            "una_si_una_no": buona + "\n" + buona.replace("```", "~~~"),
        }
        for nome, contenuto in casi.items():
            with self.subTest(nome):
                p = self.tmp / f"{nome}.md"
                p.write_text(contenuto, encoding="utf-8")
                codice, testo = _esegui(p)
                self.assertEqual(codice, 2, testo)

    def test_un_file_senza_mappe_accanto_a_uno_buono_esce_due(self):
        vuoto = self.tmp / "vuoto.md"
        vuoto.write_text("", encoding="utf-8")
        self.assertEqual(_esegui(self._mappa(), vuoto)[0], 2)

    def test_nel_corpus_una_griglia_persa_esce_due_e_un_testo_senza_griglie_no(self):
        buona = self._mappa()
        prosa = self.tmp / "prosa.md"
        prosa.write_text("# Solo prosa\n", encoding="utf-8")
        with mock.patch.object(V, "corpus", return_value=[buona, prosa]):
            self.assertEqual(_esegui()[0], 0)
        persa = self.tmp / "persa.md"
        persa.write_text(buona.read_text(encoding="utf-8").replace("```", "~~~"), encoding="utf-8")
        with mock.patch.object(V, "corpus", return_value=[buona, persa]):
            codice, testo = _esegui()
        self.assertEqual(codice, 2, testo)
        self.assertIn("persa.md", testo)

    def test_la_sovrapposizione_illeggibile_avvisa_e_non_ferma(self):
        out = self.tmp / "r.json"
        with mock.patch.object(V, "corpus", return_value=[self._mappa()]), \
                mock.patch.object(V.S, "misura", side_effect=V.S.ErroreDati("titolo rinominato")):
            codice, testo = _esegui("--json", out)
        self.assertEqual(codice, 0, testo)
        self.assertIn("NON MISURATA", testo)
        self.assertIn("titolo rinominato", testo)
        dati = json.loads(out.read_text(encoding="utf-8"))
        self.assertIsNone(dati["riepilogo"]["sovrapposizione"])
        self.assertIn("sovrapposizione/non-misurata", [a["codice"] for a in dati["avvisi"]])


class TestCorpus(unittest.TestCase):
    def test_le_esclusioni_guardano_il_percorso_dentro_il_repo(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "docs" / "build" / ".claude" / "repo"
            for rel in ("arco/a.md", "docs/b.md", "scripts/c.md"):
                (repo / rel).parent.mkdir(parents=True, exist_ok=True)
                (repo / rel).write_text("", encoding="utf-8")
            with mock.patch.object(V.C, "REPO", repo):
                self.assertEqual([f.relative_to(repo).as_posix() for f in V.corpus()], ["arco/a.md"])

    def test_il_corpus_lascia_fuori_plans(self):
        relativi = [f.relative_to(V.C.REPO).parts[0] for f in V.corpus()]
        self.assertTrue(relativi)
        self.assertNotIn("plans", relativi)

    def test_il_corpus_di_oggi_passa_e_la_sovrapposizione_solo_avvisa(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "r.json"
            codice, testo = _esegui("--json", out)
            dati = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(codice, 0, testo)
        self.assertEqual(dati["bloccanti"], [])
        self.assertIsNotNone(dati["riepilogo"]["sovrapposizione"])


if __name__ == "__main__":
    unittest.main()
