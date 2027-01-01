"""Ciò che un client non deve ottenere dal server: fuori dal repo, eseguibili, rete, scritture.

**Le prove di rifiuto non lanciano niente.** Passano dal server vero, con le sue difese,
ma il lancio è sostituito da una sentinella: se una difesa manca la prova fallisce, e
nessun `gh`, `kaggle` o script di scrittura parte davvero.
"""
from __future__ import annotations

import ast
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import mcp_server  # noqa: E402
from dmcore import esecutore as e  # noqa: E402

CATALOGO = e.carica()


class Lanciato(AssertionError):
    """La chiamata ha passato le difese ed è arrivata al lancio."""


def _sentinella(_t, argv, *_a, **_k):
    raise Lanciato(f"il server avrebbe lanciato: {argv[1:]}")


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def chiedi(self, nome: str, argomenti: dict, scrittura: bool = False):
        server = mcp_server.Server(CATALOGO, scrittura=scrittura)
        with mock.patch.object(mcp_server, "esegui", _sentinella):
            return server.tools_call({"name": nome, "arguments": argomenti})

    def rifiutato(self, nome: str, argomenti: dict, scrittura: bool = False, dice: str = "") -> None:
        with self.assertRaises(e.Rifiuto) as ctx:
            self.chiedi(nome, argomenti, scrittura)
        self.assertIn(dice, str(ctx.exception))

    def ammesso(self, nome: str, argomenti: dict, scrittura: bool = False) -> None:
        with self.assertRaises(Lanciato):
            self.chiedi(nome, argomenti, scrittura)


class TestComeAccendere(Base):
    """Il rifiuto della sola lettura dice che cosa è negato e come si accende il permesso."""

    COMANDI = ("python3 scripts/mcp_server.py --allow-write",
               "python3 scripts/mcp_server_sdk.py --allow-write",
               "python3 scripts/dm.py api --allow-write",
               "python3 -m interfacce.locale")

    def messaggio(self, nome: str, argomenti: dict, scrittura: bool = False) -> str:
        with self.assertRaises(e.Rifiuto) as ctx:
            self.chiedi(nome, argomenti, scrittura)
        return str(ctx.exception)

    def test_ogni_rifiuto_della_sola_lettura_dice_come_accendere(self):
        casi = {
            "scrive canone": ("session_wizard", {}),
            "tool non ammesso": ("render_map_svg", {}),
            "argomento non ammesso": ("validate_booklets", {"stampa": True}),
        }
        for caso, (nome, argomenti) in casi.items():
            with self.subTest(caso):
                testo = self.messaggio(nome, argomenti)
                self.assertIn(nome, testo)
                for atteso in (*self.COMANDI, "DM_API_TOKEN", "tutta la sessione"):
                    self.assertIn(atteso, testo)

    def test_i_rami_a_secco_scrittura_valore_e_richiesto(self):
        finti = {"id": "finto", "path": "x.py", "language": "python", "args": [
            {"name": "modo", "type": "string", "choices": ["a", "b"]},
            {"name": "--prova", "type": "flag"}, {"name": "--scrivi", "type": "flag"}]}
        casi = {
            "a secco": ({"mcp_a_secco": ["--prova"]}, {}, {}),
            "mcp_scrittura": ({"mcp_scrittura": ["--scrivi"]}, {"scrivi": True}, {}),
            "valore": ({}, {"modo": "b"}, {"finto": {"scelte": {"modo": ["a"]}}}),
            "richiesto": ({}, {}, {"finto": {"richiesti": ["prova"]}}),
        }
        for caso, (effetti, argomenti, voci) in casi.items():
            with self.subTest(caso), mock.patch.object(e, "ammessi", lambda v=voci: v):
                with self.assertRaises(e.Rifiuto) as ctx:
                    e.controlla({"finto": {**finti, "side_effects": effetti}}, "finto", argomenti)
                self.assertIn(self.COMANDI[0], str(ctx.exception))
                self.assertIn("tutta la sessione", str(ctx.exception))

    def test_mcp_vietati_non_suggerisce_il_permesso(self):
        vietato = {"id": "finto", "path": "x.py", "language": "python",
                   "args": [{"name": "--installa", "type": "flag"}],
                   "side_effects": {"mcp_vietati": ["--installa"]}}
        with self.assertRaises(e.Rifiuto) as ctx:
            e.controlla({"finto": vietato}, "finto", {"installa": True}, True)
        self.assertNotIn(self.COMANDI[0], str(ctx.exception))

    def test_con_allow_write_mappe_e_booklet_partono(self):
        # la riga «Attivare mappe e booklet» di GUIDA-INTERFACCIA-LOCALE
        manifest = ("10-stand-alone/Il-Drappo-di-Tarsilia/homebrew/"
                    "DRAPPO-BOOKLET-GIOCATORI.manifest.json")
        for nome, argomenti in (("render_map_svg", {"files": ["README.md"]}),
                                ("export_uvtt", {"file": "README.md"}),
                                ("export_map_png", {"svg": "README.md"}),
                                ("build_booklet_html", {"manifest": manifest}),
                                ("export_booklet_typst", {"manifest": manifest})):
            with self.subTest(nome):
                self.rifiutato(nome, argomenti, dice="--allow-write")
                self.ammesso(nome, argomenti, scrittura=True)

    def test_i_comandi_suggeriti_hanno_davvero_quel_flag(self):
        for comando in self.COMANDI[:3]:
            with self.subTest(comando):
                argv = comando.split()
                argv[0] = sys.executable
                r = subprocess.run([*argv[:-1], "--help"], cwd=ROOT, capture_output=True, text=True,
                                   timeout=60)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertIn("--allow-write", r.stdout)
        self.assertTrue((ROOT / "interfacce" / "locale" / "__main__.py").is_file())


