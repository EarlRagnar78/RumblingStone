import fitz,re,json,sys,warnings
warnings.filterwarnings("ignore")
def cols(path):
    d=fitz.open(path); out=[]
    for pn,p in enumerate(d):
        rows={}
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines",[]):
                t="".join(s["text"] for s in l["spans"]).strip()
                if not t: continue
                x=l["bbox"][0]; y=round(l["bbox"][1]); 
                if y<50: pass
                c=0 if x<300 else 1
                rows.setdefault((c,y),[]).append((x,t))
        for c in (0,1):
            ys=sorted(y for (cc,y) in rows if cc==c and 50<y<800)
            L=[]
            for y in ys:
                t=" ".join(t for x,t in sorted(rows[(c,y)]))
                m=re.search(r"p(\d+)w(\d+)",t)
                if m: L.append((int(m.group(1)),int(m.group(2)),t,y))
            out.append((pn+1,c,L))
    return out
def truth(path):
    C=cols(path); o=[];v=[]
    for i in range(len(C)-1):
        a=C[i][2]; b=C[i+1][2]
        if not a or not b: continue
        pa=a[-1][0]; 
        if b[0][0]!=pa: continue
        # orfana: ultima riga di A e' la prima del par (w0 in riga)
        # conta righe di pa in A e in B
        na=sum(1 for r in a[-4:] if r[0]==pa); 
        na=0
        for r in reversed(a):
            if r[0]==pa: na+=1
            else: break
        nb=0
        for r in b:
            if r[0]==pa: nb+=1
            else: break
        if na==1 and (a[-1][1]==0 or re.search(r"p%dw0\b|p%dw0x"%(pa,pa),a[-1][2])): o.append((C[i][0],C[i][1]))
        if nb==1: v.append((C[i+1][0],C[i+1][1]))
    return o,v
if __name__=="__main__":
    for tag in ("def","zero"):
        to=tv=0
        for s in range(4):
            o,v=truth(f"sint/s{s}-{tag}.pdf"); to+=len(o); tv+=len(v)
        print(tag,"orfane vere",to,"vedove vere",tv)
