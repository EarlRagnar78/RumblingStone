"""piano_ripresa.py: il registro dei punti con caselle (ADR-0161).

Ogni prova costruisce un piano finto in una cartella temporanea e chiama lo
script per processo. L'ultima classe controlla che il piano vero sia integro.
Solo `unittest` (parità dei due corridori).
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import warnings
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


def carica_modulo():
    import importlib.util
    spec = importlib.util.spec_from_file_location("piano_ripresa_tetto", SCRIPT)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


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

    def test_thread_tsv_del_piano_titolo_stato_ultimo_movimento(self):
        # R-140: il coordinatore esporta thread.tsv (titolo, stato, ultimo movimento)
        with tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False, encoding="utf-8") as f:
            f.write("titolo\tstato\tultimo movimento\n"
                    "Un thread che non c'è\tworking\t2026-12-20T13:19:00Z\n"
                    "Un thread già chiuso\tdone\t2026-12-01T10:00:00Z\n\n")
        r = esegui(dag(), "--check", "--thread", f.name)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Un thread che non c'è", r.stdout + r.stderr)
        self.assertNotIn("già chiuso", r.stdout + r.stderr)
        self.assertNotIn("«titolo»", r.stdout + r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_thread_tsv_con_soli_thread_chiusi_passa(self):
        with tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False, encoding="utf-8") as f:
            f.write("Un thread già chiuso\tdone\t2026-12-01T10:00:00Z\n")
        self.assertEqual(esegui(dag(), "--check", "--thread", f.name).returncode, 0)

    def _esito_thread(self, nome, contenuto):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / nome
            f.write_text(contenuto, encoding="utf-8")
            r = esegui(dag(), "--check", "--thread", str(f))
        self.assertNotIn("Traceback", r.stderr)
        return r

    def test_thread_tsv_senza_righe_di_dati_esce_2(self):
        # un export troncato non deve passare per «nessun thread senza nodo»
        for testo in ("", " \n\n", "titolo\tstato\tultimo movimento\n"):
            with self.subTest(testo=testo):
                self.assertEqual(self._esito_thread("t.tsv", testo).returncode, 2)

    def test_thread_tsv_senza_tabulazioni_esce_2(self):
        r = self._esito_thread("t.tsv", "Un thread   working   2026-12-20\n")
        self.assertEqual(r.returncode, 2)

    def test_thread_tsv_con_bom_e_thread_di_nome_titolo(self):
        r = self._esito_thread("t.tsv", "\ufefftitolo\tstato\nTitolo\tworking\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("«Titolo»", r.stdout + r.stderr)
        self.assertNotIn("«\ufefftitolo»", r.stdout + r.stderr)

    def test_thread_json_non_valido_esce_2_come_prima(self):
        for testo in ("", "null", '"abc"', "123", "[rotto", "testo libero"):
            with self.subTest(testo=testo):
                self.assertEqual(self._esito_thread("t.json", testo).returncode, 2)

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

    def test_ordine_ha_un_tetto_e_tiene_il_primo_pronto(self):
        # R-117, quarto lotto: dodici nodi in sequenza, il primo pronto è l'ultimo
        nodi = [punto(f"R-{n:03d}", dip="R-099").replace("Resp: Jfs", f"Padre: A · Ordine: {n} · Resp: Jfs")
                for n in range(10, 22)]
        pronto = punto("R-030").replace("Resp: Jfs", "Padre: A · Ordine: 30 · Resp: Jfs")
        testo = dag() + "\n" + "\n".join(nodi) + "\n" + pronto + "\n" + punto("R-099", casella="!").replace("Resp: Jfs", "Padre: A · Resp: Jfs")
        r = esegui(testo, "--ordine", "--limite", "3")
        seq = r.stdout.split("Sequenza concordata")[1].split("Attendono Jfs")[0]
        self.assertIn("R-030", seq)
        self.assertIn("… e altri 9 (`--limite 0` per tutti)", seq)
        self.assertNotIn("R-013", seq)
        tutte = esegui(testo, "--ordine", "--limite", "0").stdout
        self.assertIn("R-021", tutte)
        self.assertNotIn("e altri", tutte)

    def test_rientro_ha_un_tetto(self):
        sospesi = "\n".join(punto(f"R-{n:03d}", casella="!", resp="Jfs").replace("Resp: Jfs", "Padre: A · Resp: Jfs")
                             for n in range(10, 15))
        r = esegui(dag(extra="\n" + sospesi), "--rientro", "--limite", "2")
        self.assertEqual(r.stdout.count("attende Jfs e non ha una card"), 2)
        self.assertIn("… e altri 3 (`--limite 0` per tutti)", r.stdout)
        r = esegui(dag(extra="\n" + sospesi), "--rientro", "--limite", "0")
        self.assertEqual(r.stdout.count("attende Jfs e non ha una card"), 5)

    def test_il_tetto_non_scambia_un_visto_mancante_per_il_prossimo(self):
        """«pronto, ma ha già una PR su main» non è il prossimo nodo: resta visibile quello pronto davvero."""
        m = carica_modulo()
        punti = [{"id": f"R-{n:03d}", "stato": " ", "titolo": "t", "campi": {"Ordine": str(n), "Padre": "A", "Resp": "x"}}
                 for n in range(1, 8)]
        lavoro = {f"R-{n:03d}": ("abc", "no") for n in range(1, 6)}
        out = m.ordine(punti, lavoro, 2)
        pronti, seq = "\n".join(out).split("Sequenza concordata")
        for parte in (pronti, seq):
            self.assertIn("R-006", parte)
            self.assertNotIn("R-004", parte)
            self.assertIn("… e altri 4 (", parte)

    def test_il_tetto_di_rientro_vale_per_tipo(self):
        m = carica_modulo()
        punti = [{"id": f"R-{n:03d}", "stato": " ", "titolo": "t", "campi": {"Padre": "A", "Resp": "x"}} for n in range(1, 8)]
        r = m.rientri(punti, m.dt.date(2026, 12, 2), {}, ["Un thread inventato"], {p["id"]: ("abc", "no") for p in punti})
        out = m.taglia_rientri(r, 2)
        self.assertEqual(sum("PR entrata" in x for x in out), 2)
        self.assertTrue(any("Un thread inventato" in x for x in out), out)
        self.assertIn("… e altri 5 (`--limite 0` per tutti)", out)
        self.assertEqual(m.taglia_rientri(r, 0), r)

    def test_ogni_deviazione_ha_un_tipo(self):
        """Un messaggio nuovo di rientri() senza il suo tipo finirebbe in coda agli altri."""
        import inspect
        m = carica_modulo()
        corpo = inspect.getsource(m.rientri)
        self.assertEqual(corpo.count("out.append("), len(m.TIPI_RIENTRO))
        for t in m.TIPI_RIENTRO:
            self.assertIn(t, corpo)

    def test_limite_negativo_esce_2(self):
        r = esegui(dag(), "--ordine", "--limite", "-1")
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stderr)

    def test_rientro_card_mancante(self):
        r = esegui(dag(extra="\n" + punto("R-004", casella="!", resp="Jfs").replace("Resp: Jfs", "Padre: A · Resp: Jfs")), "--rientro")
        self.assertIn("R-004 attende Jfs e non ha una card", r.stdout)
        r = esegui(dag(extra="\n" + punto("R-004", casella="!", resp="Jfs").replace("Resp: Jfs", "Padre: A · Resp: Jfs").replace("Fonte: prova", "Card: cmsg_x · Fonte: prova")), "--rientro")
        self.assertNotIn("non ha una card", r.stdout)


MARCHE_RELEASE = "# R\nPrima <!-- release:inizio -->vecchio<!-- release:fine --> dopo\n"


def esegui_file(testo, *args, readme=None, radice_md=MARCHE_RELEASE, changelog=None):
    """`readme` è il cruscotto in docs/; `radice_md` il README.md alla radice (scritto solo con `readme`)."""
    with tempfile.TemporaryDirectory() as d:
        radice = Path(d)
        (radice / "plans").mkdir()
        (radice / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md").write_text(testo, encoding="utf-8")
        if readme is not None:
            (radice / "docs" / "reference").mkdir(parents=True)
            (radice / "docs" / "reference" / "LAVORO-RIMASTO.md").write_text(readme, encoding="utf-8")
            if radice_md is not None:
                (radice / "README.md").write_text(radice_md, encoding="utf-8")
        if changelog is not None:
            (radice / "CHANGELOG.md").write_text(changelog, encoding="utf-8")
        r = subprocess.run([sys.executable, str(SCRIPT), "--radice", d, "--oggi", "2026-12-02", *args],
                           capture_output=True, text=True, timeout=60)
        piano = (radice / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md").read_text(encoding="utf-8")
        rd = (radice / "docs" / "reference" / "LAVORO-RIMASTO.md").read_text(encoding="utf-8") if readme is not None else None
        r.readme_radice = ((radice / "README.md").read_text(encoding="utf-8")
                           if (radice / "README.md").is_file() else None)
        return r, piano, rd


def nodo_versione(i, versione, casella=" "):
    visto = " · Visto: #1 · abcdef1 · a" if casella == "x" else ""
    return punto(i, casella).replace("Resp: Jfs", f"Padre: A · Milestone: {versione}{visto} · Resp: Jfs")


class BarraDiRilascio(unittest.TestCase):
    """La barra della prossima versione: calcolata dai nodi, generata nel README e nel cruscotto."""

    MARC = "<!-- piano:inizio -->\nvecchio\n<!-- piano:fine -->\n"
    CL = "# C\n## [Non rilasciato]\n## [1.1.0] - 2026-12-05\n"

    def piano(self, *nodi):
        return "**Schema**: 1\n\n## Ondata A · prova\n\n" + "\n".join(nodi)

    def genera(self, piano, changelog=None, **kw):
        r, _, rd = esegui_file(piano, "--aggiorna-readme", readme=self.MARC, changelog=changelog or self.CL, **kw)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r.readme_radice, rd

    def tre(self):
        return self.piano(nodo_versione("R-001", "v1.1.0"), nodo_versione("R-002", "v1.2.0", "x"),
                          nodo_versione("R-003", "v1.2.0", "x"), nodo_versione("R-004", "v1.2.0"),
                          nodo_versione("R-005", "v1.10.0"), nodo_versione("R-006", "continuo"))

    def test_prima_versione_non_rilasciata_con_nodi(self):
        md, rd = self.genera(self.tre())
        for testo in (md, rd):
            self.assertIn("v1.2.0", testo)
            self.assertIn("2 nodi fatti su 3", testo)
            self.assertIn("66%", testo)  # per difetto, mai arrotondato in su
            self.assertIn("█" * 13 + "░" * 7, testo)
            self.assertIn("R-004", testo)
            self.assertIn("non vuol dire release pronta", testo)
            self.assertIn("python3 scripts/milestone_pronte.py", testo)
        self.assertTrue(md.startswith("# R\nPrima <!-- release:inizio -->"))
        self.assertTrue(md.endswith("<!-- release:fine --> dopo\n"))
        riga = md[md.index("<!-- release:inizio -->"):md.index("<!-- release:fine -->")]
        self.assertNotIn("\n", riga)

    def test_ordine_numerico_delle_versioni(self):
        md, _ = self.genera(self.tre(), changelog=self.CL + "## [1.2.0] - 2027-01-01\n")
        self.assertIn("v1.10.0", md)
        self.assertIn("0 nodi fatti su 1", md)

    def test_barra_piena_solo_con_tutti_i_nodi(self):
        nodi = [nodo_versione(f"R-{i:03d}", "v1.2.0", "x") for i in range(1, 40)]
        md, _ = self.genera(self.piano(*nodi, nodo_versione("R-040", "v1.2.0")))
        self.assertIn("█" * 19 + "░", md)
        self.assertIn("97%", md)
        md, _ = self.genera(self.piano(*nodi))
        self.assertIn("█" * 20, md)
        self.assertIn("aperti: nessuno", md)

    def test_nel_readme_l_elenco_lungo_si_taglia_e_nel_cruscotto_no(self):
        md, rd = self.genera(self.piano(*[nodo_versione(f"R-{i:03d}", "v1.2.0") for i in range(1, 16)]))
        self.assertIn("e altri 5", md)
        self.assertNotIn("R-011", md)
        self.assertIn("R-015", rd)

    def test_nessuna_versione_da_misurare(self):
        md, _ = self.genera(self.piano(nodo_versione("R-001", "continuo")))
        self.assertIn("nessuna versione", md)

    def test_check_readme_vede_la_barra_vecchia(self):
        md, rd = self.genera(self.tre())
        ok = esegui_file(self.tre(), "--check-readme", readme=rd, radice_md=md, changelog=self.CL)[0]
        self.assertEqual(ok.returncode, 0, ok.stdout)
        storto = esegui_file(self.tre(), "--check-readme", readme=rd, radice_md=MARCHE_RELEASE, changelog=self.CL)[0]
        self.assertEqual(storto.returncode, 1, storto.stdout)
        self.assertIn("README.md", storto.stdout)

    def test_senza_marcatori_nel_readme_non_scrive_niente(self):
        r, _, rd = esegui_file(self.tre(), "--aggiorna-readme", readme=self.MARC, radice_md="# senza\n")
        self.assertEqual(r.returncode, 2)
        self.assertIn("README.md", r.stderr)
        self.assertEqual(rd, self.MARC)

    def test_il_readme_vero_ha_i_marcatori(self):
        testo = (REPO / "README.md").read_text(encoding="utf-8")
        self.assertEqual(testo.count("<!-- release:inizio -->"), 1)
        self.assertEqual(testo.count("<!-- release:fine -->"), 1)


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

    def _stable(self, ok="", scheda="", visto="2026-11-01"):
        """R-004 sale a stable da R-003 (testing, chiuso il `visto`)."""
        sotto = punto("R-003", casella="x").replace("Resp: Jfs", "Padre: A · Canale: testing · Resp: Jfs").replace(
            "Fonte: prova", f"Visto: #1 · abcdef01 · {visto} · a · Fonte: prova")
        extra = (f" · Ok: {ok}" if ok else "") + (f" · Scheda-ok: {scheda}" if scheda else "")
        su = punto("R-004", dip="R-003").replace("Resp: Jfs", f"Padre: A · Canale: stable{extra} · Resp: Jfs")
        return dag() + "\n" + sotto + "\n" + su

    def _promozioni(self, piano, *args):
        return esegui(piano, "--promozioni", "--oggi", "2026-12-02", "--corse", "10", *args).stdout

    def test_solo_il_visto_mancante_dice_aspetta_jfs(self):
        out = self._promozioni(self._stable())
        self.assertIn("R-004 testing → stable: ASPETTA JFS · manca il visto di Jfs (Ok: Jfs)\n", out)
        self.assertNotRegex(out, r"(?m): PRONTO$")

    def test_con_altri_motivi_resta_fermo(self):
        out = self._promozioni(self._stable(visto="2026-11-25"))
        self.assertIn("R-004 testing → stable: fermo · età 7 giorni su 14", out)
        self.assertNotIn("ASPETTA JFS", out)

    def test_scheda_gia_inviata_non_si_richiede(self):
        piano = self._stable(scheda="2026-11-30")
        out = self._promozioni(piano)
        self.assertIn("R-004 testing → stable: fermo · scheda già inviata il 2026-11-30, manca la risposta", out)
        self.assertEqual(esegui(piano, "--check").returncode, 0, esegui(piano, "--check").stdout)
        self.assertIn("R-004 testing → stable: PRONTO", self._promozioni(self._stable(ok="Jfs", scheda="2026-11-30")))

    def test_scheda_ok_vuole_una_data(self):
        r = esegui(self._stable(scheda="ieri"), "--check")
        self.assertEqual(r.returncode, 1)
        self.assertIn("Scheda-ok «ieri» non è una data", r.stdout)

    def test_ok_deve_iniziare_con_jfs(self):
        self.assertIn("Jfs ha detto no", self._promozioni(self._stable(ok="no Jfs")))
        self.assertIn(": PRONTO", self._promozioni(self._stable(ok="Jfs (card del 1/12)")))

    def test_scheda_di_promozione(self):
        r = esegui(self._stable(), "--schede-promozione", "--oggi", "2026-12-02", "--corse", "12")
        self.assertEqual(r.returncode, 0, r.stderr)
        for pezzo in ("Promuovo R-004 «Titolo R-004» a stable?", "31 giorni in testing", "12 corse verdi di piano.yml su main",
                      "bloccante", "canale stable", "«Sì, a stable»", "«No, resta in testing (dimmi il motivo)»",
                      "Consigliata", "falsi allarmi", "+5%", "non li misura", "prima di inviar",
                      "Scheda-ok: 2026-12-02"):
            self.assertIn(pezzo, r.stdout)

    def test_il_no_di_jfs_si_legge(self):
        out = self._promozioni(self._stable(ok="no, rumore", scheda="2026-11-30"))
        self.assertIn("Jfs ha detto no, resta in testing: no, rumore", out)

    def test_ok_jfs_seguito_da_un_no_non_promuove(self):
        self.assertNotIn(": PRONTO", self._promozioni(self._stable(ok="Jfs ha detto no")))

    def test_il_no_vale_anche_senza_scheda_ok(self):
        self.assertIn("Jfs ha detto no", self._promozioni(self._stable(ok="no, rumore")))
        self.assertIn("scheda già inviata", self._promozioni(self._stable(ok="nota: vedi log", scheda="2026-11-30")))

    def test_schede_senza_corse_si_ferma(self):
        r = esegui(self._stable(), "--schede-promozione", "--oggi", "2026-12-02")
        self.assertEqual(r.returncode, 2)
        self.assertIn("--corse", r.stderr)

    def test_nessuna_scheda_lo_dice(self):
        r = esegui(self._stable(scheda="2026-11-30"), "--schede-promozione", "--oggi", "2026-12-02", "--corse", "10")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), "Nessuna scheda di promozione da inviare.")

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
        r, _, _ = esegui_file(dag(), "--check-readme", readme=rd, radice_md=r.readme_radice)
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

    def test_il_corpo_della_pr_del_visto_ha_chiude_e_lo_stato(self):
        """La PR aperta dall'azione supera il controllo del corpo: «Chiude: sì» e il blocco Stato con le quattro righe."""
        flusso = self.WORKFLOW.read_text(encoding="utf-8")
        blocco = flusso.split("Sceglie il Visto da scrivere", 1)[1]
        for voce in ("Nodo: $nodo", "Chiude: sì", "$statoblocco", "## Cosa fa", "## Rischi e limiti"):
            self.assertIn(voce, blocco, f"il corpo della PR del Visto non ha «{voce}»")

    def test_il_visto_calcola_lo_stato_con_le_dipendenze_e_non_lo_inventa(self):
        """#854: senza pytest il job calcolava 0% (0/1 criteri, falliti). Il blocco Stato lo stampa `dichiara`
        dopo aver installato le dipendenze dei criteri, e se non si calcola non c'è un ripiego al 100%."""
        flusso = self.WORKFLOW.read_text(encoding="utf-8")
        blocco = flusso.split("Sceglie il Visto da scrivere", 1)[1].split("\n  readme:", 1)[0]
        self.assertIn("uv pip install --system -r requirements-dev.txt", blocco)
        self.assertLess(blocco.index("requirements-dev.txt"), blocco.index("stato_compito.py dichiara"),
                        "le dipendenze vanno installate prima di eseguire i criteri")
        self.assertIn("stato_compito.py dichiara", blocco)
        self.assertNotIn("criteri chiusi dal Visto", blocco, "una percentuale inventata non passa il controllo del corpo")
        self.assertIn("Stato: da calcolare", blocco)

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


