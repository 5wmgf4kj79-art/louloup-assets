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

# ------------------------------------------------------------------ expressions composées (vraies images Kling uniquement)
def _brut(i):
    cap = cv2.VideoCapture(KLING); cap.set(cv2.CAP_PROP_POS_FRAMES, i); ok, f = cap.read(); return f

def aligner(base, autre, zone=(360, 660, 540, 1380)):
    """Transformation (ECC euclidienne) qui pose l'image `autre` sur `base` (zone des lunettes)."""
    y0, y1, x0, x1 = zone
    g1 = cv2.cvtColor(base, cv2.COLOR_BGR2GRAY)[y0:y1, x0:x1].astype(np.float32); g2 = cv2.cvtColor(autre, cv2.COLOR_BGR2GRAY)[y0:y1, x0:x1].astype(np.float32)
    M = np.eye(2, 3, dtype=np.float32)
    _, M = cv2.findTransformECC(g1, g2, M, cv2.MOTION_EUCLIDEAN, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), None, 5)
    T = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1]], np.float32); Ti = np.linalg.inv(T)
    A = Ti @ np.vstack([M, [0, 0, 1]]) @ T                    # base -> autre (coordonnées image entière)
    return cv2.warpAffine(autre, A[:2], (base.shape[1], base.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)

def verres(f, zone=(360, 680, 520, 1400)):
    """Masques de l'intérieur des 2 verres (gauche, droite à l'écran) : trous de la monture noire."""
    y0, y1, x0, x1 = zone; g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)[y0:y1, x0:x1]
    mont = (g < 45).astype(np.uint8) * 255; mont = cv2.morphologyEx(mont, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    cs, hi = cv2.findContours(mont, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); trous = []
    for k, c in enumerate(cs):
        if hi[0][k][3] >= 0 and cv2.contourArea(c) > 15000: trous.append(c)       # contour intérieur (trou) assez grand = un verre
    trous = sorted(trous, key=lambda c: cv2.boundingRect(c)[0])[:2]; masques = []
    for c in trous:
        m = np.zeros(f.shape[:2], np.uint8); cv2.fillConvexPoly(m, cv2.convexHull(c + np.array([x0, y0])), 255)   # enveloppe convexe : avale les traits collés à la monture
        masques.append(cv2.GaussianBlur(cv2.erode(m, np.ones((5, 5), np.uint8)), (7, 7), 0))
    return masques

def compose(base, yeux_fermes=(), source=15):
    """Image `base` avec les yeux listés (0 = gauche à l'écran, 1 = droite) pris fermés dans l'image `source` (clignement)."""
    b = _brut(base); s = aligner(b, _brut(source)); ms = verres(b); out = b.astype(np.float32)
    for k in yeux_fermes:
        m = (ms[k].astype(np.float32) / 255)[..., None]; out = out * (1 - m) + s.astype(np.float32) * m
    return out.clip(0, 255).astype(np.uint8)

def tete_composee(base, yeux_fermes=(), source=15):
    f = compose(base, yeux_fermes, source).astype(np.int16); b, g, r = f[..., 0], f[..., 1], f[..., 2]; vert = g - np.maximum(r, b)
    a = np.clip((55 - vert) / 30, 0, 1); a[:, :300] = 0; a[:, 1650:] = 0
    f[..., 1] = np.where(vert > 0, np.maximum(r, b), g)
    img = np.dstack([cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_BGR2RGB), (cv2.GaussianBlur(a.astype(np.float32), (3, 3), 0) * 255).astype(np.uint8)])
    im = oreilles(img); pil = Image.fromarray(im, 'RGBA'); return pil.crop(pil.getchannel('A').getbbox())

def detoure(f):
    """Image Kling BGR (1920x1080) -> RGBA détouré, oreilles complétées, recadré."""
    f = f.astype(np.int16); b, g, r = f[..., 0], f[..., 1], f[..., 2]; vert = g - np.maximum(r, b)
    a = np.clip((55 - vert) / 30, 0, 1); a[:, :300] = 0; a[:, 1650:] = 0
    f[..., 1] = np.where(vert > 0, np.maximum(r, b), g)
    img = np.dstack([cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_BGR2RGB), (cv2.GaussianBlur(a.astype(np.float32), (3, 3), 0) * 255).astype(np.uint8)])
    im = oreilles(img); pil = Image.fromarray(im, 'RGBA'); return pil.crop(pil.getchannel('A').getbbox())

def clin(i=32, oeil=1, S=4):
    """Clin d'œil : l'œil `oeil` (0 gauche / 1 droite à l'écran) fermé en arc heureux ⌒ (comme les yeux fermés des dessins d'Ivan)."""
    f = _brut(i); verre = verres(f)[oeil] > 128
    x, y, w, h = cv2.boundingRect(verre.astype(np.uint8))
    # tout l'intérieur du verre devient paupière (comme dans les images où il cligne : 14, 15, 130)
    m = cv2.GaussianBlur(cv2.erode(verre.astype(np.uint8) * 255, np.ones((3, 3), np.uint8)), (5, 5), 0).astype(np.float32)[..., None] / 255
    ex, ey, ew, eh = x + w * 0.08, y + h * 0.06, w * 0.84, h * 0.88
    # paupière : couleur crème des images où il cligne (image 15), léger dégradé
    yy = np.arange(f.shape[0], dtype=np.float32)[:, None, None]; t = np.clip((yy - ey) / max(eh, 1), 0, 1)
    paup = np.array([206, 222, 248], np.float32) * (0.97 + 0.03 * t)        # BGR
    out = f.astype(np.float32) * (1 - m) + paup * m
    # arc ⌒ + cil, dessiné en grand puis réduit (bords lisses)
    cx, cy = ex + ew / 2, ey + eh * 0.60; hw, hh = ew * 0.36, eh * 0.20
    lay = np.zeros((f.shape[0] * S, f.shape[1] * S), np.uint8)
    pts = [(cx + hw * u, cy - hh * (1 - u * u)) for u in np.linspace(-1, 1, 40)]
    sgn = 1 if oeil == 1 else -1
    cv2.polylines(lay, [np.round(np.array(pts) * S).astype(np.int32)], False, 255, 15 * S, cv2.LINE_AA)
    bx, by = (cx + sgn * hw, cy); cv2.line(lay, (int(bx * S), int(by * S)), (int((bx + sgn * 18) * S), int((by - 16) * S)), 255, 10 * S, cv2.LINE_AA)
    lay = cv2.resize(lay, (f.shape[1], f.shape[0]), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
    out = out * (1 - lay) + np.array([36, 26, 32], np.float32) * lay
    return out.clip(0, 255).astype(np.uint8)
