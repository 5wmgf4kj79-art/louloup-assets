import config as CFG
import numpy as np, cv2, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 24
CUT0, CUT1 = 101.88, 112.0         # phrase du quiz retirée (« Maintenant, petit malin… à la fin », note tenue jusqu'à ~111.5)
FIN = 132.5                        # fin de la vidéo (temps chanson) : fondu sonore 2,5 s (l'instrumental final dure 40 s)
DUR = FIN - (CUT1 - CUT0)
RES = f'{CFG.CLIPS}/{CFG.CLIP_PREFIX}'
ANIM = CFG.ANIM + '/'
FONT = CFG.FONT
TITRE = "Sous la mer avec Louloup"

def load(path, w=None, h=None):
    cap = cv2.VideoCapture(path); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(f)
    return fr

# --- Louloup : boucles aller-retour de la partie utile
import os
HD = os.environ.get('LOULOUP_CLIPS_HD', CFG.WORK + '/clips_hd/')
LS = (1968, 1131)                      # clips HD (x4 Real-ESRGAN) ramenés à la taille utile : net même en plan moyen
def load_hd(path):
    return [cv2.resize(f, LS, interpolation=cv2.INTER_AREA) for f in load(path)]
lou_src = {k: load_hd(HD + k + '.mp4') for k in ['4_applaudit_saute', '5_chante', '6_danse_marche', '7_parle_ecoute']}
class Piste:
    """plans chantés : images déjà préparées (bouche greffée, calée sur la voix), lues dans l'ordre"""
    def __init__(self, p):
        import json
        self.idx = {int(k): v for k, v in json.load(open(p + '.json')).items()}; self.p = p; self.cap = None; self.pos = None
    def get(self, fi):
        j = self.idx[fi] if fi in self.idx else self.idx[max(k for k in self.idx if k <= fi)]
        if self.cap is None or self.pos != j:
            self.cap = cv2.VideoCapture(self.p); self.cap.set(cv2.CAP_PROP_POS_FRAMES, j)
        ok, f = self.cap.read(); self.pos = j + 1
        return f
PISTE = None
if os.path.exists(CFG.WORK + '/piste_bouche.mp4.json'): PISTE = Piste(CFG.WORK + '/piste_bouche.mp4')
parts = {'chante': ('5_chante', 14, 90), 'parle': ('7_parle_ecoute', 30, 90),
         'danse': ('6_danse_marche', 0, 120), 'bravo': ('4_applaudit_saute', 0, 120)}
def pingpong(a, b): return list(range(a, b + 1)) + list(range(b - 1, a, -1))
seqs = {k: (v[0], pingpong(v[1], v[2])) for k, v in parts.items()}

bg = cv2.resize(cv2.imread(CFG.DECOR), (W, H), interpolation=cv2.INTER_LANCZOS4)[:, :, :3].astype(np.float32)
S = 0.82; LW, LH = int(1920 * S), int(1104 * S)
LX, LY = (W - LW) // 2, H - LH + 40 - 130

def lou_frame(kind, lt):
    clip, seq = seqs[kind]
    return lou_frame_idx(clip, seq[int(round(lt * 24)) % len(seq)], False)

def lou_frame_idx(clip, i, mir, img=None):
    f = (lou_src[clip][i] if img is None else img).astype(np.int32)
    b, g, r = f[..., 0], f[..., 1], f[..., 2]
    key = (g > 150) & (g > r + 60) & (g > b + 60)
    spill = (g > r) & (g > b) & ~key
    f[..., 1] = np.where(spill, np.maximum(r, b), g)
    a = np.where(key, 0, 255).astype(np.uint8)
    if mir: f = f[:, ::-1].copy(); a = a[:, ::-1].copy()
    f = cv2.resize(f.astype(np.uint8), (LW, LH), interpolation=cv2.INTER_LANCZOS4)
    a = cv2.resize(cv2.GaussianBlur(a, (3, 3), 0), (LW, LH), interpolation=cv2.INTER_LINEAR)
    out = bg.copy()
    # zone visible
    y0, y1 = max(LY, 0), min(LY + LH, H)
    sub_f = f[y0 - LY:y1 - LY].astype(np.float32); sub_a = (a[y0 - LY:y1 - LY].astype(np.float32) / 255)[..., None]
    reg = out[y0:y1, LX:LX + LW]
    out[y0:y1, LX:LX + LW] = reg * (1 - sub_a) + sub_f * sub_a
    return out.astype(np.uint8)

