"""Bannière YouTube (2560x1440) + image de chaîne (800x800) : 3 propositions (Ivan, 5 déc.).
Zones YouTube : visible partout (téléphone) = 1546x423 au centre (x 507-2053, y 509-931) ;
ordinateur = toute la largeur sur y 509-931 ; TV = l'image entière. L'image de chaîne s'affiche en rond.
Usage : python3 chaine.py <dossier_sortie> [n° 1 2 3]  -> banniere_<n>.jpg, profil_<n>.png, planche_<n>.jpg, planche_3_propositions.jpg"""
import sys, os, math, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'differences'))
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from gfx import font, txt, BLEU, JAUNE, ROUGE
import jeux

R = '/home/user/louloup-assets/'; A = R + 'comptines/chaine/'
W, H = 2560, 1440
ZX0, ZX1, ZY0, ZY1 = 507, 2053, 509, 931                   # zone visible sur tous les appareils
NOTE = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
ARC = [(232, 65, 60), (255, 150, 40), (255, 210, 60), (90, 190, 90), (70, 150, 235), (150, 95, 215)]
NOM, PSEUDO = 'Chante et apprends avec Louloup', '@ChanteavecLouloup'
SOUS_TITRE = 'Comptines, quiz et jeux pour les 2 à 6 ans'

# ------------------------------------------------------------------ outils
def ac(fond, im, x, y):
    """alpha_composite qui accepte un objet qui dépasse du cadre."""
    x, y = int(round(x)), int(round(y))
    l, t = max(0, -x), max(0, -y); r, b = min(im.width, fond.width - x), min(im.height, fond.height - y)
    if r > l and b > t: fond.alpha_composite(im.crop((l, t, r, b)), (x + l, y + t))

def contour(im, px=10):
    """Contour blanc arrondi (marge ajoutée avant de dilater)."""
    big = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * px), (0, 0, 0, 0)); big.paste(im, (px, px))
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * px + 1, 2 * px + 1))
    o = cv2.dilate((np.array(big.getchannel('A')) > 80).astype(np.uint8) * 255, k)
    base = Image.new('RGBA', big.size, (0, 0, 0, 0))
    base.paste(Image.new('RGBA', big.size, 'white'), (0, 0), Image.fromarray(o).filter(ImageFilter.GaussianBlur(1.5)))
    base.alpha_composite(big); return base

def ombre(fond, im, x, y, d=(10, 14), flou=12, a=95):
    p = flou * 3; m = Image.new('L', (im.width + 2 * p, im.height + 2 * p), 0)
    m.paste(im.getchannel('A').point(lambda v: v * a // 255), (p, p))
    sh = Image.new('RGBA', m.size, (15, 25, 70, 255)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(flou)))
    ac(fond, sh, x - p + d[0], y - p + d[1])

def sticker(fond, im, cx, bas=None, cy=None, haut=None, ombre_=True):
    x = cx - im.width / 2
    y = bas - im.height if bas is not None else (haut if haut is not None else cy - im.height / 2)
    if ombre_: ombre(fond, im, x, y)
    ac(fond, im, x, y); return (x, y, x + im.width, y + im.height)

MONDES = ['sous-la-mer', 'dans-la-jungle', 'a-la-ferme', 'espace']
def perso(nom, h, miroir=False, px=8):
    for m in MONDES:
        P = jeux.perso(m)
        if nom in P: im = P[nom]['img']; break
    im = im.crop(im.getbbox()); im = im.resize((max(1, round(im.width * h / im.height)), h), Image.LANCZOS)
    if miroir: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return contour(im, px)

def louloup(echelle, miroir=False, px=11):
    """Louloup qui chante (veste orange, nœud papillon, micro) — détourage de comptines/a-la-ferme/depot/originaux/louloup_chante.webp."""
    im = Image.open(A + 'lou_chante.png').convert('RGBA'); im = im.crop(im.getbbox())
    im = im.resize((round(im.width * echelle), round(im.height * echelle)), Image.LANCZOS)
    if miroir: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return contour(im, px)

def rayons(c1, c2, cx, cy, n=32, rot=0, w=W, h=H):
    im = Image.new('RGB', (w, h), c1); d = ImageDraw.Draw(im); Rr = 6000
    for k in range(0, n, 2):
        a0, a1 = math.radians(rot + k * 360 / n), math.radians(rot + (k + 1) * 360 / n)
        d.polygon([(cx, cy), (cx + Rr * math.cos(a0), cy + Rr * math.sin(a0)), (cx + Rr * math.cos(a1), cy + Rr * math.sin(a1))], fill=c2)
    return im.convert('RGBA')

def degrade(haut, bas, w=W, h=H):
    t = np.linspace(0, 1, h)[:, None, None]; a = np.array(haut)[None, None] * (1 - t) + np.array(bas)[None, None] * t
    return Image.fromarray(np.repeat(a, w, 1).astype(np.uint8)).convert('RGBA')

def halo(fond, cx, cy, r, col=(255, 255, 255), a=110):
    m = Image.new('L', fond.size, 0); ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=a)
    l = Image.new('RGBA', fond.size, col + (255,)); l.putalpha(m.filter(ImageFilter.GaussianBlur(r / 2.5))); fond.alpha_composite(l)

