"""Short vertical « Le jeu des 3 différences » (1080x1920, 24 i/s) : quelques jeux repris des vidéos longues.
Usage :
  python3 render_short.py maquette <dossier> <jeux> [couleur]     -> <dossier>/maquette_short.jpg (3 images clés)
  python3 render_short.py video    <dossier> <jeux> [couleur]     -> <dossier>/short.mp4
  <jeux> = plan_video_02.json:5,plan_video_03.json:10  (plans de comptines/3-differences/, n° du jeu à partir de 0)
  couleur = bleu | violet | vert | orange (2 Shorts du même jour = 2 couleurs différentes)
Mêmes clips, même rythme et même voix que la vidéo longue validée (render_long.py) ; règles des Shorts (LECONS.md) :
à part entière (accroche « Est-ce que tu peux trouver les 3 différences ? », pas de « dernière »), Louloup HD (clips x4),
jamais d'image fondue entre 2 images Kling, son à -16 LUFS. Zone de droite (boutons YouTube) et bas (titre) laissés libres."""
import os, sys, json, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
import render_long as RL
from gfx import rays_bg, panel, txt, font, BLEU, JAUNE, ROUGE
import jeux

R = RL.R; PLANS = R + 'comptines/3-differences/'
FPS = 24; W, H = 1080, 1920
PW, PH = 1020, 574; PX = (W - PW - 24) // 2; YA = 205; YB = YA + PH + 24 + 18     # 2 images l'une sous l'autre
TY = 118                                                                           # titre
HD = os.environ.get('LOULOUP_CLIPS_HD', '/home/user/work_mer/clips_hd')            # clips Louloup x4 (Real-ESRGAN)
LH = 600; LW = int(640 * LH / 368); LX, LY = 215 - LW // 2, H - LH + 45            # Louloup en bas à gauche
CD = (540, 1545); CR = 64                                                          # compte à rebours
CHK = [(700, 1545), (800, 1545), (900, 1545)]; KR = 44                             # 3 ronds (x < 940 : hors boutons YouTube)
COULEURS = {'bleu': ((110, 200, 250), (70, 160, 235)), 'violet': ((190, 150, 245), (160, 115, 230)),
            'vert': ((130, 215, 140), (95, 190, 110)), 'orange': ((255, 190, 110), (250, 160, 70))}
COL = 'bleu'; GAMES = []
clamp = RL.clamp

# ---------------------------------------------------------------- timeline (même rythme que la vidéo longue)
def build(games):
    tl = RL.TL(); N = len(games); praises = ['bravo_oeil', 'bravo_genial', 'bravo_toutes', 'bravo']
    for i, g in enumerate(games):
        last = i == N - 1
        tl.ev.append(('game', tl.t, i))
        tl.parle('accroche_short' if i == 0 else ('debut_maintenant', 'debut_encore', 'debut_yeux')[(i - 1) % 3])
        s0 = tl.t
        for c in ['2_montre', '1_attente_coucou', '3_reflechit_pouce', '2_montre']: tl.clip(c)
        tl.parle('indice_partout' if i % 2 == 0 else 'indice_secondes')
        tl.clip('3_reflechit_pouce', 2, 70); ding = tl.t; tl.clip('3_reflechit_pouce', 70, 118)
        tl.ev.append(('search', s0, ding, i)); tl.dings.append(ding / FPS)
        for k in range(1, 6): tl.ticks.append(ding / FPS - k)
        tl.parle('reponses')
        times = tl.parle('une', 'deux', 'trois', gap=0.35)
        for k, t in enumerate(times): tl.ev.append(('circle', t, i, k)); tl.pops.append(t / FPS)
        if not last:
            tl.parle(praises[i % 4]); tl.clip('4_applaudit_saute'); tl.ev.append(('gameend', tl.t - 10, i))
        else:
            tl.parle('fin_bravo'); tl.ev.append(('outro', tl.t, i)); tl.parle('fin_champion')
            seg = tl.clip('4_applaudit_saute'); tl.voice.append(((seg['t0'] + 6) / FPS, 'fin_bientot'))
    tl.total = int(math.ceil(tl.t)); return tl

