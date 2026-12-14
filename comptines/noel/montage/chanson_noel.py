"""NOËL — Chanson seule (J1) et partie chanson de la Chanson + quiz (J4). 12 déc. 2026.
Inspiré de super-héros v6 / nouveau style (11 déc.) et de Sous la mer V10, construit sur la chanson de Noël :
- titre en fondu doux (fondu + petit zoom lissé, puis fondu enchaîné vers Louloup ; jamais de rebond) ;
- Louloup à l'écran pendant la voix = il CHANTE (5_chante calé sur la voix isolée demucs, sync.seq) ; sans voix = gestes de ses clips ;
- couplets : chaque personnage, action 1 sur sa 1re ligne puis action 2 sur la 2e (boucles entières enchaînées, même cadrage) ;
- 2 personnages max par passage (≈ 1 mesure chacun) ; cadrages large / moyen seulement, en alternance ; Louloup net (clips x4).
Usage : python3 chanson_noel.py j1|j4 sortie.mp4 [i0 i1]   |   python3 chanson_noel.py apercu
"""
import sys, os, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_chanson as R, sync
import chars as CH
from PIL import Image, ImageDraw

MODE = sys.argv[1] if len(sys.argv) > 1 else 'j1'
W, H, FPS = 1920, 1080, 24
CUT0, CUT1 = 142.68, 151.97          # phrase du quiz retirée (20 temps = 5 mesures, 129 bpm)
SONG_END, XF = 151.97, 1.0           # J4 : fin de « … à la fin ! », fondu d'1 s vers le quiz
OUTRO = 16.0
DUR = CUT0 + OUTRO if MODE != 'j4' else SONG_END + XF + 0.5
R.CUT0 = CUT0; R.DUR = DUR
R.CAD['M'] = (1.25, 960, 430)   # plan moyen : le chapeau pointu de Louloup reste dans l'image

# ---------------- Louloup net (clips x4 détourés), chargés à la demande, 2 clips max en mémoire
HD = os.environ['LOULOUP_HD']; _hd = {}
def lou_hd(clip, i, mir=False):
    if clip not in _hd:
        if len(_hd) >= 2: _hd.pop(next(iter(_hd)))
        _hd[clip] = (R.load(f'{HD}/{clip}.mp4'), [x[:, :, 0] for x in R.load(f'{HD}/{clip}_alpha.mp4')])
    col, al = _hd[clip]; i = max(0, min(i, len(col) - 1))
    out = R.bg.copy(); y0, y1 = max(R.LY, 0), min(R.LY + R.LH, R.H)
    f = col[i][y0 - R.LY:y1 - R.LY].astype(np.float32); a = (al[i][y0 - R.LY:y1 - R.LY].astype(np.float32) / 255)[..., None]
    out[y0:y1, R.LX:R.LX + R.LW] = out[y0:y1, R.LX:R.LX + R.LW] * (1 - a) + f * a
    return out.astype(np.uint8)
R.lou_frame_idx = lou_hd

# ---------------- titre : fondu doux (Ivan, 12 déc. : « je veux pas un truc bizarre »)
font_big = R.ImageFont.truetype(R.FONT, 130)
def title_layer():
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer); gap = 175; y = (H - gap - 140) // 2
    for ln in ["Le Noël magique", "de Louloup"]:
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
F = lambda clip, st: ('S', clip, st, None, 1.0)     # geste : clip joué vers l'avant depuis l'image st, vitesse 1
SY = ('SYNC',)                                      # Louloup chante : bouche calée sur la voix isolée
P = [(0, 3.80, 'titre', None),
  (3.80, 6.20, SY, 'L'),                            # « Chut… la nuit de Noël commence, »
  (6.20, 8.45, SY, 'M'),                            # « c'est moi, Loulou ! »
  (8.45, 10.38, SY, 'L'),                           # « Écoute bien : ma magie »
  (10.38, 12.95, ('C', '8_baguette', 'b'), None),   # « va réveiller tout ! » : la baguette dessine une spirale d'étincelles
  (12.95, 15.55, F('1_attente_coucou', 10), 'M'),   # musique : coucou
  (15.55, 18.62, SY, 'L'),                          # « Tourne, tourne avec Loulou, »
  (18.62, 22.92, SY, 'M'),                          # « La magie de Noël est partout, partout ! »
  (22.92, 24.78, ('C', '2_hibou', 'a'), None),      # « La lune fait un clin d'œil, »
  (24.78, 26.64, ('C', '1_bonhomme_de_neige', 'a'), None),   # « les flocons font la fête, »
  (26.64, 30.35, SY, 'L'),                          # « Cette nuit, tout s'éveille, des pieds à la tête ! »
  (30.35, 38.00, ('CC', '1_bonhomme_de_neige', 34.30), None),  # tremble de froid / éternue
  (38.00, 45.54, ('CC', '2_hibou', 41.42), None),               # compte les étoiles / s'endort
  (45.54, 53.12, ('CC', '3_sapin', 49.31), None),               # s'illumine / clignote en dansant
  (53.12, 60.60, ('CC', '4_balai', 56.37), None),               # vole / fait la course
  (60.60, 63.95, SY, 'M'),                          # refrain 2
  (63.95, 68.12, SY, 'L'),
  (68.12, 69.98, ('C', '7_livre', 'a'), None),      # « La lune fait un clin d'œil, »
  (69.98, 71.83, ('C', '5_cadeau', 'a'), None),     # « les flocons font la fête, »
  (71.83, 75.70, SY, 'M'),                          # « Cette nuit, tout s'éveille… »
  (75.70, 80.70, F('6_danse_marche', 2), 'L'),      # instrumental : il danse
  (80.70, 82.56, ('C', '4_balai', 'b'), None),      # le balai fait la course (1 mesure)
  (82.56, 84.42, ('C', '6_chaudron', 'b'), None),   # le chaudron lance des bonbons (1 mesure)
  (84.42, 86.80, F('2_montre', 25), 'M'),           # il montre (la suite arrive)
  (86.80, 90.55, F('4_applaudit_saute', 4), 'L'),   # il tape des mains en rythme
  (90.55, 97.84, ('CC', '5_cadeau', 93.60), None),  # se secoue / le couvercle se soulève
  (97.84, 105.77, ('CC', '6_chaudron', 101.74), None),   # potions / bonbons
  (105.77, 112.82, ('CC', '7_livre', 108.86), None),     # tourne ses pages / éclate de rire
  (112.82, 120.70, ('CC', '8_baguette', 116.32), None),  # étincelles / spirale
  (120.70, 124.48, SY, 'L'),                        # « Tout le monde ferme les yeux et fait un vœu ! »
  (124.48, 128.18, SY, 'M'),                        # « Tout le monde tourne, tourne, comme un flocon ! »
  (128.18, 130.00, ('C', '3_sapin', 'b'), None),    # « Tout le monde danse… » : le sapin danse
  (130.00, 131.65, ('C', '5_cadeau', 'b'), None),   # « … avec ses amis ! » : le cadeau saute
  (131.65, 135.55, SY, 'L'),                        # « Et maintenant… on chante ! »
  (135.55, 138.55, SY, 'M'),                        # refrain final « Tourne, tourne avec Loulou, »
  (138.55, CUT0, SY, 'L')]                          # « La magie de Noël est partout, partout ! »
