import config as CFG
import numpy as np, cv2, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 24
CUT0, CUT1 = 191.77, 200.50        # phrase du quiz retirée (20 temps = 5 mesures, temps détectés autour de la coupe : ~137 bpm)
OUTRO = 16.0                       # défilé 9,6 s + Louloup applaudit 6,4 s, puis fondu de la musique
DUR = CUT0 + OUTRO                 # 118.15 s
RES = f'{CFG.CLIPS}/{CFG.CLIP_PREFIX}'
ANIM = CFG.ANIM + '/'
FONT = CFG.FONT
TITRE = "Les super-héros avec Louloup"

def load(path, w=None, h=None):
    cap = cv2.VideoCapture(path); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(f)
    return fr

# --- Louloup : boucles aller-retour de la partie utile
lou_src = {k: load(RES + k + '.mp4') for k in ['5_chante', '7_parle_ecoute', '6_danse_marche', '4_applaudit_saute']}
parts = {'chante': ('5_chante', 14, 90), 'parle': ('7_parle_ecoute', 30, 90),
         'danse': ('6_danse_marche', 0, 120), 'bravo': ('4_applaudit_saute', 0, 120)}
def pingpong(a, b): return list(range(a, b + 1)) + list(range(b - 1, a, -1))
seqs = {k: (v[0], pingpong(v[1], v[2])) for k, v in parts.items()}

bg = cv2.imread(CFG.DECOR)[:, :, :3].astype(np.float32)
S = 0.82; LW, LH = int(1920 * S), int(1104 * S)
LX, LY = (W - LW) // 2, H - LH + 40 - 130

def lou_frame(kind, lt):
    clip, seq = seqs[kind]
    return lou_frame_idx(clip, seq[int(lt * 24) % len(seq)], False)