# ---------------------------------------------------------------- Louloup HD, image entière la plus proche (pas de fondu)
_fr = {}; _lc = {}
def frames(clip):
    if clip not in _fr:
        cap = cv2.VideoCapture(f'{HD}/{clip}.mp4'); fr = []
        while True:
            ok, f = cap.read()
            if not ok: break
            fr.append(cv2.resize(f, (LW, LH), interpolation=cv2.INTER_AREA)[:, ::-1].copy())   # miroir : Louloup tourné vers le jeu
        _fr[clip] = fr
    return _fr[clip]
def lou_img(clip, i):
    k = (clip, i)
    if k not in _lc:
        if len(_lc) > 200: _lc.clear()
        f = frames(clip)[i].astype(np.int16); b, g, r = f[..., 0], f[..., 1], f[..., 2]
        key = (g > 150) & (g > r + 60) & (g > b + 60)
        f[..., 1] = np.minimum(g, np.maximum(r, b) + 8)
        a = cv2.GaussianBlur(cv2.erode(np.where(key, 0, 255).astype(np.uint8), np.ones((3, 3), np.uint8)), (3, 3), 0)
        _lc[k] = np.dstack([cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_BGR2RGB), a])
    return _lc[k]
def lou_at(tl, t):
    segs = tl.segs; lo, hi = 0, len(segs) - 1
    while lo < hi:
        m = (lo + hi + 1) // 2
        if segs[m]['t0'] <= t: lo = m
        else: hi = m - 1
    s = segs[lo]; p = clamp(s['f0'] + (t - s['t0']) * s['sp'], s['f0'], s['f1'])
    return lou_img(s['clip'], min(120, int(round(p))))

# ---------------------------------------------------------------- écrans
_bg = {}
def base_bg(titre=True):
    if (COL, titre) not in _bg:
        im = rays_bg(*COULEURS[COL], W=W, H=H)
        if titre: txt(ImageDraw.Draw(im), (W // 2, TY), 'Trouve les 3 différences !', 84)
        _bg[COL, titre] = im
    return _bg[COL, titre]
PANELS = {}
def panels(i):
    if i not in PANELS:
        sa, sb, circ = jeux.render_game(GAMES[i]); PANELS[i] = (panel(sa, PW, PH), panel(sb, PW, PH), circ)
    return PANELS[i]
def circles_layer(circ, progs):
    sc = PW / 1600; lay = Image.new('RGBA', (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for c, pr in zip(circ, progs):
        if pr <= 0: continue
        x0, y0, x1, y1 = [v * sc for v in c]; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        r = (max(x1 - x0, y1 - y0) / 2 + 10) * pr
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline='white', width=19); d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=ROUGE, width=11)
    m = Image.new('L', (PW, PH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, PW - 1, PH - 1), 34, fill=255)
    lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.getchannel('A')), np.asarray(m)))); return lay
def check_draw(d, found):
    for j, (cx, cy) in enumerate(CHK):
        d.ellipse((cx - KR, cy - KR, cx + KR, cy + KR), fill=ROUGE if j < found else 'white', outline=BLEU, width=8)
        if j < found: d.line([(cx - 22, cy + 2), (cx - 6, cy + 20), (cx + 24, cy - 18)], fill='white', width=12, joint='curve')