if MODE == 'j4':   # phrase du quiz gardée : Louloup la chante, puis il danse jusqu'au fondu vers le quiz
    P += [(CUT0, 144.20, SY, 'M'), (144.20, 147.40, SY, 'L'), (147.40, 151.20, SY, 'M'),
          (151.20, DUR, F('6_danse_marche', 2), 'L')]
else:              # fin instrumentale : 4 amis (2,4 s chacun, 1re action) puis Louloup applaudit
    o = CUT0
    for n in ['7_livre', '6_chaudron', '2_hibou', '3_sapin']:
        P.append((o, o + 2.4, ('C', n, 'a'), None)); o += 2.4
    P.append((o, DUR, 'B:bravo', None))
T = [e[:3] for e in P]; R.T = T; R.FRAMING = {e[:3]: e[3] for e in P if e[3]}
SEQS = {}
INTRO = (3.80, 6.20, 8.45)   # 14 déc. (Ivan : « retravaille la synchro labiale du tout début ») : méthode V10,
for e in P:                  # vitesse douce 0,75×-1,5×, bouche fermée dans les pauses, bouche ronde tenue sur « Loulou »
    if e[2] == SY:
        SEQS[e[0]] = sync.seq3(e[0], e[1], ronds=[(7.30, 7.86)]) if e[0] in INTRO else sync.seq2(e[0], e[1])

# ---------------- personnages : action 1 puis action 2 (boucles entières de 80 images à 16 i/s)
def char_img(n, kind, idx):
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

def render(t):
    e = next((x for x in T if x[0] <= t < x[1]), T[-1]); a, b, k = e; lt = t - a
    if k == 'titre':
        img = title_frame(lt)
        if b - t < 0.3:   # fondu enchaîné ≈ 0,3 s vers le 1er plan de Louloup
            nx = T[1]; img2 = render_plan(nx, nx[0]); w = (0.3 - (b - t)) / 0.3; img = cv2.addWeighted(img, 1 - w, img2, w, 0)
        return img
    return render_plan(e, t)
def render_plan(e, t):
    a, b, k = e; lt = t - a
    if k == SY:
        s = SEQS[a][0]; return R.cam(lou_hd('5_chante', s[min(int(round(lt * 24)), len(s) - 1)]), e, lt)
    if isinstance(k, tuple) and k[0] in ('C', 'CC'): return char_plan(k, a, b, t)
    if k == 'B:bravo':
        img = lou_hd('4_applaudit_saute', int(2 + 116 * min(1, lt / (b - a))))   # 6,4 s : vitesse 0,75 (clip entier, jamais figé)
        fo = b - t
        if fo < 1.0: img = (img * fo).astype(np.uint8)    # fondu au noir final
        return img
    return R.render(t)   # gestes : vitesse 1, images entières

if __name__ == '__main__':
    if MODE == 'apercu':
        dst = os.environ['LOULOUP_WORK'] + '/apercu_chanson'; os.makedirs(dst, exist_ok=True)
        for e in T:
            for f in (0.15, 0.5, 0.9):
                tt = e[0] + (e[1] - e[0]) * f; cv2.imwrite(f'{dst}/{tt:07.2f}.jpg', cv2.resize(render(tt), (640, 360)))
        for e in P:
            if e[2] == SY: print(f'synchro {e[0]:.2f}-{e[1]:.2f} corr {SEQS[e[0]][1]:.2f}')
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
