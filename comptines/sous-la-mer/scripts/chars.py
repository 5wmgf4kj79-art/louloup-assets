"""Personnages animés (Kaggle, fond vert ou magenta) incrustés sur le décor de la chanson.
Le personnage est centré et grand (hauteur ~72 % de l'écran), le décor légèrement flouté, zoom lent."""
import numpy as np, cv2
import config as CFG
from chroma import key_bgr, clean_alpha

W, H = 1920, 1080
BOX_H, BOX_W, CY = 0.68, 0.68, 515
_bg = cv2.GaussianBlur(cv2.imread(CFG.DECOR), (0, 0), 5).astype(np.float32)
_cache = {}

def _load(n):
    cap = cv2.VideoCapture(f'{CFG.ANIM}/{n}.mp4'); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(f)
    keyed = [key_bgr(f) for f in fr]
    al = [clean_alpha(a) for _, a in keyed]
    union = np.max(np.stack(al), 0) > 0.5
    ys, xs = np.where(union); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    s = min(BOX_H * H / (y1 - y0), BOX_W * W / (x1 - x0))
    pad = 6; y0, x0 = max(0, y0 - pad), max(0, x0 - pad); y1, x1 = min(fr[0].shape[0], y1 + pad), min(fr[0].shape[1], x1 + pad)
    cw, ch = int((x1 - x0) * s), int((y1 - y0) * s)
    px, py = (W - cw) // 2, CY - ch // 2
    out = []
    for (bgr, _), a in zip(keyed, al):
        c = cv2.resize(bgr[y0:y1, x0:x1], (cw, ch), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
        m = cv2.resize(cv2.GaussianBlur(a[y0:y1, x0:x1], (3, 3), 0), (cw, ch), interpolation=cv2.INTER_LINEAR)[..., None]
        out.append((c, m))
    return out, (px, py, cw, ch)

def frames(n):
    if n not in _cache:
        if len(_cache) >= 2: _cache.pop(next(iter(_cache)))   # mémoire : 2 personnages max
        _cache[n] = _load(n)
    return _cache[n]

def char_frame(n, lt, dur=None, fps=16):
    fr, (px, py, cw, ch) = frames(n)
    c, m = fr[int(lt * fps) % len(fr)]
    out = _bg.copy()
    # zone visible
    y0, y1 = max(py, 0), min(py + ch, H); x0, x1 = max(px, 0), min(px + cw, W)
    cc = c[y0 - py:y1 - py, x0 - px:x1 - px]; mm = m[y0 - py:y1 - py, x0 - px:x1 - px]
    out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - mm) + cc * mm
    out = out.astype(np.uint8)
    if dur:   # zoom lent +4 % pendant le plan
        z = 1 + 0.04 * min(1, lt / dur); w, h = int(W / z), int(H / z)
        x, y = (W - w) // 2, (H - h) // 2
        out = cv2.resize(out[y:y + h, x:x + w], (W, H), interpolation=cv2.INTER_LINEAR)
    return out
