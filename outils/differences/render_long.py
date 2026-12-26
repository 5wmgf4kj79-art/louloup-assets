"""Vidéo longue « Le jeu des 3 différences » (1920x1080, 24 i/s).
Usage :
  python3 render_long.py plan   <dossier> <graine> [monde:nb,...]  -> plan.json (jeux)
  python3 render_long.py video  <dossier> [nb_process] [nb_jeux_test]
Règles Louloup (LECONS.md) : clips entiers joués vers l'avant (images 2->118), fondu de 3 images au raccord,
vitesse 0,75x-1,7x, synchro labiale par clip (zone bouche 7_parle_ecoute 33->90), pouce levé au ding (3_reflechit 70)."""
import os, sys, json, math, random, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
from gfx import rays_bg, panel, txt, font, BLEU, JAUNE, ROUGE
import jeux

R = '/home/user/louloup-assets/'
# Louloup dans la tenue DE LA SEMAINE (Ivan, 15 déc. : Louloup plongeur dans les 3 différences de Noël = erreur).
# DIFF_THEME=noel python3 render_long.py …  (sans DIFF_THEME : ancien comportement, Louloup plongeur de sous-la-mer)
THEME = os.environ.get('DIFF_THEME', 'sous-la-mer')
CLIPS = R + f'comptines/{THEME}/anim/louloup/'
# clip où Louloup parle + images où sa bouche bouge. Noël : 7_parle_ecoute a la bouche fermée au milieu (51-63) -> 5_chante 14-88
PARLE = {'noel': ('5_chante', 14, 88), 'nouvel-an': ('5_chante', 14, 88), 'montagne': ('5_chante', 14, 88)}.get(THEME, ('7_parle_ecoute', 33, 90))
VOIX = R + 'comptines/3-differences/voix/voix_off.mp3'
PHR = json.load(open(R + 'comptines/3-differences/voix/phrases.json'))
MUS = R + 'comptines/3-differences/musiques/'
FPS = 24; WV, HV = 1920, 1080
PW, PH = 900, 506; XS = [24, 996]; Y0 = 165          # panneaux (maquette validée)
LH = 460; LW = int(640 * LH / 368); LX, LY = -150, HV - LH + 62   # Louloup
CD = (960, 880); CHK = [(1500, 880), (1630, 880), (1760, 880)]

# ---------------------------------------------------------------- plan
ORDRE = [('sous-la-mer', 7), ('dans-la-jungle', 6), ('a-la-ferme', 6), ('espace', 6)]
# 3 types différents par jeu (jeux.py le garantit) ; on fait tourner les combinaisons pour varier d'un jeu à l'autre
COMBOS = [['cache', 'couleur', 'grand'], ['ajout', 'retourne', 'couleur'], ['cache', 'grand', 'retourne'], ['ajout', 'couleur', 'grand'],
          ['cache', 'retourne', 'couleur'], ['ajout', 'grand', 'retourne'], ['couleur', 'grand', 'retourne']]
def scenes_deja(sauf=None):
    """Scènes des vidéos déjà faites (plan_video_*.json) : on ne refait pas le même décor avec les mêmes personnages."""
    import glob
    out = set()
    for f in glob.glob(R + 'comptines/3-differences/plan_video_*.json'):
        if sauf and os.path.abspath(f) == os.path.abspath(sauf): continue
        for g in json.load(open(f)):
            out.add(jeux.cle_scene(g))
    return out
