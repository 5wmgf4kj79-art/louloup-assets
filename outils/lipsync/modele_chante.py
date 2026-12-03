"""Modèle de base qui chante (3 déc.) : la vidéo de pose d'Ivan (Louloup en pied, sans tenue, pour le robot Kaggle)
reçoit la bouche Kling choisie par la méthode v9 (lipsync_fluide.Tete). Le robot Kaggle (Wan Animate 2) recopie
ensuite gestes + bouche sur Louloup en tenue.
python modele_chante.py base.mp4 vocals.wav mots.json chanson.mp3 t0 t1 sortie.mp4 [zoom]"""
import sys, os, json, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lipsync_fluide import Tete
from bouche_sur_clip import bouche_kling, remplir_trous
from suivi_tete import reperes
from preparer_bouches import nez as nez_kling
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../comptines/louloup-bouches')

def lire(p):
    cap = cv2.VideoCapture(p); F = []
    while True:
        ok, f = cap.read()
        if not ok: return F
        F.append(f)

def nez_blob(f, k=15):
    """nez noir (plus grosse tache sombre compacte) -> (x, y, w, h)"""
    dark = (f.max(2) < 70).astype(np.uint8)
    d2 = cv2.morphologyEx(dark, cv2.MORPH_OPEN, np.ones((k, k), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(d2)
    best = None
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if y > f.shape[0] * 0.65 or w > 2.5 * h or h > 1.5 * w: continue
        if best is None or a > best[4]: best = st[i]
    return best[:4].astype(float)

def effacer(img, nx, nb, nw):
    """efface le sourire d'origine sous le nez (nx = centre du nez, nb = bas du nez, nw = largeur du nez)"""
    c = img.astype(int); r, g, b = c[..., 2], c[..., 1], c[..., 0]
    encre = (c.max(2) < 140) | ((r - g > 35) & (r > 120))
    zone = np.zeros(img.shape[:2], np.uint8)
    cv2.ellipse(zone, (int(nx - 0.2 * nw), int(nb + 0.2 * nw)), (int(1.55 * nw), int(0.62 * nw)), 0, 0, 360, 255, -1)
    zone[:int(nb + 0.05 * nw), int(nx - 0.6 * nw):int(nx + 0.6 * nw)] = 0     # pas le nez
    vert = (g > 150) & (g - r > 60)                                            # ne jamais effacer vers le fond vert
    m = (encre & (zone > 0)).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((5, 5), np.uint8)) & zone
    m[cv2.dilate(vert.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0] = 0
    return cv2.inpaint(img, m, 7, cv2.INPAINT_TELEA)

def main(base, wav, mots, mix, t0, t1, sortie, zoom='1'):
    t0, t1, zoom = float(t0), float(t1), float(zoom)
    T = Tete(f'{B}/kling_parle.mp4', f'{B}/ouverture_v2.json', wav, mots, t0, t1)
    K = T.F; N = len(T)
    Fb = lire(base); nb_ = len(Fb)
    idx = [(i % (2 * nb_ - 2)) for i in range(N)]; idx = [k if k < nb_ else 2 * nb_ - 2 - k for k in idx]   # aller-retour
    nz = np.array([nez_blob(Fb[k]) for k in idx])
    g = np.exp(-0.5 * (np.arange(-4, 5) / 1.5) ** 2); g /= g.sum()
    nz = np.stack([np.convolve(np.pad(nz[:, j], 4, mode='edge'), g, 'valid') for j in range(4)], 1)
    nw_ref = np.median(nz[:, 2])
    # Kling : écart des verres (échelle) et nez, par image
    cache = {}
    def kinfo(k):
        if k not in cache:
            kf = K[k]; x, y, yb = nez_kling(kf)
            r = reperes(kf)
            dl = np.hypot(*(r[1] - r[0])) if r is not None else 397.0      # yeux fermés : écart moyen des verres
            cache[k] = (dl, x, yb, bouche_kling(kf, dl))
        return cache[k]
    dl_med = 397.0
    H, W = Fb[0].shape[:2]
    tmp = sortie + '.v.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24',
                          '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '14', tmp], stdin=subprocess.PIPE)
    for i in range(N):
        f = Fb[idx[i]]; x, y, w, h = nz[i]
        nx, nb, nw = x + w / 2, y + h, nw_ref
        img = effacer(f, nx, nb, nw)
        k = int(round(T.pos[i])); dl, kx, kyb, km = kinfo(k)
        s = nw / 165.0 * dl_med / dl * 1.12              # nez Kling ≈ 165 px ; sourire du modèle un peu plus large
        A = np.array([[s * 1.0, 0], [0, s]])
        t = np.array([nx - 0.12 * nw, nb + 0.02 * nw]) - A @ np.array([kx, kyb + 6.0])
        M = np.float32(np.hstack([A, t[:, None]]))
        wb = cv2.warpAffine(K[k], M, (W, H), flags=cv2.INTER_AREA)
        wm = cv2.warpAffine(km, M, (W, H), flags=cv2.INTER_LINEAR)
        wm = cv2.GaussianBlur(wm, (0, 0), 0.8).astype(np.float32)[..., None] / 255
        fr = (img * (1 - wm) + wb * wm).astype(np.uint8)
        if zoom > 1:
            cw, ch = int(W / zoom), int(H / zoom); cx = int(np.clip(nx - cw / 2, 0, W - cw)); cy = int(np.clip(nb - 0.42 * ch, 0, H - ch))
            fr = cv2.resize(fr[cy:cy + ch, cx:cx + cw], (W, H), interpolation=cv2.INTER_CUBIC)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-ss', str(t0), '-t', str(N / 24), '-i', mix, '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', sortie]); os.remove(tmp)

if __name__ == '__main__': main(*sys.argv[1:])