_cache = {}
def game_screen(i, appear, progs, found):
    key = (i, round(appear, 2), tuple(round(p, 2) for p in progs), found)
    if key in _cache: return _cache[key]
    if len(_cache) > 12: _cache.clear()
    im = base_bg().copy(); pa, pb, circ = panels(i)
    for pn, y in [(pa, YA), (pb, YB)]:
        if appear < 1:
            s = 0.9 + 0.1 * appear; p2 = pn.resize((int(pn.width * s), int(pn.height * s)), Image.BILINEAR)
            a = np.asarray(p2.getchannel('A')).astype(np.float32) * appear; p2.putalpha(Image.fromarray(a.astype(np.uint8)))
            im.alpha_composite(p2, (int(PX + pn.width * (1 - s) / 2), int(y + pn.height * (1 - s) / 2)))
        else: im.alpha_composite(pn, (PX, y))
    if any(p > 0 for p in progs) and appear >= 1:
        lay = circles_layer(circ, progs)
        for y in (YA, YB): im.alpha_composite(lay, (PX + 12, y + 12))
    check_draw(ImageDraw.Draw(im), found)
    arr = np.asarray(im.convert('RGB')).astype(np.float32); _cache[key] = arr; return arr
FRIENDS = None
def outro_screen(t):
    global FRIENDS
    if FRIENDS is None:
        FRIENDS = []
        for m, n in [('sous-la-mer', 'poisson_clown'), ('dans-la-jungle', 'singe'), ('a-la-ferme', 'cochon'), ('espace', 'fusee'),
                     ('sous-la-mer', 'pieuvre'), ('dans-la-jungle', 'perroquet'), ('a-la-ferme', 'poule'), ('espace', 'alien')]:
            im = jeux.perso(m)[n]['img']; h = 190; FRIENDS.append(im.resize((int(im.width * h / im.height), h), Image.LANCZOS))
    im = base_bg(False).copy(); d = ImageDraw.Draw(im)
    txt(d, (W // 2, 470), 'Bravo !', 170, sw=13); txt(d, (W // 2, 650), 'À bientôt !', 110)
    xs = np.linspace(150, 930, 4)
    for k, f in enumerate(FRIENDS):
        y = (930 if k < 4 else 1180) + 16 * math.sin(t / FPS * 2.2 + k * 0.9) - f.height / 2
        im.alpha_composite(f, (int(xs[k % 4] - f.width / 2), int(y)))
    return np.asarray(im.convert('RGB')).astype(np.float32)
def draw_counter(arr, n, t):
    im = Image.fromarray(arr.astype(np.uint8)); d = ImageDraw.Draw(im)
    s = 1.0 + (0.12 * abs(math.sin((t / FPS) * math.pi)) if n <= 5 else 0); r = CR * s
    d.ellipse((CD[0] - r, CD[1] - r, CD[0] + r, CD[1] + r), fill='white', outline=BLEU, width=9)
    d.text(CD, str(n), font=font(int(96 * s)), fill=ROUGE, anchor='mm')
    return np.asarray(im).astype(np.float32)

def frame_at(tl, t):
    ev = tl.ev; mode = 'game'; gi = 0; g0 = 0
    for e in ev:
        if e[1] > t: break
        if e[0] == 'game': mode, gi, g0 = 'game', e[2], e[1]
        elif e[0] == 'outro': mode = 'outro'; o0 = e[1]
    appear = 1.0 if gi == 0 else clamp((t - g0) / (0.4 * FPS), 0, 1)       # 1er jeu visible dès la 1re image
    circ_t = [e[1] for e in ev if e[0] == 'circle' and e[2] == gi]
    progs = [RL.pop((t - ct) / (0.3 * FPS)) for ct in circ_t]; found = sum(1 for ct in circ_t if t >= ct)
    arr = game_screen(gi, appear, progs, found)
    se = [e for e in ev if e[0] == 'search' and e[3] == gi][0]
    if se[1] <= t < se[2]: arr = draw_counter(arr, int(math.ceil((se[2] - t) / FPS)), t)
    ge = [e for e in ev if e[0] == 'gameend' and e[2] == gi]
    if ge and t > ge[0][1]:
        w = clamp((t - ge[0][1]) / 10, 0, 1); arr = arr * (1 - w) + game_screen(gi, 0.0, [0, 0, 0], 0) * w
    if mode == 'outro':
        w = clamp((t - o0) / 12, 0, 1); arr = arr * (1 - w) + outro_screen(t) * w
    L = lou_at(tl, t).astype(np.float32); a = L[..., 3:4] / 255.0
    x0, y0 = LX, LY; xs, ys = max(0, -x0), max(0, -y0); x1, y1 = min(W, x0 + LW), min(H, y0 + LH)
    Lc = L[ys:ys + (y1 - y0 - ys), xs:xs + (x1 - x0 - xs)]; ac = a[ys:ys + Lc.shape[0], xs:xs + Lc.shape[1]]
    arr = arr.copy(); arr[y0 + ys:y1, x0 + xs:x1] = arr[y0 + ys:y1, x0 + xs:x1] * (1 - ac) + Lc[..., :3] * ac
    if t > tl.total - 18: arr = arr * clamp((tl.total - t) / 18, 0, 1)
    return np.clip(arr, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- rendu
def charge(spec):
    out = []
    for x in spec.split(','):
        f, n = x.split(':'); g = json.load(open(PLANS + f))[int(n)]; g['_source'] = f'{f}:{n}'; out.append(g)
    return out
def render_part(d, a, b, k):
    tl = build(GAMES)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', f'{d}/part{k}.mp4'], stdin=subprocess.PIPE)
    for t in range(a, b): p.stdin.write(frame_at(tl, t).tobytes())
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    cmd, d = sys.argv[1], sys.argv[2]; os.makedirs(d, exist_ok=True)
    GAMES = charge(sys.argv[3]); COL = sys.argv[4] if len(sys.argv) > 4 else 'bleu'
    tl = build(GAMES)
    if cmd == 'maquette':
        se = [e for e in tl.ev if e[0] == 'search' and e[3] == 0][0]
        c3 = [e[1] for e in tl.ev if e[0] == 'circle' and e[2] == 0][2]
        o0 = [e[1] for e in tl.ev if e[0] == 'outro'][0]
        ts = [int(se[1] + 3 * FPS), int(c3 + 0.6 * FPS), int(o0 + 30)]
        ims = [Image.fromarray(frame_at(tl, t)) for t in ts]
        for k, im in enumerate(ims): im.save(f'{d}/maquette_{k + 1}.jpg', quality=92)
        pl = Image.new('RGB', (3 * 540 + 40, 960 + 20), 'white')
        for k, im in enumerate(ims): pl.paste(im.resize((540, 960), Image.LANCZOS), (10 + k * 550, 10))
        pl.save(f'{d}/maquette_short.jpg', quality=90); print('durée', round(tl.total / FPS, 1), 's', [round(t / FPS, 1) for t in ts])
    elif cmd == 'part':
        render_part(d, int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]))
    elif cmd == 'video':
        print('durée', round(tl.total / FPS, 1), 's', len(GAMES), 'jeux')
        json.dump(GAMES, open(d + '/jeux.json', 'w'), ensure_ascii=False, indent=1)
        RL.audio(tl, GAMES, d + '/audio.wav'); K = 2
        cuts = [int(tl.total * i / K) for i in range(K + 1)]
        ps = [subprocess.Popen(['python3', __file__, 'part', d, sys.argv[3], COL, str(cuts[i]), str(cuts[i + 1]), str(i)]) for i in range(K)]
        for p in ps: p.wait()
        open(d + '/parts.txt', 'w').write(''.join(f"file 'part{i}.mp4'\n" for i in range(K)))
        # crf 23 slow : image identique (PSNR 49 dB) et ~12 Mo au lieu de 15 -> le ZIP de la semaine reste sous 400 Mio
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', d + '/parts.txt', '-i', d + '/audio.wav',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-pix_fmt', 'yuv420p',
                        '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', d + '/short.mp4'])
        print('ok', d + '/short.mp4')
