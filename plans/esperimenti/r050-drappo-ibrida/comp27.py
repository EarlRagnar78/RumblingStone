import json
from PIL import Image,ImageDraw,ImageFilter
import numpy as np,cv2
C=json.load(open('v26/crops.json'))
SC=dict(dama_davanti='s1-d85-rif',berretto_rosso='s1-d85-rif',dama_reticella='s1-d85-rif',berretto_verde='s3-d100-rif',vecchio_cappello='s1-d80-rif',vecchio_libro='s0-d80-rif',velo_bianco='s3-d100-rif',barba='s3-d80-rif',ragazzo_alto='s3-d100-rif')
F='/mnt/project-files/ambienti-flux-r050-2026-12-03/f3k4/finali/'
base=np.array(Image.open(F+'A-drappo-s2-v25.png').convert('RGB'),float)
out=base.copy()
for n,s in SC.items():
    X,Y,l=C[n]['origine']; fx0,fy0,fx1,fy1=C[n]['volto']; k=768/l
    cx,cy,w,h=(fx0+fx1)/2*k,(fy0+fy1)/2*k,(fx1-fx0)*k,(fy1-fy0)*k
    mk=Image.new('L',(768,768),0); ImageDraw.Draw(mk).ellipse((cx-.62*w,cy-.55*h,cx+.62*w,cy+.68*h),fill=255)
    a=np.array(mk.filter(ImageFilter.GaussianBlur(14)).resize((l,l),Image.LANCZOS),float)[...,None]/255
    g=np.array(Image.open(f'out27/drappo-flux/V-{n}-{s}.png').convert('RGB').resize((l,l),Image.LANCZOS),float)
    r=out[Y:Y+l,X:X+l]
    # allinea il colore (Lab) sull'anello attorno al volto; la luminanza del volto resta in parte quella nuova
    lab=lambda im:cv2.cvtColor(np.clip(im,0,255).astype(np.uint8),cv2.COLOR_RGB2LAB).astype(float)
    ring=((a[...,0]>.05)&(a[...,0]<.6)); G,R=lab(g),lab(r)
    d=(R[ring]-G[ring]).mean(0); d[0]*=.7; G=G+d
    if n not in ('vecchio_cappello','vecchio_libro','barba'): G[...,1]+=2.5*(a[...,0]>.3)
    G=np.clip(G,0,255)
    g2=cv2.cvtColor(G.astype(np.uint8),cv2.COLOR_LAB2RGB).astype(float)
    noise=np.random.default_rng(1).normal(0,2.2,(l,l,1))
    out[Y:Y+l,X:X+l]=r*(1-a)+np.clip(g2+noise,0,255)*a
Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(F+'A-drappo-s2-v27.png')
G=Image.open('g864.png').convert('RGB'); v=Image.open(F+'A-drappo-s2-v27.png')
can=Image.new('RGB',(1744,1548),'white'); can.paste(G,(0,0)); can.paste(v,(880,6)); can.save(F+'CONFRONTO-gemini-sx-v27-dx.png')
# zoom del gruppo: Gemini, v25, v27
box=(410,710,800,1270)
z=Image.new('RGB',(3*780+20,1120),'white')
for i,im in enumerate((G,Image.open(F+'A-drappo-s2-v25.png').convert('RGB'),v)): z.paste(im.crop(box).resize((780,1120),Image.LANCZOS),(i*790,0))
z.save('zoom27.png')
