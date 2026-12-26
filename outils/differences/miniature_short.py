"""Miniatures des Shorts verticaux « 3 différences » (1080x1920) : titre, les 2 images en cartes inclinées,
Louloup qui fait le pouce en l'air en bas, gros « ? » rouge.
Ivan (5 déc.) : la version avec une loupe tenue par Louloup était « horrible » -> plus de loupe, juste Louloup pouce levé.
Usage : python3 miniature_short.py <n° short 1|2> <sortie.jpg> [semaine]   (réglages SEMAINES ci-dessous ; semaine par défaut : la dernière)"""
import sys, math, json, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from gfx import rays_bg, txt, BLEU, JAUNE, ROUGE
import jeux

R = '/home/user/louloup-assets/'; PLANS = R + 'comptines/3-differences/'
import os
HD = os.environ.get('LOULOUP_CLIPS_HD', '/home/user/work_mer/clips_hd').rstrip('/') + '/'     # clips Louloup x4 DE LA SEMAINE (Real-ESRGAN, fond vert) ; défaut = plongeur
W, H = 1080, 1920
# (J5 : Qui se cache ? est violet -> Short 1 bleu, Short 2 orange)
# jeu, n° de la différence agrandie, couleurs, pose (clip, image, poing (x, y) dans le détourage, miroir), échelle,
# inclinaison de la loupe (degrés, + = vers la gauche), décor
SHORTS = {
    1: dict(jeu='plan_video_03.json:0', col=((110, 200, 250), (70, 160, 235)), pose=('3_reflechit_pouce', 72), miroir=False,
            s=1.35, x=790, deco='bulles', rot=(-4, 3), q=(205, 1590)),
    2: dict(jeu='plan_video_02.json:19', col=((255, 192, 95), (250, 158, 45)), pose=('3_reflechit_pouce', 85), miroir=True,
            s=1.35, x=290, deco='etoiles', rot=(4, -3), q=(875, 1590)),
}
SEMAINES = {'sous-la-mer': SHORTS,
            # super-héros (lun. 21 déc.) : même mise en page validée, 1er jeu = monde super-héros de chaque vidéo longue
            # personnages debout en bas de l'image : images remontées + Louloup un peu plus petit et plus bas (sinon il cache les différences)
            'super-heros': {1: dict(SHORTS[1], jeu='plan_video_04.json:0', deco='etoiles', cy=(642, 1112), s=1.15, dy=135, x=840, q=(190, 1640)),
                            2: dict(SHORTS[2], jeu='plan_video_05.json:0', deco='etoiles', cy=(642, 1112), s=1.15, dy=135, x=240, q=(890, 1640))},
            # Noël (ven. 25 et lun. 28 déc.) : même mise en page que super-héros ; 15 déc. : jeux tout Noël, 1er jeu de chaque Short
            'noel': {1: dict(SHORTS[1], jeu='plan_video_06.json:3', deco='etoiles', cy=(642, 1112), s=1.15, dy=135, x=840, q=(190, 1640)),
                     2: dict(SHORTS[2], jeu='plan_video_07.json:1', deco='etoiles', cy=(642, 1112), s=1.15, dy=135, x=240, q=(890, 1640))},
            'nouvel-an': {1: dict(SHORTS[1], jeu='plan_video_08.json:13', deco='etoiles', cy=(642, 1112), s=1.15, dy=135, x=840, q=(190, 1640)),
                          2: dict(SHORTS[2], jeu='plan_video_09.json:15', col=((175, 125, 235), (140, 90, 210)), deco='etoiles',   # violet : J5 = 3 différences longue en orange (ordre du 12 déc.)
                              cy=(642, 1112), s=1.15, dy=135, x=240, q=(890, 1640))},
            'montagne': {1: dict(SHORTS[1], jeu='plan_video_10.json:0', deco='etoiles', cy=(642, 1112), s=1.15, dy=135, x=840, q=(190, 1640)),
                         2: dict(SHORTS[2], jeu='plan_video_11.json:4', col=((175, 125, 235), (140, 90, 210)), deco='etoiles', cy=(642, 1112), s=1.15, dy=135, x=240, q=(890, 1640))}}

def lou(clip, i, miroir):
    cap = cv2.VideoCapture(HD + clip + '.mp4'); cap.set(cv2.CAP_PROP_POS_FRAMES, i); ok, f = cap.read()
    f = cv2.resize(f, (1280, 736), interpolation=cv2.INTER_AREA).astype(np.int16); b, g, r = f[..., 0], f[..., 1], f[..., 2]
    key = (g > 150) & (g > r + 60) & (g > b + 60); f[..., 1] = np.minimum(g, np.maximum(r, b) + 8)
    a = cv2.GaussianBlur(cv2.erode(np.where(key, 0, 255).astype(np.uint8), np.ones((3, 3), np.uint8)), (3, 3), 0)
    im = Image.fromarray(np.dstack([cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_BGR2RGB), a])); im = im.crop(im.getbbox())
    return im.transpose(Image.FLIP_LEFT_RIGHT) if miroir else im

def contour(im, px=9):
    """Contour blanc autour du détourage (marge ajoutée AVANT de dilater, sinon le contour est coupé net au bord du cadre)."""
    big = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * px), (0, 0, 0, 0)); big.paste(im, (px, px))
    o = cv2.dilate((np.array(big.getchannel('A')) > 80).astype(np.uint8) * 255, np.ones((2 * px + 1, 2 * px + 1), np.uint8))
    base = Image.new('RGBA', big.size, (0, 0, 0, 0))
    base.paste(Image.new('RGBA', big.size, 'white'), (0, 0), Image.fromarray(o).filter(ImageFilter.GaussianBlur(1.5)))
    base.alpha_composite(big); return base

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

def make(n, out, semaine='super-heros'):
    S = SEMAINES[semaine][n]; f, k = S['jeu'].split(':'); g = json.load(open(PLANS + f))[int(k)]
    sa, sb, circ = jeux.render_game(g)
    im = rays_bg(*S['col'], W=W, H=H); deco(im, S['deco'], n)
    d = ImageDraw.Draw(im); txt(d, (W // 2, 128), 'Trouve les', 118, fill='white', sw=11); txt(d, (W // 2, 272), '3 différences !', 150, sw=13)
    ca, _ = carte(sa, 930, S['rot'][0]); cb, _ = carte(sb, 930, S['rot'][1])
    ya, yb = S.get('cy', (670, 1150))
    im.alpha_composite(ca, (W // 2 - ca.width // 2, ya - ca.height // 2)); im.alpha_composite(cb, (W // 2 - cb.width // 2, yb - cb.height // 2))
    L = lou(*S['pose'], S['miroir']); L = contour(L.resize((int(L.width * S['s']), int(L.height * S['s'])), Image.LANCZOS))
    im.alpha_composite(L, (int(S['x'] - L.width / 2), H + S.get('dy', 25) - L.height))          # Louloup pouce levé, en bas
    txt(ImageDraw.Draw(im), S['q'], '?', 260, fill=ROUGE, sw=26)
    im.convert('RGB').save(out, quality=92); print(out)

if __name__ == '__main__':
    make(int(sys.argv[1]), sys.argv[2], *sys.argv[3:4])
