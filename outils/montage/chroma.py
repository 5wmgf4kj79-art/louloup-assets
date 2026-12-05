"""Détourage chroma (fond vert, ou magenta pour un personnage vert). Alpha doux + suppression du débordement.
Usage module : rgba = key_bgr(img_bgr) -> (bgr nettoyé uint8, alpha float 0..1)
Usage CLI : python chroma.py entree.png sortie.png  (détoure une image d'Ivan, garde la plus grande forme)"""
import sys, numpy as np, cv2

def bg_kind(img):
    h, w = img.shape[:2]
    b = np.concatenate([img[:8].reshape(-1, 3), img[-8:].reshape(-1, 3), img[:, :8].reshape(-1, 3), img[:, -8:].reshape(-1, 3)]).astype(int)
    m = np.median(b, 0)  # BGR
    return 'magenta' if m[2] > m[1] + 60 and m[0] > m[1] + 60 else 'vert'

def key_bgr(img, kind=None, lo=25, hi=70):
    kind = kind or bg_kind(img)
    f = img.astype(np.int32); b, g, r = f[..., 0], f[..., 1], f[..., 2]
    if kind == 'vert':
        d = g - np.maximum(r, b)                     # dominance du vert
        a = np.clip((hi - d) / (hi - lo), 0, 1)
        ratio = d / (g + 1.0)                        # vert sombre dans les recoins (ombres)
        a = np.minimum(a, np.where(g > 18, np.clip((0.55 - ratio) / 0.2, 0, 1), 1))
        spill = g > np.maximum(r, b)
        g2 = np.where(spill, np.maximum(r, b), g)
        f[..., 1] = g2
    else:
        m = np.minimum(r, b); d = m - g
        a = np.clip((hi - d) / (hi - lo), 0, 1)
        ratio = d / (m + 1.0)
        a = np.minimum(a, np.where(m > 18, np.clip((0.55 - ratio) / 0.2, 0, 1), 1))
        spill = m > g
        f[..., 2] = np.where(spill, r - (m - g), r); f[..., 0] = np.where(spill, b - (m - g), b)
    return np.clip(f, 0, 255).astype(np.uint8), a.astype(np.float32)

def clean_alpha(a, keep_big=True):
    """Garde la plus grande forme + les formes collées / assez grandes, bouche les petits trous."""
    m = (a > 0.5).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n > 1 and keep_big:
        big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); A = st[big, cv2.CC_STAT_AREA]
        keep = np.zeros(n, bool); keep[big] = True
        for k in range(1, n):
            if st[k, cv2.CC_STAT_AREA] > A * 0.02: keep[k] = True
        mk = keep[lab].astype(np.uint8)
        mk = cv2.dilate(mk, np.ones((5, 5), np.uint8))
        a = a * mk
    return a

if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    img = cv2.imread(src)
    bgr, a = key_bgr(img); a = clean_alpha(a)
    a = cv2.GaussianBlur(a, (3, 3), 0)
    ys, xs = np.where(a > 0.05); pad = 12
    y0, y1, x0, x1 = max(0, ys.min() - pad), min(a.shape[0], ys.max() + pad), max(0, xs.min() - pad), min(a.shape[1], xs.max() + pad)
    out = np.dstack([bgr, (a * 255).astype(np.uint8)])[y0:y1, x0:x1]
    cv2.imwrite(dst, out); print(dst, bg_kind(img), out.shape)
