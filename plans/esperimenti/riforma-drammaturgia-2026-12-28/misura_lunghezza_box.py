import sys,re,glob,math,collections,statistics as s
sys.dont_write_bytecode=True
sys.path[:0]=['scripts','plans/esperimenti/giudice-prosa-2026-12-05/strumenti']
from costruisci_set import costruisci
from pathlib import Path
import misura_craft as m
w=lambda t:len(re.findall(r"[\wàèéìòù]+",t))
def wil(k,n):
    if not n:return '-'
    p=k/n;z=1.96;d=1+z*z/n;c=(p+z*z/2/n)/d;h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/d
    return f"{k}/{n} = {p:.0%} [{c-h:.0%}-{c+h:.0%}]"
C=costruisci(); print(len(C))
def st(name,L):
    k=n=0
    for c in L:
        a,b=w(c['x']),w(c['y'])
        if abs(a-b)/max(a,b)<.10: continue
        n+=1; k+=(('x' if a>b else 'y')==c['umano'])
    print(name,'coppie',len(L),'| diff>=10%: vince la piu lunga',wil(k,n))
st('tutte',C)
for q in('qualita','ritmo'): st(q,[c for c in C if c['sottoinsieme']==q])
for f in sorted({c['fonte'] for c in C}): st('  '+f,[c for c in C if c['fonte']==f])
for lo,hi in((0,60),(60,100),(100,140),(140,999)):
    st(f'max parole {lo}-{hi}',[c for c in C if lo<=max(w(c['x']),w(c['y']))<hi])
print('max parole nel set',sorted((max(w(c['x']),w(c['y'])) for c in C),reverse=True)[:12])
t=collections.Counter()
for c in C:
    a,b=w(c['x']),w(c['y'])
    if abs(a-b)/max(a,b)<.10: continue
    l,q=(c['x'],c['y']) if a>b else (c['y'],c['x'])
    d=m.dettagli_sensoriali(l)-m.dettagli_sensoriali(q)
    t['lunga con piu sensi' if d>0 else 'lunga con sensi pari o meno', 'vince' if ('x' if a>b else 'y')==c['umano'] else 'perde']+=1
print(dict(t))
print('--- aperture'); tot=[]
for f in sorted(glob.glob('0*/homebrew/**/apertura-*.md',recursive=True)):
    for b in m.box_read_aloud(Path(f).read_text()):
        c=m.corpo_del_box(b);n=w(c);tot.append((n,len(b)))
        print(Path(f).name,'righe',len(b),'parole',n,'car',len(c),'sec140',round(n/140*60),'sens',m.dettagli_sensoriali(c))
print('parole/riga',sum(a for a,_ in tot)/sum(b for _,b in tot),'media parole',s.mean(a for a,_ in tot))
print('--- DEF')
for f in sorted(glob.glob('0[78]*/ARC0*-DEF-*.md')):
    B=m.box_read_aloud(Path(f).read_text()); p=[w(m.corpo_del_box(b)) for b in B]
    print(Path(f).name[:12],len(p),'mediana',s.median(p),'max',max(p),'righe max',max(map(len,B)))
