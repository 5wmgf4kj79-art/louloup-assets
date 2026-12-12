"""Détourages HD de Louloup dans ses tenues, pour les bannières (5 déc.).
Sources : clips Kaggle (fond vert) espace 640x368 -> ESRGAN x4 ; plongeur HD 2560x1472 ; explorateur jungle (webp sur décor) -> rembg isnet-anime.
JAMAIS la tenue de professeur / micro (ferme). Usage : python3 tenues.py [noms...] -> comptines/chaine/tenues/<nom>.png"""
import os, sys, numpy as np, cv2, torch
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'montage'))
A = os.path.join(HERE, '..', '..', 'comptines'); OUT = os.path.join(A, 'chaine', 'tenues')
ESP = os.path.join(A, 'espace', 'anim', 'louloup'); MER = '/home/user/work_mer/clips_hd'
JUN = os.path.join(A, 'dans-la-jungle', 'depot', 'originaux')

def frame(p, f):
    c = cv2.VideoCapture(p); c.set(1, f); ok, im = c.read(); assert ok, (p, f); return im

_m = None
def x4(bgr):
    global _m
    import upscale_esrgan as U
    if _m is None: _m = U.charger(); torch.set_num_threads(8)
    with torch.no_grad():
        x = torch.from_numpy(bgr[..., ::-1].copy()).permute(2, 0, 1).float()[None] / 255
        y = _m(x)[0].clamp(0, 1).permute(1, 2, 0).numpy()[..., ::-1]
    return (y * 255 + 0.5).astype(np.uint8)

def garder(a, trous=0.004):
    """Plus grande forme (+ morceaux collés > 0.3 %), petits trous intérieurs bouchés (gadgets verts de la tenue)."""
    m = (a > 0.5).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    big = st[1:, cv2.CC_STAT_AREA].max(); ok = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 0.003 * big]
    m = np.isin(lab, ok).astype(np.uint8)
    inv = 1 - m; n, lab, st, _ = cv2.connectedComponentsWithStats(inv, 4); H, W = m.shape
    for i in range(1, n):
        x, y, w, h, s = st[i]
        if x > 0 and y > 0 and x + w < W and y + h < H and s < trous * big: m[lab == i] = 1; a[lab == i] = 1
    keep = cv2.dilate(m, np.ones((5, 5), np.uint8)); return a * keep, m

def cle_vert(bgr, t0=30, t1=80, partout=False):
    """partout=True : enlève le vert sur toute l'image (tenue sans vert : astronaute) — sinon seulement au bord (gadget vert du plongeur)."""
    b, g, r = [bgr[..., i].astype(np.float32) for i in range(3)]
    v = g - np.maximum(r, b); a = np.clip((t1 - v) / (t1 - t0), 0, 1); a, m = garder(a)
    bord = True if partout else cv2.dilate((a < 0.995).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    g2 = np.where(bord, np.minimum(g, np.maximum(r, b) + 6), g)          # pas de liseré vert
    rgb = np.dstack([r, g2, b]).clip(0, 255).astype(np.uint8)
    if partout:   # bouts des gants verdâtres (reflet du fond vert dans l'animation) -> gris neutre
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV); m = (hsv[..., 0] >= 45) & (hsv[..., 0] <= 97) & (hsv[..., 1] > 50)
        m = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        Y = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]).astype(np.float32)
        gris = np.dstack([Y - 4, Y, Y + 10]).clip(0, 255).astype(np.uint8); rgb[m] = gris[m]
    return rogner(np.dstack([rgb, (a * 255).astype(np.uint8)]))

def rogner(rgba, pad=4):
    ys, xs = np.where(rgba[..., 3] > 8); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    return Image.fromarray(rgba[max(0, y0 - pad):y1 + pad + 1, max(0, x0 - pad):x1 + pad + 1])

def clip_esp(nom, f, box=None):
    im = frame(os.path.join(ESP, nom + '.mp4'), f)
    if box: im = im[box[1]:box[3], box[0]:box[2]]
    return cle_vert(x4(im), partout=True)

def clip_mer(nom, f):
    return cle_vert(frame(os.path.join(MER, nom + '.mp4'), f))

def jungle(fichier, box=None):
    from rembg import remove, new_session
    im = cv2.imread(os.path.join(JUN, fichier))
    if box: im = im[box[1]:box[3], box[0]:box[2]]
    s = new_session('isnet-anime'); a = np.array(remove(Image.fromarray(im[..., ::-1]), session=s, only_mask=True)).astype(np.float32) / 255
    a, m = garder(a, trous=0.0)
    big = x4(im); A4 = cv2.resize(a, (big.shape[1], big.shape[0]), interpolation=cv2.INTER_CUBIC)
    A4 = np.clip((A4 - 0.5) * 3 + 0.5, 0, 1)                             # bord net après agrandissement
    return rogner(np.dstack([big[..., ::-1], (A4 * 255).astype(np.uint8)]))

POSES = {
    # pas d'astronaute qui saute : les images du saut (clip 640x368) sont floues (bougé) -> refusé à l'œil le 5 déc.
    'astro_coucou': lambda: clip_esp('1_attente_coucou', 72),
    'astro_pouce':  lambda: clip_esp('3_reflechit_pouce', 72),
    'plongeur_saute':  lambda: clip_mer('4_applaudit_saute', 92),
    'plongeur_pouce':  lambda: clip_mer('3_reflechit_pouce', 72),
    'plongeur_coucou': lambda: clip_mer('1_attente_coucou', 72),
    'explo_coucou':   lambda: jungle('planche_louloup.webp', (0, 0, 960, 540)),
    'explo_applaudit': lambda: jungle('louloup_applaudit.webp'),
}

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for n in (sys.argv[1:] or POSES):
        im = POSES[n](); im.save(os.path.join(OUT, n + '.png')); print(n, im.size)
