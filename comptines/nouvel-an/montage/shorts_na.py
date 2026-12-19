"""NOUVEL AN (19 déc., copie de shorts_noel.py) — NOËL (12 déc., copie de shorts_sh.py super-héros) — SUPER-HÉROS (refait le 12 déc. avec les règles officielles = format Sous la mer) — Shorts « à part entière » :
quiz en 3 images + jeu des ombres à 3 choix, jamais de cri. Copie adaptée de comptines/sous-la-mer/montage/render_shorts_mer.py.
Usage : python shorts_sh.py quiz|ombres k [apercu]
Réglages par thème : variables LOULOUP_* (config.py) + QUIZ / OMBRES ci-dessous (à adapter au thème)."""
import sys, os, subprocess, numpy as np, cv2
sys.path.insert(0, '/home/user/louloup-assets/outils/montage'); import config as CFG
CFG.DECOR = os.path.join(CFG.WORK, 'decor_quiz.png')     # décor du quiz pour les Shorts quiz
from PIL import Image, ImageDraw, ImageFilter, ImageColor
import quiz_gfx as G
from plan_lou import Plan
import audio_mix
# Louloup net : clips agrandis x4 (Real-ESRGAN) ramenés à 1280x736 au lieu des clips 640 px agrandis
HDDIR = os.environ.get('LOULOUP_CLIPS_HD')
if HDDIR:
    def _lf(clip):
        if clip not in G._lc:
            cap = cv2.VideoCapture(f'{HDDIR}/{clip}.mp4'); fr = []
            while True:
                ok, f = cap.read()
                if not ok: break
                fr.append(cv2.resize(f, (1280, 736), interpolation=cv2.INTER_AREA))
            G._lc[clip] = fr
        return G._lc[clip]
    G.lou_frames = _lf
# jamais d'image fondue entre 2 images Kling (bouche doublée = refusé par Ivan) : image entière la plus proche
def _frame(self, tt):
    it = self.items
    k = next((n for n, p in enumerate(it) if p[0] <= tt < p[1]), len(it) - 1 if tt >= it[-1][0] else 0)
    t0, t1, clip, kp = it[k]
    f = float(np.interp(tt, [x[0] for x in kp], [x[1] for x in kp]))
    return G.lou_frames(clip)[min(120, int(round(f)))]
Plan.frame = _frame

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
def teinte(p, hexc):
    """change la couleur principale du personnage (garde les ombres et les reflets)"""
    a = np.asarray(p).copy(); hsv = cv2.cvtColor(np.ascontiguousarray(a[..., :3]), cv2.COLOR_RGB2HSV).astype(np.float32)
    m = (a[..., 3] > 128) & (hsv[..., 1] > 70) & (hsv[..., 2] > 60)
    hist = np.bincount(hsv[..., 0][m].astype(int), minlength=180)[:180]; hist = np.convolve(np.r_[hist[-5:], hist, hist[:5]], np.ones(9), 'same')[5:-5]
    dom = int(np.argmax(hist)); dh = np.abs(((hsv[..., 0] - dom + 90) % 180) - 90); sel = m & (dh < 24)
    tgt = cv2.cvtColor(np.uint8([[ImageColor.getrgb(hexc)]]), cv2.COLOR_RGB2HSV)[0, 0].astype(np.float32)
    ms, mv = np.median(hsv[..., 1][sel]), np.median(hsv[..., 2][sel])
    hsv[..., 0][sel] = tgt[0]
    hsv[..., 1][sel] = np.clip(hsv[..., 1][sel] * tgt[1] / max(ms, 1), 0, 255); hsv[..., 2][sel] = np.clip(hsv[..., 2][sel] * tgt[2] / max(mv, 1), 0, 255)
    a[..., :3] = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB); return Image.fromarray(a)
