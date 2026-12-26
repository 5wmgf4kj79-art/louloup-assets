"""Miniatures « La montagne avec Louloup » (26 déc., copie de miniatures_na.py) : neige + flocons. Même jour = couleurs toutes différentes, vidéo longue comprise."""
import os, numpy as np, cv2
import shorts_mt as S
from PIL import Image, ImageDraw, ImageFilter
G = S.G; CFG = S.CFG
OUT = os.path.join(CFG.WORK, 'livraison', 'miniatures'); os.makedirs(OUT, exist_ok=True)
NOMS = ['1_marmotte', '2_bouquetin', '3_renard', '4_luge', '5_telecabine', '6_chocolat_chaud', '7_chalet', '8_montagne']

def rays(w, h, c1, c2, n=18, cx=None, cy=None):
    im = Image.new('RGB', (w, h), c1); d = ImageDraw.Draw(im)
    cx = w / 2 if cx is None else cx; cy = h * 0.55 if cy is None else cy; R = max(w, h) * 1.5
    for k in range(n):
        a0 = 2 * np.pi * k / n; a1 = a0 + np.pi / n
        d.polygon([(cx, cy), (cx + R * np.cos(a0), cy + R * np.sin(a0)), (cx + R * np.cos(a1), cy + R * np.sin(a1))], fill=c2)
    return im.convert('RGBA')
def outline(im, px=10):
    a = np.pad(np.array(im.getchannel('A')), px); k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * px + 1, 2 * px + 1))
    o = cv2.dilate((a > 80).astype(np.uint8) * 255, k); o = Image.fromarray(o).filter(ImageFilter.GaussianBlur(1.5))   # contour rond, jamais coupé au bord
    base = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * px), (0, 0, 0, 0))
    wl = Image.new('RGBA', base.size, (255, 255, 255, 255)); m = o
    base.paste(wl, (0, 0), m); base.alpha_composite(im, (px, px)); return base
def fit(im, w, h):
    im = im.crop(im.getbbox()); s = min(w / im.width, h / im.height); return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
def lou(clip, i, mirror=False):
    L = G.lou_rgba(clip, i, 1104, mirror); return L.crop(L.getbbox())
def put(im, obj, cx, cy): im.alpha_composite(obj, (int(cx - obj.width / 2), int(cy - obj.height / 2)))
def sable(im):                       # colline de neige
    d = ImageDraw.Draw(im); w, h = im.size
    d.ellipse((-w * 0.3, h * 0.78, w * 1.3, h * 1.9), fill=(245, 250, 255), outline=(150, 185, 225), width=6)
def bulles(im, n=26, seed=3):        # flocons
    d = ImageDraw.Draw(im); w, h = im.size; rng = np.random.default_rng(seed)
    for k in range(n):
        x, y, r = rng.uniform(0, w), rng.uniform(h * 0.14, h * 0.8), rng.uniform(10, 24)
        for j in range(3):
            a = j * np.pi / 3 + 0.2; d.line([(x - r * np.cos(a), y - r * np.sin(a)), (x + r * np.cos(a), y + r * np.sin(a))], fill=(255, 255, 255, 255), width=max(3, int(r / 5)))
