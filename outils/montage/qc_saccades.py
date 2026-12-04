"""Contrôle « à-coups » d'une vidéo finie (validé sur la chanson sous la mer V8-V10).
Usage : python3 qc_saccades.py video.mp4
Affiche chaque pic de différence entre 2 images consécutives. Un pic = une coupe (normal), un changement de sous-titre
(petit pic ~6-7, normal) ... ou un à-coup / saut d'image (à corriger). Compare la liste avec les temps des coupes du montage :
tout pic qui ne tombe pas sur une coupe ni sur un sous-titre doit être regardé image par image."""
import sys, cv2, numpy as np
cap = cv2.VideoCapture(sys.argv[1]); fps = cap.get(cv2.CAP_PROP_FPS) or 24; prev = None; d = []
while True:
    ok, f = cap.read()
    if not ok: break
    g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (320, 180)).astype(np.float32)
    if prev is not None: d.append(np.abs(g - prev).mean())
    prev = g
d = np.array(d); pics = []
for j in range(2, len(d) - 2):
    loc = np.median(np.r_[d[j - 2:j], d[j + 1:j + 3]])
    if d[j] > 6 and d[j] > 3 * loc + 1: pics.append((round((j + 1) / fps, 2), round(float(d[j]), 1)))
print(len(pics), 'pics (temps s, force) :'); print(pics)
print('mouvement moyen', round(float(d.mean()), 2))
