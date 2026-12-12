import sys, subprocess, numpy as np, cv2
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import config as CFG
from PIL import Image, ImageDraw
import quiz_gfx as G
import render_chanson as R
import hdlou; hdlou.install(R)

FPS = 24; W, H = 1920, 1080; SR = 48000
SONG_END = 200.50; XF = 1.0   # = CUT1 de render_chanson (début de la fin instrumentale)

# ---------------- chanson (avec la phrase du quiz)
# jusqu'à CUT0 : exactement la Chanson seule validée ; ensuite la phrase du quiz, bouche calée sur la voix isolée (voix 192,0 -> 200,1)
TQ = [(R.CUT0, 195.00, ('S', '5_chante', 9, None, 1.0)),     # « Maintenant, petit malin, »
      (195.00, 197.00, ('S', '5_chante', 14, None, 1.0)),    # « Réponds aux questions… »
      (197.00, SONG_END + XF + 0.1, ('S', '5_chante', 15, None, 1.0))]   # « … de Loulou, à la fin ! » : bouche fermée à 200,1
for e, f in zip(TQ, 'MGL'): R.FRAMING[e] = f
T2 = [e for e in R.T if e[0] < R.CUT0] + TQ
def song_frame(t):
    if t < R.CUT0: return hdlou.chanson_frame(int(round(t * 24)))
    for e in TQ:
        if e[0] <= t < e[1]: break
    a, b, k = e; lt = t - a
    return R.cam(R.lou_frame_idx(k[1], min(120, k[2] + int(lt * 24 * k[4])), False), e, lt)

# ---------------- quiz
QS = [  # question, choix, mode, centre, bonne (index), voix question, voix réponse  (la bonne réponse alterne gauche / droite)
 ('Comment est le guépard ?', ['rapide', 'minuscule'], 'mot', '1_guepard', 0, (10.80, 12.20), (12.40, 14.98)),
 ('Qui fait « Roaaar » ?', ['5_kangourou', '2_lion'], 'img', None, 1, (15.28, 17.00), (17.20, 19.48)),
 ("Que fait l'éléphant ?", ['il soulève un camion', 'il vole'], 'mot', '3_elephant', 0, (19.80, 20.85), (21.10, 24.08)),
 ('Qui fait « Kiii kiii » ?', ['7_chien', '4_aigle'], 'img', None, 1, (24.35, 26.08), (26.30, 28.38)),
 ('Comment est le chat ?', ['fidèle', 'agile'], 'mot', '6_chat', 1, (28.68, 29.60), (29.92, 32.38)),
 ('Que fait le kangourou ?', ['il saute', 'il nage'], 'mot', '5_kangourou', 0, (32.68, 33.82), (34.12, 36.95)),
 ('Comment est la souris ?', ['géante', 'minuscule'], 'mot', '8_souris', 1, (37.24, 38.24), (38.50, 41.38)),
 ('Qui fait « Ouaf ouaf » ?', ['7_chien', '6_chat'], 'img', None, 0, (41.62, 44.52), (44.80, 47.06)),
]
CD = 7
ev = []      # (début, fin, type, données)
voice = []   # (temps sortie, début vo, fin vo)
ticks, dings = [], []
t = XF
lou = []     # (début, fin, clip, image départ, vitesse)
def speak(t0, a, b):
    d = b - a; voice.append((t0, a, b))
    st = max(0, min(30, int(120 - d * 24)))
    lou.append((t0, t0 + d, '7_parle_ecoute', st, 1.0)); return t0 + d
# intro
t = speak(t, 0.0, 6.35); t = speak(t, 6.55, 10.50)
QUIZTXT = XF + 6.35 + (7.66 - 6.55)
ev.append((0, t + 0.5, 'intro', None))
for i, (q, ch, mode, cen, good, qv, av) in enumerate(QS):
    t += 0.5
    q0 = t; t = speak(t, *qv)
    c0 = t
    lou.append((t, t + CD, '3_reflechit_pouce', 0, 60 / (CD * 24)))
    for s in range(CD): ticks.append(c0 + s)
    t += CD; dings.append(t)
    r0 = t; t = speak(t + 0.3, *av)
    lou[-1] = (r0, t + 0.6, lou[-1][2], lou[-1][3], 1.0)
    ev.append((q0, c0, 'q', i)); ev.append((c0, r0, 'cd', i)); ev.append((r0, t + 0.6, 'rep', i))
    t += 0.6
o0 = t
t = speak(t, 47.30, 49.80); t = speak(t, 50.03, 53.80)
ev.append((o0, t, 'outro', None))
lou.append((t, t + 5.0, '4_applaudit_saute', 0, 1.0))
ev.append((t, t + 5.0, 'bravo', None))
QEND = t + 5.0
ev.sort()
ev = [(e[0], ev[k+1][0] if k+1 < len(ev) else e[1], e[2], e[3]) for k, e in enumerate(ev)]
# combler les trous de Louloup (pauses de 0,5 s) : on prolonge l'état précédent
lou.sort()
full = []
for k, s in enumerate(lou):
    nxt = lou[k + 1][0] if k + 1 < len(lou) else s[1]
    full.append((s[0], max(s[1], nxt), s[2], s[3], s[4]))
lou = full

def lou_idx(st, tt):
    t0, t1, clip, f0, sp = st
    return clip, min(120, int(f0 + (tt - t0) * 24 * sp))