class TestIlSottocomandoSiDice(Base):
    """Senza il sottocomando argparse lo prende da un posizionale, che nessuno ha controllato."""

    @staticmethod
    def con_sottocomando() -> dict:
        return {n: a for n in e.ammessi() for a in CATALOGO[n].get("args", []) if a["type"] == "subcommand"}

    def test_omesso_vuoto_e_travestito_da_percorso_non_partono(self):
        tool = self.con_sottocomando()
        self.assertIn("campaign_branch", tool)
        for nome, a in tool.items():
            chiave = e.mcp_key(a["name"])
            ammessi = e.ammessi()[nome]["scelte"][a["name"]]
            posizionali = [e.mcp_key(x["name"]) for x in CATALOGO[nome]["args"]
                           if not x["name"].startswith("-") and x["type"] != "subcommand"]
            for vietato in sorted(set(a["choices"]) - set(ammessi)):
                casi = {"comando ./x": {chiave: f"./{vietato}"}, "comando [./x]": {chiave: [f"./{vietato}"]}}
                for p in posizionali:
                    casi[f"omesso, {p}=./x"] = {p: [f"./{vietato}"]}
                    casi[f"[], {p}=./x"] = {chiave: [], p: [f"./{vietato}"]}
                    casi[f"omesso, {p}=x"] = {p: [vietato]}
                for caso, argomenti in casi.items():
                    with self.subTest(tool=nome, vietato=vietato, caso=caso):
                        self.rifiutato(nome, argomenti)
            for caso, argomenti in {"omesso": {}, "[]": {chiave: []},
                                    "due": {chiave: [ammessi[0], ammessi[0]]}}.items():
                with self.subTest(tool=nome, caso=caso):
                    self.rifiutato(nome, argomenti)

    def test_un_valore_ammesso_parte_anche_in_lista(self):
        for nome, a in self.con_sottocomando().items():
            valore = e.ammessi()[nome]["scelte"][a["name"]][0]
            for v in (valore, [valore]):
                with self.subTest(tool=nome, valore=v):
                    self.ammesso(nome, {e.mcp_key(a["name"]): v})

    def test_mcp_vietati_vale_anche_per_un_percorso_travestito(self):
        # con --allow-write: «./sana» diventa «sana» solo dopo la normalizzazione del percorso
        for nome, argomenti in (("stato_compito", {"file": "./sana"}),
                                ("bundle_offline", {"bundle": "./installa"}),
                                ("contatore_token", {"file": ["./sonda"]})):
            with self.subTest(nome):
                self.rifiutato(nome, argomenti, scrittura=True, dice="mcp_vietati")

    def test_ciclo_prosa_non_prende_il_sottocomando_dal_file(self):
        casi = ({"file": ["./rigenera", "README.md"]}, {"comando": [], "file": ["./rigenera"]})
        for argomenti in casi:
            with self.subTest(argomenti=argomenti):
                self.rifiutato("ciclo_prosa", argomenti)
                # anche se qualcuno lo rimettesse fra gli ammessi
                voce = {"ciclo_prosa": {"argomenti": ["file"], "scelte": {"comando": ["segnala"]}}}
                with mock.patch.object(e, "ammessi", lambda v=voce: v):
                    self.rifiutato("ciclo_prosa", argomenti)


class TestSottocomandi(Base):
    def test_ogni_sottocomando_del_catalogo_ha_un_elenco_chiuso(self):
        aperti = [f"{n}:{a['name']}" for n, t in CATALOGO.items() for a in t.get("args", [])
                  if a["type"] == "subcommand" and not a.get("choices")]
        self.assertEqual(aperti, [])

    def test_due_argomenti_non_hanno_la_stessa_chiave(self):
        doppi = []
        for nome, t in CATALOGO.items():
            chiavi = [e.mcp_key(a["name"]) for a in t.get("args", [])]
            doppi += [f"{nome}:{k}" for k in set(chiavi) if chiavi.count(k) > 1]
        self.assertEqual(doppi, [])

    def test_un_sottocomando_senza_elenco_non_parte(self):
        t = {"id": "finto", "path": "x.py", "language": "python",
             "args": [{"name": "comando", "type": "subcommand"}]}
        with self.assertRaises(e.Rifiuto):
            e.costruisci(t, {"comando": "qualsiasi"})

    def test_ciclo_prosa_non_legge_fuori_dal_repo(self):
        self.rifiutato("ciclo_prosa", {"comando": "segnala", "file": [str(self.tmp / "segreto.md")]},
                       dice="esce dalla radice")

    def test_ciclo_prosa_non_scrive_fuori_dal_repo(self):
        self.rifiutato("ciclo_prosa", {"comando": "revisione", "file": ["README.md", "README.md"],
                                       "o": str(self.tmp / "uscita.md")},
                       scrittura=True, dice="esce dalla radice")

    def test_ciclo_prosa_chi_scrive_vuole_il_permesso(self):
        for comando in ("applica", "revisione", "lotto", "rigenera"):
            for valore in (comando, [comando]):
                with self.subTest(valore=valore):
                    argomenti = {"comando": valore, "file": ["README.md"]}
                    self.rifiutato("ciclo_prosa", argomenti, dice="--allow-write")
                    self.ammesso("ciclo_prosa", argomenti, scrittura=True)

    def test_ciclo_prosa_la_lettura_vuole_il_permesso(self):
        argv = e.costruisci(CATALOGO["ciclo_prosa"], {"comando": "segnala", "file": ["README.md"]})
        self.assertEqual(argv[-3:], ["segnala", "--", "README.md"])
        # negato in sola lettura: con il sottocomando facoltativo, un file poteva prenderne il posto
        self.rifiutato("ciclo_prosa", {"comando": "segnala", "file": ["README.md"]}, dice="--allow-write")
        self.ammesso("ciclo_prosa", {"comando": "segnala", "file": ["README.md"]}, scrittura=True)

    def test_nessun_token_di_comando_libero(self):
        for nome in ("ciclo_prosa", "banco_prosa_locale", "cieco_versioni", "migliora_prosa",
                     "contatore_token", "prove_skill"):
            for valore in ("--help", "/etc/passwd", "../x"):
                with self.subTest(nome=nome, valore=valore):
                    chiave = "azione" if nome == "contatore_token" else "comando"
                    self.rifiutato(nome, {chiave: valore}, scrittura=True, dice=f"«{chiave}»")

    def test_un_posizionale_che_comincia_per_trattino_non_passa(self):
        bersaglio = self.tmp / "m.md"
        self.rifiutato("memoria_storica", {"parole": [f"--confronta-memoria={bersaglio}"]}, dice="«-»")
        self.rifiutato("release_plan", {"VERSIONE": "--pull-request"}, scrittura=True, dice="«-»")


    def test_le_opzioni_che_scrivono_un_percorso_restano_nel_repo(self):
        for nome, argomenti in (("milestone_pr", {"prova": True, "tsv": str(self.tmp / "p.tsv")}),
                                ("prove_skill", {"comando": "prepara", "uscita": str(self.tmp / "piano")}),
                                ("prove_skill", {"comando": "esito", "piano": str(self.tmp)})):
            with self.subTest(nome=nome, argomenti=sorted(argomenti)):
                self.rifiutato(nome, argomenti, scrittura=True, dice="esce dalla radice")