def lou_frame_idx(clip, i, mir):
    f = lou_src[clip][i].astype(np.int32)
    b, g, r = f[..., 0], f[..., 1], f[..., 2]
    key = (g > 150) & (g > r + 60) & (g > b + 60)
    spill = (g > r) & (g > b) & ~key
    f[..., 1] = np.where(spill, np.maximum(r, b), g)
    bord = (cv2.dilate(key.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0) & ~key   # bord de Louloup : plus aucun reflet vert
    f[..., 1] = np.where(bord & (f[..., 1] > (r + b) // 2), (r + b) // 2, f[..., 1])
    a = cv2.erode(np.where(key, 0, 255).astype(np.uint8), np.ones((5, 5), np.uint8))   # enlève le liseré vert (gros plans)   # enlève le liseré vert (gros plans)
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

# --- personnages plein écran (boucles parfaites 16 fps)
names = ['1_guepard', '2_lion', '3_elephant', '4_aigle', '5_kangourou', '6_chat', '7_chien', '8_souris']
import chars as CH   # personnages sur fond vert incrustés sur le décor (à partir de Sous la mer)
def char_frame(n, lt, dur=None, mode='ab'): return CH.char_frame(n, lt, dur, mode=mode)


# --- nouvelles animations de Louloup (Wan 2.2, 768x432, 16 i/s, boucle : même image au début et à la fin)
EXTRAS = {}
def extra_frames(n):
    if n not in EXTRAS:
        cap = cv2.VideoCapture(f'{CFG.WORK}/extras/{n}.mp4'); fr = []
        while True:
            ok, f = cap.read()
            if not ok: break
            fr.append(f)
        EXTRAS[n] = fr
    return EXTRAS[n]
# même taille et même place que Louloup des clips (pieds et centre alignés)
XS = 836 / 395; XW, XH = int(768 * XS), int(432 * XS); XX, XY = int(935 - 372 * XS), int(950.6 - 413 * XS)
def extra_at(n, pos):
    fr = extra_frames(n); i = min(int(pos), len(fr) - 1); f = fr[i].astype(np.int32)
    b, g, r = f[..., 0], f[..., 1], f[..., 2]
    key = (g > 150) & (g > r + 60) & (g > b + 60)
    spill = (g > r) & (g > b) & ~key
    f[..., 1] = np.where(spill, np.maximum(r, b), g)
    a = cv2.GaussianBlur(np.where(key, 0, 255).astype(np.uint8), (3, 3), 0)
    f = cv2.resize(f.astype(np.uint8), (XW, XH), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    a = (cv2.resize(a, (XW, XH), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255)[..., None]
    out = bg.copy()
    y0, y1 = max(XY, 0), min(XY + XH, H); x0, x1 = max(XX, 0), min(XX + XW, W)
    sf = f[y0 - XY:y1 - XY, x0 - XX:x1 - XX]; sa = a[y0 - XY:y1 - XY, x0 - XX:x1 - XX]
    out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - sa) + sf * sa
    return out.astype(np.uint8)

# --- carton titre
font_big = ImageFont.truetype(FONT, 120)
blur = Image.fromarray(cv2.cvtColor(bg.astype(np.uint8), cv2.COLOR_BGR2RGB)).filter(ImageFilter.GaussianBlur(12))
def title_img(scale, y_off, base=None):
    im = (base or blur).copy().convert('RGBA')
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    lines = ["Les super-héros", "avec Louloup"]
    y = 330
    for ln in lines:
        bb = d.textbbox((0, 0), ln, font=font_big, stroke_width=10)
        d.text(((W - (bb[2] - bb[0])) // 2, y), ln, font=font_big, fill='#FFD23F', stroke_width=10, stroke_fill='#1B3A6B')
        y += 170
    lw, lh = int(W * scale), int(H * scale)
    layer = layer.resize((lw, lh), Image.LANCZOS)
    im.alpha_composite(layer, ((W - lw) // 2, (H - lh) // 2 + int(y_off)))
    return cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR)

def bounce(t):  # rebond d'entrée
    if t < 0.6:
        x = t / 0.6; return 0.3 + 0.85 * (1 - (1 - x) ** 3), 0
    return 1.0 + 0.04 * np.sin((t - 0.6) * 5), 0

# --- timeline (temps de la chanson d'origine ; débuts de ligne = sous-titres Suno - 0,08 s)
# Louloup : ('S', clip, image de départ, fin de la voix) -> vitesse calculée pour que la bouche bouge pendant toute la phrase
C_ = lambda ve: ('S', '5_chante', 14, ve)          # bouche qui bouge 14 -> 90
P_ = lambda ve: ('S', '7_parle_ecoute', 30, ve)    # bouche qui bouge 33 -> 90
D_ = ('D', '6_danse_marche', 2, None)              # instrumental : danse jouée vers l'avant (vitesse 1)
T = [(0, 4.55, 'titre'),
     # intro parlée : bouche calée sur la voix isolée (voix 4,6 -> 8,1 / 11,1 -> 18,6) ; 5_chante = bouche qui bouge sans arrêt 14 -> 89
     (4.55, 8.30, ('S', '5_chante', 13, None, 0.927)),            # « Allô, allô, ici Loulou ! » : bouche 14 -> 89 de 4,6 s à 8,0 s
     (8.30, 11.07, D_),
     (11.07, 13.50, ('S', '5_chante', 13, None, 1.0)),            # « Armure rouge et or… »
     (13.50, 14.52, 'C:4_aigle'), (14.52, 15.54, 'C:7_chien'), (15.54, 16.56, 'C:5_kangourou'), (16.56, 17.60, 'C:1_guepard'),  # « 3, 2, 1… »
     (17.60, 18.70, ('S', '5_chante', 63, None, 1.0)),            # « … on s'envole ! » : la bouche se ferme à 18,6 s avec la voix
     (18.70, 20.21, D_),
     (20.21, 23.46, P_(22.7)), (23.46, 27.49, C_(26.5)), (27.49, 30.89, P_(30.5)), (30.89, 35.60, C_(35.3)), (35.60, 38.27, D_),  # refrain 1
     (38.27, 52.73, 'C:1_guepard'), (52.73, 66.58, 'C:2_lion'),            # couplet 1
     (66.58, 80.97, 'C:3_elephant'), (80.97, 96.30, 'C:4_aigle'),          # couplet 2
     (96.30, 99.46, P_(98.6)), (99.46, 103.47, C_(103.0)), (103.47, 106.73, P_(106.4)), (106.73, 111.40, C_(110.9)), (111.40, 113.56, D_),  # refrain 2
     (113.56, 127.78, 'C:5_kangourou'), (127.78, 141.58, 'C:6_chat'),      # couplet 3
     (141.58, 155.72, 'C:7_chien'), (155.72, 170.10, 'C:8_souris'),        # couplet 4
     (170.10, 173.86, P_(173.8)),                                          # pont : 5, 4, 3, 2, 1
     (173.86, 175.00, 'C:4_aigle'), (175.00, 176.20, 'C:5_kangourou'), (176.20, 177.39, 'C:1_guepard'),   # tout le monde vole
     (177.39, 180.69, C_(180.0)),                                          # super Loulou
     (180.69, 181.85, 'C:2_lion'), (181.85, 183.10, 'C:7_chien'), (183.10, 185.01, P_(184.7)),   # et maintenant… on chante
     (185.01, 188.09, C_(187.3)), (188.09, CUT0, P_(191.2))]               # refrain final
o = CUT0
for n in names:
    T.append((o, o + 1.2, 'C:' + n)); o += 1.2
T.append((o, DUR, 'B:bravo'))   # applaudit, clip joué une fois vers l'avant
FIN_TITRE = o

CAD = {'L': (1.0, 960, 540), 'M': (1.3, 960, 560), 'G': (1.8, 960, 420)}
SEQ = iter('LMLGM' + 'LMLML' + 'GMLML' + 'MGL' + 'ML')   # jamais 2 fois le même cadrage de suite, G rare
FRAMING = {}
for e in T:
    if isinstance(e[2], tuple): FRAMING[e] = next(SEQ)
def cam(img, e, lt):
    z0, cx, cy = CAD[FRAMING[e]]; z = z0 * (1 + 0.05 * lt / (e[1] - e[0]))
    w, h = int(W / z), int(H / z); x = int(min(max(cx - w / 2, 0), W - w)); y = int(min(max(cy - h / 2, 0), H - h))
    return cv2.resize(img[y:y + h, x:x + w], (W, H), interpolation=cv2.INTER_LANCZOS4)

def speed_of(a, b, k):
    typ, clip, st, ve = k
    if typ == 'D': sp = 1.0
    else:
        z = 90 - (14 if clip == '5_chante' else 33)
        sp = min(1.3, max(0.75, z / 24 / max(0.5, ve - a)))
    return min(sp, (118 - st) / 24 / (b - a))   # jamais au-delà de l'image 118

def lou_at(clip, pos):   # fondu entre images voisines pour les positions non entières
    i = int(pos); f = pos - i
    A = lou_frame_idx(clip, i, False)
    if f < 0.15 or i >= 120: return A
    B = lou_frame_idx(clip, i + 1, False)
    return cv2.addWeighted(A, 1 - f, B, f, 0)

def render(t):
    for e in T:
        a, b, k = e
        if a <= t < b: break
    lt = t - a
    if k == 'titre':
        s, y = bounce(lt); return title_img(s, y)
    if isinstance(k, tuple) and k[0] == 'X':
        return cam(extra_at(k[1], lt * 16 * k[2]), e, lt)
    if isinstance(k, tuple) and len(k) == 5:   # plan calé sur la voix : vitesse fixe, images entières
        return cam(lou_frame_idx(k[1], min(120, k[2] + int(lt * 24 * k[4])), False), e, lt)
    if isinstance(k, tuple):   # comme Sous la mer : vitesse normale, images entières, pas de fondu
        st = max(0, min(k[2], 120 - int((b - a) * 24)))
        return cam(lou_frame_idx(k[1], min(120, st + int(lt * 24)), False), e, lt)
    if k.startswith('C:'):
        mode = 'ab' if b - a > 4 else ('a' if a >= CUT0 else 'b')   # couplets : alternance ; pont : 2e action ; défilé : 1re
        if mode == 'b': lt += 0.5   # plans courts : on démarre la 2e action en plein mouvement
        return char_frame(k[2:], lt, b - a, mode)
    if k == 'B:bravo':   # 4_applaudit_saute, images 2 -> 118
        f = 2 + (118 - 2) * min(1, lt / (b - a)); return lou_frame_idx('4_applaudit_saute', int(f), False)

if __name__ == '__main__':
    out = sys.argv[1]
    i0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    i1 = int(sys.argv[3]) if len(sys.argv) > 3 else int(DUR * FPS)
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        ff.stdin.write(render(i / FPS).tobytes())
        if i % 600 == 0: print(i, flush=True)
    ff.stdin.close(); ff.wait()
