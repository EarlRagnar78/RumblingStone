"""Prova a tavolino della scaramuccia al ponte (ARC08-05, ARC08-06), regole di ARC08-18.
pol = quota di scelte ragionevoli, il resto a caso. Uso: python3 scaramuccia.py
Quattro round, soglia 18, niente tacche, comincia col gesto INIZIO (CFG). CINQUE e' la
versione di prima: cinque round, soglia 22, tacche, sacco al round 5, inizio a scelta.
Chi va all'urgenza (round 3) o coglie un'occasione (paiolo al 4) lo
scelgono i giocatori fra tutti e quattro: la coppia di chi va perde il gesto, quindi
qui si toglie un gesto. Paiolo: 2 PFU a un reparto, che in quel round non attacca.
Sacco: 2 PFU a un reparto, senza tiro. cfg 'semplice' (2026-12-24, fogli riscritti per chi
non ha mai giocato): via Copertura, preghiera e velocita' (doppioni del canto); il gatto di Dara e' gia' nei
numeri, il potere divino di Harbek non c'e'; posti fissi sul ponte (Veterani a sinistra, Balestrieri a
destra); basta un cerchio di Mazzieri, perche' due cerchi caduti sono gia' 18; il DM dimezza un
incantesimo con 17 o piu'; niente urgenza, paiolo e carica (tenuti per la battaglia media). cfg 'paiolo'/'sacco' = 'si', 'no' o assente (si sceglie)."""
import random
rosso=lambda m:0 if m<0 else 1 if m<5 else 2 if m<10 else 3
bianco=lambda m:0 if m<=0 else 1 if m<=5 else 2 if m<=10 else 3
NANI={"vet":(10,21,11),"bal":(9,18,9)}
B={"Yrsa":23,"Dara":20,"Nala":14,"Harbek":13}
def gioca(rng,cfg,pol,inizio=None,det=None):
    """pol = probabilita' che una scelta sia presa bene (il resto a caso)"""
    d=lambda n:rng.randint(1,n)
    U={k:[a,b,cfg.get('pfu',{}).get(k,c)] for k,(a,b,c) in NANI.items()}
    coda=[list(cfg['tipi'][t]) for t in cfg['coda']]; campo=[]
    mor=1;tac=0;tot=0;sog=cfg['rotta'];gatto=0;aiuto=0;fer=set();
    inizio=inizio or (rng.choice(["Yrsa","Harbek"]),rng.choice(["Dara","Nala"]))
    altro={"Yrsa":"Harbek","Harbek":"Yrsa","Dara":"Nala","Nala":"Dara"}
    sp=[22,21]
    for r in range(1,cfg.get('round',5)+1):
        if cfg.get('semplice'): campo=[e if e[2]>0 else coda.pop(0) if coda else e for e in campo]  # posti fissi: chi entra prende il posto vuoto
        else: campo=[e for e in campo if e[2]>0]
        while len(campo)<2 and coda: campo.append(coda.pop(0))
        if not campo: return 1,'svuotato',r,tac,U
        car=r in cfg['carica']; dAU=2 if car else 0; dDU=-2 if car else 0
        ges=list(inizio) if r%2 else [altro[x] for x in inizio]
        gui={"vet":altro[ges[0]],"bal":altro[ges[1]]}
        if U['vet'][2]<=0: ges.append(gui['vet'])
        if U['bal'][2]<=0: ges.append(gui['bal'])
        m=max(-2,min(2,mor)); dm=0; tol=0
        bene=lambda:rng.random()<pol
        if r==3 and not cfg.get('semplice'):
            va={'si':True,'no':False}.get(cfg.get('va'),bene() or rng.random()<.5)
            if va:
                x=min(ges,key=lambda h:B[h]) if bene() else rng.choice(ges); ges.remove(x)
            else: sog+=cfg['urg']
        # le occasioni dei round 4 e 5: al posto di un gesto, senza tiro
        occ=cfg.get('occ',{4:'paiolo',5:'sacco'}).get(r); presa=False
        if occ and ges:
            debole=min(ges,key=lambda h:B[h])
            if bene():
                if occ=='paiolo': conviene=any(0<U[k][2]<=3 for k in U) or debole=='Nala' or (debole=='Harbek' and not sp)
                else: conviene=sog-tot<=2 or debole=='Nala' or (debole=='Harbek' and not sp)
            else: conviene=rng.random()<1/3
            presa={'si':True,'no':False}.get(cfg.get(occ),conviene)
            if presa: ges.remove(debole if bene() else rng.choice(ges))
        # ordini
        ordi={}
        vivi=[k for k in U if U[k][2]>0]
        for k in vivi:
            if bene(): ordi[k]='T' if U[k][2]<=(3 if k=='vet' else 3) and r>1 else 'C'
            else: ordi[k]=rng.choice(['T','C','K']+(['F'] if k=='bal' and not cfg.get('semplice') else []))
        com=0; 
        def bersaglio():
            v=[e for e in campo if e[2]>0]
            if not v: return None
            return min(v,key=lambda e:e[2]) if bene() else rng.choice(v)
        def togli(e,n):
            nonlocal tol
            n=min(n,e[2]); e[2]-=n; tol+=n
        scelte=[]
        for h in ges:
            if h=='Nala': op=['canto','comb','com'] if not aiuto else ['comb','com']; g=op[0] if bene() else rng.choice(op)
            elif h=='Harbek': op=(['area'] if sp else [])+['comb','com']+([] if aiuto or cfg.get('semplice') else ['canto']); g=op[0] if bene() else rng.choice(op)
            else: g='comb' if bene() else rng.choice(['comb','com'])
            if g=='com': com=2
            if g=='canto': aiuto=1
            scelte.append((h,g))
        fermo=None
        # ogni reparto affronta un nemico diverso (ARC08-18 par. 2): il migliore a difendersi prende il piu' forte
        fronte=sorted(campo,key=lambda e:-e[0]); fila=sorted(vivi,key=lambda k:-(U[k][1]+(6 if k=='vet' and ordi[k]=='T' else 4 if ordi[k]=='T' else 0)))
        if not bene(): rng.shuffle(fila)
        davanti=dict(zip(fila,fronte))
        if cfg.get('semplice') and len(vivi)==2: davanti=dict(vet=campo[0],bal=campo[1])
        if presa and occ=='paiolo': fermo=max(campo,key=lambda e:e[0]); togli(fermo,2)
        if presa and occ=='sacco': togli(bersaglio(),2)
        if 'Dara' in ges and not gatto and (cfg.get('semplice') or bene()): gatto=1
        for h,g in scelte:
            e=bersaglio()
            if not e: break
            if g=='comb':
                b=B[h]+(-2 if h in fer else 0)+(7 if h=='Harbek' and not cfg.get('semplice') and bene() else 0)+(2 if h=='Dara' and gatto else 0)
                togli(e,rosso(d(20)+b-e[1]-dDU))
            if g=='area':
                cd=sp.pop(0); n=d(4)+1
                if d(20)+4>=(21 if cfg.get('semplice') else cd):n//=2
                togli(e,n)
        fer=set()
        for k in vivi:
            if ordi[k] in 'CK':
                e=davanti.get(k) or bersaglio()
                if e and e[2]<=0: e=bersaglio()  # il suo e' gia' caduto: tira sull'altro
                if e: togli(e,rosso(d(20)+U[k][0]+m+aiuto+com+(2 if ordi[k]=='K' else 0)-e[1]-dDU))
        cop=2 if ordi.get('bal')=='F' else 0
        att=sorted([e for e in campo if e[2]>0 and e is not fermo],key=lambda e:-e[0])
        dif=sorted(vivi,key=lambda k:-(U[k][1]+(6 if k=='vet' and ordi[k]=='T' else 4 if ordi[k]=='T' else 0)))
        for i,e in enumerate(att):
            k=next((q for q in vivi if davanti.get(q) is e),dif[0])
            o=ordi[k]; mod={'T':6 if k=='vet' else 4,'C':0,'K':-2,'F':0}[o]
            n=bianco(22+e[0]+dAU-(d(20)+U[k][1]+m+aiuto+com+mod+(cop if k!='bal' else 0)))
            if n==3: fer.add(gui[k])
            if U[k][2]>0:
                U[k][2]-=n
                if U[k][2]<=0: U[k][2]=0; dm-=1
        tot+=tol
        if tol<2: tac+=1
        mor+=dm
        if tot>=sog: return 1,'rotta',r,tac,U
        if cfg.get('tacche',True) and tac>=3: return 0,'tacche',r,tac,U
        if not any(U[k][2]>0 for k in U): return 0,'reparti',r,tac,U
    return 0,'tempo',cfg.get('round',5),tac,U
