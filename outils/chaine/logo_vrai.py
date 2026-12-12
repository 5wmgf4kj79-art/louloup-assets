"""Logos 1 (Appli) et 2 (Autocollant) avec la VRAIE tête de Louloup (gros plan Kling, lunettes, sans tenue).
Ivan (5 déc.) : le dessin vectoriel (logo.py) -> « on ne reconnaît plus du tout le Loulou » ; « mets la vraie tête de Loulou »,
« j'aime bien le fond de la 2 », « j'hésite entre la 1 et la 2 ».
Usage : python3 logo_vrai.py <dossier> [fermee clin langue sourire]  -> logo_1_<expr>.png, logo_2_<expr>.png (800x800)"""
import os, sys, numpy as np, cv2
from PIL import Image, ImageFilter
import vraie_tete as V, logo as L
HERE = os.path.dirname(os.path.abspath(__file__))

EXPRESSIONS = {'fermee': ('Bouche fermée', lambda: V.tete(240)), 'clin': ("Clin d'œil", lambda: V.detoure(V.clin(32, 1))),
               'langue': ('Petite langue', lambda: V.tete(168)), 'sourire': ('Grand sourire', lambda: V.tete(32))}

def buste(i=32):
    return buste_de(V.tete(i))

def buste_de(t):
    a = np.array(t.getchannel('A')).astype(np.float32) / 255; H, W = a.shape
    # bas du buste arrondi (la poitrine est coupée net par le bord de l'image) : ellipse large
    yy, xx = np.mgrid[0:H, 0:W]; cx = W / 2; e = ((xx - cx) / (W * 0.50)) ** 2 + ((yy - H * 0.40) / (H * 0.62)) ** 2
    a = a * np.clip((1.0 - e) * 40, 0, 1)
    t.putalpha(Image.fromarray((a * 255).astype(np.uint8))); return t.crop(t.getchannel('A').getbbox())

def contour(t, T, coul, ombre=None, flou=0):
    """Contour plein (couleur) de T px + ombre dure décalée (dx, dy) optionnelle."""
    pad = T + (max(abs(ombre[0]), abs(ombre[1])) if ombre else 0) + 3 * flou + 4
    a = np.zeros((t.height + 2 * pad, t.width + 2 * pad), np.uint8); a[pad:pad + t.height, pad:pad + t.width] = np.array(t.getchannel('A'))
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * T + 1, 2 * T + 1)); d = cv2.dilate((a > 100).astype(np.uint8) * 255, k)
    d = cv2.GaussianBlur(d, (3, 3), 0)
    out = Image.new('RGBA', (a.shape[1], a.shape[0]), (0, 0, 0, 0))
    if ombre:
        sh = Image.new('RGBA', out.size, ombre[2] if len(ombre) > 2 else (0, 0, 0, 255)); m = Image.fromarray(d)
        if flou: m = m.filter(ImageFilter.GaussianBlur(flou)).point(lambda v: v * 0.45)
        sh.putalpha(m); out.alpha_composite(sh, (ombre[0], ombre[1])) if ombre[0] >= 0 and ombre[1] >= 0 else None
    c = Image.new('RGBA', out.size, coul); c.putalpha(Image.fromarray(d)); out.alpha_composite(c)
    out.alpha_composite(t, (pad, pad)); return out

def img(path, x, y, w, h, extra=''):
    return f'<image href="file://{path}" x="{x}" y="{y}" width="{w}" height="{h}" {extra}/>'

def logo_1(t, out):
    s = contour(t, 16, (255, 255, 255, 255), ombre=(0, 22, (40, 20, 110, 255)), flou=18); p = os.path.join(os.path.dirname(os.path.abspath(out)), 'l1_tete.png'); s.save(p)
    k = 600 / s.height; w, h = s.width * k, s.height * k
    corps = f"""<defs><linearGradient id="fa" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8B5CF6"/><stop offset="1" stop-color="#22B8FF"/></linearGradient>
<radialGradient id="lum" cx="0.5" cy="0.42" r="0.45"><stop offset="0" stop-color="white" stop-opacity="0.35"/><stop offset="1" stop-color="white" stop-opacity="0"/></radialGradient>
<filter id="oa" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="12" stdDeviation="12" flood-color="#2A1366" flood-opacity="0.35"/></filter></defs>
<rect width="800" height="800" fill="url(#fa)"/><rect width="800" height="800" fill="url(#lum)"/>
{img(p, 400 - w / 2, 22, w, h)}
<g filter="url(#oa)"><rect x="130" y="548" width="540" height="150" rx="75" fill="white"/></g>
<text x="400" y="658" text-anchor="middle" font-family="Bagel" font-size="112" fill="#6D3BEA">Louloup</text>"""
    L.rendre(L.page(corps, 800, 800), out, 800, 800)

def logo_2(t, out):
    s = contour(t, 20, (22, 20, 28, 255), ombre=(26, 26, (22, 20, 28, 255))); p = os.path.join(os.path.dirname(os.path.abspath(out)), 'l2_tete.png'); s.save(p)
    k = 575 / s.height; w, h = s.width * k, s.height * k
    corps = f"""<defs><pattern id="pois" width="34" height="34" patternUnits="userSpaceOnUse"><circle cx="17" cy="17" r="4.5" fill="#1A1A1A" fill-opacity="0.10"/></pattern></defs>
<rect width="800" height="800" fill="#FFD23F"/><rect width="800" height="800" fill="url(#pois)"/>
<g transform="rotate(-4 400 330)">{img(p, 400 - w / 2, 34, w, h)}</g>
<g transform="translate(400 640) rotate(-4)">
<rect x="-236" y="-70" width="490" height="146" rx="34" fill="#16141C"/>
<rect x="-250" y="-82" width="490" height="146" rx="34" fill="#FF5A5F" stroke="#16141C" stroke-width="12"/>
<text x="-5" y="32" text-anchor="middle" font-family="Titan" font-size="94" textLength="410" lengthAdjust="spacingAndGlyphs" fill="white" stroke="#16141C" stroke-width="12" paint-order="stroke">LOULOUP</text></g>"""
    L.rendre(L.page(corps, 800, 800), out, 800, 800)

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else HERE; exprs = sys.argv[2:] or ['fermee', 'clin', 'langue']
    for e in exprs:
        t = buste_de(EXPRESSIONS[e][1]()); logo_1(t, f'{out}/logo_1_{e}.png'); logo_2(t, f'{out}/logo_2_{e}.png'); print(e)