def make_plan(seed, ordre=ORDRE, sauf=None, essais=40):
    """Règle du 4 déc. : la même différence (type + personnage, ex. « couleur chat ») jamais 2 fois dans la vidéo.
    Le tirage exclut directement les différences déjà utilisées (make_game(interdits=…)), d'abord avec la combinaison
    de types prévue, sinon avec n'importe quels 3 types ; en dernier recours seulement, le jeu qui en répète le moins."""
    from collections import Counter
    rng = random.Random(seed); games = []; deja = scenes_deja(sauf); c = rng.randrange(len(COMBOS)); vus = Counter(); sortes = Counter()
    def un_jeu(monde, decs, j, k, nf, interdits=(), tours=400):
        n = nf[0] if nf else (4 if j < 2 else (5 if j < k - 2 else 5 + (monde in ('sous-la-mer', 'espace'))))
        for nn in [x for x in (n, n - 1, n - 2) if x >= 3]:
            crea = jeux.MONDES[monde].get('creatif')        # différences créatives (15 déc.) : pas de combinaison imposée
            for types in ((None,) if crea else (COMBOS[c % len(COMBOS)], None)):
                try: return jeux.make_game(monde, rng, n=nn, decor=decs[j % len(decs)], types=types, deja=deja, interdits=interdits,
                                           tours=tours, usage=sortes)
                except RuntimeError: pass
        return None
    def cles(g): return [jeux.cle(g, d) for d in g['diffs']]
    for monde, k, *nf in ordre:
        decs = jeux.MONDES[monde]['decors']
        for j in range(k):
            g = un_jeu(monde, decs, j, k, nf, interdits=set(vus), tours=150)
            rep = 0
            if g is None:                                   # impossible sans répéter : on garde le moins pire
                best = None
                for e in range(essais):
                    g = un_jeu(monde, decs, j, k, nf)
                    if g is None: continue
                    r = sum(vus[x] for x in cles(g))
                    if best is None or r < best[0]: best = (r, g)
                    if r == 0: break
                rep, g = best
            c += 1; games.append(g); deja.add(jeux.cle_scene(g)); vus.update(cles(g)); sortes.update(jeux.sorte(d) for d in g['diffs']); sortes.update('fam:' + jeux.FAMILLE[d['kind']] for d in g['diffs'])
            pb = jeux.controle(g)
            print(len(games), monde, g['decor'], [jeux.etiquette(g, d) for d in g['diffs']], pb or 'OK', f'(répétitions {rep})' if rep else '', flush=True)
    print('répétitions dans la vidéo :', sum(v - 1 for v in vus.values() if v > 1))
    return progression(games)

def reparer(games, graine=9000, essais=20):
    """Refait seulement les jeux qui répètent une différence (type + personnage) d'un autre jeu de la vidéo : même monde,
    même décor, différences déjà utilisées interdites, scènes déjà faites exclues, de n personnages jusqu'à 3."""
    from collections import Counter
    def cles(g): return [jeux.cle(g, d) for d in g['diffs']]
    deja0 = scenes_deja()
    for i, g in enumerate(games):
        autres = [k for j, h in enumerate(games) if j != i for k in cles(h)]
        if not set(cles(g)) & set(autres): continue
        interdits = set(autres); deja = deja0 | {jeux.cle_scene(h) for j, h in enumerate(games) if j != i}
        new = None
        for nn in range(len(g['A']) - 1, 2, -1):
            for e in range(essais):
                try:
                    new = jeux.make_game(g['monde'], random.Random(graine + 100 * i + e), n=nn, decor=g['decor'], types=None,
                                         deja=deja, interdits=interdits, tours=150); break
                except RuntimeError: pass
            if new: break
        if new: games[i] = new; print('jeu', i + 1, g['monde'], 'refait :', cles(new), jeux.controle(new) or 'OK', flush=True)
        else: print('jeu', i + 1, g['monde'], ': impossible sans répétition', flush=True)
    c = Counter(k for g in games for k in cles(g)); print('répétitions dans la vidéo :', sum(v - 1 for v in c.values() if v > 1))
    return progression(games)

def progression(games):
    """Dans chaque monde (bloc de jeux consécutifs), du plus facile (moins de personnages) au plus dur : les replis
    (n-1, n-2) imposés par les scènes déjà faites et les différences interdites cassaient l'ordre prévu."""
    import itertools
    out = []
    for _, bloc in itertools.groupby(games, key=lambda g: g['monde']):
        out += sorted(bloc, key=lambda g: len(g['A']))
    return out

# ---------------------------------------------------------------- timeline
def clamp(v, a, b): return max(a, min(b, v))
class TL:
    def __init__(s): s.t = 0.0; s.segs = []; s.voice = []; s.ticks = []; s.dings = []; s.pops = []; s.ev = []
    def clip(s, name, f0=2, f1=118, speed=1.0):
        s.segs.append(dict(clip=name, f0=f0, f1=f1, sp=speed, t0=s.t)); s.t += (f1 - f0) / speed; return s.segs[-1]
    def parle(s, *phr, gap=0.0):
        """Un clip où Louloup parle (PARLE) ; la zone où la bouche bouge dure exactement la/les phrase(s)."""
        c, z0, z1 = PARLE; zl = z1 - z0
        durs = [PHR[p][1] - PHR[p][0] for p in phr]; tot = (sum(durs) + gap * (len(phr) - 1)) * FPS
        sp = clamp(zl / tot, 0.75, 1.7); seg = s.clip(c, speed=sp)
        tz = seg['t0'] + (z0 - 2) / sp; zone = zl / sp
        g = gap * FPS + (zone - tot) / max(len(phr) - 1, 1) if len(phr) > 1 else 0
        tt = tz; times = []
        for p, d in zip(phr, durs):
            s.voice.append((tt / FPS, p)); times.append(tt); tt += d * FPS + g
        return times

