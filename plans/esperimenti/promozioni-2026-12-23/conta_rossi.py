#!/usr/bin/env python3
"""Conta i rossi dei passi non bloccanti nei log scaricati da scarica_log.sh.
Uso: python3 -I conta_rossi.py DIR  (DIR contiene jobs.tsv e logs/)."""
import collections, glob, os, re, sys

base = sys.argv[1]
jobs = {r.split("\t")[0]: r.rstrip("\n").split("\t") for r in open(os.path.join(base, "jobs.tsv"))}
ansi = re.compile(r"\x1b\[[0-9;]*m")
corse, rossi = collections.Counter(), collections.defaultdict(list)
for f in glob.glob(os.path.join(base, "logs", "*.txt")):
    job = jobs[os.path.basename(f)[:-4]]
    cmd, testa = None, []
    for riga in open(f, errors="replace"):
        ts, _, x = riga.partition(" ")
        x = ansi.sub("", x.rstrip("\n"))
        if x.startswith("##[group]Run "):
            cmd, testa = x[13:], []
            if not cmd.startswith("set -o pipefail"):
                corse[(job[2], cmd)] += 1
            continue
        if cmd and cmd.startswith("set -o pipefail") and len(testa) < 40 and not x.startswith("##[error]"):
            testa.append(x)
            m = re.search(r"python \S*?(misura_\w+\.py|lessico_regole\.py|copertura_ci\.py)", x)
            if m and not any(t.startswith("=") for t in testa):
                # il primo misura_*: nel passo del fregio è misura_fregio, non l'export
                testa.append("=" + m.group(1))
                corse[(job[2], m.group(1))] += 1
        if x.startswith("##[error]Process completed") and cmd:
            nome = next((t[1:] for t in testa if t.startswith("=")), cmd) if cmd.startswith("set -o") else cmd
            # un blocco pipefail senza script riconosciuto resta sotto il suo comando: non sparisce
            rossi[(job[2], nome)].append(ts[:10])
for k in sorted(corse, key=lambda k: -len(rossi[k])):
    d = rossi[k]
    print(corse[k], len(d), k[0], "|", k[1][:90], "|", f"{min(d)}..{max(d)}" if d else "")
