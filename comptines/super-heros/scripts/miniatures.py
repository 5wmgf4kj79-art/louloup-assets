import sys, numpy as np, cv2
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import config as CFG
from PIL import Image, ImageDraw, ImageFilter
import quiz_gfx as G
import render_ombres as O

CUT = {n: Image.open(f'{CFG.CUT}/{n}.png') for n in O.CUT}
def rays(w, h, c1, c2, n=18, cx=None, cy=None):
    im = Image.new('RGB', (w, h), c1); d = ImageDraw.Draw(im)
    cx = w / 2 if cx is None else cx; cy = h * 0.55 if cy is None else cy; R = max(w, h) * 1.5
    for k in range(n):
        a0 = 2 * np.pi * k / n; a1 = a0 + np.pi / n
        d.polygon([(cx, cy), (cx + R * np.cos(a0), cy + R * np.sin(a0)), (cx + R * np.cos(a1), cy + R * np.sin(a1))], fill=c2)
    return im.convert('RGBA')
def outline(im, px=10):
    a = np.array(im.getchannel('A')); k = np.ones((2 * px + 1, 2 * px + 1), np.uint8)
    o = cv2.dilate((a > 80).astype(np.uint8) * 255, k); o = Image.fromarray(o).filter(ImageFilter.GaussianBlur(1.5))
    base = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * px), (0, 0, 0, 0))
    wl = Image.new('RGBA', base.size, (255, 255, 255, 255)); m = Image.new('L', base.size, 0); m.paste(o, (px, px))
    base.paste(wl, (0, 0), m); base.alpha_composite(im, (px, px)); return base
def fit(im, w, h):
    s = min(w / im.width, h / im.height); return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
def lou(clip, i, mirror=False):
    L = G.lou_rgba(clip, i, 1104, mirror); return L.crop(L.getbbox())
def put(im, obj, cx, cy): im.alpha_composite(obj, (int(cx - obj.width / 2), int(cy - obj.height / 2)))
def hill(im, color=(150, 155, 175)):
    d = ImageDraw.Draw(im); w, h = im.size
    d.ellipse((-w * 0.3, h * 0.78, w * 1.3, h * 1.9), fill=color, outline=(60, 70, 100), width=6)
def T(im, xy, s, size, fill='#FFD23F', sw=None):
    G.txt(ImageDraw.Draw(im), xy, s, size, fill=fill, sw=sw if sw is not None else max(6, size // 10))
def qmark(im, cx, cy, size):
    G.txt(ImageDraw.Draw(im), (cx, cy), '?', size, fill='#E8413C', sw=size // 9)
def card(n, w, h, hide=False):
    c = fit(CUT[n], w * 0.8, h * 0.8)
    if hide: s = Image.new('RGBA', c.size, (27, 36, 80, 255)); s.putalpha(c.getchannel('A')); c = s
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 40, fill='white', outline='#1B3A6B', width=8)
    put(out, c, w / 2, h / 2); return out
O_ = CFG.MINI + '/'

def chanson():
    im = rays(1280, 720, (20, 90, 170), (40, 130, 210)); hill(im, (240, 215, 160))
    names = ['1_guepard', '2_lion', '3_elephant', '4_aigle', '5_kangourou', '6_chat', '7_chien', '8_souris']
    pos = [(150, 240), (1130, 235), (250, 425), (1040, 430), (400, 200), (900, 195), (115, 600), (1170, 595)]
    for n, (x, y) in zip(names, pos): put(im, outline(fit(CUT[n], 210, 190), 6), x, y)
    put(im, outline(fit(lou('5_chante', 30), 520, 520), 8), 640, 400)
    T(im, (640, 60), 'Chante avec Louloup', 64, fill='white')
    T(im, (640, 640), "Les super-héros !", 104)
    im.convert('RGB').save(O_ + 'miniature_chanson.jpg', quality=92)

def quiz():
    im = rays(1280, 720, (235, 120, 30), (250, 160, 50)); hill(im, (240, 200, 120))
    put(im, outline(fit(lou('2_montre', 60), 480, 520), 8), 1020, 430)   # Louloup à droite, il montre les cartes (pas de miroir : « LL » lisible)
    put(im, card('2_lion', 300, 260), 220, 390); put(im, card('7_chien', 300, 260), 580, 390)
    qmark(im, 400, 590, 170)
    T(im, (520, 90), 'Chanson + Quiz !', 100)
    T(im, (400, 210), "Les super-héros", 60, fill='white')
    im.convert('RGB').save(O_ + 'miniature_chanson_quiz.jpg', quality=92)

def jeu():
    im = rays(1280, 720, (60, 30, 120), (90, 50, 160)); hill(im, (240, 215, 160))
    d = ImageDraw.Draw(im); d.ellipse((620, 140, 1100, 620), fill=(225, 238, 255))
    s = fit(CUT['4_aigle'], 330, 380); sh = Image.new('RGBA', s.size, (27, 36, 80, 255)); sh.putalpha(s.getchannel('A')); put(im, sh, 860, 380)
    put(im, outline(fit(lou('7_parle_ecoute', 90), 470, 520), 8), 270, 440)
    T(im, (640, 80), 'Qui se cache ?', 110)
    qmark(im, 1150, 200, 200)
    im.convert('RGB').save(O_ + 'miniature_qui_se_cache.jpg', quality=92)

COLS = [((30, 140, 220), (60, 170, 240)), ((230, 80, 120), (245, 120, 150)), ((40, 170, 110), (80, 200, 140)), ((240, 150, 30), (250, 185, 70))]
def short_quiz(k, pair):
    from render_quiz import QS
    im = rays(1080, 1920, *COLS[k], cy=900)
    T(im, (540, 170), 'Le quiz', 130); T(im, (540, 320), 'de Louloup', 130)
    for j, i in enumerate(pair):
        q = QS[i]; n = q[3] or q[1][q[4]]
        put(im, card(n, 440, 400), 290 + j * 500, 680)
    qmark(im, 540, 950, 170)
    L = fit(lou(*[('2_montre', 75), ('1_attente_coucou', 60), ('1_attente_coucou', 95), ('7_parle_ecoute', 60)][k]), 820, 820); put(im, outline(L, 10), 540, 1920 - L.height / 2 - 30)
    im.convert('RGB').save(O_ + f'miniature_short_quiz_{k + 1}.jpg', quality=92)

def short_ombres(k, pair):
    im = rays(1080, 1920, *COLS[(k + 2) % 4], cy=900)
    T(im, (540, 170), 'Qui se', 140); T(im, (540, 330), 'cache ?', 140)
    for j, i in enumerate(pair):
        put(im, card(O.ROUNDS[i][0], 440, 400, hide=True), 290 + j * 500, 680)
    qmark(im, 540, 950, 170)
    L = fit(lou(*[('3_reflechit_pouce', 40), ('3_reflechit_pouce', 85), ('4_applaudit_saute', 40), ('6_danse_marche', 60)][k]), 820, 820); put(im, outline(L, 10), 540, 1920 - L.height / 2 - 30)
    im.convert('RGB').save(O_ + f'miniature_short_ombres_{k + 1}.jpg', quality=92)

if __name__ == '__main__':
    import os; os.makedirs(O_, exist_ok=True)
    chanson(); quiz(); jeu()
    for k, p in enumerate([(0, 1), (2, 3), (4, 5), (6, 7)]): short_quiz(k, p); short_ombres(k, p)
