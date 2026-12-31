"""Post-elaborazione CPU della pittura (R-288), dichiarata come tale: non è pittura.
Uso: post_contrasto_locale.py SRC.png DST.png [forte|morbido]
  forte   (la B votata il 18/12): CLAHE clip 2,5 su L di Lab, griglia 8x8, poi nitidezza (1,6 / -0,6, sigma 2)
  morbido (19/12): filtro bilaterale (7, 25, 5) prima, poi CLAHE clip 1,5, nessuna nitidezza
Il morbido è stato scelto fra sei combinazioni misurate sulle stesse metriche, quindi è tarato sulle metriche (RICERCA §17)."""
import sys
import cv2
src, dst = sys.argv[1:3]
modo = sys.argv[3] if len(sys.argv) > 3 else "forte"
im = cv2.imread(src)
if modo == "morbido":
    im = cv2.bilateralFilter(im, 7, 25, 5)
clip = 1.5 if modo == "morbido" else 2.5
lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB)
l, a, b = cv2.split(lab)
l = cv2.createCLAHE(clipLimit=clip, tileGridSize=(8, 8)).apply(l)
im = cv2.cvtColor(cv2.merge([l, a, b]), cv2.COLOR_LAB2BGR)
if modo != "morbido":
    im = cv2.addWeighted(im, 1.6, cv2.GaussianBlur(im, (0, 0), 2.0), -0.6, 0)
cv2.imwrite(dst, im)
