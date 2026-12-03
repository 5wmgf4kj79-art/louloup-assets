"""Shorts « à part entière » (validés le 2 déc.) : quiz en images + jeu des ombres à 3 choix.
Usage : python render_shorts_v2.py quiz|ombres k [apercu]
Réglages par thème : variables LOULOUP_* (config.py) + QUIZ / OMBRES ci-dessous (à adapter au thème)."""
import sys, os, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import config as CFG
from PIL import Image, ImageDraw, ImageFilter
import quiz_gfx as G
from plan_lou import Plan
import audio_mix

W, H, FPS = 1080, 1920, 24
CD = 5
BLEU, ROUGE, VERT = '#1B3A6B', '#E8413C', '#3CC85A'
LH = 760                              # hauteur de Louloup (bas de l'écran)

_cut = {}
def cut(n):
    if n not in _cut:
        a = np.asarray(Image.open(f'{CFG.CUT}/{n}.png').convert('RGBA')).copy()
        if n == '2_lune':     # retirer l'ombre grise posée sous la lune (sinon visible dans la silhouette)
            h = a.shape[0]; r, b = a[..., 0].astype(int), a[..., 2].astype(int); m = (b > r + 10); m[:int(h * 0.8)] = False; a[m, 3] = 0
        _cut[n] = Image.fromarray(a)
    return _cut[n]
def fit(im, w, h):
    im = im.crop(im.getbbox()); s = min(w / im.width, h / im.height)
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)

# ---------------- fonds
d0 = Image.open(CFG.DECOR).convert('RGB'); d0 = d0.resize((int(d0.width * H / d0.height), H), Image.LANCZOS); x0 = (d0.width - W) // 2
BG_QUIZ = Image.blend(d0.crop((x0, 0, x0 + W, H)).filter(ImageFilter.GaussianBlur(6)), Image.new('RGB', (W, H), (10, 20, 60)), 0.3).convert('RGBA')
def rays(c1='#2F7FD8', c2='#5AA8F0', n=20):
    im = Image.new('RGBA', (W, H), c1); d = ImageDraw.Draw(im); cx, cy = W / 2, H * 0.42; R = 3000
    for k in range(n):
        if k % 2: continue
        a0, a1 = 2 * np.pi * k / n, 2 * np.pi * (k + 1) / n
        d.polygon([(cx, cy), (cx + R * np.cos(a0), cy + R * np.sin(a0)), (cx + R * np.cos(a1), cy + R * np.sin(a1))], fill=c2)
    return im
CX, CY, RS = W // 2, 560, 330
def spot(bg):
    im = bg.copy(); yy, xx = np.mgrid[0:H, 0:W]; dd = np.sqrt((xx - CX) ** 2 + (yy - CY) ** 2)
    lay = np.zeros((H, W, 4), np.uint8); lay[..., :3] = (230, 240, 255); lay[..., 3] = (np.clip((RS + 30 - dd) / 60, 0, 1) * 235).astype(np.uint8)
    im.alpha_composite(Image.fromarray(lay)); return im
BG_OMB = spot(rays())

# ---------------- petites illustrations pour les réponses « en images »
def zzz(im, x, y, k=1.0):
    d = ImageDraw.Draw(im)
    for (dx, dy, s) in [(0, 60, 44), (40, 30, 56), (80, 0, 68)]: d.text((x + dx * k, y + dy * k), 'z', font=G.font(int(s * k)), fill=BLEU, stroke_width=4, stroke_fill='white')
def nuit(w, h):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w - 1, h - 1), 44, fill='#1E2A5A')
    rng = np.random.default_rng(3)
    for _ in range(25):
        x, y = rng.integers(10, w - 10), rng.integers(10, h - 10); r = rng.integers(2, 5); d.ellipse((x - r, y - r, x + r, y + r), fill='#FFF6C8')
    return im
