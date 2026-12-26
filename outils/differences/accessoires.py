"""Différences « créatives » (Ivan, 15 déc. : « sois créatif sur les différences », ex. 3 boules de Noël sur le sapin) :
petits détails dessinés sur un personnage (lunettes, moustache, bonnet de Noël, nœud, boules), une partie du personnage
qui change de couleur (écharpe, potion, ruban…), et un élément du décor qui change (le feu devient bleu, la lune jaune…).
Style dessin animé : formes pleines, contour foncé, reflet blanc. Tout est dessiné en ×4 puis réduit (bords nets)."""
import numpy as np, cv2
from PIL import Image, ImageDraw

SS = 4                      # suréchantillonnage
CONTOUR = (45, 28, 20, 255)

def _canvas(im):
    return Image.new('RGBA', (im.width * SS, im.height * SS), (0, 0, 0, 0))

def _finish(im, layer):
    layer = layer.resize(im.size, Image.LANCZOS); out = im.copy(); out.alpha_composite(layer); return out

def lunettes(im, yeux, r):
    """Lunettes rondes noires (comme Louloup). yeux = [(u, v), (u, v)] (0-1 dans l'image), r = rayon / largeur image."""
    L = _canvas(im); d = ImageDraw.Draw(L); W, H = L.size; R = r * W; ep = max(6, int(R * 0.24))
    pts = [(u * W, v * H) for u, v in yeux]
    for x, y in pts:
        d.ellipse((x - R, y - R, x + R, y + R), fill=(200, 230, 255, 55), outline=(20, 20, 25, 255), width=ep)
        d.arc((x - R * 0.62, y - R * 0.62, x + R * 0.62, y + R * 0.62), 200, 250, fill=(255, 255, 255, 200), width=max(3, ep // 2))
    (x1, y1), (x2, y2) = pts
    a = np.arctan2(y2 - y1, x2 - x1); ca, sa = np.cos(a), np.sin(a)
    p1 = (x1 + ca * R, y1 + sa * R); p2 = (x2 - ca * R, y2 - sa * R); mid = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2 - R * 0.18)
    d.line([p1, mid, p2], fill=(20, 20, 25, 255), width=ep, joint='curve')
    return _finish(im, L)

def moustache(im, u, v, w):
    """Moustache en guidon : 2 traits de pinceau épais au centre, fins et recourbés vers le haut au bout. Centre (u, v), largeur w."""
    L = _canvas(im); d = ImageDraw.Draw(L); W, H = L.size; cx, cy = u * W, v * H; half = w * W / 2
    lw = max(5, half * 0.06)
    for couche in (0, 1):                                     # 0 = contour foncé, 1 = remplissage
        for s in (-1, 1):
            for t in np.linspace(0, 1, 90):
                x = cx + s * half * (0.06 + 0.80 * t)
                y = cy + half * 0.16 * np.sin(np.pi * min(t / 0.75, 1)) - half * 0.10 * t - half * 0.55 * max(0.0, t - 0.72) ** 1.4 * 3
                r = half * (0.21 * (1 - t) ** 0.8 + 0.035)
                if couche == 0: r += lw
                c = CONTOUR if couche == 0 else (82, 50, 28, 255)
                d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    return _finish(im, L)

def bonnet(im, u, v, w, pente=-18):
    """Bonnet de Noël rouge (bord blanc + pompon), bord du bas centré en (u, v), largeur w."""
    B = Image.new('RGBA', (1000, 900), (0, 0, 0, 0)); d = ImageDraw.Draw(B); lw = 18
    d.polygon([(150, 700), (850, 700), (720, 300), (560, 120), (300, 330)], fill=(214, 40, 48, 255), outline=CONTOUR)
    d.line([(150, 700), (300, 330), (560, 120), (720, 300), (850, 700)], fill=CONTOUR, width=lw, joint='curve')
    d.line([(560, 120), (760, 210)], fill=(214, 40, 48, 255), width=90)          # pointe qui retombe
    d.ellipse((700, 140, 860, 300), fill=(250, 250, 250, 255), outline=CONTOUR, width=lw)   # pompon
    d.rounded_rectangle((90, 620, 910, 790), 80, fill=(250, 250, 250, 255), outline=CONTOUR, width=lw)  # bord blanc
    B = B.rotate(pente, resample=Image.BICUBIC, expand=True)
    L = _canvas(im); W, H = L.size; bw = int(w * W); bh = int(B.height * bw / B.width); B = B.resize((bw, bh), Image.LANCZOS)
    L.alpha_composite(B, (int(u * W - bw / 2), int(v * H - bh * 0.80)))
    return _finish(im, L)

def noeud(im, u, v, w, couleur=(220, 38, 50, 255)):
    """Nœud de ruban (2 boucles + 2 pans), centré en (u, v), largeur w."""
    B = Image.new('RGBA', (1000, 700), (0, 0, 0, 0)); d = ImageDraw.Draw(B); lw = 18
    for s in (-1, 1):
        d.polygon([(500, 330), (500 + s * 380, 120), (500 + s * 450, 330), (500 + s * 380, 520)], fill=couleur, outline=CONTOUR)
        d.line([(500, 330), (500 + s * 380, 120), (500 + s * 450, 330), (500 + s * 380, 520), (500, 330)], fill=CONTOUR, width=lw, joint='curve')
        d.polygon([(500, 360), (500 + s * 120, 680), (500 + s * 230, 620)], fill=couleur, outline=CONTOUR)
        d.line([(500, 360), (500 + s * 120, 680), (500 + s * 230, 620), (500, 360)], fill=CONTOUR, width=lw)
    d.ellipse((410, 250, 590, 420), fill=couleur, outline=CONTOUR, width=lw)
    d.ellipse((440, 275, 500, 320), fill=(255, 255, 255, 150))
    L = _canvas(im); W, H = L.size; bw = int(w * W); bh = int(B.height * bw / B.width); B = B.resize((bw, bh), Image.LANCZOS)
    L.alpha_composite(B, (int(u * W - bw / 2), int(v * H - bh * 0.47)))
    return _finish(im, L)

def boules(im, pts, r, couleurs=((236, 72, 153), (147, 51, 234), (250, 250, 250))):
    """Boules de Noël (avec attache dorée et reflet) aux points pts (u, v), rayon r (fraction de la hauteur)."""
    L = _canvas(im); d = ImageDraw.Draw(L); W, H = L.size; R = r * H; lw = max(5, int(R * 0.12))
    for k, (u, v) in enumerate(pts):
        x, y = u * W, v * H; c = couleurs[k % len(couleurs)]
        d.rectangle((x - R * 0.28, y - R * 1.22, x + R * 0.28, y - R * 0.85), fill=(240, 190, 60, 255), outline=CONTOUR, width=lw)
        d.ellipse((x - R, y - R, x + R, y + R), fill=c + (255,), outline=CONTOUR, width=lw)
        d.ellipse((x - R * 0.55, y - R * 0.6, x - R * 0.05, y - R * 0.2), fill=(255, 255, 255, 190))
    return _finish(im, L)

DESSINS = {'lunettes': lunettes, 'moustache': moustache, 'bonnet': bonnet, 'noeud': noeud, 'boules': boules}

def chapeau_fete(im, u, v, w, pente=-12, couleur=(60, 150, 235, 255)):
    """Petit chapeau de fête pointu (Nouvel An, 19 déc.) : cône de couleur à pois blancs + pompon jaune, bas centré en (u, v), largeur w."""
    B = Image.new('RGBA', (700, 900), (0, 0, 0, 0)); d = ImageDraw.Draw(B); lw = 18
    d.polygon([(90, 800), (610, 800), (350, 140)], fill=couleur, outline=CONTOUR)
    for (x, y) in [(260, 620), (420, 560), (330, 420), (300, 730), (480, 720), (360, 280)]:
        d.ellipse((x - 30, y - 30, x + 30, y + 30), fill=(255, 255, 255, 255))
    d.line([(90, 800), (350, 140), (610, 800)], fill=CONTOUR, width=lw, joint='curve')
    d.rounded_rectangle((60, 760, 640, 850), 40, fill=(255, 214, 64, 255), outline=CONTOUR, width=lw)
    d.ellipse((270, 40, 430, 200), fill=(255, 214, 64, 255), outline=CONTOUR, width=lw)
    B = B.rotate(pente, resample=Image.BICUBIC, expand=True)
    L = _canvas(im); W, H = L.size; bw = int(w * W); bh = int(B.height * bw / B.width); B = B.resize((bw, bh), Image.LANCZOS)
    L.alpha_composite(B, (int(u * W - bw / 2), int(v * H - bh * 0.92)))
    return _finish(im, L)
DESSINS['chapeau_fete'] = chapeau_fete

def bonnet_laine(im, u, v, w, pente=-6, couleur=(45, 105, 215, 255), bord=(255, 214, 64, 255)):
    """Bonnet de laine à pompon (montagne, 26 déc.) : bleu, bord et pompon jaunes, bas centré en (u, v), largeur w."""
    B = Image.new('RGBA', (1000, 900), (0, 0, 0, 0)); d = ImageDraw.Draw(B); lw = 20
    d.pieslice((110, 200, 890, 1200), 180, 360, fill=couleur, outline=CONTOUR, width=lw)
    for x in (300, 500, 700): d.arc((x - 60 - abs(500 - x) // 3, 260, x + 60 + abs(500 - x) // 3, 1100), 200, 340, fill=(30, 75, 165, 255), width=10)
    d.rounded_rectangle((70, 640, 930, 820), 80, fill=bord, outline=CONTOUR, width=lw)
    for x in range(170, 900, 95): d.line([(x, 665), (x, 795)], fill=(225, 170, 30, 255), width=12)
    d.ellipse((390, 60, 610, 280), fill=bord, outline=CONTOUR, width=lw)
    B = B.crop((40, 40, 960, 840)).rotate(pente, resample=Image.BICUBIC, expand=True)
    L = _canvas(im); W, H = L.size; bw = int(w * W); bh = int(B.height * bw / B.width); B = B.resize((bw, bh), Image.LANCZOS)
    L.alpha_composite(B, (int(u * W - bw / 2), max(0, int(v * H - bh * 0.90))))
    return _finish(im, L)
DESSINS['bonnet_laine'] = bonnet_laine

def objet(rgb, box, nom):
    """Dessine un objet en plus dans le décor (montagne, 26 déc.) : soleil, drapeau, montgolfiere, boules (sur un sapin)."""
    im = Image.fromarray(rgb).convert('RGBA'); x0, y0, x1, y1 = box
    L = Image.new('RGBA', ((x1 - x0) * SS, (y1 - y0) * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(L); w, h = L.size; m = min(w, h); lw = max(6, int(m * 0.02))
    if nom == 'soleil':
        cx, cy, R = w / 2, h / 2, m * 0.27
        for k in range(12):
            a = 2 * np.pi * k / 12; f = lambda r, da: (cx + r * np.cos(a + da), cy + r * np.sin(a + da))
            d.polygon([f(R * 1.18, -0.14), f(R * 1.75, 0), f(R * 1.18, 0.14)], fill=(255, 170, 30, 255), outline=CONTOUR)
        d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(255, 214, 64, 255), outline=CONTOUR, width=lw)
    elif nom == 'drapeau':
        d.line([(w * 0.25, h * 0.98), (w * 0.25, h * 0.05)], fill=CONTOUR, width=int(m * 0.07)); d.line([(w * 0.25, h * 0.97), (w * 0.25, h * 0.06)], fill=(170, 110, 60, 255), width=int(m * 0.04))
        P = [(w * 0.28, h * 0.08), (w * 0.95, h * 0.28), (w * 0.28, h * 0.50)]; d.polygon(P, fill=(232, 65, 60, 255)); d.line(P + [P[0]], fill=CONTOUR, width=lw, joint='curve')
    elif nom == 'montgolfiere':
        cx, R = w / 2, w * 0.42; cy = R + lw
        d.polygon([(cx - R * 0.93, cy + R * 0.38), (cx + R * 0.93, cy + R * 0.38), (cx + R * 0.24, h * 0.80), (cx - R * 0.24, h * 0.80)], fill=(232, 65, 60, 255), outline=CONTOUR)
        d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(232, 65, 60, 255), outline=CONTOUR, width=lw)
        d.polygon([(cx - R * 0.93, cy + R * 0.36), (cx + R * 0.93, cy + R * 0.36), (cx + R * 0.24, h * 0.79), (cx - R * 0.24, h * 0.79)], fill=(232, 65, 60, 255))
        d.line([(cx - R * 0.93, cy + R * 0.38), (cx - R * 0.24, h * 0.80), (cx + R * 0.24, h * 0.80), (cx + R * 0.93, cy + R * 0.38)], fill=CONTOUR, width=lw)
        d.ellipse((cx - R * 0.42, cy - R + lw, cx + R * 0.42, cy + R), fill=(255, 214, 64, 255)); d.polygon([(cx - R * 0.42, cy), (cx + R * 0.42, cy), (cx + R * 0.12, h * 0.79), (cx - R * 0.12, h * 0.79)], fill=(255, 214, 64, 255))
        for s_ in (-1, 1): d.line([(cx + s_ * R * 0.2, h * 0.80), (cx + s_ * R * 0.2, h * 0.88)], fill=CONTOUR, width=lw)
        d.rounded_rectangle((cx - R * 0.3, h * 0.87, cx + R * 0.3, h * 0.99), 14, fill=(170, 110, 60, 255), outline=CONTOUR, width=lw)
    elif nom == 'boules':
        R = w * 0.085
        for (u, v), c in zip([(0.50, 0.10), (0.36, 0.33), (0.64, 0.40), (0.30, 0.62), (0.52, 0.68), (0.74, 0.76)], [(232, 65, 60), (255, 214, 64), (60, 150, 235), (240, 110, 200), (255, 214, 64), (232, 65, 60)]):
            x, y = u * w, v * h; d.ellipse((x - R, y - R, x + R, y + R), fill=c + (255,), outline=CONTOUR, width=lw); d.ellipse((x - R * .5, y - R * .6, x, y - R * .15), fill=(255, 255, 255, 190))
    im.alpha_composite(L.resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0))
    return np.asarray(im.convert('RGB'))

def ajoute(im, det):
    """det = (nom, paramètres) -> image du personnage avec le détail. Paramètre `pad` (fraction de la hauteur) :
    marge transparente ajoutée en haut quand le détail dépasse (bonnet) ; l'image rendue est alors (1 + pad) fois plus haute."""
    nom, kw = det; kw = dict(kw); pad = kw.pop('pad', 0)
    if pad:
        P = int(round(im.height * pad)); big = Image.new('RGBA', (im.width, im.height + P), (0, 0, 0, 0)); big.alpha_composite(im, (0, P))
        f = lambda v: (v * im.height + P) / big.height
        if 'v' in kw: kw['v'] = f(kw['v'])
        for k in ('yeux', 'pts'):
            if k in kw: kw[k] = [(u, f(v)) for u, v in kw[k]]
        if 'r' in kw and nom == 'boules': kw['r'] = kw['r'] * im.height / big.height
        im = big
    return DESSINS[nom](im, **kw)

# ---------------------------------------------------------------- couleur d'une partie / d'un élément du décor
def masque_teinte(rgb, alpha, h, smin=0.35, vmin=0.25, smax=1.01, box=None, poly=None, vmax=1.01):
    """Masque des pixels dont la teinte (degrés) est dans h=(a, b) (a > b = passe par 0), saturation >= smin.
    box = (x0, y0, x1, y1) en pixels pour limiter la zone."""
    hsv = cv2.cvtColor(rgb.astype(np.float32) / 255, cv2.COLOR_RGB2HSV)
    a, b = h; hh = hsv[..., 0]
    inh = ((hh >= a) & (hh <= b)) if a <= b else ((hh >= a) | (hh <= b))
    m = inh & (hsv[..., 1] >= smin) & (hsv[..., 1] < smax) & (hsv[..., 2] >= vmin) & (hsv[..., 2] < vmax)
    if poly is not None:
        z = np.zeros(m.shape, np.uint8); cv2.fillPoly(z, [np.array(poly, np.int32)], 1); m &= z.astype(bool)
    if alpha is not None: m &= alpha > 128
    if box is not None:
        z = np.zeros_like(m); x0, y0, x1, y1 = box; z[y0:y1, x0:x1] = True; m &= z
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    return cv2.GaussianBlur(m.astype(np.float32), (3, 3), 0)

def teinte(rgb, m, deg, sat=1.0):
    """Décale la teinte de `deg` dans le masque m (0-1)."""
    f = rgb.astype(np.float32) / 255; hsv = cv2.cvtColor(f, cv2.COLOR_RGB2HSV)
    hsv[..., 0] = (hsv[..., 0] + deg) % 360; hsv[..., 1] = np.clip(hsv[..., 1] * sat, 0, 1)
    new = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB) * 255
    return (rgb * (1 - m[..., None]) + new * m[..., None]).clip(0, 255).astype(np.uint8)

def colorise(rgb, m, hue, sat, vmin=0.0):
    """Colore (teinte + saturation imposées, luminosité gardée) : pour un objet blanc ou gris (lune, tasse, bougies).
    vmin : éclaircit un objet noir (chapeau du bonhomme de neige) pour que la couleur se voie."""
    f = rgb.astype(np.float32) / 255; hsv = cv2.cvtColor(f, cv2.COLOR_RGB2HSV)
    hsv[..., 0] = hue; hsv[..., 1] = np.maximum(hsv[..., 1], sat); hsv[..., 2] = np.clip((vmin + (1 - vmin) * hsv[..., 2]) * 0.95, 0, 1)
    new = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB) * 255
    return (rgb * (1 - m[..., None]) + new * m[..., None]).clip(0, 255).astype(np.uint8)

def etoiles(rgb, box, n=3, couleur=(255, 214, 64)):
    """Ajoute n étoiles jaunes (contour orange) dans la boîte du décor."""
    im = Image.fromarray(rgb).convert('RGBA'); x0, y0, x1, y1 = box
    L = Image.new('RGBA', ((x1 - x0) * SS, (y1 - y0) * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(L); w, h = L.size
    pos = [(0.18, 0.55), (0.52, 0.22), (0.84, 0.62), (0.35, 0.85)][:n]; R = min(w, h) * 0.17
    for k, (u, v) in enumerate(pos):
        cx, cy = u * w, v * h; r = R * (1.0 if k % 2 == 0 else 0.8)
        pts = [(cx + (r if j % 2 == 0 else r * 0.45) * np.sin(np.pi * j / 5), cy - (r if j % 2 == 0 else r * 0.45) * np.cos(np.pi * j / 5)) for j in range(10)]
        d.polygon(pts, fill=couleur + (255,)); d.line(pts + [pts[0]], fill=(214, 120, 30, 255), width=int(r * 0.1), joint='curve')
    im.alpha_composite(L.resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0))
    return np.asarray(im.convert('RGB'))