# --- personnages (fond vert, ou magenta si personnage vert) incrustés sur le décor légèrement flouté, centrés et grands
names = ['1_poisson_clown', '2_pieuvre', '3_baleine', '4_crabe', '5_tortue', '6_meduse', '7_etoile_de_mer', '8_dauphin']
chars = {n: load(ANIM + n + '.mp4') for n in names}
bg_flou = cv2.GaussianBlur(bg, (0, 0), 5)
def keyer(f):
    f = f.astype(np.int32); b, g, r = f[..., 0], f[..., 1], f[..., 2]
    if r[3, 3] > 150 and b[3, 3] > 150 and g[3, 3] < 100:          # fond magenta
        key = (r > 120) & (b > 120) & (g < r - 50) & (g < b - 50)
        spill = (r > g) & (b > g) & ~key & (np.minimum(r, b) > g + 30)
        f[..., 2] = np.where(spill, np.minimum(r, g + 20), r); f[..., 0] = np.where(spill, np.minimum(b, g + 20), b)
    else:
        key = (g > 120) & (g > r + 50) & (g > b + 50)
        spill = (g > r) & (g > b) & ~key; f[..., 1] = np.where(spill, np.maximum(r, b), g)
    a = np.where(key, 0, 255).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(a)
    if n > 1:
        big = 1 + np.argmax(st[1:, 4]); keep = st[:, 4] > st[big, 4] * 0.02; keep[0] = False
        a = np.where(keep[lab], 255, 0).astype(np.uint8)
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (3, 3), 0)
    return f.astype(np.uint8), a
boite = {}
for n in names:   # boîte commune à toute la boucle (le personnage ne saute pas)
    al = np.max([keyer(f)[1] for f in chars[n][::4]], axis=0); ys, xs = np.where(al > 0)
    boite[n] = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
