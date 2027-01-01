"""registro_versioni.py: ogni versione ha un codice e una riga (R-446).

I test girano su registri, code, cartelle condivise e repository finti: niente
rete, niente /mnt vero.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import registro_versioni as R  # noqa: E402

ID = "cmsg_0123abcDEF"


def voce(codice="NOME v1", **sopra) -> dict:
    v = {"codice": codice, "che_cosa": "una cosa", "data": "2027-01-01", "stato": "bozza",
         "approvata_da_jfs": False, "su_main": False, "percorso": "cartella/file.pdf",
         "thread": "Un thread", "prossimo": "mostrarla"}
    v.update(sopra)
    return v


def approvata(codice="SI v1", **sopra) -> dict:
    sopra.setdefault("link", ID)
    return voce(codice, stato="approvata", approvata_da_jfs=True, **sopra)


def registro(*voci, **sopra) -> dict:
    d = {"rapporto_settimanale": False, "voci": list(voci)}
    d.update(sopra)
    return d


def lancia(*argv) -> "tuple[int, str]":
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        codice = R.main([str(a) for a in argv])
    return codice, out.getvalue()


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.reg = self.tmp / "registro.json"
        self.pag = self.tmp / "PAGINA.md"
        self.coda = self.tmp / "coda"
        self.coda.mkdir()

    def scrivi(self, dati):
        self.reg.write_text(json.dumps(dati, ensure_ascii=False), encoding="utf-8")

    def cli(self, *argv):
        return lancia("--registro", self.reg, "--uscita", self.pag, "--coda", self.coda,
                      "--radice", self.tmp, *argv)


class TestValida(unittest.TestCase):
    def errori(self, *voci):
        return "\n".join(R.valida(registro(*voci), ROOT))

    def test_registro_buono(self):
        self.assertEqual(self.errori(voce("S1"), voce("NOME v2"), approvata()), "")

    def test_codice_ripetuto(self):
        self.assertIn("ripetuto", self.errori(voce("S1"), voce("S1")))

    def test_alias_conta_come_codice(self):
        self.assertIn("ripetuto", self.errori(voce("REPARTO v1", alias=["S5"]), voce("S5")))

    def test_forma_del_codice(self):
        self.assertIn("codice", self.errori(voce("nome senza versione")))

    def test_si_senza_link(self):
        v = approvata()
        del v["link"]
        self.assertIn("link", self.errori(v))

    def test_link_che_non_e_un_id(self):
        self.assertIn("link", self.errori(approvata(link="a voce")))

    def test_stato_ignoto(self):
        self.assertIn("stato", self.errori(voce(stato="quasi")))

    def test_stato_approvata_senza_si(self):
        self.assertIn("approvata", self.errori(voce(stato="approvata")))

    def test_su_main_senza_pr(self):
        self.assertIn("PR", self.errori(voce(su_main=True)))

    def test_dati_obbligatori_che_non_esiste(self):
        e = self.errori(voce(dati_obbligatori="docs/reference/dati-obbligatori/no.toml"))
        self.assertIn("non esiste", e)

    def test_dati_obbligatori_in_lista(self):
        buona = "docs/reference/dati-obbligatori/eroe-yrsa.toml"
        self.assertEqual(self.errori(voce(dati_obbligatori=[buona, buona.replace("yrsa", "nala")])), "")
        self.assertIn("non esiste", self.errori(voce(dati_obbligatori=[buona, buona.replace("yrsa", "no")])))
        self.assertIn("dati_obbligatori", self.errori(voce(dati_obbligatori=[])))

    def test_la_forma_dalla_s26_in_poi(self):
        lista = "docs/reference/dati-obbligatori/eroe-yrsa.toml"
        self.assertEqual(self.errori(voce("S26", dati_obbligatori=lista, forma=True),
                                     voce("S2", dati_obbligatori=lista)), "")
        self.assertIn("forma", self.errori(voce("S27", dati_obbligatori=lista)))
        self.assertIn("forma", self.errori(voce("S2", dati_obbligatori=lista, forma=True)))
        self.assertIn("forma", self.errori(voce("S26", dati_obbligatori=lista, forma="si")))

    def test_dati_obbligatori_fuori_posto(self):
        self.assertIn("dati-obbligatori", self.errori(voce(dati_obbligatori="scripts/tools.manifest.json")))

    def test_email(self):
        self.assertIn("email", self.errori(voce(che_cosa="scrivi a uno@esempio.it")))

    def test_campo_mancante_e_campo_ignoto(self):
        v = voce(altro="x")
        del v["thread"]
        e = self.errori(v)
        self.assertIn("thread", e)
        self.assertIn("altro", e)


class TestCheckEPagina(Base):
    def test_check_esce_1_sui_quattro_difetti(self):
        senza = approvata()
        del senza["link"]
        for voci in ([voce("S1"), voce("S1")], [senza], [voce(stato="boh")],
                     [voce(dati_obbligatori="docs/reference/dati-obbligatori/no.toml")]):
            self.scrivi(registro(*voci))
            self.assertEqual(self.cli("--check")[0], 1, voci)

    def test_genera_poi_check_passa_e_una_pagina_vecchia_no(self):
        self.scrivi(registro(voce()))
        self.assertEqual(self.cli()[0], 0)
        self.assertEqual(self.cli("--check")[0], 0)
        self.scrivi(registro(voce(), voce("ALTRA v1")))
        codice, out = self.cli("--check")
        self.assertEqual(codice, 1)
        self.assertIn("rigenera", out)

    def test_tre_conteggi_in_testa_poi_le_tabelle(self):
        dati = registro(approvata(), approvata("MAIN v1", su_main=True, pr="#12"),
                        voce("DOM v1", aspetta_jfs="quale?"), voce("RIS v1", a_rischio="solo in locale"))
        testo = R.pagina(dati)
        testa = testo[:testo.index("\n## ")]
        self.assertIn("**1** approvate e non su main", testa)
        self.assertIn("**1** aspettano Jfs", testa)
        self.assertIn("**1** rischiano di perdersi", testa)
        for c in ("SI v1", "MAIN v1", "DOM v1", "RIS v1"):
            self.assertIn(c, testo)


class TestCoda(Base):
    def metti(self, nome, *voci):
        (self.coda / nome).write_text(json.dumps({"voci": list(voci)}), encoding="utf-8")

    def voci(self):
        return json.loads(self.reg.read_text(encoding="utf-8"))["voci"]

    def test_porta_una_riga_nuova_ed_e_ripetibile(self):
        self.scrivi(registro(voce("S1")))
        self.metti("un-thread.json", voce("S2"))
        self.assertEqual(self.cli("--porta-coda")[0], 0)
        self.assertEqual([v["codice"] for v in self.voci()], ["S1", "S2"])
        self.assertEqual(self.cli("--porta-coda")[0], 0)
        self.assertEqual(len(self.voci()), 2)
        self.assertIn("S2", self.pag.read_text(encoding="utf-8"))

    def test_la_risposta_di_jfs_aggiorna_la_riga_e_resta_ripetibile(self):
        self.scrivi(registro())
        si = {"codice": "S2", "aggiorna": True, "quando": "2027-01-02", "stato": "approvata",
              "approvata_da_jfs": True, "link": ID}
        self.metti("un-thread.json", voce("S2"), si)
        self.assertEqual(self.cli("--porta-coda")[0], 0)
        self.assertTrue(self.voci()[0]["approvata_da_jfs"])
        self.assertEqual(self.cli("--porta-coda")[0], 0)
        self.assertTrue(self.voci()[0]["approvata_da_jfs"])

    def test_un_aggiornamento_vecchio_non_torna_indietro(self):
        self.scrivi(registro(voce("S2", stato="superata", aggiornata="2027-01-05")))
        self.metti("a.json", {"codice": "S2", "aggiorna": True, "quando": "2027-01-02", "stato": "mostrata"})
        self.assertEqual(self.cli("--porta-coda")[0], 0)
        self.assertEqual(self.voci()[0]["stato"], "superata")

    def test_un_codice_non_si_riusa(self):
        self.scrivi(registro(voce("S1")))
        prima = self.reg.read_text(encoding="utf-8")
        self.metti("a.json", voce("S1", che_cosa="un'altra cosa"))
        codice, out = self.cli("--porta-coda")
        self.assertEqual(codice, 1)
        self.assertIn("S1", out)
        self.assertEqual(self.reg.read_text(encoding="utf-8"), prima)

    def test_si_senza_link_non_entra(self):
        self.scrivi(registro(voce("S1")))
        self.metti("a.json", {"codice": "S1", "aggiorna": True, "quando": "2027-01-02",
                              "approvata_da_jfs": True})
        self.assertEqual(self.cli("--porta-coda")[0], 1)

    def test_check_coda_nome_file_e_json_rotto(self):
        self.scrivi(registro())
        (self.coda / "README.md").write_text("formato\n", encoding="utf-8")
        self.assertEqual(self.cli("--check-coda")[0], 0)
        self.metti("Nome Storto.json", voce("S1"))
        (self.coda / "rotto.json").write_text("{", encoding="utf-8")
        codice, out = self.cli("--check-coda")
        self.assertEqual(codice, 1)
        self.assertIn("nome-storto", out)
        self.assertIn("rotto.json", out)


class TestSenzaRiga(Base):
    def setUp(self):
        super().setUp()
        self.mnt = self.tmp / "mnt"
        for d in ("nominata", "orfana", "memoria-storica-coda", "nominata-no"):
            (self.mnt / d).mkdir(parents=True)
        (self.mnt / "nominata" / "dentro").mkdir()
        (self.mnt / "nominata" / "dentro" / "a.bundle").write_bytes(b"x")
        (self.mnt / "nominata" / "dentro" / "visto.bundle").write_bytes(b"x")
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")

        def git(*a):
            subprocess.run(["git", *a], cwd=self.repo, check=True, capture_output=True, env=env)
        git("init", "-q", "-b", "main")
        git("commit", "-q", "--allow-empty", "-m", "base")
        git("update-ref", "refs/remotes/origin/main", "HEAD")
        git("commit", "-q", "--allow-empty", "-m", "due")
        git("update-ref", "refs/remotes/origin/claude/senza-pr", "HEAD")
        git("update-ref", "refs/remotes/origin/claude/nel-registro", "HEAD")
        git("update-ref", "refs/remotes/origin/claude/con-pr", "HEAD")
        git("checkout", "-q", "-b", "claude/solo-locale")
        git("commit", "-q", "--allow-empty", "-m", "tre")
        self.prs = self.tmp / "prs.json"
        self.prs.write_text(json.dumps([
            {"number": 1, "title": "bozza orfana", "headRefName": "claude/con-pr", "isDraft": True},
            {"number": 2, "title": "bozza con riga", "headRefName": "x", "isDraft": True},
        ]), encoding="utf-8")
        self.scrivi(registro(
            voce("S1", percorso="nominata/dentro/visto.bundle", pr="#2"),
            voce("S2", percorso="ramo claude/nel-registro")))

    def test_elenca_solo_cio_che_non_ha_una_riga(self):
        codice, out = lancia("--registro", self.reg, "--radice", self.repo, "--mnt", self.mnt,
                             "--pr-json", self.prs, "--senza-riga", "--json")
        self.assertEqual(codice, 0, out)
        r = json.loads(out)
        self.assertEqual([p["numero"] for p in r["pr_bozza"]], [1])
        self.assertEqual(r["rami_senza_pr"], ["claude/senza-pr"])
        self.assertEqual(r["rami_locali"], [{"nome": "claude/solo-locale", "commit": 1}])
        self.assertEqual(r["cartelle"], ["nominata-no", "orfana"])
        self.assertEqual(r["bundle"], ["nominata/dentro/a.bundle"])

    def test_senza_rete_e_senza_cartella_lo_dice(self):
        codice, out = lancia("--registro", self.reg, "--radice", self.repo,
                             "--mnt", self.tmp / "non-c-e", "--offline", "--senza-riga")
        self.assertEqual(codice, 0, out)
        self.assertIn("non misurat", out)


class TestRapporto(Base):
    def test_spento_di_default_e_dice_come_accenderlo(self):
        self.scrivi(registro(approvata()))
        codice, out = self.cli("--rapporto", "--offline")
        self.assertEqual(codice, 0)
        self.assertIn('"rapporto_settimanale": true', out)
        self.assertNotIn("SI v1", out)

    def test_acceso_mette_in_testa_le_approvate_e_conta_la_coda(self):
        self.scrivi(registro(approvata(), rapporto_settimanale=True))
        (self.coda / "a.json").write_text(json.dumps({"voci": [approvata("CODA v1")]}), encoding="utf-8")
        prima = self.reg.read_text(encoding="utf-8")
        codice, out = self.cli("--rapporto", "--offline", "--mnt", self.tmp / "no")
        self.assertEqual(codice, 0, out)
        self.assertLess(out.index("approvate e non su main"), out.index("Senza riga"))
        self.assertIn("SI v1", out)
        self.assertIn("CODA v1", out)
        self.assertEqual(self.reg.read_text(encoding="utf-8"), prima, "il rapporto non scrive")

    def test_forza_lo_accende_una_volta(self):
        self.scrivi(registro(approvata()))
        self.assertIn("SI v1", self.cli("--rapporto", "--forza", "--offline", "--mnt", self.tmp / "no")[1])


class TestRegistroVero(unittest.TestCase):
    def test_il_registro_del_repo_e_valido_e_la_pagina_allineata(self):
        codice, out = lancia("--check")
        self.assertEqual(codice, 0, out)


if __name__ == "__main__":
    unittest.main()
