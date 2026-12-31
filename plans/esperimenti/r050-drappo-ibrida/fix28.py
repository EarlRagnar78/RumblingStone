from PIL import Image, ImageDraw, ImageFilter
import numpy as np
F='/mnt/project-files/ambienti-flux-r050-2026-12-03/f3k4/finali/'
a=np.array(Image.open(F+'A-drappo-s2-v27.png').convert('RGB')).astype(np.float32)
o=a.copy()
def mask(poly,blur):
    m=Image.new('L',(a.shape[1],a.shape[0]),0); ImageDraw.Draw(m).polygon(poly,fill=255)
    return (np.array(m.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32)/255)[...,None]
def blend(src,m):
    global o; o=o*(1-m)+src*m
# 1 fumo: tinta di fondo ricostruita, grana presa dal fondo pulito sotto
import cv2
m=mask([(396,968),(428,978),(446,998),(453,1022),(447,1040),(436,1022),(426,1010),(418,1018),(408,1036),(396,1030),(392,995)],3)
yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]
pts=np.concatenate([np.stack([xx[y0:y1,x0:x1].ravel(),yy[y0:y1,x0:x1].ravel()],1) for x0,y0,x1,y1 in [(378,968,398,1000),(378,1000,394,1060),(400,962,425,975),(432,962,446,985),(378,1060,405,1090)]])
A=np.c_[pts,np.ones(len(pts))]; coef=np.linalg.lstsq(A,a[pts[:,1],pts[:,0]],rcond=None)[0]
low=np.stack([xx,yy,np.ones_like(xx)],-1)@coef
hp=a-cv2.GaussianBlur(a,(0,0),3)
_,y0,x0=min((np.abs(hp[y:y+40,x:x+26]).max(),y,x) for y in range(960,1110,3) for x in range(360,392,3))
tex=hp[y0:y0+40,x0:x0+26]
big=np.tile(np.concatenate([np.concatenate([tex,tex[:,::-1]],1),np.concatenate([tex[::-1],tex[::-1,::-1]],1)],0),(20,31,1))[:a.shape[0],:a.shape[1]]
blend(low+big,m)
# 3 pezzo nero: contorno della v22 (fondo e veste), senza la mano
v=np.array(Image.open(F+'A-drappo-s2-v22.png').convert('RGB')).astype(np.float32)
blend(v,mask([(372,1125),(466,1125),(446,1150),(428,1176),(404,1198),(390,1214),(372,1214)],2.5))
# 4 cappello: maschera di contrasto
im=Image.fromarray(o.clip(0,255).astype(np.uint8))
sh=np.array(im.filter(ImageFilter.UnsharpMask(radius=2.2,percent=75,threshold=1))).astype(np.float32)
sh+=np.random.default_rng(1).normal(0,1.5,sh.shape[:2])[...,None]
blend(sh,mask([(456,900),(466,872),(500,858),(538,866),(560,888),(562,915),(548,930),(520,916),(468,915)],3))
Image.fromarray(o.clip(0,255).astype(np.uint8)).save(F+'A-drappo-s2-v28.png')
box=(370,850,580,1250)
c=Image.new('RGB',(1720,1600),'white')
for i,p in enumerate(['v27','v28']): c.paste(Image.open(F+f'A-drappo-s2-{p}.png').convert('RGB').crop(box).resize((840,1600),Image.LANCZOS),(i*880,0))
c.save('z3.png')