def piano_colloca():
    def n(i, ondata, titolo, chiusura):
        return (f"- [ ] **{i}** {titolo}\n  - Padre: {ondata} · Resp: Jfs · Dip: — · Dal: 2026-12-02 · Fonte: prova\n"
                f"  - Chiusura: {chiusura}.\n  - Misura: `true`\n")
    return ("**Schema**: 1\n\n## 1. Ondata A · Mappe\n\n"
            + n("R-001", "A", "Render SVG delle mappe tattiche", "il renderer disegna la mappa dal contratto JSON")
            + n("R-002", "A", "Export UVTT di una mappa", "la mappa esce per Foundry con muri e luci")
            + n("R-003", "A", "Watabou importa la mappa della città", "la mappa della città entra nel contratto JSON")
            + "\n## 2. Ondata B · Stampa\n\n"
            + n("R-004", "B", "Impaginare il booklet in typst", "il booklet esce in PDF con il tema")
            + n("R-005", "B", "Font e copertina del booklet", "il PDF del booklet ha la copertina e i font fissati")
            + n("R-006", "B", "Segnalibri del PDF", "il PDF ha i segnalibri dei capitoli")
            + "\n## 3. Ondata C · Regole\n\n"
            + n("R-007", "C", "Statblock dei mostri", "ogni mostro ha la scheda con i dadi vita e la classe armatura")
            + n("R-008", "C", "Talenti e incantesimi", "i talenti citano la fonte SRD e il livello dell'incantesimo")
            + "\n## 4. Ondata D · Piano\n\n"
            + n("R-009", "D", "Piano di ripresa", "il registro dei nodi ha il padre e le dipendenze")
            + n("R-010", "D", "Changelog dei lotti", "ogni lotto chiuso lascia una riga nel registro"))