def ill(kind, n, w=420, h=380):
    """Image-réponse : personnage n dans un état facile à reconnaître."""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); p = cut(n)
    if kind == 'perso':
        o = fit(p, w - 40, h - 40); im.alpha_composite(o, ((w - o.width) // 2, (h - o.height) // 2))
    elif kind == 'vite':           # traits de vitesse
        o = fit(p, w * 0.72, h * 0.8); im.alpha_composite(o, (w - o.width - 10, (h - o.height) // 2 - 10))
        for k, (y, l) in enumerate([(0.55, 0.42), (0.68, 0.55), (0.81, 0.36)]):
            d.line([(15, h * y + 40), (15 + w * l, h * y - 40)], fill='#F5A623', width=14)
    elif kind == 'dodo':           # endormi : nuit + zzz
        im = nuit(w, h); o = fit(p, w * 0.62, h * 0.7); o = Image.eval(o, lambda v: int(v * 0.85)) if False else o
        im.alpha_composite(o, (25, h - o.height - 25)); zzz(im, w - 170, 30, 1.3)
    elif kind == 'chaud':          # vagues de chaleur rouges
        o = fit(p, w * 0.78, h * 0.78); cx, cy = w // 2, h // 2
        g = Image.new('RGBA', (w, h), (0, 0, 0, 0)); dg = ImageDraw.Draw(g); dg.ellipse((cx - 150, cy - 150, cx + 150, cy + 150), fill=(255, 150, 20, 255))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(30))); im.alpha_composite(o, ((w - o.width) // 2, (h - o.height) // 2))
        for x in (40, w - 70):
            pts = [(x + 14 * np.sin(t / 8), 60 + t * 4) for t in range(0, 60)]; d.line(pts, fill=ROUGE, width=9)
    elif kind == 'coeur':          # gentil : cœur
        o = fit(p, w * 0.7, h * 0.85); im.alpha_composite(o, (30, (h - o.height) // 2))
        cx, cy, r = w - 85, 95, 34
        d.ellipse((cx - 2 * r, cy - r, cx, cy + r), fill=ROUGE); d.ellipse((cx, cy - r, cx + 2 * r, cy + r), fill=ROUGE)
        d.polygon([(cx - 2 * r + 3, cy + 10), (cx + 2 * r - 3, cy + 10), (cx, cy + 2.4 * r)], fill=ROUGE)
    elif kind == 'traine':         # l'étoile file dans la nuit (avec sa traînée)
        im = nuit(w, h); o = fit(p, w - 50, h - 80); im.alpha_composite(o, ((w - o.width) // 2, (h - o.height) // 2))
    elif kind == 'cerceau':        # un cerceau autour du personnage
        o = fit(p, w * 0.7, h * 0.72); ox, oy = (w - o.width) // 2, (h - o.height) // 2 - 10
        ell = (ox - 40, oy + o.height * 0.55, ox + o.width + 40, oy + o.height * 0.85)
        d.arc(ell, 180, 360, fill='#E83CA0', width=16); im.alpha_composite(o, (ox, oy)); d = ImageDraw.Draw(im); d.arc(ell, 0, 180, fill='#E83CA0', width=16)
    return im

# ---------------- QUIZ (espace) : question, [(type, perso)], bonne, voix question, voix réponse, a un son
QUIZ = [
    ('Comment est la fusée ?', [('vite', '1_fusee'), ('dodo', '1_fusee')], 0, (8.60, 10.02), (10.02, 12.04), False),
    ('Qui fait « Ron pchhh » ?', [('perso', '5_robot'), ('perso', '2_lune'), ('perso', '6_saturne')], 1, (12.04, 15.12), (15.12, 17.30), True),
    ("Que fait l'étoile filante ?", [('traine', '3_etoile'), ('cerceau', '3_etoile')], 0, (17.76, 19.46), (19.46, 21.86), False),
    ('Qui fait « Gloubi gloubi glou » ?', [('perso', '7_soleil'), ('perso', '4_alien'), ('perso', '5_robot')], 1, (21.86, 23.94), (23.94, 26.82), True),
    ('Comment est le robot ?', [('coeur', '5_robot'), ('dodo', '5_robot')], 0, (26.82, 28.18), (28.18, 30.24), False),
    ('Que fait Saturne ?', [('dodo', '6_saturne'), ('cerceau', '6_saturne')], 1, (30.24, 31.64), (31.64, 33.58), False),
    ('Comment est le soleil ?', [('chaud', '7_soleil'), ('dodo', '7_soleil')], 0, (33.58, 34.98), (34.98, 37.14), False),
    ('Qui fait « Wiiou wiiou » ?', [('perso', '6_saturne'), ('perso', '8_soucoupe'), ('perso', '1_fusee')], 1, (38.58, 40.95), (40.95, 43.26), True),
]
QUIZ_HOOK = [('7_parle_ecoute', 5.66, 8.60)]        # « C'est l'heure du quiz ! Ouvre grand tes oreilles ! »
QUIZ_FIN = [('5_chante', 48.74, 49.92)]            # « À très bientôt ! »
# ---------------- OMBRES (espace) : perso, nom, 3 choix (ordre à l'écran), voix question, voix réponse
OMBRES = [
    ('1_fusee', 'La fusée !', ['2_lune', '1_fusee', '4_alien'], (55.60, 57.54), (57.54, 60.34)),
    ('7_soleil', 'Le soleil !', ['7_soleil', '8_soucoupe', '5_robot'], (60.34, 62.12), (62.12, 65.04)),
    ('2_lune', 'La lune !', ['6_saturne', '3_etoile', '2_lune'], (65.04, 66.52), (66.52, 68.90)),
    ('5_robot', 'Le robot !', ['4_alien', '5_robot', '1_fusee'], (68.90, 71.30), (71.70, 74.06)),
    ('6_saturne', 'Saturne !', ['6_saturne', '7_soleil', '8_soucoupe'], (74.06, 74.95), (75.04, 77.30)),
    ('3_etoile', "L'étoile filante !", ['5_robot', '2_lune', '3_etoile'], (77.30, 78.48), (78.48, 81.04)),
    ('4_alien', 'Le petit alien !', ['4_alien', '1_fusee', '6_saturne'], (81.04, 82.90), (82.90, 85.70)),
    ('8_soucoupe', 'La soucoupe volante !', ['3_etoile', '8_soucoupe', '7_soleil'], (85.70, 87.66), (88.18, 91.14)),
]
OMB_HOOK = [('7_parle_ecoute', 51.04, 52.70), ('5_chante', 53.10, 55.16)]   # « C'est l'heure du jeu Qui se cache ? Regarde bien l'ombre… »
OMB_FIN = [('5_chante', 95.50, 96.94)]                                      # « À très bientôt avec Loulou ! »
PAIRS = [(0, 1), (2, 3), (4, 5), (6, 7)]

def silhouette(im):
    a = np.asarray(im).copy(); al = a[..., 3].astype(np.float32)
    al = np.clip((al - 140) / 80, 0, 1) * 255                       # pas de fumée / traînée transparente
    m = (al > 128).astype(np.uint8); ff = np.pad(m, 1).copy(); cv2.floodFill(ff, None, (0, 0), 2)
    al[ff[1:-1, 1:-1] == 0] = 255                                  # boucher les trous (yeux, traits du visage)
    out = np.zeros_like(a); out[..., :3] = (27, 36, 80); out[..., 3] = al.astype(np.uint8)
    s = Image.fromarray(out); return s.crop(s.getbbox())

# ---------------- cartes
def card(content, state, cw, ch):
    c = Image.new('RGBA', (cw, ch), (0, 0, 0, 0)); d = ImageDraw.Draw(c); d.rounded_rectangle((0, 0, cw - 1, ch - 1), 44, fill='white', outline=BLEU, width=6)
    o = fit(content, cw - 36, ch - 36) if content.width > cw - 36 or content.height > ch - 36 else content
    m = Image.new('L', (cw, ch), 0); ImageDraw.Draw(m).rounded_rectangle((6, 6, cw - 7, ch - 7), 40, fill=255)
    lay = Image.new('RGBA', (cw, ch), (0, 0, 0, 0)); lay.alpha_composite(o, ((cw - o.width) // 2, (ch - o.height) // 2))
    c.paste(lay, (0, 0), Image.composite(lay.getchannel('A'), Image.new('L', (cw, ch), 0), m))
    if state == 'ok':
        d = ImageDraw.Draw(c); d.rounded_rectangle((0, 0, cw - 1, ch - 1), 44, outline=VERT, width=18)
        d.ellipse((cw - 96, -4, cw + 2, 94), fill=VERT, outline='white', width=6); d.line([(cw - 72, 46), (cw - 54, 64), (cw - 18, 26)], fill='white', width=13, joint='curve')
    if state == 'no':
        al = c.getchannel('A'); c = Image.eval(c.convert('RGB'), lambda v: int(v * 0.4)).convert('RGBA'); c.putalpha(al)
    return c

def speaker(d, cx, cy):
    d.ellipse((cx - 60, cy - 60, cx + 60, cy + 60), fill='white', outline=BLEU, width=7)
    d.polygon([(cx - 30, cy - 14), (cx - 12, cy - 14), (cx + 10, cy - 34), (cx + 10, cy + 34), (cx - 12, cy + 14), (cx - 30, cy + 14)], fill=BLEU)
    for rr in (22, 38): d.arc((cx - rr + 4, cy - rr, cx + rr + 4, cy + rr), -50, 50, fill=BLEU, width=6)

def countdown(d, x, y, n):
    d.ellipse((x - 64, y - 64, x + 64, y + 64), fill='white', outline=BLEU, width=8); d.text((x, y), str(n), font=G.font(90), fill=ROUGE, anchor='mm')

cache = {}
def quiz_screen(i, state, cnt=None):
    key = ('q', i, state, cnt)
    if key in cache: return cache[key]
    im = BG_QUIZ.copy(); d = ImageDraw.Draw(im); G.txt(d, (W // 2, 130), 'Le quiz de Louloup', 88)
    if i is not None:
        q, ch, good, _, _, son = QUIZ[i]
        lines, sz = G.fit_lines(q, W - 80, 200, 76)
        for k, l in enumerate(lines): G.txt(d, (W // 2, int(285 + (k - (len(lines) - 1) / 2) * sz * 1.1)), l, sz, fill='white')
        if son: speaker(d, W // 2, 430 if len(lines) == 1 else 470)
        n = len(ch); cw, chh = (460, 420) if n == 2 else (320, 340); step = 500 if n == 2 else 345
        for k, (kind, p) in enumerate(ch):
            st = None if state != 'rep' else ('ok' if k == good else 'no')
            c = card(ill(kind, p, cw - 40, chh - 40), st, cw, chh)
            if st == 'ok': c = c.resize((int(cw * 1.08), int(chh * 1.08)), Image.LANCZOS)
            x = W / 2 + (k - (n - 1) / 2) * step; im.alpha_composite(c, (int(x - c.width / 2), 750 - c.height // 2))
        if cnt is not None: countdown(d, W // 2, 1020, cnt)
    cache[key] = im; return im

def omb_screen(i, state, cnt=None, a=0.0):
    key = ('o', i, state, cnt, round(a, 2))
    if key in cache: return cache[key]
    im = BG_OMB.copy(); d = ImageDraw.Draw(im); G.txt(d, (W // 2, 130), 'Qui se cache ?', 104)
    if i is not None:
        n, name, ch, _, _ = OMBRES[i]
        col = fit(cut(n), 500, 430); sil = silhouette(col).resize(col.size, Image.LANCZOS)
        o = Image.blend(sil, col, a) if 0 < a < 1 else (col if a >= 1 else sil)
        im.alpha_composite(o, (CX - o.width // 2, CY - o.height // 2))
        cw, chh = 310, 290
        for k, p in enumerate(ch):
            st = None if state != 'rep' else ('ok' if p == n else 'no')
            c = card(fit(cut(p), cw - 50, chh - 50), st, cw, chh)
            if st == 'ok': c = c.resize((int(cw * 1.08), int(chh * 1.08)), Image.LANCZOS)
            x = 190 + 350 * k; im.alpha_composite(c, (x - c.width // 2, 1175 - c.height // 2))
        if state == 'rep': G.txt(d, (W // 2, 960), name, 92)
        if cnt is not None: countdown(d, W // 2, 960, cnt)
    if len(cache) > 60: cache.clear()
    cache[key] = im; return im

def build(kind, pair):
    P = Plan(0.3); ev = []; ticks = []; dings = []
    for c, a, b in (QUIZ_HOOK if kind == 'quiz' else OMB_HOOK): P.talk(c, a, b)
    ev.append((0, P.t, 'hook', None))
    for i in pair:
        qv, av = (QUIZ[i][3], QUIZ[i][4]) if kind == 'quiz' else (OMBRES[i][3], OMBRES[i][4])
        q0 = P.t; vs, ve = P.talk('7_parle_ecoute', *qv)
        c0 = ve + 0.2; rv = c0 + CD; P.countdown(rv)
        ticks += [c0 + s for s in range(CD)]; dings.append(rv)
        P.talk('5_chante', *av)
        ev += [(q0, c0, 'q', i), (c0, rv, 'cd', i), (rv, P.t, 'rep', i)]
    e0 = P.t
    for c, a, b in (QUIZ_FIN if kind == 'quiz' else OMB_FIN): P.talk(c, a, b)
    P.idle('4_applaudit_saute', 2.6, 2, 64); ev.append((e0, P.t, 'end', None))
    total = P.t
    ev = [(e[0], ev[k + 1][0] if k + 1 < len(ev) else total + 1, e[2], e[3]) for k, e in enumerate(ev)]
    return P, ev, ticks, dings, total

def make_frame(kind, P, ev):
    def frame(tt):
        e = next((x for x in ev if x[0] <= tt < x[1]), ev[-1]); k, i = e[2], e[3]; lt = tt - e[0]
        if kind == 'quiz':
            im = quiz_screen(i if k in ('q', 'cd', 'rep') else None, k, CD - int(lt) if k == 'cd' else None).copy()
        else:
            a = min(1, lt / 0.4) if k == 'rep' else 0
            im = omb_screen(i if k in ('q', 'cd', 'rep') else None, k, CD - int(lt) if k == 'cd' else None, a).copy()
        d = ImageDraw.Draw(im); sc = min(1, 0.3 + lt / 0.4) + (0.05 * np.sin(lt * 5) if lt > 0.4 else 0)
        if k == 'hook':
            l1, l2 = ("C'est l'heure", 'du quiz !') if kind == 'quiz' else ('Regarde', "bien l'ombre !")
            y = 560
            G.txt(d, (W // 2, y - 65), l1, int(110 * sc), sw=max(2, int(10 * sc))); G.txt(d, (W // 2, y + 65), l2, int(110 * sc), sw=max(2, int(10 * sc)))
        if k == 'end': G.txt(d, (W // 2, 700), 'À très bientôt !', int(100 * sc), sw=max(2, int(10 * sc)))
        lh = LH if kind == 'quiz' else 660
        L = P.rgba(tt, h=lh, mirror=False)
        im.alpha_composite(L, ((W - L.width) // 2, H - lh + 50))
        out = cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR)
        if tt < 0.3: out = (out * (tt / 0.3)).astype(np.uint8)
        return out
    return frame

if __name__ == '__main__':
    kind, k = sys.argv[1], int(sys.argv[2])
    P, ev, ticks, dings, total = build(kind, PAIRS[k])
    fr = make_frame(kind, P, ev)
    if len(sys.argv) > 3:      # aperçu : une image par moment clé
        for e in ev:
            t = min(e[1] - 0.05, e[0] + 1.0)
            cv2.imwrite(f'{CFG.WORK}/apercu_{kind}{k + 1}_{e[2]}_{e[3]}.jpg', fr(t))
        print(round(total, 1)); sys.exit()
    out = f'{CFG.WORK}/short_{kind}_{k + 1}.mp4'; wav = f'{CFG.WORK}/_{kind}{k}.wav'
    audio_mix.mix(wav, total, P.voice, ticks, dings, fade_in=0.3, fade_out=1.0)
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', wav, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                           '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '48000',
                           '-c:a', 'aac', '-b:a', '192k', '-shortest', out], stdin=subprocess.PIPE)
    for n in range(int(total * FPS)): ff.stdin.write(fr(n / FPS).tobytes())
    ff.stdin.close(); ff.wait(); os.remove(wav); print(out, round(total, 1))
