"""J3 « Chanson + quiz » (sous la mer) — partie QUIZ en 16:9 avec les écrans validés des Shorts (4 déc.) :
question en haut, sujet montré au milieu (couleur / combien), 3 choix en IMAGES, compte à rebours 7 s (validé espace),
Louloup en miroir en bas à gauche (tourné vers les réponses), images Kling entières (jamais de fondu), clips HD.
Temps du quiz : 0 = fin de la chanson (SONG_END) ; la 1re seconde = fondu enchaîné depuis la chanson (fait par ffmpeg).
Usage : python3 quiz_j3.py plan | apercu | audio sortie.wav | video sortie.mp4 [début fin]"""
import sys, os, subprocess, numpy as np, cv2
import render_shorts_mer as S           # cartes, illustrations, détourages, Louloup HD (mêmes fonctions que les Shorts validés)
from PIL import Image, ImageDraw, ImageFilter
G = S.G; CFG = S.CFG
W, H, FPS, SR = 1920, 1080, 24, 48000
SONG_END, XF = 112.0, 1.0               # début de l'instrumental final ; fondu chanson -> quiz
CHANSON = os.path.join(CFG.WORK, 'chanson_voix_douce.wav')   # chanson complète, intro parlée adoucie (comme J1 V10)
BED = (118.0, 133.0)
GAIN_QUIZ = 10 ** (4 / 20)              # le quiz (voix + fond) était 4 LU plus bas que la chanson (-21,5 contre -17,2 LUFS)
CD = 7
XC = 1210                               # centre de la zone des réponses (à droite de Louloup)
LX, LY, LHT = -170, H - 640 + 40, 640   # Louloup (validé espace)
BLEU = S.BLEU

# ---------------- QUIZ (voix off du 3 déc.) : question, [(type, perso)], bonne, voix question, voix réponse, icône son, sujet
QZ = [
    ('De quelle couleur est la pieuvre ?', [('couleur:#FFD23F', None), ('couleur:#9B59D0', None), ('couleur:#3CC85A', None)], 1, (7.42, 9.06), (9.06, 10.82), False, ('perso', '2_pieuvre')),
    ('Qui fait « Clic clac clic » ?', [('perso', '5_tortue'), ('perso', '6_meduse'), ('perso', '4_crabe')], 2, (10.82, 12.80), (12.80, 14.62), True, None),
    ('Où est la baleine ?', [('perso', '3_baleine'), ('perso', '6_meduse'), ('perso', '1_poisson_clown')], 0, (14.62, 15.80), (15.80, 18.68), False, None),
    ('Combien de poissons-clowns ?', [('chiffre:1', None), ('chiffre:2', None), ('chiffre:3', None)], 2, (18.68, 20.34), (20.34, 24.20), False, ('groupe', '1_poisson_clown', 3, [20.34, 20.78, 21.40])),
    ('De quelle couleur est le crabe ?', [('couleur:#2F7FD8', None), ('couleur:#3CC85A', None), ('couleur:#E8413C', None)], 2, (24.20, 25.88), (25.88, 27.44), False, ('perso', '4_crabe')),
    ('Qui fait « Hi hi hi » ?', [('perso', '7_etoile_de_mer'), ('perso', '8_dauphin'), ('perso', '2_pieuvre')], 1, (27.44, 29.22), (29.22, 31.18), True, None),
    ('Où est la tortue ?', [('perso', '2_pieuvre'), ('perso', '4_crabe'), ('perso', '5_tortue')], 2, (31.18, 32.28), (32.28, 34.76), False, None),
    ("Combien d'étoiles de mer ?", [('chiffre:1', None), ('chiffre:2', None), ('chiffre:3', None)], 1, (34.76, 36.36), (36.36, 39.56), False, ('groupe', '7_etoile_de_mer', 2, [36.36, 36.78])),
]
INTRO = [('5_chante', 0.0, 2.3), ('7_parle_ecoute', 2.3, 4.46), ('5_chante', 4.46, 7.42)]       # Coucou… / Tu as bien chanté… / C'est l'heure du quiz ! Ouvre grand tes yeux !
OUTRO = [('5_chante', 39.56, 41.88), ('7_parle_ecoute', 41.88, 44.84), ('5_chante', 44.84, 46.16)]  # Bravo… / La semaine prochaine… / À très bientôt !

# ---------------- plan de Louloup (clips entiers, bouche calée sur chaque phrase : méthode validée)
P = S.Plan(XF); ev = []; ticks = []; dings = []; REP = {}
for k, (c, a, b) in enumerate(INTRO):
    s0, _ = P.talk(c, a, b)
    if k == 2: QUIZTXT = s0
