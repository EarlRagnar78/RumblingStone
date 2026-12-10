"""piano_ripresa.py: il registro dei punti con caselle (ADR-0161).

Ogni prova costruisce un piano finto in una cartella temporanea e chiama lo
script per processo. L'ultima classe controlla che il piano vero sia integro.
Solo `unittest` (parità dei due corridori).
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "piano_ripresa.py"


def punto(i, casella=" ", dip="—", dal="2026-12-01", misura="`true`", resp="Jfs", chiusura="fatto"):
    campi = [f"Resp: {resp}", f"Dip: {dip}"]
    if dal:
        campi.append(f"Dal: {dal}")
    righe = [f"- [{casella}] **{i}** Titolo {i}", "  - " + " · ".join(campi) + " · Fonte: prova"]
    if chiusura:
        righe.append(f"  - Chiusura: {chiusura}.")
    if misura:
        righe.append(f"  - Misura: {misura}")
    return "\n".join(righe) + "\n"


def esegui(testo, *args, schema=True):
    if schema and "**Schema**" not in testo:
        testo = "**Schema**: 1\n\n" + testo
    with tempfile.TemporaryDirectory() as d:
        radice = Path(d)
        (radice / "plans").mkdir()
        (radice / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md").write_text(testo, encoding="utf-8")
        return subprocess.run([sys.executable, str(SCRIPT), "--radice", d, "--oggi", "2026-12-02", *args],
                              capture_output=True, text=True, timeout=60)


class Forma(unittest.TestCase):
    def test_piano_integro(self):
        r = esegui("# P\n\n" + punto("R-001", "x") + "\n" + punto("R-002", " ", "R-001"), "--check")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_id_doppio(self):
        r = esegui(punto("R-001") + punto("R-001"), "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("id doppio", r.stdout)

    def test_dipendenza_inesistente(self):
        r = esegui(punto("R-001", dip="R-099"), "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("inesistente", r.stdout)

    def test_ciclo(self):
        r = esegui(punto("R-001", dip="R-002") + punto("R-002", dip="R-001"), "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("ciclo", r.stdout)

    def test_campo_mancante(self):
        r = esegui(punto("R-001", chiusura=""), "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("manca il campo Chiusura", r.stdout)

    def test_data_non_valida(self):
        r = esegui(punto("R-001", dal="ieri"), "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("non è una data", r.stdout)

    def test_misura_senza_comando(self):
        r = esegui(punto("R-001", misura="si vede a occhio"), "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("Misura senza comando", r.stdout)

    def test_non_verificabile_basta(self):
        r = esegui(punto("R-001", misura="non verificabile: manca l'esportazione"), "--check")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_wip_superato(self):
        r = esegui(punto("R-001", "~") + punto("R-002", "~"), "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("WIP 2", r.stdout)

    def test_fatto_con_dipendenza_aperta(self):
        r = esegui(punto("R-001") + punto("R-002", "x", "R-001"), "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("non lo è", r.stdout)

    def test_nessun_punto(self):
        r = esegui("# vuoto\n", "--check")
        self.assertEqual(r.returncode, 1)


REGISTRO_MS = json.dumps({"milestone": [{"numero": 1, "versione": "1.1.0", "titolo": "t", "criteri": []},
                                          {"numero": 2, "versione": "1.2.0", "titolo": "t", "criteri": []}]})


def punto_ms(i, ms="", casella=" ", extra=""):
    campi = "Resp: Jfs · Dip: — · Dal: 2026-12-01 · Padre: A" + (f" · Milestone: {ms}" if ms else "") + extra
    if casella == "x":
        campi += " · Visto: #1 · 2026-12-02 · prova"
    return f"- [{casella}] **{i}** Titolo {i}\n  - {campi}\n  - Chiusura: fatto.\n  - Misura: `true`\n"


def esegui_ms(testo, *args, registro=REGISTRO_MS, stati=None):
    testo = "**Schema**: 1\n\n## 1. Ondata A · prova\n\n" + testo
    with tempfile.TemporaryDirectory() as d:
        radice = Path(d)
        (radice / "plans").mkdir()
        (radice / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md").write_text(testo, encoding="utf-8")
        if registro is not None:
            (radice / "plans" / "milestone.json").write_text(registro, encoding="utf-8")
        extra = []
        if stati is not None:
            (radice / "stati.json").write_text(json.dumps(stati), encoding="utf-8")
            extra = ["--stati", str(radice / "stati.json")]
        return subprocess.run([sys.executable, str(SCRIPT), "--radice", d, "--oggi", "2026-12-02", *args, *extra],
                              capture_output=True, text=True, timeout=60)


class CampoMilestone(unittest.TestCase):
    """Il campo `Milestone:` del nodo (ADR-0177)."""

    def test_un_nodo_aperto_senza_milestone_e_un_errore(self):
        p = esegui_ms(punto_ms("R-001"), "--check")
        self.assertEqual(p.returncode, 1, p.stdout)
        self.assertIn("R-001: manca Milestone", p.stdout)

    def test_un_nodo_fatto_senza_milestone_passa(self):
        p = esegui_ms(punto_ms("R-001", casella="x"), "--check")
        self.assertEqual(p.returncode, 0, p.stdout)

    def test_valori_ammessi(self):
        t = punto_ms("R-001", "v1.2.0") + punto_ms("R-002", "continuo") + punto_ms("R-003", "da-collocare")
        p = esegui_ms(t, "--check")
        self.assertEqual(p.returncode, 0, p.stdout)
        self.assertIn("da-collocare", p.stdout)  # l'avviso

    def test_una_versione_fuori_dal_registro_e_un_errore(self):
        p = esegui_ms(punto_ms("R-001", "v9.9.9"), "--check")
        self.assertEqual(p.returncode, 1)
        self.assertIn("non è nel registro", p.stdout)

    def test_un_nodo_del_ramo_campagna_non_blocca_un_rilascio(self):
        p = esegui_ms(punto_ms("R-001", "v1.2.0", extra=" · Ramo: campagna"), "--check")
        self.assertEqual(p.returncode, 1)
        self.assertIn("ramo campagna", p.stdout)

    def test_senza_registro_il_campo_non_si_controlla(self):
        p = esegui_ms(punto_ms("R-001"), "--check", registro=None)
        self.assertEqual(p.returncode, 0, p.stdout)


class RiepilogoMilestone(unittest.TestCase):
    def test_avanzamento_per_milestone_e_continui(self):
        t = (punto_ms("R-001", "v1.2.0", "x") + punto_ms("R-002", "v1.2.0") +
             punto_ms("R-003", "v1.1.0", "x") + punto_ms("R-004", "continuo"))
        p = esegui_ms(t, "--milestone", "--json")
        self.assertEqual(p.returncode, 0, p.stderr)
        r = json.loads(p.stdout)
        self.assertEqual(r["milestone"]["v1.2.0"]["fatti"], 1)
        self.assertEqual(r["milestone"]["v1.2.0"]["nodi"], 2)
        self.assertEqual(r["milestone"]["v1.2.0"]["avanzamento"], 50.0)
        self.assertEqual(r["milestone"]["v1.2.0"]["stato"], "non misurato")
        self.assertEqual(r["continui"], 1)

    def test_un_nodo_aperto_su_una_milestone_rilasciata_e_un_eccezione(self):
        stati = {"milestone": [{"versione": "1.1.0", "stato": "rilasciata", "criteri": [{"vero": True}]},
                               {"versione": "1.2.0", "stato": "non pronta", "criteri": [{"vero": True}, {"vero": False}]}]}
        t = punto_ms("R-001", "v1.1.0") + punto_ms("R-002", "v1.2.0")
        p = esegui_ms(t, "--milestone", "--check", stati=stati)
        self.assertEqual(p.returncode, 1, p.stdout)
        self.assertIn("R-001: aperti su v1.1.0", p.stdout)
        self.assertIn("1/2", p.stdout)

    def test_senza_eccezioni_esce_0(self):
        p = esegui_ms(punto_ms("R-001", "v1.2.0"), "--milestone", "--check")
        self.assertEqual(p.returncode, 0, p.stdout)

    def test_stati_illeggibile_esce_2(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "plans").mkdir()
            (Path(d) / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md").write_text("**Schema**: 1\n", encoding="utf-8")
            (Path(d) / "plans" / "milestone.json").write_text(REGISTRO_MS, encoding="utf-8")
            p = subprocess.run([sys.executable, str(SCRIPT), "--radice", d, "--milestone", "--stati", "/non/c/e"],
                               capture_output=True, text=True, timeout=60)
        self.assertEqual(p.returncode, 2)


class Metriche(unittest.TestCase):
    def test_json(self):
        testo = (punto("R-001", "x") + punto("R-002", "!", dal="2026-10-01", misura="non verificabile: x")
                 + punto("R-003", " ", "R-001"))
        r = esegui(testo, "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        m = json.loads(r.stdout)["metriche"]
        self.assertEqual(m["punti"], 3)
        self.assertEqual(m["chiusi_percento"], 33.3)
        self.assertEqual(m["fermi_id"], ["R-002"])
        self.assertEqual(m["non_verificabili"], 1)
        self.assertEqual(m["oltre_30_giorni"], 1)
        self.assertEqual(m["pronti_a_partire_id"], ["R-003"])

    def test_misura_senza_check_esce_0_anche_se_rotto(self):
        r = esegui(punto("R-001", dip="R-099"))
        self.assertEqual(r.returncode, 0)
        self.assertIn("Registro rotto", r.stdout)

    def test_file_mancante_esce_2(self):
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([sys.executable, str(SCRIPT), "--radice", d], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)


class PianoVero(unittest.TestCase):
    def test_il_piano_del_repo_e_integro(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "--check"], capture_output=True, text=True,
                           cwd=REPO, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout)



PIANO_DAG = """**Schema**: 1