RAPIDES = 3          # nombre de premiers jeux avec 10 s de recherche au lieu de 25 (règle 42, Ivan, 24 déc.)
def recherche_courte(tl):
    """10 s de recherche exactement (240 images), Louloup toujours en mouvement. Renvoie l'instant du ding."""
    s0 = tl.t
    tl.clip('2_montre', speed=116 / 89); tl.clip('1_attente_coucou', speed=116 / 83)
    tl.clip('3_reflechit_pouce', 2, 70); ding = tl.t; assert abs(ding - s0 - 10 * FPS) < 1
    tl.clip('3_reflechit_pouce', 70, 118); return ding

def build(games):
    tl = TL(); rng = random.Random(7)
    # aucun écran de titre : le 1er jeu est à l'image dès la 1re seconde (règle 42)
    starts = ['debut_maintenant', 'debut_yeux', 'debut_encore']; praises = ['bravo_oeil', 'bravo_genial', 'bravo_toutes', 'bravo']
    N = len(games)
    for i, g in enumerate(games):
        last = i == N - 1; hard = any(d['kind'] in ('retourne', 'petit') for d in g['diffs'])
        sp = 'accroche_short' if i == 0 else ('debut_derniere' if last else ('debut_difficile' if hard and rng.random() < 0.6 else starts[i % 3]))
        tl.ev.append(('game', tl.t, i)); tl.parle(sp)
        s0 = tl.t
        if i < RAPIDES: ding = recherche_courte(tl)
        else:
            for c in ['2_montre', '1_attente_coucou', '3_reflechit_pouce', '2_montre']: tl.clip(c)
            h = i % 3
            if h == 0: tl.parle('indice_partout')
            elif h == 1: tl.parle('indice_secondes')
            else: tl.clip('1_attente_coucou', speed=1.15)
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
            tl.clip('1_attente_coucou')
    tl.total = int(math.ceil(tl.t)); return tl

# ---------------------------------------------------------------- Louloup
_fr = {}; _lc = {}
def raw_frames(clip):
    if clip not in _fr:
        cap = cv2.VideoCapture(CLIPS + clip + '.mp4'); fr = []
        while True:
            ok, f = cap.read()
            if not ok: break
            fr.append(f)
        _fr[clip] = fr
    return _fr[clip]
def lou_img(clip, i):
    k = (clip, i)
    if k not in _lc:
        if len(_lc) > 160: _lc.clear()
        f = raw_frames(clip)[i].astype(np.int16); b, g, r = f[..., 0], f[..., 1], f[..., 2]
        key = (g > 150) & (g > r + 60) & (g > b + 60)
        f[..., 1] = np.minimum(g, np.maximum(r, b) + 8)          # supprime le liseré vert
        a = cv2.erode(np.where(key, 0, 255).astype(np.uint8), np.ones((3, 3), np.uint8))
        a = cv2.GaussianBlur(a, (3, 3), 0)
        rgba = np.dstack([cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_BGR2RGB), a])
        _lc[k] = cv2.resize(rgba, (LW, LH), interpolation=cv2.INTER_AREA)
    return _lc[k].astype(np.float32)
def lou_at(tl, t):
    """Image RGBA (float) de Louloup à l'instant t (en images). Fondu entre images voisines + fondu de 3 images au raccord."""
    segs = tl.segs; j = 0
    lo, hi = 0, len(segs) - 1
    while lo < hi:
        m = (lo + hi + 1) // 2
        if segs[m]['t0'] <= t: lo = m
        else: hi = m - 1
    j = lo; s = segs[j]; p = clamp(s['f0'] + (t - s['t0']) * s['sp'], s['f0'], s['f1'])
    a, fr = int(p), p - int(p); img = lou_img(s['clip'], a)
    if fr > 0.02 and a + 1 <= 120: img = img * (1 - fr) + lou_img(s['clip'], a + 1) * fr
    dt = t - s['t0']
    if j > 0 and dt < 3:
        q = segs[j - 1]; w = 1 - (dt + 1) / 4
        img = img * (1 - w) + lou_img(q['clip'], int(q['f1'])) * w
    return img

