# Nouvelle intro (11 déc.) : moins de plans où Louloup chante, ses 7 clips variés, coupes sur les temps (129 bpm)
import sys; sys.path.insert(0, sys.argv[2])
import render_chanson as R, numpy as np, subprocess
# Louloup net : clips agrandis x4 (Real-ESRGAN anime) et détourés en grand, déjà à la taille d'affichage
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
SEQ_FONCE = [int(x) for x in np.load('seq_fonce.npy')]   # bouche calée syllabe par syllabe sur la voix isolée, toujours vers l'avant
_render = R.render
def render(t):
    for e in R.T:
        if e[0] <= t < e[1]: break
    if e[2] == 'FONCE':
        lt = t - e[0]; return R.cam(lou_hd('5_chante', SEQ_FONCE[min(int(round(lt * 24)), len(SEQ_FONCE) - 1)]), e, lt)
    return _render(t)
F = lambda clip, st, sp=1.0: ('S', clip, st, None, sp)   # clip joué vers l'avant depuis l'image st
INTRO = [(0, 4.18, 'titre', None),
  (4.18, 8.50, F('1_attente_coucou', 10), 'L'),      # « Allô, allô, ici Loulou ! » : il fait coucou
  (8.50, 11.26, F('6_danse_marche', 2), 'M'),        # musique : il danse
  (11.26, 13.56, F('2_montre', 25), 'L'),            # « Armure rouge et or… » : il montre
  (13.56, 15.39, 'C:4_aigle', None), (15.39, 17.23, 'C:1_guepard', None),      # « 3, 2, 1… » : 2 animaux, une mesure chacun
  (17.23, 19.99, F('4_applaudit_saute', 52), 'L'),   # « … on s'envole ! » : il tape des mains puis saute
  (19.99, 23.64, 'FONCE', 'M'),        # « Fonce, fonce avec Loulou » : seul plan chanté (bouche 14->89 = voix 20,24->23,5)
  (23.64, 27.72, F('6_danse_marche', 20), 'L'),      # « Le super-héros gentil et tout doux »
  (27.72, 30.91, F('3_reflechit_pouce', 30), 'G'),   # « Rouge et or, deux L sur le cœur » : pouce levé
  (30.91, 33.20, 'C:2_lion', None), (33.20, 35.46, 'C:3_elephant', None),     # « Avec ses amis… » : 2 animaux
  (35.46, 38.27, F('4_applaudit_saute', 4), 'M')]     # musique : il tape des mains en rythme
END = 40.27
# Titre : centré, arrive avec un petit rebond (0,45 s) puis reste immobile (plus de glissement ni de gonflement)
from PIL import Image, ImageDraw
def title_img(scale, y_off=0, base=None):
    im = R.blur.copy().convert('RGBA')
    layer = Image.new('RGBA', (R.W, R.H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    lines = ["Les super-héros", "avec Louloup"]; gap = 170
    y = (R.H - gap - 130) // 2
    for ln in lines:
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
R.T = [e[:3] for e in INTRO] + [e for e in R.T if e[0] >= 38.27]
R.FRAMING = {e[:3]: e[3] for e in INTRO if e[3]}
R.FRAMING[(19.99, 23.64, 'FONCE')] = 'M'
out = sys.argv[1]
ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '24', '-i', '-',
     '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
for i in range(int(END * 24)): ff.stdin.write(render(i / 24).tobytes())
ff.stdin.close(); ff.wait()
