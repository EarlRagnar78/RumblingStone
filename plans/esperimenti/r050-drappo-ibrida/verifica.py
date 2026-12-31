"""Verifica di coerenza di volti, corpi e cavalli in un dipinto generato.
Uso: python3 -I verifica.py IMG OUTDIR [--cornice x0,y0,x1,y1] [--riferimento REF] [--solo-scala]
Con --riferimento confronta la scala di ogni volto con quello nella stessa posizione di REF (scarto > 18% dalla mediana o dalla figura più grande = fuori scala).
Rilevatori: YuNet (volti, MIT), RT-DETR v2 (persone e cavalli, Apache 2.0), OWLv2 (sopracciglia, Apache 2.0).
Segnala i sospetti e prepara i fogli ingranditi: l'ispezione a occhio di OGNI riquadro resta obbligatoria.
Le figure impilate sono solo un avviso: due passanti a profondità diverse possono farlo scattare.
NON copre: mani e dita, occhi storti, volti sotto i 30 px, pezzi che nessun rilevatore riconosce
(la scala vale solo per volti di almeno 30 px nel riferimento: per cavalli e passanti si guardano i riquadri)
(zampe sciolte, oggetti), abiti o volti troppo simili fra loro."""
import sys, json, os, cv2, numpy as np, torch
from PIL import Image, ImageDraw
from huggingface_hub import hf_hub_download
from transformers import AutoImageProcessor, AutoModelForObjectDetection, AutoProcessor
img = Image.open(sys.argv[1]).convert("RGB"); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
W, H = img.size

def tessere(n, m):
    tw, th = W // n, H // m
    for j in range(2 * m - 1):
        for i in range(2 * n - 1):
            x, y = i * tw // 2, j * th // 2
            yield x, y, min(x + tw, W), min(y + th, H)

def nms(b, soglia=0.45):
    b.sort(key=lambda r: -r[4]); k = []
    for r in b:
        ok = True
        for s in k:
            ix = max(0, min(r[2], s[2]) - max(r[0], s[0])); iy = max(0, min(r[3], s[3]) - max(r[1], s[1]))
            a = (r[2]-r[0])*(r[3]-r[1]); c = (s[2]-s[0])*(s[3]-s[1]); i = ix*iy
            if i / (a + c - i) > soglia or i / min(a, c) > 0.75: ok = False; break
        if ok: k.append(r)
    return k