ev.append((0, P.t, 'intro', None))
for i, (q, ch, good, qv, av, son, suj) in enumerate(QZ):
    q0 = P.t; vs, ve = P.talk('7_parle_ecoute', *qv, smax=1.7)
    c0 = ve + 0.2; rv = c0 + CD; P.countdown(rv)
    ticks += [c0 + s for s in range(CD)]; dings.append(rv)
    REP[i] = P.talk('5_chante', *av)[0]
    ev += [(q0, c0, 'q', i), (c0, rv, 'cd', i), (rv, P.t, 'rep', i)]
o0 = P.t
for c, a, b in OUTRO: P.talk(c, a, b)
ev.append((o0, P.t, 'outro', None))
b0 = P.t; P.idle('4_applaudit_saute', 120 / 24); ev.append((b0, P.t, 'bravo', None))
QEND = P.t
ev = [(e[0], ev[k + 1][0] if k + 1 < len(ev) else QEND + 1, e[2], e[3]) for k, e in enumerate(ev)]

# ---------------- écrans
d0 = Image.open(CFG.DECOR).convert('RGB').resize((W, H), Image.LANCZOS)
BGQ = Image.blend(d0.filter(ImageFilter.GaussianBlur(6)), Image.new('RGB', (W, H), (10, 20, 60)), 0.25).convert('RGBA')
def sujet_pos(suj):
    if suj[0] == 'perso': return [(S.fit(S.cut(suj[1]), 440, 300), XC, 365)]
    k = suj[2]; o = S.fit(S.cut(suj[1]), 250 if k == 3 else 300, 210)
    return [(o, XC + (j - (k - 1) / 2) * (320 if k == 3 else 380), 380) for j in range(k)]