CINQUE=dict(tipi=dict(B=(8,20,11),M=(12,22,10)),coda='BBMMM',carica=[4],urg=2,rotta=22,pfu=dict(vet=7,bal=5))
INIZIO=('Yrsa','Nala')
CFG=dict(CINQUE,round=4,rotta=18,occ={},carica=[],tacche=False,semplice=True,coda='BBM')
PRIMA=dict(CFG,semplice=False,coda='BBMMM',carica=[4],occ={4:'paiolo'})
def misura(cfg,p,n=20000,ini=None):
    rng=random.Random(1372); R=[gioca(rng,cfg,p,ini) for _ in range(n)]
    f={}
    for x in R:
        if x[0]: f[x[2]]=f.get(x[2],0)+1
    return (round(100*sum(x[0] for x in R)/n), 'vinte al round',{k:round(100*v/n) for k,v in sorted(f.items())},
      'un reparto perso',round(100*sum(any(u[2]<=0 for u in x[4].values()) for x in R)/n),
      'PFU rimasti',round(sum(sum(max(0,u[2]) for u in x[4].values()) for x in R)/n,1))
if __name__=='__main__':
    P=(1,.7,.6,.5,0)
    print('scelte buone',P)
    for p in P: print(p,misura(CFG,p,ini=INIZIO))
    print('regole di prima (copertura, preghiera, poteri a scelta)',[misura(PRIMA,p,ini=INIZIO)[0] for p in P])
    print('cinque round, prima',[misura(CINQUE,p)[0] for p in P])
    print('con la carica al round 4',[misura(dict(CFG,carica=[4]),p,8000,INIZIO)[0] for p in P])
    print('con le tacche',[misura(dict(CFG,tacche=True),p,8000,INIZIO)[0] for p in P])
    for i in (("Yrsa","Dara"),("Yrsa","Nala"),("Harbek","Dara"),("Harbek","Nala")): print('cominciano col gesto',i,[misura(CFG,p,8000,i)[0] for p in P])
    for r in (16,18,20): print('soglia',r,[misura(dict(CFG,rotta=r),p,8000,INIZIO)[0] for p in P])
