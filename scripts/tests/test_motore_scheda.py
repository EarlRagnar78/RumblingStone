"""motore_scheda.py e verifica_scheda --motore: il motore di gioco di una scheda (ADR-0126, lotto 11)."""
from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import motore_scheda as M  # noqa: E402
import verifica_scheda as V  # noqa: E402

KRUSK = ROOT / "Bestiario" / "villain" / "krusk-sfondacancelli-cr14.md"   # Ira Distruttiva/Intimidatoria: manuali 3.5
ABISHAI = ROOT / "Bestiario" / "mostri" / "abishai-azzurro-mano-cr11.md"


def _esegui(*argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = V.main([*argv, "--json"])
    return rc, json.loads(buf.getvalue())


class Sistemi(unittest.TestCase):
    def test_talento_dove_sta(self):
        self.assertEqual(M.sistemi_del_talento("Power Attack"), {"srd35", "pf1e"})
        self.assertEqual(M.sistemi_del_talento("Deadly Aim"), {"pf1e"})
        self.assertEqual(M.sistemi_del_talento("Ira Distruttiva"), {"dnd35"})
        self.assertEqual(M.sistemi_del_talento("Non Esiste Davvero"), set())

    def test_incantesimo_dove_sta(self):
        self.assertEqual(M.sistemi_dell_incantesimo("fireball"), {"srd35", "pf1e"})
        self.assertEqual(M.sistemi_dell_incantesimo("zzz inventato"), set())


class Giudizio(unittest.TestCase):
    def test_motori_vincolati(self):
        g = lambda m, s, pres: M.giudica(m, s, "talento", "X", pres)["esito"]  # noqa: E731
        self.assertEqual(g("srd35", "dnd35", {"srd35", "pf1e"}), "ok")
        self.assertEqual(g("srd35", "dnd35", {"dnd35"}), "violazione")      # manuale 3.5 fuori dall'SRD
        self.assertEqual(g("dnd35", "dnd35", {"dnd35"}), "ok")
        self.assertEqual(g("dnd35", "dnd35", {"pf1e"}), "violazione")
        self.assertEqual(g("pf1e", "pf1e", {"srd35", "pf1e"}), "ok")
        self.assertEqual(g("pf1e", "dnd35", {"dnd35"}), "violazione")
        self.assertEqual(M.giudica("pf1e", "pf1e", "talento", "X", {"dnd35"})["regola"], "motore.fuori")

    def test_elemento_senza_fonte_non_si_giudica(self):
        self.assertEqual(M.giudica("rumblingstone", "dnd35", "talento", "X", set())["esito"], "sconosciuto")

    def test_variante_sceglie_il_primo_dell_ordine(self):
        r = M.giudica("rumblingstone", "dnd35", "talento", "X", {"pf1e", "srd35"})
        self.assertEqual((r["esito"], r["sistema"]), ("ok", "srd35"))
        r = M.giudica("rumblingstone", "dnd35", "talento", "X", {"dnd35", "pf1e"})
        self.assertEqual((r["esito"], r["sistema"]), ("ok", "dnd35"))

    def test_ibrida_non_registrata_e_una_violazione_anche_nella_variante(self):
        r = M.giudica("rumblingstone", "dnd35", "talento", "Deadly Aim", {"pf1e"})
        self.assertEqual((r["esito"], r["regola"]), ("violazione", "ibrida.non_dichiarata"))
        r = M.giudica("rumblingstone", "pf1e", "talento", "Ira Distruttiva", {"dnd35"})
        self.assertEqual(r["regola"], "ibrida.non_dichiarata")

    def test_ibrida_registrata_passa(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "sistemi" / "rumblingstone").mkdir(parents=True)
            (root / M.REGISTRO).write_text(
                '[[ibrida]]\nelemento = "Deadly Aim"\ntipo = "talento"\norigine = "pf1e"\nscheda = "dnd35"\n'
                'fonte = "PRD, Feats"\ndata = "2026-12-09"\n', encoding="utf-8")
            M._registro.cache_clear()
            self.assertEqual(M.giudica("rumblingstone", "dnd35", "talento", "Deadly Aim", {"pf1e"}, root)["esito"], "ok")
            # un'altra scheda, o un altro nome, non è coperta
            self.assertEqual(M.giudica("rumblingstone", "pf1e", "talento", "Deadly Aim", {"dnd35"}, root)["esito"],
                             "violazione")
            self.assertEqual(M.giudica("rumblingstone", "dnd35", "talento", "Dazzling Display", {"pf1e"}, root)["esito"],
                             "violazione")
            # con un motore vincolato il registro non conta
            self.assertEqual(M.giudica("dnd35", "dnd35", "talento", "Deadly Aim", {"pf1e"}, root)["esito"], "violazione")
        M._registro.cache_clear()

    def test_registro_con_nome_inglese_vale_per_il_nome_italiano(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "sistemi" / "rumblingstone").mkdir(parents=True)
            (root / M.REGISTRO).write_text(
                '[[ibrida]]\nelemento = "Deadly Aim"\ntipo = "talento"\norigine = "pf1e"\nscheda = "dnd35"\n'
                'fonte = "PRD"\ndata = "2026-12-09"\n', encoding="utf-8")
            M._registro.cache_clear()
            it = "mira letale"
            en = M.nome_inglese_talento(it)
            self.assertEqual(en, "Deadly Aim")
            r = M.giudica("rumblingstone", "dnd35", "talento", it, M.sistemi_del_talento(it), root, canonico=en)
            self.assertEqual(r["esito"], "ok")
        M._registro.cache_clear()

    def test_plurale_degli_incantesimi_in_tutti_e_due_i_versi(self):
        self.assertEqual(M.sistemi_dell_incantesimo("fire seed"), M.sistemi_dell_incantesimo("fire seeds"))

    def test_registro_incompleto_si_rifiuta(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "sistemi" / "rumblingstone").mkdir(parents=True)
            (root / M.REGISTRO).write_text('[[ibrida]]\nelemento = "Deadly Aim"\n', encoding="utf-8")
            M._registro.cache_clear()
            with self.assertRaises(M.ErroreMotore):
                M.registrata("talento", "Deadly Aim", "pf1e", "dnd35", root)
        M._registro.cache_clear()

    def test_motore_sconosciuto(self):
        with self.assertRaises(M.ErroreMotore):
            M.giudica("5e", "dnd35", "talento", "X", {"srd35"})

    def test_il_registro_del_repo_si_legge(self):
        M._registro.cache_clear()
        self.assertIsInstance(M._registro(ROOT), frozenset)


class SullaScheda(unittest.TestCase):
    def test_senza_motore_nessuna_voce_di_motore(self):
        _, d = _esegui(str(KRUSK))
        self.assertNotIn("motore", d)
        self.assertFalse([x for x in d["violazioni"] if x["verifica"] == "motore"])

    def test_srd35_boccia_i_talenti_dei_manuali(self):
        rc, d = _esegui(str(KRUSK), "--motore", "srd35", "--check")
        voci = [x for x in d["violazioni"] if x["verifica"] == "motore"]
        self.assertEqual(rc, 1)
        self.assertEqual({x["regola"] for x in voci}, {"motore.fuori"})
        self.assertEqual({"Ira Distruttiva", "Ira Intimidatoria"} & {x["testo"].split("«")[1].split("»")[0] for x in voci},
                         {"Ira Distruttiva", "Ira Intimidatoria"})
        for x in voci:
            self.assertTrue({"file", "riga", "verifica", "regola", "atteso", "ha", "fonte"} <= set(x), x)

    def test_dnd35_e_variante_accettano_la_scheda_3_5(self):
        for m in ("dnd35", "rumblingstone"):
            _, d = _esegui(str(KRUSK), "--motore", m)
            self.assertFalse([x for x in d["violazioni"] if x["verifica"] == "motore"], m)
            self.assertGreater(d["motore"]["giudicati"], 0)

    def test_pf1e_boccia_i_talenti_dei_manuali_3_5(self):
        _, d = _esegui(str(KRUSK), "--motore", "pf1e")
        self.assertTrue([x for x in d["violazioni"] if x["regola"] == "motore.fuori"])

    def test_la_variante_scrive_il_sistema_di_ogni_elemento(self):
        _, d = _esegui(str(KRUSK), "--motore", "rumblingstone")
        scelte = {(s["tipo"], s["elemento"]): s["sistema"] for s in d["motore"]["scelte"]}
        self.assertEqual(scelte[("talento", "Ira Distruttiva")], "dnd35")
        self.assertTrue(all(s in M.ORDINE for s in scelte.values()))

    def test_talento_pf1e_in_scheda_3_5_e_ibrido(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / ABISHAI.name
            testo = ABISHAI.read_text(encoding="utf-8")
            self.assertIn("Talenti", testo)
            import re
            p.write_text(re.sub(r"(\*?\*?Talenti\*?\*?:?\*?\*?\s*)", r"\1Deadly Aim, ", testo, count=1), encoding="utf-8")
            _, d = _esegui(str(p), "--motore", "rumblingstone")
            self.assertIn("ibrida.non_dichiarata", {x["regola"] for x in d["violazioni"]})
            _, d = _esegui(str(p), "--motore", "dnd35")
            self.assertIn("motore.fuori", {x["regola"] for x in d["violazioni"]})

    def test_scelta_non_valida(self):
        with self.assertRaises(SystemExit):
            V.main([str(KRUSK), "--motore", "5e"])


if __name__ == "__main__":
    unittest.main()