#: un flag con uno di questi nomi scrive: in un tool di lettura vuole il permesso
FLAG_DI_USCITA = re.compile(r"-o|--(out|outdir|output|uscita|installa|copia|tsv|svg|md|json-report|estrai|cache|render-md|"
                            r"scrivi.*|aggiorna.*|apply|applica|emit.*|apparato|includi)")


class TestNomiSemplici(Base):
    FUORI = ("../../x", "a/b", "..", "a\\b")

    def test_i_nomi_che_compongono_un_percorso_sono_semplici(self):
        for nome, argomenti, chiave in (("banco_prosa_locale", {"comando": "corsa"}, "etichetta"),
                                        ("banco_prosa_locale", {"comando": "coppie"}, "a"),
                                        ("banco_prosa_locale", {"comando": "coppie"}, "b"),
                                        ("prove_skill", {"comando": "esito"}, "giudizi")):
            for valore in self.FUORI:
                with self.subTest(nome=nome, chiave=chiave, valore=valore):
                    self.rifiutato(nome, {**argomenti, chiave: valore}, scrittura=True, dice="nome semplice")
        self.ammesso("banco_prosa_locale", {"comando": "corsa", "etichetta": "gemma-26.moe"}, scrittura=True)

    def test_anche_da_riga_di_comando(self):
        for script, resto in (("banco_prosa_locale.py", ["corsa", "--dry-run", "--etichetta=../../x"]),
                              ("banco_prosa_locale.py", ["coppie", "--a=../x", "--b=B-con-1", "-o", os.devnull]),
                              ("prove_skill.py", ["esito", "--piano", str(self.tmp), "--giudizi=../x.json"])):
            with self.subTest(script=script, resto=resto[-1]):
                r = subprocess.run([sys.executable, str(ROOT / "scripts" / script), *resto], cwd=ROOT,
                                   capture_output=True, text=True, timeout=60)
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("nome semplice", r.stderr)


class TestUscite(Base):
    """In sola lettura un tool non scrive dove dice il client; in `.git/` non scrive mai."""

    def test_ogni_flag_di_uscita_di_un_tool_di_lettura_vuole_il_permesso(self):
        scoperti = []
        for nome, t in sorted(CATALOGO.items()):
            if e.scrive(t):
                continue
            se = t["side_effects"]
            coperti = set(se.get("mcp_scrittura", [])) | set(se.get("mcp_vietati", []))
            for a in e.args_mcp(t):
                flag = a["name"].split("/")[0]
                uscita = FLAG_DI_USCITA.fullmatch(flag) or (flag == "--json" and a["type"] == "path")
                if uscita and flag not in coperti:
                    scoperti.append(f"{nome}:{flag}")
        self.assertEqual(scoperti, [])

    def test_le_uscite_chieste_in_sola_lettura_non_partono(self):
        for nome, argomenti in (("export_uvtt", {"file": "README.md", "o": "campaign"}),
                                ("coerenza_campagna", {"cmd": "tutto", "out": "campaign"}),
                                ("collaudo_mappe", {"json": "campaign/state.yaml"}),
                                ("extract_statblocks", {"apply": True}),
                                ("banco_prosa_locale", {"comando": "corsa"}),
                                ("migliora_prosa", {"comando": "dataset"}),
                                ("contatore_token", {"azione": "calibra", "scrivi": True}),
                                ("contatore_token", {"installa": "scripts"}),
                                ("contatore_token", {"azione": "registra", "file": ["README.md"]}),
                                ("rami_git", {"copia": "campaign"}),
                                ("sveglia_coordinatore", {"threads": "README.md", "installa": "scripts"})):
            with self.subTest(nome=nome, argomenti=sorted(argomenti)):
                self.rifiutato(nome, argomenti, dice="--allow-write")
                self.ammesso(nome, argomenti, scrittura=True)

    def test_la_stessa_lettura_senza_uscita_parte(self):
        self.ammesso("export_uvtt", {"file": "README.md"}, scrittura=True)
        self.ammesso("collaudo_mappe", {})
        self.ammesso("extract_statblocks", {"check": True, "apply": False}, scrittura=True)

    def test_niente_dentro_git_nemmeno_in_scrittura(self):
        for nome, argomenti in (("export_uvtt", {"file": "README.md", "o": ".git/hooks"}),
                                ("coerenza_campagna", {"cmd": "tutto", "out": ".git"}),
                                ("collaudo_mappe", {"json": "scripts/../.git/hooks/pre-push"}),
                                ("export_map_png", {"svg": "README.md", "o": ".GIT/x.png"}),
                                ("dm_dossier", {"o": str(ROOT / ".git" / "config")})):
            with self.subTest(nome=nome, argomenti=sorted(argomenti)):
                self.rifiutato(nome, argomenti, scrittura=True, dice=".git")
        self.ammesso("export_uvtt", {"file": "README.md", "o": ".github"}, scrittura=True)


