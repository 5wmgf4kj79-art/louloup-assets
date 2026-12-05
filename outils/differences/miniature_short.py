"""Miniatures des Shorts verticaux « 3 différences » (1080x1920) : les 2 images en cartes inclinées,
Louloup qui tient une LOUPE (pose inédite) posée sur une différence de l'image du bas, agrandie dans la loupe.
Usage : python3 miniature_short.py <n° short 1|2> <sortie.jpg>   (réglages SHORTS ci-dessous)"""
import sys, math, json, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from gfx import rays_bg, txt, BLEU, JAUNE, ROUGE
import jeux

R = '/home/user/louloup-assets/'; PLANS = R + 'comptines/3-differences/'
HD = '/home/user/work_mer/clips_hd/'
W, H = 1080, 1920
# (J5 : Qui se cache ? est violet -> Short 1 bleu, Short 2 orange)
# jeu, n° de la différence agrandie, couleurs, pose (clip, image, poing (x, y) dans le détourage, miroir), échelle,
# inclinaison de la loupe (degrés, + = vers la gauche), décor
SHORTS = {
    1: dict(jeu='plan_video_03.json:0', diff=0, col=((110, 200, 250), (70, 160, 235)), pose=('3_reflechit_pouce', 72), poing=(52, 250),
            miroir=False, s=1.35, tilt=24, manche=120, deco='bulles', rot=(-4, 3), q=(205, 1590)),          # pouce levé, loupe à sa droite
    2: dict(jeu='plan_video_02.json:19', diff=0, col=((255, 192, 95), (250, 158, 45)), pose=('4_applaudit_saute', 20), poing=(318, 268),
            miroir=False, s=1.35, tilt=-18, manche=120, deco='etoiles', rot=(4, -3), q=(875, 1590)),       # poing levé, loupe à sa gauche
}

def lou(clip, i, miroir):
    cap = cv2.VideoCapture(HD + clip + '.mp4'); cap.set(cv2.CAP_PROP_POS_FRAMES, i); ok, f = cap.read()
    f = cv2.resize(f, (1280, 736), interpolation=cv2.INTER_AREA).astype(np.int16); b, g, r = f[..., 0], f[..., 1], f[..., 2]
    key = (g > 150) & (g > r + 60) & (g > b + 60); f[..., 1] = np.minimum(g, np.maximum(r, b) + 8)
    a = cv2.GaussianBlur(cv2.erode(np.where(key, 0, 255).astype(np.uint8), np.ones((3, 3), np.uint8)), (3, 3), 0)
    im = Image.fromarray(np.dstack([cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_BGR2RGB), a])); im = im.crop(im.getbbox())
    return im.transpose(Image.FLIP_LEFT_RIGHT) if miroir else im

def contour(im, px=9):
    a = np.array(im.getchannel('A')); o = cv2.dilate((a > 80).astype(np.uint8) * 255, np.ones((2 * px + 1, 2 * px + 1), np.uint8))
    base = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * px), (0, 0, 0, 0)); m = Image.new('L', base.size, 0)
    m.paste(Image.fromarray(o).filter(ImageFilter.GaussianBlur(1.5)), (px, px))
    base.paste(Image.new('RGBA', base.size, 'white'), (0, 0), m); base.alpha_composite(im, (px, px)); return base

