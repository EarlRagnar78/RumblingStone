#!/usr/bin/env python3
"""
gate_locale.py — i gate del job `validate` della CI, eseguiti sulla macchina.

Legge `.github/workflows/ci.yml` ed esegue, nell'ordine, i passi `run:` del job
`validate` con `bash -eo pipefail`, come fa GitHub. L'elenco non è scritto qui:
un gate nuovo in CI entra da solo.

Prima di questo script i gate si rilanciavano a mano, da una lista copiata che
restava indietro rispetto alla CI. Così un push poteva tornare rosso per un gate
che in locale nessuno aveva fatto girare.

Cosa salta, e lo dice:
- i passi che installano (`pip install`, `apt-get`, `curl`, `npm`): la macchina
  è già pronta, o lo dice `dm.py doctor`;
- i passi con espressioni `${{ … }}` diverse da `github.base_ref`, che qui non
  hanno valore;
- con `--rapido`, il corridore dei test (`pytest`).

Un passo con `continue-on-error` che fallisce è un avviso, non un errore. Lo è
anche un passo che fallisce nominando uno strumento che in CI c'è (lo porta un
passo «Install X» saltato qui, come typst, o il runner lo ha già, come
shellcheck), se sulla macchina manca.

    python3 scripts/gate_locale.py              # tutto il job validate
    python3 scripts/gate_locale.py --rapido     # senza il corridore dei test
    python3 scripts/gate_locale.py --pre-push   # quello che lancia il hook pre-push
    python3 scripts/gate_locale.py --elenco     # cosa farebbe, senza eseguire
    python3 scripts/gate_locale.py --solo misura_resa --solo validate_maps

`python` nei passi è il Python che esegue questo script: lanciato dal `.venv`,
usa il `.venv`.

Exit: 0 tutti i gate bloccanti verdi · 1 almeno uno rosso · 2 ci.yml illeggibile.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CI = REPO / ".github" / "workflows" / "ci.yml"
JOB = "validate"
INSTALLA = re.compile(r"\b(pip install|apt-get|apt install|curl |wget |npm (ci|install))")
ESPRESSIONE = re.compile(r"\$\{\{\s*([^}]*?)\s*\}\}")
TEST = re.compile(r"\b(unittest discover|pytest)\b")

# I gate bloccanti che --pre-push lascia alla CI perché lenti: nome del passo in
# ci.yml → (secondi misurati sulla macchina dei thread il 2026-11-19, che cosa fa).
# Sotto i 15 secondi un gate resta nel hook (ADR-0143).
LENTI: dict[str, tuple[int, str]] = {
    "Resa delle mappe — nessuna misura peggiora (misura_resa)": (56, "rende tutte le mappe"),
    "Edizione da stampa — i volumi compilano DAVVERO (ADR-0020)": (32, "compila i volumi con typst"),
    "Il corredo della serata (pezzi, doppioni, box, e i suoi PDF misurati)": (17, "compila e misura i PDF della serata"),
}


def ramo(v: str) -> str:
    """Un nome di ramo, non un pezzo di comando."""
    if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9._/-]*", v) or ".." in v:
        raise argparse.ArgumentTypeError(f"«{v}» non è un nome di ramo")
    return v


def passi(ci: Path = CI, base: str = "main") -> list[dict]:
    """I passi `run:` del job, ognuno con il suo esito previsto: esegui o salta, e perché."""
    import yaml
    dati = yaml.safe_load(ci.read_text(encoding="utf-8"))
    out = []
    for i, p in enumerate(dati["jobs"][JOB].get("steps", []), 1):
        if "run" not in p:
            continue
        nome = p.get("name") or p["run"].strip().splitlines()[0]
        # il ramo arriva al passo da variabile d'ambiente, mai incollato nel testo che bash esegue
        run = p["run"].replace("${{ github.base_ref }}", "${GITHUB_BASE_REF}")
        voce = {"n": i, "nome": nome, "run": run, "avviso": bool(p.get("continue-on-error")),
                "salta": None, "env": {"GITHUB_BASE_REF": base}}
        altre = ESPRESSIONE.findall(run)
        if INSTALLA.search(run):
            voce["salta"] = "installa"
        elif altre:
            voce["salta"] = f"espressione ${{{{ {altre[0]} }}}}"
        elif p.get("if") and "pull_request" not in str(p["if"]):
            # una condizione sulla PR vale anche qui: si confronta col ramo --base
            voce["salta"] = f"condizione «{p['if']}»"
        out.append(voce)
    return out


#: Strumenti che il runner di GitHub ha già, senza un passo «Install X» in ci.yml.
DEL_RUNNER = ("shellcheck",)


def mancanti(elenco: list[dict]) -> set[str]:
    """Gli strumenti che in CI ci sono (un passo saltato «Install X», o DEL_RUNNER)
    e qui no: un passo che poi fallisce nominandoli non è un rosso del codice."""
    import shutil
    out = {s for s in DEL_RUNNER if shutil.which(s) is None}
    for v in elenco:
        m = re.match(r"install\s+(\w[\w-]*)", v["nome"], re.I)
        if v["salta"] == "installa" and m and m.group(1).lower() != "dependencies":
            if shutil.which(m.group(1).lower()) is None:
                out.add(m.group(1).lower())
    return out


def filtra(elenco: list[dict], rapido: bool = False, solo: list[str] | None = None,
           pre_push: bool = False, lenti: dict[str, tuple[int, str]] | None = None) -> None:
    """Segna in ogni passo se e perché si salta. --pre-push vale --rapido più
    niente passi non bloccanti (non fanno rossa la CI) né lenti (LENTI)."""
    lenti = LENTI if lenti is None else lenti
    rapido = rapido or pre_push
    for v in elenco:
        if v["salta"]:
            continue
        if rapido and TEST.search(v["run"]):
            v["salta"] = "--rapido"
        elif pre_push and v["avviso"]:
            v["salta"] = "--pre-push: non bloccante"
        elif pre_push and v["nome"] in lenti:
            sec, cosa = lenti[v["nome"]]
            v["salta"] = f"--pre-push: lento ({sec} s, {cosa})"
        elif solo and not any(s in v["nome"] or s in v["run"] for s in solo):
            v["salta"] = "--solo"


def esegui(voce: dict, env: dict) -> tuple[int, str, float]:
    t = time.monotonic()
    r = subprocess.run(["bash", "-eo", "pipefail", "-c", voce["run"]], cwd=REPO, env={**env, **voce.get("env", {})},
                       capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip(), time.monotonic() - t


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--rapido", action="store_true", help="salta il corridore dei test (pytest)")
    ap.add_argument("--pre-push", action="store_true",
                    help="come --rapido, senza i passi non bloccanti né quelli lenti di LENTI: è il hook pre-push")
    ap.add_argument("--elenco", action="store_true", help="elenca i passi e cosa ne farebbe, senza eseguire")
    ap.add_argument("--solo", action="append", default=[], metavar="TESTO",
                    help="esegue solo i passi il cui nome o comando contiene TESTO (ripetibile)")
    ap.add_argument("--base", default="main", type=ramo, help="il ramo per i gate che confrontano (default: main)")
    args = ap.parse_args(argv)
    try:
        elenco = passi(base=args.base)
    except (OSError, KeyError, ImportError) as e:
        print(f"✗ gate_locale: ci.yml illeggibile ({e})", file=sys.stderr)
        return 2
    filtra(elenco, rapido=args.rapido, solo=args.solo, pre_push=args.pre_push)
    if args.elenco:
        for v in elenco:
            stato = f"salta ({v['salta']})" if v["salta"] else ("avviso" if v["avviso"] else "gate")
            print(f"{v['n']:3} {stato:24} {v['nome']}")
        return 0

    env = dict(os.environ)
    env["PATH"] = f"{Path(sys.executable).parent}{os.pathsep}{env.get('PATH', '')}"
    # Le variabili che il runner di GitHub dà a ogni passo. Senza, un passo che
    # scrive in "$RUNNER_TEMP/x" scrive in "/x" e fallisce per i permessi: il
    # 2026-10-09, sulla macchina del DM, il piano di scena 3D.
    import tempfile
    temp = tempfile.mkdtemp(prefix="gate-locale-")
    env.setdefault("RUNNER_TEMP", temp)
    env.setdefault("GITHUB_WORKSPACE", str(REPO))
    env.setdefault("PYTHONIOENCODING", "utf-8")
    rossi, avvisi, fatti = [], [], 0
    assenti = mancanti(elenco)
    for v in elenco:
        if v["salta"]:
            if v["salta"] != "--solo":
                print(f"○ {v['nome']} — saltato: {v['salta']}")
            continue
        rc, testo, sec = esegui(v, env)
        fatti += 1
        if rc == 0:
            print(f"✓ {v['nome']} ({sec:.0f} s)")
            continue
        # uno strumento del runner scusa solo il passo che lo lancia, non chi lo nomina
        colpa = [s for s in assenti if s in testo.lower() and (s not in DEL_RUNNER or s in v["run"])]
        avviso = v["avviso"] or bool(colpa)
        segno = "⚠" if avviso else "✗"
        nota = f" — manca {', '.join(colpa)}, che in CI c'è" if colpa else ""
        print(f"{segno} {v['nome']} — uscita {rc} ({sec:.0f} s){nota}")
        for riga in testo.splitlines()[-8:]:
            print(f"    {riga}")
        (avvisi if avviso else rossi).append(v["nome"])
    print(f"\n{fatti} passi eseguiti · {len(rossi)} rossi · {len(avvisi)} avvisi")
    return 1 if rossi else 0


if __name__ == "__main__":
    sys.exit(main())
