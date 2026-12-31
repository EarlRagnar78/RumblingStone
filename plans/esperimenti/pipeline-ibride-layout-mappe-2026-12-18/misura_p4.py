"""Gate di fedeltà di P4 (R-288) sulle uscite del kernel rs-r288-p4: misura prima di guardare.
1. muri: media di luminanza per cella (10x13), soglia di Otsu a due classi, IoU con le 14 celle di muro attese,
   in entrambe le polarità; vale la polarità in cui i muri sono più scuri del pavimento (come nel render).
2. bordi: richiamo dei bordi dell'ingresso (Canny 100/200 dell'ingresso) entro 3 px nei bordi forti dell'uscita
   (Canny 150/300 sull'uscita sfocata); densità dei bordi dell'uscita a fianco, perché un richiamo alto con
   troppi bordi non dice niente.
Uso: python3 misura_p4.py USCITE_DIR  (serve opencv-headless, numpy, scikit-image)"""
import sys, json, glob, os, numpy as np, cv2
from skimage.filters import threshold_otsu
D = sys.argv[1]; A = json.load(open(os.path.join(os.path.dirname(__file__), "attesa.json")))
R, C = A["griglia"][1], A["griglia"][0]   # 13 righe, 10 colonne
atteso = np.zeros((R, C), bool)
for r, c in A["muri_attesi"]: atteso[r, c] = True
inp = cv2.imread(os.path.join(D, "canny.png"), 0) > 0
vicino = cv2.dilate(inp.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
righe = []
for f in sorted(glob.glob(os.path.join(D, "corona-*.png"))):
    im = cv2.imread(f); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    h, w = g.shape
    cel = np.array([[g[r*h//R:(r+1)*h//R, c*w//C:(c+1)*w//C].mean() for c in range(C)] for r in range(R)])
    t = threshold_otsu(cel); scuro = cel < t
    iou = (scuro & atteso).sum() / max(1, (scuro | atteso).sum())
    e = cv2.Canny(cv2.GaussianBlur(g, (5, 5), 0), 150, 300) > 0
    richiamo = float((inp & (cv2.dilate(e.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0)).sum() / inp.sum())
    righe.append({"file": os.path.basename(f), "iou_muri": round(float(iou), 3), "richiamo_bordi": round(richiamo, 3),
                  "densita_bordi_uscita": round(float(e.mean()), 3), "densita_bordi_ingresso": round(float(inp.mean()), 3),
                  "muri_scuri_in_media": bool(cel[atteso].mean() < cel[~atteso].mean())})
print(json.dumps(righe, indent=1, ensure_ascii=False))
