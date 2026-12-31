"""Colore di una pittura, dettaglio di un'altra (R-288): CPU, niente Kaggle, post-elaborazione dichiarata.
Uso: trasferisci_colore.py DETTAGLIO.png COLORE.png USCITA.png [globale|locale] [SIGMA]
Le due pitture nascono dalla stessa pianta (stesso Canny), quindi le forme coincidono.
 locale  (predefinito): luminosità L di DETTAGLIO, canali a e b di COLORE sfocati con sigma SIGMA (6 px a 1024 px di larghezza):
          il colore segue la zona (pavimento, bordi) della pittura di COLORE, i dettagli sono dell'altra.
 globale: i canali a e b di DETTAGLIO riportati a media e deviazione standard di COLORE (Reinhard), senza guardare dove."""
import sys
import numpy as np, cv2
det, col, out = sys.argv[1:4]
modo = sys.argv[4] if len(sys.argv) > 4 else "locale"
sig = float(sys.argv[5]) if len(sys.argv) > 5 else 6.0
A = cv2.cvtColor(cv2.imread(det), cv2.COLOR_BGR2LAB).astype(np.float32); B = cv2.cvtColor(cv2.imread(col), cv2.COLOR_BGR2LAB).astype(np.float32)
assert A.shape == B.shape
if modo == "globale":
    for c in (1, 2):
        A[..., c] = (A[..., c] - A[..., c].mean()) / (A[..., c].std() + 1e-6) * B[..., c].std() + B[..., c].mean()
else:
    for c in (1, 2): A[..., c] = cv2.GaussianBlur(B[..., c], (0, 0), sig)
cv2.imwrite(out, cv2.cvtColor(np.clip(A, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR))