cache = {}
def char_frame(n, lt):
    fr = chars[n]; i = int(lt * 16) % len(fr)
    k = (n, i)
    if k not in cache:
        if len(cache) > 200: cache.clear()
        f, a = keyer(fr[i]); x0, y0, x1, y1 = boite[n]
        s = min(840 / (y1 - y0), 1500 / (x1 - x0)); w, h = int((x1 - x0) * s), int((y1 - y0) * s)
        f = cv2.resize(f[y0:y1, x0:x1], (w, h), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
        a = (cv2.resize(a[y0:y1, x0:x1], (w, h), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255)[..., None]
        out = bg_flou.copy(); X, Y = (W - w) // 2, (H - h) // 2 - 20
        # ombre douce sous le personnage
        sh = np.zeros((H, W), np.float32); cv2.ellipse(sh, (W // 2, Y + h + 10), (int(w * 0.3), 22), 0, 0, 360, 1, -1)
        sh = cv2.GaussianBlur(sh, (0, 0), 14)[..., None] * 0.35; out = out * (1 - sh) + np.array([60, 30, 10], np.float32) * sh
        out[Y:Y + h, X:X + w] = out[Y:Y + h, X:X + w] * (1 - a) + f * a
        cache[k] = out.astype(np.uint8)
    return cache[k]

# --- carton titre
font_big = ImageFont.truetype(FONT, 120)
blur = Image.fromarray(cv2.cvtColor(bg.astype(np.uint8), cv2.COLOR_BGR2RGB)).filter(ImageFilter.GaussianBlur(12))
def title_img(scale, y_off, base=None, alpha=1.0):
    im = (base or blur).copy().convert('RGBA')
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    lines = ["Sous la mer", "avec Louloup"]
    y = 330
    for ln in lines:
        bb = d.textbbox((0, 0), ln, font=font_big, stroke_width=10)
        d.text(((W - (bb[2] - bb[0])) // 2, y), ln, font=font_big, fill='#FFD23F', stroke_width=10, stroke_fill='#1B3A6B')
        y += 170
    lw, lh = int(W * scale), int(H * scale)
    layer = layer.resize((lw, lh), Image.LANCZOS)
    if alpha < 1: layer.putalpha(layer.getchannel('A').point(lambda v: int(v * alpha)))
    im.alpha_composite(layer, ((W - lw) // 2, (H - lh) // 2 + int(y_off)))
    return cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR)

def lisse(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def titre_anim(t):
    """V8 : apparition douce (fondu + léger zoom qui se pose, sans rebond ni à-coup), puis très lente avancée"""
    alpha = lisse(t / 0.5); s = 0.9 + 0.1 * lisse(t / 0.9) + 0.02 * max(t - 0.9, 0) / 1.2
    return s, 0, alpha
FONDU_TITRE = (1.68, 1.96)          # fondu enchaîné titre -> Louloup

# --- timeline (temps de la chanson d'origine)
# temps = marqueurs de phrases (transcription v2 avec les vraies paroles, vérifiée voix seule + chanson)
# V4 (4 déc.) : début = montage rapide des 8 animaux, calé sur les mots (Ivan : « rends le début cool à voir »)
# V5 (4 déc.) : début plus calme (3 animaux seulement) ; Louloup avec SA VRAIE BOUCHE (clips qui chantent / parlent),
# le clip avance plus ou moins vite pour que sa bouche suive la voix (natif.py) : aucune bouche collée au début
T = [(0, 1.68, 'titre'), (1.68, 2.64, 'N:5_chante'), (2.64, 4.08, 'N:?a'), (4.08, 8.16, 'N:?b'),   # V8 : bouche ronde (O) sur « Glouglou, glouglou », coupe sur « ici Louloup ! »
     (8.16, 10.48, 'N:?c'), (10.48, 13.92, 'D:6_danse_marche:0:1.0'),      # V10 : Louloup danse (zoom) là où la synchro était faible
     (13.92, 15.44, 'A:6_meduse'), (15.44, 16.96, 'A:5_tortue'),
     (16.96, 19.76, 'F:6_danse_marche:20:1.0:1_poisson_clown,6_meduse,5_tortue,4_crabe'),   # V10 : fête avec les poissons arc-en-ciel
     (19.76, 27.04, 'C:1_poisson_clown'), (27.04, 33.12, 'C:2_pieuvre'), (33.12, 39.72, 'C:3_baleine'), (39.72, 46.28, 'C:4_crabe'),
     (46.28, 48.32, 'N:?G'), (48.32, 51.96, 'D:6_danse_marche:30:1.0'), (51.96, 54.78, 'N:?I'),
     (54.78, 57.76, 'F:4_applaudit_saute:0:1.0:1_poisson_clown,2_pieuvre,3_baleine,4_crabe'),     # les 4 premiers amis dansent avec lui
     (57.76, 64.82, 'C:5_tortue'), (64.82, 70.94, 'C:6_meduse'), (70.94, 77.60, 'C:7_etoile_de_mer'), (77.60, 83.82, 'C:8_dauphin'),
     (83.82, 87.16, 'N:?K'), (87.16, 90.20, 'F:6_danse_marche:0:1.0:1_poisson_clown,2_pieuvre,3_baleine,4_crabe,5_tortue,6_meduse,7_etoile_de_mer,8_dauphin'),          # « Tout le monde nage… »
     (90.20, 93.00, 'F:4_applaudit_saute:20:1.0:5_tortue,6_meduse,7_etoile_de_mer,8_dauphin,1_poisson_clown,2_pieuvre,3_baleine,4_crabe'), (93.00, 96.24, 'N:?N'),     # « Tout le monde fait des bulles… »
     (96.24, 98.66, 'N:?L'), (98.66, CUT0, 'F:4_applaudit_saute:30:1.0:1_poisson_clown,2_pieuvre,3_baleine,4_crabe,5_tortue,6_meduse,7_etoile_de_mer,8_dauphin')]          # final en fête, Louloup saute de joie
_NAT = CFG.WORK + '/ls/natif_v10.json'   # V9 : bouche ronde tenue sur « Loulou » / « plongeon » ([clip, image, miroir])
NATIF = {int(k): tuple(v) for k, v in __import__('json').load(open(_NAT)).items()} if __import__('os').path.exists(_NAT) else {}
# V7 : tous les refrains avec la vraie bouche ; 'N:?X' = clip choisi par natif2.py (alternance 5_chante / 7_parle_ecoute)
COMPTE = [(5.20, '3'), (5.46, '2'), (5.90, '1')]     # « 3, 2, 1… » : gros chiffres
BULLES = (6.74, 7.62)   # V9 : la vague de bulles arrive APRÈS « plongeon » (bouche ronde visible pendant le mot)
import json as _j, os as _o
T_BRUT = list(T)
_PL = CFG.WORK + '/ls/plans_v4.json'
if _o.path.exists(_PL):
    _p = _j.load(open(_PL)); T = [(a, b, f"S:{_p[k[2:]][0]}:{_p[k[2:]][1]}" if k.startswith('S:') and len(k) == 3 else k) for a, b, k in T]
# outro (temps de sortie)
o = CUT0
for n in names:
    T.append((o, o + 1.4, 'C:' + n)); o += 1.4
T.append((o, DUR, 'L:bravo'))
FIN_TITRE = o

PLAN={}  # (ancien essai de synchro syllabe par syllabe : refusé par Ivan, ne pas réutiliser)

CAD={'L':(1.0,960,540),'M':(1.25,960,560)}   # V2 : plus de gros plan (image floue), clips HD
SEQ=iter('MLMLMLMLMLMLMLMLM')   # V8 : « Glouglou » en plan rapproché pour voir la bouche ronde
FRAMING={}
for e in T:
    if e[2].startswith(('S:', 'N:')) or e[2]=='L:danse': FRAMING[e]=next(SEQ)
def cam(img,e,lt):
    z0,cx,cy=CAD[FRAMING[e]]; z=z0*(1+0.05*lt/(e[1]-e[0]))
    w,h=int(W/z),int(H/z); x=int(min(max(cx-w/2,0),W-w)); y=int(min(max(cy-h/2,0),H-h))
    return cv2.resize(img[y:y+h,x:x+w],(W,H),interpolation=cv2.INTER_LANCZOS4)

def lou_ref(t):
    """(clip, image) de Louloup chanté à l'instant t (avant la fin de la chanson), sinon None"""
    for a, b, k in T:
        if a <= t < b: break
    else: return None
    lt = t - a
    if k.startswith('S:'):
        _, clip, st = k.split(':'); dur = b - a
        st = max(0, min(int(st), 120 - int(dur * 24)))
        return clip, min(120, st + int(round(lt * 24)))
    if k == 'L:danse':
        clip, seq = seqs['danse']; return clip, seq[int(round(lt * 24)) % len(seq)]
    return None

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
# --- V10 (idée d'Ivan) : là où la synchro galère, Louloup DANSE (seul, avec zoom) ou FÊTE avec les animaux qui dansent en rythme
BEATS = np.load(CFG.WORK + '/ls/beats.npy')            # temps de la chanson (librosa, 152 BPM)
def rebond(t, ph=0.0):
    """0 sur chaque temps, 1 au milieu : le personnage « atterrit » sur le temps"""
    t = t + ph; k = np.searchsorted(BEATS, t) - 1
    if k < 0 or k + 1 >= len(BEATS): return 0.0
    u = (t - BEATS[k]) / (BEATS[k + 1] - BEATS[k]); return float(np.sin(np.pi * u))
_pc = {}
def perso_rgba(n, i, hgt):
    k = (n, i, hgt)
    if k not in _pc:
        if len(_pc) > 400: _pc.clear()
        f, a = keyer(chars[n][i]); x0, y0, x1, y1 = boite[n]; s_ = min(hgt / (y1 - y0), 1.25 * hgt / (x1 - x0))   # les larges (tortue, crabe) moins hauts
        w, h = max(1, int((x1 - x0) * s_)), max(1, int((y1 - y0) * s_))
        _pc[k] = (cv2.resize(f[y0:y1, x0:x1], (w, h), interpolation=cv2.INTER_AREA).astype(np.float32),
                  (cv2.resize(a[y0:y1, x0:x1], (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255)[..., None])
    return _pc[k]
def poser(img, f, a, cx, by):
    h, w = f.shape[:2]; x, y = int(cx - w / 2), int(by - h)
    X0, Y0, X1, Y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if X1 <= X0 or Y1 <= Y0: return
    ff, aa = f[Y0 - y:Y1 - y, X0 - x:X1 - x], a[Y0 - y:Y1 - y, X0 - x:X1 - x]
    img[Y0:Y1, X0:X1] = img[Y0:Y1, X0:X1] * (1 - aa) + ff * aa
# places des danseurs autour de Louloup : (x centre, bas, hauteur) — rang du fond d'abord (plus petits, plus haut)
PLACES = [(400, 690, 230), (1520, 690, 230), (185, 700, 220), (1735, 700, 220),
          (540, 905, 300), (1380, 905, 300), (230, 950, 280), (1690, 950, 280)]
def fete(t, lt, dur, clip, st, vit, amis):
    p = min(len(lou_src[clip]) - 1, st + int(round(lt * 24 * vit)))
    img = lou_frame_idx(clip, p, False).astype(np.float32)
    pl = PLACES[4:] if len(amis) <= 4 else PLACES
    ordre = sorted(range(len(amis)), key=lambda j: pl[j][1])
    for j in ordre:
        n = amis[j]; cx, by, hg = pl[j]; ph = 0.2 * (j % 2)                 # deux groupes un peu décalés
        i = int((lt + 0.37 * j) * 16) % len(chars[n])
        f, a = perso_rgba(n, i, hg)
        sway = 10 * np.sin(np.pi * (t + 0.3 * j) / (2 * 0.395))              # se balance de gauche à droite sur 2 temps
        poser(img, f, a, cx + sway, by - 26 * rebond(t, ph))
    img = img.astype(np.uint8)
    z = 1.10 - 0.10 * lisse(lt / dur)                                          # lent zoom arrière : on découvre la fête
    w, h = int(W / z), int(H / z); x, y = (W - w) // 2, (H - h) // 2
    return cv2.resize(img[y:y + h, x:x + w], (W, H), interpolation=cv2.INTER_LANCZOS4)
def danse(t, lt, dur, clip, st, vit):
    p = min(len(lou_src[clip]) - 1, st + int(round(lt * 24 * vit)))
    img = lou_frame_idx(clip, p, False)
    z = 1.0 + 0.12 * lisse(lt / dur)                                           # zoom avant doux vers Louloup qui danse (pieds toujours visibles)
    w, h = int(W / z), int(H / z); x, y = (W - w) // 2, int((H - h) * 0.55)
    return cv2.resize(img[y:y + h, x:x + w], (W, H), interpolation=cv2.INTER_LANCZOS4)

def char_pop(n, lt, dur):
    """montage rapide : le personnage arrive avec un petit « punch » (léger zoom qui se pose) puis avance doucement"""
    img = char_frame(n, lt); z = 1 + 0.05 * (1 - ease(lt / 0.35)) + 0.03 * lt / dur   # entrée douce
    w, h = int(W / z), int(H / z); x, y = (W - w) // 2, max(0, (H - h) // 2 - 10)
    return cv2.resize(img[y:y + h, x:x + w], (W, H), interpolation=cv2.INTER_LANCZOS4)
_chiffres = {}
def chiffre(c):
    if c not in _chiffres:
        f = ImageFont.truetype(FONT, 420); im = Image.new('RGBA', (520, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.text((260, 280), c, font=f, fill='#FFD23F', stroke_width=16, stroke_fill='#1B3A6B', anchor='mm')
        a = np.array(im); _chiffres[c] = (cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2BGR).astype(np.float32), a[..., 3:].astype(np.float32) / 255)
    return _chiffres[c]
def poser_rgba(img, rgb, al, cx, cy, s):
    h, w = al.shape[:2]; nw, nh = max(1, int(w * s)), max(1, int(h * s))
    rgb = cv2.resize(rgb, (nw, nh)); al = cv2.resize(al, (nw, nh))[..., None]
    x0, y0 = int(cx - nw / 2), int(cy - nh / 2); xa, ya = max(x0, 0), max(y0, 0); xb, yb = min(x0 + nw, W), min(y0 + nh, H)
    if xb <= xa or yb <= ya: return img
    r = rgb[ya - y0:yb - y0, xa - x0:xb - x0]; a = al[ya - y0:yb - y0, xa - x0:xb - x0]
    img = img.astype(np.float32); img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - a) + r * a
    return img.astype(np.uint8)
COMPTE2 = [(84.68, '5'), (85.14, '4'), (85.56, '3'), (85.98, '2'), (86.38, '1')]   # « Tout le monde compte : 5, 4, 3, 2, 1 ! »
def compte(img, t, seq=None, fin=None):
    seq = seq or COMPTE; fin = fin or BULLES[0]
    for k, (tc, c) in enumerate(seq):
        tn = seq[k + 1][0] if k + 1 < len(seq) else fin
        if tc <= t < tn:
            u = (t - tc) / 0.18; s = 1.0 + 0.5 * (1 - ease(u)) if u < 1 else 1.0
            rgb, al = chiffre(c); return poser_rgba(img, rgb, al, 1520, 450, s)
    return img
_rng = np.random.default_rng(7)
_bul = [(_rng.uniform(-40, W + 40), _rng.uniform(14, 85), H + _rng.uniform(0, 900), _rng.uniform(1500, 2600)) for _ in range(140)]
def bulles(img, t):
    if not (BULLES[0] <= t < BULLES[1]): return img
    u = t - BULLES[0]; col = np.zeros((H, W, 3), np.uint8); al = np.zeros((H, W), np.uint8)
    for x, r, y0, v in _bul:
        y = y0 - v * u
        if y < -r or y > H + r: continue
        c = (int(x), int(y)); ri = int(r)
        cv2.circle(al, c, ri, 70, -1, cv2.LINE_AA); cv2.circle(col, c, ri, (255, 240, 220), -1, cv2.LINE_AA)
        cv2.circle(al, c, ri, 220, max(3, ri // 9), cv2.LINE_AA)
        cv2.circle(al, (int(x - r * 0.35), int(y - r * 0.35)), max(2, ri // 5), 230, -1, cv2.LINE_AA)
    a = (al.astype(np.float32) / 255)[..., None]
    return (img * (1 - a) + col * a).astype(np.uint8)

def render(t):
    img = render0(t)
    if FONDU_TITRE[0] <= t < FONDU_TITRE[1]:
        w = lisse((t - FONDU_TITRE[0]) / (FONDU_TITRE[1] - FONDU_TITRE[0])); s_, y_, al = titre_anim(t)
        img = (title_img(s_, y_, alpha=al).astype(np.float32) * (1 - w) + img.astype(np.float32) * w).astype(np.uint8)
    if COMPTE[0][0] <= t < 6.32: img = compte(img, t, COMPTE, 6.32)   # le « 1 » disparaît sur « plongeon »
    if COMPTE2[0][0] <= t < 87.16: img = compte(img, t, COMPTE2, 87.16)
    return bulles(img, t)

def render0(t):
    for a, b, k in T:
        if a <= t < b: break
    lt = t - a
    if k.startswith('A:'): return char_pop(k[2:], lt, b - a)
    if k.startswith('F:'):
        _, clip, st, vit, am = k.split(':'); return fete(t, lt, b - a, clip, int(st), float(vit), am.split(','))
    if k.startswith('D:'):
        _, clip, st, vit = k.split(':'); return danse(t, lt, b - a, clip, int(st), float(vit))
    if k.startswith('N:'):
        clip, p, *mi = NATIF[int(round(t * FPS))]; return cam(lou_frame_idx(clip, p, bool(mi and mi[0])), (a, b, k), lt)
    if k == 'titre':
        s, y, al = titre_anim(lt); return title_img(s, y, alpha=al)
    if k.startswith('C:'):   # couplet : lente avancée de caméra (Ken Burns), le personnage vit
        img = char_frame(k[2:], lt); z = 1 + 0.06 * lisse(lt / (b - a))
        w, h = int(W / z), int(H / z); x, y = (W - w) // 2, max(0, (H - h) // 2 - 15)
        return cv2.resize(img[y:y + h, x:x + w], (W, H), interpolation=cv2.INTER_LANCZOS4)
    if k.startswith('S:'):
        _, clip, st = k.split(':'); dur = b - a
        st = max(0, min(int(st), 120 - int(dur * 24)))
        return cam(lou_frame_idx(None, None, False, PISTE.get(int(round(t * FPS)))),(a,b,k),lt)
    if k=='L:danse': return cam(lou_frame_idx(None, None, False, PISTE.get(int(round(t * FPS)))),(a,b,k),lt)
    fi=int(round(t*FPS))
    if fi in PLAN: return lou_frame_idx(*PLAN[fi])
    return lou_frame(k[2:], lt)

if __name__ == '__main__':
    out = sys.argv[1]
    n = int(DUR * FPS)
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(render(i / FPS).tobytes())
        if i % 600 == 0: print(i, flush=True)
    ff.stdin.close(); ff.wait()
