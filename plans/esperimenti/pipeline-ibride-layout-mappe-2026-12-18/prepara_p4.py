"""P4 (R-288): prepara l'ingresso ControlNet della Stanza della Corona (ARC07 mappa 4).
Ritaglia la scacchiera dal render 'pianta' (PNG locale, mai nel repo), la porta a 768x992 e ne
ricava i bordi (Canny 100/200, la scelta degli esempi diffusers). Scrive canny.png e la maschera
dei muri attesa per il gate (celle 10x13, dal render: righe 1-2, colonne A-C e G-J)."""
import json, numpy as np, cv2
from PIL import Image
src = Image.open("/tmp/p4/c_pianta.png").convert("RGB")
board = src.crop((476, 160, 1044, 895)).resize((768, 992), Image.LANCZOS)
board.save("pianta-ritaglio.png")
g = cv2.GaussianBlur(np.asarray(board.convert("L")), (3, 3), 0)
e = cv2.Canny(g, 100, 200)
e[28:142, 636:760] = 0  # la rosa dei venti è decorazione del render, non geometria
Image.fromarray(e).save("canny.png")
muri = [[r, c] for r in (0, 1) for c in (0, 1, 2, 6, 7, 8, 9)]
json.dump({"griglia": [10, 13], "muri_attesi": muri, "n_muri": len(muri),
           "bordi_px": int((e > 0).sum())}, open("attesa.json", "w"))
print(len(muri), int((e > 0).sum()))