cache = {}
def ecran(i, state, cnt=None):
    key = (i, state, cnt)
    if key in cache: return cache[key]
    im = BGQ.copy(); d = ImageDraw.Draw(im)
    if i is not None:
        q, ch, good, _, _, son, suj = QZ[i]
        lines, sz = G.fit_lines(q, 1300, 170, 84)
        for k, l in enumerate(lines): G.txt(d, (XC, int(100 + (k - (len(lines) - 1) / 2) * sz * 1.1)), l, sz)
        if suj:
            for (o, x, y) in sujet_pos(suj): im.alpha_composite(o, (int(x - o.width / 2), int(y - o.height / 2)))
            cw, chh, YC, step, YD = 300, 250, 715, 340, 940
        else:
            if son: S.speaker(d, XC, 250)
            cw, chh, step = 360, 340, 410
            YC = 590 if son else 520; YD = YC + 300
        for k, (kind, p) in enumerate(ch):
            st = None if state != 'rep' else ('ok' if k == good else 'no')
            c = S.card(S.ill(kind, p, cw - 40, chh - 40), st, cw, chh)
            if st == 'ok': c = c.resize((int(cw * 1.08), int(chh * 1.08)), Image.LANCZOS)
            x = XC + (k - 1) * step; im.alpha_composite(c, (int(x - c.width / 2), YC - c.height // 2))
        if cnt is not None: S.countdown(d, XC, YD, cnt)
    if len(cache) > 80: cache.clear()
    cache[key] = im; return im

def gros(d, s, lt, y=470):
    sc = min(1, 0.3 + lt / 0.4) + (0.05 * np.sin(lt * 5) if lt > 0.4 else 0)
    G.txt(d, (XC, y), s, int(120 * sc), sw=max(2, int(10 * sc)))

def frame(tt):
    e = next((x for x in ev if x[0] <= tt < x[1]), ev[-1]); k, i = e[2], e[3]; lt = tt - e[0]
    im = ecran(i if k in ('q', 'cd', 'rep') else None, k, CD - int(lt) if k == 'cd' else None).copy()
    d = ImageDraw.Draw(im)
    if k == 'rep' and QZ[i][6] and QZ[i][6][0] == 'groupe':      # le compte « un, deux, trois » : un numéro sur chaque personnage
        suj = QZ[i][6]
        for j, ((o, x, y), tw) in enumerate(zip(sujet_pos(suj), suj[3])):
            u = tt - (REP[i] + tw - QZ[i][4][0])
            if u >= 0:
                s2 = 1.0 + 0.4 * max(0, 1 - u / 0.2)
                d.ellipse((x - 42 * s2, y - 150 - 42 * s2, x + 42 * s2, y - 150 + 42 * s2), fill='#FFD23F', outline=BLEU, width=6)
                d.text((x, y - 150), str(j + 1), font=G.font(int(58 * s2)), fill=BLEU, anchor='mm')
    if k == 'intro' and tt >= QUIZTXT: gros(d, "C'est l'heure du quiz !", tt - QUIZTXT)
    if k == 'bravo': gros(d, 'Bravo ! À bientôt !', lt)
    L = P.rgba(tt, h=LHT, mirror=True); im.alpha_composite(L, (LX, LY))
    return cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR)

# ---------------- son de toute la vidéo J3 : chanson (avec la phrase du quiz) puis quiz
def load(path, a=None, b=None):
    cmd = ['ffmpeg', '-v', 'error', '-nostdin']
    if a is not None: cmd += ['-ss', str(a), '-t', str(b - a)]
    cmd += ['-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
def build_audio(out):
    total = SONG_END + QEND; n = int(total * SR); mix = np.zeros((n + SR, 2), np.float32)
    song = load(CHANSON); fl = int(XF * SR)
    seg = song[:int((SONG_END + XF) * SR)].copy(); seg[-fl:] *= np.linspace(1, 0, fl)[:, None]; mix[:len(seg)] += seg
    bed = song[int(BED[0] * SR):int(BED[1] * SR)] * 0.22 * GAIN_QUIZ; ov = int(0.5 * SR); p = int(SONG_END * SR); first = True
    while p < n:
        b = bed.copy(); b[-ov:] *= np.linspace(1, 0, ov)[:, None]
        b[:fl if first else ov] *= np.linspace(0, 1, fl if first else ov)[:, None]; first = False
        m = min(len(b), n + SR - p); mix[p:p + m] += b[:m]; p += len(b) - ov
    fo = int(2 * SR); mix[n - fo:n] *= np.linspace(1, 0, fo)[:, None]; mix[n:] = 0
    vo = load(CFG.VOIX)
    for t0, a, b in P.voice:
        c = vo[int(a * SR):int(b * SR)].copy(); f = int(0.01 * SR)
        c[:f] *= np.linspace(0, 1, f)[:, None]; c[-f:] *= np.linspace(1, 0, f)[:, None]
        q = int((SONG_END + t0) * SR); mix[q:q + len(c)] += c * GAIN_QUIZ
    tt = np.arange(int(0.05 * SR)) / SR
    tick = (np.sin(2 * np.pi * 1800 * tt) * np.exp(-tt * 90) * 0.35).astype(np.float32)
    td = np.arange(int(1.2 * SR)) / SR
    ding = (sum(np.sin(2 * np.pi * f * td) * w for f, w in [(1318, 1), (2637, 0.4), (3951, 0.15)]) * np.exp(-td * 4) * 0.35).astype(np.float32)
    for x in ticks: q = int((SONG_END + x) * SR); mix[q:q + len(tick)] += tick[:, None] * GAIN_QUIZ
    for x in dings: q = int((SONG_END + x) * SR); mix[q:q + len(ding)] += ding[:, None] * GAIN_QUIZ
    print('crête', round(float(np.abs(mix[:n]).max()), 3))
    mix = mix[:n]; a = np.abs(mix); k = a > 0.9                      # limiteur doux : seulement les rares crêtes de voix
    mix[k] = np.sign(mix[k]) * (0.9 + 0.09 * np.tanh((a[k] - 0.9) / 0.09))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'pcm_s16le', out], input=mix.tobytes())

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'plan':
        for e in ev: print(f'{e[0]:7.2f} {e[1]:7.2f} {e[2]} {e[3]}')
        print('QEND', round(QEND, 2), 'total J3', round(SONG_END + QEND, 2)); sys.exit()
    if cmd == 'audio': build_audio(sys.argv[2]); sys.exit()
    if cmd == 'apercu':
        dst = os.path.join(CFG.WORK, 'j3'); os.makedirs(dst, exist_ok=True)
        pts = [('intro', QUIZTXT + 1.0)] + [(f'{e[2]}{e[3]}', min(e[1] - 0.05, e[0] + 1.0)) for e in ev if e[2] in ('q', 'cd')]
        pts += [(f'rep{e[3]}', e[1] - 0.3) for e in ev if e[2] == 'rep'] + [('bravo', QEND - 2.0)]
        for nom, t in pts: cv2.imwrite(f'{dst}/apercu_quiz_{nom}.jpg', frame(t))
        print(len(pts)); sys.exit()
    out = sys.argv[2]; a = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0; b = float(sys.argv[4]) if len(sys.argv) > 4 else QEND
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for k in range(int(round(a * FPS)), int(round(b * FPS))): ff.stdin.write(frame(k / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print(out)
