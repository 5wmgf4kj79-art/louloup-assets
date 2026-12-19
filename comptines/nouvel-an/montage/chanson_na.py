"""NOUVEL AN — Chanson seule (J1) et partie chanson de la Chanson + quiz (J4). 19 déc. 2026.
Construit sur la chanson du Nouvel An, inspiré de Noël (validé le 15 déc. « vraiment parfait ») et de Sous la mer V10 :
- titre en fondu doux (jamais de rebond) ;
- Louloup à l'écran pendant la voix = il CHANTE (5_chante calé sur la voix isolée demucs : sync.seq2 / seq3) ;
- couplets : chaque personnage, action 1 sur sa 1re ligne puis action 2 sur la 2e (boule à facettes : action 1 seulement) ;
- NOUVEAU (Ivan, 19 déc. : « il faut que ça danse, tous ensemble ») : pendant la musique seule, plan de FÊTE :
  Louloup danse au centre (ses clips) et les 8 amis dansent autour avec leur animation <n>_danse (Kaggle), en rythme ;
- 2 personnages max par passage ; cadrages large / moyen seulement ; Louloup net (clips x4).
Usage : python3 chanson_na.py j1|j4 sortie.mp4 [i0 i1]   |   python3 chanson_na.py apercu [j1|j4]
"""
import sys, os, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_chanson as R, sync
import chars as CH
from chroma import key_bgr, clean_alpha
from PIL import Image, ImageDraw

MODE = sys.argv[1] if len(sys.argv) > 1 else 'j1'
if MODE == 'apercu': MODE = sys.argv[2] if len(sys.argv) > 2 else 'j1'; APERCU = True
else: APERCU = False
W, H, FPS = 1920, 1080, 24
CUT0, CUT1 = 165.28, 174.50          # phrase du quiz retirée (20 temps = 5 mesures, 129 bpm)
SONG_END, XF = 173.57, 1.0           # J4 : temps après « … à la fin ! », fondu d'1 s vers le quiz
DUR = CUT0 + 11.6 if MODE != 'j4' else SONG_END + XF + 0.5
R.CUT0 = CUT0; R.DUR = DUR
R.CAD['M'] = (1.25, 960, 430)   # plan moyen : le chapeau pointu de Louloup reste dans l'image
BEATS = np.load(os.environ['LOULOUP_WORK'] + '/beats.npy')

# ---------------- Louloup net (clips x4 détourés), chargés à la demande, 2 clips max en mémoire
HD = os.environ['LOULOUP_HD']; _hd = {}
def lou_hd(clip, i, mir=False, base=None):
    if clip not in _hd:
        if len(_hd) >= 2: _hd.pop(next(iter(_hd)))
        _hd[clip] = (R.load(f'{HD}/{clip}.mp4'), [np.ascontiguousarray(x[:, :, 0]) for x in R.load(f'{HD}/{clip}_alpha.mp4')])   # copie : sinon les 3 canaux restent en mémoire
    col, al = _hd[clip]; i = max(0, min(int(i), len(col) - 1))
    out = (R.bg if base is None else base).copy(); y0, y1 = max(R.LY, 0), min(R.LY + R.LH, R.H)
    f = col[i][y0 - R.LY:y1 - R.LY].astype(np.float32); a = (al[i][y0 - R.LY:y1 - R.LY].astype(np.float32) / 255)[..., None]
    out[y0:y1, R.LX:R.LX + R.LW] = out[y0:y1, R.LX:R.LX + R.LW] * (1 - a) + f * a
    return out.astype(np.uint8)

