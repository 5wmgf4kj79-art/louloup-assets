# Louloup net (clips agrandis x4 et détourés en grand) dans render_chanson + lecture de la nouvelle Chanson seule
import os, cv2, numpy as np
def install(R):
    HD = os.environ['LOULOUP_HD']
    cache = {}   # chargé seulement quand on s'en sert (mémoire)
    def lou_hd(clip, i, mir=False):
        if clip not in cache: cache[clip] = (R.load(f'{HD}/{clip}.mp4'), [x[:, :, 0] for x in R.load(f'{HD}/{clip}_alpha.mp4')])
        col, al = cache[clip]; i = min(i, len(col) - 1)
        out = R.bg.copy(); y0, y1 = max(R.LY, 0), min(R.LY + R.LH, R.H)
        f = col[i][y0 - R.LY:y1 - R.LY].astype(np.float32); a = (al[i][y0 - R.LY:y1 - R.LY].astype(np.float32) / 255)[..., None]
        out[y0:y1, R.LX:R.LX + R.LW] = out[y0:y1, R.LX:R.LX + R.LW] * (1 - a) + f * a
        return out.astype(np.uint8)
    R.lou_frame_idx = lou_hd
_cap = {'c': None, 'n': -1}
def chanson_frame(i):   # image i de la nouvelle Chanson seule (vidéo sans son)
    if _cap['c'] is None: _cap['c'] = cv2.VideoCapture(os.environ['LOULOUP_CHANSON'])
    if i != _cap['n'] + 1: _cap['c'].set(cv2.CAP_PROP_POS_FRAMES, i)
    ok, f = _cap['c'].read(); _cap['n'] = i; return f