cache = {}
def static_screen(kind, i, cnt=None):
    key = (kind, i, cnt)
    if key not in cache:
        if kind in ('intro', 'outro', 'bravo'):
            im = G.screen(None, [], 'img')
        else:
            q, ch, mode, cen, good, _, _ = QS[i]
            states = (None, None)
            if kind == 'rep': states = tuple('ok' if k == good else 'no' for k in range(2))
            im = G.screen(q, ch, mode, states=states, center=cen, count=cnt)
        cache[key] = im
    return cache[key]

def big_text(im, s, lt, y=930):
    d = ImageDraw.Draw(im)
    sc = 0.3 + 0.7 * min(1, lt / 0.35) + (0.08 * np.sin(min(lt, 0.6) / 0.6 * np.pi) if lt < 0.6 else 0)
    G.txt(d, (1150, y), s, int(110 * sc), sw=max(2, int(10 * sc)))

def quiz_frame(tt):
    e = next((x for x in ev if x[0] <= tt < x[1]), ev[0] if tt < ev[0][1] else ev[-1])
    kind, i = e[2], e[3]
    if kind == 'cd':
        n = CD - int(tt - e[0]); im = static_screen('cd', i, n).copy()
    else:
        im = static_screen(kind, i).copy()
    # Louloup (fondu de 0,2 s entre deux états)
    st = next((s for s in lou if s[0] <= tt < s[1]), lou[0] if tt < lou[0][0] else lou[-1])
    clip, fi = lou_idx(st, tt)
    L = G.lou_rgba(clip, fi)
    k = lou.index(st)
    if k > 0 and tt - st[0] < 0.2:
        pc, pf = lou_idx(lou[k - 1], st[0] - 1 / FPS)
        a = (tt - st[0]) / 0.2
        L = Image.blend(G.lou_rgba(pc, pf), L, a)
    im.alpha_composite(L, (G.LX, G.LY))
    if kind == 'intro' and tt >= QUIZTXT: big_text(im, "C'est l'heure du quiz !", tt - QUIZTXT)
    if kind == 'bravo': big_text(im, 'Bravo ! À bientôt !', tt - e[0], y=150)
    return cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR)

TOTAL = SONG_END + QEND
def frame(t):
    if t < SONG_END: return song_frame(t)
    qt = t - SONG_END
    if qt < XF:
        a = qt / XF
        return cv2.addWeighted(song_frame(t), 1 - a, quiz_frame(qt), a, 0)
    return quiz_frame(qt)

# ---------------- audio
def load(path, a=None, b=None):
    cmd = ['ffmpeg', '-v', 'error', '-nostdin']
    if a is not None: cmd += ['-ss', str(a), '-t', str(b - a)]
    cmd += ['-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
def build_audio(out):
    n = int(TOTAL * SR) + SR
    mix = np.zeros((n, 2), np.float32)
    song = load(CFG.CHANSON)
    s_end = int((SONG_END + XF) * SR)
    seg = song[:s_end].copy(); fl = int(XF * SR)
    seg[-fl:] *= np.linspace(1, 0, fl)[:, None]
    mix[:len(seg)] += seg
    bed = song[int(CFG.BED0 * SR):int(CFG.BED1 * SR)] * 0.22
    p = int(SONG_END * SR); first = True
    while p < n - SR:
        b = bed.copy()
        if first: b[:fl] *= np.linspace(0, 1, fl)[:, None]; first = False
        m = min(len(b), n - p); mix[p:p + m] += b[:m]; p += len(b) - int(0.5 * SR)
    fo = int(2 * SR); e = int(TOTAL * SR)
    mix[e - fo:e] *= np.linspace(1, 0, fo)[:, None]; mix[e:] = 0
    vo = load(CFG.VOIX)
    for t0, a, b in voice:
        c = vo[int(a * SR):int(b * SR)].copy(); f = int(0.01 * SR)
        c[:f] *= np.linspace(0, 1, f)[:, None]; c[-f:] *= np.linspace(1, 0, f)[:, None]
        p = int((SONG_END + t0) * SR); mix[p:p + len(c)] += c
    tt = np.arange(int(0.05 * SR)) / SR
    tick = (np.sin(2 * np.pi * 1800 * tt) * np.exp(-tt * 90) * 0.35).astype(np.float32)
    td = np.arange(int(1.2 * SR)) / SR
    ding = sum(np.sin(2 * np.pi * f * td) * w for f, w in [(1318, 1), (2637, 0.4), (3951, 0.15)]) * np.exp(-td * 4) * 0.35
    for x in ticks:
        p = int((SONG_END + x) * SR); mix[p:p + len(tick)] += tick[:, None]
    for x in dings:
        p = int((SONG_END + x) * SR); mix[p:p + len(ding)] += ding[:, None].astype(np.float32)
    mix = np.clip(mix[:e], -1, 1)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'pcm_s16le', out], input=mix.tobytes())

if __name__ == '__main__':
    if sys.argv[1] == 'audio': build_audio(sys.argv[2]); sys.exit()
    out = sys.argv[1]; start = float(sys.argv[2]) if len(sys.argv) > 2 else 0; end = float(sys.argv[3]) if len(sys.argv) > 3 else TOTAL
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for k in range(int(start * FPS), int(end * FPS)):
        ff.stdin.write(frame(k / FPS).tobytes())
    ff.stdin.close(); ff.wait()
