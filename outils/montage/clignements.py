"""Clips Wan Animate de Louloup : quand il cligne, ses yeux disparaissent (lunettes vides, blanches) -> refusé par Ivan (« bizarre dans les yeux »).
On repère ces images (peu de pixels de pupille brune dans la tête) et on les remplace par l'image correcte la plus proche."""
import cv2, numpy as np

def pupilles(f):
    g = f.astype(np.int32)
    key = (g[..., 1] > 150) & (g[..., 1] > g[..., 2] + 60) & (g[..., 1] > g[..., 0] + 60)
    ys, xs = np.where(~key)
    y0, h = ys.min(), ys.max() - ys.min()
    head = f[y0:y0 + int(0.33 * h)]
    hsv = cv2.cvtColor(head, cv2.COLOR_BGR2HSV)
    return int(((hsv[..., 2] < 120) & (hsv[..., 0] < 30) & (hsv[..., 1] > 80)).sum())

def mauvaises(frames, seuil=0.7):
    v = np.array([pupilles(f) for f in frames]); m = np.median(v)
    return [i for i, x in enumerate(v) if x < seuil * m]

def _tete(f):
    g = f.astype(np.int32)
    key = (g[..., 1] > 150) & (g[..., 1] > g[..., 2] + 60) & (g[..., 1] > g[..., 0] + 60)
    ys, xs = np.where(~key)
    return ys.min(), ys.max() - ys.min(), int(np.median(xs[ys < ys.min() + 0.3 * (ys.max() - ys.min())]))

def corriger(frames):
    """Remplace seulement la bande des yeux par celle de l'image correcte la plus proche (la bouche continue de bouger)."""
    bad = set(mauvaises(frames))
    donneurs = set(range(len(frames))) - set(mauvaises(frames, 0.9))   # yeux bien ouverts
    good = sorted(donneurs)
    out = list(frames)
    for i in bad:
        j = min(good, key=lambda k: (abs(k - i), k > i))
        y0, h, cx = _tete(frames[j])
        ya, yb = y0 + int(0.12 * h), y0 + int(0.29 * h)
        xa, xb = max(cx - 95, 0), min(cx + 95, frames[i].shape[1])
        m = np.zeros(frames[i].shape[:2], np.float32); m[ya:yb, xa:xb] = 1
        m = cv2.GaussianBlur(m, (0, 0), 4)[..., None]
        # recaler l'image voisine sur la tête de l'image à corriger (sinon lunettes en double)
        ra, rb = y0, y0 + int(0.45 * h)
        ga = cv2.cvtColor(frames[j][ra:rb, xa:xb], cv2.COLOR_BGR2GRAY).astype(np.float32)
        gb = cv2.cvtColor(frames[i][ra:rb, xa:xb], cv2.COLOR_BGR2GRAY).astype(np.float32)
        (dx, dy), _ = cv2.phaseCorrelate(ga, gb)
        M = np.float32([[1, 0, dx], [0, 1, dy]])
        don = cv2.warpAffine(frames[j], M, (frames[j].shape[1], frames[j].shape[0]), borderMode=cv2.BORDER_REPLICATE)
        m = cv2.warpAffine(m[..., 0], M, (m.shape[1], m.shape[0]))[..., None]
        out[i] = (don * m + frames[i] * (1 - m)).astype(np.uint8)
    return out, sorted(bad)
