import os, re, json, warnings, sys
warnings.filterwarnings("ignore")
os.environ["WO_FONT"]="Libertinus"
from vedove_orfane import analyse
import wo_geo
tot=dict()
for tag in ("def","zero"):
    T=dict(coppie=0,or_vero=0,ve_vero=0,or_tr=0,ve_tr=0,or_ok=0,ve_ok=0,saltate=0)
    for seed in range(4):
        f=f"sint/s{seed}-{tag}.pdf"
        d,cols,sk,st=analyse(f); T["saltate"]+=len(sk)
        r=wo_geo.run(f)
        det_o={(x["pagina"],x["col"]) for x in r["orfane"]}
        det_v={(x["pagina"],x["col"]) for x in r["vedove"]}
        # verita'
        for i,A in enumerate(cols):
            j=wo_geo.flow_next(i,cols)
            if j is None: continue
            B=cols[j]
            if not A["items"] or not B["items"]: continue
            pid=lambda e: int(re.match(r"p(\d+)w",e["text"].split()[0]).group(1)) if re.match(r"p(\d+)w",e["text"].split()[0]) else None
            la=A["items"][-1]; b0=B["items"][0]; b1=B["items"][1] if len(B["items"])>1 else None
            pa=pid(la); pb=pid(b0)
            if pa is None or pb is None: continue
            # il primo token della riga e' il primo parola del paragrafo? w0
            starts_a = la["text"].split()[0].startswith(f"p{pa}w0") 
            if pa==pb:
                T["coppie"]+=1
                is_or = starts_a
                is_ve = (b1 is None) or (pid(b1)!=pb)
                if is_or:
                    T["or_vero"]+=1; T["or_ok"]+= (A["page"],A["col"]) in det_o
                if is_ve:
                    T["ve_vero"]+=1; T["ve_ok"]+= (B["page"],B["col"]) in det_v
        T["or_tr"]+=len(det_o); T["ve_tr"]+=len(det_v)
    tot[tag]=T
print(json.dumps(tot,indent=1))
