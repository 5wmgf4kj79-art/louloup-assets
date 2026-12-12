"""Repères du visage de Louloup en tenue (clips Kaggle 640x368) : nez, yeux (blancs), ouverture de la bouche."""
import cv2, numpy as np
def reperes(f):
    c = f.astype(int); b, g, r = c[..., 0], c[..., 1], c[..., 2]
    vert = (g > 150) & (g > r + 60) & (g > b + 60)
    dark = (c.max(2) < 70) & ~vert
    n, lab, st, cen = cv2.connectedComponentsWithStats(cv2.morphologyEx(dark.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)))
    blanc = ((c.min(2) > 215) & ~vert).astype(np.uint8)
    nb, labb, stb, cenb = cv2.connectedComponentsWithStats(cv2.morphologyEx(blanc, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)))
    yeux = sorted([(stb[i, 4], cenb[i]) for i in range(1, nb) if 25 < stb[i, 4] < 900 and cenb[i][1] < 200], key=lambda t: -t[0])[:6]
    best = None
    def pupilles(ncx, ncy):
        cand = [(st[j, 4], cen[j]) for j in range(1, n) if 12 < st[j, 4] < 250 and st[j, 2] < 2.2 * st[j, 3] and st[j, 3] < 2.2 * st[j, 2]
                and 8 < ncy - cen[j][1] < 50 and abs(cen[j][0] - ncx) < 55]
        bp = None
        for a in range(len(cand)):
            for b2 in range(a + 1, len(cand)):
                p, q = cand[a][1], cand[b2][1]; dx = abs(p[0] - q[0])
                if dx < 18 or dx > 70 or abs(p[1] - q[1]) > 0.35 * dx: continue
                sc = -abs(cand[a][0] - cand[b2][0]) / max(cand[a][0], cand[b2][0]) - abs(p[1] - q[1]) / dx
                if bp is None or sc > bp[0]: bp = (sc, sorted([p, q], key=lambda t: t[0]))
        return bp[1] if bp else None
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < 25 or a > 600 or w > 3 * h or h > 2 * w or y > 230: continue
        # le nez a deux blancs d'yeux au-dessus, de part et d'autre
        ys = [e for e in yeux if e[1][1] < cen[i][1] - 3 and abs(e[1][0] - cen[i][0]) < 60]
        if len(ys) < 2: continue
        if best is None or a > best[0]: best = (a, st[i], cen[i])
    if best is None: return None
    _, s, nc = best
    pp = pupilles(nc[0], nc[1])
    return dict(nez=np.array([s[0] + s[2] / 2, s[1] + s[3]], float), nez_box=s[:4],
                oeil_g=None if pp is None else np.array(pp[0]), oeil_d=None if pp is None else np.array(pp[1]))
def ouverture(f, R):
    c = f.astype(int); b, g, r = c[..., 0], c[..., 1], c[..., 2]
    nx, ny = R['nez']; d = 45.0 if R['oeil_g'] is None else np.hypot(*(R['oeil_d'] - R['oeil_g']))
    zone = np.zeros(f.shape[:2], np.uint8)
    cv2.ellipse(zone, (int(nx), int(ny + 0.45 * d)), (int(0.75 * d), int(0.5 * d)), 0, 0, 360, 1, -1)
    x, y, w, h = R['nez_box']; zone[y - 2:y + h + 2, x - 2:x + w + 2] = 0
    rouge = (r > g + 45) & (r > 120)
    sombre = c.max(2) < 90
    m = (rouge | sombre) & (zone > 0)
    # intérieur : on remplit les traits fermés -> bouche ouverte = grande zone
    mm = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    return int(rouge[zone > 0].sum()), int(mm.sum()), d