def ill(kind, n, w=420, h=380):
    """Image-réponse : personnage n dans un état facile à reconnaître."""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); p = cut(n) if n else None
    if kind.startswith('couleur:'):   # gros rond de couleur (comme une tache de peinture)
        r = int(min(w, h) * 0.40); cx, cy = w // 2, h // 2; c = kind[8:]
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c, outline=BLEU, width=6)
        d.ellipse((cx - r * 0.55, cy - r * 0.62, cx - r * 0.15, cy - r * 0.3), fill=(255, 255, 255, 120))
    elif kind.startswith('chiffre:'):  # chiffre + autant de points
        k = int(kind[8:]); G.txt(d, (w // 2, int(h * 0.40)), str(k), int(h * 0.48), fill=ROUGE, sw=0)
        rr = 17; gap = 52
        for j in range(k):
            x = w / 2 + (j - (k - 1) / 2) * gap; d.ellipse((x - rr, h * 0.80 - rr, x + rr, h * 0.80 + rr), fill=BLEU)
    elif kind == 'perso':
        o = fit(p, w - 40, h - 40); im.alpha_composite(o, ((w - o.width) // 2, (h - o.height) // 2))
    elif kind.startswith('teinte:'):   # le personnage dans une autre couleur (question « De quelle couleur… ? »)
        o = fit(teinte(p, kind[7:]), w - 40, h - 40); im.alpha_composite(o, ((w - o.width) // 2, (h - o.height) // 2))
    elif kind.startswith('nombre:'):   # « Combien… ? » : 1, 2 ou 3 personnages
        k = int(kind[7:]); pos = {1: [(0.5, 0.5, 0.8)], 2: [(0.3, 0.3, 0.48), (0.7, 0.7, 0.48)], 3: [(0.5, 0.25, 0.42), (0.25, 0.73, 0.42), (0.75, 0.73, 0.42)]}[k]
        for (fx, fy, sc) in pos:
            o = fit(p, w * sc, h * sc); im.alpha_composite(o, (int(w * fx - o.width / 2), int(h * fy - o.height / 2)))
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

# ---------------- QUIZ (super-héros, 2e voix courte « depot/voix_off_quiz.mp3 », exception d'Ivan du 12 déc., texte kit.md § 3 bis)
# question, [(type, perso)], bonne, voix question, voix réponse, icône son, sujet montré au milieu (comme Sous la mer).
# Règles du 12 déc. : 3 images, jamais de cri ni de question sur la chanson, la bonne réponse change de place.
# Temps de voix (None) à remplir avec la transcription mot à mot de voix_off_quiz.mp3 dès qu'Ivan l'envoie.
BLEU_C, ROUGE_C, VERT_C, JAUNE_C = '#2F7FD8', '#E8413C', '#3CC85A', '#FFD23F'
QUIZ = [   # NOUVEL AN : temps mesurés le 19 déc. sur voix_off.mp3 (silences -40 dB + Whisper mot à mot, comptines/nouvel-an/montage.md)
    ('De quelle couleur est le ballon ?', [('couleur:' + BLEU_C, None), ('couleur:#EE4A45', None), ('couleur:' + JAUNE_C, None)], 1, (8.03, 9.37), (9.64, 10.94), False, ('perso', '2_ballon')),
    ('Où est la trompette ?', [('perso', '2_ballon'), ('perso', '7_horloge'), ('perso', '5_trompette')], 2, (11.28, 12.16), (12.41, 13.94), False, None),
    ('Combien de chapeaux de fête ?', [('chiffre:1', None), ('chiffre:2', None), ('chiffre:3', None)], 2, (14.22, 15.62), (15.86, 19.60), False, ('groupe', '3_chapeau', 3, [15.86, 16.34, 16.96])),
    ("De quelle couleur est l'horloge ?", [('couleur:#4E7D9E', None), ('couleur:' + JAUNE_C, None), ('couleur:' + ROUGE_C, None)], 0, (19.90, 21.26), (21.50, 22.88), False, ('perso', '7_horloge')),
    ('Où est la boule à facettes ?', [('perso', '3_chapeau'), ('perso', '6_boule_a_facettes'), ('perso', '5_trompette')], 1, (23.20, 24.39), (24.65, 26.03), False, None),
    ('Combien de serpentins ?', [('chiffre:1', None), ('chiffre:2', None), ('chiffre:3', None)], 1, (26.37, 27.51), (27.76, 30.70), False, ('groupe', '4_serpentin', 2, [27.76, 28.26])),
    ('De quelle couleur est le lampion ?', [('couleur:#9B59D0', None), ('couleur:' + BLEU_C, None), ('couleur:#F2743C', None)], 2, (30.99, 32.41), (32.70, 34.12), False, ('perso', '1_lampion')),
    ("Où est le feu d'artifice ?", [('perso', '8_feu_d_artifice'), ('perso', '1_lampion'), ('perso', '4_serpentin')], 0, (34.44, 35.64), (35.90, 37.42), False, None),
]
QUIZ_HOOK = [('5_chante', 4.96, 6.17), ('5_chante', 6.44, 7.70)]    # « C'est l'heure du quiz ! » / « Ouvre grand tes yeux ! »
QUIZ_FIN = [('5_chante', 43.98, 44.82)]         # « À très bientôt ! »
QUIZ_INTRO = [('5_chante', 0.00, 2.20), ('5_chante', 2.49, 4.69), ('5_chante', 4.96, 6.17), ('5_chante', 6.44, 7.70)]
QUIZ_OUTRO = [('5_chante', 37.58, 39.50), ('5_chante', 39.68, 40.77), ('5_chante', 41.03, 43.70), ('5_chante', 43.98, 44.82)]   # Bravo champion / Bonne année / montagne / À très bientôt
VOIX_QUIZ = os.path.join(CFG.WORK, 'vo_a.mp3')
# ---------------- OMBRES (Nouvel An) : perso, nom, 3 choix (ordre à l'écran), voix question, voix réponse.
# Lampion, ballon et boule à facettes sont ronds : jamais 2 d'entre eux dans les mêmes choix.
OMBRES = [
    ('1_lampion', 'Le lampion !', ['1_lampion', '5_trompette', '7_horloge'], (51.00, 52.53), (52.79, 55.24)),
    ('5_trompette', 'La trompette !', ['4_serpentin', '5_trompette', '3_chapeau'], (55.52, 56.76), (57.04, 59.66)),
    ('8_feu_d_artifice', "Le feu d'artifice !", ['7_horloge', '2_ballon', '8_feu_d_artifice'], (59.99, 60.92), (61.24, 63.88)),
    ('7_horloge', "L'horloge !", ['7_horloge', '3_chapeau', '1_lampion'], (64.24, 66.41), (66.68, 68.56)),
    ('3_chapeau', 'Le chapeau de fête !', ['5_trompette', '3_chapeau', '6_boule_a_facettes'], (68.91, 70.19), (70.48, 73.39)),
    ('2_ballon', 'Le ballon !', ['4_serpentin', '7_horloge', '2_ballon'], (73.68, 74.45), (74.72, 76.86)),
    ('4_serpentin', 'Le serpentin !', ['4_serpentin', '8_feu_d_artifice', '1_lampion'], (77.16, 78.54), (78.84, 81.36)),
    ('6_boule_a_facettes', 'La boule à facettes !', ['3_chapeau', '6_boule_a_facettes', '5_trompette'], (81.66, 83.43), (83.72, 86.60)),
]
OMB_HOOK = [('5_chante', 46.26, 47.99), ('5_chante', 48.27, 49.44)]   # « C'est l'heure du jeu Qui se cache ? » / « Regarde bien l'ombre ! »
OMB_FIN = [('5_chante', 91.34, 92.71)]          # « À très bientôt avec Loulou ! »
# Shorts (kit) : quiz 1 ballon-trompette (J1) · 2 chapeau-horloge (J3) · 3 boule-serpentin (J6) · 4 lampion-feu (J7)
QPAIRS = [(0, 1), (2, 3), (4, 5), (6, 7)]
# ombres 1 lampion-trompette (J3) · 2 feu-horloge (J4) · 3 chapeau-ballon (J7) · 4 serpentin-boule (J7)
OPAIRS = [(0, 1), (2, 3), (4, 5), (6, 7)]
def parle(a, b):
    """Règle d'or de la bouche (Ivan, 12 déc.) : 7_parle_ecoute seulement si la phrase tient dans sa zone bouche (≈ 0,7 s)."""
    return '7_parle_ecoute' if b - a <= 0.9 else '5_chante'
import plan_lou; plan_lou.TALK['7_parle_ecoute'] = (33, 50)   # zone où la bouche de 7_parle_ecoute bouge sans se fermer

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

def sujet_pos(suj):
    """[(image, x, y)] du sujet montré au milieu de l'écran"""
    if suj[0] == 'perso': return [(fit(cut(suj[1]), 460, 330), W // 2, 600)]
    k = suj[2]; o = fit(cut(suj[1]), 280 if k == 3 else 340, 230)
    return [(o, W / 2 + (j - (k - 1) / 2) * (330 if k == 3 else 380), 600) for j in range(k)]
cache = {}
def quiz_screen(i, state, cnt=None):
    key = ('q', i, state, cnt)
    if key in cache: return cache[key]
    im = BG_QUIZ.copy(); d = ImageDraw.Draw(im); G.txt(d, (W // 2, 130), 'Le quiz de Louloup', 88)
    if i is not None:
        q, ch, good, _, _, son, suj = QUIZ[i]
        lines, sz = G.fit_lines(q, W - 80, 200, 76)
        for k, l in enumerate(lines): G.txt(d, (W // 2, int(285 + (k - (len(lines) - 1) / 2) * sz * 1.1)), l, sz, fill='white')
        if son: speaker(d, W // 2, 430 if len(lines) == 1 else 470)
        n = len(ch); cw, chh = (460, 420) if n == 2 else (320, 340); step = 500 if n == 2 else 345
        YC, YD = 750, 1020
        if suj:                         # sujet au milieu, réponses en dessous
            for (o, x, y) in sujet_pos(suj): im.alpha_composite(o, (int(x - o.width / 2), int(y - o.height / 2)))
            cw, chh, YC, YD = 300, 250, 915, 1120
        for k, (kind, p) in enumerate(ch):
            st = None if state != 'rep' else ('ok' if k == good else 'no')
            c = card(ill(kind, p, cw - 40, chh - 40), st, cw, chh)
            if st == 'ok': c = c.resize((int(cw * 1.08), int(chh * 1.08)), Image.LANCZOS)
            x = W / 2 + (k - (n - 1) / 2) * step; im.alpha_composite(c, (int(x - c.width / 2), YC - c.height // 2))
        if cnt is not None: countdown(d, W // 2, YD, cnt)
    cache[key] = im; return im

def omb_screen(i, state, cnt=None, a=0.0):
    key = ('o', i, state, cnt, round(a, 2))
    if key in cache: return cache[key]
    im = BG_OMB.copy(); d = ImageDraw.Draw(im); G.txt(d, (W // 2, 130), 'Qui se cache ?', 104)
    if i is not None:
        n, name, ch = OMBRES[i][:3]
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

REP_VOIX = {}
def build(kind, pair):
    P = Plan(0.3); ev = []; ticks = []; dings = []
    for c, a, b in (QUIZ_HOOK if kind == 'quiz' else OMB_HOOK): P.talk(c, a, b)
    ev.append((0, P.t, 'hook', None))
    for i in pair:
        qv, av = (QUIZ[i][3], QUIZ[i][4]) if kind == 'quiz' else ((OMBRES[i][5] if len(OMBRES[i]) > 5 else OMBRES[i][3]), OMBRES[i][4])
        q0 = P.t; vs, ve = P.talk(parle(*qv), *qv)
        c0 = ve + 0.2; rv = c0 + CD; P.countdown(rv)
        ticks += [c0 + s for s in range(CD)]; dings.append(rv)
        REP_VOIX[i] = P.talk('5_chante', *av)[0]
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
        if kind == 'quiz' and k == 'rep' and QUIZ[i][6] and QUIZ[i][6][0] == 'groupe':
            suj = QUIZ[i][6]; v0 = REP_VOIX[i]
            for j, ((o, x, y), tw) in enumerate(zip(sujet_pos(suj), suj[3])):
                u = tt - (v0 + tw - QUIZ[i][4][0])
                if u >= 0:
                    s2 = 1.0 + 0.4 * max(0, 1 - u / 0.2)
                    d.ellipse((x - 46 * s2, y - 150 - 46 * s2, x + 46 * s2, y - 150 + 46 * s2), fill='#FFD23F', outline=BLEU, width=6)
                    d.text((x, y - 150), str(j + 1), font=G.font(int(62 * s2)), fill=BLEU, anchor='mm')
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
    if kind == 'quiz':
                CFG.VOIX = VOIX_QUIZ
    P, ev, ticks, dings, total = build(kind, (QPAIRS if kind == 'quiz' else OPAIRS)[k])
    fr = make_frame(kind, P, ev)
    if len(sys.argv) > 3:      # aperçu : une image par moment clé
        for e in ev:
            t = min(e[1] - 0.05, e[0] + 1.0)
            os.makedirs(f'{CFG.WORK}/v2', exist_ok=True); cv2.imwrite(f'{CFG.WORK}/v2/apercu_{kind}{k + 1}_{e[2]}_{e[3]}.jpg', fr(t))
        print(round(total, 1)); sys.exit()
    os.makedirs(f'{CFG.WORK}/v2', exist_ok=True)
    out = f'{CFG.WORK}/v2/short_{kind}_{k + 1}.mp4'; wav = f'{CFG.WORK}/_{kind}{k}.wav'
    audio_mix.mix(wav, total, P.voice, ticks, dings, fade_in=0.3, fade_out=1.0)
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', wav, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                           '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '48000',
                           '-c:a', 'aac', '-b:a', '192k', '-shortest', out], stdin=subprocess.PIPE)
    for n in range(int(total * FPS)): ff.stdin.write(fr(n / FPS).tobytes())
    ff.stdin.close(); ff.wait(); os.remove(wav); print(out, round(total, 1))
