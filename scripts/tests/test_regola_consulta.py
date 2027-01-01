"""R-297: `dm.py regola` consulta in sola lettura le capacità `regole.*` che nessuno leggeva.

Tre strati: le funzioni pure di `dmcore.consulta_regole` (forma dei dati, ricerca per nome),
il comando `scripts/regola_consulta.py` (uscite, «non supportato», sistemi) e `dm.py regola`,
che passa dall'esecutore di R-235 e non ne duplica la logica.
"""
from __future__ import annotations

import contextlib
import io
import json
import subprocess
import sys
import tomllib
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from dmcore import consulta_regole as c  # noqa: E402
from dmcore import esecutore, sistemi  # noqa: E402
import regola_consulta as cli  # noqa: E402

SISTEMI = ("dnd35", "pf1e", "dnd5e", "pf2e")


def lancia(*argv: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = cli.main(list(argv))
    return rc, out.getvalue(), err.getvalue()


class TestForma(unittest.TestCase):
    def test_le_tredici_capacita_sono_nel_catalogo(self):
        catalogo = tomllib.loads((ROOT / "sistemi" / "catalogo.toml").read_text(encoding="utf-8"))["capacita"]
        self.assertEqual(len(c.CAPACITA), 13)
        for breve, completo in c.CAPACITA.items():
            self.assertIn(completo, catalogo, breve)

    def test_risolvi_accetta_nome_breve_completo_e_trattino_basso(self):
        self.assertEqual(c.risolvi("condizioni"), "regole.condizioni")
        self.assertEqual(c.risolvi("regole.condizioni"), "regole.condizioni")
        self.assertEqual(c.risolvi("veleni-malattie"), "regole.veleni_malattie")
        self.assertEqual(c.risolvi("Veleni_Malattie"), "regole.veleni_malattie")
        self.assertIsNone(c.risolvi("zzz"))

    def test_voci_da_dizionario_lista_di_dizionari_e_lista_di_stringhe(self):
        v = c.voci({"condizioni": {"blinded": {"fonte": "x"}}})
        self.assertEqual([(x.collezione, x.nome) for x in v], [("condizioni", "blinded")])
        v = c.voci({"trappole": [{"nome": "Fossa", "cr": 1}]})
        self.assertEqual((v[0].collezione, v[0].nome, v[0].valore["cr"]), ("trappole", "Fossa", 1))
        v = c.voci({"condizioni": ["Blinded", "Deafened"]})
        self.assertEqual([x.nome for x in v], ["Blinded", "Deafened"])
        self.assertIsNone(v[0].valore)

    def test_voci_una_collezione_a_dizionario_di_liste_diventa_una_voce_per_chiave(self):
        v = c.voci({"magia": {"durate": ["a", "b"], "bersagli": ["c"]}})
        self.assertEqual([x.nome for x in v], ["durate", "bersagli"])

    def test_cerca_esatta_senza_maiuscole_prima_della_parziale(self):
        v = c.voci({"t": [{"nome": "Fossa"}, {"nome": "Fossa con punte"}]})
        self.assertEqual([x.nome for x in c.cerca(v, "fossa")], ["Fossa"])

    def test_cerca_parziale_univoca_e_ambigua(self):
        v = c.voci({"t": [{"nome": "Fossa con punte"}, {"nome": "Ghigliottina"}, {"nome": "Fossa d'acido"}]})
        self.assertEqual([x.nome for x in c.cerca(v, "ghigl")], ["Ghigliottina"])
        self.assertEqual(len(c.cerca(v, "fossa")), 2)
        self.assertEqual(c.cerca(v, "zzz"), [])

    def test_cerca_esatta_in_piu_collezioni_le_restituisce_tutte(self):
        v = c.voci({"a": [{"nome": "Fame"}], "b": [{"nome": "fame"}]})
        self.assertEqual(len(c.cerca(v, "FAME")), 2)

    def test_formatta_una_tabella_a_righe(self):
        v = c.voci({"tabelle": [{"nome": "T", "colonne": ["A", "B"], "righe": [["1", "2"]]}]})[0]
        testo = c.formatta(v)
        self.assertIn("T", testo.splitlines()[0])
        self.assertIn("A | B", testo)
        self.assertIn("1 | 2", testo)


class TestComando(unittest.TestCase):
    def test_senza_argomenti_elenca_le_tredici_capacita_e_i_sistemi(self):
        rc, out, _ = lancia()
        self.assertEqual(rc, 0)
        for breve in c.CAPACITA:
            self.assertIn(breve, out)

    def test_elenco_delle_chiavi_senza_argomento(self):
        rc, out, _ = lancia("condizioni")
        self.assertEqual(rc, 0)
        self.assertIn("blinded", out)

    def test_voce_per_nome_senza_maiuscole(self):
        rc, out, _ = lancia("condizioni", "BLINDED")
        self.assertEqual(rc, 0)
        self.assertIn("blinded", out.lower())

    def test_voce_per_nome_parziale_univoca(self):
        rc, out, _ = lancia("trappole", "basic arrow")
        self.assertEqual(rc, 0)
        self.assertIn("Basic Arrow Trap", out)
        self.assertIn("disattiva_cd", out)

    def test_nome_ambiguo_elenca_i_candidati_ed_esce_1(self):
        rc, out, err = lancia("trappole", "trap")
        self.assertEqual(rc, 1)
        self.assertIn("più voci", out + err)
        self.assertIn("Basic Arrow Trap", out + err)

    def test_nome_inesistente_esce_1(self):
        rc, out, err = lancia("trappole", "zzzzzz")
        self.assertEqual(rc, 1)
        self.assertIn("nessuna voce", out + err)

    def test_capacita_sconosciuta_esce_2(self):
        rc, _, err = lancia("zzz")
        self.assertEqual(rc, 2)
        self.assertIn("sconosciuta", err)

    def test_sistema_sconosciuto_esce_2(self):
        rc, _, err = lancia("condizioni", "--sistema", "zzz")
        self.assertEqual(rc, 2)
        self.assertIn("sistema", err)

    def test_non_supportato_esce_3_col_motivo_del_plugin(self):
        rc, out, err = lancia("archetipi", "--sistema", "dnd35")
        self.assertEqual(rc, 3)
        self.assertIn("non supportat", err)
        self.assertIn("PF1e", err)

    def test_non_supportato_anche_per_i_sistemi_minimi(self):
        for s in ("dnd5e", "pf2e"):
            rc, _, err = lancia("ambienti", "--sistema", s)
            self.assertEqual(rc, 3, s)
            self.assertIn("non supportat", err)

    def test_ambienti_gmg_si_vedono_col_libro(self):
        rc, out, _ = lancia("ambienti", "--sistema", "pf1e")
        self.assertEqual(rc, 0)
        for nome in ("Bad Air", "Volcanoes", "Gravity", "Erratic Time"):
            self.assertIn(nome, out)
        rc, out, _ = lancia("ambienti", "Volcanoes", "--sistema", "pf1e")
        self.assertEqual(rc, 0)
        self.assertIn("libro: gmg", out)
        self.assertIn("12d6", out)
        rc, out, _ = lancia("ambienti", "Erratic Time", "--sistema", "pf1e")
        self.assertEqual(rc, 0)
        self.assertIn("91-100 | 1 round | 1 day", out)

    def test_i_sistemi_minimi_leggono_le_condizioni_come_lista_di_nomi(self):
        for s in ("dnd5e", "pf2e"):
            rc, out, _ = lancia("condizioni", "blinded", "--sistema", s)
            self.assertEqual(rc, 0, s)
            self.assertIn("Blinded", out)

    def test_l_intestazione_non_somma_collezioni_in_silenzio(self):
        """PF2e ha tre liste (42, 1, 14): l'intestazione le dice, non mostra un 57 senza spiegazione."""
        rc, out, _ = lancia("condizioni", "--sistema", "pf2e")
        self.assertEqual(rc, 0)
        self.assertIn("44 voci in condizioni 42, legacy 1, avventura_per_fonte 1", out.splitlines()[0])
        rc, out, _ = lancia("condizioni", "--sistema", "dnd5e")
        self.assertNotIn(" in ", out.splitlines()[0])

    def test_json_e_una_sola_struttura(self):
        rc, out, _ = lancia("trappole", "basic arrow", "--json")
        self.assertEqual(rc, 0)
        d = json.loads(out)
        self.assertEqual(d["capacita"], "regole.trappole")
        self.assertEqual(d["sistema"], "dnd35")
        self.assertEqual(d["voci"][0]["nome"], "Basic Arrow Trap")

    def test_ogni_capacita_ogni_sistema_esce_0_o_3_come_dice_il_plugin(self):
        """L'esito non si inventa: segue il modo dichiarato in `sistema.toml`."""
        for breve, completo in c.CAPACITA.items():
            for s in SISTEMI:
                with self.subTest(breve=breve, sistema=s):
                    rc, out, _ = lancia(breve, "--sistema", s)
                    modo = sistemi.capacita(s, completo).modo
                    if modo == "dati":
                        self.assertEqual(rc, 0)
                        self.assertTrue(out.strip())
                    else:
                        self.assertEqual((rc, modo), (3, "non_supportato"))

    def test_ogni_voce_di_ogni_elenco_si_ritrova_per_nome(self):
        """Dall'elenco alla voce: il nome stampato nell'elenco apre la sua voce (campione per capacità)."""
        for breve, completo in c.CAPACITA.items():
            for s in ("dnd35", "pf1e"):
                if sistemi.capacita(s, completo).modo != "dati":
                    continue
                with self.subTest(breve=breve, sistema=s):
                    v = c.voci(sistemi.dati(s, completo))
                    self.assertTrue(v)
                    ultima = v[-1]
                    trovate = c.cerca(v, ultima.nome)
                    self.assertIn(ultima.nome, [x.nome for x in trovate])


class TestOggettiEpici(unittest.TestCase):
    """R-398: il lettore mostra gli oggetti magici epici e le classi di prestigio epiche."""

    def test_oggetti_epici_per_nome(self):
        rc, out, _ = lancia("epico", "antimagic armor")
        self.assertEqual(rc, 0)
        self.assertIn("[oggetti] Antimagic Armor", out)
        self.assertIn("prezzo_mo: 871500", out)

    def test_oggetti_epici_e_classi_di_prestigio_nell_elenco(self):
        rc, out, _ = lancia("epico")
        self.assertEqual(rc, 0)
        for collezione in ("oggetti (120)", "tabelle_oggetti (", "classi_prestigio (21)"):
            self.assertIn(collezione, out)

    def test_oggetti_epici_tabella_dei_prezzi_base(self):
        rc, out, _ = lancia("epico", "Epic Weapons")
        self.assertEqual(rc, 0)
        self.assertIn("+11 | +2,420,000 gp", out)


class TestDmPassaDall_Esecutore(unittest.TestCase):
    def test_lo_strumento_e_nel_catalogo_dell_esecutore(self):
        self.assertIn("regola_consulta", esecutore.carica())

    def test_dm_regola_chiama_l_esecutore_con_lo_strumento_e_gli_argomenti(self):
        import dm
        busta = {"versione": 1, "tool": "regola_consulta", "ok": True, "codice": 0,
                 "stdout": "ciao\n", "stderr": "", "errore": None, "messaggio": None}
        with mock.patch.object(esecutore, "chiama", return_value=busta) as m:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = dm.main(["regola", "trappole", "basic arrow", "--sistema", "pf1e"])
        self.assertEqual(rc, 0)
        nome, args = m.call_args.args[1], m.call_args.args[2]
        self.assertEqual(nome, "regola_consulta")
        self.assertEqual(args, {"capacita": "trappole", "chiave": "basic arrow", "sistema": "pf1e"})
        self.assertEqual(out.getvalue(), "ciao\n")

    def test_dm_regola_riporta_il_codice_di_uscita_e_stderr(self):
        import dm
        busta = {"versione": 1, "tool": "regola_consulta", "ok": False, "codice": 3,
                 "stdout": "", "stderr": "non supportato\n", "errore": None, "messaggio": None}
        with mock.patch.object(esecutore, "chiama", return_value=busta):
            err = io.StringIO()
            with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                rc = dm.main(["regola", "archetipi", "--sistema", "dnd35"])
        self.assertEqual(rc, 3)
        self.assertIn("non supportato", err.getvalue())

    def test_dm_regola_un_rifiuto_dell_esecutore_esce_2_col_messaggio(self):
        import dm
        busta = {"versione": 1, "tool": "regola_consulta", "ok": False, "codice": None,
                 "stdout": "", "stderr": "", "errore": "rifiuto", "messaggio": "no"}
        with mock.patch.object(esecutore, "chiama", return_value=busta):
            err = io.StringIO()
            with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                rc = dm.main(["regola", "condizioni"])
        self.assertEqual(rc, 2)
        self.assertIn("no", err.getvalue())

    def test_dm_regola_di_verita_da_riga_di_comando(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "dm.py"), "regola",
                            "condizioni", "blinded"], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("blinded", r.stdout.lower())
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "dm.py"), "regola",
                            "archetipi", "--sistema", "dnd35"], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 3)

    def test_json_senza_argomenti_elenca_le_capacita(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "dm.py"), "regola", "--json"],
                           capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stderr)
        d = json.loads(r.stdout)
        self.assertEqual(len(d["capacita"]), 13)
        self.assertIn("dnd35", d["capacita"]["trappole"])
        self.assertNotIn("dnd5e", d["capacita"]["trappole"])

    def test_una_chiave_vuota_non_diventa_l_elenco_in_silenzio(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "dm.py"), "regola", "condizioni", ""],
                           capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 2)
        self.assertIn("vuota", r.stderr)


class TestProsaPf1e(unittest.TestCase):
    """R-325: le regole in prosa di PF1e (lotto 20 per il 3.5) si leggono con `dm.py regola tabelle-gioco`."""

    def test_prosa_pf1e_il_lettore_mostra_dodici_attacchi_e_le_portate(self):
        rc, out, _ = lancia("tabelle-gioco", "--sistema", "pf1e")
        self.assertEqual(rc, 0)
        self.assertIn("attacchi_speciali 12", out)
        self.assertIn("portate 3", out)
        self.assertIn("magia 3", out)

    def test_prosa_pf1e_una_voce_si_trova_per_nome(self):
        rc, out, _ = lancia("tabelle-gioco", "Bull Rush", "--sistema", "pf1e")
        self.assertEqual(rc, 0)
        self.assertIn("Bull Rush", out)
        self.assertIn("testo_cita_aoo", out)


if __name__ == "__main__":
    unittest.main()
