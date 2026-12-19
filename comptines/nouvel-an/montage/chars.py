"""Personnages animés (Kaggle, fond vert ou magenta) incrustés sur le décor de la chanson.
Le personnage est centré et grand (hauteur ~72 % de l'écran), le décor légèrement flouté, zoom lent."""
import numpy as np, cv2
import config as CFG
from chroma import key_bgr, clean_alpha

W, H = 1920, 1080
BOX_H, BOX_W, CY = 0.68, 0.68, 515
_bg = cv2.GaussianBlur(cv2.imread(CFG.DECOR), (0, 0), 5).astype(np.float32)
_cache = {}

def _read(path):
    cap = cv2.VideoCapture(path); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(f)
    return fr

def _load(n):
    """Action principale n.mp4 + 2e action n_b.mp4 (si elle existe), même cadrage pour les deux (pas de saut de taille)."""
    import os
    clips = {'a': _read(f'{CFG.ANIM}/{n}.mp4')}
    if os.path.exists(f'{CFG.ANIM}/{n}_b.mp4'): clips['b'] = _read(f'{CFG.ANIM}/{n}_b.mp4')
    keyed = {k: [key_bgr(f) for f in fr] for k, fr in clips.items()}
    al = {k: [clean_alpha(a) for _, a in v] for k, v in keyed.items()}
    union = np.max(np.stack([a for v in al.values() for a in v]), 0) > 0.5
    ys, xs = np.where(union); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    s = min(BOX_H * H / (y1 - y0), BOX_W * W / (x1 - x0))
    fr0 = clips['a'][0]
    coupe = y0 <= 2   # le personnage sort par le haut du clip (saut, envol) : le haut du clip = le haut de l'écran, sinon la tête disparaît au milieu du décor
    pad = 6; y0, x0 = max(0, y0 - pad), max(0, x0 - pad); y1, x1 = min(fr0.shape[0], y1 + pad), min(fr0.shape[1], x1 + pad)
    if coupe:
        sol = CY + BOX_H * H / 2                     # pieds au même niveau que les autres personnages
        s = min(sol / (y1 - y0), BOX_W * W / (x1 - x0))
    cw, ch = int((x1 - x0) * s), int((y1 - y0) * s)
    px, py = (W - cw) // 2, (int(sol) - ch if coupe else CY - ch // 2)
    out = {}
    for k in clips:
        out[k] = []
        for (bgr, _), a in zip(keyed[k], al[k]):
            c = cv2.resize(bgr[y0:y1, x0:x1], (cw, ch), interpolation=cv2.INTER_LANCZOS4)   # uint8 (mémoire)
            m = (np.clip(cv2.resize(cv2.GaussianBlur(a[y0:y1, x0:x1], (3, 3), 0), (cw, ch), interpolation=cv2.INTER_LINEAR), 0, 1) * 255).astype(np.uint8)[..., None]
            out[k].append((c, m))
    return out, (px, py, cw, ch)

def frames(n):
    if n not in _cache:
        if len(_cache) >= 2: _cache.pop(next(iter(_cache)))   # mémoire : 2 personnages max
        _cache[n] = _load(n)
    return _cache[n]

def char_frame(n, lt, dur=None, fps=16, mode='ab'):
    """mode 'ab' : boucles entières en alternance action 1 / action 2 (sans coupure : même image au début et à la fin).
    mode 'a' ou 'b' : une seule action."""
    clips, (px, py, cw, ch) = frames(n)
    L = len(clips['a']) - 1          # 80 images utiles (l'image 80 = l'image 0)
    i = int(lt * fps)
    if mode == 'ab' and 'b' in clips: k = 'a' if (i // L) % 2 == 0 else 'b'
    elif mode == 'b' and 'b' in clips: k = 'b'
    else: k = 'a'
    c, m = clips[k][i % L]
    out = _bg.copy()
    y0, y1 = max(py, 0), min(py + ch, H); x0, x1 = max(px, 0), min(px + cw, W)
    cc = c[y0 - py:y1 - py, x0 - px:x1 - px]; mm = m[y0 - py:y1 - py, x0 - px:x1 - px]
    out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - mm) + cc * mm
    out = out.astype(np.uint8)
    if dur:   # zoom lent +4 % pendant le plan
        z = 1 + 0.04 * min(1, lt / dur); w, h = int(W / z), int(H / z)
        x, y = (W - w) // 2, (H - h) // 2
        out = cv2.resize(out[y:y + h, x:x + w], (W, H), interpolation=cv2.INTER_LINEAR)
    return out