class TestValori(Base):
    def test_nessuna_stringa_comincia_per_trattino_nemmeno_di_un_flag(self):
        for nome, argomenti in (("controlla_marche", {"base": "--output=/tmp/x"}),
                                ("validate_prosa", {"files": "README.md", "rispetto-a": "--output=/tmp/x"}),
                                ("validate_prosa", {"files": "-x"}),
                                ("genera_creatura", {"tipo": "-x", "gs": 3}),
                                ("memoria_storica", {"tema": "--confronta-memoria=/tmp/x"}),
                                ("provenienza_immagini", {"cartelle": ["campaign", "--scrivi"]}),
                                ("banco_prosa_locale", {"comando": "corsa", "caso": ["S01", "-x"]})):
            with self.subTest(nome=nome, argomenti=sorted(argomenti)):
                self.rifiutato(nome, argomenti, scrittura=True, dice="«-»")

    def test_un_numero_negativo_passa_come_numero(self):
        self.ammesso("suggest_encounter", {"el": 10, "seed": -3})

    def test_un_booleano_dove_non_ci_vuole_e_rifiutato(self):
        for nome, argomenti in (("export_uvtt", {"file": "README.md", "o": False}),
                                ("export_map_png", {"svg": "README.md", "inkscape": False}),
                                ("collaudo_mappe", {"json": False}),
                                ("collaudo_mappe", {"files": [True]}),
                                ("contatore_token", {"azione": False}),
                                ("suggest_encounter", {"el": True})):
            with self.subTest(nome=nome, argomenti=argomenti):
                with self.assertRaises(e.Rifiuto):
                    self.chiedi(nome, argomenti, scrittura=True)


class TestIndirizzi(Base):
    CASI = (("comfyui_batch", "server"), ("banco_prosa_locale", "url"), ("ciclo_prosa", "languagetool"))

    def test_in_sola_lettura_nessun_indirizzo_lo_sceglie_il_client(self):
        for nome, chiave in self.CASI:
            with self.subTest(nome=nome):
                self.rifiutato(nome, {chiave: "http://127.0.0.1:8081"}, dice="--allow-write")


class TestScrivonoSenzaFlag(Base):
    def test_verifica_della_memoria_e_incorpora_vogliono_il_permesso(self):
        for nome, argomenti in (("memoria_custode", {"comando": "verifica"}),
                                ("incorpora_immagini_artefatti", {}),
                                ("incorpora_immagini_artefatti", {"check": False})):
            with self.subTest(nome=nome, argomenti=argomenti):
                self.rifiutato(nome, argomenti, dice="--allow-write")
                self.ammesso(nome, argomenti, scrittura=True)
        self.ammesso("incorpora_immagini_artefatti", {"check": True})
        self.ammesso("memoria_custode", {"comando": "cerca", "parole": ["x"]})


class TestGate(Base):
    """`gate_locale` esegue tutta la CI con bash: non esce dal server, e il ramo non è testo eseguito."""

    def test_non_e_nel_catalogo(self):
        self.rifiutato("gate_locale", {}, scrittura=True, dice="tool sconosciuto")

    def test_il_ramo_non_si_incolla_nel_comando(self):
        import gate_locale as g
        ci = self.tmp / "ci.yml"
        ci.write_text("jobs:\n  " + g.JOB + ":\n    steps:\n      - run: echo \"origin/${{ github.base_ref }}\"\n",
                      encoding="utf-8")
        voce = g.passi(ci, base="x$(touch preso)")[0]
        self.assertNotIn("preso", voce["run"])
        self.assertIn("${GITHUB_BASE_REF}", voce["run"])

    def test_un_ramo_che_non_e_un_ramo_si_rifiuta(self):
        for base in ('main"; touch preso; "', "$(touch preso)", "--upload-pack=x", "a..b", "a b"):
            with self.subTest(base):
                r = subprocess.run([sys.executable, str(ROOT / "scripts" / "gate_locale.py"), f"--base={base}",
                                    "--elenco"], cwd=ROOT, capture_output=True, text=True, timeout=60)
                self.assertEqual(r.returncode, 2, r.stdout[-200:])


class TestRefVersoGit(Base):
    """Un ref che comincia per «-» è un nome sbagliato, non un'opzione di git: anche da riga di comando."""

    CASI = (("validate_prosa.py", ["README.md", "--prima-dopo", "--rispetto-a={}"]),
            ("controlla_marche.py", ["--base={}"]),
            ("vincolo_skill.py", ["--cambiati={}"]),
            ("prove_skill.py", ["cricchetto", "--base={}"]),
            ("check_plans_discipline.py", ["--base={}"]),
            ("check_plans_discipline.py", ["--head={}"]),
            ("cricchetto_prosa.py", ["--rispetto-a={}"]),
            ("documentazione_allineata.py", ["--rispetto-a={}"]),
            ("eval_componenti.py", ["--rispetto-a={}"]),
            ("contenuti_nei_rami.py", ["--base={}"]),
            ("stato_compito.py", ["elusi", "--base={}"]),
            ("sincronia_giocato.py", ["--ref={}"]),
            ("sincronia_giocato.py", ["--dopo-merge", "--prima={}"]),
            ("sincronia_giocato.py", ["--dopo-merge", "--main={}"]),
            ("confronta_mappe.py", ["README.md", "--versioni", "A={}", "B=HEAD", "--base", "B", "--out", "{dir}/o",
                                    "--estrai", "{dir}/e"]),
            ("cieco_versioni.py", ["campione", "--ref={}", "--seme", "1", "--uscita", "{dir}/c.json", "README.md"]),
            ("ciclo_prosa.py", ["confronta", "--rif={}", "README.md"]))

    def test_il_ref_non_diventa_un_opzione(self):
        for script, argomenti in self.CASI:
            with self.subTest(script=script, argomenti=argomenti[:2]), tempfile.TemporaryDirectory() as tmp:
                cartella = Path(tmp) / "bersaglio"
                cartella.mkdir()
                ref = f"--output={cartella}/x"
                argv = [a.replace("{}", ref).replace("{dir}", tmp) for a in argomenti]
                subprocess.run([sys.executable, str(ROOT / "scripts" / script), *argv], cwd=ROOT,
                               capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL)
                self.assertEqual([p.name for p in cartella.rglob("*")], [])


