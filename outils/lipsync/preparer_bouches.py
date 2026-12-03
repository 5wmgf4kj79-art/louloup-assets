"""Prépare la « marionnette » de Louloup à partir de la vidéo Kling (gros plan qui parle) :
- tete.png : la tête de base (bouche fermée), fond vert retiré
- bouches/<nom>.png : 8 bouches (RGBA) déjà placées dans les coordonnées de tete.png (alignées sur le nez)
- clignement.png : les yeux fermés (RGBA) pour faire cligner Louloup
Usage : python preparer_bouches.py kling_parle.mp4 dossier_sortie"""
import sys, os, json, cv2, numpy as np

VISEMES = {  # nom : image de la vidéo Kling (choisies à l'œil le 3 déc.)
    'X_ferme': 0, 'E_dents': 182, 'A_petit': 176, 'O_petit': 195,
    'O_moyen': 157, 'A_moyen': 43, 'A_grand': 35, 'O_grand': 189}
CLIGNE = 16
BASE = 0

def lire(src):
    cap = cv2.VideoCapture(src); F = []
    while True:
        ok, f = cap.read()
        if not ok: return F
        F.append(f)

def nez(f):
    z = f[480:800, 760:1120]; d = (z.max(2) < 60).astype(np.uint8)
    d = cv2.morphologyEx(d, cv2.MORPH_OPEN, np.ones((21, 21), np.uint8))   # enlève les traits fins (lunettes)
    n, lab, st, cen = cv2.connectedComponentsWithStats(d)
    i = 1 + int(np.argmax(st[1:, 4]))
    # haut du nez (plus stable que le centre quand la bouche s'ouvre)
    ys, xs = np.where(lab == i)
    return xs.mean() + 760, ys.min() + 480, ys.max() + 480

def alpha_vert(f):
    h = cv2.cvtColor(f, cv2.COLOR_BGR2HSV).astype(int)
    vert = (h[..., 0] > 40) & (h[..., 0] < 85) & (h[..., 1] > 90) & (h[..., 2] > 60)
    a = (~vert).astype(np.uint8) * 255
    a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    return cv2.GaussianBlur(a, (0, 0), 1.2)

def despill(f):
    f = f.astype(int); b, g, r = f[..., 0], f[..., 1], f[..., 2]
    g2 = np.minimum(g, np.maximum(r, b) + 10)
    return np.dstack([b, g2, r]).clip(0, 255).astype(np.uint8)

def main(src, out):
    os.makedirs(f'{out}/bouches', exist_ok=True)
    F = lire(src); base = F[BASE]; bx, by, bbas = nez(base)
    tete = np.dstack([despill(base), alpha_vert(base)])
    tete[1000:, 1500:, 3] = 0; tete[:60, :80, 3] = 0          # filigranes Kling
    cv2.imwrite(f'{out}/tete.png', tete)
    # zone de la bouche dans la base (sous le nez)
    zy0, zy1, zx0, zx1 = int(bbas + 8), int(by + 360), int(bx - 260), int(bx + 260)
    info = {'nez': [bx, by], 'zone': [zx0, zy0, zx1, zy1]}
    for nom, k in VISEMES.items():
        x, y, _ = nez(F[k])
        M = np.float32([[1, 0, bx - x], [0, 1, by - y]])
        w = cv2.warpAffine(F[k], M, (1920, 1080), borderMode=cv2.BORDER_REPLICATE)
        # masque : ce qui diffère de la base sous le nez (bouche, mâchoire) + le trait de bouche de la base
        dif = np.abs(w.astype(int) - base.astype(int)).max(2) > 40
        trait = base.max(2) < 120
        m = np.zeros(dif.shape, np.uint8)
        m[zy0:zy1, zx0:zx1] = ((dif | trait)[zy0:zy1, zx0:zx1]) * 255
        # garder seulement la grande zone autour de la bouche (pas le vert du pull)
        vert = alpha_vert(w) < 128
        m[vert] = 0
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(m)
        if n > 1:
            keep = np.zeros_like(m)
            for i in range(1, n):
                if st[i, 4] > 3000: keep[lab == i] = 255
            m = keep
        m = cv2.dilate(m, np.ones((15, 15), np.uint8))
        ell = np.zeros_like(m)   # pas les épaules : une ellipse autour de la bouche
        cv2.ellipse(ell, (int(bx), int(bbas + 110)), (235, 175), 0, 0, 360, 255, -1)
        m = np.minimum(m, ell)
        m = cv2.GaussianBlur(m, (0, 0), 6)
        m = np.minimum(m, tete[..., 3])
        cv2.imwrite(f'{out}/bouches/{nom}.png', np.dstack([despill(w), m]))
        info[nom] = {'image_kling': k, 'decalage': [bx - x, by - y]}
    # clignement : les yeux de l'image CLIGNE alignés sur les lunettes (le haut du visage bouge peu entre 0 et 16)
    f = F[CLIGNE]; d0 = (base.max(2) < 70).astype(np.float32); d1 = (f.max(2) < 70).astype(np.float32)
    r = cv2.matchTemplate(d1[280:780, 500:1420], d0[380:680, 620:1300], cv2.TM_CCOEFF_NORMED)
    _, _, _, ml = cv2.minMaxLoc(r); dx, dy = 620 - (ml[0] + 500), 380 - (ml[1] + 280)
    w = cv2.warpAffine(f, np.float32([[1, 0, dx], [0, 1, dy]]), (1920, 1080), borderMode=cv2.BORDER_REPLICATE)
    m = np.zeros(base.shape[:2], np.uint8); m[int(by - 260):int(by - 40), int(bx - 300):int(bx + 300)] = 255
    m = cv2.GaussianBlur(m, (0, 0), 10); m = np.minimum(m, tete[..., 3])
    cv2.imwrite(f'{out}/clignement.png', np.dstack([despill(w), m]))
    info['clignement'] = {'image_kling': CLIGNE, 'decalage': [dx, dy]}
    json.dump(info, open(f'{out}/marionnette.json', 'w'), indent=1, default=float)
    print('ok', info)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
