# Chanson seule, nouveau style validé le 11 déc. : Louloup net (x4), gestes variés, peu de chant, synchro calée sur la voix
import sys; sys.path.insert(0, sys.argv[2]); sys.path.insert(0, sys.argv[4])
import render_chanson as R, numpy as np, subprocess, sync
from PIL import Image, ImageDraw
HD = sys.argv[3]
for c in ['1_attente_coucou', '2_montre', '3_reflechit_pouce', '4_applaudit_saute', '5_chante', '6_danse_marche', '7_parle_ecoute']:
    R.lou_src[c] = (R.load(f'{HD}/{c}.mp4'), [x[:, :, 0] for x in R.load(f'{HD}/{c}_alpha.mp4')])
def lou_hd(clip, i, mir=False):
    col, al = R.lou_src[clip]; i = min(i, len(col) - 1)
    out = R.bg.copy(); y0, y1 = max(R.LY, 0), min(R.LY + R.LH, R.H)
    f = col[i][y0 - R.LY:y1 - R.LY].astype(np.float32); a = (al[i][y0 - R.LY:y1 - R.LY].astype(np.float32) / 255)[..., None]
    out[y0:y1, R.LX:R.LX + R.LW] = out[y0:y1, R.LX:R.LX + R.LW] * (1 - a) + f * a
    return out.astype(np.uint8)
R.lou_frame_idx = lou_hd
def title_img(scale, y_off=0, base=None):
    im = R.blur.copy().convert('RGBA')
    layer = Image.new('RGBA', (R.W, R.H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    gap = 170; y = (R.H - gap - 130) // 2
    for ln in ["Les super-héros", "avec Louloup"]:
        bb = d.textbbox((0, 0), ln, font=R.font_big, stroke_width=10)
        d.text(((R.W - (bb[2] - bb[0])) // 2, y), ln, font=R.font_big, fill='#FFD23F', stroke_width=10, stroke_fill='#1B3A6B'); y += gap
    if scale != 1.0:
        lw, lh = int(R.W * scale), int(R.H * scale); layer = layer.resize((lw, lh), Image.LANCZOS)
        im.alpha_composite(layer, ((R.W - lw) // 2, (R.H - lh) // 2))
    else: im.alpha_composite(layer)
    return R.cv2.cvtColor(np.array(im.convert('RGB')), R.cv2.COLOR_RGB2BGR)
def bounce(t):
    if t >= 0.45: return 1.0, 0
    x = t / 0.45; c = 1.70158
    return 0.6 + 0.4 * (1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2), 0
R.title_img = title_img; R.bounce = bounce

F = lambda clip, st: ('S', clip, st, None, 1.0)   # clip joué vers l'avant depuis l'image st, vitesse 1
SY = lambda: ('SYNC',)                           # phrase chantée : bouche calée sur la voix
CUT0 = R.CUT0
P = [(0, 4.18, 'titre', None),
  (4.18, 8.50, F('1_attente_coucou', 10), 'L'),      # « Allô, allô, ici Loulou ! » : coucou
  (8.50, 11.26, F('6_danse_marche', 2), 'M'),        # musique : danse
  (11.26, 13.56, F('2_montre', 25), 'L'),            # « Armure rouge et or… » : il montre
  (13.56, 15.39, 'C:4_aigle', None), (15.39, 17.23, 'C:1_guepard', None),      # « 3, 2, 1… »
  (17.23, 19.99, F('4_applaudit_saute', 52), 'L'),   # « … on s'envole ! » : applaudit puis saute
  (19.99, 23.64, SY(), 'M'),                         # « Fonce, fonce avec Loulou » (chanté)
  (23.64, 27.72, F('6_danse_marche', 20), 'L'),      # « gentil et tout doux » : danse
  (27.72, 30.91, F('3_reflechit_pouce', 30), 'G'),   # « deux L sur le cœur » : pouce levé
  (30.91, 33.20, 'C:2_lion', None), (33.20, 35.46, 'C:3_elephant', None),     # « Avec ses amis… »
  (35.46, 38.27, F('4_applaudit_saute', 4), 'M'),    # musique : applaudit en rythme
  (38.27, 52.73, 'C:1_guepard', None), (52.73, 66.58, 'C:2_lion', None),       # couplets 1-2 (inchangés)
  (66.58, 80.97, 'C:3_elephant', None), (80.97, 96.30, 'C:4_aigle', None),
  (96.30, 99.46, SY(), 'M'),                         # refrain 2 : « Fonce, fonce » (chanté)
  (99.46, 103.47, F('1_attente_coucou', 10), 'L'),   # « gentil et tout doux » : coucou
  (103.47, 106.73, F('3_reflechit_pouce', 30), 'G'), # « deux L sur le cœur » : pouce levé
  (106.73, 109.06, 'C:7_chien', None), (109.06, 111.40, 'C:8_souris', None),  # « Avec ses amis… »
  (111.40, 113.56, F('6_danse_marche', 20), 'M'),    # musique : danse
  (113.56, 127.78, 'C:5_kangourou', None), (127.78, 141.58, 'C:6_chat', None),  # couplets 3-4 (inchangés)
  (141.58, 155.72, 'C:7_chien', None), (155.72, 170.10, 'C:8_souris', None),
  (170.10, 173.86, F('2_montre', 25), 'L'),          # « Tout le monde compte : 5, 4, 3, 2, 1 »
  (173.86, 177.41, 'C:4_aigle', None),               # « Tout le monde vole »
  (177.41, 180.72, SY(), 'M'),                       # « Tout le monde crie : super Loulou ! » (chanté)
  (180.72, 185.01, F('4_applaudit_saute', 14), 'L'), # « Et maintenant… on chante ! » : applaudit puis saute
  (185.01, 188.09, SY(), 'M'),                       # refrain final : « Fonce, fonce » (chanté)
  (188.09, CUT0, F('6_danse_marche', 25), 'L')]      # « gentil et tout doux » : danse
o = CUT0
for n in ['1_guepard', '5_kangourou', '6_chat', '2_lion']:   # fin : 4 personnages, 2,4 s chacun (au lieu de 8 x 1,2 s)
    P.append((o, o + 2.4, 'C:' + n, None)); o += 2.4
P.append((o, R.DUR, 'B:bravo', None))
R.T = [e[:3] for e in P]; R.FRAMING = {e[:3]: e[3] for e in P if e[3]}
SEQS = {}
for e in P:
    if e[2] == ('SYNC',):
        s, c = sync.seq(e[0], e[1]); SEQS[e[0]] = s
        if e[0] == 19.99: SEQS[e[0]] = [int(x) for x in np.load(sys.argv[4] + '/seq_fonce.npy')]   # plan de l'intro validé (v9); print(f'synchro {e[0]:.2f} corr {c:.2f}', flush=True)
_render = R.render
def render(t):
    for e in R.T:
        if e[0] <= t < e[1]: break
    if e[2] == ('SYNC',):
        lt = t - e[0]; s = SEQS[e[0]]
        return R.cam(lou_hd('5_chante', s[min(int(round(lt * 24)), len(s) - 1)]), e, lt)
    return _render(t)
if __name__ == '__main__':
    out = sys.argv[1]; i0, i1 = int(sys.argv[5]), int(sys.argv[6])
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '24', '-i', '-',
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(i0, i1): ff.stdin.write(render(i / 24).tobytes())
    ff.stdin.close(); ff.wait(); print('fini', out)
