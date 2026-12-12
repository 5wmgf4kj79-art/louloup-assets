"""Suivi de la tête de Louloup (n'importe quelle tenue, lunettes noires) : centres des 2 verres + nez.
reperes(img_bgr) -> (verre_gauche, verre_droit, nez) en pixels, ou None."""
import cv2, numpy as np

def reperes(f, zone=None):
    h, w = f.shape[:2]; s = w / 640.0          # seuils pensés pour 640 px de large
    x0, y0, x1, y1 = zone or (0, 0, w, h)
    z = f[y0:y1, x0:x1]
    dark = (z.max(2) < 70).astype(np.uint8)
    # lunettes : composante sombre avec 2 trous (les verres)
    cnts, hier = cv2.findContours(dark, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    if hier is None: return None
    best = None
    for i, c in enumerate(cnts):
        if hier[0][i][3] != -1: continue
        trous = []; j = hier[0][i][2]
        while j != -1:
            a = cv2.contourArea(cnts[j])
            if a > 40 * s * s: trous.append((a, cnts[j]))
            j = hier[0][j][0]
        if len(trous) >= 2:
            trous = sorted(trous, key=lambda t: -t[0])[:2]
            sc = trous[0][0] + trous[1][0]
            if best is None or sc > best[0]: best = (sc, trous, cv2.boundingRect(c))
    if best is None: return None
    cs = []
    for a, c in best[1]:
        m = cv2.moments(c); cs.append((m['m10'] / m['m00'] + x0, m['m01'] / m['m00'] + y0))
    gl, dr = sorted(cs)
    # nez : tache sombre compacte sous la ligne des verres, entre/à côté des verres
    bx, by, bw, bh = best[2]
    k = max(3, int(5 * s)) | 1
    d2 = cv2.morphologyEx(dark, cv2.MORPH_OPEN, np.ones((k, k), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(d2)
    ly = (gl[1] + dr[1]) / 2 - y0; dl = np.hypot(dr[0] - gl[0], dr[1] - gl[1])
    cand = [(st[i, 4], cen[i]) for i in range(1, n)
            if cen[i][1] > ly + 0.15 * dl and cen[i][1] < ly + 1.0 * dl and gl[0] - 0.6 * dl < cen[i][0] + x0 < dr[0] + 0.6 * dl]
    if not cand: return None
    _, c = max(cand, key=lambda t: t[0])
    return np.array(gl), np.array(dr), np.array([c[0] + x0, c[1] + y0])
