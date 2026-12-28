import re,glob,statistics as st,collections,random
fs=sorted(glob.glob('07_*/ARC07-DEF-*.md')+glob.glob('08_*/ARC08-DEF-*.md'))
PIL=r'(Salvatore|LotR|Tolkien|Casa di Davide|Andor|GoT|Game of Thrones|Mercer|BG3)'
d=collections.defaultdict(list); nbox=0
for f in fs:
    t=open(f).read()
    for m in re.finditer(r'(?:^> ?.*\n)+',t,re.M):
        b=re.sub(r'^> ?','',m.group(0),flags=re.M).replace('\n',' ')
        if 'ead-aloud' not in b[:200]: continue
        nbox+=1
        h=re.search(PIL+r'[^)]{0,24}lead',b[:300])
        if not h: continue
        body=re.sub(r'^\s*\*\*.*?\*\*','',b); body=re.sub(r'[*_]','',body).strip()
        fr=[len(re.findall(r"\w+",s)) for s in re.split(r'(?<=[.!?…])\s+',body) if re.search(r'\w',s)]
        if len(fr)<3: continue
        p={'Tolkien':'LotR','Game of Thrones':'GoT'}.get(h[1],h[1])
        d[p].append((st.mean(fr),st.pstdev(fr)/st.mean(fr),sum(fr)))
print('box',nbox)
for p,v in sorted(d.items(),key=lambda x:-len(x[1])):
    print(f"{p:16} n={len(v):3} parole/frase={st.mean(x[0] for x in v):5.1f} varietà={st.mean(x[1] for x in v):.2f} parole={st.mean(x[2] for x in v):.0f}")
allm=[x[0] for v in d.values() for x in v]; M=st.mean(allm)
tot=sum((x-M)**2 for x in allm); bt=sum(len(v)*(st.mean(x[0] for x in v)-M)**2 for v in d.values())
random.seed(1); c=0
for _ in range(5000):
    s=allm[:]; random.shuffle(s); i=b=0
    for v in d.values(): b+=len(v)*(st.mean(s[i:i+len(v)])-M)**2; i+=len(v)
    c+=b>=bt
print('n',len(allm),'eta2',round(bt/tot,3),'p',c/5000)