def esegui_colloca(testo, *args):
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "plans").mkdir()
        (Path(d) / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md").write_text(testo, encoding="utf-8")
        modo = [] if "--colloca-modo" in args else ["--colloca-modo", "base"]  # i test del modo base non dipendono dall'ambiente
        return subprocess.run([sys.executable, str(SCRIPT), "--radice", d, "--oggi", "2026-12-10", *modo, *args],
                              capture_output=True, text=True, timeout=300)


class Colloca(unittest.TestCase):
    """R-139: `--colloca` (BM25, soglia misurata) e `--colloca-misura`, modo base (stdlib)."""

    def test_colloca_sopra_la_soglia_aggiunge(self):
        r = esegui_colloca(piano_colloca(), "--colloca", "esportare la mappa in render SVG dal contratto JSON", "--json")
        self.assertEqual(r.returncode, 0, r.stdout)
        e = json.loads(r.stdout)
        self.assertEqual((e["azione"], e["padre"]["ondata"]), ("aggiungi", "A"))
        self.assertGreaterEqual(e["fiducia"], e["soglia"])
        self.assertIn("A", e["ondate_possibili"])
        self.assertGreater(e["probabilita"], 0.5)
        self.assertEqual(e["prossimo_id"], "R-011")
        self.assertEqual(len(e["vicini"]), 3)

    def test_colloca_altra_ondata(self):
        r = esegui_colloca(piano_colloca(), "--colloca", "il PDF del booklet con i segnalibri", "--json")
        self.assertEqual(json.loads(r.stdout)["padre"]["ondata"], "B")

    def test_colloca_sotto_la_soglia_chiede_la_card(self):
        # due ondate quasi alla pari: la fiducia scende sotto la soglia e l'uscita è 3
        r = esegui_colloca(piano_colloca(), "--colloca", "PDF città", "--json")
        self.assertEqual(r.returncode, 3, r.stdout)
        e = json.loads(r.stdout)
        self.assertEqual(e["azione"], "card")
        self.assertLess(e["fiducia"], e["soglia"])
        self.assertTrue({"A", "B"} <= {x["ondata"] for x in e["posizioni"]})

    def test_colloca_senza_parole_note(self):
        r = esegui_colloca(piano_colloca(), "--colloca", "zzzz qqqq")
        self.assertEqual(r.returncode, 3)
        self.assertIn("nessuna parola", r.stdout)

    def test_colloca_non_scrive_nel_piano(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md"
            f.parent.mkdir()
            f.write_text(piano_colloca(), encoding="utf-8")
            subprocess.run([sys.executable, str(SCRIPT), "--radice", d, "--colloca", "render SVG della mappa", "--colloca-modo", "base"],
                           capture_output=True, text=True, timeout=60)
            self.assertEqual(f.read_text(encoding="utf-8"), piano_colloca())

    def test_colloca_misura_sul_piano_vero(self):
        """Il corpus è il piano del repo (196 nodi all'11/12; la richiesta è il titolo del nodo, provata senza il nodo).
        Sopra la soglia l'ondata giusta è almeno il 75%, la copertura almeno il 30%, e l'ondata scelta batte la base.
        Si controllano le proprietà delle costanti in uso (calibrazione, copertura conforme, precisione), non l'uguaglianza
        con costanti stimate: aggiungere nodi al piano non rompe il test, la deriva è un avviso della misura."""
        r = subprocess.run([sys.executable, str(SCRIPT), "--colloca-misura", "--colloca-modo", "base", "--json"],
                           capture_output=True, text=True, timeout=120, cwd=REPO)
        self.assertEqual(r.returncode, 0, r.stderr)
        m = json.loads(r.stdout)
        self.assertGreaterEqual(m["nodi"], 100)
        self.assertGreaterEqual(m["precisione_automatici"], 0.75, m)
        self.assertGreaterEqual(m["copertura"], 0.30, m)
        self.assertGreater(m["esattezza"], m["base"], m)
        sys.path.insert(0, str(REPO / "scripts"))
        import piano_ripresa as pr
        inc = m["incertezza"]
        # Le PROPRIETÀ delle costanti in uso, non l'uguaglianza con costanti stimate: la costante giusta cambia col corpus
        # (R-139, misura dell'11/12: togliendo 5-60 nodi a, b e q si muovono di 2 punti e più, ECE in uso 0,03-0,09, copertura
        # conforme 0,79-0,84). La deriva delle costanti è un avviso della misura (`deriva`), non un errore.
        u = inc["costanti_in_uso"]
        self.assertLess(u["platt"]["ece_in_uso"], u["platt"]["ece_grezzo"], u)  # le costanti calibrano meglio del grezzo
        self.assertLessEqual(u["platt"]["ece_in_uso"], 0.12, u)  # tetto: peggiore visto 0,093 con 136 nodi, oggi 0,06
        self.assertLess(u["platt"]["brier_in_uso"], u["platt"]["brier_grezzo"], u)
        self.assertGreaterEqual(u["conformale"]["copertura"], 0.75, u)  # nominale 0,80; visto 0,79-0,84
        self.assertGreaterEqual(u["soglia"]["precisione"], 0.75, u)  # = precisione_automatici: visto 0,76-0,89
        self.assertGreaterEqual(u["soglia"]["copertura"], 0.30, u)  # visto 0,31-0,49
        self.assertLess(inc["platt"]["ece_dopo"], inc["platt"]["ece_prima"], inc)  # anche la ristima fuori campione migliora
        self.assertGreaterEqual(inc["conformale"]["copertura"], 0.75, inc)  # copertura attesa 0,80
        self.assertGreaterEqual(m["cv"]["precisione"], 0.72, m)  # bersaglio 0,80, fuori campione scende di qualche punto (visto 0,76-0,80)
        d = inc["deriva"]
        self.assertIn("ricalibrare", d)
        self.assertEqual(d["ricalibrare"], d["avviso"] is not None)
        if d["avviso"]:
            warnings.warn("R-139: " + d["avviso"], stacklevel=1)  # un avviso, non un errore
        s = m["scrittura"]  # la soglia di scrittura dell'hook (0,60): fuori campione almeno l'80% giusto (misura del 10/12: 85%)
        self.assertEqual(s["soglia"], pr.SOGLIA_COLLOCA_SCRIVI["base"])
        self.assertGreaterEqual(s["cv"]["precisione"], 0.80, s)  # visto 0,82-0,89
        self.assertGreaterEqual(s["hook"]["precisione"], 0.80, s)  # visto 0,82-0,95
        self.assertGreaterEqual(s["hook"]["copertura"], 0.05, s)  # visto 0,08-0,12; se scende sotto, l'hook non scrive quasi mai
        r2 = subprocess.run([sys.executable, str(SCRIPT), "--colloca-misura", "--colloca-modo", "base", "--json"],
                            capture_output=True, text=True, timeout=120, cwd=REPO)
        self.assertEqual(r.stdout, r2.stdout, "la misura deve essere deterministica")

    def test_colloca_complement_nb_uguale_a_scikit_learn(self):
        """Il Naive Bayes in stdlib dà le stesse probabilità di `ComplementNB(alpha=1)` su TF-IDF sublineare."""
        try:
            import numpy  # noqa: F401
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.naive_bayes import ComplementNB
        except ImportError:
            self.skipTest("scikit-learn è solo in requirements-dev")
        sys.path.insert(0, str(REPO / "scripts"))
        import piano_ripresa as pr
        testo = (REPO / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md").read_text(encoding="utf-8")
        punti = pr.leggi(testo)
        ondate = pr.ondate_del_testo(testo)
        per_id = {x["id"]: x for x in punti}
        docs = [pr._parole_colloca(x["titolo"] + " " + x["campi"].get("Chiusura", "")) for x in punti]
        et = [pr.radice_ondata(x, per_id, ondate) for x in punti]
        q = pr._parole_colloca(punti[20]["titolo"])
        mio = pr._complement_nb(docs, et, q)
        v = TfidfVectorizer(analyzer=lambda d: d, sublinear_tf=True)
        clf = ComplementNB(alpha=1).fit(v.fit_transform(docs), et)
        att = dict(zip(clf.classes_, clf.predict_proba(v.transform([q]))[0]))
        for k, x in att.items():
            self.assertAlmostEqual(mio[k], x, places=9)


def _righe_sintetiche(a, b, n=400, seme=0):
    """Fiducia uniforme e esito estratto con probabilità Platt(a, b): la calibrazione vera è nota."""
    import math
    import random
    rnd = random.Random(seme)
    righe = []
    for _ in range(n):
        x = rnd.random()
        p = 1 / (1 + math.exp(-(a * x + b)))
        righe.append((x, rnd.random() < p))
    return righe


class CollocaCostantiInUso(unittest.TestCase):
    """R-139: la misura valuta le costanti del codice (proprietà) e dichiara la deriva come avviso, mai come errore."""

    def setUp(self):
        sys.path.insert(0, str(REPO / "scripts"))
        import piano_ripresa
        self.pr = piano_ripresa

    def test_costanti_in_uso_calibrano_meglio_del_grezzo(self):
        righe = _righe_sintetiche(8.6, -3.2)
        vere = [0.9 if g else 0.1 for _, g in righe]
        c = self.pr.costanti_in_uso(righe, vere, {"soglia": 0.44, "platt_a": 8.6, "platt_b": -3.2, "q": 0.94})
        self.assertLess(c["platt"]["ece_in_uso"], c["platt"]["ece_grezzo"], c)
        self.assertLess(c["platt"]["brier_in_uso"], c["platt"]["brier_grezzo"], c)
        self.assertEqual(c["conformale"]["q"], 0.94)
        self.assertEqual(c["conformale"]["copertura"], 1.0)  # con q 0,94 si copre ogni punteggio >= 0,06

    def test_costanti_sbagliate_non_migliorano(self):
        righe = _righe_sintetiche(8.6, -3.2)
        vere = [0.5] * len(righe)
        c = self.pr.costanti_in_uso(righe, vere, {"soglia": 0.44, "platt_a": -8.0, "platt_b": 4.0, "q": 0.5})
        self.assertGreaterEqual(c["platt"]["ece_in_uso"], c["platt"]["ece_grezzo"], c)
        self.assertEqual(c["conformale"]["copertura"], 1.0)

    def test_deriva_dentro_la_tolleranza_non_avvisa(self):
        cost = {"soglia": 0.44, "platt_a": 8.6, "platt_b": -3.2, "q": 0.94}
        inc = {"platt": {"a": 9.0, "b": -3.4}, "conformale": {"q": 0.95},
               "costanti_in_uso": {"platt": {"ece_in_uso": 0.06, "ece_grezzo": 0.18}, "conformale": {"copertura": 0.85}}}
        d = self.pr.deriva_costanti(inc, 0.41, cost)
        self.assertFalse(d["ricalibrare"], d)
        self.assertEqual(d["supera"], [])
        self.assertAlmostEqual(d["platt_a"]["differenza"], 0.4)

    def test_deriva_oltre_la_tolleranza_e_un_avviso_con_le_righe_da_cambiare(self):
        cost = {"soglia": 0.44, "platt_a": 8.6, "platt_b": -3.2, "q": 0.94}
        inc = {"platt": {"a": 12.0, "b": -5.0}, "conformale": {"q": 0.70},
               "costanti_in_uso": {"platt": {"ece_in_uso": 0.06, "ece_grezzo": 0.18}, "conformale": {"copertura": 0.85}}}
        d = self.pr.deriva_costanti(inc, 0.60, cost)
        self.assertTrue(d["ricalibrare"], d)
        self.assertEqual(set(d["supera"]), {"platt_a", "platt_b", "q", "soglia"})
        self.assertIn("ricalibrare", d["avviso"])
        self.assertIn("PLATT_A, PLATT_B = 12.0, -5.0", d["avviso"])
        self.assertIn("CONFORMALE_Q = 0.7", d["avviso"])

    def test_costanti_peggiori_del_grezzo_sono_un_avviso(self):
        cost = {"soglia": 0.44, "platt_a": 8.6, "platt_b": -3.2, "q": 0.94}
        inc = {"platt": {"a": 8.6, "b": -3.2}, "conformale": {"q": 0.94},
               "costanti_in_uso": {"platt": {"ece_in_uso": 0.2, "ece_grezzo": 0.1}, "conformale": {"copertura": 0.6}}}
        d = self.pr.deriva_costanti(inc, 0.44, cost)
        self.assertTrue(d["ricalibrare"])
        self.assertEqual(d["supera"], [])
        self.assertIn("ricalibrare", d["avviso"])

    def test_la_ristima_su_sottocampioni_ha_un_rumore_dichiarato(self):
        """Quanto «rumore» è normale: la ristima di Platt e del quantile conforme su sottocampioni (80%, 12 semi) di un
        corpus sintetico non si scosta da quella dell'intero corpus più della tolleranza dichiarata."""
        import random
        righe = _righe_sintetiche(8.6, -3.2, n=300)
        a_p, b_p = self.pr._adatta_platt(righe)
        q_p = self.pr._quantile_conforme([0.1 if g else 0.9 for _, g in righe], 0.2)
        tol = self.pr.DERIVA_TOLLERANZA
        for seme in range(12):
            sub = random.Random(seme).sample(righe, 240)
            a, b = self.pr._adatta_platt(sub)
            q = self.pr._quantile_conforme([0.1 if g else 0.9 for _, g in sub], 0.2)
            self.assertLess(abs(a - a_p), tol["platt_a"], (seme, a, a_p))
            self.assertLess(abs(b - b_p), tol["platt_b"], (seme, b, b_p))
            self.assertLess(abs(q - q_p), tol["q"] + 1e-9, (seme, q, q_p))


    def test_la_ristima_sul_piano_vero_ha_un_rumore_dichiarato(self):
        """Quanto «rumore» è normale: ristimando a, b, q e la soglia su sottocampioni all'80% del leave-one-out del piano vero,
        lo scarto dalla ristima sul piano intero (non dalle costanti in uso, che dipendono dal corpus) sta dentro
        `DERIVA_TOLLERANZA`. Misura dell'11/12 su 40 sottocampioni: a [-1,5; +1,2], b [-0,65; +0,59], q [-0,01; 0], soglia
        [-0,04; 0]. Se esce, la tolleranza è stretta rispetto al rumore della ristima."""
        import random
        pr = self.pr
        testo = (REPO / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md").read_text(encoding="utf-8")
        pv = pr._prove_colloca(pr.leggi(testo), pr.ondate_del_testo(testo), None, "base", "titolo")
        righe, vere = pv["righe"], pv["veri"]
        tol = pr.DERIVA_TOLLERANZA
        a0, b0 = pr._adatta_platt(righe)
        q0 = pr._quantile_conforme([1 - x for x in vere], pr.CONFORMALE_ALPHA)
        s0 = pr.soglia_cv(righe, semi=3)["soglia_mediana"]
        for seme in range(8):
            ix = random.Random(seme).sample(range(len(righe)), int(len(righe) * 0.8))
            sub, v = [righe[i] for i in ix], [vere[i] for i in ix]
            a, b = pr._adatta_platt(sub)
            q = pr._quantile_conforme([1 - x for x in v], pr.CONFORMALE_ALPHA)
            soglia = pr.soglia_cv(sub, semi=3)["soglia_mediana"]
            self.assertLess(abs(a - a0), tol["platt_a"], (seme, a, a0))
            self.assertLess(abs(b - b0), tol["platt_b"], (seme, b, b0))
            self.assertLess(abs(q - q0), tol["q"], (seme, q, q0))
            self.assertLess(abs(soglia - s0), tol["soglia"], (seme, soglia, s0))


def _ha(*moduli):
    import importlib.util
    return all(importlib.util.find_spec(m) is not None for m in moduli)


def _carica():
    sys.path.insert(0, str(REPO / "scripts"))
    import colloca_ml
    import piano_ripresa
    return piano_ripresa, colloca_ml


class CollocaModi(unittest.TestCase):
    """R-139, modo completo (S10): la scelta del modo, il ripiego e lo stdlib che resta stdlib."""

    def test_il_modo_base_non_importa_le_librerie_pesanti(self):
        codice = ("import sys; sys.path.insert(0, %r); import piano_ripresa, colloca_ml; "
                  "bad = [m for m in ('torch','sklearn','bm25s','mapie','sentence_transformers','numpy') if m in sys.modules]; "
                  "sys.exit(1 if bad else 0)" % str(REPO / "scripts"))
        r = subprocess.run([sys.executable, "-c", codice], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, "gli import devono essere pigri: " + r.stderr)

    def test_ripiego_con_librerie_finte_assenti(self):
        """Con bm25s e mapie «non installate» l'auto ripiega sul base e lo dichiara; il completo forzato esce 2."""
        from unittest import mock
        pr, ml = _carica()
        with mock.patch.dict(sys.modules, {"bm25s": None, "mapie": None}):
            self.assertIn("bm25s", ml.mancanti())
            modo, motivo = pr.scegli_modo_colloca("auto")
            self.assertEqual(modo, "base")
            self.assertIn("mancano", motivo)
            self.assertIn("mapie", motivo)
            self.assertEqual(pr.scegli_modo_colloca("completo")[0], "")
            self.assertEqual(pr.scegli_modo_colloca("base"), ("base", ""))

    def test_ripiego_dichiarato_in_testo_e_json(self):
        from unittest import mock
        import contextlib
        import io
        pr, ml = _carica()
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "plans").mkdir()
            (Path(d) / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md").write_text(piano_colloca(), encoding="utf-8")
            with mock.patch.dict(sys.modules, {"bm25s": None}):
                for extra, cerca in (([], "modo base, ripiego: mancano: bm25s"), (["--json"], '"ripiego": "mancano: bm25s')):
                    out, err = io.StringIO(), io.StringIO()
                    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                        rc = pr.main(["--radice", d, "--oggi", "2026-12-10", "--colloca", "render SVG della mappa", *extra])
                    self.assertEqual(rc, 0, out.getvalue())
                    self.assertIn(cerca, out.getvalue())
                    if extra:
                        j = json.loads(out.getvalue())
                        self.assertEqual((j["modo"], j["modo_richiesto"]), ("base", "auto"))
                out, err = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    rc = pr.main(["--radice", d, "--colloca", "render SVG", "--colloca-modo", "completo"])
                self.assertEqual(rc, 2)
                self.assertIn("non disponibile", err.getvalue())

    def test_il_json_dichiara_sempre_il_modo(self):
        r = esegui_colloca(piano_colloca(), "--colloca", "il PDF del booklet con i segnalibri", "--json")
        e = json.loads(r.stdout)
        self.assertEqual((e["modo"], e["modo_richiesto"]), ("base", "base"))
        self.assertIn("modo base", esegui_colloca(piano_colloca(), "--colloca", "render SVG").stdout)

    def test_modello_senza_cache_non_e_disponibile(self):
        pr, ml = _carica()
        with tempfile.TemporaryDirectory() as d:
            self.assertIsNone(ml.percorso_modello("e5", Path(d)))
            self.assertTrue(any("modello" in x for x in ml.mancanti(Path(d))))


@unittest.skipUnless(_ha("bm25s", "numpy"), "bm25s non installato (requirements-completo.txt)")
class CollocaBm25s(unittest.TestCase):
    def test_bm25s_uguale_al_bm25_stdlib_per_k1_piu_uno(self):
        """bm25s (lucene, float64) dà i punteggi del `_bm25` del modo base divisi per (k1+1)."""
        import bm25s
        pr, ml = _carica()
        testo = piano_colloca()
        punti = pr.leggi(testo)
        docs = [pr._parole_colloca(p["titolo"] + " " + p["campi"].get("Chiusura", "")) for p in punti]
        for richiesta in ("render SVG della mappa", "il PDF del booklet con i segnalibri", "talenti dei mostri e piano"):
            q = list(dict.fromkeys(pr._parole_colloca(richiesta)))
            mio, _ = pr._bm25(docs, q)
            r = bm25s.BM25(k1=ml.K1, b=ml.B, method="lucene", dtype="float64")
            r.index(docs, show_progress=False)
            for a, b in zip(mio, r.get_scores(q) * (ml.K1 + 1)):
                self.assertAlmostEqual(a, float(b), places=9)


@unittest.skipUnless(_ha("mapie", "sklearn", "numpy"), "mapie non installato (requirements-completo.txt)")
class CollocaMapie(unittest.TestCase):
    def test_mapie_lac_uguale_al_conformale_a_mano(self):
        """`SplitConformalClassifier(lac, prefit)` dà gli stessi insiemi del quantile `_quantile_conforme`."""
        import random
        pr, ml = _carica()
        rnd = random.Random(3)
        for alpha in (0.1, 0.2, 0.3):
            S = []
            for _ in range(80):
                v = [rnd.random() ** 2 for _ in range(5)]
                S.append([x / sum(v) for x in v])
            y = [max(range(5), key=lambda c: S[i][c] * rnd.uniform(0.4, 1.6)) for i in range(80)]
            q = pr._quantile_conforme([1 - S[i][y[i]] for i in range(60)], alpha)
            ins = ml.insiemi_mapie(S[:60], y[:60], S[60:], alpha)
            for riga, s in zip(ins, S[60:]):
                self.assertEqual([bool(c) for c in riga], [x >= 1 - q for x in s])

    def test_mapie_e_il_pareggio_sul_quantile(self):
        """Un punteggio di prova uguale a quello che definisce q sta nell'insieme: lo dice 1 - s <= q (MAPIE e a mano), mentre
        «s >= 1 - q» lo perde per l'arrotondamento (0,3 contro 1 - 0,7). Fu il difetto del confronto nella misura di Chiusura15."""
        pr, ml = _carica()
        cal = [[0.9, 0.1], [0.8, 0.2], [0.7, 0.3], [0.6, 0.4], [0.5, 0.5]]
        y = [0, 0, 0, 0, 1]
        q = pr._quantile_conforme([1 - cal[i][y[i]] for i in range(5)], 0.2)  # 1 - 0,5 = 0,5: il massimo
        prova = [[0.5, 0.5], [0.3, 0.7]]
        ins = ml.insiemi_mapie(cal, y, prova, 0.2)
        for riga, s in zip(ins, prova):
            self.assertEqual([bool(c) for c in riga], [(1 - x) <= q for x in s])
        import math as _m
        self.assertNotEqual(0.3 >= 1 - 0.7, (1 - 0.3) <= 0.7)  # la forma «s >= 1 - q» sbaglia proprio qui
        self.assertTrue(_m.isclose(1 - 0.7, 0.3))


class CollocaCompleto(unittest.TestCase):
    """Il modo completo vero: si salta se mancano librerie o modelli in cache locale."""

    @classmethod
    def setUpClass(cls):
        pr, ml = _carica()
        ok, motivo = ml.disponibile()
        if not ok:
            raise unittest.SkipTest(motivo)

    def test_colloca_completo_dichiara_il_modo_ed_e_deterministico(self):
        r1 = esegui_colloca(piano_colloca(), "--colloca", "il PDF del booklet con i segnalibri", "--colloca-modo", "completo", "--json")
        r2 = esegui_colloca(piano_colloca(), "--colloca", "il PDF del booklet con i segnalibri", "--colloca-modo", "completo", "--json")
        self.assertIn(r1.returncode, (0, 3), r1.stderr)
        e = json.loads(r1.stdout)
        self.assertEqual((e["modo"], e["modo_richiesto"]), ("completo", "completo"))
        self.assertEqual(e["padre"]["ondata"], "B")
        self.assertEqual(r1.stdout, r2.stdout, "due esecuzioni devono dare lo stesso esito")

    def test_auto_sceglie_il_completo(self):
        r = esegui_colloca(piano_colloca(), "--colloca", "render SVG della mappa", "--colloca-modo", "auto", "--json")
        self.assertEqual(json.loads(r.stdout)["modo"], "completo", r.stderr)

    def test_dieci_voti_distribuzioni_sulle_ondate(self):
        pr, ml = _carica()
        punti = pr.leggi(piano_colloca())
        ondate = pr.ondate_del_testo(piano_colloca())
        m = pr._modello_completo(punti, ondate)
        d = m.distribuzioni("render SVG della mappa", escludi=0)
        self.assertEqual(sorted(d["voti"]), sorted(ml.Completo.NOMI))
        self.assertEqual(len(d["voti"]), 10)
        for nome, v in d["voti"].items():
            self.assertLessEqual(float(v.sum()), 1.0 + 1e-6, nome)  # un kNN senza voti positivi resta a zero
        s, _ = m.punteggi("render SVG della mappa", 0)
        self.assertAlmostEqual(sum(s.values()), 1.0, places=6)
        self.assertEqual(max(s, key=s.get), "A")

    @unittest.skipUnless(os.environ.get("RS_COLLOCA_LENTO"), "misura sul piano vero: RS_COLLOCA_LENTO=1 (circa 4 minuti)")
    def test_misura_completo_sul_piano_vero(self):
        """Come il base: si controllano le PROPRIETÀ delle costanti del completo in uso, non l'uguaglianza con costanti
        stimate. Margini dalla misura del 11/12 sul piano vero (196 nodi) e su sei piani ridotti (181, 166 e 136 nodi, ultimi
        per Dal e casuali con seme fisso): ECE in uso 0,021-0,082 (grezzo 0,21-0,24), copertura conforme 0,75-0,82, precisione
        sopra soglia 0,72-0,85 a copertura 0,50-0,64, precisione cv 0,79-0,80. La deriva delle costanti è solo un avviso."""
        r = subprocess.run([sys.executable, str(SCRIPT), "--colloca-misura", "--colloca-modo", "completo", "--json"],
                           capture_output=True, text=True, timeout=900, cwd=REPO)
        self.assertEqual(r.returncode, 0, r.stderr)
        m = json.loads(r.stdout)
        self.assertEqual(m["modo"], "completo")
        self.assertGreater(m["esattezza"], m["base"], m)  # visto 0,58-0,67 contro 0,27-0,37
        inc = m["incertezza"]
        u = inc["costanti_in_uso"]
        self.assertLess(u["platt"]["ece_in_uso"], u["platt"]["ece_grezzo"], u)  # le costanti del completo calibrano meglio del grezzo
        self.assertLessEqual(u["platt"]["ece_in_uso"], 0.12, u)  # tetto: peggiore visto 0,082 con 136 nodi, oggi 0,021
        self.assertLess(u["platt"]["brier_in_uso"], u["platt"]["brier_grezzo"], u)
        self.assertGreaterEqual(u["conformale"]["copertura"], 0.75, u)  # nominale 0,80; visto 0,75-0,82
        self.assertGreaterEqual(u["soglia"]["precisione"], 0.70, u)  # visto 0,72-0,85 (0,83 oggi)
        self.assertGreaterEqual(u["soglia"]["copertura"], 0.30, u)  # visto 0,50-0,64
        self.assertTrue(inc["conformale"]["mapie_uguale_al_calcolo_a_mano"])
        self.assertGreaterEqual(inc["conformale"]["copertura_mapie"], 0.75, inc)  # copertura attesa 0,80
        self.assertGreaterEqual(m["cv"]["precisione"], 0.72, m)  # bersaglio 0,80, visto 0,79-0,80
        d = inc["deriva"]
        self.assertEqual(d["ricalibrare"], d["avviso"] is not None)
        if d["avviso"]:
            warnings.warn("R-139 (completo): " + d["avviso"], stacklevel=1)  # un avviso, non un errore


# ---------------------------------------------------------------- R-409: lotto di Visti e --appesi

def nodo_lotto(i, casella=" ", visto="", criteri=(("x", "prova", "true"),), extra=""):
    righe = [f"- [{casella}] **{i}** Titolo {i}",
             f"  - Padre: A · Resp: thread · Dip: — · Dal: 2026-12-01{extra}" + (f" · Visto: {visto}" if visto else ""),
             "  - Chiusura: fatto.", "  - Misura: `true`"]
    if criteri:
        righe.append("  - Criteri:")
        righe += [f"    - [{m}] {t}" + (f" · `{c}`" if c else "") for m, t, c in criteri]
    return "\n".join(righe) + "\n"


def piano_lotto(*nodi):
    return "**Schema**: 1\n\n## Ondata A\n\nIntroduzione.\n\n" + "\n".join(nodi)


VISTO = "#77 · abcdef12 · 2026-12-02 · chi"
APERTO = (" ", "prova", "true")
ROSSO = (" ", "collaudo", "false")
MOTIVO = " · Resta-aperto: `true` esce 1; manca: il collaudo al tavolo"
RESTA = " · Resta-aperto: `false` esce 1; manca: il collaudo al tavolo"


class LottoVisti(unittest.TestCase):
    """R-409: un lotto di Visti passa solo se ogni nodo cambia soltanto casella, Visto e caselle provate."""

    def prova(self, base, testa, righe=("Visto-lotto: R-001 · 1/1",), nodo="R-410"):
        with tempfile.TemporaryDirectory() as d:
            radice = Path(d)
            (radice / "plans").mkdir()
            (radice / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md").write_text(testa, encoding="utf-8")
            (radice / "base.md").write_text(base, encoding="utf-8")
            (radice / "corpo.txt").write_text(f"Nodo: {nodo}\n\n" + "\n".join(righe) + "\n", encoding="utf-8")
            return subprocess.run([sys.executable, str(SCRIPT), "--radice", d, "--diff-nodo", str(radice / "base.md"),
                                   str(radice / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md"), nodo, "--corpo",
                                   str(radice / "corpo.txt")], capture_output=True, text=True, timeout=60)

    def base(self, **kw):
        kw.setdefault("criteri", (APERTO,))
        return piano_lotto(nodo_lotto("R-001", **kw), nodo_lotto("R-410", criteri=()))

    def dopo(self, **kw):
        kw.setdefault("casella", "x")
        kw.setdefault("visto", VISTO)
        return piano_lotto(nodo_lotto("R-001", **kw), nodo_lotto("R-410", criteri=()))

    def boccia(self, r, frase):
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(frase, r.stdout)

    def test_lotto_visti_ammesso_fino_a_dieci_nodi(self):
        ids = [f"R-{n:03d}" for n in range(1, 11)]
        base = piano_lotto(*[nodo_lotto(i, criteri=(APERTO,)) for i in ids], nodo_lotto("R-410", criteri=()))
        testa = piano_lotto(*[nodo_lotto(i, "x", VISTO) for i in ids], nodo_lotto("R-410", "~", criteri=()))
        r = self.prova(base, testa, [f"Visto-lotto: {i} · 1/1" for i in ids])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("lotto di Visti: 10 nodi", r.stdout)

    def test_lotto_visti_oltre_dieci_nodi(self):
        ids = [f"R-{n:03d}" for n in range(1, 12)]
        base = piano_lotto(*[nodo_lotto(i, criteri=(APERTO,)) for i in ids])
        testa = piano_lotto(*[nodo_lotto(i, "x", VISTO) for i in ids])
        self.boccia(self.prova(base, testa, [f"Visto-lotto: {i} · 1/1" for i in ids]), "al massimo 10")

    def test_lotto_visti_senza_dichiarazione_il_cancello_resta(self):
        self.boccia(self.prova(self.base(), self.dopo(), righe=()), "R-001 cambiato")

    def test_lotto_visti_vuole_il_nodo_del_lotto(self):
        self.boccia(self.prova(self.base(), self.dopo(), nodo="R-002"), "Nodo: R-410")

    def test_lotto_visti_vietato_cambiare_testo_campi_e_righe(self):
        buona = self.dopo()
        varianti = {
            "titolo": buona.replace("Titolo R-001", "Altro titolo"),
            "campo": buona.replace("Resp: thread", "Resp: altri", 1),
            "ordine": buona.replace("Padre: A ·", "Padre: A · Ordine: 3 ·", 1),
            "chiusura": buona.replace("Chiusura: fatto.", "Chiusura: quasi.", 1),
            "testo del criterio": buona.replace("[x] prova", "[x] altra prova", 1),
            "comando del criterio": buona.replace("· `true`\n", "· `true && true`\n", 1),
            "intestazione": buona.replace("Introduzione.", "Introduzione cambiata."),
            "riga aggiunta": buona.replace("  - Misura: `true`\n", "  - Misura: `true`\n  - Nota: x\n", 1),
        }
        for nome, testa in varianti.items():
            with self.subTest(nome):
                self.assertNotEqual(testa, buona)
                self.boccia(self.prova(self.base(), testa), "lotto di Visti")

    def test_lotto_visti_vietato_aggiungere_o_togliere_nodi(self):
        self.boccia(self.prova(self.base(), self.dopo() + "\n" + nodo_lotto("R-003")), "lotto di Visti")
        con = self.base() + "\n" + nodo_lotto("R-003")
        self.boccia(self.prova(con, self.dopo()), "lotto di Visti")

    def test_lotto_visti_vietato_senza_casella_o_senza_visto(self):
        self.boccia(self.prova(self.base(), self.dopo(casella=" ")), "R-001")
        self.boccia(self.prova(self.base(), self.dopo(visto="")), "Visto")
        self.boccia(self.prova(self.base(), self.dopo(visto="a occhio")), "Visto")
        self.boccia(self.prova(self.base(casella="!"), self.dopo()), "R-001")

    def test_lotto_visti_vietata_la_prova_che_fallisce(self):
        c = (("x", "prova", "false"),)
        self.boccia(self.prova(self.base(criteri=((" ", "prova", "false"),)), self.dopo(criteri=c)), "non passa")

    def test_lotto_visti_vietato_il_criterio_senza_comando(self):
        base = self.base(criteri=(APERTO, (" ", "a parole", "")))
        testa = self.dopo(criteri=(("x", "prova", "true"), ("x", "a parole", "")))
        self.boccia(self.prova(base, testa, ["Visto-lotto: R-001 · 2/2"]), "senza comando")
        self.boccia(self.prova(self.base(criteri=()), self.dopo(criteri=()), ["Visto-lotto: R-001 · 0/0"]), "non ha «Criteri:»")

    def test_lotto_visti_vietato_il_criterio_lasciato_vuoto(self):
        testa = self.dopo(criteri=(APERTO,))
        self.boccia(self.prova(self.base(), testa), "non è spuntato")

    def test_lotto_visti_vietato_esito_mancante_o_diverso(self):
        self.boccia(self.prova(self.base(), self.dopo(), ["Visto-lotto: R-002 · 1/1"]), "manca la riga «Visto-lotto: R-001")
        self.boccia(self.prova(self.base(), self.dopo(), ["Visto-lotto: R-001 · 2/2"]), "la CI misura 1/1")
        self.boccia(self.prova(self.base(), self.dopo(), ["Visto-lotto: R-001 · 1/1", "Visto-lotto: R-002 · 1/1"]),
                    "R-002 non cambia")
        self.boccia(self.prova(self.base(), self.dopo(), ["Visto-lotto: R-001 ok"]), "Visto-lotto")


class Appesi(unittest.TestCase):
    """R-409: --appesi elenca i piani aperti senza nodo e i nodi provati, con PR unita, senza Visto."""

    def radice(self, d, piano, indice="", trailer=()):
        radice = Path(d)
        (radice / "plans").mkdir()
        (radice / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md").write_text(piano, encoding="utf-8")
        (radice / "plans" / "INDEX.md").write_text("| Piano | Ambito | Stato |\n|---|---|---|\n" + indice, encoding="utf-8")
        _git(radice, "init", "-q")
        _git(radice, "add", "-A")
        self.assertEqual(_git(radice, "commit", "-qm", "piano").returncode, 0)
        for i in trailer:
            self.assertEqual(_git(radice, "commit", "-qm", f"lavoro\n\nNodo: {i}", "--allow-empty").returncode, 0)
        return radice

    def corri(self, piano, *args, **kw):
        with tempfile.TemporaryDirectory() as d:
            self.radice(d, piano, **kw)
            return subprocess.run([sys.executable, str(SCRIPT), "--radice", d, "--appesi", *args],
                                  capture_output=True, text=True, timeout=60)

    def test_appesi_elenca_i_piani_aperti_senza_nodo(self):
        riga = "| [{n}]({n}.md) | a | {s} |\n"
        indice = "".join(riga.format(n=n, s=s) for n, s in (
            ("PIANO-ORFANO", "🟡 in corso"), ("PIANO-CITATO-2026-10", "🔵 pianificato"),
            ("PIANO-CHIUSO", "✅ completo, ex 🟡"), ("PIANO-CITATO-LUNGO", "🟡 aperto")))
        piano = piano_lotto(nodo_lotto("R-001", extra=" · Fonte: PIANO-CITATO-LUNGO e PIANO-CITATO"))
        r = self.corri(piano, indice=indice)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Piani aperti senza un nodo che li citi: 1", r.stdout)
        self.assertIn("1. PIANO-ORFANO", r.stdout)

    def test_appesi_conta_i_nodi_provati_con_pr_unita_senza_visto(self):
        piano = piano_lotto(
            nodo_lotto("R-001", criteri=(APERTO,)),                                  # conta
            nodo_lotto("R-002", criteri=((" ", "no", "false"),)),                    # prova rossa
            nodo_lotto("R-003", criteri=((" ", "a parole", ""),)),                   # non verificabile
            nodo_lotto("R-004", criteri=()),                                         # senza criteri
            nodo_lotto("R-005", "x", VISTO),                                         # ha il Visto
            nodo_lotto("R-006"),                                                     # nessuna PR
            nodo_lotto("R-007", extra=MOTIVO),                                            # motivo scritto
            nodo_lotto("R-008", criteri=((" ", "sé stesso", "python3 scripts/piano_ripresa.py --appesi --check"),)))
        tr = ("R-001", "R-002", "R-003", "R-004", "R-005", "R-007", "R-008")
        r = self.corri(piano, "--check", trailer=tr)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("senza Visto né motivo: 1", r.stdout)
        self.assertIn("1. R-001", r.stdout)
        for i in ("R-002", "R-003", "R-004", "R-005", "R-006", "R-008"):
            self.assertNotIn(i, r.stdout)
        self.assertIn("di cui con «Resta-aperto:» 1", r.stdout)

    def test_appesi_check_esce_0_senza_arretrati(self):
        piano = piano_lotto(nodo_lotto("R-007", extra=MOTIVO), nodo_lotto("R-006"))
        r = self.corri(piano, "--check", trailer=("R-007",))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_appesi_senza_git_non_passa_in_silenzio(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "plans").mkdir()
            (Path(d) / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md").write_text(piano_lotto(nodo_lotto("R-001")), encoding="utf-8")
            r = subprocess.run([sys.executable, str(SCRIPT), "--radice", d, "--appesi", "--check"], capture_output=True,
                               text=True, timeout=60, env={**os.environ, "GIT_CEILING_DIRECTORIES": str(Path(d).parent)})
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("non misurato", r.stderr)


# ---------------------------------------------------------------- ADR-0205: le milestone non vanno in stallo

REGISTRO_STALLI = json.dumps({"milestone": [{"numero": n, "versione": v, "titolo": "t", "criteri": []}
                                            for n, v in ((2, "1.2.0"), (6, "1.6.0"), (10, "1.10.0"))]})


def nodo_ms(i, ms, casella=" ", dip="—", extra=""):
    if casella == "x":
        extra += " · Visto: #1 · 2026-12-02 · prova"
    return punto(i, casella, dip=dip).replace("Resp: Jfs", f"Padre: A · Resp: Jfs · Milestone: {ms}{extra}")


class Stalli(unittest.TestCase):
    def check(self, *nodi):
        return esegui_ms("\n".join(nodi), "--check", registro=REGISTRO_STALLI)

    def test_dipendenza_aperta_in_una_release_successiva_e_un_errore(self):
        r = self.check(nodo_ms("R-001", "v1.2.0", dip="R-002"), nodo_ms("R-002", "v1.6.0"))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("R-001: è su v1.2.0 ma dipende da R-002, aperto su v1.6.0", r.stdout)

    def test_le_versioni_si_confrontano_come_numeri(self):
        r = self.check(nodo_ms("R-001", "v1.6.0", dip="R-002"), nodo_ms("R-002", "v1.10.0"))
        self.assertEqual(r.returncode, 1, r.stdout)

    def test_dipendenza_stessa_release_precedente_o_chiusa_passa(self):
        for dip in (nodo_ms("R-002", "v1.6.0"), nodo_ms("R-002", "v1.2.0"), nodo_ms("R-002", "v1.10.0", "x")):
            with self.subTest(dip=dip):
                r = self.check(nodo_ms("R-001", "v1.6.0", dip="R-002"), dip)
                self.assertEqual(r.returncode, 0, r.stdout)

    def test_dipendenza_continua_e_solo_un_avviso(self):
        r = self.check(nodo_ms("R-001", "v1.2.0", dip="R-002"), nodo_ms("R-002", "continuo"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("R-001 (v1.2.0) dipende da R-002, senza release", r.stdout)

    def test_fermo_su_una_release_e_un_avviso_salvo_dichiarazione(self):
        r = self.check(nodo_ms("R-001", "v1.2.0", "!"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("R-001 è [!] su v1.2.0: non tiene ferma la release", r.stdout)
        r = self.check(nodo_ms("R-001", "v1.2.0", "!", extra=" · Blocca-release: sì"))
        self.assertNotIn("non tiene ferma", r.stdout)

    def test_regge_le_release_successive_v170_e_v180(self):
        reg = json.dumps({"milestone": [{"numero": n, "versione": v, "titolo": "t", "criteri": []}
                                        for n, v in ((6, "1.6.0"), (7, "1.7.0"), (8, "1.8.0"))]})
        def check(a, b):
            return esegui_ms(nodo_ms("R-001", a, dip="R-002") + "\n" + nodo_ms("R-002", b), "--check", registro=reg)
        for a, b in (("v1.6.0", "v1.7.0"), ("v1.7.0", "v1.8.0")):
            r = check(a, b)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn(f"è su {a} ma dipende da R-002, aperto su {b}", r.stdout)
        for a, b in (("v1.8.0", "v1.7.0"), ("v1.7.0", "v1.7.0")):
            self.assertEqual(check(a, b).returncode, 0)

    def test_spostato_due_volte_torna_a_jfs(self):
        r = self.check(nodo_ms("R-001", "v1.10.0", extra=" · Spostato: v1.2.0→v1.6.0→v1.10.0"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("R-001 spostato 2 volte", r.stdout)
        r = self.check(nodo_ms("R-001", "v1.6.0", extra=" · Spostato: v1.2.0→v1.6.0"))
        self.assertNotIn("spostato", r.stdout)

    def test_spostato_e_un_campo_a_se(self):
        p = _carica_modulo().leggi(nodo_ms("R-001", "v1.6.0", extra=" · Spostato: v1.2.0→v1.6.0"))[0]
        self.assertEqual((p["campi"]["Milestone"], p["campi"]["Spostato"]), ("v1.6.0", "v1.2.0→v1.6.0"))

    def test_diff_nodo_ignora_uno_spostamento_aggiunto_non_uno_cancellato(self):
        base = nodo_ms("R-001", "v1.2.0") + nodo_ms("R-002", "v1.6.0", extra=" · Spostato: v1.2.0→v1.6.0")
        m = _carica_modulo()
        avanti = base.replace("Milestone: v1.2.0", "Milestone: v1.6.0 · Spostato: v1.2.0→v1.6.0")
        self.assertEqual(m.diff_nodo(base, avanti, "nuovo"), [])
        for testa in (base.replace(" · Spostato: v1.2.0→v1.6.0", ""),
                      base.replace("Spostato: v1.2.0→v1.6.0", "Spostato: v1.6.0→v1.10.0")):
            self.assertEqual(m.diff_nodo(base, testa, "nuovo"), ["R-002 cambiato ma la PR dichiara nuovo"])


class LottoRestaAperto(unittest.TestCase):
    """R-409: nel lotto un nodo può restare aperto, se dice quale prova non passa e che cosa manca."""

    prova = LottoVisti.prova
    boccia = LottoVisti.boccia

    def coppia(self, extra=RESTA, criteri=(ROSSO,), **testa):
        base = piano_lotto(nodo_lotto("R-001", criteri=criteri), nodo_lotto("R-410", criteri=()))
        dopo = piano_lotto(nodo_lotto("R-001", criteri=criteri, extra=extra, **testa), nodo_lotto("R-410", criteri=()))
        return base, dopo

    def resta(self, *a, righe=("Resta-aperto-lotto: R-001",), **kw):
        return self.prova(*self.coppia(*a, **kw), righe=righe)

    def test_lotto_visti_resta_aperto_ammesso(self):
        r = self.resta()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("lotto di Visti: 1 nodi", r.stdout)

    def test_lotto_visti_resta_aperto_senza_motivo(self):
        for nome, valore in {"vuoto a parole": "manca il collaudo al tavolo",
                             "senza comando": "esce 1; manca: il collaudo al tavolo",
                             "senza esito": "`false`; manca: il collaudo al tavolo",
                             "esito zero": "`false` esce 0; manca: il collaudo al tavolo",
                             "senza cosa manca": "`false` esce 1",
                             "cosa manca vuota": "`false` esce 1; manca: poco",
                             "campo in coda": "`false` esce 1; manca: il collaudo al tavolo · Ordine: 3"}.items():
            with self.subTest(nome):
                self.boccia(self.resta(extra=f" · Resta-aperto: {valore}"), "R-001")

    def test_lotto_visti_resta_aperto_il_comando_deve_essere_un_criterio(self):
        self.boccia(self.resta(extra=" · Resta-aperto: `exit 1` esce 1; manca: il collaudo al tavolo"), "non è un criterio")

    def test_lotto_visti_resta_aperto_la_prova_che_passa_e_bocciata(self):
        self.boccia(self.resta(extra=MOTIVO, criteri=(APERTO,)), "passa")

    def test_lotto_visti_resta_aperto_non_chiude_il_nodo(self):
        self.boccia(self.resta(casella="x"), "R-001")
        self.boccia(self.resta(visto=VISTO), "R-001")

    def test_lotto_visti_resta_aperto_va_dichiarato(self):
        self.boccia(self.resta(righe=("Resta-aperto-lotto: R-002",)), "Resta-aperto-lotto: R-001")

    def test_lotto_visti_il_tetto_conta_visti_e_resta_aperto_insieme(self):
        for quanti, rc in ((10, 0), (11, 1)):
            firme = [f"R-{n:03d}" for n in range(1, 7)]
            aperti = [f"R-{n:03d}" for n in range(7, quanti + 1)]
            base = piano_lotto(*[nodo_lotto(i, criteri=(APERTO,)) for i in firme],
                               *[nodo_lotto(i, criteri=(ROSSO,)) for i in aperti])
            dopo = piano_lotto(*[nodo_lotto(i, "x", VISTO) for i in firme],
                               *[nodo_lotto(i, criteri=(ROSSO,), extra=RESTA) for i in aperti])
            righe = [f"Visto-lotto: {i} · 1/1" for i in firme] + [f"Resta-aperto-lotto: {i}" for i in aperti]
            r = self.prova(base, dopo, righe)
            self.assertEqual(r.returncode, rc, r.stdout + r.stderr)


class RestaApertoNelConto(unittest.TestCase):
    """R-409: un Resta-aperto non chiude niente: il totale dei nodi con PR entrata non scende."""

    radice = Appesi.radice
    corri = Appesi.corri

    def piano(self, extra):
        return piano_lotto(nodo_lotto("R-001", criteri=(ROSSO,), extra=extra), nodo_lotto("R-002", criteri=(ROSSO,)))

    def test_appesi_mostra_a_parte_i_resta_aperto_senza_scalarli_dal_totale(self):
        for extra, aperti in (("", 0), (RESTA, 1)):
            r = self.corri(self.piano(extra), trailer=("R-001", "R-002"))
            self.assertIn(f"Nodi con PR entrata e senza Visto: 2, di cui con «Resta-aperto:» {aperti}", r.stdout)

    def test_appesi_non_accetta_un_motivo_senza_prova(self):
        r = self.corri(self.piano(" · Resta-aperto: poi si vede"), "--senza-prove", "--check", trailer=("R-001",))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("senza Visto né motivo: 1", r.stdout)

    def test_appesi_rientro_mostra_a_parte_i_resta_aperto(self):
        with tempfile.TemporaryDirectory() as d:
            self.radice(d, self.piano(RESTA), trailer=("R-001", "R-002"))
            r = subprocess.run([sys.executable, str(SCRIPT), "--radice", d, "--oggi", "2026-12-02", "--rientro"],
                               capture_output=True, text=True, timeout=60)
        self.assertIn("Nodi con PR entrata senza chiusura: 2, di cui 1 restano aperti con un motivo scritto", r.stdout)
        self.assertIn("R-001 resta aperto con motivo", r.stdout)
        self.assertNotIn("R-001 ha una PR entrata", r.stdout)
        self.assertIn("R-002 ha una PR entrata", r.stdout)


class LottoInCI(unittest.TestCase):
    """R-409: la prova del lotto gira in un job suo di piano.yml che niente salta e che può fallire."""

    def job(self):
        flusso = (REPO / ".github" / "workflows" / "piano.yml").read_text(encoding="utf-8")
        self.assertIn("\n  lotto:\n", flusso, "piano.yml non ha il job «lotto»")
        corpo = flusso.split("\n  lotto:\n", 1)[1]
        fine = re.search(r"^  [A-Za-z0-9_-]+:\s*$", corpo, flags=re.M)
        return "\n".join(r for r in corpo[:fine.start() if fine else None].splitlines() if not r.strip().startswith("#"))

    def test_lotto_visti_in_ci_non_si_salta_e_boccia(self):
        job = self.job()
        self.assertEqual(re.findall(r"^\s*if:\s*(.+)$", job, flags=re.M),
                         ["github.event_name == 'pull_request' && contains(github.event.pull_request.body, '-lotto:')"],
                         "una sola condizione: niente bot, data o variabile, né sul job né sui passi")
        for vietato in ("continue-on-error", "vars.", "github.actor", "created_at", "exit 0", "|| true"):
            self.assertNotIn(vietato, job)
        self.assertLess(job.index("requirements-dev.txt"), job.index("--diff-nodo"),
                        "senza le dipendenze ogni prova fallisce e un Resta-aperto passerebbe per sbaglio")
        for voluto in ("--corpo", "bats@", "GH_TOKEN", "fetch-depth: 0"):
            self.assertIn(voluto, job)


class LottoNelControlloRichiesto(unittest.TestCase):
    """R-409: la prova rossa di un lotto deve fermare il merge: gira anche nel job che il ruleset richiede."""

    def passo(self):
        flusso = (REPO / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        job = flusso.split("\n  validate:\n", 1)[1].split("\n  python-314:\n", 1)[0]
        self.assertIn("name: Validate skills & scripts", job)
        passi = [x for x in re.split(r"^      - ", job, flags=re.M) if "--diff-nodo" in x]
        self.assertEqual(len(passi), 1, "un passo solo col lotto di Visti nel job richiesto")
        return "\n".join(r for r in passi[0].splitlines() if not r.strip().startswith("#"))

    def test_lotto_visti_blocca_nel_controllo_richiesto(self):
        passo = self.passo()
        self.assertIn("contains(github.event.pull_request.body, '-lotto:')", passo)
        for vietato in ("continue-on-error", "vars.", "github.actor", "|| true"):
            self.assertNotIn(vietato, passo)
        for voluto in ("--corpo", "bats@", "GH_TOKEN"):
            self.assertIn(voluto, passo)


class AppesiSenzaProve(unittest.TestCase):
    """R-410: ciò che si legge senza rilanciare i criteri, più severo del conto con le prove."""

    radice = Appesi.radice

    def test_appesi_senza_prove_conta_anche_le_prove_rosse_e_non_esegue(self):
        piano = piano_lotto(
            nodo_lotto("R-001", criteri=((" ", "lenta", "touch eseguito && false"),)),
            nodo_lotto("R-003", criteri=((" ", "a parole", ""),)),
            nodo_lotto("R-007", extra=MOTIVO))
        with tempfile.TemporaryDirectory() as d:
            self.radice(d, piano, trailer=("R-001", "R-003", "R-007"))
            r = subprocess.run([sys.executable, str(SCRIPT), "--radice", d, "--appesi", "--check", "--senza-prove"],
                               capture_output=True, text=True, timeout=60)
            self.assertFalse((Path(d) / "eseguito").exists())
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("senza Visto né motivo: 1", r.stdout)
        self.assertIn("1. R-001", r.stdout)

if __name__ == "__main__":
    unittest.main()


# ---- R-139, seguito: hook all'avvio, card sotto soglia, registro degli esiti ----

def _modulo():
    import importlib.util
    spec = importlib.util.spec_from_file_location("pr_colloca", SCRIPT)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class _RadiceColloca:
    """Una radice finta col piano sintetico, per gli hook e il registro."""

    def setUp(self):
        self._d = tempfile.TemporaryDirectory()
        self.addCleanup(self._d.cleanup)
        self.radice = Path(self._d.name)
        (self.radice / "plans").mkdir()
        (self.radice / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md").write_text(piano_colloca(), encoding="utf-8")
        self.marcatori = self.radice / "marcatori"
        self.m = _modulo()
        self.m.RADICE = self.radice
        self.m.HOOK_COLLOCA_AZIONE = "suggerisce"  # le classi dei suggerimenti provano questo valore; la modalità a soglia ha la sua classe

    def registro(self):
        f = self.radice / "plans" / "colloca-esiti.jsonl"
        return [json.loads(r) for r in f.read_text(encoding="utf-8").splitlines()] if f.exists() else []

    def hook(self, prompt, sessione="s1", **kw):
        import contextlib
        import io
        ev = json.dumps({"prompt": prompt, "session_id": sessione})
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = self.m.esegui_hook_prompt(ev, self.radice, marcatori=self.marcatori, **kw)
        return rc, out.getvalue()


class CollocaCard(unittest.TestCase):
    """La card sotto soglia: testo e JSON per il coordinatore, senza postare niente."""

    def test_card_nel_json_solo_sotto_soglia(self):
        dubbia = json.loads(esegui_colloca(piano_colloca(), "--colloca", "PDF città", "--json").stdout)
        self.assertEqual(dubbia["azione"], "card")
        c = dubbia["card"]
        self.assertEqual(c["consigliata"]["ondata"], dubbia["padre"]["ondata"])
        self.assertGreaterEqual(len(c["opzioni"]), 2)
        self.assertEqual([o["consigliata"] for o in c["opzioni"]].count(True), 1)
        self.assertTrue(all(0 <= o["probabilita"] <= 1 for o in c["opzioni"] if o.get("ondata")))
        self.assertIn(c["consigliata"]["nodo_padre"], {"R-001", "R-002", "R-003", "R-004", "R-005", "R-006"})
        sicura = json.loads(esegui_colloca(piano_colloca(), "--colloca", "esportare la mappa in render SVG dal contratto JSON", "--json").stdout)
        self.assertNotIn("card", sicura)

    def test_colloca_card_testo(self):
        r = esegui_colloca(piano_colloca(), "--colloca", "PDF città", "--colloca-card")
        self.assertEqual(r.returncode, 3, r.stdout)
        self.assertIn("Consigliata:", r.stdout)
        self.assertIn("CONSIGLIATA", r.stdout)
        self.assertIn("ondata A", r.stdout)
        self.assertIn("ondata B", r.stdout)
        sopra = esegui_colloca(piano_colloca(), "--colloca", "esportare la mappa in render SVG dal contratto JSON", "--colloca-card")
        self.assertEqual(sopra.returncode, 0)
        self.assertIn("nessuna card", sopra.stdout)

    def test_card_senza_parole_note(self):
        e = json.loads(esegui_colloca(piano_colloca(), "--colloca", "zzzz qqqq", "--json").stdout)
        self.assertEqual(e["card"]["opzioni"][0]["ondata"], None)
        self.assertIsNone(e["card"]["consigliata"])


class CollocaRegistro(_RadiceColloca, unittest.TestCase):
    def test_richiesta_breve_toglie_i_dati_personali(self):
        b = self.m.richiesta_breve("scrivi a mario.rossi@example.com e guarda https://x.it/a?b=1 @jfs card cmsg_019sykApdKEBBe8D "
                                   "chiama 3331234567 per aggiungere il render della mappa in modo che la cosa sia fatta bene ok")
        for x in ("@", "http", "cmsg_", "3331234567"):
            self.assertNotIn(x, b)
        self.assertLessEqual(len(b.split()), 12)
        self.assertLessEqual(len(b), 100)

    def test_registra_accoda_e_non_duplica(self):
        e = self.m.colloca("render SVG della mappa tattica", *self._piano())
        a = self.m.registra_colloca(e, self.radice, "2026-12-10")
        b = self.m.registra_colloca(e, self.radice, "2026-12-10")
        self.assertEqual(a, b)
        righe = self.registro()
        self.assertEqual(len(righe), 1)
        r = righe[0]
        self.assertEqual((r["modo"], r["proposta"], r["azione"], r["esito_reale"]), ("base", "A", "suggerito", None))
        self.assertEqual(set(r), {"id", "data", "richiesta", "modo", "proposta", "probabilita", "fiducia", "azione", "esito_reale"})

    def _piano(self):
        t = (self.radice / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md").read_text(encoding="utf-8")
        punti = self.m.leggi(t)
        ond = self.m.ondate_del_testo(t)
        return punti, ond, self.m.titoli_ondate(t)

    def _scrivi(self, righe):
        (self.radice / "plans" / "colloca-esiti.jsonl").write_text("\n".join(json.dumps(r) for r in righe) + "\n", encoding="utf-8")

    def test_esiti_percentuale(self):
        def rec(i, prop, az, es=None):
            return {"id": i, "data": "2026-12-10", "richiesta": "x", "modo": "base", "proposta": prop,
                    "probabilita": 0.7, "fiducia": 0.5, "azione": az, "esito_reale": es}
        self._scrivi([rec("C-1", "A", "suggerito", "A"), rec("C-2", "B", "suggerito"), rec("C-3", "C", "suggerito"),
                      rec("C-4", "A", "card", "B"), rec("C-5", "B", "card"),
                      {"id": "C-2", "esito_reale": "A", "data": "2026-12-11"}, {"id": "C-3", "esito_reale": "C", "data": "2026-12-11"}])
        s = self.m.esiti_colloca(self.radice)
        self.assertEqual((s["automatiche"], s["automatiche_con_esito"], s["automatiche_giuste"]), (3, 3, 2))
        self.assertAlmostEqual(s["percentuale"], 2 / 3)
        self.assertEqual((s["card"], s["card_con_esito"], s["card_consigliata_giusta"]), (2, 1, 0))
        self.assertEqual(s["senza_esito"], 1)

    def test_esiti_senza_registro_o_senza_esiti(self):
        s = self.m.esiti_colloca(self.radice)
        self.assertEqual((s["automatiche"], s["percentuale"]), (0, None))
        self.assertIn("nessuna collocazione registrata", self.m.testo_esiti_colloca(s))
        self._scrivi([{"id": "C-1", "data": "d", "richiesta": "x", "modo": "base", "proposta": "A", "probabilita": 0.5,
                       "fiducia": 0.5, "azione": "suggerito", "esito_reale": None}])
        t = self.m.testo_esiti_colloca(self.m.esiti_colloca(self.radice))
        self.assertIn("nessun esito ancora", t)

    def test_righe_rotte_si_saltano(self):
        f = self.radice / "plans" / "colloca-esiti.jsonl"
        f.write_text("non json\n" + json.dumps({"id": "C-1", "data": "d", "richiesta": "x", "modo": "base", "proposta": "A",
                     "probabilita": 0.5, "fiducia": 0.5, "azione": "suggerito", "esito_reale": "A"}) + "\n\n", encoding="utf-8")
        self.assertEqual(self.m.esiti_colloca(self.radice)["automatiche_giuste"], 1)

    def test_cli_esito_e_esiti(self):
        piano = self.radice / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md"
        def cli(*args):
            return subprocess.run([sys.executable, str(SCRIPT), "--radice", str(self.radice), "--oggi", "2026-12-10", *args],
                                  capture_output=True, text=True, timeout=60)
        e = self.m.colloca("render SVG della mappa tattica", *self._piano())
        i = self.m.registra_colloca(e, self.radice, "2026-12-10")
        r = cli("--colloca-esito", "C-nonesiste", "A")
        self.assertEqual(r.returncode, 2)
        self.assertEqual(cli("--colloca-esito", i, "Z").returncode, 2)
        before = piano.read_text(encoding="utf-8")
        self.assertEqual(cli("--colloca-esito", i, "R-004").returncode, 0)  # un nodo si risolve nella sua ondata (B)
        self.assertEqual(piano.read_text(encoding="utf-8"), before)  # il piano non si tocca
        j = json.loads(cli("--colloca-esiti", "--json").stdout)
        self.assertEqual((j["automatiche_con_esito"], j["automatiche_giuste"], j["percentuale"]), (1, 0, 0.0))
        self.assertEqual(cli("--colloca-esito", i, "A").returncode, 0)  # l'ultimo esito vince
        r = cli("--colloca-esiti")
        self.assertEqual(r.returncode, 0)
        self.assertIn("100%", r.stdout)


class CollocaEsitoAlVisto(_RadiceColloca, unittest.TestCase):
    """R-139: quando un nodo `Collocato-da: hook C-…` riceve il Visto, il registro registra l'ondata davvero scelta."""

    def _prepara(self, padre="B", id_hook="C-aaaa1111", registro=True):
        piano = self.radice / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md"
        testo = piano.read_text(encoding="utf-8").replace(
            "  - Padre: A · Resp: Jfs · Dip: — · Dal: 2026-12-02 · Fonte: prova\n  - Chiusura: il renderer",
            f"  - Padre: {padre} · Resp: Jfs · Dip: — · Dal: 2026-12-02 · Fonte: prova · Collocato-da: hook {id_hook}\n  - Chiusura: il renderer")
        piano.write_text(testo, encoding="utf-8")
        if registro:
            self._scrivi([{"id": "C-aaaa1111", "data": "2026-12-10", "richiesta": "x", "modo": "base", "proposta": "A",
                           "probabilita": 0.7, "fiducia": 0.7, "azione": "scritto", "esito_reale": None}])

    def _scrivi(self, righe):
        (self.radice / "plans" / "colloca-esiti.jsonl").write_text("\n".join(json.dumps(r) for r in righe) + "\n", encoding="utf-8")

    def _visto(self, nodo="R-001"):
        return subprocess.run([sys.executable, str(SCRIPT), "--radice", str(self.radice), "--oggi", "2026-12-11",
                               "--visto", nodo, "77", "abcdef0123456789", "azione piano"],
                              capture_output=True, text=True, timeout=60)

    def test_il_visto_registra_l_ondata_del_padre(self):
        self._prepara(padre="B")
        r = self._visto()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        ultima = self.registro()[-1]
        self.assertEqual((ultima["id"], ultima["esito_reale"]), ("C-aaaa1111", "B"))
        s = self.m.esiti_colloca(self.radice)
        self.assertEqual((s["automatiche_con_esito"], s["automatiche_giuste"], s["percentuale"]), (1, 0, 0.0))
        self.assertIn("esito", r.stdout)

    def test_padre_un_altro_nodo_si_risolve_nella_sua_ondata(self):
        self._prepara(padre="R-004")  # R-004 sta nell'ondata B
        self._visto()
        self.assertEqual(self.registro()[-1]["esito_reale"], "B")

    def test_idempotente_se_l_esito_c_e_gia(self):
        self._prepara(padre="A")
        self._visto()
        self.assertEqual(len(self.registro()), 2, "una riga nuova: l'esito")
        piano = self.radice / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md"
        piano.write_text(piano.read_text(encoding="utf-8").replace("- [x] **R-001**", "- [ ] **R-001**"), encoding="utf-8")
        self._visto()
        self.assertEqual(len(self.registro()), 2, "stesso esito già registrato: niente riga nuova")

    def test_silenzioso_senza_registro_o_con_id_ignoto(self):
        self._prepara(registro=False)
        r = self._visto()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse((self.radice / "plans" / "colloca-esiti.jsonl").exists(), "il registro mancante non si crea")
        self._prepara(id_hook="C-ignoto000")
        self._scrivi([{"id": "C-altro", "data": "d", "richiesta": "x", "modo": "base", "proposta": "A", "probabilita": 0.5,
                       "fiducia": 0.5, "azione": "scritto", "esito_reale": None}])
        r = self._visto()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(self.registro()), 1)

    def test_un_nodo_senza_collocato_da_non_tocca_il_registro(self):
        self._prepara()
        self._visto("R-002")
        self.assertEqual(len(self.registro()), 1)

    def test_registro_rotto_non_blocca_il_visto(self):
        self._prepara()
        (self.radice / "plans" / "colloca-esiti.jsonl").write_bytes(b"\xff\xfe non utf8\n")
        r = self._visto()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("- [x] **R-001**", (self.radice / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md").read_text(encoding="utf-8"))


class CollocaRigaDelRegistro(_RadiceColloca, unittest.TestCase):
    """R-139: un nodo `Collocato-da: hook C-…` arriva su main con la sua riga di `plans/colloca-esiti.jsonl` (--check)."""

    def _nodo(self, cid="C-bbbb2222"):
        piano = self.radice / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md"
        piano.write_text(piano.read_text(encoding="utf-8").replace(
            "  - Padre: A · Resp: Jfs · Dip: — · Dal: 2026-12-02 · Fonte: prova\n  - Chiusura: il renderer",
            f"  - Padre: A · Resp: Jfs · Dip: — · Dal: 2026-12-02 · Fonte: prova · Collocato-da: hook {cid}\n  - Chiusura: il renderer"),
            encoding="utf-8")

    def _check(self):
        return subprocess.run([sys.executable, str(SCRIPT), "--radice", str(self.radice), "--oggi", "2026-12-11", "--check"],
                              capture_output=True, text=True, timeout=60)

    def test_senza_riga_il_check_e_rosso_e_dice_cosa_fare(self):
        self._nodo()
        r = self._check()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("C-bbbb2222", r.stdout)
        self.assertIn("colloca-esiti.jsonl", r.stdout)

    def test_con_la_riga_e_verde(self):
        self._nodo()
        (self.radice / "plans" / "colloca-esiti.jsonl").write_text(json.dumps(
            {"id": "C-bbbb2222", "data": "2026-12-10", "richiesta": "x", "modo": "base", "proposta": "A", "probabilita": 0.7,
             "fiducia": 0.7, "azione": "scritto", "esito_reale": None}) + "\n", encoding="utf-8")
        self.assertEqual(self._check().returncode, 0)

    def test_un_esito_senza_la_collocazione_non_basta(self):
        self._nodo()
        (self.radice / "plans" / "colloca-esiti.jsonl").write_text(
            json.dumps({"id": "C-bbbb2222", "esito_reale": "A", "data": "d"}) + "\n", encoding="utf-8")
        self.assertEqual(self._check().returncode, 1)

    def test_senza_collocato_da_non_chiede_niente(self):
        self.assertEqual(self._check().returncode, 0)

    def test_il_registro_si_fonde_senza_conflitti(self):
        """Due rami che accodano righe diverse allo stesso registro si uniscono (`merge=union` di .gitattributes)."""
        import shutil
        if not shutil.which("git"):
            self.skipTest("git non c'è")
        d = self.radice / "repo"
        d.mkdir()
        def git(*a, **kw):
            return subprocess.run(["git", "-C", str(d), "-c", "user.email=t@t", "-c", "user.name=t", *a],
                                  capture_output=True, text=True, **kw)
        git("init", "-q", "-b", "main")
        (d / ".gitattributes").write_text((REPO / ".gitattributes").read_text(encoding="utf-8"), encoding="utf-8")
        (d / "plans").mkdir()
        reg = d / "plans" / "colloca-esiti.jsonl"
        reg.write_text(json.dumps({"id": "C-0", "data": "d"}) + "\n", encoding="utf-8")
        git("add", "-A"); git("commit", "-qm", "base")
        for ramo in ("a", "b"):
            git("checkout", "-q", "-b", ramo, "main")
            with reg.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps({"id": f"C-{ramo}", "data": "d"}) + "\n")
            git("commit", "-qam", ramo)
        git("checkout", "-q", "a")
        m = git("merge", "--no-edit", "b")
        self.assertEqual(m.returncode, 0, m.stdout + m.stderr)
        ids = {json.loads(r)["id"] for r in reg.read_text(encoding="utf-8").splitlines()}
        self.assertEqual(ids, {"C-0", "C-a", "C-b"})


class CollocaHook(_RadiceColloca, unittest.TestCase):
    RICHIESTA = "vorrei esportare la mappa in render SVG dal contratto JSON per il tavolo"

    def test_sopra_soglia_suggerisce_e_registra(self):
        rc, out = self.hook(self.RICHIESTA)
        self.assertEqual(rc, 0)
        d = json.loads(out)["hookSpecificOutput"]
        self.assertEqual(d["hookEventName"], "UserPromptSubmit")
        c = d["additionalContext"]
        self.assertIn("ondata A", c)
        self.assertIn("R-011", c)
        self.assertIn("non scrive", c.lower())
        self.assertIn("--colloca-esito", c)
        r = self.registro()
        self.assertEqual((len(r), r[0]["azione"], r[0]["proposta"], r[0]["modo"]), (1, "suggerito", "A", "base"))

    def test_non_scrive_il_piano(self):
        piano = self.radice / "plans" / "PIANO-RIPRESA-ORCHESTRATA.md"
        prima = piano.read_text(encoding="utf-8")
        self.hook(self.RICHIESTA)
        self.assertEqual(piano.read_text(encoding="utf-8"), prima)

    def test_una_volta_per_thread(self):
        self.assertNotEqual(self.hook(self.RICHIESTA)[1], "")
        self.assertEqual(self.hook(self.RICHIESTA, "s1"), (0, ""))
        self.assertEqual(len(self.registro()), 1)
        self.assertNotEqual(self.hook("il PDF del booklet con la copertina e i font", "s2")[1], "")

    def test_sotto_soglia_dice_che_serve_una_card(self):
        rc, out = self.hook("vorrei un PDF della città da stampare")
        self.assertEqual(rc, 0)
        c = json.loads(out)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("dubbia", c)
        self.assertIn("--colloca-card", c)
        self.assertEqual(self.registro()[0]["azione"], "card")

    def test_non_disturba(self):
        for p in ("ok", "sì procedi pure", "/lavoro-in-corso", "continua con il nodo R-003 come detto prima sul piano",
                  "zzzz qqqq wwww eeee rrrr tttt"):
            self.assertEqual(self.hook(p, "x" + p[:3]), (0, ""), p)

    def test_gli_avvisi_automatici_non_sono_richieste(self):
        """Visto in un thread vero (11/12): una notifica di sistema arrivava come prompt e veniva collocata."""
        for p in ("[SYSTEM NOTIFICATION - NOT USER INPUT] " + self.RICHIESTA,
                  "<task-notification> " + self.RICHIESTA,
                  "<coordinator-relay> " + self.RICHIESTA):
            self.assertEqual(self.hook(p, "n1"), (0, ""), p)
        self.assertEqual(self.registro(), [])
        self.assertNotEqual(self.hook(self.RICHIESTA, "n1")[1], "")  # il thread non è stato marcato

    def test_errori_non_bloccano(self):
        self.assertEqual(self.m.esegui_hook_prompt("non json", self.radice, marcatori=self.marcatori), 0)
        self.assertEqual(self.m.esegui_hook_prompt('{"prompt": 5}', self.radice, marcatori=self.marcatori), 0)
        with tempfile.TemporaryDirectory() as d:  # senza piano
            self.assertEqual(self.m.esegui_hook_prompt(json.dumps({"prompt": self.RICHIESTA}), Path(d), marcatori=Path(d) / "m"), 0)

    def test_timeout_esce_zero_e_non_marca(self):
        import time as _t
        vero = self.m.colloca
        self.m.colloca = lambda *a, **k: _t.sleep(5)
        try:
            t0 = _t.perf_counter()
            rc, out = self.hook(self.RICHIESTA, "lento", timeout=0.2)
            self.assertLess(_t.perf_counter() - t0, 3)
        finally:
            self.m.colloca = vero
        self.assertEqual((rc, out), (0, ""))
        self.assertEqual(self.registro(), [])

    def test_interruttori(self):
        self.m.HOOK_COLLOCA_AZIONE = "spento"
        self.assertEqual(self.hook(self.RICHIESTA, "a"), (0, ""))
        self.m.HOOK_COLLOCA_AZIONE = "suggerisce"
        os.environ["PIANO_RIPRESA_OFF"] = "1"
        try:
            self.assertEqual(self.hook(self.RICHIESTA, "b"), (0, ""))
        finally:
            del os.environ["PIANO_RIPRESA_OFF"]
        os.environ["COLLOCA_HOOK"] = "spento"
        try:
            self.assertEqual(self.hook(self.RICHIESTA, "c"), (0, ""))
        finally:
            del os.environ["COLLOCA_HOOK"]
        self.assertEqual(self.registro(), [])

    def test_valore_sconosciuto_della_costante_non_scrive(self):
        self.m.HOOK_COLLOCA_AZIONE = "scrive"  # riservato: oggi non esiste, e non deve scrivere nel piano
        self.assertEqual(self.hook(self.RICHIESTA, "d"), (0, ""))

    def test_cli_hook_prompt(self):
        ev = json.dumps({"prompt": self.RICHIESTA, "session_id": "cli"})
        r = subprocess.run([sys.executable, str(SCRIPT), "--radice", str(self.radice), "--hook-prompt"], input=ev,
                           capture_output=True, text=True, timeout=60, env={**os.environ, "TMPDIR": str(self.radice)})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("ondata A", json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"])
        r = subprocess.run([sys.executable, str(SCRIPT), "--radice", str(self.radice), "--hook-prompt"], input="rotto",
                           capture_output=True, text=True, timeout=60)
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_il_registro_non_ha_dati_personali(self):
        self.hook("scrivi a mario.rossi@example.com sul render SVG della mappa tattica https://x.it/q @jfs card cmsg_019sykApdKEBBe8D")
        riga = json.dumps(self.registro())
        for x in ("@", "http", "cmsg_"):
            self.assertNotIn(x, riga)

    def test_settings_registra_l_hook(self):
        s = json.loads((REPO / ".claude" / "settings.json").read_text(encoding="utf-8"))
        cmds = [h["command"] for g in s["hooks"]["UserPromptSubmit"] for h in g["hooks"]]
        self.assertTrue(any("piano_ripresa.py" in c and "--hook-prompt" in c for c in cmds), cmds)


def _git(radice, *args):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-C", str(radice), *args],
                          capture_output=True, text=True, timeout=30)


class CollocaHookSoglia(_RadiceColloca, unittest.TestCase):
    """R-139, modalità a soglia: sopra la soglia di SCRITTURA l'hook aggiunge il nodo al piano; sotto resta il suggerimento.
    Piano sintetico in una cartella git temporanea (l'hook scrive solo su un piano pulito in git)."""
    RICHIESTA = "vorrei esportare la mappa in render SVG dal contratto JSON per il tavolo"
    PIANO = Path("plans") / "PIANO-RIPRESA-ORCHESTRATA.md"

    def setUp(self):
        super().setUp()
        self.m.HOOK_COLLOCA_AZIONE = "soglia"
        _git(self.radice, "init", "-q")
        _git(self.radice, "add", "-A")
        self.assertEqual(_git(self.radice, "commit", "-qm", "piano").returncode, 0)

    def piano(self):
        return (self.radice / self.PIANO).read_text(encoding="utf-8")

    def contesto(self, out):
        return json.loads(out)["hookSpecificOutput"]["additionalContext"]

    def test_scrive_sopra_la_soglia(self):
        prima = self.piano()
        rc, out = self.hook(self.RICHIESTA)
        self.assertEqual(rc, 0)
        nuovo = self.piano()
        self.assertNotEqual(nuovo, prima)
        punti = self.m.leggi(nuovo)
        self.assertEqual(len(punti), 11)
        n = punti[-1] if punti[-1]["id"] == "R-011" else next(p for p in punti if p["id"] == "R-011")
        self.assertEqual((n["stato"], n["campi"]["Padre"], n["campi"]["Dip"], n["campi"]["Milestone"]), (" ", "A", "—", "da-collocare"))
        self.assertNotIn("Visto", n["campi"])
        self.assertNotIn("Budget", n["campi"])
        self.assertTrue(n["campi"]["Collocato-da"].startswith("hook C-"))
        # sta nell'ondata A, dopo l'ultimo nodo di A e prima dell'intestazione di B
        righe = nuovo.splitlines()
        a = next(i for i, r in enumerate(righe) if "Ondata A" in r)
        b = next(i for i, r in enumerate(righe) if "Ondata B" in r)
        i = next(i for i, r in enumerate(righe) if "**R-011**" in r)
        self.assertTrue(a < i < b)
        self.assertEqual(righe[i - 1], "")
        # ogni altra riga è com'era: la differenza è solo il blocco aggiunto (una riga vuota più il nodo di quattro righe)
        self.assertEqual(len(righe) - len(prima.splitlines()), 5)
        self.assertEqual(sum(1 for r in righe if r not in prima.splitlines()), 4)
        self.assertEqual(self.m.controlla(punti, self.m.ondate_del_testo(nuovo), None), [])
        r = subprocess.run([sys.executable, str(SCRIPT), "--radice", str(self.radice), "--check"], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        c = self.contesto(out)
        self.assertIn("R-011", c)
        self.assertIn("AGGIUNTO", c)
        self.assertIn("git checkout -- plans/PIANO-RIPRESA-ORCHESTRATA.md", c)
        self.assertIn("Nodo: R-011", c)
        reg = self.registro()
        self.assertEqual((len(reg), reg[0]["azione"], reg[0]["proposta"]), (1, "scritto", "A"))
        self.assertIn(reg[0]["id"], n["campi"]["Collocato-da"])

    def test_si_annulla_con_git_checkout(self):
        prima = self.piano()
        self.hook(self.RICHIESTA)
        self.assertEqual(_git(self.radice, "checkout", "--", str(self.PIANO)).returncode, 0)
        self.assertEqual(self.piano(), prima)

    def test_non_scrive_sotto_la_soglia_di_scrittura(self):
        self.m.SOGLIA_COLLOCA_SCRIVI = {"base": 0.99, "completo": None}
        prima = self.piano()
        rc, out = self.hook(self.RICHIESTA)
        self.assertEqual(self.piano(), prima)
        c = self.contesto(out)
        self.assertIn("non scrive", c.lower())
        self.assertIn("soglia di scrittura", c)
        self.assertEqual(self.registro()[0]["azione"], "suggerito")

    def test_non_scrive_un_doppione_di_un_nodo_che_c_e(self):
        prima = self.piano()
        rc, out = self.hook("Render SVG delle mappe tattiche, dal contratto JSON del renderer")
        self.assertEqual(self.piano(), prima)
        c = self.contesto(out)
        self.assertIn("doppione", c)
        self.assertIn("R-001", c)
        self.assertEqual(self.registro()[0]["azione"], "suggerito")

    def test_il_modo_senza_soglia_non_scrive(self):
        self.m.SOGLIA_COLLOCA_SCRIVI = {"base": None, "completo": None}
        prima = self.piano()
        self.hook(self.RICHIESTA)
        self.assertEqual(self.piano(), prima)

    def test_sotto_la_soglia_del_suggerimento_resta_la_card(self):
        prima = self.piano()
        rc, out = self.hook("vorrei un PDF della città da stampare")
        self.assertEqual(self.piano(), prima)
        self.assertIn("--colloca-card", self.contesto(out))
        self.assertEqual(self.registro()[0]["azione"], "card")

    def test_ripristina_se_il_controllo_fallisce(self):
        prima = self.piano()
        vero = self.m.controlla

        def guasto(punti, *a, **k):
            return vero(punti, *a, **k) + (["R-011: guasto finto"] if any(p["id"] == "R-011" for p in punti) else [])
        self.m.controlla = guasto
        rc, out = self.hook(self.RICHIESTA)
        self.assertEqual(rc, 0)
        self.assertEqual(self.piano(), prima)  # ripristinato byte per byte
        self.assertEqual(_git(self.radice, "status", "--porcelain", "--", str(self.PIANO)).stdout, "")
        self.assertIn("non scrive", self.contesto(out).lower())  # ripiega sul suggerimento
        self.assertEqual(self.registro()[0]["azione"], "suggerito")

    def test_ripristina_se_la_scrittura_si_rompe(self):
        prima = self.piano()
        self.m._inserisci_nodo = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("rotto"))
        rc, out = self.hook(self.RICHIESTA)
        self.assertEqual(rc, 0)
        self.assertEqual(self.piano(), prima)

    def test_non_scrive_due_volte_nello_stesso_thread(self):
        self.hook(self.RICHIESTA, "uno")
        dopo = self.piano()
        self.assertEqual(self.hook("vorrei il PDF del booklet con i segnalibri dei capitoli", "uno"), (0, ""))
        self.assertEqual(self.piano(), dopo)
        self.assertEqual(len(self.m.leggi(dopo)), 11)

    def test_non_scrive_la_stessa_richiesta_in_un_altro_thread(self):
        self.hook(self.RICHIESTA, "uno")
        _git(self.radice, "add", "-A")
        _git(self.radice, "commit", "-qm", "il thread uno ha committato")
        dopo = self.piano()
        rc, out = self.hook(self.RICHIESTA, "due")
        self.assertEqual(self.piano(), dopo)  # già scritta oggi: non si raddoppia
        self.assertEqual(len(self.m.leggi(dopo)), 11)

    def test_non_scrive_con_il_piano_sporco(self):
        f = self.radice / self.PIANO
        f.write_text(self.piano() + "\n<!-- modifica di un altro nodo, non committata -->\n", encoding="utf-8")
        prima = self.piano()
        rc, out = self.hook(self.RICHIESTA)
        self.assertEqual(self.piano(), prima)
        self.assertIn("non scrive", self.contesto(out).lower())
        self.assertEqual(self.registro()[0]["azione"], "suggerito")

    def test_non_scrive_fuori_da_git(self):
        import shutil
        shutil.rmtree(self.radice / ".git")
        prima = self.piano()
        rc, out = self.hook(self.RICHIESTA)
        self.assertEqual(self.piano(), prima)
        self.assertIn("non scrive", self.contesto(out).lower())

    def test_senza_session_id_non_fa_niente(self):
        import contextlib
        import io
        prima = self.piano()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = self.m.esegui_hook_prompt(json.dumps({"prompt": self.RICHIESTA}), self.radice, marcatori=self.marcatori)
        self.assertEqual((rc, out.getvalue()), (0, ""))
        self.assertEqual(self.piano(), prima)
        self.assertEqual(self.registro(), [])
        self.assertFalse(self.marcatori.exists())

    def test_il_thread_che_dichiara_il_nodo_non_scrive(self):
        prima = self.piano()
        for p in ("vorrei esportare la mappa in render SVG dal contratto JSON\nNodo: nuovo",
                  "vorrei esportare la mappa in render SVG dal contratto JSON\nNodo: nessuno (domanda)"):
            self.assertEqual(self.hook(p, "d" + str(len(p))), (0, ""))
        self.assertEqual(self.piano(), prima)

    def test_interruttori(self):
        prima = self.piano()
        os.environ["COLLOCA_HOOK"] = "spento"
        try:
            self.assertEqual(self.hook(self.RICHIESTA, "a"), (0, ""))
        finally:
            del os.environ["COLLOCA_HOOK"]
        os.environ["PIANO_RIPRESA_OFF"] = "1"
        try:
            self.assertEqual(self.hook(self.RICHIESTA, "b"), (0, ""))
        finally:
            del os.environ["PIANO_RIPRESA_OFF"]
        os.environ["COLLOCA_HOOK"] = "suggerisce"  # l'ambiente batte la costante: suggerisce e basta
        try:
            rc, out = self.hook(self.RICHIESTA, "c")
        finally:
            del os.environ["COLLOCA_HOOK"]
        self.assertEqual(self.piano(), prima)
        self.assertIn("non scrive", self.contesto(out).lower())

    def test_il_valore_suggerisce_resta_quello_di_prima(self):
        self.m.HOOK_COLLOCA_AZIONE = "suggerisce"
        prima = self.piano()
        rc, out = self.hook(self.RICHIESTA)
        self.assertEqual(self.piano(), prima)
        c = self.contesto(out)
        self.assertIn("non scrive il piano", c)
        self.assertEqual(self.registro()[0]["azione"], "suggerito")

    def test_il_titolo_viene_dalla_richiesta(self):
        t = self.m.titolo_nodo("Vorrei esportare la mappa in SVG.\nPoi scrivi a mario@example.com e guarda https://x.it/a, grazie " + "molto " * 40)
        self.assertEqual(t, "Vorrei esportare la mappa in SVG")
        lungo = self.m.titolo_nodo("esportare " * 30)
        self.assertLessEqual(len(lungo), 90)
        self.assertNotIn("\n", lungo)
        self.assertEqual(self.m.titolo_nodo("scrivi **molto** `forte` per R-5 qui ora"), "Scrivi molto forte per qui ora")

    def test_ogni_ondata_ha_la_sua_posizione(self):
        rc, out = self.hook("vorrei impaginare il booklet in PDF con il tema e la copertina dei font", "b")
        righe = self.piano().splitlines()
        b = next(i for i, r in enumerate(righe) if "Ondata B" in r)
        c = next(i for i, r in enumerate(righe) if "Ondata C" in r)
        i = next(i for i, r in enumerate(righe) if "**R-011**" in r)
        self.assertTrue(b < i < c)

    def test_il_predefinito_e_la_soglia_misurata(self):
        m = _modulo()
        self.assertEqual(m.HOOK_COLLOCA_AZIONE, "soglia")
        self.assertEqual(m.SOGLIA_COLLOCA_SCRIVI["base"], 0.60)
        self.assertIsNone(m.SOGLIA_COLLOCA_SCRIVI["completo"])  # non misurato: il completo non scrive
        self.assertGreater(m.SOGLIA_COLLOCA_SCRIVI["base"], m.COSTANTI_COLLOCA["base"]["soglia"])

    def test_scritto_e_nei_conteggi_degli_esiti(self):
        self.hook(self.RICHIESTA)
        s = self.m.esiti_colloca(self.radice)
        self.assertEqual((s["automatiche"], s["scritte"]), (1, 1))
        self.assertIn("scritte", self.m.testo_esiti_colloca(s))


class CollocaMisuraScrittura(unittest.TestCase):
    def test_wilson(self):
        m = _modulo()
        lo, hi = m.wilson(26, 28)
        self.assertAlmostEqual(lo, 0.77, places=2)
        self.assertAlmostEqual(hi, 0.98, places=2)
        self.assertEqual(m.wilson(0, 0), (0.0, 0.0))

    def test_cv_annidata_deterministica_e_onesta(self):
        m = _modulo()
        # fiducia alta quasi sempre giusta, bassa 50-50: la soglia sale e la precisione fuori campione segue
        righe = [(0.9 - 0.01 * (i % 30), (i % 30) < 25 or i % 7 == 0) for i in range(120)]
        a, b = m.cv_annidata(righe, 0.80, semi=3, boot=200), m.cv_annidata(righe, 0.80, semi=3, boot=200)
        self.assertEqual(a, b)
        self.assertGreaterEqual(a["precisione"], 0.75)
        self.assertLessEqual(a["ic95"][0], a["precisione"])
        self.assertLessEqual(a["precisione"], a["ic95"][1])
        self.assertEqual(m.cv_annidata([(0.5, False)] * 40, 0.9)["soglia_mediana"], None)

    def test_misura_scrittura_conta_senza_le_espansioni(self):
        m = _modulo()
        righe = [(0.7, True), (0.7, True), (0.65, False), (0.5, True), (0.3, False)]
        s = m.misura_scrittura(righe, ["espansione di R-1", "foglia nuova", "foglia nuova", "foglia nuova", "ramo nuovo"], 0.6, 0.44)
        self.assertEqual((s["sopra"]["automatici"], s["sopra"]["giusti"], s["sopra"]["sbagliati"]), (3, 2, 1))
        self.assertEqual((s["hook"]["automatici"], s["hook"]["giusti"]), (2, 1))
        self.assertEqual((s["suggerimento"]["automatici"], s["suggerimento"]["giusti"]), (4, 3))
        self.assertIsNone(m.misura_scrittura(righe, [""] * 5, None))

    def test_la_serie_fonte_prova_la_richiesta_com_e_scritta(self):
        r = esegui_colloca(piano_colloca(), "--colloca-misura", "--serie", "fonte", "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["serie"], "fonte")