# volti
onnx = hf_hub_download("opencv/face_detection_yunet", "face_detection_yunet_2023mar.onnx")
det = cv2.FaceDetectorYN.create(onnx, "", (320, 320), 0.55, 0.3, 5000)
def rileva_volti(img, W, H):
    volti = []
    for n, m in ((2, 3), (4, 6)):
        for x0, y0, x1, y1 in tessere(n, m):
            t = np.array(img.crop((x0, y0, x1, y1)))[:, :, ::-1]
            s = 640 / max(t.shape[:2]); t = cv2.resize(t, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
            det.setInputSize((t.shape[1], t.shape[0]))
            _, f = det.detect(t)
            for r in ([] if f is None else f):
                x, y, w, h = r[:4] / s
                # scarta i volti tagliati dal bordo di una tessera: danno altezze falsate
                if (x < 2 and x0 > 0) or (y < 2 and y0 > 0) or (x+w > x1-x0-2 and x1 < W) or (y+h > y1-y0-2 and y1 < H): continue
                volti.append([float(x0+x), float(y0+y), float(x0+x+w), float(y0+y+h), float(r[-1])])
    volti = nms(volti)
    return volti
volti = rileva_volti(img, W, H)

# --- scala delle figure rispetto al riferimento (posizione per posizione)
def scala_figure(volti, ref):
    rv = rileva_volti(ref, W, H)
    c = lambda r: ((r[0]+r[2])/2, (r[1]+r[3])/2)
    coppie = sorted((((c(a)[0]-c(b)[0])**2 + (c(a)[1]-c(b)[1])**2)**0.5, i, j) for i, a in enumerate(rv) for j, b in enumerate(volti))
    fi, fj, acc = set(), set(), []
    for d, i, j in coppie:
        if d > 0.09*W or i in fi or j in fj: continue
        fi.add(i); fj.add(j); acc.append((rv[i], volti[j]))
    if not acc: print("scala: nessun volto abbinato"); return []
    q = [(b[3]-b[1])/(a[3]-a[1]) for a, b in acc]; med = float(np.median(q))
    ra, rb = max(acc, key=lambda t: t[0][3]-t[0][1])  # la figura piu grande fa da metro
    davanti = (rb[3]-rb[1]) / (ra[3]-ra[1])
    fuori = []
    for (a, b), x in sorted(zip(acc, q), key=lambda t: (t[0][0][1], t[0][0][0])):
        dev = x/med - 1
        if a[3]-a[1] < 30: continue  # sotto i 30 px l'errore di misura supera la soglia
        rel = x/davanti - 1
        dev = max(dev, rel, key=abs)
        print(f"scala cx {c(b)[0]:.0f} cy {c(b)[1]:.0f}  h rif {a[3]-a[1]:.0f}  h img {b[3]-b[1]:.0f}  scarto {dev:+.0%}" + ("  FUORI SCALA" if abs(dev) > 0.18 else ""))
        if abs(dev) > 0.18: fuori.append({"id": f"S{len(fuori)}", "tipo": f"volto fuori scala {dev:+.0%}", "box": [int(v) for v in b[:4]]})
    n = sum(a[3]-a[1] >= 30 for a, _ in acc)
    print(f"scala: {n} volti misurabili (almeno 30 px), {len(fuori)} fuori scala, mediana {med:.2f}")
    return fuori
fuori_scala = []
if "--riferimento" in sys.argv:
    fuori_scala = scala_figure(volti, Image.open(sys.argv[sys.argv.index("--riferimento")+1]).convert("RGB").resize((W, H), Image.LANCZOS))
if "--solo-scala" in sys.argv: sys.exit(0)

# persone e cavalli
nome = "PekingU/rtdetr_v2_r50vd"
pr = AutoImageProcessor.from_pretrained(nome); mod = AutoModelForObjectDetection.from_pretrained(nome).eval()
corpi = {"person": [], "horse": []}
for x0, y0, x1, y1 in [(0, 0, W, H)] + list(tessere(1, 2)) + list(tessere(2, 3)):
    t = img.crop((x0, y0, x1, y1))
    with torch.no_grad(): o = mod(**pr(images=t, return_tensors="pt"))
    r = pr.post_process_object_detection(o, target_sizes=[(t.height, t.width)], threshold=0.4)[0]
    for sc, lb, bx in zip(r["scores"], r["labels"], r["boxes"]):
        cl = mod.config.id2label[int(lb)]
        if cl not in corpi: continue
        a, b, c, d = bx.tolist()
        # scarta i riquadri tagliati dal bordo di una tessera (non dal bordo del dipinto)
        if (a < 3 and x0 > 0) or (b < 3 and y0 > 0) or (c > t.width-3 and x1 < W) or (d > t.height-3 and y1 < H): continue
        corpi[cl].append([x0+a, y0+b, x0+c, y0+d, float(sc)])
corpi = {k: nms(v, 0.55) for k, v in corpi.items()}
ordina = lambda v: sorted(v, key=lambda r: (int(r[1] // 120), r[0]))
ris = {"volti": ordina(volti), "persone": ordina(corpi["person"]), "cavalli": ordina(corpi["horse"])}
json.dump(ris, open(f"{out}/rilevati.json", "w"))
d = img.copy(); g = ImageDraw.Draw(d)
for sig, col, k in (("V", (0,255,0), "volti"), ("P", (0,200,255), "persone"), ("C", (255,0,255), "cavalli")):
    for i, r in enumerate(ris[k]):
        g.rectangle(r[:4], outline=col, width=2); g.text((r[0]+2, r[1]+2), f"{sig}{i}", fill=col)
d.save(f"{out}/riquadri.png")
# foglio dei volti ingranditi per l'ispezione a occhio
C = 320; n = len(ris["volti"]); col = 6
f = Image.new("RGB", (C*col, C*max(1, -(-n//col))), "black"); g = ImageDraw.Draw(f)
for i, r in enumerate(ris["volti"]):
    cx, cy = (r[0]+r[2])/2, (r[1]+r[3])/2; l = max(r[2]-r[0], r[3]-r[1]) * 0.85
    f.paste(img.crop((int(cx-l), int(cy-l), int(cx+l), int(cy+l))).resize((C, C), Image.LANCZOS), (C*(i%col), C*(i//col)))
    g.text((C*(i%col)+6, C*(i//col)+6), f"V{i}", fill="yellow")
f.save(f"{out}/volti.png")
print({k: len(v) for k, v in ris.items()})

# --- sopracciglia: coppie impilate
from transformers import AutoModelForZeroShotObjectDetection
W_, H_ = img.size
cx0, cy0, cx1, cy1 = (tuple(map(int, sys.argv[sys.argv.index("--cornice")+1].split(","))) if "--cornice" in sys.argv
                      else (int(W_*0.08), int(H_*0.09), int(W_*0.92), int(H_*0.97)))
on = "google/owlv2-base-patch16-ensemble"
op = AutoProcessor.from_pretrained(on); om = AutoModelForZeroShotObjectDetection.from_pretrained(on).eval()
sospetti = list(fuori_scala)
for i, v in enumerate(ris["volti"]):
    l = max(v[2]-v[0], v[3]-v[1])
    if l < 30: continue
    cx, cy = (v[0]+v[2])/2, (v[1]+v[3])/2; h = l*0.6
    c = img.crop((int(cx-h), int(cy-h), int(cx+h), int(cy+h))).resize((960, 960), Image.BICUBIC)
    with torch.no_grad(): o = om(**op(text=[["an eyebrow"]], images=c, return_tensors="pt"))
    r = op.post_process_grounded_object_detection(o, target_sizes=[(960, 960)], threshold=0.10)[0]
    p = [((b[0]+b[2])/2, (b[1]+b[3])/2) for b in r["boxes"].tolist() if b[2]-b[0] <= 400 and b[3]-b[1] <= 160]
    if any(abs(a[0]-b[0]) < 80 and 80 < a[1]-b[1] < 220 for a in p for b in p):
        sospetti.append({"id": f"V{i}", "tipo": "sopracciglia impilate", "box": [int(x) for x in v[:4]]})
# --- corpi e cavalli
def sovr(a, b): return min(a[2], b[2]) - max(a[0], b[0]) > 0.3*min(a[2]-a[0], b[2]-b[0])
gruppo = [p for p in ris["persone"] if p[3]-p[1] > 0.16*H_]
for k, sig in (("persone", "P"), ("cavalli", "C")):
    for i, r in enumerate(ris[k]):
        if r[3]-r[1] > 0.16*H_: continue
        bx = [int(x) for x in r[:4]]; m = []
        if r[0] <= cx0 or r[2] >= cx1-10: m.append("tagliata dal bordo del dipinto")
        if r[1] > 0.40*H_ and any(sovr(r, g) and g[1] < r[3] < g[3] and g[1] > r[1] for g in gruppo): m.append("coperta dal gruppo in primo piano")
        if k == "cavalli" and not any(sovr(r, p) and r[1]-0.6*(r[3]-r[1]) < p[3] < r[3]+10 and p[1] < r[1]+0.3*(r[3]-r[1]) for p in ris["persone"]): m.append("cavallo senza cavaliere")
        if k == "persone" and 0.42*H_ < r[1] < 0.55*H_ and not any(sovr(r, c) and c[1] < r[3] < c[3]+10 for c in ris["cavalli"]): m.append("cavaliere senza cavallo")
        if m: sospetti.append({"id": f"{sig}{i}", "tipo": "; ".join(m), "box": bx})
# figure impilate: una finisce dentro la parte alta di quella sotto (testa su testa, busti senza gambe)
piccole = [(f"{sig}{i}", r) for k, sig in (("persone", "P"), ("cavalli", "C")) for i, r in enumerate(ris[k]) if r[3]-r[1] <= 0.16*H_]
for na, a in piccole:
    for nb, b in piccole:
        if na == nb or (na[0] == "P" and nb[0] == "C") or (na[0] == "C" and nb[0] == "P"): continue
        comune = min(a[2], b[2]) - max(a[0], b[0])
        if comune > 0.4*min(a[2]-a[0], b[2]-b[0]) and a[1] < b[1] - 0.2*(a[3]-a[1]) and b[1] + 0.1*(b[3]-b[1]) < a[3] < b[1] + 0.7*(b[3]-b[1]):
            sospetti.append({"id": f"{na}/{nb}", "tipo": "figure sovrapposte in verticale", "box": [int(min(a[0], b[0])), int(a[1]), int(max(a[2], b[2])), int(b[3])]})
json.dump(sospetti, open(f"{out}/sospetti.json", "w"), indent=1)
s = img.copy(); g = ImageDraw.Draw(s)
for x in sospetti: g.rectangle(x["box"], outline=(255, 0, 0), width=3); g.text((x["box"][0]+2, x["box"][1]+2), x["id"], fill=(255, 255, 0))
s.save(f"{out}/sospetti.png")
# fascia dei cavalieri e gruppo, ingranditi, per l'ispezione
for n, (a, b) in enumerate(((0.40, 0.54), (0.52, 0.66), (0.64, 0.82))):
    f = img.crop((cx0, int(H_*a), cx1, int(H_*b))); f.resize((f.width*2, f.height*2), Image.LANCZOS).save(f"{out}/fascia{n}.png")
for x in sospetti: print(x["id"], x["tipo"], x["box"])
