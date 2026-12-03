#!/usr/bin/env python3
"""Prova «parti da grep»: due bracci senza Serena (A controllo, G con una frase nel prompt di sistema).

Una sola esecuzione: python3 g-run.py BRACCIO COMPITO RIPETIZIONE WORKTREE --out DIR
Il worktree va portato allo stesso commit per entrambi i bracci. Lo lancia g-driver.py."""
import argparse, json, re, subprocess, sys, time, ast
from pathlib import Path
FRASE=("Per il codice: cerca con Grep il nome del simbolo e leggi solo l'intervallo di righe che serve "
       "(Read con offset e limit); non leggere interi file.")
TASKS={
 "T1":"In scripts/ chi chiama la funzione `leggi_context` definita in scripts/misura_contesto.py? Rispondi con file e numeri di riga. Non modificare nulla.",
 "T2":"In scripts/misura_contesto.py aggiungi alla funzione `avvio` un parametro opzionale `timeout: int | None = None` che, se dato, sostituisce TIMEOUT nella chiamata a subprocess.run. Non toccare altro e non lanciare i test.",
 "T3":"Il test `test_aggiorna_tetto_abbassa_e_non_alza_senza_forza` in scripts/tests/test_misura_contesto.py fallisce. Trova la causa nel codice e correggila nel codice, non nel test. Puoi lanciare `python3 -m pytest scripts/tests/test_misura_contesto.py -q`.",
 "T4":"Rinomina la funzione `doppie` di scripts/misura_contesto.py in `skill_doppie` e aggiorna tutti i punti del repo che la usano (codice e test). Non lanciare i test.",
}
def sh(c,cwd): return subprocess.run(c,shell=True,cwd=cwd,capture_output=True,text=True).stdout
def verifica(task,wt,risposta):
    if task=="T1":
        return bool(re.search(r"misura_contesto\.py",risposta) and re.search(r"test_misura_contesto|\b\d{2,3}\b",risposta))
    src=open(f"{wt}/scripts/misura_contesto.py").read()
    if task=="T2":
        try: t=ast.parse(src)
        except SyntaxError: return False
        f=[n for n in ast.walk(t) if isinstance(n,ast.FunctionDef) and n.name=="avvio"]
        return bool(f and "timeout" in [a.arg for a in f[0].args.args+f[0].args.kwonlyargs])
    if task=="T3":
        return subprocess.run("python3 -m pytest scripts/tests/test_misura_contesto.py -q",shell=True,cwd=wt,capture_output=True).returncode==0
    if task=="T4":
        resto=sh(r"grep -rnE '(^|[^_a-z])doppie\(|def doppie|\.doppie\b|import .*\bdoppie\b' scripts --include=*.py | grep -v 'derive_statblocks\|test_resa_mappe'",wt)
        return "def skill_doppie(" in src and resto.strip()==""
ap=argparse.ArgumentParser()
ap.add_argument("arm",choices=["A","G"]); ap.add_argument("task",choices=sorted(TASKS))
ap.add_argument("rep"); ap.add_argument("wt",help="worktree del braccio (viene ripulito a ogni run)")
ap.add_argument("--out",required=True,help="cartella dei jsonl grezzi")
ap.add_argument("--patch",default=str(Path(__file__).with_name("bug-T3.patch")),help="bug seminato per T3")
a=ap.parse_args()
arm,task,rep,wt=a.arm,a.task,a.rep,a.wt
OUT=Path(a.out); OUT.mkdir(parents=True,exist_ok=True)
subprocess.run("git checkout -q . && git clean -fdq",shell=True,cwd=wt)
if task=="T3": subprocess.run(["git","apply",a.patch],cwd=wt,check=True)
cmd=["claude","-p",TASKS[task],"--model","sonnet","--output-format","stream-json","--verbose",
     "--permission-mode","acceptEdits","--allowedTools","Read","Grep","Glob","Edit","Bash(python3:*)"]
if arm=="G": cmd+=["--append-system-prompt",FRASE]
t0=time.time()
r=subprocess.run(cmd,cwd=wt,capture_output=True,text=True,timeout=900)
open(OUT/f"{arm}-{task}-{rep}.jsonl","w").write(r.stdout)
res=None;tools={};testo=""
for l in r.stdout.splitlines():
    try:e=json.loads(l)
    except:continue
    if e.get("type")=="result":res=e
    if e.get("type")=="assistant":
        for c in e["message"].get("content",[]):
            if c.get("type")=="tool_use": tools[c["name"]]=tools.get(c["name"],0)+1
risposta=(res or {}).get("result","") or ""
u=(res or {}).get("usage",{})
s=u.get("cache_read_input_tokens",0)+u.get("cache_creation_input_tokens",0)+u.get("output_tokens",0)
print(json.dumps({"arm":arm,"task":task,"rep":rep,"turns":(res or {}).get("num_turns"),"somma":s,"usd":(res or {}).get("total_cost_usd"),"ok":verifica(task,wt,risposta),"tools":tools,"sec":round(time.time()-t0)}))
