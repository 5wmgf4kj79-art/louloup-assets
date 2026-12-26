"""LA MONTAGNE — Chanson seule (J1) et partie chanson de la Chanson + quiz (J4). 26 déc. 2026.
Règles 40-42 : seul Louloup chante (amis bouche fermée) ; démarrage direct = début musical coupé (HEAD), titre par-dessus
Louloup et ses amis qui dansent ; Louloup ne danse que sans voix ; pendant la voix, « tout le monde » = les 8 amis sans lui.
Tous les temps sont ceux de chanson.mp3 ; la vidéo commence à HEAD.
Usage : python3 chanson_mt.py j1|j4 sortie.mp4 [i0 i1]   |   python3 chanson_mt.py apercu [j1|j4]"""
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
HEAD = 2.55                          # début musical coupé (voix à 1,7 s) ; calé sur un temps
CUT0, CUT1 = 138.05, 146.13          # phrase du quiz retirée (16 temps = 4 mesures, 117,5 bpm)
SONG_END, XF = 146.15, 0.6           # J4 : temps après « … à la fin ! », fondu vers le quiz
DUR = CUT0 + 13.2 if MODE != 'j4' else SONG_END + XF + 0.3
R.CUT0 = CUT0; R.DUR = DUR
R.CAD['M'] = (1.25, 960, 430)   # plan moyen : le pompon du bonnet de Louloup reste dans l'image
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

