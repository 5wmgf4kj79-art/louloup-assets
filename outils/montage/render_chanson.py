import numpy as np, cv2, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 24
CUT0, CUT1 = 118.0, 125.2          # phrase du quiz retirée
DUR = 140.4 - (CUT1 - CUT0)        # 133.2 s
RES = '/home/claude/res/astronaute/astronaute_'
ANIM = '/home/claude/anim/'
FONT = '/root/.fonts/Fredoka-Bold.ttf'
TITRE = "Dans l'espace avec Louloup"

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

bg = cv2.imread('/home/claude/montage/decor_chanson.png')[:, :, :3].astype(np.float32)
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
names = ['1_fusee', '2_lune', '3_etoile', '4_alien', '5_robot', '6_saturne', '7_soleil', '8_soucoupe']
chars = {n: load(ANIM + n + '.mp4') for n in names}
cache = {}
def char_frame(n, lt):
    fr = chars[n]; i = int(lt * 16) % len(fr)
    k = (n, i)
    if k not in cache:
        cache[k] = cv2.resize(fr[i], (W, H), interpolation=cv2.INTER_LANCZOS4)
    return cache[k]

# --- carton titre
font_big = ImageFont.truetype(FONT, 120)
blur = Image.fromarray(cv2.cvtColor(bg.astype(np.uint8), cv2.COLOR_BGR2RGB)).filter(ImageFilter.GaussianBlur(12))
def title_img(scale, y_off, base=None):
    im = (base or blur).copy().convert('RGBA')
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    lines = ["Dans l'espace", "avec Louloup"]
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
T = [(0, 2.38, 'titre'), (2.38, 5.7, 'S:7_parle_ecoute:30'), (5.7, 9.38, 'S:5_chante:14'),
     (9.38, 11.5, 'S:7_parle_ecoute:30'), (11.5, 15.6, 'S:5_chante:14'), (15.6, 19.0, 'S:7_parle_ecoute:30'), (19.0, 22.26, 'S:5_chante:14'), (22.26, 23.88, 'L:danse'),
     (23.88, 31.16, 'C:1_fusee'), (31.16, 38.02, 'C:2_lune'), (38.02, 45.32, 'C:3_etoile'), (45.32, 53.06, 'C:4_alien'),
     (53.06, 56.56, 'S:5_chante:14'), (56.56, 59.48, 'S:7_parle_ecoute:30'), (59.48, 63.22, 'S:5_chante:14'), (63.22, 66.64, 'S:7_parle_ecoute:30'), (66.64, 67.62, 'L:danse'),
     (67.62, 75.10, 'C:5_robot'), (75.10, 82.42, 'C:6_saturne'), (82.42, 89.96, 'C:7_soleil'), (89.96, 96.92, 'C:8_soucoupe'),
     (96.92, 100.54, 'C:1_fusee'), (100.54, 104.20, 'S:5_chante:14'), (104.20, 106.70, 'C:5_robot'),
     (106.70, 108.9, 'S:7_parle_ecoute:30'), (108.9, 111.96, 'S:5_chante:14'), (111.96, 114.3, 'S:7_parle_ecoute:30'), (114.3, CUT0, 'S:5_chante:14')]
# outro (temps de sortie)
o = CUT0
for n in names:
    T.append((o, o + 1.2, 'C:' + n)); o += 1.2
T.append((o, DUR, 'L:bravo'))
FIN_TITRE = o

import lipplan
SHOTS=[]
PLAN={}
for k,(a,b,c) in enumerate(SHOTS):
    seq=lipplan.shot(c,a,b); mir=False
    f0=int(round(a*FPS))
    for j,i in enumerate(seq): PLAN[f0+j]=('5_chante' if c=='chante' else '7_parle_ecoute',i,mir)

CAD={'L':(1.0,960,540),'M':(1.3,960,560),'G':(1.8,960,420)}
SEQ=iter('LM'+'LGML'+'M'+'MLGL'+'M'+'M'+'GLML')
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
    if k.startswith('C:'): return char_frame(k[2:], lt)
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
