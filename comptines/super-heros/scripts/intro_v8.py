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
  (13.56, 14.49, 'C:4_aigle', None), (14.49, 15.39, 'C:7_chien', None),
  (15.39, 16.32, 'C:5_kangourou', None), (16.32, 17.23, 'C:1_guepard', None),   # « 3, 2, 1… »
  (17.23, 19.99, F('4_applaudit_saute', 52), 'L'),   # « … on s'envole ! » : il tape des mains puis saute
  (19.99, 23.64, 'FONCE', 'M'),        # « Fonce, fonce avec Loulou » : seul plan chanté (bouche 14->89 = voix 20,24->23,5)
  (23.64, 27.72, F('6_danse_marche', 20), 'L'),      # « Le super-héros gentil et tout doux »
  (27.72, 30.91, F('3_reflechit_pouce', 30), 'G'),   # « Rouge et or, deux L sur le cœur » : pouce levé
  (30.91, 32.28, 'C:2_lion', None), (32.28, 33.65, 'C:3_elephant', None),
  (33.65, 34.55, 'C:6_chat', None), (34.55, 35.46, 'C:8_souris', None),        # « Avec ses amis… »
  (35.46, 38.27, F('4_applaudit_saute', 4), 'M')]     # musique : il tape des mains en rythme
END = 40.27
R.T = [e[:3] for e in INTRO] + [e for e in R.T if e[0] >= 38.27]
R.FRAMING = {e[:3]: e[3] for e in INTRO if e[3]}
R.FRAMING[(19.99, 23.64, 'FONCE')] = 'M'
out = sys.argv[1]
ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '24', '-i', '-',
     '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
for i in range(int(END * 24)): ff.stdin.write(render(i / 24).tobytes())
ff.stdin.close(); ff.wait()