# ---------------- titre : par-dessus l'image qui bouge (règles 30 et 42), fondu doux, jamais de rebond
def title_layer():
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer); ln = "La montagne avec Louloup"
    f = R.ImageFont.truetype(R.FONT, 132)
    bb = d.textbbox((0, 0), ln, font=f, stroke_width=12)
    d.text(((W - (bb[2] - bb[0])) // 2 - bb[0], 40), ln, font=f, fill='#FFD23F', stroke_width=12, stroke_fill='#1B3A6B')
    a = np.asarray(layer).astype(np.float32); return a[..., 2::-1], a[..., 3:] / 255
TL = title_layer(); T_FIN = 6.55
def smooth(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def titre(img, t):
    al = smooth((t - HEAD) / 0.35 + 0.35) * smooth((T_FIN - 0.05 - t) / 0.4)
    if al <= 0: return img
    a = TL[1][:260] * al; img = img.copy(); img[:260] = (img[:260] * (1 - a) + TL[0][:260] * a).astype(np.uint8); return img

# ---------------- plans
SY = ('SYNC',)                                       # Louloup chante : bouche calée sur la voix isolée
G = lambda clip, st=2: ('G', clip, st)               # geste / danse seul : clip joué vers l'avant, vitesse 1, images entières
FETE = lambda clip='6_danse_marche', st=2, v=0: ('FETE', clip, st, v)   # tout le monde danse (sans voix seulement)
AMIS = lambda v=0: ('AMIS', v)                        # les 8 amis dansent sans Louloup (pendant la voix)
P = [(HEAD, 4.25, FETE(), None),                                    # titre par-dessus
  (4.25, 6.55, AMIS(), None),                                       # « Tout là-haut, sur le sommet, »
  (6.55, 8.60, SY, 'L'),                                            # « une fête nous attend ! »
  (8.60, 10.45, SY, 'M'),                                           # « Qui grimpe avec Loulou ? »
  (10.45, 12.62, ('C', '3_renard', 'danse'), None),                 # « On y va en dansant ! »
  (12.62, 15.95, SY, 'L'),                                          # « Grimpe, grimpe avec Loulou, »
  (15.95, 17.95, ('C', '2_bouquetin', 'a'), None),                  # « Plus haut que les arbres, »
  (17.95, 20.40, ('C', '8_montagne', 'danse'), None),               # « plus haut que les hiboux ! »
  (20.40, 24.00, SY, 'M'),                                          # « Si tu glisses, c'est pas grave, on rigole, »
  (24.00, 26.15, ('C', '4_luge', 'b'), None),                       # « La neige est un coussin, »
  (26.15, 28.15, SY, 'L'),                                          # « et puis on redécolle ! »
  (28.15, 30.75, FETE(), None),                                     # musique seule
  (30.75, 39.20, ('CC', '1_marmotte', 35.45), None),
  (39.20, 47.50, ('CC', '2_bouquetin', 43.52), None),
  (47.50, 55.70, ('CC', '3_renard', 51.65), None),
  (55.70, 64.10, ('CC', '4_luge', 59.48), None),
  (64.10, 67.35, SY, 'M'),                                          # refrain 2
  (67.35, 69.15, ('C', '5_telecabine', 'danse'), None),
  (69.15, 71.62, ('C', '7_chalet', 'danse'), None),
  (71.62, 75.20, SY, 'L'),
  (75.20, 77.20, ('C', '1_marmotte', 'b'), None),            
  (77.20, 79.25, SY, 'M'),
  (79.25, 81.72, FETE(v=1), None),                                  # musique seule
  (81.72, 90.15, ('CC', '5_telecabine', 86.38), None),
  (90.15, 98.50, ('CC', '6_chocolat_chaud', 94.55), None),
  (98.50, 106.65, ('CC', '7_chalet', 102.52), None),
  (106.65, 115.05, ('CC', '8_montagne', 110.60), None),
  (115.05, 119.10, AMIS(1), None),                                  # « Tout le monde tape dans ses mains ! »
  (119.10, 121.15, ('C', '7_chalet', 'b'), None),                   # « … fait un câlin » : le chalet se serre dans ses bras
  (121.15, 123.20, ('C', '6_chocolat_chaud', 'danse'), None),
  (123.20, 126.95, AMIS(), None),                                   # « Tout le monde danse sur le sommet ! »
  (126.95, 130.95, SY, 'L'),                                        # « Et maintenant… on chante ! »
  (130.95, 134.25, SY, 'M'),                                        # refrain final
  (134.25, CUT0, SY, 'L')]
if MODE == 'j4':
    P += [(CUT0, 142.32, SY, 'M'), (142.32, DUR, SY, 'L')]
else:
    P += [(CUT0, CUT0 + 4.09, FETE(), None), (CUT0 + 4.09, CUT0 + 8.18, FETE(v=1), None), (CUT0 + 8.18, DUR, ('BRAVO',), None)]
T = [e[:3] for e in P]; R.T = T; R.FRAMING = {e[:3]: e[3] for e in P if e[3]}
SEQS = {}
RONDS = [(9.80, 10.30), (14.95, 15.50), (66.30, 66.75), (133.30, 133.98), (144.45, 145.02)]   # « Loulou » : bouche ronde tenue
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
# places des danseurs autour de Louloup : (x centre, bas, hauteur) — rang du fond d'abord ; tous sur la neige
PLACES = [(440, 792, 245), (1480, 792, 245), (180, 800, 235), (1740, 800, 235),      # rangs séparés : aucun visage caché
          (590, 1040, 270), (1330, 1040, 270), (250, 1050, 270), (1670, 1050, 270)]
PLACES_AMIS = [(290, 742, 300), (735, 735, 300), (1185, 735, 300), (1630, 742, 300),
               (290, 1052, 325), (735, 1055, 325), (1185, 1055, 325), (1630, 1052, 325)]
ORDRES = [['8_montagne', '7_chalet', '5_telecabine', '2_bouquetin', '1_marmotte', '3_renard', '6_chocolat_chaud', '4_luge'],
          ['3_renard', '6_chocolat_chaud', '1_marmotte', '4_luge', '8_montagne', '5_telecabine', '2_bouquetin', '7_chalet']]
VOIX = {'1_marmotte': '1_marmotte_b'}     # pendant la voix : la marmotte rit dans sa danse -> on prend son action 2, bouche fermée (règle 40)
def groupe(t, lt, places, amis, milieu=None):
    img = R.bg.astype(np.float32).copy(); o = sorted(range(8), key=lambda j: places[j][1])
    for g in (o[:4], None, o[4:]):
        if g is None:
            if milieu is not None: img = milieu(img).astype(np.float32)
            continue
        for j in g:
            cx, by, hg = places[j]; f, a = danse_rgba(amis[j], (lt + 0.37 * j) * 16, hg)   # chacun sa danse, un peu décalée
            poser(img, f, a, cx, by - 14 * rebond(t, 0.2 * (j % 2)))                         # rebondit sur le temps
    return img.astype(np.uint8)
def zoom_bas(img, z):
    w, h = int(W / z), int(H / z); x, y = (W - w) // 2, H - h        # ancré en bas : les pieds ne sont jamais coupés
    return cv2.resize(img[y:y + h, x:x + w], (W, H), interpolation=cv2.INTER_LINEAR)
def fete_plan(t, a, b, clip, st, v):
    lt = t - a; img = groupe(t, lt, PLACES, ORDRES[v], lambda im: lou_hd(clip, st + lt * 24, base=im))
    u = smooth(lt / (b - a)); return img if a == HEAD else zoom_bas(img, 1.05 - 0.05 * u if not v else 1.0 + 0.05 * u)   # 1er plan sans zoom : la tête ne passe pas sous le titre
def amis_plan(t, a, b, v):
    lt = t - a; u = smooth(lt / (b - a)); return zoom_bas(groupe(t, lt, PLACES_AMIS, [VOIX.get(n, n) for n in ORDRES[v]]), 1.0 + 0.04 * u)
def bravo(t, a, b):   # Louloup applaudit (clip entier), ses amis dansent autour, fondu au noir
    lt = t - a; p = 2 + 116 * min(1, lt / (b - a))
    img = groupe(t, lt, PLACES, ORDRES[0], lambda im: lou_hd('4_applaudit_saute', p, base=im))
    fo = b - t; return (img * max(0, fo)).astype(np.uint8) if fo < 1.0 else img

def render(t):
    e = next((x for x in T if x[0] <= t < x[1]), T[-1] if t > 5 else T[0]); return titre(render_plan(e, t), t)
def render_plan(e, t):
    a, b, k = e; lt = max(0, t - a)
    if k == SY:
        s = SEQS[a][0]; return R.cam(lou_hd('5_chante', s[min(int(round(lt * 24)), len(s) - 1)]), e, lt)
    if k[0] in ('C', 'CC'): return char_plan(k, a, b, t)
    if k[0] == 'FETE': return fete_plan(t, a, b, *k[1:])
    if k[0] == 'AMIS': return amis_plan(t, a, b, k[1])
    if k[0] == 'BRAVO': return bravo(t, a, b)
    raise ValueError(k)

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
    i0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0      # images de la VIDÉO (0 = HEAD)
    i1 = int(sys.argv[4]) if len(sys.argv) > 4 else int(round((DUR - HEAD) * FPS))
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        ff.stdin.write(render(HEAD + i / FPS + 1e-6).tobytes())
        if i % 480 == 0: print(i, flush=True)
    ff.stdin.close(); ff.wait(); print('fini', out)
