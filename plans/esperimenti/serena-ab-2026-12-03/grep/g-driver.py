#!/usr/bin/env python3
"""Pilota la prova «parti da grep»: 5 ripetizioni x 4 compiti x 2 bracci, ordine alternato.

python3 g-driver.py --repo RADICE --worktrees DIR --out DIR_GREZZI

DIR contiene due worktree dello stesso commit, g-A e g-G.
Ogni 8 run controlla il contatore dei token e si ferma se esce dal gradino 0.
"""
import argparse, subprocess, sys
from pathlib import Path
ap=argparse.ArgumentParser()
ap.add_argument("--repo",required=True,help="radice del repo (per scripts/contatore_token.py)")
ap.add_argument("--worktrees",required=True); ap.add_argument("--out",required=True)
ap.add_argument("--ripetizioni",type=int,default=5)
a=ap.parse_args()
RUN=Path(__file__).with_name("g-run.py"); out=Path(a.out); out.mkdir(parents=True,exist_ok=True)
n=0
for rep in range(1,a.ripetizioni+1):
    for task in ["T1","T2","T3","T4"]:
        arms=["A","G"] if (rep+int(task[1]))%2==0 else ["G","A"]
        for arm in arms:
            r=subprocess.run([sys.executable,str(RUN),arm,task,str(rep),f"{a.worktrees}/g-{arm}","--out",str(out)],
                             capture_output=True,text=True,cwd=a.repo)
            print(r.stdout.strip() or r.stderr[-300:],flush=True); n+=1
            with open(out/"risultati.jsonl","a") as f: f.write(r.stdout)
        if n%8==0:
            subprocess.run([sys.executable,"scripts/contatore_token.py","sonda"],capture_output=True,text=True,cwd=a.repo)
            v=subprocess.run([sys.executable,"scripts/contatore_token.py","gradino"],capture_output=True,text=True,cwd=a.repo).stdout.strip().splitlines()[-1]
            print("GRADINO",v,flush=True)
            if not v.startswith("gradino 0"): print("STOP: soglia superata",flush=True); sys.exit(3)