# ---------------- titre : fondu doux (Ivan, 12 déc. : « je veux pas un truc bizarre »)
font_big = R.ImageFont.truetype(R.FONT, 130)
def title_layer():
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer); gap = 175; y = (H - 2 * gap - 140) // 2
    for ln in ["La fête", "du Nouvel An", "de Louloup"]:
        bb = d.textbbox((0, 0), ln, font=font_big, stroke_width=11)
        d.text(((W - (bb[2] - bb[0])) // 2, y), ln, font=font_big, fill='#FFD23F', stroke_width=11, stroke_fill='#1B3A6B'); y += gap
    return layer
TL = title_layer(); BLUR = R.blur.convert('RGBA')
def smooth(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def title_frame(lt):
    a = smooth(lt / 0.6); z = 0.92 + 0.08 * smooth(lt / 1.4) + 0.015 * max(0, lt - 1.4) / 2.5
    lw, lh = int(W * z), int(H * z); lay = TL.resize((lw, lh), Image.LANCZOS)
    if a < 1: lay.putalpha(Image.eval(lay.getchannel('A'), lambda v: int(v * a)))
    im = BLUR.copy(); im.alpha_composite(lay, ((W - lw) // 2, (H - lh) // 2))
    out = cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR)
    if lt < 0.6: out = (out * smooth(lt / 0.6)).astype(np.uint8)   # la vidéo s'ouvre en fondu
    return out

# ---------------- plans
SY = ('SYNC',)                                       # Louloup chante : bouche calée sur la voix isolée
G = lambda clip, st=2: ('G', clip, st)               # geste / danse seul : clip joué vers l'avant, vitesse 1, images entières
TOUS = ['1_lampion', '2_ballon', '3_chapeau', '4_serpentin', '5_trompette', '6_boule_a_facettes', '7_horloge', '8_feu_d_artifice']
FETE = lambda clip, st=2: ('FETE', clip, st)          # tout le monde danse ensemble (Ivan, 19 déc.)
P = [(0, 4.60, 'titre', None),
  (4.60, 10.40, FETE('6_danse_marche', 2), None),                 # musique seule : tout le monde danse
  (10.40, 14.45, SY, 'L'),                                         # « Ce soir, personne ne dort… pas même Loulou ! »
  (14.45, 16.20, SY, 'M'),                                         # « Monte le son : la plus grande… »
  (16.20, 18.40, SY, 'L'),                                         # « … fête de l'année, »  (coupée en 2 : la bouche suit mieux)
  (18.40, 20.35, ('C', '6_boule_a_facettes', 'a'), None),          # « c'est chez nous ! » : la boule à facettes
  (20.35, 22.35, ('C', '3_chapeau', 'a'), None),                   #   puis le chapeau qui sautille
  (22.35, 25.90, SY, 'L'),                                         # « Saute, saute avec Loulou, »
  (25.90, 29.85, SY, 'M'),                                         # « Ce soir, on fait la fête jusqu'au bout ! »
  (29.85, 31.65, ('C', '8_feu_d_artifice', 'a'), None),            # « Les étoiles descendent danser, »
  (31.65, 33.20, ('C', '2_ballon', 'a'), None),
  (33.20, 36.05, SY, 'L'),                                         # « Et la lune ne veut pas se coucher ! »
  (36.05, 41.00, FETE('6_danse_marche', 2), None),                 # musique seule (20 s) : la fête
  (41.00, 44.70, ('C', '6_boule_a_facettes', 'danse'), None),      #   la boule à facettes danse (2 mesures)
  (44.70, 48.40, G('4_applaudit_saute', 2), 'L'),                  #   Louloup tape des mains en rythme
  (48.40, 52.10, ('C', '3_chapeau', 'danse'), None),               #   le chapeau danse
  (52.10, 56.20, FETE('6_danse_marche', 2), None),                 #   tout le monde danse
  (56.20, 64.10, ('CC', '1_lampion', 60.10), None),                # s'allume / se trémousse comme un flan
  (64.10, 71.40, ('CC', '2_ballon', 67.65), None),                 # flotte / dit bonjour
  (71.40, 78.75, ('CC', '3_chapeau', 75.40), None),                # saute / bondit si haut
  (78.75, 87.50, ('CC', '4_serpentin', 82.50), None),              # se tortille / guilis
  (87.50, 91.10, SY, 'M'),                                         # refrain 2 « Saute, saute avec Loulou, »
  (91.10, 94.90, SY, 'L'),                                         # « Ce soir, on fait la fête jusqu'au bout ! »
  (94.90, 96.75, ('C', '5_trompette', 'a'), None),                 # « Les étoiles descendent danser, »
  (96.75, 98.50, ('C', '7_horloge', 'a'), None),
  (98.50, 101.60, SY, 'M'),                                        # « Et la lune ne veut pas se coucher ! »
  (101.60, 106.60, FETE('6_danse_marche', 2), None),               # musique seule : la fête
  (106.60, 109.40, ('C', '8_feu_d_artifice', 'danse'), None),      #   le feu d'artifice danse
  (109.40, 116.95, ('CC', '5_trompette', 113.30), None),           # joue un air / souffle une grosse note
  (116.95, 126.90, ('CC', '6_boule_a_facettes', 120.70), None),    # tourne (action 1 seulement : _b non utilisée)
  (126.90, 134.55, ('CC', '7_horloge', 131.00), None),             # tape du pied / câlin
  (134.55, 144.20, ('CC', '8_feu_d_artifice', 138.30), None),      # s'envole / étoiles qui rient
  (144.20, 148.00, FETE('4_applaudit_saute', 2), None),            # « Tout le monde lève les bras jusqu'au ciel ! »
  (148.00, 149.85, ('C', '4_serpentin', 'b'), None),               # « Tout le monde fait un bisou… » : le serpentin rit
  (149.85, 151.70, ('C', '1_lampion', 'b'), None),                 # « … à son voisin ! » : le lampion se trémousse
  (151.70, 155.60, FETE('6_danse_marche', 2), None),               # « Tout le monde danse sous les étoiles ! »
  (155.60, 158.80, SY, 'M'),                                       # « Et maintenant… on chante ! »
  (158.80, 160.90, SY, 'L'),                                       # refrain final « Saute, saute avec Loulou, »
  (160.90, CUT0, SY, 'M')]                                         # « Ce soir, on fait la fête jusqu'au bout ! »
if MODE == 'j4':   # phrase du quiz gardée : Louloup la chante, puis tout le monde danse jusqu'au fondu vers le quiz
    P += [(CUT0, 168.00, SY, 'L'), (168.00, 169.75, SY, 'M'), (169.75, 171.60, ('C', '7_horloge', 'b'), None), (171.60, 173.40, SY, 'L'),
          (173.40, DUR, FETE('6_danse_marche', 2), None)]
else:              # fin instrumentale : tout le monde danse, puis Louloup applaudit au milieu de ses amis (fondu au noir)
    P += [(CUT0, CUT0 + 5.0, FETE('6_danse_marche', 2), None), (CUT0 + 5.0, DUR, ('BRAVO',), None)]
T = [e[:3] for e in P]; R.T = T; R.FRAMING = {e[:3]: e[3] for e in P if e[3]}
SEQS = {}
RONDS = [(13.84, 14.30), (24.25, 24.79), (159.85, 160.42)]   # « Loulou » : bouche ronde tenue (Ivan, 4 déc.)
INTRO = (10.40, 14.45)       # phrases parlées-chantées du début : méthode seq3 validée (Noël, 15 déc.)
for e in P:
    if e[2] == SY:
        rr = [r for r in RONDS if e[0] <= r[0] < e[1]]
        SEQS[e[0]] = sync.seq3(e[0], e[1], ronds=rr)    # seq3 partout : bien meilleure que seq2 sur cette chanson (corrélation 0,6-0,9)

# ---------------- personnages : action 1 puis action 2 (boucles entières de 80 images à 16 i/s)
def char_img(n, kind, idx):
    if kind == 'danse': return danse_img(n, idx)
    clips, (px, py, cw, ch) = CH.frames(n); k = kind if kind in clips else 'a'
    c, m = clips[k][int(idx) % (len(clips[k]) - 1)]
    c = c.astype(np.float32); m = m.astype(np.float32) / 255
    out = CH._bg.copy(); y0, y1 = max(py, 0), min(py + ch, H); x0, x1 = max(px, 0), min(px + cw, W)
    out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - m[y0 - py:y1 - py, x0 - px:x1 - px]) + c[y0 - py:y1 - py, x0 - px:x1 - px] * m[y0 - py:y1 - py, x0 - px:x1 - px]
    return out.astype(np.uint8)
def zoom(img, lt, dur, z1=0.05):
    z = 1 + z1 * min(1, lt / dur); w, h = int(W / z), int(H / z); x, y = (W - w) // 2, (H - h) // 2
    return cv2.resize(img[y:y + h, x:x + w], (W, H), interpolation=cv2.INTER_LINEAR)
def char_plan(k, a, b, t):
    lt = t - a
    if k[0] == 'CC':      # 2 lignes : action 1 entière (vitesse ajustée pour finir pile à la 2e ligne), puis action 2
        n, split = k[1], k[2]; L = 80
        if t < split: img = char_img(n, 'a', min(L - 1, lt * L / (split - a)))
        else:
            sp = min(1.35, max(0.85, (L / 16) / (b - split))); img = char_img(n, 'b', min(L - 1, (t - split) * 16 * sp))
        return zoom(img, lt, b - a)
    n, kind = k[1], k[2]
    return zoom(char_img(n, kind, lt * 16 + (8 if kind == 'b' else 0)), lt, b - a, 0.04)

# ---------------- danses des amis (<n>_danse, Kaggle) : détourées, un seul cadrage par ami
ANIM = os.environ['LOULOUP_ANIM']; _dz = {}
def danse_src(n):
    """Images détourées (couleur, alpha) de la danse de n (ou de son action 1 si la danse n'existe pas), recadrées sur l'union."""
    if n not in _dz:
        f = f'{ANIM}/{n}_danse.mp4'
        if not os.path.exists(f): f = f'{ANIM}/{n}.mp4'
        fr = R.load(f); ky = [key_bgr(x) for x in fr]; al = [clean_alpha(a) for _, a in ky]
        u = np.max(np.stack(al), 0) > 0.5; ys, xs = np.where(u)
        y0, y1, x0, x1 = max(0, ys.min() - 4), ys.max() + 5, max(0, xs.min() - 4), xs.max() + 5
        _dz[n] = [(np.ascontiguousarray(c[y0:y1, x0:x1]).astype(np.uint8), (a[y0:y1, x0:x1] * 255).astype(np.uint8)) for (c, _), a in zip(ky, al)]
        del fr, ky, al
    return _dz[n]
_dr = {}
def danse_rgba(n, i, hg):
    src = danse_src(n); i = int(i) % (len(src) - 1); k = (n, i, hg)
    if k not in _dr:
        if len(_dr) > 700: _dr.clear()
        c, a = src[i]; s = min(hg / c.shape[0], 1.15 * hg / c.shape[1]); w, h = max(1, int(c.shape[1] * s)), max(1, int(c.shape[0] * s))
        _dr[k] = (cv2.resize(c, (w, h), interpolation=cv2.INTER_AREA), cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA))
    return _dr[k]
def poser(img, f, a, cx, by):
    h, w = f.shape[:2]; x, y = int(cx - w / 2), int(by - h)
    X0, Y0, X1, Y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if X1 <= X0 or Y1 <= Y0: return
    ff = f[Y0 - y:Y1 - y, X0 - x:X1 - x].astype(np.float32); aa = (a[Y0 - y:Y1 - y, X0 - x:X1 - x].astype(np.float32) / 255)[..., None]
    img[Y0:Y1, X0:X1] = img[Y0:Y1, X0:X1] * (1 - aa) + ff * aa
def danse_img(n, idx):
    """Un ami seul qui danse (plan rapproché), sur le décor flouté de la chanson."""
    out = CH._bg.copy(); f, a = danse_rgba(n, idx, 760); poser(out, f, a, W / 2, CH.CY + 0.68 * H / 2 + 20)
    return out.astype(np.uint8)
def rebond(t, ph=0.0):
    """0 sur chaque temps, 1 au milieu : le personnage « atterrit » sur le temps"""
    t = t + ph; k = np.searchsorted(BEATS, t) - 1
    if k < 0 or k + 1 >= len(BEATS): return 0.0
    u = (t - BEATS[k]) / (BEATS[k + 1] - BEATS[k]); return float(np.sin(np.pi * u))
# places des danseurs autour de Louloup (Sous la mer V10, validé) : (x centre, bas, hauteur) — rang du fond d'abord
PLACES = [(420, 845, 230), (1500, 845, 230), (175, 855, 220), (1745, 855, 220),      # Nouvel An : tous les pieds sur le parquet
          (580, 1005, 290), (1340, 1005, 290), (270, 1035, 270), (1650, 1035, 270)]   # (jamais debout sur la table du buffet)
ORDRE_FETE = ['2_ballon', '6_boule_a_facettes', '8_feu_d_artifice', '7_horloge', '1_lampion', '5_trompette', '3_chapeau', '4_serpentin']
def fete_img(t, lt, clip, st, amis=ORDRE_FETE, louloup=True):
    img = R.bg.astype(np.float32).copy()
    ordre = sorted(range(len(amis)), key=lambda j: PLACES[j][1])
    fond = [j for j in ordre if PLACES[j][1] < 900]; devant = [j for j in ordre if PLACES[j][1] >= 900]
    def pose(js):
        for j in js:
            n = amis[j]; cx, by, hg = PLACES[j]; i = (lt + 0.37 * j) * 16      # chacun sa danse, un peu décalée
            f, a = danse_rgba(n, i, hg)
            poser(img, f, a, cx, by - 14 * rebond(t, 0.2 * (j % 2)))       # rebondit sur le temps
    pose(fond)
    if louloup:
        img = lou_hd(clip, st + lt * 24, base=img).astype(np.float32)
    pose(devant)
    return img.astype(np.uint8)
def fete_plan(t, a, b, clip, st):
    lt = t - a; img = fete_img(t, lt, clip, st)
    z = 1.07 - 0.07 * smooth(lt / (b - a))                          # lent zoom arrière : on découvre la fête
    w, h = int(W / z), int(H / z); x, y = (W - w) // 2, H - h         # ancré en bas : les pieds ne sont jamais coupés
    return cv2.resize(img[y:y + h, x:x + w], (W, H), interpolation=cv2.INTER_LINEAR)

def render(t):
    e = next((x for x in T if x[0] <= t < x[1]), T[-1]); a, b, k = e; lt = t - a
    if k == 'titre':
        img = title_frame(lt)
        if b - t < 0.3:   # fondu enchaîné ≈ 0,3 s vers le 1er plan
            nx = T[1]; img2 = render_plan(nx, nx[0]); w = (0.3 - (b - t)) / 0.3; img = cv2.addWeighted(img, 1 - w, img2, w, 0)
        return img
    return render_plan(e, t)
def render_plan(e, t):
    a, b, k = e; lt = t - a
    if k == SY:
        s = SEQS[a][0]; return R.cam(lou_hd('5_chante', s[min(int(round(lt * 24)), len(s) - 1)]), e, lt)
    if k[0] in ('C', 'CC'): return char_plan(k, a, b, t)
    if k[0] == 'FETE': return fete_plan(t, a, b, k[1], k[2])
    if k[0] == 'G': return R.cam(lou_hd(k[1], min(118, k[2] + lt * 24)), e, lt)
    if k[0] == 'BRAVO':   # Louloup applaudit (clip entier, vitesse ≈ 0,75), ses amis dansent autour, fondu au noir
        p = 2 + 116 * min(1, lt / (b - a)); img = _bravo(t, lt, p)
        fo = b - t
        if fo < 1.0: img = (img * fo).astype(np.uint8)
        return img
    raise ValueError(k)
def _bravo(t, lt, p):
    img = R.bg.astype(np.float32).copy(); amis = ORDRE_FETE
    ordre = sorted(range(len(amis)), key=lambda j: PLACES[j][1])
    for grp in ([j for j in ordre if PLACES[j][1] < 900], None, [j for j in ordre if PLACES[j][1] >= 900]):
        if grp is None: img = lou_hd('4_applaudit_saute', p, base=img).astype(np.float32); continue
        for j in grp:
            n = amis[j]; cx, by, hg = PLACES[j]; f, a = danse_rgba(n, (lt + 0.37 * j) * 16, hg)
            poser(img, f, a, cx, by - 14 * rebond(t, 0.2 * (j % 2)))
    return img.astype(np.uint8)

if __name__ == '__main__':
    if APERCU:
        dst = os.environ['LOULOUP_WORK'] + f'/apercu_chanson_{MODE}'; os.makedirs(dst, exist_ok=True)
        for e in T:
            for f in (0.15, 0.5, 0.9):
                tt = e[0] + (e[1] - e[0]) * f; cv2.imwrite(f'{dst}/{tt:07.2f}.jpg', cv2.resize(render(tt), (640, 360)))
        for e in P:
            if e[2] == SY: print(f'synchro {e[0]:.2f}-{e[1]:.2f} corr {SEQS[e[0]][1]:.2f} vit {SEQS[e[0]][2]:.2f}')
        sys.exit()
    out = sys.argv[2]
    i0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    i1 = int(sys.argv[4]) if len(sys.argv) > 4 else int(round(DUR * FPS))
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        ff.stdin.write(render(i / FPS).tobytes())
        if i % 480 == 0: print(i, flush=True)
    ff.stdin.close(); ff.wait(); print('fini', out)
