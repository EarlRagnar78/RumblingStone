import base64, io, json
from pathlib import Path
from PIL import Image
L = Path('/mnt/project-files/ambienti-flux-r050-2026-12-03/f3k4')
src = (L/'lancio-v18/rs-r050-f3k4.py').read_text()
testa = src.split("\nimport io\nfrom PIL import Image\nIMMAGINI")[0]
a = testa.index("# ---- F3K4"); b = testa.find("# ---- F3K4")
testa = testa[:a]
im = Image.open('/tmp/claude-0/c17/ver25/v25.png').convert('RGB')
VOLTI = {"dama_davanti":(481,1154,559,1257),"berretto_rosso":(668,1154,742,1239),"dama_reticella":(493,1014,558,1105),
 "berretto_verde":(602,1036,657,1113),"vecchio_cappello":(670,1029,735,1112),"vecchio_libro":(444,915,513,1006),
 "velo_bianco":(570,886,628,963),"barba":(723,820,784,898),"ragazzo_alto":(670,845,712,903)}
crops = {}
for n,(x0,y0,x1,y1) in VOLTI.items():
    l = int(round(max(x1-x0,y1-y0)*2.0)); cx,cy=(x0+x1)//2,(y0+y1)//2
    X,Y = min(cx-l//2, 864-l), cy-l//2
    b = io.BytesIO(); im.crop((X,Y,X+l,Y+l)).save(b,'JPEG',quality=97,subsampling=0)
    crops[n] = {"origine":[X,Y,l],"volto":[x0-X,y0-Y,x1-X,y1-Y],"jpg":base64.b64encode(b.getvalue()).decode()}
Path('crops.json').write_text(json.dumps(crops))
coda = Path('coda.kernel.txt').read_text()
s = testa + "\nimport base64\nCROPS = " + json.dumps(crops) + "\n" + coda
s = '"""v27: ridipinge i nove volti del gruppo (eta come nel riferimento), a ritaglio ingrandito."""' + s[s.index('\n'):]
d = L/'lancio-v27'; (d/'rs-r050-f3k4.py').write_text(s)
(d/'kernel-metadata.json').write_text((L/'lancio-v18/kernel-metadata.json').read_text())
(d/'build.py').write_text(Path('build.py').read_text()); (d/'coda.kernel.txt').write_text(coda)
compile(s,'k','exec'); print(len(s))
