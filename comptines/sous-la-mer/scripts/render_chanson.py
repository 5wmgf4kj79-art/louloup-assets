import config as CFG
import numpy as np, cv2, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 24
CUT0, CUT1 = 102.15, 108.55        # phrase du quiz retirée (4 mesures à 150 bpm : le rythme reste calé)
OUTRO = 16.0                       # défilé 9,6 s + Louloup applaudit 6,4 s, puis fondu de la musique
DUR = CUT0 + OUTRO                 # 118.15 s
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

# --- personnages plein écran (boucles parfaites 16 fps)
names = ['1_poisson_clown', '2_pieuvre', '3_baleine', '4_crabe', '5_tortue', '6_meduse', '7_etoile_de_mer', '8_dauphin']
import chars as CH   # personnages sur fond vert incrustés sur le décor (à partir de Sous la mer)
def char_frame(n, lt, dur=None): return CH.char_frame(n, lt, dur)

# --- carton titre
font_big = ImageFont.truetype(FONT, 120)
blur = Image.fromarray(cv2.cvtColor(bg.astype(np.uint8), cv2.COLOR_BGR2RGB)).filter(ImageFilter.GaussianBlur(12))
def title_img(scale, y_off, base=None):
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
    im.alpha_composite(layer, ((W - lw) // 2, (H - lh) // 2 + int(y_off)))
    return cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR)

def bounce(t):  # rebond d'entrée
    if t < 0.6:
        x = t / 0.6; return 0.3 + 0.85 * (1 - (1 - x) ** 3), 0
    return 1.0 + 0.04 * np.sin((t - 0.6) * 5), 0

# --- timeline (temps de la chanson d'origine)
P_, C_ = 'S:7_parle_ecoute:30', 'S:5_chante:14'
T = [(0, 1.30, 'titre'),
     (1.30, 3.90, P_), (3.90, 7.20, C_), (7.20, 8.05, 'L:danse'),                       # intro
     (8.05, 11.10, P_), (11.10, 14.00, C_), (14.00, 16.85, P_), (16.85, 20.40, C_),      # refrain 1
     (20.40, 27.06, 'C:1_poisson_clown'), (27.06, 33.19, 'C:2_pieuvre'),                # couplet 1
     (33.19, 39.68, 'C:3_baleine'), (39.68, 46.26, 'C:4_crabe'),                        # couplet 2
     (46.26, 49.17, C_), (49.17, 51.98, P_), (51.98, 54.77, C_), (54.77, 57.90, P_), (57.90, 58.60, 'L:danse'),  # refrain 2
     (58.60, 64.77, 'C:5_tortue'), (64.77, 70.90, 'C:6_meduse'),                        # couplet 3
     (70.90, 77.56, 'C:7_etoile_de_mer'), (77.56, 83.90, 'C:8_dauphin'),                # couplet 4
     (83.90, 87.18, P_), (87.18, 90.21, 'C:1_poisson_clown'), (90.21, 91.61, 'C:2_pieuvre'), (91.61, 93.01, 'C:8_dauphin'),  # pont
     (93.01, 96.60, C_),
     (96.60, 99.59, P_), (99.59, CUT0, C_)]                                             # refrain final
# outro (temps de sortie)
o = CUT0
for n in names:
    T.append((o, o + 1.2, 'C:' + n)); o += 1.2
T.append((o, DUR, 'B:bravo'))   # applaudit, clip joué une fois vers l'avant (pas d'aller-retour)
FIN_TITRE = o

PLAN={}  # (ancien essai de synchro syllabe par syllabe : refusé par Ivan, ne pas réutiliser)

CAD={'L':(1.0,960,540),'M':(1.3,960,560),'G':(1.8,960,420)}
SEQ=iter('LML'+'MLGM'+'LMLGL'+'M'+'G'+'ML')
FRAMING={}
for e in T:
    if e[2].startswith('S:') or e[2]=='L:danse': FRAMING[e]=next(SEQ)
def cam(img,e,lt):
    z0,cx,cy=CAD[FRAMING[e]]; z=z0*(1+0.05*lt/(e[1]-e[0]))
    w,h=int(W/z),int(H/z); x=int(min(max(cx-w/2,0),W-w)); y=int(min(max(cy-h/2,0),H-h))
    return cv2.resize(img[y:y+h,x:x+w],(W,H),interpolation=cv2.INTER_LANCZOS4)

def render(t):
    for a, b, k in T:
        if a <= t < b: break
    lt = t - a
    if k == 'titre':
        s, y = bounce(lt); return title_img(s, y)
    if k.startswith('C:'): return char_frame(k[2:], lt, b - a)
    if k == 'B:bravo':   # 4_applaudit_saute, images 2 -> 118, vitesse ~0,76
        f = 2 + (118 - 2) * min(1, lt / (b - a)); return lou_frame_idx('4_applaudit_saute', int(f), False)
    if k.startswith('S:'):
        _, clip, st = k.split(':'); dur = b - a
        st = max(0, min(int(st), 120 - int(dur * 24)))
        return cam(lou_frame_idx(clip, min(120, st + int(lt * 24)), False),(a,b,k),lt)
    if k=='L:danse': return cam(lou_frame(k[2:], lt),(a,b,k),lt)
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