class TestRemoto(Base):
    def test_solo_un_remoto_che_git_conosce(self):
        for remoto in (str(self.tmp / "altrove"), "ext::sh", "--upload-pack=x"):
            with self.subTest(remoto=remoto):
                # `ext::` eseguirebbe un comando al fetch: la prova si ferma alla misura, senza --aggiorna
                r = subprocess.run([sys.executable, str(ROOT / "scripts" / "sincronia_giocato.py"),
                                    f"--remoto={remoto}"], cwd=ROOT, capture_output=True, text=True, timeout=120)
                self.assertEqual(r.returncode, 2, r.stdout[-200:])
                self.assertIn("remoto sconosciuto", r.stderr)


class TestEseguibili(Base):
    CASI = (("export_map_png", "inkscape", {"svg": "README.md"}),
            ("export_map_png", "browser", {"svg": "README.md"}),
            ("export_booklet_pdf", "browser", {"manifest": "README.md"}),
            ("render_map_blender", "blender", {"mappa": "README.md"}),
            ("build_oggetti_cc0", "blender", {}),
            ("contatore_token", "comando", {}))

    def test_chi_sceglie_un_eseguibile_non_e_esposto(self):
        for nome, chiave, resto in self.CASI:
            with self.subTest(nome=nome, chiave=chiave):
                schema = e.descrittore(nome, CATALOGO[nome])["inputSchema"]["properties"]
                self.assertNotIn(chiave, schema)
                self.rifiutato(nome, {**resto, chiave: str(self.tmp / "spia.sh")},
                               scrittura=True, dice="dalla shell")

    def test_la_sonda_che_lancia_un_comando_non_parte(self):
        self.rifiutato("contatore_token", {"azione": "sonda"}, scrittura=True, dice="dalla shell")


class TestMacchinaERemoto(Base):
    def test_chi_scrive_in_home_o_negli_hook_non_e_nel_catalogo(self):
        for nome in ("install_git_hooks", "build_skills", "claude_progetto"):
            with self.subTest(nome):
                self.assertNotIn(nome, CATALOGO)
                self.rifiutato(nome, {}, scrittura=True, dice="tool sconosciuto")
        self.assertIn("sync_skills", CATALOGO)      # scrive solo dentro il clone

    def test_le_scritture_remote_non_partono_nemmeno_in_scrittura(self):
        for nome, argomenti in (("release_notes", {"azione": "sync"}),
                                ("release_notes", {"azione": ["sync"]}),
                                ("milestone_pr", {"scrivi": True}),
                                ("milestone_pr", {"pr": 1}),
                                ("milestone_pr", {"descrizioni": True}),
                                ("mappa_dipinta", {"lancia": True}),
                                ("bundle_offline", {"azione": ["installa"]})):
            for scrittura in (False, True):
                with self.subTest(nome=nome, argomenti=argomenti, scrittura=scrittura):
                    self.rifiutato(nome, argomenti, scrittura, dice="dalla shell")

    def test_un_divieto_su_un_flag_non_ferma_il_falso(self):
        self.ammesso("milestone_pr", {"prova": True, "scrivi": False}, scrittura=True)

    def test_i_criteri_di_un_file_non_si_eseguono(self):
        comando = next(a["name"] for a in CATALOGO["stato_compito"]["args"] if a["type"] == "subcommand")
        self.rifiutato("stato_compito", {comando.split("/")[0]: "calcola", "nodo": "R-1", "esegui": True},
                       scrittura=True, dice="dalla shell")


class TestStdin(unittest.TestCase):
    def test_il_tool_non_legge_lo_stdin_del_server(self):
        chiamante = ("import sys; sys.path.insert(0, sys.argv[1])\n"
                     "from dmcore import esecutore as e\n"
                     "b = e.esegui({'id': 'finto'}, [sys.executable, '-c', "
                     "'import sys; print(repr(sys.stdin.read()))'], timeout=10)\n"
                     "print(b['stdout'], end='')\n")
        r = subprocess.run([sys.executable, "-c", chiamante, str(ROOT / "scripts")],
                           input="messaggio del client\n", capture_output=True, text=True, timeout=30)
        self.assertEqual(r.stdout.strip(), "''", r.stderr)


#: Avvia il server vero con un solo tool finto, che lancia un nipote e lo aspetta.
_SERVER = r'''
import sys, threading, http.client
sys.path.insert(0, sys.argv[1])
quale, script = sys.argv[2], sys.argv[3]
from dmcore import esecutore
esecutore.ammessi = lambda: {"lento": {}}
tool = {"id": "lento", "path": script, "language": "python", "args": [], "summary": "x", "use_case": "x",
        "category": "x", "side_effects": {"writes_canon": False, "git_commit": False}, "exit_codes": {}}
if quale == "api":
    import api_rotte
    crea = api_rotte.crea_server
    def con_il_finto(catalogo, scrittura, token, porta=0, timeout=60, verboso=False):
        s = crea({"lento": tool}, scrittura, token, porta, timeout, verboso)
        def chiama():
            c = http.client.HTTPConnection("127.0.0.1", s.server_address[1])
            c.request("POST", "/v1/tool/lento", "{}", {"Authorization": "Bearer " + token})
            c.getresponse().read()
        threading.Thread(target=chiama, daemon=True).start()
        return s
    api_rotte.crea_server = con_il_finto
    sys.exit(api_rotte.serve(0, False, "token-di-prova-lungo", 60, False))
modulo = __import__("mcp_server" if quale == "mcp" else "mcp_server_sdk")
modulo.carica = lambda: {"lento": tool}
sys.exit(modulo.main([]))
'''


