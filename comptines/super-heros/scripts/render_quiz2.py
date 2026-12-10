import sys, numpy as np, cv2
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import config as CFG
from PIL import Image
import render_quiz as Q
import quiz_gfx as G

F0, F1 = 2, 118                  # on évite l'image 0 (plus claire)
TALK = {'5_chante': (14, 90), '7_parle_ecoute': (33, 90)}
plan = []    # (t0, t1, clip, [(t, frame), ...])
voice = []   # (t sortie, vo début, vo fin)
t = Q.XF

def talk(clip, a, b, smin=0.75, smax=1.6):
    """Clip complet de F0 à F1 ; la partie où la bouche bouge couvre la phrase."""
    global t
    L, E = TALK[clip]; d = b - a
    s = min(smax, max(smin, (E - L) / (24 * d)))
    so = max(s, 1.3)                       # entrée / sortie un peu plus rapides (bouche fermée)
    t_in = (L - F0) / (24 * so)
    t_talk = (E - L) / (24 * s)
    t_out = (F1 - E) / (24 * so)
    k = [(t, F0), (t + t_in, L), (t + t_in + t_talk, E), (t + t_in + t_talk + t_out, F1)]
    vo_start = t + t_in
    voice.append((vo_start, a, b))
    plan.append((t, k[-1][0], clip, k))
    t = k[-1][0]
    return vo_start, vo_start + d

def idle(clip, dur, f_from=F0, f_to=F1):
    global t
    plan.append((t, t + dur, clip, [(t, f_from), (t + dur, f_to)])); t += dur

ev = []; ticks = []; dings = []
# intro
talk('5_chante', 0.0, 3.85)                     # Coucou les amis ! C'est moi Loulou, le super-héros rouge et or !
talk('5_chante', 3.95, 6.35)                    # Tu as bien chanté avec moi et mes amis super-héros ?
s2, e2 = talk('7_parle_ecoute', 6.55, 8.88)     # Alors maintenant, c'est l'heure du quiz !
QUIZTXT = s2 + (7.66 - 6.55)
talk('5_chante', 9.00, 10.50)                   # Ouvre grand tes oreilles !
ev.append((0, t, 'intro', None))
for i, (q, ch, mode, cen, good, qv, av) in enumerate(Q.QS):
    q0 = t
    vs, ve = talk('7_parle_ecoute', *qv, smax=1.7)
    c0 = ve + 0.2                           # le compte à rebours démarre après la question
    reveal = c0 + Q.CD
    avail = reveal - t                      # temps entre la fin du clip question et le « ding »
    lead = 70 / 24                          # réfléchit : images 2→70 (le pouce se lève au ding)
    if avail - lead >= 120 / (24 * 1.6):
        idle('1_attente_coucou', avail - lead)   # (2_montre non miroir montrerait le bord de l'écran)
        idle('3_reflechit_pouce', lead, F0, 70)
    else:
        idle('3_reflechit_pouce', avail, F0, 70)
    idle('3_reflechit_pouce', (F1 - 70) / 24, 70, F1)   # pouce levé après le ding
    for s in range(Q.CD): ticks.append(c0 + s)
    dings.append(reveal)
    talk('5_chante', *av)
    ev += [(q0, c0, 'q', i), (c0, reveal, 'cd', i), (reveal, t, 'rep', i)]
o0 = t
talk('7_parle_ecoute', 47.30, 49.80)            # Bravo ! Tu as répondu à toutes les questions !
talk('5_chante', 50.03, 53.80)                  # La semaine prochaine, on prépare Noël avec Loulou ! À très bientôt !
ev.append((o0, t, 'outro', None))
b0 = t
idle('4_applaudit_saute', 120 / 24)
ev.append((b0, t, 'bravo', None))
QEND = t

def lou_at(tt):
    k = next((n for n, p in enumerate(plan) if p[0] <= tt < p[1]), len(plan) - 1 if tt >= plan[-1][0] else 0)
    t0, t1, clip, kp = plan[k]
    ts = [x[0] for x in kp]; fs = [x[1] for x in kp]
    f = float(np.interp(tt, ts, fs))
    a, w = int(f), f - int(f)
    fr = G.lou_frames(clip)
    img = fr[a] if w < 0.05 or a >= 120 else cv2.addWeighted(fr[a], 1 - w, fr[a + 1], w, 0)
    # petite transition de 3 images entre deux clips
    if k > 0 and tt - t0 < 3 / 24:
        pclip = plan[k - 1][2]; pf = plan[k - 1][3][-1][1]
        al = (tt - t0) / (3 / 24)
        img = cv2.addWeighted(G.lou_frames(pclip)[int(pf)], 1 - al, img, al, 0)
    return img

_orig = G.lou_frames
def lou_rgba_from(img):
    G._lc['__tmp'] = [img]
    return G.lou_rgba('__tmp', 0)

def quiz_frame(tt):
    e = next((x for x in ev if x[0] <= tt < x[1]), ev[0] if tt < ev[0][1] else ev[-1])
    kind, i = e[2], e[3]
    if kind == 'cd':
        n = Q.CD - int(tt - e[0]); im = Q.static_screen('cd', i, n).copy()
    else:
        im = Q.static_screen(kind, i).copy()
    im.alpha_composite(lou_rgba_from(lou_at(tt)), (G.LX, G.LY))
    if kind == 'intro' and tt >= QUIZTXT: Q.big_text(im, "C'est l'heure du quiz !", tt - QUIZTXT)
    if kind == 'bravo': Q.big_text(im, 'Bravo ! À bientôt !', tt - e[0], y=150)
    return cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR)

# on branche le nouveau plan dans le moteur existant
Q.quiz_frame = quiz_frame
Q.voice[:] = voice; Q.ticks[:] = ticks; Q.dings[:] = dings
Q.QEND = QEND; Q.TOTAL = Q.SONG_END + QEND

if __name__ == '__main__':
    if sys.argv[1] == 'audio': Q.build_audio(sys.argv[2]); sys.exit()
    if sys.argv[1] == 'plan':
        for p in plan: print(f'{p[0]:7.2f} {p[1]:7.2f} {p[2]}')
        for v in voice: print('VO', round(v[0], 2), v[1], v[2])
        print('QEND', QEND); sys.exit()
    import subprocess
    out = sys.argv[1]; start = float(sys.argv[2]); end = float(sys.argv[3]) if len(sys.argv) > 3 else Q.TOTAL
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '24', '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for k in range(int(round(start * 24)), int(round(end * 24))):
        ff.stdin.write(Q.frame(k / 24).tobytes())
    ff.stdin.close(); ff.wait()
