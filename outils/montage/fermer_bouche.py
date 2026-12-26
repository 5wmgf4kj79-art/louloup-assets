"""Règle 40 (Ivan, 24 déc.) : les amis gardent la bouche fermée pendant la voix.
Quand une animation Kaggle ouvre la bouche, on colle à la place le sourire fermé de la 1re image, suivi image par image (déplacement, rotation, taille).
Usage : fermer_bouche.py entree.mp4 sortie.mp4 cx cy rx ry [i0 i1] [bas=0] [rayon=150] [ref=0 : image au sourire fermé]   (rayon petit = suit seulement la tête ; centre et demi-tailles de la bouche sur l'image 0 ; bas = la zone descend plus bas de n px)
Toujours regarder toutes les images corrigées ensuite (une main qui passe devant la bouche serait effacée)."""
import cv2, sys, numpy as np, subprocess
def lire(p):
    c = cv2.VideoCapture(p); o = []
    while True:
        k, f = c.read()
        if not k: return o, c.get(cv2.CAP_PROP_FPS)
        o.append(f)
def suivi(F, cx, cy, rx, ry, rayon=150):
    """Matrices affines image 0 -> image i, à partir de points du corps autour du visage (yeux et bouche exclus par RANSAC)."""
    g = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in F]; b, gr, r = [F[0][..., k].astype(int) for k in range(3)]
    corps = (~((gr > 150) & (gr > r + 60) & (gr > b + 60))).astype(np.uint8) * 255
    m = np.zeros_like(corps); cv2.circle(m, (cx, cy - 40), rayon, 255, -1); cv2.ellipse(m, (cx, cy), (int(rx * 1.3), int(ry * 1.6)), 0, 0, 360, 0, -1); m &= corps
    p = cv2.goodFeaturesToTrack(g[0], 300, .004, 5, mask=m); A = np.float32([[1, 0, 0], [0, 1, 0]]); out = [A]
    for i in range(1, len(F)):
        pr = cv2.transform(p, A)                       # on repart toujours de l'image 0 (pas de dérive), prédiction = image d'avant
        q, st, _ = cv2.calcOpticalFlowPyrLK(cv2.warpAffine(g[0], A, g[0].shape[::-1], borderMode=cv2.BORDER_REPLICATE), g[i], pr, pr.copy(), winSize=(25, 25), maxLevel=3, flags=cv2.OPTFLOW_USE_INITIAL_FLOW)
        ok = st.ravel() == 1; w = np.linalg.norm(p.reshape(-1, 2) - (cx, cy), axis=1)
        B, inl = cv2.estimateAffine2D(p[ok], q[ok], ransacReprojThreshold=2.0, maxIters=5000)
        if B is not None and inl.sum() > 12: A = B.astype(np.float32)
        out.append(A)
    return out
def fermer(F, cx, cy, rx, ry, i0=0, i1=None, bas=0, rayon=150):
    M = suivi(F, cx, cy, rx, ry, rayon); h, w = F[0].shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); S = []
    dy = yy - cy; e = ((xx - cx) / rx) ** 2 + (dy / np.where(dy > 0, ry + bas, ry)) ** 2
    m0 = np.clip((1.0 - e) * 4, 0, 1); an = np.clip((1.45 - e) * 6, 0, 1) * np.clip((e - 1.0) * 6, 0, 1) * (dy < ry * .5)
    ref = F[0].astype(np.float32); i1 = len(F) if i1 is None else i1
    for i, f in enumerate(F):
        if not (i0 <= i < i1): S.append(f); continue
        W = lambda a: cv2.warpAffine(a, M[i], (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        r, m, a = W(ref), np.clip(W(m0), 0, 1)[..., None], W(an) > .5
        d = np.median(f[a].astype(np.float32) - r[a], 0) if a.any() else 0       # même teinte que l'image
        S.append(np.clip(f * (1 - m) + (r + np.clip(d, -25, 25)) * m, 0, 255).astype(np.uint8))
    return S, M
def ecrire(p, F, fps):
    h, w = F[0].shape[:2]
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-crf', '8', '-pix_fmt', 'yuv420p', p], input=b''.join(f.tobytes() for f in F), check=True)
if __name__ == '__main__':
    a = [x for x in sys.argv[3:] if '=' not in x]; bas, ray, ref = [next((int(x.split('=')[1]) for x in sys.argv if x.startswith(k)), v) for k, v in (('bas=', 0), ('rayon=', 150), ('ref=', 0))]
    F, fps = lire(sys.argv[1]); i0, i1 = map(int, a[4:6]) if len(a) > 5 else (0, len(F))
    S, M = fermer(F[ref:], *map(int, a[:4]), i0 - ref, i1 - ref, bas=bas, rayon=ray); ecrire(sys.argv[2], F[:ref] + S, fps)
