"""Extrait les bouches de Louloup d'une vidéo Kling (gros plan qui parle) : suivi du nez, recadrage bouche, mesure d'ouverture.
Usage : python bouches_extraire.py kling_parle.mp4 dossier_sortie"""
import sys, os, json, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
cap = cv2.VideoCapture(src); res = []; k = 0
while True:
    ok, f = cap.read()
    if not ok: break
    zone = f[560:760, 780:1100]; dark = (zone.max(2) < 60).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(dark)
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])) if n > 1 else 0
    nx, ny = (cen[i][0] + 780, cen[i][1] + 560) if i else (940, 620)
    x0, y0 = int(nx - 210), int(ny + 20)
    crop = f[y0:y0 + 270, x0:x0 + 420].copy()
    b, g, r = [crop[..., j].astype(int) for j in range(3)]
    inside = ((r > 70) & (g < 70) & (b < 80) & (r > g + 25)) | ((r > 170) & (g < 140) & (b < 140) & (r > g + 50))   # gorge rouge / langue
    teeth = (r > 230) & (g > 230) & (b > 230)
    res.append(dict(k=k, nose=[round(nx, 1), round(ny, 1)], open=int(inside.sum()), teeth=int(teeth.sum()),
                    w=int(np.ptp(np.where(inside.any(0))[0])) if inside.any() else 0, h=int(np.ptp(np.where(inside.any(1))[0])) if inside.any() else 0))
    cv2.imwrite(f'{out}/b{k:03d}.png', crop); k += 1
json.dump(res, open(f'{out}/mesures.json', 'w'), indent=0)
print(k, 'images')