## 3. Ondata A · prova

- [x] **R-001** Fatto
  - Padre: A · Visto: {visto}
  - Resp: Jfs · Dip: — · Dal: 2026-11-01 · Fonte: prova
  - Chiusura: fatto.
  - Misura: `true`
- [ ] **R-002** Aperto{extra}
  - Padre: {padre}
  - Resp: Jfs · Dip: R-001 · Dal: 2026-11-01 · Fonte: prova
  - Chiusura: fatto.
  - Misura: `true`
"""


def sezioni_di(testo):
    import importlib.util
    spec = importlib.util.spec_from_file_location("piano_ripresa_sezioni", SCRIPT)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.sezioni_mancanti(testo)


def corpo_di(cmd):
    import importlib.util
    spec = importlib.util.spec_from_file_location("piano_ripresa_corpo", SCRIPT)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.corpo_del_comando(cmd, Path("/nonexistent"))


PIENO_PR = ("## Cosa fa\nUna cosa.\n\n## Perché\nUn motivo.\n\n## Parte del progetto\nCI.\n\n"
            "## Come si verifica\n`pytest`.\n\n## Rischi e limiti\nNessuno.\n\n---\nNodo: R-002\nChiude: no\n")


def dag(visto="#12 · abcdef1", padre="A", extra=""):
    return PIANO_DAG.format(visto=visto, padre=padre, extra=extra)


class Grafo(unittest.TestCase):
    def test_integro(self):
        self.assertEqual(esegui(dag(), "--check").returncode, 0)

    def test_visto_senza_prova(self):
        r = esegui(dag(visto="a voce"), "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("Visto", r.stdout)

    def test_orfano(self):
        self.assertEqual(esegui(dag(padre="Z"), "--check").returncode, 1)

    def test_ondate_calcolate(self):
        r = esegui(dag(), "--json")
        self.assertEqual(json.loads(r.stdout)["ondate"]["A"]["fatti"], 1)

    def test_mermaid(self):
        r = esegui(dag(), "--mermaid")
        self.assertIn("R001 --> R002", r.stdout)

    def test_thread_non_agganciato_e_rientro(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(["Un thread che non c'è"], f)
        r = esegui(dag(), "--check", "--thread", f.name)
        self.assertEqual(r.returncode, 1)
        r = esegui(dag(), "--rientro", "--thread", f.name)
        self.assertIn("Thread: Un thread che non c'è", r.stdout)

    def test_thread_fonti_aggancia_il_nodo_di_una_pr_o_della_coda(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(["Thread con PR", "Thread senza nodo"], f)
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as g:
            json.dump({"fermi": [{"title": "Thread con PR", "nodi": ["R-900"], "fonte_nodo": "corpo di una PR"},
                                 {"title": "Thread senza nodo", "nodi": [], "fonte_nodo": None}]}, g)
        r = esegui(dag(), "--check", "--thread", f.name, "--thread-fonti", g.name)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Thread senza nodo", r.stdout + r.stderr)
        self.assertNotIn("«Thread con PR»", r.stdout + r.stderr)
        r = esegui(dag(), "--check", "--thread", f.name)
        self.assertIn("«Thread con PR»", r.stdout + r.stderr)

    def test_thread_fonti_forma_titolo_fonte_e_forme_storte(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(["Thread con PR"], f)
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as g:
            json.dump({"Thread con PR": "corpo di una PR"}, g)
        self.assertEqual(esegui(dag(), "--check", "--thread", f.name, "--thread-fonti", g.name).returncode, 0)
        # un titolo che non è una stringa si scarta: il thread resta non agganciato (1), senza traceback
        for corpo, atteso in (('{"fermi":[{"title":["x"],"nodi":["R-1"]}]}', 1), ("non è json", 2)):
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as h:
                h.write(corpo)
            r = esegui(dag(), "--check", "--thread", f.name, "--thread-fonti", h.name)
            self.assertEqual(r.returncode, atteso, corpo)
            self.assertNotIn("Traceback", r.stderr)

    def test_thread_fonti_illeggibile_esce_2(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(["a"], f)
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as g:
            json.dump([1, 2], g)
        r = esegui(dag(), "--check", "--thread", f.name, "--thread-fonti", g.name)
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stderr)

    def test_thread_non_elenco_di_stringhe_esce_2(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump([{"titolo": "a"}], f)
        r = esegui(dag(), "--check", "--thread", f.name)
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stderr)

    def test_check_con_mermaid_o_rientro_esce_1_se_rotto(self):
        for flag in ("--mermaid", "--rientro"):
            self.assertEqual(esegui(dag(padre="Z"), "--check", flag).returncode, 1, flag)
            self.assertEqual(esegui(dag(), "--check", flag).returncode, 0, flag)

    def test_ordine_elenca_pronti_e_bloccati(self):
        r = esegui(dag(extra="\n" + punto("R-003", dip="R-009")), "--ordine")
        self.assertEqual(r.returncode, 0)
        self.assertIn("Pronti a partire", r.stdout)
        self.assertIn("Bloccati da una dipendenza aperta", r.stdout)

    def test_ordine_segue_il_campo_ordine(self):
        a = punto("R-003").replace("Resp: Jfs", "Padre: A · Ordine: 20 · Resp: Jfs")
        b = punto("R-004").replace("Resp: Jfs", "Padre: B · Ordine: 10 · Resp: Jfs")
        c = punto("R-005").replace("Resp: Jfs", "Padre: A · Resp: Jfs")
        r = esegui(dag() + "\n" + a + "\n" + b + "\n" + c, "--ordine")
        pronti = r.stdout.split("Sequenza concordata")[0]
        self.assertLess(pronti.index("R-004"), pronti.index("R-003"))
        self.assertLess(pronti.index("R-003"), pronti.index("R-005"))
        seq = r.stdout.split("Sequenza concordata")[1].split("Attendono Jfs")[0]
        self.assertIn("10. R-004", seq)
        self.assertNotIn("R-005", seq)

    def test_sequenza_dice_che_cosa_ferma(self):
        a = punto("R-003").replace("Resp: Jfs", "Padre: A · Ordine: 1 · Resp: Jfs")
        b = punto("R-004", dip="R-003").replace("Resp: Jfs", "Padre: A · Ordine: 2 · Resp: Jfs")
        r = esegui(dag() + "\n" + a + "\n" + b, "--ordine")
        self.assertIn("R-004", r.stdout)
        self.assertIn("attende R-003", r.stdout)

    def test_ordine_non_numerico_boccia_il_check(self):
        a = punto("R-003").replace("Resp: Jfs", "Padre: A · Ordine: primo · Resp: Jfs")
        self.assertEqual(esegui(dag() + "\n" + a, "--check").returncode, 1)

    def test_ordine_check_esce_1_se_rotto(self):
        self.assertEqual(esegui(dag(padre="Z"), "--ordine", "--check").returncode, 1)

    def test_rientro_card_mancante(self):
        r = esegui(dag(extra="\n" + punto("R-004", casella="!", resp="Jfs").replace("Resp: Jfs", "Padre: A · Resp: Jfs")), "--rientro")
        self.assertIn("R-004 attende Jfs e non ha una card", r.stdout)
        r = esegui(dag(extra="\n" + punto("R-004", casella="!", resp="Jfs").replace("Resp: Jfs", "Padre: A · Resp: Jfs").replace("Fonte: prova", "Card: cmsg_x · Fonte: prova")), "--rientro")
        self.assertNotIn("non ha una card", r.stdout)


def esegui_file(testo, *args, readme=None):
    with tempfile.TemporaryDirectory() as d:
        radice = Path(d)
        (radice / "plans").mkdir()
        (radice / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md").write_text(testo, encoding="utf-8")
        if readme is not None:
            (radice / "README.md").write_text(readme, encoding="utf-8")
        r = subprocess.run([sys.executable, str(SCRIPT), "--radice", d, "--oggi", "2026-12-02", *args],
                           capture_output=True, text=True, timeout=60)
        piano = (radice / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md").read_text(encoding="utf-8")
        rd = (radice / "README.md").read_text(encoding="utf-8") if readme is not None else None
        return r, piano, rd


class Automatismi(unittest.TestCase):
    def test_ciclo_con_graphlib(self):
        fig = lambda i, d: punto(i, dip=d).replace("Resp: Jfs", "Padre: A · Resp: Jfs")
        r = esegui(dag() + "\n" + fig("R-003", "R-004") + "\n" + fig("R-004", "R-003"), "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("ciclo", r.stdout)

    def test_campagna_non_blocca_la_piattaforma(self):
        extra = "\n" + punto("R-003").replace("Resp: Jfs", "Padre: A · Ramo: campagna · Resp: Jfs")
        extra += "\n" + punto("R-004", dip="R-003").replace("Resp: Jfs", "Padre: A · Resp: Jfs")
        r = esegui(dag() + extra, "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("ramo campagna", r.stdout)

    def test_canali_si_sale_di_uno(self):
        base = punto("R-003").replace("Resp: Jfs", "Padre: A · Canale: unstable · Resp: Jfs")
        testing = punto("R-004", dip="R-003").replace("Resp: Jfs", "Padre: A · Canale: testing · Resp: Jfs")
        senza = punto("R-005", dip="R-003").replace("Resp: Jfs", "Padre: A · Canale: stable · Resp: Jfs")
        r = esegui(dag() + "\n" + base + "\n" + senza, "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("da un nodo testing", r.stdout)
        giusto = punto("R-005", dip="R-004").replace("Resp: Jfs", "Padre: A · Canale: stable · Resp: Jfs")
        self.assertEqual(esegui(dag() + "\n" + base + "\n" + testing + "\n" + giusto, "--check").returncode, 0)
        senza_misura = punto("R-005", dip="R-004", misura="non verificabile: a occhio").replace(
            "Resp: Jfs", "Padre: A · Canale: stable · Resp: Jfs")
        r = esegui(dag() + "\n" + base + "\n" + testing + "\n" + senza_misura, "--check")
        self.assertIn("senza una Misura con comando", r.stdout)
        strano = punto("R-006").replace("Resp: Jfs", "Padre: A · Canale: beta · Resp: Jfs")
        self.assertIn("non è unstable", esegui(dag() + "\n" + strano, "--check").stdout)

    def test_ordine_di_costruzione(self):
        a = punto("R-003")
        b = punto("R-004", casella="~", dip="R-003")
        r = esegui(dag() + "\n" + a + "\n" + b, "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("ordine di costruzione", r.stdout)
        ok = punto("R-003", casella="x").replace("Fonte: prova", "Visto: #1 · abcdef01 · 2026-12-01 · a · Fonte: prova")
        self.assertNotIn("ordine di costruzione", esegui(dag() + "\n" + ok + "\n" + b, "--check").stdout)

    def test_diff_nodo_nessuno_e_nuovo(self):
        base = dag()
        def f(t):
            h = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False)
            h.write(t)
            h.close()
            return h.name
        toccato = base.replace("Aperto", "Aperto modificato")
        self.assertEqual(esegui(dag(), "--diff-nodo", f(base), f(toccato), "nessuno (refuso)").returncode, 1)
        self.assertEqual(esegui(dag(), "--diff-nodo", f(base), f(base), "nuovo").returncode, 0)

    def _catena(self, visto="2026-11-20", urgenza="", ok="", casella_sotto="x"):
        sotto = punto("R-003", casella=casella_sotto).replace("Resp: Jfs", "Padre: A · Canale: unstable · Resp: Jfs")
        if casella_sotto == "x":
            sotto = sotto.replace("Fonte: prova", f"Visto: #1 · abcdef01 · {visto} · a · Fonte: prova")
        extra = (f" · Urgenza: {urgenza}" if urgenza else "") + (f" · Ok: {ok}" if ok else "")
        su = punto("R-004", dip="R-003").replace("Resp: Jfs", f"Padre: A · Canale: testing{extra} · Resp: Jfs")
        return dag() + "\n" + sotto + "\n" + su

    def test_promozione_unstable_testing_per_urgenza(self):
        # entrato in unstable il 2026-11-20: a 12 giorni passano tutte le urgenze, a 3 solo «high» no
        piano = self._catena()
        r = esegui(piano, "--promozioni", "--oggi", "2026-12-02")
        self.assertIn("R-004 unstable → testing: PRONTO", r.stdout)
        r = esegui(piano, "--promozioni", "--oggi", "2026-11-23")
        self.assertIn("età 3 giorni su 5 (urgenza medium)", r.stdout)
        r = esegui(self._catena(urgenza="low"), "--promozioni", "--oggi", "2026-11-28")
        self.assertIn("età 8 giorni su 10 (urgenza low)", r.stdout)
        r = esegui(self._catena(urgenza="high"), "--promozioni", "--oggi", "2026-11-23")
        self.assertIn("PRONTO", r.stdout)

    def test_promozione_ferma_per_blocchi_e_sotto_aperto(self):
        r = esegui(self._catena(), "--promozioni", "--oggi", "2026-12-02", "--blocchi", "R-004")
        self.assertIn("🔴", r.stdout)
        self.assertNotIn("PRONTO", r.stdout)
        r = esegui(self._catena(casella_sotto=" "), "--promozioni", "--oggi", "2026-12-02")
        self.assertIn("R-003 (unstable) non è chiuso", r.stdout)

    def test_promozione_a_stable_vuole_corse_e_visto_di_jfs(self):
        test = punto("R-003", casella="x").replace("Resp: Jfs", "Padre: A · Canale: testing · Resp: Jfs").replace(
            "Fonte: prova", "Visto: #1 · abcdef01 · 2026-11-01 · a · Fonte: prova")
        st = punto("R-004", dip="R-003").replace("Resp: Jfs", "Padre: A · Canale: stable · Ok: Jfs · Resp: Jfs")
        piano = dag() + "\n" + test + "\n" + st
        r = esegui(piano, "--promozioni", "--oggi", "2026-12-02", "--corse", "10")
        self.assertIn("R-004 testing → stable: PRONTO", r.stdout)
        self.assertIn("corse su main 9 su 10", esegui(piano, "--promozioni", "--oggi", "2026-12-02", "--corse", "9").stdout)
        self.assertIn("corse su main non misurate", esegui(piano, "--promozioni", "--oggi", "2026-12-02").stdout)
        senza_ok = piano.replace(" · Ok: Jfs", "")
        self.assertIn("manca il visto di Jfs", esegui(senza_ok, "--promozioni", "--oggi", "2026-12-02", "--corse", "10").stdout)
        giovane = piano.replace("2026-11-01", "2026-11-25")
        self.assertIn("età 7 giorni su 14", esegui(giovane, "--promozioni", "--oggi", "2026-12-02", "--corse", "10").stdout)

    def test_proponi_scrive_solo_il_nodo_e_non_due_volte(self):
        piano = self._catena()
        r, nuovo, _ = esegui_file(piano, "--proponi", "R-004", "--oggi", "2026-12-02")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Promozione: 2026-12-02", nuovo)
        self.assertEqual(esegui(nuovo, "--check").returncode, 0)
        self.assertIn("promozione già proposta", esegui(nuovo, "--promozioni", "--oggi", "2026-12-03").stdout)
        r, _, _ = esegui_file(self._catena(casella_sotto=" "), "--proponi", "R-004", "--oggi", "2026-12-02")
        self.assertEqual(r.returncode, 1)

    def test_schema_versionato(self):
        r = esegui(dag().replace("**Schema**: 1", "**Schema**: 9"), "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("serve la migrazione", r.stdout)
        r = esegui(dag().replace("**Schema**: 1\n\n", ""), "--check", schema=False)
        self.assertIn("manca la riga", r.stdout)

    def test_interruttore_spegne_l_hook(self):
        import importlib.util, os
        spec = importlib.util.spec_from_file_location("pr", Path(__file__).resolve().parent.parent / "piano_ripresa.py")
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        os.environ["PIANO_RIPRESA_OFF"] = "1"
        try:
            self.assertTrue(m.spento())
            self.assertEqual(m.esegui_hook('{"tool_input": {"command": "git push"}}'), 0)
        finally:
            del os.environ["PIANO_RIPRESA_OFF"]
        with tempfile.TemporaryDirectory() as d:
            m.RADICE = Path(d)
            self.assertFalse(m.spento())
            (Path(d) / ".piano-off").write_text("")
            self.assertTrue(m.spento())

    def test_il_workflow_chiama_solo_modi_che_esistono(self):
        """Ordine di costruzione: piano.yml non usa un'opzione che lo script non ha ancora; e le azioni sono fissate per SHA."""
        import re as _re
        wf = (SCRIPT.parent.parent / ".github" / "workflows" / "piano.yml").read_text(encoding="utf-8")
        modi = set(_re.findall(r"piano_ripresa\.py((?:\s+--[a-z-]+)+)", wf))
        usati = {o for m in modi for o in m.split()}
        sorgente = SCRIPT.read_text(encoding="utf-8")
        self.assertTrue(usati, "il workflow non chiama lo script")
        for o in usati:
            self.assertIn(f'"{o}"', sorgente, f"piano.yml usa {o}, che lo script non ha")
        for riga in _re.findall(r"uses: (\S+)", wf):
            self.assertRegex(riga, r"@[0-9a-f]{40}$", f"azione non fissata per SHA: {riga}")

    def test_avviso_budget_solo_conteggio(self):
        r = esegui(dag(), "--check")
        self.assertEqual(r.returncode, 0)
        self.assertIn("avvisi: 1", r.stdout)

    def test_ramo_nodo_e_ondata(self):
        r = esegui(dag(), "--ramo", "R-002")
        self.assertIn("Dipende da:", r.stdout)
        self.assertIn("R-001", r.stdout)
        r = esegui(dag(), "--ramo", "A")
        self.assertIn("Ondata A: 2 punti", r.stdout)
        self.assertNotEqual(esegui(dag(), "--ramo", "R-999").stdout.find("non è un punto"), -1)

    def test_potatura(self):
        r = esegui(dag().replace("Dal: 2026-11-01 · Fonte: prova\n  - Chiusura: fatto.\n  - Misura: `true`\n", "Dal: 2026-09-01 · Fonte: prova\n  - Chiusura: fatto.\n  - Misura: `true`\n", 2).replace("[x]", "[ ]"), "--potatura")
        self.assertIn("giorni", r.stdout)

    def test_stato_formato_stabile(self):
        r = esegui(dag(), "--stato")
        for riga in ("## Stato del piano al 2026-12-02", "| Ondata | Titolo | Fatti | % |", "| A | prova | 1/2 | 50% |",
                     "In corso:", "Attendono Jfs:", "Prossimi pronti: R-002"):
            self.assertIn(riga, r.stdout)

    def test_sospeso_non_blocca_gli_altri(self):
        sosp = punto("R-003", casella="!").replace("Resp: Jfs", "Padre: A · Resp: Jfs")
        dip = punto("R-004", dip="R-003").replace("Resp: Jfs", "Padre: A · Resp: Jfs")
        libero = punto("R-005").replace("Resp: Jfs", "Padre: A · Resp: Jfs")
        r = esegui(dag() + "\n" + sosp + "\n" + dip + "\n" + libero, "--ordine")
        self.assertIn("R-005", r.stdout.split("Attendono Jfs")[0])
        self.assertIn("Fermi solo per un nodo in sospeso: 1", r.stdout)

    def test_stato_con_thread(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(["Aperto"], f)
        r = esegui(dag(), "--stato", "--thread", f.name)
        self.assertIn("Thread attivi:", r.stdout)

    def test_nodo_in_testo(self):
        for testo, rc in (("Nodo: R-002\n", 0), ("Nodo: nuovo\n", 0), ("Nodo: nessuno (solo refuso)\n", 0),
                          ("niente\n", 1), ("Nodo: R-777\n", 1)):
            with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
                f.write(testo)
            self.assertEqual(esegui(dag(), "--nodo-in", f.name).returncode, rc, testo)

    def test_chiude_in_testo(self):
        for testo, rc in (("Nodo: R-002\nChiude: sì\n", 0), ("Nodo: R-002\nChiude: no\n", 0), ("Nodo: nuovo\n", 0),
                          ("Nodo: nessuno (refuso)\n", 0), ("Nodo: R-002\n", 1)):
            with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
                f.write(testo)
            self.assertEqual(esegui(dag(), "--chiude-in", f.name).returncode, rc, testo)

    def test_sezioni_in_testo(self):
        pieno = ("<!-- attribuzione -->\n## Cosa fa\nUna cosa.\n\n## Perché\nUn motivo.\n\n## Parte del progetto\nCI.\n\n"
                 "## Come si verifica\n`pytest`: 3 su 3.\n\n## Rischi e limiti\nNessuno noto.\n\n---\nNodo: R-002\nChiude: no\n")
        vuota = pieno.replace("Nessuno noto.", "<!-- cosa può rompersi -->")
        senza = pieno.replace("## Parte del progetto\nCI.\n\n", "")
        accenti = pieno.replace("## Perché", "### Perche:")
        sotto_nodo = pieno.replace("## Rischi e limiti\nNessuno noto.\n\n", "") + "\n## Rischi e limiti\n"
        for testo, rc in ((pieno, 0), (vuota, 1), (senza, 1), (accenti, 0), (sotto_nodo, 1), ("Nodo: R-002\n", 1)):
            with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
                f.write(testo)
            self.assertEqual(esegui(dag(), "--sezioni-in", f.name).returncode, rc, testo)

    def test_corpo_con_espansione_di_shell_non_si_legge(self):
        """`--body "$BODY"`: dopo shlex il token è il letterale «$BODY», non il corpo. Illeggibile: passa, e la CI controlla il pubblicato."""
        for cmd in ('gh pr create --title t --body "$BODY"', 'gh pr create --body="$BODY"', 'gh pr create -b "$BODY"',
                    'gh pr create --body "${B}"', 'gh api -X POST repos/o/r/pulls -f body="$X"',
                    'gh api -X POST repos/o/r/pulls --raw-field body="$X"', 'gh api -X POST repos/o/r/pulls -F body="$X"'):
            self.assertIsNone(corpo_di(cmd), cmd)
        self.assertEqual(corpo_di("gh pr create --body 'solo una riga'"), "solo una riga")

    def test_sezioni_nel_codice_recintato_non_contano(self):
        for rec in ("```", "~~~"):
            tutto = f"{rec}\n{PIENO_PR}{rec}\n"
            self.assertEqual(sezioni_di(tutto), [f"manca «## {s}»" for s in
                             ("Cosa fa", "Perché", "Parte del progetto", "Come si verifica", "Rischi e limiti")], rec)
        solo_testo = ("## Cosa fa\n```\ntesto\n```\n\n## Perché\n~~~\ntesto\n~~~\n\n## Parte del progetto\nCI.\n\n"
                      "## Come si verifica\nx\n\n## Rischi e limiti\ny\n")
        self.assertEqual(sezioni_di(solo_testo), ["«## Cosa fa» è vuota", "«## Perché» è vuota"])
        non_chiuso = "## Cosa fa\nUna cosa.\n\n```\n## Perché\nmotivo\n"
        self.assertIn("manca «## Perché»", sezioni_di(non_chiuso))

    def test_il_riassunto_sta_in_testa_e_nell_ordine_del_modello(self):
        sez = ["Cosa fa", "Perché", "Parte del progetto", "Come si verifica", "Rischi e limiti"]
        def corpo(ordine, prima="", dopo="---\nNodo: R-002\nChiude: no\n"):
            return prima + "".join(f"## {s}\ntesto\n\n" for s in ordine) + dopo
        self.assertEqual(sezioni_di(corpo(sez)), [])
        self.assertEqual(sezioni_di(corpo(sez, prima="<!-- claude-projects-attribution x -->\n_Requested by Jfs_\n\n")), [])
        self.assertEqual(sezioni_di(corpo(sez, prima="_Requested by Jfs_\n_Session: x_\n")), [])
        scambiate = [sez[1], sez[0], *sez[2:]]
        self.assertEqual(sezioni_di(corpo(scambiate)), ["«## Perché» viene prima di «## Cosa fa»: l'ordine è quello del modello"])
        r = sezioni_di(corpo(sez, prima="## Note\nciao\n\n"))
        self.assertEqual(r, ["le sezioni del riassunto non sono in testa: prima c'è «## Note»"])
        r = sezioni_di(corpo(sez, prima="Nodo: R-1\n\n"))
        self.assertEqual(r, ["le sezioni del riassunto non sono in testa: prima c'è «Nodo: R-1»"])
        r = sezioni_di(corpo(sez, prima="---\n"))
        self.assertEqual(r, ["le sezioni del riassunto non sono in testa: prima c'è «---»"])
        r = sezioni_di(corpo(sez, prima="Un preambolo.\n"))
        self.assertEqual(len(r), 1)
        self.assertIn("non sono in testa", r[0])
        # una riga «---» fra le sezioni le spezza
        r = sezioni_di(corpo(sez[:2], dopo="---\n") + corpo(sez[2:], dopo=""))
        self.assertEqual(r, ["fra le sezioni del riassunto c'è «---», prima di «## Parte del progetto»: vanno di seguito"])
        r = sezioni_di(corpo(sez[:2], dopo="## Esempio\nx\n\n") + corpo(sez[2:]))
        self.assertEqual(r, ["fra le sezioni del riassunto c'è «## Esempio», prima di «## Parte del progetto»: vanno di seguito"])

    def test_sottotitoli_e_recinti_dentro_le_sezioni(self):
        """Rilievi del verificatore: un ### dentro una sezione ne è il contenuto; un <!-- nel codice non mangia il corpo;
        una riga ```x``` non apre un recinto (CommonMark: niente backtick nell'info string)."""
        self.assertEqual(sezioni_di(PIENO_PR.replace("Una cosa.\n", "Una cosa.\n### Dettaglio\nx\n")), [])
        codice = PIENO_PR.replace("Una cosa.\n", "Una cosa.\n```\nRE = \"<!--\"\n```\n") + "<!-- nota -->\n"
        self.assertEqual(sezioni_di(codice), [])
        self.assertEqual(sezioni_di(PIENO_PR.replace("Una cosa.\n", "```bash -c x```\n")), [])
        self.assertIn("non sono in testa", sezioni_di("# Titolo\n\n" + PIENO_PR)[0])

    def test_il_modello_compilato_passa(self):
        import re
        modello = (REPO / ".github" / "pull_request_template.md").read_text(encoding="utf-8")
        compilato = re.sub(r"(?m)^(## [^\n]+)\n\n<!--.*?-->", r"\1\n\ntesto", modello, flags=re.S)
        self.assertEqual(sezioni_di(compilato), [])

    def test_il_modello_delle_pr_ha_le_sezioni_vuote(self):
        """Il modello passa la forma ma non il controllo: le sezioni sono solo commenti finché chi apre la PR non le scrive."""
        modello = (REPO / ".github" / "pull_request_template.md").read_text(encoding="utf-8")
        for s in ("Cosa fa", "Perché", "Parte del progetto", "Come si verifica", "Rischi e limiti"):
            self.assertIn(f"## {s}", modello)
        self.assertRegex(modello, r"(?m)^Nodo: R-nnn$")
        r = esegui(dag(), "--sezioni-in", str(REPO / ".github" / "pull_request_template.md"))
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stdout.count("è vuota"), 5, r.stdout)

    def test_diff_nodo(self):
        base = dag()
        testa_ok = base.replace("Aperto", "Aperto modificato")
        testa_male = testa_ok.replace("Fatto", "Fatto toccato")
        def f(t):
            h = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False)
            h.write(t)
            h.close()
            return h.name
        self.assertEqual(esegui(dag(), "--diff-nodo", f(base), f(testa_ok), "R-002").returncode, 0)
        r = esegui(dag(), "--diff-nodo", f(base), f(testa_male), "R-002")
        self.assertEqual(r.returncode, 1)
        self.assertIn("R-001 cambiato", r.stdout)

    def test_diff_nodo_ignora_la_milestone_degli_altri_nodi(self):
        """ADR-0177: la milestone è la collocazione del nodo, come Ordine: una migrazione non tocca il contenuto."""
        def f(t):
            h = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False)
            h.write(t)
            h.close()
            return h.name
        base = dag()
        con = base.replace("  - Resp:", "  - Milestone: v1.2.0 · Resp:")
        self.assertNotEqual(base, con)
        self.assertEqual(esegui(dag(), "--diff-nodo", f(base), f(con), "R-002").returncode, 0)
        # il contenuto resta protetto: cambiare un altro campo con la Milestone continua a fallire
        male = con.replace("Fatto", "Fatto toccato")
        self.assertEqual(esegui(dag(), "--diff-nodo", f(base), f(male), "R-002").returncode, 1)

    def test_diff_nodo_con_main_ignora_i_nodi_arrivati_da_main(self):
        """ADR-0169: nel riallineo del ramo di gruppo, un nodo uguale alla sua copia su main non è della PR."""
        def f(t):
            h = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False)
            h.write(t)
            h.close()
            return h.name
        base = dag()
        main = base.replace("Fatto", "Fatto su main")
        testa = main.replace("Aperto", "Aperto modificato")
        self.assertEqual(esegui(dag(), "--diff-nodo", f(base), f(testa), "R-002").returncode, 1)
        r = esegui(dag(), "--diff-nodo", f(base), f(testa), "R-002", "--main", f(main))
        self.assertEqual(r.returncode, 0, r.stdout)
        # un cambio che su main non c'è resta della PR, anche con --main
        testa_male = testa.replace("Fatto su main", "Fatto altrove")
        r = esegui(dag(), "--diff-nodo", f(base), f(testa_male), "R-002", "--main", f(main))
        self.assertEqual(r.returncode, 1)
        self.assertIn("R-001 cambiato", r.stdout)

    def test_diff_nodo_ignora_il_campo_ordine(self):
        base = dag()
        con_ordine = base.replace("  - Padre: A", "  - Padre: A · Ordine: 3", 1)
        self.assertNotEqual(base, con_ordine)
        h = []
        for t in (base, con_ordine):
            f = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False)
            f.write(t)
            f.close()
            h.append(f.name)
        self.assertEqual(esegui(dag(), "--diff-nodo", h[0], h[1], "nuovo").returncode, 0)

    def test_diff_nodo_ignora_il_campo_card(self):
        base = dag()
        con_card = base.replace("  - Padre: A", "  - Padre: A · Card: cmsg_x", 1)
        self.assertNotEqual(base, con_card)
        h = []
        for t in (base, con_card):
            f = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False)
            f.write(t)
            f.close()
            h.append(f.name)
        self.assertEqual(esegui(dag(), "--diff-nodo", h[0], h[1], "nuovo").returncode, 0)

    def test_diff_nodo_boccia_ancora_il_contenuto_di_un_altro_nodo(self):
        """Allentato per `Ordine` (MS-0268): una modifica vera a un altro nodo, anche insieme a `Ordine`, resta bocciata."""
        base = dag()
        con_ordine = base.replace("  - Padre: A · Visto", "  - Padre: A · Ordine: 3 · Visto", 1)
        varianti = {
            "stato": con_ordine.replace("- [x] **R-001**", "- [ ] **R-001**"),
            "Visto": con_ordine.replace("#12 · abcdef1", "#13 · 1234567"),
            "Dip": con_ordine.replace("Dip: —", "Dip: R-002", 1),
            "testo": con_ordine.replace("Fonte: prova", "Fonte: altra", 1),
            "titolo": con_ordine.replace("**R-001** Fatto", "**R-001** Fatto e rifatto"),
        }
        for nome, testa in varianti.items():
            with self.subTest(modifica=nome):
                self.assertNotEqual(testa, con_ordine)
                h = []
                for x in (base, testa):
                    f = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False)
                    f.write(x)
                    f.close()
                    h.append(f.name)
                r = esegui(dag(), "--diff-nodo", h[0], h[1], "nuovo")
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn("R-001 cambiato", r.stdout)

    def test_visto_al_merge(self):
        r, piano, _ = esegui_file(dag(), "--visto", "R-002", "77", "abcdef0123456789", "action")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("- [x] **R-002**", piano)
        self.assertIn("Visto: #77 · abcdef01", piano)
        self.assertEqual(esegui(piano, "--check").returncode, 0)
        self.assertEqual(esegui_file(dag(), "--visto", "R-999", "1", "abcdef0", "a")[0].returncode, 2)

    def test_visto_fuori_ordine_resta_in_attesa(self):
        # R-002 dipende da R-001: se R-001 non è [x], il Visto di R-002 non si scrive e l'uscita è 3
        piano = dag().replace("- [x] **R-001**", "- [ ] **R-001**").replace("Visto: #12 · abcdef1", "—")
        piano = piano.replace("- [ ] **R-002** Aperto", "- [ ] **R-002** Aperto")
        r, dopo, _ = esegui_file(piano, "--visto", "R-002", "77", "abcdef0123456789", "action")
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertIn("in attesa di R-001", r.stdout)
        self.assertEqual(dopo, piano)

    def test_cruscotto_readme(self):
        marc = "# R\n<!-- piano:inizio -->\nvecchio\n<!-- piano:fine -->\nfine\n"
        r, _, _ = esegui_file(dag(), "--check-readme", readme=marc)
        self.assertEqual(r.returncode, 1)
        r, _, rd = esegui_file(dag(), "--aggiorna-readme", readme=marc)
        self.assertEqual(r.returncode, 0)
        self.assertIn("```mermaid", rd)
        self.assertIn("A · prova", rd)
        self.assertTrue(rd.endswith("fine\n"))
        r, _, _ = esegui_file(dag(), "--check-readme", readme=rd)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(esegui_file(dag(), "--check-readme", readme="# senza\n")[0].returncode, 2)

    def test_misura_mensile(self):
        r = esegui(dag(), "--misura-mensile")
        self.assertIn("2026-12 · pezzi persi", r.stdout)

    def test_ricostruisci_non_scrive(self):
        r = esegui(dag(), "--ricostruisci")
        self.assertEqual(r.returncode, 0)