# ---------------------------------------------------------------- écrans
BG = None; GAMES = []; PANELS = {}
def check_draw(d, found):
    for j, (cx, cy) in enumerate(CHK):
        d.ellipse((cx - 50, cy - 50, cx + 50, cy + 50), fill=ROUGE if j < found else 'white', outline=BLEU, width=8)
        if j < found: d.line([(cx - 24, cy + 2), (cx - 6, cy + 22), (cx + 26, cy - 20)], fill='white', width=13, joint='curve')
def base_bg():
    global BG
    if BG is None:
        im = rays_bg(); d = ImageDraw.Draw(im); txt(d, (960, 85), 'Trouve les 3 différences !', 84); BG = im
    return BG
def panels(i):
    if i not in PANELS:
        if len(PANELS) > 3: PANELS.clear()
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
def pop(x):            # 0 -> 1 avec petit rebond
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    return 1 + 0.12 * math.sin(x * math.pi) - (1 - x) ** 3 * 0.9
_cache = {}
def game_screen(i, appear, progs, found):
    key = (i, round(appear, 2), tuple(round(p, 2) for p in progs), found)
    if key in _cache: return _cache[key]
    if len(_cache) > 12: _cache.clear()
    im = base_bg().copy(); pa, pb, circ = panels(i)
    for k, pn in enumerate([pa, pb]):
        if appear < 1:
            s = 0.9 + 0.1 * appear; p2 = pn.resize((int(pn.width * s), int(pn.height * s)), Image.BILINEAR)
            a = np.asarray(p2.getchannel('A')).astype(np.float32) * appear; p2.putalpha(Image.fromarray(a.astype(np.uint8)))
            im.alpha_composite(p2, (int(XS[k] + pn.width * (1 - s) / 2), int(Y0 + pn.height * (1 - s) / 2)))
        else: im.alpha_composite(pn, (XS[k], Y0))
    if any(p > 0 for p in progs) and appear >= 1:
        lay = circles_layer(circ, progs)
        for k in range(2): im.alpha_composite(lay, (XS[k] + 12, Y0 + 12))
    d = ImageDraw.Draw(im); check_draw(d, found)
    arr = np.asarray(im.convert('RGB')); _cache[key] = arr; return arr.astype(np.float32)
FRIENDS = None
def title_screen(kind, t):
    global FRIENDS
    if FRIENDS is None:
        FRIENDS = []
        for m, n in jeux.amis([g['monde'] for g in GAMES]):
            im = jeux.perso(m)[n]['img']; h = 190; FRIENDS.append(im.resize((int(im.width * h / im.height), h), Image.LANCZOS))
    im = rays_bg(); d = ImageDraw.Draw(im)
    if kind == 'intro':
        txt(d, (960, 200), 'Le jeu des', 100); txt(d, (960, 340), '3 différences !', 150, sw=12)
    else:
        txt(d, (960, 230), 'Bravo !', 150, sw=12); txt(d, (960, 380), 'À bientôt !', 110)
    xs = np.linspace(760, 1720, 4)
    for k, f in enumerate(FRIENDS):
        y = (600 if k < 4 else 830) + 16 * math.sin(t / FPS * 2.2 + k * 0.9) - f.height / 2
        im.alpha_composite(f, (int(xs[k % 4] - f.width / 2), int(y)))
    return np.asarray(im.convert('RGB')).astype(np.float32)

def draw_counter(arr, n, t):
    im = Image.fromarray(arr.astype(np.uint8)); d = ImageDraw.Draw(im)
    s = 1.0 + (0.12 * abs(math.sin((t / FPS) * math.pi)) if n <= 5 else 0); r = 80 * s
    d.ellipse((CD[0] - r, CD[1] - r, CD[0] + r, CD[1] + r), fill='white', outline=BLEU, width=9)
    d.text(CD, str(n), font=font(int(110 * s)), fill=ROUGE, anchor='mm')
    return np.asarray(im).astype(np.float32)