@unittest.skipIf(os.name != "posix", "segnali e gruppi sono POSIX")
class TestSegnaliAiServer(unittest.TestCase):
    def _prova(self, quale: str, segnale: int) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pid = Path(tmp) / "pid"
            script = Path(tmp) / "lento.py"
            script.write_text("import pathlib, subprocess, sys\n"
                              "n = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])\n"
                              f"pathlib.Path({str(pid)!r}).write_text(str(n.pid))\n"
                              "n.wait()\n", encoding="utf-8")
            p = subprocess.Popen([sys.executable, "-c", _SERVER, str(ROOT / "scripts"), quale, str(script)],
                                 stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                 text=True, start_new_session=True)
            try:
                if quale != "api":
                    for m in ({"id": 1, "method": "initialize",
                               "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                                          "clientInfo": {"name": "p", "version": "1"}}},
                              {"method": "notifications/initialized"},
                              {"id": 2, "method": "tools/call", "params": {"name": "lento", "arguments": {}}}):
                        p.stdin.write(json.dumps({"jsonrpc": "2.0", **m}) + "\n")
                    p.stdin.flush()
                self._aspetta(lambda: pid.is_file() and pid.read_text(), "il tool non è partito")
                p.send_signal(segnale)          # al solo server, come fa chi lo chiude
                nipote = int(pid.read_text())
                self._aspetta(lambda: not self._vivo(nipote), "il nipote è ancora vivo")
                self.assertEqual(p.wait(20), -segnale)
            finally:
                p.kill()
                p.wait()
                p.stdin.close()
                if pid.is_file() and pid.read_text() and self._vivo(int(pid.read_text())):
                    os.kill(int(pid.read_text()), signal.SIGKILL)

    @staticmethod
    def _vivo(n: int) -> bool:
        try:
            return Path(f"/proc/{n}/stat").read_text().rsplit(")", 1)[1].split()[0] != "Z"
        except OSError:
            if Path("/proc").is_dir():
                return False
            try:
                os.kill(n, 0)
            except ProcessLookupError:
                return False
            return True

    def _aspetta(self, condizione, perche: str) -> None:
        fine = time.monotonic() + 15
        while not condizione():
            self.assertLess(time.monotonic(), fine, perche)
            time.sleep(0.02)

    def test_sigterm_e_sighup_fermano_i_tool_di_ogni_server(self):
        for quale in ("mcp", "sdk", "api"):
            if quale == "sdk":
                try:
                    import mcp  # noqa: F401
                except ImportError:
                    continue
            for segnale in (signal.SIGTERM, signal.SIGHUP):
                with self.subTest(server=quale, segnale=signal.Signals(segnale).name):
                    self._prova(quale, segnale)


class TestRamoDiGruppo(Base):
    def test_ensure_vuole_la_scrittura_e_status_e_guard_no(self):
        self.rifiutato("campaign_branch", self._arg("ensure"), dice="--allow-write")
        for comando in ("status", "guard"):
            self.ammesso("campaign_branch", self._arg(comando))
        self.ammesso("campaign_branch", self._arg("ensure"), scrittura=True)

    def _arg(self, comando):
        return {e.mcp_key("status|guard|ensure"): comando}

    def test_il_fetch_dei_contenuti_nei_rami_vuole_la_scrittura(self):
        self.rifiutato("contenuti_nei_rami", {"fetch": True}, dice="--allow-write")


class TestComandiDaFile(Base):
    def test_il_registro_di_comandi_non_lo_sceglie_il_client(self):
        for nome, chiave in (("milestone_pronte", "registro"), ("milestone_pronte", "radice"),
                             ("eval_componenti", "registro")):
            with self.subTest(nome=nome, chiave=chiave):
                self.rifiutato(nome, {chiave: "scripts"}, scrittura=True, dice="shell")


# ---------------------------------------------------------------- censimento trasversale

def _strumenti_di_lettura():
    """I tool che partono in sola lettura, col sorgente Python."""
    for nome, t in CATALOGO.items():
        se = t["side_effects"]
        if t.get("language") == "python" and not (se.get("writes_canon") or se.get("git_commit")):
            yield nome, t, ROOT / t["path"]


def _coi_moduli(file: Path, visti: set) -> set:
    """Il file e i moduli di scripts/ che importa, a catena."""
    if file in visti or not file.is_file():
        return visti
    visti.add(file)
    for n in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
        nomi = [a.name for a in n.names] if isinstance(n, ast.Import) else []
        if isinstance(n, ast.ImportFrom) and n.module:
            nomi = [n.module] + [f"{n.module}.{a.name}" for a in n.names]
        for x in nomi:
            _coi_moduli(ROOT / "scripts" / (x.replace(".", "/") + ".py"), visti)
    return visti


_VERBI = {"commit", "checkout", "switch", "branch", "push", "reset", "merge", "rebase", "fetch", "pull",
          "tag", "add", "rm", "mv", "clean", "apply", "am", "stash", "worktree", "update-ref", "init",
          "restore", "cherry-pick"}
_SOLO_LEGGE = {"--show-current", "-l", "--list", "--check", "list"}


def _git_che_scrive(file: Path) -> set:
    """I verbi di git che scrivono, nelle chiamate del file."""
    trovati = set()
    for n in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
        if not isinstance(n, ast.Call):
            continue
        nome = getattr(n.func, "attr", getattr(n.func, "id", ""))
        parole = [c.value for a in n.args for c in ([a] if not isinstance(a, (ast.List, ast.Tuple)) else a.elts)
                  if isinstance(c, ast.Constant) and isinstance(c.value, str)]
        if "git" in nome:
            verbi = parole
        elif parole[:1] == ["git"] and nome in ("run", "_run", "Popen", "check_output", "check_call", "call"):
            verbi = parole[1:]
        else:
            continue
        if not _SOLO_LEGGE & set(parole):
            trovati |= _VERBI & set(verbi)
    return trovati


#: Chi ha nel sorgente un git che scrive, o scrive e nomina `campaign/`: la difesa di ciascuno.
#: Una voce nuova va guardata a mano, poi scritta qui con ciò che la ferma.
GIT_CHE_SCRIVE = {
    "campaign_branch": ["ensure"],
    "contenuti_nei_rami": ["--fetch"],
    "lavoro_in_corso": ["--fetch"],
    "registro_versioni": ["--fetch"],
    "sincronia_giocato": ["--aggiorna"],
    "memoria_custode": [],   # gitio solo in lettura; specchia, archivia, redigi vietati
    "instradamento_agenti": [],   # sincronia_giocato --avviso: non aggiorna
    "prove_skill": ["esegui"],   # reset e clean nella copia temporanea di `esegui`
    "distribuzione_dry_run": [],   # fetch di sola misura (FETCH_HEAD), nessun ramo né file
    "fase1": [],   # importa contenuti_nei_rami e non chiama fetch
}


class TestCensimentoGit(Base):
    def test_ogni_git_che_scrive_e_dietro_un_permesso(self):
        trovati = {nome for nome, _t, f in _strumenti_di_lettura()
                   if any(_git_che_scrive(m) for m in _coi_moduli(f, set()))}
        self.assertEqual(trovati - set(GIT_CHE_SCRIVE), set(), "script con git che scrive, non censiti")
        for nome, chiavi in GIT_CHE_SCRIVE.items():
            se = CATALOGO[nome]["side_effects"]
            coperti = set(se.get("mcp_scrittura", [])) | set(se.get("mcp_vietati", []))
            self.assertEqual(set(chiavi) - coperti, set(), nome)


def _programma_dai_dati(file: Path) -> bool:
    """C'è un lancio il cui programma non è scritto nel sorgente?"""
    albero = ast.parse(file.read_text(encoding="utf-8"))

    def fisso(x, scopo, giri=0):
        if isinstance(x, (ast.List, ast.Tuple)):
            return bool(x.elts) and fisso(x.elts[0], scopo, giri + 1)
        if isinstance(x, ast.Starred):
            return fisso(x.value, scopo, giri + 1)
        if isinstance(x, ast.Constant):
            return isinstance(x.value, str)
        if isinstance(x, ast.Attribute):
            return ast.unparse(x) == "sys.executable"
        if isinstance(x, ast.BinOp):
            return fisso(x.left, scopo, giri + 1)
        if isinstance(x, ast.Name) and giri < 4:
            valori = [a.value for a in ast.walk(scopo) if isinstance(a, ast.Assign)
                      and any(isinstance(t, ast.Name) and t.id == x.id for t in a.targets)]
            return bool(valori) and all(fisso(v, scopo, giri + 1) for v in valori)
        return False

    funzioni = [n for n in ast.walk(albero) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    for scopo in funzioni + [albero]:
        for n in ast.walk(scopo):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.args \
                    and ast.unparse(n.func.value) == "subprocess" \
                    and n.func.attr in ("run", "Popen", "call", "check_call", "check_output") and not fisso(n.args[0], scopo):
                return True
    return False


#: Chi lancia un programma che il sorgente non nomina: che cosa il client non può passare.
PROGRAMMA_DAI_DATI = {
    # comandi letti da un file
    "milestone_pronte": ["--registro", "--radice"],
    "eval_componenti": ["--registro"],
    "verifica_sezione6": [],   # nessun argomento sul file; esegue solo script del repo che non scrivono
    "stato_compito": ["--esegui"],
    "contatore_token": ["sonda", "--comando"],
    # programma scelto dal client
    "export_map_png": ["--inkscape", "--browser"],
    "export_booklet_pdf": ["--browser"],
    "render_map_blender": ["--blender"],
    "build_oggetti_cc0": ["--blender"],
    "prove_skill": ["esegui"],
    # programma fisso (git, kaggle, python, il browser del PATH), passato a una funzione
    "distribuzione_dry_run": [],
    "genera_fogli_salita": [],
    "gpu_orchestra": [],
    "kaggle_attesa": [],
    "mappa_dipinta": ["--lancia"],
    "misura_mcp_sdk": [],
    "misura_resa": [],
}


class TestCensimentoComandi(Base):
    def test_ogni_programma_preso_dai_dati_e_censito(self):
        trovati = {nome for nome, t, f in _strumenti_di_lettura()
                   if not t["side_effects"].get("system") and _programma_dai_dati(f)}
        self.assertEqual(trovati, set(PROGRAMMA_DAI_DATI))
        for nome, chiavi in PROGRAMMA_DAI_DATI.items():
            self.assertEqual(set(chiavi) - set(CATALOGO[nome]["side_effects"].get("mcp_vietati", [])),
                             set(), nome)


#: Gli argomenti di testo libero che **non** diventano un nome di file, o che lo script valida da sé.
#: Uno nuovo va guardato: se finisce in un percorso è `"nome": true` (o tipo `path`), se no si scrive qui.
SENZA_PERCORSO = {
    # riferimenti a git: preceduti da --end-of-options, mai un file
    "base": ["confronta_mappe", "check_plans_discipline", "contenuti_nei_rami", "controlla_marche",
             "prove_skill", "stato_compito"],
    "head": ["check_plans_discipline"],
    "rispetto-a": ["validate_prosa", "eval_componenti", "misura_resa", "cricchetto_prosa", "documentazione_allineata"],
    "rif": ["misura_fedelta_nli"], "ref": ["sincronia_giocato"], "prima": ["sincronia_giocato"],
    "main": ["sincronia_giocato"], "remoto": ["sincronia_giocato"], "cambiati": ["vincolo_skill"],
    "righe": ["contenuti_nei_rami"], "tag": ["distribuzione_allinea"],
    # testo cercato, filtrato o confrontato con un elenco
    "parole": ["memoria_storica", "memoria_custode", "importa_gemini"], "tema": ["memoria_storica", "memoria_custode"],
    "da": ["memoria_storica"], "a": ["memoria_storica"], "id": ["memoria_storica"], "cerca": ["cerca_scheda", "indice_prompt"],
    "solo": ["comfyui_batch", "eval_componenti"], "pane": ["export_booklet_pdf"], "sezione": ["hype_homebrew"],
    "tipo": ["genera_creatura", "misura_fregio"], "taglia": ["genera_creatura"], "classe": ["genera_creatura", "vincolo_skill"],
    "env": ["suggest_encounter", "suggest_map"], "type": ["suggest_map"], "name": ["suggest_map"],
    "factions": ["suggest_encounter", "suggest_loot"], "alliance": ["suggest_encounter"], "inject-npc": ["suggest_encounter"],
    "chiave": ["regola_consulta"], "frase": ["instradamento_skill"], "caso": ["voto_scrittura", "banco_prosa_locale", "prove_skill"],
    "nomi": ["misura_distanza_pagine"], "urgenti": ["sveglia_coordinatore"], "non-urgenti": ["sveglia_coordinatore"],
    "stati": ["milestone_pr"], "prova": ["instradamento_agenti", "catena_agenti"], "percorso": ["catena_agenti"],
    "vista": ["stato_scena"], "motori": ["gpu_orchestra"], "motore": ["gpu_orchestra"],
    # intervalli, date, soglie
    "ora": ["contatore_token", "sveglia_coordinatore", "sincronia_giocato"], "oggi": ["raccogli_casi_agenti", "piano_corse", "piano_ripresa"],
    "since": ["state_sync"], "dal": ["memoria_coda"], "complete-dal": ["memoria_coda"], "data": ["ciclo_prosa", "prove_skill"], "taglio": ["scala_modelli"],
    "pagine": ["misura_fregio", "misura_carattere"], "ritaglio": ["misura_resa"], "VERSIONE": ["release_plan"],
    "evento": ["piano_corse"], "nodo": ["stato_compito", "instradamento_agenti"],
    # testo che finisce dentro un file, non nel suo nome
    "motivo": ["comfyui_batch", "stato_compito"], "autore": ["comfyui_batch"], "checkpoint": ["comfyui_batch"],
    "modello": ["banco_prosa_locale", "prove_skill"], "nota": ["prove_skill"], "deroga": ["instradamento_agenti"],
    "fatto": ["stato_compito"], "in-corso": ["stato_compito"], "resta": ["stato_compito"], "bloccato": ["stato_compito"],
    "risposte-json": ["session_wizard"], "token": ["distribuzione_dry_run"],
    # indirizzi: in sola lettura non sono fra gli ammessi
    "server": ["comfyui_batch"], "url": ["banco_prosa_locale"], "languagetool": ["ciclo_prosa"],
    # un repo di GitHub, non un percorso
    "repo": ["rami_git", "misura_piattaforma", "piano_corse"], "dest": ["distribuzione_dry_run", "distribuzione_allinea"],
    "piattaforma": ["misura_mcp_sdk"], "python": ["misura_mcp_sdk"],
    # lo script valida il nome prima di usarlo
    "file": ["cerca_scheda"],      # solo schede dentro Bestiario/
    "nome": ["memoria_coda"],      # `nome_file` lo riduce a lettere, cifre e trattini
    "thread": ["memoria_coda"],    # idem
    "versioni": ["confronta_mappe"],   # NOME=REF: il NOME è controllato dallo script
}


class TestNomiInPercorsi(Base):
    def test_ogni_testo_libero_e_censito(self):
        censiti = {(t, chiave.strip()) for chiave, tool in SENZA_PERCORSO.items() for t in tool}
        liberi = set()
        for nome, t in CATALOGO.items():
            se = t["side_effects"]
            for a in t.get("args", []):
                if a["type"] not in ("bool", "int", "float", "path") and not a.get("choices") and not a.get("nome") \
                        and a["name"] not in se.get("mcp_vietati", []) \
                        and not se.get("system"):
                    liberi.add((nome, a["name"].lstrip("-")))
        self.assertEqual(sorted(liberi - censiti), [], 'argomenti nuovi: «nome: true», «path», o una voce qui')
        self.assertEqual(sorted(censiti - liberi), [], "voci del censimento senza argomento")

    def test_dal_server_un_nome_non_porta_cartelle(self):
        for nome, argomenti in (("session_recap", {"pg": "x/../../p"}), ("hype_homebrew", {"pg": "../p"}),
                                ("hype_homebrew", {"handout": "../p"}), ("state_apply", {"session": "../p"}),
                                ("state_sync", {"session": "../../README.md"}), ("prove_skill", {"comando": "prepara", "skill": "../p"}),
                                ("prove_skill", {"comando": "impronta", "agente": "../p"}), ("asset_2mtt", {"azione": "stato", "nome": "../p"}),
                                ("campaign_branch", {e.mcp_key("status|guard|ensure"): "ensure", "group": "a/../b"})):
            with self.subTest(nome=nome, argomenti=argomenti):
                self.rifiutato(nome, argomenti, scrittura=True, dice="nome semplice")

    def test_gli_script_rifiutano_anche_da_riga_di_comando(self):
        """Solo uscite in una cartella temporanea o a secco: se la difesa manca, niente va fuori."""
        out = str(self.tmp / "o.md")
        master = next(str(p.relative_to(ROOT)) for p in ROOT.glob("07_*/*.md"))
        for argv in (["session_recap.py", "--pg", "x/../y", "--out", out],
                     ["hype_homebrew.py", "--handout", "../lettera", "--out", out],
                     ["hype_homebrew.py", "--pg", "../y", "--out", out],
                     ["state_sync.py", "--session", "../state.md"],
                     ["state_apply.py", "--session", "../state.md", "--check", "--no-guard"],
                     ["prove_skill.py", "prepara", "--uscita", str(self.tmp / "piano"), "--skill", "../skills"],
                     ["confronta_mappe.py", "--versioni", "../x=HEAD", "b=HEAD", "--base", "b", "--out",
                      str(self.tmp / "u"), "--estrai", str(self.tmp / "e" / "f"), master]):
            with self.subTest(argv=argv[:3]):
                r = subprocess.run([sys.executable, str(ROOT / "scripts" / argv[0]), *argv[1:]], cwd=ROOT,
                                   capture_output=True, text=True, timeout=120)
                self.assertEqual(r.returncode, 2, (r.stdout + r.stderr)[-300:])
                self.assertRegex(r.stderr, "nome semplice")
        self.assertFalse(Path(out).exists())

    def test_render_pg_in_sola_lettura_solo_a_secco(self):
        self.rifiutato("render_pg", {}, dice="--allow-write")
        self.ammesso("render_pg", {"check": True})


if __name__ == "__main__":
    unittest.main()