def T(im, xy, s, size, fill='#FFD23F', sw=None):
    G.txt(ImageDraw.Draw(im), xy, s, size, fill=fill, sw=sw if sw is not None else max(6, size // 10))
def qmark(im, cx, cy, size): G.txt(ImageDraw.Draw(im), (cx, cy), '?', size, fill='#E8413C', sw=size // 9)
def carte(n, w, h, ombre=False):
    c = fit(S.cut(n), w * 0.8, h * 0.8)
    if ombre: c = S.silhouette(c).resize(c.size, Image.LANCZOS)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 40, fill='white', outline='#1B3A6B', width=8)
    put(out, c, w / 2, h / 2); return out
def save(im, nom): im.convert('RGB').save(f'{OUT}/{nom}.jpg', quality=92)

def chanson():
    im = rays(1280, 720, (20, 70, 150), (35, 105, 195)); bulles(im); sable(im)
    pos = [(150, 250), (1130, 240), (230, 470), (1060, 470), (400, 215), (900, 210), (135, 610), (1150, 615)]
    for n, (x, y) in zip(NOMS, pos): put(im, outline(fit(S.cut(n), 210, 190), 6), x, y)
    put(im, outline(fit(lou('5_chante', 45), 470, 455), 8), 640, 352)
    T(im, (640, 60), 'Chante avec Louloup', 64, fill='white'); T(im, (640, 645), 'La montagne !', 104)
    save(im, '01_J1_Chanson_seule')

def quiz():
    im = rays(1280, 720, (235, 120, 30), (250, 160, 50)); sable(im)
    put(im, outline(fit(lou('2_montre', 45, True), 480, 520), 8), 260, 430)
    put(im, carte('4_luge', 300, 260), 700, 390); put(im, carte('1_marmotte', 300, 260), 1060, 390)
    qmark(im, 880, 590, 170)
    T(im, (760, 90), 'Chanson + Quiz !', 100); T(im, (880, 210), 'La montagne', 72, fill='white')
    save(im, '07_J4_Chanson_quiz')

def jeu():
    im = rays(1280, 720, (60, 30, 120), (90, 50, 160)); sable(im)
    d = ImageDraw.Draw(im); d.ellipse((620, 140, 1100, 620), fill=(225, 238, 255))
    s = fit(S.cut('6_chocolat_chaud'), 360, 400); put(im, S.silhouette(s).resize(s.size, Image.LANCZOS), 860, 380)
    put(im, outline(fit(lou('3_reflechit_pouce', 45), 470, 520), 8), 270, 440)
    T(im, (640, 80), 'Qui se cache ?', 110); qmark(im, 1150, 200, 200)
    save(im, '11_J6_Jeu_Qui_se_cache')

BL, RO, VE, OR = ((30, 140, 220), (60, 170, 240)), ((230, 80, 120), (245, 120, 150)), ((40, 170, 110), (80, 200, 140)), ((240, 150, 30), (250, 185, 70))
CQ, CO = [RO, BL, VE, OR], [OR, VE, RO, BL]      # J1 bleu+rose, J3 bleu+orange, J4 orange+vert, J6 violet+vert, J7 rose+orange+bleu
NQ = ['02_J1_Short_quiz_1', '05_J3_Short_quiz_2', '12_J6_Short_quiz_3', '14_J7_Short_quiz_4']
NO = ['06_J3_Short_ombres_1', '08_J4_Short_ombres_2', '13_J7_Short_ombres_3', '15_J7_Short_ombres_4']
POSES_Q = [('1_attente_coucou', 75), ('7_parle_ecoute', 75), ('4_applaudit_saute', 96), ('2_montre', 90)]
POSES_O = [('3_reflechit_pouce', 90), ('4_applaudit_saute', 60), ('6_danse_marche', 84), ('7_parle_ecoute', 45)]
def sujet_q(i):
    q = S.QUIZ[i]
    if q[6]: return q[6][1]                      # sujet montré (couleur / combien)
    return q[1][q[2]][1]                         # bonne réponse (qui fait / où est)
def short_quiz(k):
    im = rays(1080, 1920, *CQ[k], cy=900); bulles(im, 30, k)
    T(im, (540, 170), 'Le quiz', 130); T(im, (540, 320), 'de Louloup', 130)
    for j, i in enumerate(S.QPAIRS[k]): put(im, carte(sujet_q(i), 440, 400), 290 + j * 500, 680)
    qmark(im, 540, 950, 170)
    L = fit(lou(*POSES_Q[k]), 820, 820); put(im, outline(L, 10), 540, 1920 - L.height / 2 - 30)
    save(im, NQ[k])
def short_ombres(k):
    im = rays(1080, 1920, *CO[k], cy=900); bulles(im, 30, k + 10)
    T(im, (540, 170), 'Qui se', 140); T(im, (540, 330), 'cache ?', 140)
    for j, i in enumerate(S.OPAIRS[k]): put(im, carte(S.OMBRES[i][0], 440, 400, ombre=True), 290 + j * 500, 680)
    qmark(im, 540, 950, 170)
    L = fit(lou(*POSES_O[k]), 820, 820); put(im, outline(L, 10), 540, 1920 - L.height / 2 - 30)
    save(im, NO[k])

if __name__ == '__main__':
    chanson(); quiz(); jeu()
    for k in range(4): short_quiz(k); short_ombres(k)
    print(sorted(os.listdir(OUT)))
