"""Ogni voce ammessa in sola lettura gira davvero, e non lascia traccia.

Il server vero (senza `--allow-write`) costruisce la riga di comando; il tool gira su una copia
del repo, con HOME e TMPDIR temporanee, e un gancio di audit (`sitecustomize`) in ogni processo
Python: blocca la rete, registra le scritture fuori da TMPDIR e i processi lanciati. Poi si
confrontano albero, `.git` e HOME con la foto di prima.

Cosa questa prova **non** vede: ciò che un processo non Python (git) fa fuori dalle tre cartelle
fotografate, i rami di codice che gli argomenti di prova non percorrono, e la combinazione di più
argomenti insieme.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from dmcore import esecutore as e  # noqa: E402

CATALOGO = e.carica()
AMMESSI = e.ammessi()

GANCIO = r'''
import os, sys
_log, _tmp = os.environ.get("RS_AUDIT"), os.path.realpath(os.environ.get("TMPDIR", "/nessuna"))
def _scrivi(riga):
    with open(_log, "a", encoding="utf-8") as f:
        f.write(riga + "\n")
def _fuori(p):
    if not isinstance(p, (str, bytes)):
        return False
    q = os.path.realpath(os.fsdecode(p))
    return q not in (_log, os.devnull, _tmp) and not q.startswith(_tmp + os.sep) and "__pycache__" not in q
def _gancio(evento, a):
    if evento in ("socket.connect", "socket.getaddrinfo", "socket.bind"):
        _scrivi("RETE " + repr(a[1:]))
        raise OSError("rete chiusa dalla prova")
    if evento == "subprocess.Popen":
        _scrivi("PROC " + repr([str(x) for x in (a[1] if isinstance(a[1], (list, tuple)) else [a[1]])]))
    elif evento in ("os.system", "os.posix_spawn", "os.exec"):
        if evento == "os.system":
            _scrivi("PROC " + repr([str(a[0])]))
    elif evento == "open":
        modo, flags = a[1], a[2]
        scrive = (isinstance(modo, str) and set(modo) & set("wax+")) or \
                 (modo is None and isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT))
        if scrive and _fuori(a[0]):
            _scrivi("SCRIVE " + os.fsdecode(a[0]))
    elif evento in ("os.remove", "os.rename", "os.mkdir", "os.rmdir", "os.truncate", "os.chmod",
                    "os.link", "os.symlink", "shutil.rmtree"):
        p, d = a[0], a[-1]
        if evento in ("os.remove", "os.rmdir") and isinstance(d, int) and d >= 0 and isinstance(p, str):
            p = os.path.join(os.readlink(f"/proc/self/fd/{d}"), p)      # rmtree cancella per descrittore
        if _fuori(p) and not (evento == "os.mkdir" and os.path.isdir(p)):
            _scrivi("SCRIVE " + evento + " " + os.fsdecode(a[0]))
if _log:
    sys.addaudithook(_gancio)
'''

#: I soli comandi di git che un tool ammesso può lanciare.
GIT_LEGGE = {"rev-parse", "show", "log", "diff", "ls-files", "ls-tree", "for-each-ref", "merge-base", "cat-file",
             "rev-list", "status", "config", "symbolic-ref", "branch", "describe", "check-ignore", "grep", "remote"}

#: Valori di prova. La chiave è «tool.argomento», o «argomento» per tutti; il resto va per tipo.
_MD = "README.md"
ESEMPI = {
    "chiave": "prono", "cerca_scheda.cerca": "goblin", "cerca_scheda.file": None, "parole": "prosa", "tema": "prosa",
    "da": "2026-01-01", "a": "2026-12-31", "id": "MS-0001", "memoria_storica.pr": 1, "memoria_storica.adr": 93,
    "env": "forest", "factions": "red-hand", "alliance": "red-hand-standard", "inject-npc": "goblin", "type": "ambush",
    "name": "arena", "tipo": "umanoide", "taglia": "media", "classe": "guerriero 2", "dv": 4, "gs": 3, "quanti": 1,
    "el": 8, "base": "HEAD", "head": "HEAD", "rispetto-a": "HEAD", "frase": "scrivi un read-aloud",
    "prova": "aggiorna una scheda", "percorso": "Bestiario/x.md", "capacita": None,
    "repo-root": ".", "radice": ".", "dir": "10-stand-alone", "di": "scripts/sola_lettura.toml", "path": "plans/adr",
    "doc": _MD, "files": _MD, "bersagli": _MD, "modelli": _MD, "file": _MD, "percorsi": "Bestiario/mostri", "verifica_rimandi.percorsi": _MD, "verifica_talenti.percorsi": "Bestiario/mostri",
    "coerenza_campagna.percorsi": "08_La Battaglia Di Hammerfist/ARC08-FRONTI.yaml",
    "state": "campaign/templates/state-blank.yaml", "motore": "dnd35", "from-encounter": _MD, "master": _MD,
    "stati": None, "registro": None, "cartelle": None, "soglia": 1, "oggi": "2026-12-24",
    "piano": "plans/PIANO-RIPRESA-ORCHESTRATA.md", "manifest": None, "corredo": None, "casi": None, "comportamentale": None,
    "sola-forma": None, "confronta": None, "collaudo_mappe.files": None, "qualita_mappe.files": None, "verifica_mappe.files": None, "verifica_scheda.percorsi": None,
    "misura_box_telecomando.file": _MD,
}
#: Esempi che vanno cercati nel repo.
DAL_REPO = {
    "verifica_scheda.percorsi": "Bestiario/mostri/*-cr*.md",
    "collaudo_mappe.files": "0[0-9]_*/**/*MAPPE*.md", "qualita_mappe.files": "0[0-9]_*/**/*MAPPE*.md",
    "verifica_mappe.files": "0[0-9]_*/**/*MAPPE*.md",
    "cerca_scheda.file": "Bestiario/mostri/*.md", "stati": "scripts/schemas/esempi/*stato*scena*.json",
    "registro": "0[0-9]_*/**/*registro*px*.md",
    "extract_statblocks.file": "Bestiario/mostri/*-cr*.md", "cartelle": "campaign", "manifest": "*/**/*.booklet.json", "corredo": "*/**/*.corredo.json",
    "casi": "scripts/tests/**/*instradamento*.json", "comportamentale": "plans/**/*comportamentale*.json*",
    "registro_letture.sola-forma": "plans/**/*letture*.json*", "registro_letture.confronta": "plans/**/*letture*.json*",
}
#: Gli argomenti di cui il tool ha bisogno per partire, oltre a quelli obbligatori.
BASE = {"check_plans_discipline": {"base": "HEAD"}, "contenuti_nei_rami": {"base": "HEAD"},
        "controlla_marche": {"base": "HEAD"}, "cerca_scheda": {"cerca": "goblin"}, "memoria_custode": {"parole": "prosa"}, "stato_scena": {"check": True},
        "regola_consulta": {"capacita": "condizioni"}, "documentazione_allineata": {"debito": True},
        "coerenza_campagna": {"percorsi": "08_La Battaglia Di Hammerfist/ARC08-FRONTI.yaml"}}
#: Argomenti che ne vogliono un altro.
DIPENDE = {("suggest_encounter", "wild"): {"env": "forest"},
           **{("coerenza_campagna", k): {"cmd": "fatti"} for k in ("tattiche", "bestiario", "tutti", "limite")}}
#: Argomenti che si escludono: provando l'uno si toglie l'altro.
ALTERNATIVI = [{"cerca", "file"}, {"debito", "rispetto-a"}]
#: Uscite oltre 0 e 1 che il tool dà sul serio, e che non sono un errore d'uso.
USCITE = {"regola_consulta": (3,)}      # quel sistema non ha quella capacità


def _valore(tool: str, a: dict):
    chiave = e.mcp_key(a["name"])
    nome = a["name"].lstrip("-")
    if a["type"] == "bool":
        return chiave, True
    for k in (f"{tool}.{nome}", nome):
        if k in DAL_REPO:
            trovati = sorted(ROOT.glob(DAL_REPO[k]))
            if trovati:
                return chiave, str(trovati[0].relative_to(ROOT))
        if ESEMPI.get(k) is not None:
            return chiave, ESEMPI[k]
        if k in ESEMPI and k not in DAL_REPO:
            break
    return chiave, {"int": 1, "float": 1.0}.get(a["type"])


def chiamate() -> list[tuple[str, dict]]:
    """Ogni tool ammesso: la chiamata minima, poi una per ogni argomento e per ogni valore ammesso."""
    fuori = []
    for tool, voce in AMMESSI.items():
        per_nome = {a["name"].lstrip("-"): a for a in CATALOGO[tool]["args"]}
        base = {e.mcp_key(per_nome[n]["name"]): True for n in voce.get("richiesti", [])}
        scelte = {n: (per_nome[n]["choices"] if v == "*" else v) for n, v in voce.get("scelte", {}).items()}
        for n, valori in scelte.items():
            a = per_nome[n]
            if a.get("required") or a["type"] == "subcommand":
                base[e.mcp_key(a["name"])] = valori[0]
        for n, a in per_nome.items():
            if a.get("required") and e.mcp_key(a["name"]) not in base:
                k, v = _valore(tool, a)
                base[k] = v
        for n, v in BASE.get(tool, {}).items():
            base.setdefault(e.mcp_key(per_nome[n]["name"]), v)
        fuori.append((tool, dict(base)))

        def con(k, v):
            via = {k} | next((g for g in ALTERNATIVI if k in g), set())
            return {**{x: y for x, y in base.items() if x not in via}, k: v}
        for n in voce.get("argomenti", []):
            k, v = _valore(tool, per_nome[n])
            if base.get(k) != v:
                fuori.append((tool, con(k, v)))
        for n, valori in scelte.items():
            for v in valori:
                k = e.mcp_key(per_nome[n]["name"])
                if base.get(k) != v:
                    fuori.append((tool, {**base, k: v}))
    for tool, argomenti in fuori:
        for (t, k), serve in DIPENDE.items():
            if tool == t and k in argomenti:
                argomenti.update(serve)
        if tool == "coerenza_campagna" and argomenti.get("cmd") == "fatti":
            argomenti["percorsi"] = "08_La Battaglia Di Hammerfist"
    return fuori


def _foto(radice: Path) -> dict[str, tuple]:
    foto = {}
    for base, cartelle, files in os.walk(radice):
        cartelle[:] = [c for c in cartelle if c != "__pycache__"]
        for n in cartelle + files:
            p = os.path.join(base, n)
            s = os.lstat(p)
            foto[p] = (s.st_mode,) if n in cartelle else (s.st_mode, s.st_size, s.st_mtime_ns)
    return foto


@unittest.skipIf(os.name != "posix", "il gancio e la foto dei file sono provati su POSIX")
class TestVociAmmesse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory(prefix="rs-ammessi-")
        cls.addClassCleanup(tmp.cleanup)
        base = Path(tmp.name)
        cls.copia, cls.casa, cls.tmp, gancio = base / "repo", base / "home", base / "tmp", base / "gancio"
        for d in (cls.casa, cls.tmp, gancio):
            d.mkdir()
        (gancio / "sitecustomize.py").write_text(GANCIO, encoding="utf-8")
        cls.gancio = gancio
        git = ["git", "-c", "core.hooksPath=/dev/null"]
        subprocess.run([*git, "clone", "-q", "--shared", "--no-checkout", str(ROOT), str(cls.copia)], check=True)
        elenco = subprocess.run(["git", "ls-files", "-z", "-co", "--exclude-standard"], cwd=ROOT,
                                capture_output=True, check=True).stdout.decode().split("\0")
        for rel in filter(None, elenco):
            da, a = ROOT / rel, cls.copia / rel
            if da.is_file() or da.is_symlink():
                a.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(da, a, follow_symlinks=False)
        subprocess.run([*git, "reset", "-q"], cwd=cls.copia, check=True)
        subprocess.run([*git, "status"], cwd=cls.copia, check=True, capture_output=True)

    def gira(self, tool: str, argomenti: dict, n: int) -> tuple[int, str, list[str]]:
        t = e.controlla(CATALOGO, tool, argomenti, scrittura=False)
        with mock.patch.object(e, "ROOT", self.copia):
            argv = e.costruisci(t, argomenti)
        registro = self.tmp / f"audit-{n}.log"
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "GITHUB_", "PYTEST", "COV", "GH_"))}
        env.update(HOME=str(self.casa), TMPDIR=str(self.tmp), PYTHONPATH=str(self.gancio), RS_AUDIT=str(registro),
                   PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8", **e.AMBIENTE_SOLA_LETTURA)
        r = subprocess.run(argv, cwd=self.copia, env=env, capture_output=True, text=True,
                           stdin=subprocess.DEVNULL, timeout=600)
        righe = registro.read_text(encoding="utf-8").splitlines() if registro.exists() else []
        registro.unlink(missing_ok=True)
        return r.returncode, r.stdout[-400:] + r.stderr[-1500:], righe

    # Tre parti, non una: un criterio del piano ha 120 s (stato_compito.TIMEOUT_CRITERIO)
    # e l'elenco intero ne chiede di più.
    def parte(self, n: int):
        guasti = self.guasti(chiamate()[n::3])
        self.assertEqual(guasti, [], "\n" + "\n".join(guasti))

    def test_ogni_voce_non_lascia_traccia_parte_1(self):
        self.parte(0)

    def test_ogni_voce_non_lascia_traccia_parte_2(self):
        self.parte(1)

    def test_ogni_voce_non_lascia_traccia_parte_3(self):
        self.parte(2)

    def guasti(self, elenco: list) -> list[str]:
        """Ciò che non va nelle chiamate di `elenco`: errori d'uso, processi, rete, file cambiati."""
        prima_repo, prima_casa = _foto(self.copia), _foto(self.casa)
        with ThreadPoolExecutor(os.cpu_count() or 4) as p:
            esiti = list(p.map(lambda x: self.gira(x[1][0], x[1][1], x[0]), enumerate(elenco)))
        guasti = []
        for (tool, argomenti), (codice, uscita, righe) in zip(elenco, esiti):
            chi = f"{tool} {argomenti}"
            if codice not in (0, 1) + tuple(USCITE.get(tool, ())) or "Traceback (most recent" in uscita:
                guasti.append(f"{chi}: uscita {codice}\n{uscita[-600:]}")
            for riga in righe:
                if riga.startswith("PROC "):
                    cmd = json.loads(json.dumps(eval(riga[5:])))
                    nome = os.path.basename(cmd[0])
                    resto = [x for i, x in enumerate(cmd[1:], 1) if not x.startswith("-") and cmd[i - 1] not in ("-C", "-c")]
                    if nome == "git" and resto and resto[0] in GIT_LEGGE:
                        continue
                    if cmd[0] == sys.executable:
                        continue
                    guasti.append(f"{chi}: processo non previsto {cmd[:6]}")
                else:
                    guasti.append(f"{chi}: {riga}")
        for dove, prima in ((self.copia, prima_repo), (self.casa, prima_casa)):
            dopo = _foto(dove)
            cambiati = sorted(k for k in set(prima) | set(dopo) if prima.get(k) != dopo.get(k))
            if cambiati:
                guasti.append(f"file cambiati in {dove.name}: {cambiati[:20]}")
        return guasti


