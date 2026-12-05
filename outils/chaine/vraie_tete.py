"""Vraie tête de Louloup (gros plan Kling, lunettes, sans tenue) -> détourage propre, pointes des oreilles reconstruites."""
import numpy as np, cv2
from PIL import Image, ImageFilter
KLING = '/home/user/louloup-assets/comptines/louloup-bouches/kling_parle.mp4'

def image_kling(i):
    cap = cv2.VideoCapture(KLING); cap.set(cv2.CAP_PROP_POS_FRAMES, i); ok, f = cap.read()
    f = f.astype(np.int16); b, g, r = f[..., 0], f[..., 1], f[..., 2]; vert = g - np.maximum(r, b)
    a = np.clip((55 - vert) / 30, 0, 1); a[:, :300] = 0; a[:, 1650:] = 0
    f[..., 1] = np.where(vert > 0, np.maximum(r, b), g)
    rgb = cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_BGR2RGB)
    a = cv2.GaussianBlur(a.astype(np.float32), (3, 3), 0)
    return np.dstack([rgb, (a * 255).astype(np.uint8)])

def segments(row):
    xs = np.where(row > 128)[0]; segs = []
    if len(xs) == 0: return segs
    st = pr = xs[0]
    for x in xs[1:]:
        if x != pr + 1: segs.append((st, pr)); st = x
        pr = x
    segs.append((st, pr)); return segs

def oreilles(img, pad=60):
    """Prolonge vers le haut les 2 oreilles coupées au bord de l'image (bords extrapolés, ligne 1 recopiée en rétrécissant)."""
    H, W = img.shape[:2]; out = np.zeros((H + pad, W, 4), np.uint8); out[pad:] = img
    a = img[..., 3]; segs0 = segments(a[1])
    for (x0, x1) in segs0:
        L, R = [], []
        for y in range(1, 26):
            s = [sg for sg in segments(a[y]) if sg[1] >= x0 - 40 and sg[0] <= x1 + 40]
            if s: L.append((y, s[0][0])); R.append((y, s[0][1]))
        yl = np.array([p[0] for p in L], float)
        pl = np.polyfit(yl, [p[1] for p in L], 1); pr = np.polyfit(yl, [p[1] for p in R], 1)
        src = img[1, x0:x1 + 1].astype(np.float32)
        for k in range(1, pad):
            y = 1 - k; l, r = np.polyval(pl, y), np.polyval(pr, y)
            w = r - l
            if w < 3: break
            xs = np.arange(int(np.floor(l)), int(np.ceil(r)) + 1); t = (xs - l) / max(w, 1e-3)
            t = np.clip(t, 0, 1) * (len(src) - 1); i0 = np.floor(t).astype(int); i1 = np.minimum(i0 + 1, len(src) - 1); fr = (t - i0)[:, None]
            row = src[i0] * (1 - fr) + src[i1] * fr
            # bord doux + pointe arrondie (alpha réduit tout en haut)
            edge = np.minimum(xs - l, r - xs).clip(0, 1.5) / 1.5
            row[:, 3] = row[:, 3] * edge * min(1.0, w / 10)
            out[pad + y, xs] = row.clip(0, 255).astype(np.uint8)
    return out

def tete(i, bas=1080):
    """RGBA recadré : tête + haut du torse, coupé en bas par une courbe douce (buste)."""
    im = oreilles(image_kling(i)); pad = im.shape[0] - 1080
    im = im[:pad + bas].copy(); H, W = im.shape[:2]
    pil = Image.fromarray(im, 'RGBA'); bb = pil.getchannel('A').getbbox(); return pil.crop(bb)
