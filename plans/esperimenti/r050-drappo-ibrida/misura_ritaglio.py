"""Distanza DINOv2/CLIP fra una regione della nostra immagine e la stessa regione (frazioni) dell'immagine Gemini.
Uso: python3 -I misura_ritaglio.py REF.png x0 y0 x1 y1 cand1.png [cand2.png ...]  (box in frazioni 0-1 di ogni immagine)"""
import sys, torch, numpy as np
from PIL import Image, PngImagePlugin
PngImagePlugin.MAX_TEXT_CHUNK=1<<28
from transformers import AutoModel, CLIPModel, CLIPProcessor
ref=sys.argv[1]; box=[float(v) for v in sys.argv[2:6]]; cands=sys.argv[6:]
dino=AutoModel.from_pretrained('facebook/dinov2-small').eval()
clip=CLIPModel.from_pretrained('openai/clip-vit-base-patch32').eval(); cp=CLIPProcessor.from_pretrained('openai/clip-vit-base-patch32')
M=torch.tensor([0.485,0.456,0.406]).view(3,1,1); S=torch.tensor([0.229,0.224,0.225]).view(3,1,1)
def crop(p):
    im=Image.open(p).convert('RGB'); w,h=im.size
    return im.crop((int(box[0]*w),int(box[1]*h),int(box[2]*w),int(box[3]*h)))
@torch.no_grad()
def feats(im):
    t=torch.from_numpy(np.asarray(im.resize((336,448),Image.BICUBIC))).permute(2,0,1).float()/255
    o=dino(pixel_values=((t-M)/S)[None]).last_hidden_state[0]
    pt=o[1:]; pt=pt/pt.norm(dim=-1,keepdim=True); cls=o[0]/o[0].norm()
    ci=clip.get_image_features(**cp(images=im,return_tensors='pt')); ci=ci if torch.is_tensor(ci) else ci.pooler_output
    return cls,pt,ci[0]/ci[0].norm()
R=feats(crop(ref))
print(f"{'candidato':60s} CLS   patch  CLIP")
for c in cands:
    f=feats(crop(c)); print(f"{c[-60:]:60s} {float(R[0]@f[0]):.3f} {float((R[1]*f[1]).sum(-1).mean()):.3f} {float(R[2]@f[2]):.3f}")