def etincelle(d, x, y, r, coul=(255, 255, 255)):
    pts = []
    for k in range(8):
        a = k * math.pi / 4 - math.pi / 2; rr = r if k % 2 == 0 else r * 0.3
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(pts, fill=coul)

def note(fond, x, y, taille, coul, car='♪', angle=0):
    f = ImageFont.truetype(NOTE, taille); s = int(taille * 1.7)
    l = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(l).text((s / 2, s / 2), car, font=f, fill=coul, stroke_width=max(4, taille // 11), stroke_fill='white', anchor='mm')
    l = l.rotate(angle, resample=Image.BICUBIC, expand=True); ac(fond, l, x - l.width / 2, y - l.height / 2)

def titre(fond, xy, s, taille, fill=JAUNE, sw=None):
    """Texte Fredoka (contour bleu) avec une ombre douce."""
    sw = sw if sw is not None else max(8, taille // 11); f = font(taille)
    bb = [round(v) for v in ImageDraw.Draw(fond).textbbox(xy, s, font=f, anchor='mm', stroke_width=sw)]; p = 30
    lay = Image.new('RGBA', (bb[2] - bb[0] + 2 * p, bb[3] - bb[1] + 2 * p), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((xy[0] - bb[0] + p, xy[1] - bb[1] + p), s, font=f, fill=(15, 25, 70, 120), anchor='mm', stroke_width=sw, stroke_fill=(15, 25, 70, 120))
    ac(fond, lay.filter(ImageFilter.GaussianBlur(7)), bb[0] - p + 5, bb[1] - p + 9)
    txt(ImageDraw.Draw(fond), xy, s, taille, fill=fill, sw=sw)
    return bb

def pilule(fond, cx, cy, texte, taille, coul=BLEU, fond_p='white', bord=BLEU, ep=5):
    f = font(taille); w = f.getlength(texte) + taille * 1.2; h = taille * 1.62; d = ImageDraw.Draw(fond)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=h / 2, fill=fond_p, outline=bord, width=ep)
    d.text((cx, cy + taille * 0.04), texte, font=f, fill=coul, anchor='mm'); return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)

def colline(fond, haut, coul, bord, amp=35, per=1.0, phase=0.0):
    pts = [(x, haut + amp * math.sin(per * x / W * 2 * math.pi + phase)) for x in range(-20, W + 21, 16)]
    ImageDraw.Draw(fond).polygon(pts + [(W + 20, H + 20), (-20, H + 20)], fill=coul, outline=bord, width=7)

def nuage(fond, cx, cy, larg, a=255):
    w, h = int(larg), int(larg * 0.5); o = 30; lay = Image.new('RGBA', (w + 2 * o, h + 2 * o), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    def forme(dy, col):
        for fx, fy, fr in [(0.24, 0.62, 0.19), (0.44, 0.40, 0.26), (0.66, 0.50, 0.22), (0.82, 0.66, 0.15)]:
            r = fr * w; d.ellipse((o + fx * w - r, o + fy * h - r + dy, o + fx * w + r, o + fy * h + r + dy), fill=col)
        d.rounded_rectangle((o + 0.06 * w, o + 0.55 * h + dy, o + 0.94 * w, o + 0.95 * h + dy), radius=int(0.2 * h), fill=col)
    forme(0, (205, 225, 245, a)); forme(-0.07 * h, (255, 255, 255, a))
    ac(fond, lay, cx - lay.width / 2, cy - lay.height / 2)

def arc_en_ciel(fond, cx, cy, r, ep, a=255):
    lay = Image.new('RGBA', fond.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); n = len(ARC)
    d.arc((cx - r - 10, cy - r - 10, cx + r + 10, cy + r + 10), 180, 360, fill=(255, 255, 255, a), width=n * ep + 20)
    for k, c in enumerate(ARC):
        rr = r - k * ep; d.arc((cx - rr, cy - rr, cx + rr, cy + rr), 180, 360, fill=c + (a,), width=ep + 1)
    fond.alpha_composite(lay)

def bloc_titre(fond, cx, y1=598, y2=744, y3=874, t1=104, t2=150, t3=44):
    titre(fond, (cx, y1), 'Chante et apprends', t1, fill='white')
    titre(fond, (cx, y2), 'avec Louloup !', t2, fill=JAUNE)
    return pilule(fond, cx, y3, SOUS_TITRE, t3)

# ------------------------------------------------------------------ têtes pour l'image de chaîne
def buste_chante():  # Louloup qui chante (micro, nœud papillon) — x4 Real-ESRGAN
    return Image.open(A + 'buste_chante_x4.png').convert('RGBA')

KLING = R + 'comptines/louloup-bouches/kling_parle.mp4'
def tete_kling(i):
    """Gros plan Kling de Louloup à lunettes, sans tenue, face caméra (fond vert terne) -> RGBA 1920x1080.
    i : 0 sourire doux, 32 grand sourire bouche ouverte, 216 sourire dents."""
    cap = cv2.VideoCapture(KLING); cap.set(cv2.CAP_PROP_POS_FRAMES, i); ok, f = cap.read()
    f = f.astype(np.int16); b, g, r = f[..., 0], f[..., 1], f[..., 2]; vert = g - np.maximum(r, b)
    a = np.clip((55 - vert) / 30, 0, 1)                        # fond (vert ≈ 72) -> 0, fourrure (≤ 25) -> 1
    a[:, :300] = 0; a[:, 1650:] = 0                             # logos « AI » et « KlingAI » hors du personnage
    f[..., 1] = np.where(vert > 0, np.maximum(r, b), g)         # pas de reflet vert sur les bords
    rgb = cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_BGR2RGB)
    return Image.fromarray(np.dstack([rgb, (cv2.GaussianBlur(a.astype(np.float32), (3, 3), 0) * 255).astype(np.uint8)]))

def placer(fond, im, cx_src, cy_src, diam_src, cx=400, cy=400, diam=800):
    """Met le point (cx_src, cy_src) de im au centre, diam_src px de im -> diam px."""
    s = diam / diam_src; im2 = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    ac(fond, im2, cx - cx_src * s, cy - cy_src * s)

def anneau(im, coul, ep):
    d = ImageDraw.Draw(im); d.ellipse((0, 0, im.width - 1, im.height - 1), outline=coul, width=ep)

def rond(im):
    s = 4; m = Image.new('L', (im.width * s, im.height * s), 0); ImageDraw.Draw(m).ellipse((0, 0, im.width * s - 1, im.height * s - 1), fill=255)
    out = Image.new('RGBA', im.size, (0, 0, 0, 0)); out.paste(im, (0, 0), m.resize(im.size, Image.LANCZOS)); return out

# ------------------------------------------------------------------ proposition 1 : rayons bleus (style des miniatures)
def banniere_1():
    LX = 790
    im = rayons((112, 202, 250), (78, 168, 240), LX, 720, n=36)
    halo(im, LX, 690, 560, a=120)
    d = ImageDraw.Draw(im); rng = np.random.default_rng(4)
    for _ in range(70):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if not (ZX0 + 480 < x < ZX1 - 10 and ZY0 < y < ZY1): etincelle(d, x, y, rng.uniform(9, 24))
    colline(im, 1150, (125, 205, 95), (70, 150, 60), amp=28, per=1.5)
    for x, y, t, c, ch, a in [(565, 590, 92, ARC[0], '♪', 12), (1010, 610, 74, ARC[3], '♫', -10), (1075, 905, 70, ARC[5], '♪', -14),
                              (300, 1060, 110, ARC[4], '♫', 8), (2260, 1060, 110, ARC[1], '♪', -8), (2380, 380, 100, ARC[3], '♫', 10), (180, 380, 100, ARC[0], '♪', -10)]:
        note(im, x, y, t, c, ch, a)
    # les amis aux deux bouts (visibles sur ordinateur)
    sticker(im, perso('singe', 330), 165, bas=915)
    sticker(im, perso('canard', 255), 395, bas=925)
    sticker(im, perso('poisson_clown', 205, miroir=True), 2218, bas=760)
    sticker(im, perso('fusee', 285), 2408, bas=920)
    # Louloup qui chante (tête dans la zone visible partout, jambes pour la TV)
    L = louloup(0.80); sticker(im, L, LX, haut=522 - 11)
    bloc_titre(im, 1540, t1=100, t2=144)
    return im

def profil_1():
    im = rayons((112, 202, 250), (78, 168, 240), 400, 400, n=24, w=800, h=800); halo(im, 400, 380, 300, a=120)
    placer(im, tete_kling(32), 944, 532, 1092)
    anneau(im, JAUNE, 30); return im

# ------------------------------------------------------------------ proposition 2 : ciel, arc-en-ciel et collines (doux)
def banniere_2():
    LX = 1790
    im = degrade((88, 182, 245), (200, 236, 255))
    halo(im, LX, 700, 520, a=90)
    for x, y, l in [(330, 250, 380), (1050, 180, 330), (1900, 260, 360), (2400, 140, 300), (760, 390, 230)]:
        nuage(im, x, y, l)
    arc_en_ciel(im, LX, 1010, 490, 30)
    nuage(im, 1320, 935, 330); nuage(im, 2265, 935, 330)
    colline(im, 925, (150, 215, 105), (85, 155, 60), amp=30, per=2.2, phase=1.0)
    colline(im, 1010, (115, 195, 80), (70, 140, 55), amp=40, per=1.6, phase=2.5)
    d = ImageDraw.Draw(im)
    for x, y in [(200, 1180), (520, 1260), (900, 1150), (1400, 1300), (2050, 1200), (2380, 1290), (700, 1360), (1700, 1390)]:
        for k, c in enumerate([(255, 255, 255), (255, 220, 70)]):
            r = 16 - k * 9
            for a in range(5):
                ang = a * 2 * math.pi / 5; px, py = x + 18 * math.cos(ang) * (k == 0), y + 18 * math.sin(ang) * (k == 0)
                if k == 0: d.ellipse((px - r, py - r, px + r, py + r), fill=c)
            if k == 1: d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=c)
    for x, y, t, c, ch, a in [(1450, 600, 84, ARC[0], '♪', 12), (1500, 880, 70, ARC[4], '♫', -12), (2110, 870, 64, ARC[5], '♪', -10),
                              (560, 330, 100, ARC[3], '♫', 8), (2150, 330, 100, ARC[1], '♪', -8)]:
        note(im, x, y, t, c, ch, a)
    sticker(im, perso('soleil', 215), 175, cy=640)
    sticker(im, perso('mouton', 215), 390, bas=930)
    sticker(im, perso('fusee', 230, miroir=True), 2180, cy=640)
    sticker(im, perso('grenouille', 175), 2420, bas=930)
    L = louloup(0.80, miroir=True); sticker(im, L, LX, haut=522 - 11)
    bloc_titre(im, 1035, t1=100, t2=144)
    return im

def profil_2():
    im = rayons((255, 214, 70), (255, 196, 40), 400, 420, n=24, w=800, h=800); halo(im, 400, 380, 320, a=130)
    for x, y, t, c, ch, a in [(150, 250, 110, ARC[0], '♪', 14), (650, 230, 100, ARC[4], '♫', -12)]:
        note(im, x, y, t, c, ch, a)
    placer(im, buste_chante(), 1180, 1000, 2080)
    anneau(im, BLEU, 26); return im

# ------------------------------------------------------------------ proposition 3 : les 4 mondes
DECORS = [('a-la-ferme/depot/decor_ferme.png', 0.20), ('dans-la-jungle/depot/decor_jungle.png', 0.30),
          ('sous-la-mer/depot/decor_chanson.png', 0.50), ('espace/depot/decor_espace.png', 0.70)]
def banniere_3():
    im = Image.new('RGBA', (W, H)); bords = [-400, 300, 1280, 2260, 2960]; pente = 110
    for k, (f, fx) in enumerate(DECORS):
        dec = Image.open(R + 'comptines/' + f).convert('RGB'); s = H / dec.height
        dec = dec.resize((round(dec.width * s), H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.5))
        x0, x1 = bords[k], bords[k + 1]; cx = (max(x0, 0) + min(x1, W)) / 2
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lay.paste(dec, (round(cx - fx * dec.width), 0))
        m = Image.new('L', (W, H), 0)
        ImageDraw.Draw(m).polygon([(x0 + pente, 0), (x1 + pente, 0), (x1 - pente, H), (x0 - pente, H)], fill=255)
        im.paste(lay, (0, 0), m)
    voile = Image.new('RGBA', (W, H), (255, 255, 255, 40)); im.alpha_composite(voile)
    d = ImageDraw.Draw(im)
    for b in bords[1:-1]: d.line([(b + pente, -5), (b - pente, H + 5)], fill='white', width=16)
    sticker(im, perso('cochon', 215), 150, bas=925)
    sticker(im, perso('singe', 280), 385, bas=905)
    sticker(im, perso('pieuvre', 225), 2196, cy=700)
    sticker(im, perso('alien', 215), 2420, bas=905)
    # panneau du titre
    px0, py0, px1, py1 = 1075, 540, 2030, 905
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((px0 + 10, py0 + 16, px1 + 10, py1 + 16), 60, fill=(10, 20, 60, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im); d.rounded_rectangle((px0, py0, px1, py1), 60, fill=BLEU, outline='white', width=12)
    cx = (px0 + px1) / 2
    titre(im, (cx, 628), 'Chante et apprends', 92, fill='white'); titre(im, (cx, 758), 'avec Louloup !', 136, fill=JAUNE)
    f = font(42); ImageDraw.Draw(im).text((cx, 862), SOUS_TITRE, font=f, fill='white', anchor='mm')
    for x, y, t, c, ch, a in [(1010, 575, 70, ARC[1], '♪', 12), (560, 380, 100, ARC[3], '♫', -10), (1990, 1080, 100, ARC[0], '♪', 10)]:
        note(im, x, y, t, c, ch, a)
    L = louloup(0.80); sticker(im, L, 800, haut=522 - 11)
    return im

def profil_3():
    im = Image.new('RGBA', (800, 800)); d = ImageDraw.Draw(im)
    cols = [(250, 200, 60), (95, 190, 90), (70, 150, 235), (60, 50, 150)]   # ferme, jungle, mer, espace
    for k, c in enumerate(cols):
        d.pieslice((-400, -400, 1200, 1200), -135 + k * 90, -45 + k * 90, fill=c)
    halo(im, 400, 400, 280, a=150)
    placer(im, tete_kling(0), 944, 532, 1092)
    anneau(im, ROUGE, 28); return im

# ------------------------------------------------------------------ planche de comparaison (pour Ivan, sur téléphone)
NOMS_P = {1: 'Rayons bleus', 2: 'Ciel et arc-en-ciel', 3: 'Les 4 mondes'}
def arrondi(im, r):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    out = Image.new('RGBA', im.size, (0, 0, 0, 0)); out.paste(im, (0, 0), m); return out

def planche(bans, profs, out, PW=1600):
    rows = []
    for n in sorted(bans):
        b, p = bans[n].convert('RGB'), rond(profs[n])
        row = Image.new('RGBA', (PW, 760), (245, 245, 245, 255)); d = ImageDraw.Draw(row)
        d.text((40, 48), f'{n}. {NOMS_P[n]}', font=font(64), fill=BLEU, anchor='lm')
        ordi = arrondi(b.crop((0, ZY0, W, ZY1)).resize((PW - 80, round((PW - 80) * (ZY1 - ZY0) / W)), Image.LANCZOS).convert('RGBA'), 22)
        d.text((40, 112), 'Sur ordinateur', font=font(34), fill=(90, 90, 90), anchor='lm'); row.alpha_composite(ordi, (40, 140))
        y = 140 + ordi.height + 70
        tel = arrondi(b.crop((ZX0, ZY0, ZX1, ZY1)).resize((860, round(860 * (ZY1 - ZY0) / (ZX1 - ZX0))), Image.LANCZOS).convert('RGBA'), 22)
        d.text((40, y - 28), 'Sur téléphone', font=font(34), fill=(90, 90, 90), anchor='lm'); row.alpha_composite(tel, (40, y))
        d.text((1010, y - 28), 'Image de chaîne', font=font(34), fill=(90, 90, 90), anchor='lm')
        row.alpha_composite(p.resize((236, 236), Image.LANCZOS), (1010, y)); row.alpha_composite(p.resize((96, 96), Image.LANCZOS), (1270, y + 140))
        row.alpha_composite(p.resize((48, 48), Image.LANCZOS), (1390, y + 188))
        rows.append(row.crop((0, 0, PW, y + 270)))
    im = Image.new('RGB', (PW, sum(r.height for r in rows) + 16 * (len(rows) - 1)), 'white'); y = 0
    for r in rows: im.paste(r.convert('RGB'), (0, y)); y += r.height + 16
    im.save(out, quality=90); return im

def apercu_tv(ban, prof, out):
    """Bannière entière (TV) avec les zones, pour vérifier."""
    v = ban.convert('RGB').copy(); d = ImageDraw.Draw(v)
    d.rectangle((ZX0, ZY0, ZX1, ZY1), outline='red', width=5); d.line((0, ZY0, W, ZY0), fill='orange', width=4); d.line((0, ZY1, W, ZY1), fill='orange', width=4)
    v.resize((1600, 900), Image.LANCZOS).save(out, quality=88)

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    nums = [int(a) for a in sys.argv[2:]] or [1, 2, 3]; bans, profs = {}, {}
    for n in nums:
        bans[n] = globals()[f'banniere_{n}'](); profs[n] = globals()[f'profil_{n}']()
        bans[n].convert('RGB').save(f'{out}/banniere_{n}.jpg', quality=92)
        rond(profs[n]).save(f'{out}/profil_{n}_rond.png'); profs[n].convert('RGB').save(f'{out}/profil_{n}.jpg', quality=95)
        apercu_tv(bans[n], profs[n], f'{out}/zones_{n}.jpg')
        print(n, os.path.getsize(f'{out}/banniere_{n}.jpg') // 1024, 'Ko')
    planche(bans, profs, f'{out}/planche_3_propositions.jpg')