class TestLista(unittest.TestCase):
    """La lista dice cose che esistono, e il server nega tutto il resto."""

    def test_ogni_voce_nomina_tool_argomenti_e_valori_veri(self):
        for tool, voce in AMMESSI.items():
            self.assertIn(tool, CATALOGO)
            self.assertLessEqual(set(voce), {"argomenti", "scelte", "richiesti"}, tool)
            per_nome = {a["name"].lstrip("-"): a for a in CATALOGO[tool]["args"]}
            for n in voce.get("argomenti", []):
                self.assertFalse(per_nome[n].get("choices") or per_nome[n]["type"] == "subcommand",
                                 f"{tool}.{n}: un elenco chiuso va in «scelte»")
            for n, v in voce.get("scelte", {}).items():
                self.assertLessEqual(set() if v == "*" else set(v), set(per_nome[n]["choices"]), f"{tool}.{n}")
            self.assertLessEqual(set(voce.get("richiesti", [])), set(voce.get("argomenti", [])), tool)
            for n in voce.get("argomenti", []) + list(voce.get("scelte", {})):
                self.assertNotIn(n, ("url", "server", "languagetool", "repo", "dest", "token", "out", "o"),
                                 f"{tool}.{n}: un indirizzo, un repo o un'uscita")

    def test_tool_argomento_e_scelta_non_elencati_sono_negati(self):
        nuovo = {"id": "nuovo", "path": "scripts/x.py", "language": "python", "args": [], "side_effects": {}}
        casi = (({**CATALOGO, "nuovo": nuovo}, "nuovo", {}),
                (CATALOGO, "export_uvtt", {"file": _MD}),
                (CATALOGO, "validate_maps", {"inesistente_o_nuovo": True}),
                (CATALOGO, "collaudo_mappe", {"json": "x.json"}),
                (CATALOGO, "measure_tokens", {"tokenizer": "tiktoken"}),
                (CATALOGO, "coerenza_campagna", {"cmd": "tutto"}),
                (CATALOGO, "render_pg", {}))
        for catalogo, nome, argomenti in casi:
            with self.subTest(nome=nome, argomenti=argomenti):
                if "inesistente_o_nuovo" in argomenti:          # un argomento aggiunto al manifest domani
                    t = dict(catalogo[nome])
                    t["args"] = t["args"] + [{"name": "--inesistente_o_nuovo", "type": "bool"}]
                    catalogo = {**catalogo, nome: t}
                with self.assertRaisesRegex(e.Rifiuto, "allow-write"):
                    e.controlla(catalogo, nome, argomenti, scrittura=False)

    def test_con_la_scrittura_la_lista_non_conta(self):
        e.controlla(CATALOGO, "export_uvtt", {"file": _MD}, scrittura=True)

    def test_il_catalogo_in_sola_lettura_mostra_solo_cio_che_parte(self):
        import mcp_server
        elenco = mcp_server.Server(CATALOGO, scrittura=False).tools_list({})["tools"]
        self.assertEqual({d["name"] for d in elenco}, set(CATALOGO))        # S-5: elencati, non nascosti
        for d in elenco:
            if d["name"] not in AMMESSI:
                self.assertFalse(d["annotations"]["readOnlyHint"], d["name"])
                self.assertIn("non parte", d["description"], d["name"])
                continue
            voce = AMMESSI[d["name"]]
            ammessi = {e.mcp_key(n) for n in voce.get("argomenti", []) + list(voce.get("scelte", {}))}
            self.assertLessEqual(set(d["inputSchema"]["properties"]), ammessi, d["name"])
            self.assertTrue(d["annotations"]["readOnlyHint"], d["name"])
            self.assertFalse(d["annotations"]["openWorldHint"], d["name"])
        maps = {d["name"]: d for d in elenco}["coerenza_campagna"]
        self.assertEqual(maps["inputSchema"]["properties"]["cmd"]["enum"], ["fronti", "fatti"])

    def test_con_la_scrittura_readonly_solo_per_chi_e_ammesso_intero(self):
        import mcp_server
        elenco = {d["name"]: d["annotations"]["readOnlyHint"]
                  for d in mcp_server.Server(CATALOGO, scrittura=True).tools_list({})["tools"]}
        self.assertEqual(len(elenco), len(CATALOGO))
        self.assertTrue(elenco["leggi_stato"])
        for nome in ("export_uvtt", "collaudo_mappe", "render_pg", "state_apply"):
            self.assertFalse(elenco[nome], nome)

    def test_la_tilde_non_passa_nemmeno_con_la_scrittura(self):
        for percorso in ("~", "~/x", "./~/x", "x/../~/x", str(ROOT / "~" / "x"), "~root/x"):
            with self.subTest(percorso):
                with self.assertRaisesRegex(e.Rifiuto, "~"):
                    e.costruisci(CATALOGO["lessico_regole"], {"cache": percorso, "comando": "indice"})
        e.costruisci(CATALOGO["lessico_regole"], {"cache": "docs/a~b", "comando": "indice"})


if __name__ == "__main__":
    unittest.main()
