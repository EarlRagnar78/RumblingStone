"""Tutte le coppie dei quattro pregen scelti (Yrsa, Harbek, Nala, Dara) nei due duelli.

Colonne: almeno un morto con 0, 1, 2 diamanti; generali battuti o in fuga. Yrsa
conta fra i morti come gli altri (vedi morti.py).
"""
import sys, itertools
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import morti as m
m.YRSA_MUORE = "--yrsa-salva" not in sys.argv
P=["Yrsa","Harbek","Nala","Dara"]; N=20000
pairs=[list(c) for c in itertools.combinations(P,2)]
res=[]
for a in pairs:
    for b in pairs:
        r=m.assedio(a,b,N)
        res.append((r[0][0],r[1][0],r[2][0],r['tutti e due i generali battuti o in fuga %'],'+'.join(a),'+'.join(b)))
res.sort()
for x in res: print(x)
import statistics as st
for name,f in (("tutte",lambda x:True),("con Yrsa in entrambi",lambda x:"Yrsa" in x[4] and "Yrsa" in x[5]),("Yrsa in entrambi, tutti e quattro giocano",lambda x:"Yrsa" in x[4] and "Yrsa" in x[5] and x[4]!=x[5]),("ognuno un duello (coppie complementari)",lambda x:not set(x[4].split('+'))&set(x[5].split('+')))):
    s=[x for x in res if f(x)]
    print(name,len(s),[ (min(x[i] for x in s),round(st.mean(x[i] for x in s),1),max(x[i] for x in s)) for i in range(4)])