class NodoConRientro(unittest.TestCase):
    """RE_NODO accetta il rientro: la nota del coordinatore arriva indentata dentro un relay."""

    def test_rientro_di_spazi_e_tab(self):
        m = Trailer._mod()
        for testo, atteso in (("Nodo: R-059", "R-059"), ("      Nodo: R-059", "R-059"),
                              ("<note>\n      Nodo: R-059\n</note>", "R-059"), ("\tNodo: nuovo", "nuovo"),
                              ("  Nodo: nessuno (refuso)", "nessuno (refuso)")):
            self.assertEqual(m.nodo_dichiarato(testo), atteso, testo)

    def test_i_rifiuti_restano(self):
        m = Trailer._mod()
        for testo in ("il Nodo: R-100 è il mio", "  Nodo: R-100, R-101", "Nodo: boh", "  Nodo: boh",
                      "x Nodo: R-100", "Nodo: R-100 e altro"):
            self.assertIsNone(m.nodo_dichiarato(testo), testo)

    def test_trailer_nodi_invariato(self):
        m = Trailer._mod()
        t = m.trailer_nodi(Trailer._log(("a1", "uno", "Corpo\n\n  Nodo: R-010\nChiude: sì")))
        self.assertEqual(t["R-010"][1], "sì")


class Trailer(unittest.TestCase):
    """`trailer_nodi` e il motivo di promozione di un nodo senza dipendenza (R-143, misurato il 2/12)."""

    @staticmethod
    def _mod():
        import importlib.util
        spec = importlib.util.spec_from_file_location("piano_ripresa_t", SCRIPT)
        m = importlib.util.module_from_spec(spec)
        sys.modules["piano_ripresa_t"] = m
        spec.loader.exec_module(m)
        return m

    @staticmethod
    def _log(*commit):
        return "".join(f"{s}\x1f{o}\x1f{c}\x1e" for s, o, c in commit)

    def test_chiude_no_e_testo_citato_non_contano(self):
        m = self._mod()
        squash = "Corpo di una PR.\n\nNodo: R-128\nChiude: no\n\nAltro commit\n\nNodo: R-133\nChiude: sì\n"
        t = m.trailer_nodi(self._log(("abc1234", "squash", squash), ("def5678", "cita", "Vedi anche Nodo: R-200 nel testo")))
        self.assertEqual(t["R-128"][1], "no")
        self.assertEqual(t["R-133"][1], "sì")
        self.assertNotIn("R-200", t)

    def test_con_piu_trailer_vince_si(self):
        m = self._mod()
        t = m.trailer_nodi(self._log(("a1", "uno", "Nodo: R-010\nChiude: no"), ("b2", "due", "Nodo: R-010\nChiude: sì")))
        self.assertEqual(t["R-010"][1], "sì")

    def test_i_gradini_di_un_canale_non_sono_duplicati(self):
        a = punto("R-003").replace("Resp: Jfs", "Padre: A · Canale: testing · Resp: Jfs")
        b = punto("R-004", dip="R-003").replace("Resp: Jfs", "Padre: A · Canale: stable · Resp: Jfs")
        c = punto("R-005").replace("Resp: Jfs", "Padre: A · Resp: Jfs").replace("Titolo R-005", "Titolo R-003")
        r = esegui(dag() + "\n" + a + "\n" + b.replace("Titolo R-004", "Titolo R-003"), "--potatura")
        self.assertNotIn("quasi uguali", r.stdout)
        r = esegui(dag() + "\n" + a + "\n" + c, "--potatura")
        self.assertIn("R-003 e R-005 hanno titoli quasi uguali", r.stdout)

    def test_motivo_nodo_non_implementato_senza_dipendenza(self):
        piano = dag() + "\n" + punto("R-003").replace("Resp: Jfs", "Padre: A · Canale: testing · Resp: Jfs")
        r = esegui(piano, "--promozioni", "--oggi", "2026-12-02")
        self.assertIn("non ancora implementato", r.stdout)
        self.assertNotIn("nessuna dipendenza dal canale unstable", r.stdout)