def frame_at(tl, t):
    ev = tl.ev
    # état
    mode = 'intro'; gi = None
    for e in ev:
        if e[1] > t: break
        if e[0] == 'intro': mode = 'intro'
        elif e[0] == 'game': mode, gi, g0 = 'game', e[2], e[1]
        elif e[0] == 'outro': mode = 'outro'; o0 = e[1]
    if mode == 'intro':
        arr = title_screen('intro', t)
        nxt = [e for e in ev if e[0] == 'game']
        if nxt and t > nxt[0][1] - 8: w = (t - (nxt[0][1] - 8)) / 8; arr = arr * (1 - w) + game_screen(0, 0.0, [0, 0, 0], 0) * w
    elif mode in ('game', 'outro'):
        appear = 1.0 if gi == 0 else clamp((t - g0) / (0.4 * FPS), 0, 1)       # 1er jeu visible dès la 1re image
        circ_t = [e[1] for e in ev if e[0] == 'circle' and e[2] == gi]
        progs = [pop((t - ct) / (0.3 * FPS)) for ct in circ_t]; found = sum(1 for ct in circ_t if t >= ct)
        arr = game_screen(gi, appear, progs, found)
        se = [e for e in ev if e[0] == 'search' and e[3] == gi][0]
        if se[1] <= t < se[2]: arr = draw_counter(arr, int(math.ceil((se[2] - t) / FPS)), t)
        ge = [e for e in ev if e[0] == 'gameend' and e[2] == gi]
        if ge and t > ge[0][1]:
            w = clamp((t - ge[0][1]) / 10, 0, 1); arr = arr * (1 - w) + game_screen(gi, 0.0, [0, 0, 0], 0) * w
        if mode == 'outro':
            w = clamp((t - o0) / 12, 0, 1); arr = arr * (1 - w) + title_screen('outro', t) * w
    # Louloup
    L = lou_at(tl, t); a = L[..., 3:4] / 255.0
    x0, y0 = LX, LY; xs, ys = max(0, -x0), max(0, -y0); x1, y1 = min(WV, x0 + LW), min(HV, y0 + LH)
    reg = arr[y0 + ys:y1, x0 + xs:x1]; Lc = L[ys:ys + (y1 - y0 - ys), xs:xs + (x1 - x0 - xs)]; ac = a[ys:ys + Lc.shape[0], xs:xs + Lc.shape[1]]
    arr = arr.copy(); arr[y0 + ys:y1, x0 + xs:x1] = reg * (1 - ac) + Lc[..., :3] * ac
    if t > tl.total - 24: arr = arr * clamp((tl.total - t) / 24, 0, 1)
    return np.clip(arr, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- audio
SR = 48000
def load(path):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(out, np.float32).reshape(-1, 2).copy()
def audio(tl, games, out):
    n = int(tl.total / FPS * SR) + SR; m = np.zeros((n, 2), np.float32); vo = load(VOIX)
    # voix
    vmask = np.zeros(n, np.float32)
    for t0, p in tl.voice:
        a, b = PHR[p]; c = vo[int(a * SR):int(b * SR)].copy(); f = int(0.012 * SR)
        c[:f] *= np.linspace(0, 1, f)[:, None]; c[-f:] *= np.linspace(1, 0, f)[:, None]
        q = int(t0 * SR); m[q:q + len(c)] += c[:n - q]; vmask[q:q + len(c)] = 1
    # musique par monde (boucle avec fondu), baissée sous la voix
    starts = [(e[1] / FPS, games[e[2]]['monde']) for e in tl.ev if e[0] == 'game']
    chg = [(0.0, starts[0][1])] + [(t, mo) for (t, mo), (tp, mp) in zip(starts[1:], starts[:-1]) if mo != mp]
    bed = np.zeros((n, 2), np.float32); xf = int(1.5 * SR)
    for k, (t, mo) in enumerate(chg):
        trk = load(MUS + {'dans-la-jungle': 'jungle', 'a-la-ferme': 'ferme'}.get(mo, mo) + '.m4a'); t_end = chg[k + 1][0] if k + 1 < len(chg) else n / SR
        a, b = int(t * SR), min(n, int(t_end * SR) + xf); seg = np.zeros((b - a, 2), np.float32); p = 0; ov = int(1.0 * SR)
        while p < len(seg):
            c = trk.copy(); c[:ov] *= np.linspace(0, 1, ov)[:, None]; c[-ov:] *= np.linspace(1, 0, ov)[:, None]
            mm = min(len(c), len(seg) - p); seg[p:p + mm] += c[:mm]; p += len(c) - ov
        env = np.ones(len(seg), np.float32)
        if k > 0: env[:xf] = np.linspace(0, 1, xf)
        if k + 1 < len(chg): env[-xf:] = np.minimum(env[-xf:], np.linspace(1, 0, xf))
        bed[a:b] += seg * env[:, None]
    k = int(0.25 * SR); cs = np.concatenate([[0], np.cumsum(vmask)]); idx = np.arange(n)
    duck = (cs[np.minimum(idx + k // 2, n)] - cs[np.maximum(idx - k // 2, 0)]) / k
    m += bed * (0.30 - 0.16 * np.clip(duck * 1.5, 0, 1))[:, None]
    tt = np.arange(int(0.05 * SR)) / SR; tick = (np.sin(2 * np.pi * 1800 * tt) * np.exp(-tt * 90) * 0.3).astype(np.float32)
    td = np.arange(int(1.2 * SR)) / SR
    ding = (sum(np.sin(2 * np.pi * f * td) * w for f, w in [(1318, 1), (2637, 0.4), (3951, 0.15)]) * np.exp(-td * 4) * 0.33).astype(np.float32)
    tp = np.arange(int(0.18 * SR)) / SR; f = 700 + 900 * tp / 0.18
    popw = (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tp * 18) * 0.25).astype(np.float32)
    for x, w in [(tl.ticks, tick), (tl.dings, ding), (tl.pops, popw)]:
        for t in x:
            q = int(t * SR); L = min(len(w), n - q); m[q:q + L] += w[:L, None]
    N = int(tl.total / FPS * SR); m = m[:N]; fo = int(1.5 * SR); m[-fo:] *= np.linspace(1, 0, fo)[:, None]
    m = np.clip(m, -1, 1)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'pcm_s16le', out], input=m.tobytes())

# ---------------------------------------------------------------- rendu
def render_part(d, a, b, k):
    tl = build(GAMES)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{WV}x{HV}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', f'{d}/part{k}.mp4'], stdin=subprocess.PIPE)
    for t in range(a, b): p.stdin.write(frame_at(tl, t).tobytes())
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    cmd, d = sys.argv[1], sys.argv[2]; os.makedirs(d, exist_ok=True)
    if cmd == 'plan':
        # ordre facultatif : "sous-la-mer:1,dans-la-jungle:1,a-la-ferme:1,espace:1"
        # (monde:nb[:nb_personnages], ex. "espace:1:5")
        ordre = [(x.split(':')[0], *map(int, x.split(':')[1:])) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else ORDRE
        g = make_plan(int(sys.argv[3]), ordre); json.dump(g, open(d + '/plan.json', 'w'), ensure_ascii=False, indent=1); print(len(g), 'jeux')
    elif cmd == 'reparer':            # python3 render_long.py reparer <dossier> : refait les jeux qui répètent une différence
        g = reparer(json.load(open(d + '/plan.json'))); json.dump(g, open(d + '/plan.json', 'w'), ensure_ascii=False, indent=1); print(len(g), 'jeux')
    elif cmd in ('video', 'part'):
        GAMES = json.load(open(d + '/plan.json'))
        if cmd == 'video' and len(sys.argv) > 4: GAMES = GAMES[:int(sys.argv[4])]; json.dump(GAMES, open(d + '/plan_test.json', 'w'))
        if cmd == 'part':
            if os.path.exists(d + '/plan_test.json') and sys.argv[-1] == 'test': GAMES = json.load(open(d + '/plan_test.json'))
            render_part(d, int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])); sys.exit()
        tl = build(GAMES); K = int(sys.argv[3]) if len(sys.argv) > 3 else 4
        print('durée', round(tl.total / FPS / 60, 2), 'min', len(GAMES), 'jeux')
        audio(tl, GAMES, d + '/audio.wav')
        cuts = [int(tl.total * i / K) for i in range(K + 1)]; test = ['test'] if len(sys.argv) > 4 else []
        ps = [subprocess.Popen(['python3', __file__, 'part', d, str(cuts[i]), str(cuts[i + 1]), str(i)] + test) for i in range(K)]
        for p in ps: p.wait()
        open(d + '/parts.txt', 'w').write(''.join(f"file 'part{i}.mp4'\n" for i in range(K)))
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', d + '/parts.txt', '-i', d + '/audio.wav', '-c:v', 'copy',
                        '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', d + '/video.mp4'])
        print('ok', d + '/video.mp4')