def carte(scene, w, angle):
    """Image du jeu en carte photo : bord blanc + liseré bleu + ombre, inclinée. Renvoie (image, fonction scène->carte)."""
    h = int(w * 9 / 16); b = 16; img = scene.convert('RGB').resize((w, h), Image.LANCZOS)
    c = Image.new('RGBA', (w + 2 * b, h + 2 * b), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, c.width - 1, c.height - 1), 30, fill='white', outline=BLEU, width=6)
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 20, fill=255); c.paste(img, (b, b), m)
    pad = 40; sh = Image.new('RGBA', (c.width + 2 * pad, c.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad + 10, pad + 16, pad + c.width + 10, pad + c.height + 16), 30, fill=(20, 30, 80, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(c, (pad, pad))
    out = sh.rotate(angle, resample=Image.BICUBIC, expand=True)
    sc = w / 1600; cx0, cy0 = sh.width / 2, sh.height / 2; ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    def pt(x, y):                           # point de la scène (1600x900) -> point dans l'image inclinée
        px, py = pad + b + x * sc - cx0, pad + b + y * sc - cy0
        return (out.width / 2 + px * ca + py * sa, out.height / 2 - px * sa + py * ca)
    return out, pt

def loupe(scene, cx, cy, zoom_r, R):
    """Verre de la loupe : la scène autour de (cx, cy) (coordonnées 1600x900) agrandie dans un rond de rayon R."""
    box = (int(cx - zoom_r), int(cy - zoom_r), int(cx + zoom_r), int(cy + zoom_r))
    z = scene.convert('RGB').crop(box).resize((2 * R, 2 * R), Image.LANCZOS)
    m = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
    out = Image.new('RGBA', (2 * R + 80, 2 * R + 80), (0, 0, 0, 0)); out.paste(z, (40, 40), m); d = ImageDraw.Draw(out)
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).arc((60, 60, 2 * R + 20, 2 * R + 20), 200, 250, fill=(255, 255, 255, 170), width=16)
    out.alpha_composite(sh)
    d.ellipse((40 - 26, 40 - 26, 40 + 2 * R + 26, 40 + 2 * R + 26), outline=BLEU, width=10)
    d.ellipse((40 - 18, 40 - 18, 40 + 2 * R + 18, 40 + 2 * R + 18), outline=ROUGE, width=16)
    d.ellipse((40 - 3, 40 - 3, 40 + 2 * R + 3, 40 + 2 * R + 3), outline='white', width=5)
    return out

def manche(im, x0, y0, x1, y1, w=34):
    d = ImageDraw.Draw(im)
    d.line([(x0, y0), (x1, y1)], fill=BLEU, width=w + 12); d.line([(x0, y0), (x1, y1)], fill=(150, 75, 40), width=w)
    for (x, y) in [(x1, y1)]: d.ellipse((x - (w + 12) / 2, y - (w + 12) / 2, x + (w + 12) / 2, y + (w + 12) / 2), fill=BLEU)
    d.ellipse((x1 - w / 2, y1 - w / 2, x1 + w / 2, y1 + w / 2), fill=(150, 75, 40))

def deco(im, kind, seed):
    d = ImageDraw.Draw(im); rng = np.random.default_rng(seed)
    for _ in range(26):
        x, y = rng.uniform(0, W), rng.uniform(380, H)
        if kind == 'bulles':
            r = rng.uniform(8, 24); d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255, 210), width=3)
            d.ellipse((x - r * .5, y - r * .5, x - r * .1, y - r * .1), fill=(255, 255, 255, 230))
        else:
            r = rng.uniform(10, 22); pts = []
            for k in range(8):
                a = k * math.pi / 4; rr = r if k % 2 == 0 else r * 0.38; pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
            d.polygon(pts, fill=(255, 250, 220))

def make(n, out):
    S = SHORTS[n]; f, k = S['jeu'].split(':'); g = json.load(open(PLANS + f))[int(k)]
    sa, sb, circ = jeux.render_game(g)
    im = rays_bg(*S['col'], W=W, H=H); deco(im, S['deco'], n)
    d = ImageDraw.Draw(im); txt(d, (W // 2, 128), 'Trouve les', 118, fill='white', sw=11); txt(d, (W // 2, 272), '3 différences !', 150, sw=13)
    ca, pa = carte(sa, 930, S['rot'][0]); cb, pb = carte(sb, 930, S['rot'][1])
    xa, ya = W // 2 - ca.width // 2, 670 - ca.height // 2; xb, yb = W // 2 - cb.width // 2, 1150 - cb.height // 2
    im.alpha_composite(ca, (xa, ya)); im.alpha_composite(cb, (xb, yb))
    # différence agrandie : centre dans la carte du bas
    c = circ[S['diff']]; dx, dy = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2; tx, ty = pb(dx, dy); tx += xb; ty += yb
    Rl = 165; zr = max(c[2] - c[0], c[3] - c[1]) / 2 + 60
    L = lou(*S['pose'], S['miroir']); L = L.resize((int(L.width * S['s']), int(L.height * S['s'])), Image.LANCZOS)
    px, py = S['poing']; px = (L.width / S['s'] - px) if S['miroir'] else px; px *= S['s']; py *= S['s']
    t = math.radians(S['tilt'] * (-1 if S['miroir'] else 1)); hl = Rl + 26 + S['manche']     # longueur centre loupe -> poing
    fx, fy = tx + hl * math.sin(t), ty + hl * math.cos(t)                        # poing sous la loupe
    Lc = contour(L); lx, ly = int(fx - px - 9), int(fy - py - 9)
    manche(im, tx + (Rl + 20) * math.sin(t), ty + (Rl + 20) * math.cos(t), fx + 40 * math.sin(t), fy + 40 * math.cos(t))
    lp = loupe(sb, dx, dy, zr, Rl); im.alpha_composite(lp, (int(tx - lp.width / 2), int(ty - lp.height / 2)))
    im.alpha_composite(Lc, (lx, ly))
    txt(ImageDraw.Draw(im), S['q'], '?', 260, fill=ROUGE, sw=26)
    im.convert('RGB').save(out, quality=92); print(out, 'loupe', int(tx), int(ty), 'Louloup', lx, ly, Lc.size)

if __name__ == '__main__':
    make(int(sys.argv[1]), sys.argv[2])