class Hook(unittest.TestCase):
    def _repo(self, messaggio):
        d = tempfile.mkdtemp()
        def g(*a):
            return subprocess.run(["git", "-c", "user.email=a@b", "-c", "user.name=t", *a], cwd=d, capture_output=True, text=True)
        g("init", "-q", "-b", "main")
        (Path(d) / "f").write_text("1")
        g("add", "."); g("commit", "-qm", "base")
        g("update-ref", "refs/remotes/origin/main", "HEAD")
        g("checkout", "-qb", "lavoro")
        (Path(d) / "f").write_text("2")
        g("commit", "-qam", messaggio)
        return d

    def _hook(self, d, comando):
        r = subprocess.run([sys.executable, str(SCRIPT), "--hook"], input=json.dumps({"tool_input": {"command": comando}}),
                           capture_output=True, text=True, cwd=d, timeout=60)
        return r

    def test_push_senza_nodo_si_ferma(self):
        d = self._repo("modifica")
        r = self._hook(d, "git push -u origin lavoro")
        self.assertEqual(r.returncode, 2)
        self.assertIn("Nodo: R-nnn", r.stderr)

    def test_push_con_nodo_passa(self):
        d = self._repo("modifica\n\nNodo: R-042")
        self.assertEqual(self._hook(d, "git push -u origin lavoro").returncode, 0)

    PIENO = ("## Cosa fa\nUna cosa.\n\n## Perché\nUn motivo.\n\n## Parte del progetto\nCI.\n\n"
             "## Come si verifica\n`pytest`.\n\n## Rischi e limiti\nNessuno.\n\n---\nNodo: R-002\nChiude: no\n")

    def test_pr_senza_riassunto_si_ferma_prima_di_partire(self):
        """R-158: la correzione sta nella catena di chi apre la PR, non in un bot che scrive dopo."""
        d = self._repo("modifica\n\nNodo: R-042")
        (Path(d) / "corpo.md").write_text("Nodo: R-042\nChiude: no\n")
        (Path(d) / "pieno.md").write_text(self.PIENO)
        casi = (("gh api -X POST repos/o/r/pulls -f title=t -F body=@corpo.md", 2),
                ("gh api -X POST repos/o/r/pulls -f title=t -F body=@pieno.md", 0),
                ("gh api -X PATCH repos/o/r/pulls/12 -F body=@corpo.md", 2),
                ("gh pr create --title t --body-file corpo.md", 2),
                ("gh pr create --title t -b 'solo una riga'", 2),
                ("gh api -X POST repos/o/r/pulls/12/reviews -f body=ok", 0),
                ("gh api -X POST repos/o/r/pulls -f title=t -f body=\"$(cat corpo.md)\"", 0))
        for comando, rc in casi:
            r = self._hook(d, comando)
            self.assertEqual(r.returncode, rc, comando + r.stderr)
            if rc:
                self.assertIn("--bozza-corpo", r.stderr)

    def test_bozza_corpo_dal_ramo(self):
        d = self._repo("modifica\n\nNodo: R-042\nChiude: sì")
        def g(*a):
            return subprocess.run(["git", "-c", "user.email=a@b", "-c", "user.name=t", *a], cwd=d, capture_output=True, text=True)
        (Path(d) / "plans").mkdir()
        (Path(d) / "plans" / "CHANGELOG.md").write_text("- 2026-12-05 · Il corpo delle PR ha il riassunto.\n")
        (Path(d) / "plans" / "MEMORIA-STORICA.md").write_text("### MS-0412 · R-042\n\nJfs vuole corpi leggibili da chi non apre il diff, con le sezioni.\n")
        g("add", "."); g("commit", "-qm", "piano\n\nNodo: R-042")
        r = subprocess.run([sys.executable, str(SCRIPT), "--bozza-corpo", "--radice", str(REPO)], capture_output=True, text=True, cwd=d, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        b = r.stdout
        self.assertIn("Il corpo delle PR ha il riassunto.", b)
        self.assertIn("Jfs vuole corpi leggibili", b)
        self.assertIn("- piano e archivio dei piani: 2 file", b)
        self.assertIn("Nodo: R-042\nChiude: sì\nMS: MS-0412", b)
        m = sezioni_di(b)
        self.assertEqual(m, ["«## Come si verifica» è vuota", "«## Rischi e limiti» è vuota"])
        # con il campo Origine, il Perché viene da lì e non da Temi
        (Path(d) / "plans" / "MEMORIA-STORICA.md").write_text(
            "### MS-0412 · R-042\n\n- **Temi:** corpo-pr, template, hook, ci, testing, leggibilita\n"
            "- **Origine:** Jfs chiede un riassunto in testa che una persona capisca.\n")
        g("add", "."); g("commit", "-qm", "origine\n\nNodo: R-042")
        r = subprocess.run([sys.executable, str(SCRIPT), "--bozza-corpo", "--radice", str(REPO)], capture_output=True, text=True, cwd=d, timeout=60)
        self.assertIn("Jfs chiede un riassunto in testa", r.stdout)
        self.assertNotIn("corpo-pr, template", r.stdout)
        # una riga di tabella del CHANGELOG dà solo la colonna «cosa»
        (Path(d) / "plans" / "CHANGELOG.md").write_text("| 2026-12-05 | PIANO-X | Il riassunto in testa. | `a.py` | nota |\n")
        g("add", "."); g("commit", "-qm", "tabella\n\nNodo: R-042")
        r = subprocess.run([sys.executable, str(SCRIPT), "--bozza-corpo", "HEAD~1", "--radice", str(REPO)], capture_output=True, text=True, cwd=d, timeout=60)
        self.assertIn("\nIl riassunto in testa.\n", r.stdout)
        self.assertNotIn("PIANO-X", r.stdout)

    def test_altri_comandi_passano(self):
        d = self._repo("modifica")
        self.assertEqual(self._hook(d, "git status").returncode, 0)
        self.assertEqual(self._hook(d, "echo git push").returncode, 0)


class TestGuida(unittest.TestCase):
    """La guida (riferimento + spiegazione) non perde i pezzi."""

    RIF = REPO / "docs" / "reference" / "RIFERIMENTO-PIANO-DI-RIPRESA.md"
    PERCHE = REPO / "docs" / "explanation" / "PIANO-DI-RIPRESA-PERCHE.md"
    INDICE = REPO / "docs" / "INDEX.md"
    WORKFLOW = REPO / ".github" / "workflows" / "piano.yml"
    PAROLE_MERMAID = ("graph", "flowchart", "sequenceDiagram", "classDiagram", "stateDiagram-v2",
                      "stateDiagram", "erDiagram", "gantt", "journey", "pie", "mindmap", "timeline",
                      "gitGraph", "quadrantChart", "requirementDiagram", "C4Context")

    @staticmethod
    def _modi():
        import ast
        albero = ast.parse(SCRIPT.read_text(encoding="utf-8"))
        modi = set()
        for n in ast.walk(albero):
            if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "add_argument":
                for a in n.args:
                    if isinstance(a, ast.Constant) and isinstance(a.value, str) and a.value.startswith("--"):
                        modi.add(a.value)
        return modi

    @staticmethod
    def _blocchi_mermaid(testo):
        import re
        return re.findall(r"```mermaid\n(.*?)```", testo, flags=re.S)

    def test_ogni_modo_e_nel_riferimento(self):
        modi = self._modi()
        self.assertGreater(len(modi), 10, "il parser non e' stato letto")
        testo = self.RIF.read_text(encoding="utf-8")
        import re
        # parola intera: «--check» non deve essere soddisfatto da «--check-readme»
        mancanti = sorted(m for m in modi if not re.search(rf"(?<![\w-]){re.escape(m)}(?![\w-])", testo))
        self.assertEqual(mancanti, [], f"modi non citati nel riferimento: {mancanti}")

    def test_ogni_job_e_nel_riferimento(self):
        import re
        flusso = self.WORKFLOW.read_text(encoding="utf-8")
        blocco = flusso.split("\njobs:", 1)[1]
        jobs = re.findall(r"^  ([A-Za-z0-9_-]+):\s*$", blocco, flags=re.M)
        self.assertTrue(jobs, "nessun job trovato in piano.yml")
        testo = self.RIF.read_text(encoding="utf-8")
        mancanti = [j for j in jobs if j not in testo]
        self.assertEqual(mancanti, [], f"job non citati nel riferimento: {mancanti}")

    def test_job_che_scrivono_nella_issue_hanno_lo_stesso_gruppo(self):
        """R-149: due job che chiamano piano_issue.sh non corrono insieme, o creano due issue."""
        import re
        flusso = self.WORKFLOW.read_text(encoding="utf-8")
        blocco = flusso.split("\njobs:", 1)[1]
        pezzi = re.split(r"^  (?=[A-Za-z0-9_-]+:\s*$)", blocco, flags=re.M)
        gruppi = {}
        for pezzo in pezzi:
            if "piano_issue.sh" not in pezzo:
                continue
            nome = pezzo.split(":", 1)[0]
            m = re.search(r"concurrency:\s*\n\s+group:\s*(\S+)", pezzo)
            gruppi[nome] = m.group(1) if m else None
        self.assertGreaterEqual(len(gruppi), 2, f"job che scrivono nella issue: {gruppi}")
        self.assertNotIn(None, gruppi.values(), f"job senza concurrency: {gruppi}")
        self.assertEqual(len(set(gruppi.values())), 1, f"gruppi diversi: {gruppi}")

    def test_mermaid_valido(self):
        trovati = 0
        for pagina in (self.RIF, self.PERCHE):
            for i, blocco in enumerate(self._blocchi_mermaid(pagina.read_text(encoding="utf-8")), 1):
                trovati += 1
                nome = f"{pagina.name} blocco {i}"
                righe = [r for r in blocco.splitlines() if r.strip() and not r.strip().startswith("%%")]
                if righe and righe[0].strip() == "---":  # front matter
                    righe = righe[righe.index(next(r for r in righe[1:] if r.strip() == "---")) + 1:]
                self.assertTrue(righe, f"{nome}: vuoto")
                prima = righe[0].split()[0]
                self.assertIn(prima, self.PAROLE_MERMAID, f"{nome}: parola chiave {prima!r}")
                codice = "\n".join(righe)
                self.assertEqual(codice.count('"') % 2, 0, f"{nome}: virgolette dispari")
                pila = []
                coppie = {")": "(", "]": "[", "}": "{"}
                in_str = False
                for c in codice:
                    if c == '"':
                        in_str = not in_str
                    elif not in_str and c in "([{":
                        pila.append(c)
                    elif not in_str and c in coppie:
                        self.assertTrue(pila and pila.pop() == coppie[c], f"{nome}: {c!r} senza apertura")
                self.assertEqual(pila, [], f"{nome}: parentesi non chiuse {pila}")
        self.assertGreater(trovati, 0, "nessun blocco mermaid nelle due pagine")

    def test_pagine_collegate_e_nell_indice(self):
        rif = self.RIF.read_text(encoding="utf-8")
        perche = self.PERCHE.read_text(encoding="utf-8")
        self.assertIn(self.PERCHE.name, rif)
        self.assertIn(self.RIF.name, perche)
        indice = self.INDICE.read_text(encoding="utf-8")
        for pagina in (self.RIF, self.PERCHE):
            self.assertIn(pagina.name, indice, f"{pagina.name} non e' in docs/INDEX.md")


def _carica_modulo():
    import importlib.util
    spec = importlib.util.spec_from_file_location("piano_ripresa_paralleli", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(SCRIPT.parent))
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.path.remove(str(SCRIPT.parent))
    return mod


def verdetto_finto(k, motivo=None):
    """Quello che restituisce contatore_token.decidi, senza leggere nessun registro."""
    if k:
        riga = f"AVVIA {k} thread insieme" if k > 1 else "AVVIA 1 thread, uno alla volta"
        return {"decisione": "AVVIA", "k": k, "motivo": None, "riga": riga}
    return {"decisione": "ATTENDI", "k": 0, "motivo": motivo or "finestra chiusa",
            "riga": f"ATTENDI: {motivo or 'finestra chiusa'}"}


def nodo(i, casella=" ", dip="—", file="", thread="", ordine=None):
    """Un punto sintetico: `file` finisce in Chiusura, in backtick come nel piano vero."""
    campi = ["Padre: A", f"Resp: Jfs", f"Dip: {dip}", "Dal: 2026-12-01", "Fonte: prova"]
    if thread:
        campi.append(f"Thread: {thread}")
    if ordine is not None:
        campi.append(f"Ordine: {ordine}")
    chiusura = "fatto" + "".join(f" `{f}`" for f in file.split()) + "."
    return (f"- [{casella}] **{i}** Titolo {i}\n  - " + " · ".join(campi) + "\n"
            f"  - Chiusura: {chiusura}\n  - Misura: `true`\n")


class Paralleli(unittest.TestCase):
    """`--paralleli N`: fino a N nodi da avviare insieme (R-146). Il verdetto è simulato."""

    @classmethod
    def setUpClass(cls):
        cls.mod = _carica_modulo()

    def esegui(self, nodi, n=3, verdetto=None, lavoro=None, extra=()):
        import contextlib
        import io
        from unittest import mock
        testo = "**Schema**: 1\n\n## Ondata A · prova\n\n" + "\n".join(nodi)
        verdetto = verdetto if verdetto is not None else verdetto_finto(5)
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "plans").mkdir()
            (Path(d) / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md").write_text(testo, encoding="utf-8")
            if lavoro is not None:
                (Path(d) / "plans" / "lavoro-in-corso.json").write_text(json.dumps(lavoro), encoding="utf-8")
            chiamate = []

            def finto(richiesti):
                chiamate.append(richiesti)
                return verdetto

            out = io.StringIO()
            vecchia = self.mod.RADICE
            try:
                with mock.patch.object(self.mod, "verdetto_token", finto), contextlib.redirect_stdout(out):
                    rc = self.mod.main(["--radice", d, "--oggi", "2026-12-02", "--paralleli", str(n), *extra])
            finally:
                self.mod.RADICE = vecchia
        self.chiamate = chiamate
        return rc, out.getvalue()

    def test_sceglie_fino_a_n_indipendenti(self):
        rc, out = self.esegui([nodo("R-001", file="scripts/a.py"), nodo("R-002", file="scripts/b.py"),
                               nodo("R-003", file="scripts/c.py")], n=2)
        self.assertEqual(rc, 0, out)
        self.assertIn("R-001", out)
        self.assertIn("R-002", out)
        self.assertNotIn("R-003", out.split("Scartati")[0])
        self.assertEqual(self.chiamate, [2])

    def test_conflitto_di_file(self):
        rc, out = self.esegui([nodo("R-001", file="scripts/a.py"), nodo("R-002", file="scripts/a.py scripts/b.py"),
                               nodo("R-003", file="scripts/c.py")])
        self.assertEqual(rc, 0)
        scelti, scartati = out.split("Scartati")
        self.assertIn("R-001", scelti)
        self.assertIn("R-003", scelti)
        self.assertNotIn("R-002", scelti)
        self.assertIn("R-002", scartati)
        self.assertIn("scripts/a.py", scartati)

    def test_una_cartella_confligge_con_i_suoi_file(self):
        rc, out = self.esegui([nodo("R-001", file="scripts/"), nodo("R-002", file="scripts/b.py")])
        self.assertIn("conflitto di file con R-001", out)

    def test_i_file_del_registro_non_sono_conflitti(self):
        piano = "plans/PIANO-RIPRESA-ORCHESTRATA.md plans/CHANGELOG.md"
        rc, out = self.esegui([nodo("R-001", file=piano + " scripts/a.py"), nodo("R-002", file=piano + " scripts/b.py")])
        self.assertEqual(rc, 0)
        self.assertNotIn("conflitto", out)

    def test_file_dei_rami_aperti(self):
        lavoro = {"filoni": [{"id": "x", "stato": "in-corso", "rami": ["claude/x"], "repo": ["scripts/a.py"]},
                             {"id": "y", "stato": "fermo", "rami": [], "repo": ["scripts/b.py"]}]}
        rc, out = self.esegui([nodo("R-001", file="scripts/a.py"), nodo("R-002", file="scripts/b.py")], lavoro=lavoro)
        scelti, scartati = out.split("Scartati")
        self.assertNotIn("R-001", scelti)
        self.assertIn("R-001", scartati)
        self.assertIn("ramo aperto", scartati)
        self.assertIn("R-002", scelti, "un filone fermo non tiene i suoi file")

    def test_senza_lavoro_in_corso_lo_dice(self):
        rc, out = self.esegui([nodo("R-001", file="scripts/a.py")])
        self.assertEqual(rc, 0)
        self.assertIn("rami aperti non misurati", out)

    def test_thread_attivo_esclude_il_nodo(self):
        rc, out = self.esegui([nodo("R-001", thread="Un thread vivo"), nodo("R-002"),
                               nodo("R-003", casella="~")])
        scelti, scartati = out.split("Scartati")
        self.assertIn("R-002", scelti)
        self.assertNotIn("R-001", scelti)
        self.assertIn("già preso", scartati)
        self.assertIn("Un thread vivo", scartati)
        self.assertIn("R-003", scartati)

    def test_dipendenza_non_fatta_non_e_pronta(self):
        rc, out = self.esegui([nodo("R-001"), nodo("R-002", dip="R-001")])
        self.assertIn("R-001", out.split("Scartati")[0])
        self.assertNotIn("R-002", out.split("Scartati")[0])

    def test_dipendenza_reciproca_anche_transitiva(self):
        punti = self.mod.leggi("**Schema**: 1\n\n" + "\n".join(
            [nodo("R-001"), nodo("R-002", dip="R-001"), nodo("R-003", dip="R-002"), nodo("R-004")]))
        scelti, scartati = self.mod.scegli_paralleli(punti, ["R-003", "R-001", "R-004"], 3, {})
        self.assertEqual([p["id"] for p in scelti], ["R-003", "R-004"])
        self.assertEqual(scartati, [("R-001", "R-003 dipende da lui, anche indirettamente")])

    def test_tetto_k_minore_di_n(self):
        rc, out = self.esegui([nodo("R-001"), nodo("R-002"), nodo("R-003")], n=3, verdetto=verdetto_finto(1))
        self.assertEqual(rc, 0)
        self.assertIn("R-001", out)
        self.assertNotIn("R-002", out.split("Scartati")[0])
        self.assertIn("AVVIA 1 thread", out)

    def test_n_minore_di_k(self):
        rc, out = self.esegui([nodo("R-001"), nodo("R-002"), nodo("R-003")], n=1, verdetto=verdetto_finto(4))
        self.assertNotIn("R-002", out.split("Scartati")[0])

    def test_attendi_esce_3(self):
        rc, out = self.esegui([nodo("R-001")], verdetto=verdetto_finto(0, "limite settimanale segnalato"))
        self.assertEqual(rc, 3)
        self.assertIn("ATTENDI: limite settimanale segnalato", out)
        self.assertNotIn("R-001", out)

    def test_nessun_nodo_esce_3(self):
        rc, out = self.esegui([nodo("R-001", casella="x")])
        self.assertEqual(rc, 3)
        self.assertIn("nessun nodo", out)

    def test_json(self):
        rc, out = self.esegui([nodo("R-001", file="scripts/a.py"), nodo("R-002", file="scripts/a.py")],
                              extra=("--json",))
        d = json.loads(out)
        self.assertEqual([x["id"] for x in d["scelti"]], ["R-001"])
        self.assertEqual(d["scartati"][0]["id"], "R-002")
        self.assertEqual(d["verdetto"]["decisione"], "AVVIA")
        self.assertIn("rami", d)

    def test_senza_registro_il_verdetto_e_attendi(self):
        """Il verdetto vero, con un registro che non c'è: ATTENDI, mai un azzardo."""
        from unittest import mock
        ct = self.mod._contatore()
        with tempfile.TemporaryDirectory() as d, mock.patch.object(ct, "REGISTRO", Path(d) / "manca.jsonl"):
            v = self.mod.verdetto_token(3)
        self.assertEqual(v["decisione"], "ATTENDI")
        self.assertTrue(v["riga"].startswith("ATTENDI: "))

    def test_verdetto_illeggibile_e_attendi(self):
        from unittest import mock
        ct = self.mod._contatore()
        with tempfile.TemporaryDirectory() as d:
            reg = Path(d) / "r.jsonl"
            reg.write_text("non json\n", encoding="utf-8")
            with mock.patch.object(ct, "REGISTRO", reg):
                v = self.mod.verdetto_token(3)
        self.assertEqual(v["decisione"], "ATTENDI")

    def test_estrae_i_percorsi_dal_testo(self):
        punti = self.mod.leggi("**Schema**: 1\n\n" + nodo("R-001", file="scripts/a.py:12-20 docs/x.md"))
        self.assertEqual(self.mod.file_del_nodo(punti[0]), {"scripts/a.py", "docs/x.md"})


class Ingresso(unittest.TestCase):
    """R-153: chi riparte con solo il repo arriva al piano da tre porte."""

    def test_le_tre_porte_nominano_il_piano(self):
        for f in ("AGENTS.md", "MEMORIA.md", "scripts/claude-progetto.sh"):
            testo = (REPO / f).read_text(encoding="utf-8")
            self.assertIn("piano_ripresa.py", testo, f)
            self.assertIn("--rientro", testo, f)
            self.assertIn("--ordine", testo, f)


class StatoEOrdine(unittest.TestCase):
    """`--stato` e `--ordine` danno lo stesso prossimo punto, e non mandano a rifare ciò che è già su main (R-154)."""

    @staticmethod
    def _mod():
        return Trailer._mod()

    def _registro(self):
        m = self._mod()
        testo = (punto("R-001", "~") + punto("R-002") + punto("R-003") + punto("R-004", dip="R-002")).replace(
            "- [ ] **R-002** Titolo R-002\n  - Resp: Jfs", "- [ ] **R-002** Titolo R-002\n  - Resp: Jfs · Ordine: 9").replace(
            "- [ ] **R-003** Titolo R-003\n  - Resp: Jfs", "- [ ] **R-003** Titolo R-003\n  - Resp: Jfs · Ordine: 2")
        return m, m.leggi("**Schema**: 1\n\n" + testo)

    def test_i_pronti_di_stato_seguono_l_ordine(self):
        m, punti = self._registro()
        out = m.stato(punti, set(), {}, None, m.dt.date(2026, 12, 2))
        riga = next(r for r in out.splitlines() if r.startswith("Prossimi pronti"))
        self.assertLess(riga.index("R-003"), riga.index("R-002"))
        self.assertNotIn("R-001", riga)  # già [~]: è in corso, non parte

    def test_una_pr_entrata_toglie_il_nodo_dai_pronti_e_chiede_il_visto(self):
        m, punti = self._registro()
        lavoro = {"R-003": ("abc1234 PR", ""), "R-002": ("def5678 PR", "sì")}
        out = m.stato(punti, set(), {}, None, m.dt.date(2026, 12, 2), lavoro)
        riga = next(r for r in out.splitlines() if r.startswith("Prossimi pronti"))
        self.assertNotIn("R-003", riga)
        self.assertIn("R-002", riga)  # «Chiude: sì» non è questo caso: qui lo decide il Visto
        self.assertIn("serve il Visto", out)
        sequenza = "\n".join(m.ordine(punti, lavoro))
        self.assertIn("R-003", sequenza)
        self.assertRegex(sequenza, r"R-003.*già una PR su main")
        self.assertRegex("\n".join(m.ordine(punti, lavoro)), r"R-003 .*PR già su main")

    def test_la_riga_del_visto_elenca_solo_i_pronti(self):
        m, punti = self._registro()
        lavoro = {"R-001": ("abc1234 PR", ""), "R-004": ("def5678 PR", "")}  # [~] e con Dip aperta
        out = m.stato(punti, set(), {}, None, m.dt.date(2026, 12, 2), lavoro)
        self.assertNotIn("serve il Visto", out)

    def test_senza_git_lo_dice(self):
        m, punti = self._registro()
        self.assertIn("Git non letto", m.stato(punti, set(), {}, None, m.dt.date(2026, 12, 2)))


if __name__ == "__main__":
    unittest.main()
