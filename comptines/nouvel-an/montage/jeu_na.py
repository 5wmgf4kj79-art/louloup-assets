"""NOUVEL AN (19 déc., copie de jeu_noel.py)
NOËL (copie de jeu_sh.py) — J5 « Qui se cache ? » SUPER-HÉROS (refait le 12 déc. au format Sous la mer : ombre + 3 choix, sans cris), 16:9.
Copie adaptée de comptines/sous-la-mer/montage/jeu_j5.py. — jeu long validé (espace : rond de lumière, compte à rebours 5 s, l'ombre se colore
+ nom en jaune, fin avec les 8 personnages) + les 3 CHOIX en images du Short validé le 4 déc. (une ombre seule : l'enfant ne
peut pas deviner). Louloup en bas à gauche (sans miroir : « LL » du costume), images Kling entières (jamais de fondu), clips HD.
Usage : python3 jeu_sh.py plan | apercu | audio sortie.wav | video sortie.mp4 [début fin]"""
import sys, os, subprocess, numpy as np, cv2
import shorts_na as S
from PIL import Image, ImageDraw, ImageFilter
import audio_mix
G = S.G; CFG = S.CFG
W, H, FPS = 1920, 1080, 24
CD = 5
CX, CY, R = 1150, 400, 300              # rond de lumière
LX, LY, LHT = -170, H - 640 + 40, 640   # Louloup (validé espace)
ROUNDS = [(o[0], o[1], o[2], o[3], o[4]) for o in S.OMBRES]   # mêmes ombres et choix que les Shorts, voix complète (« Et la dernière, la plus difficile » gardé ici)
INTRO = [('5_chante', 45.23, 46.13), ('5_chante', 46.26, 47.99), ('5_chante', 48.27, 49.44), ('5_chante', 49.63, 50.67)]      # Coucou… c'est l'heure du jeu Qui se cache ? / Regarde bien l'ombre et devine qui c'est
OUTRO = [('5_chante', 86.86, 89.03), ('5_chante', 89.25, 91.07), ('5_chante', 91.34, 92.71)]   # Bravo… / Tu es un vrai super-héros / À très bientôt

P = S.Plan(0.6); ev = []; ticks = []; dings = []
for c, a, b in INTRO: P.talk(c, a, b)
ev.append((0, P.t, 'intro', None))
for i, (n, nom, ch, qv, av) in enumerate(ROUNDS):
    q0 = P.t; vs, ve = P.talk(S.parle(*qv), *qv)
    c0 = ve + 0.2; rv = c0 + CD; P.countdown(rv)
    ticks += [c0 + s for s in range(CD)]; dings.append(rv)
    P.talk('5_chante', *av)
    ev += [(q0, c0, 'q', i), (c0, rv, 'cd', i), (rv, P.t, 'rep', i)]
o0 = P.t
for c, a, b in OUTRO: P.talk(c, a, b)
ev.append((o0, P.t, 'outro', None))
b0 = P.t; P.idle('4_applaudit_saute', 118 / 24); ev.append((b0, P.t, 'bravo', None))
TOTAL = P.t + 0.4
ev = [(e[0], ev[k + 1][0] if k + 1 < len(ev) else TOTAL + 1, e[2], e[3]) for k, e in enumerate(ev)]

d0 = Image.open(os.path.join(CFG.WORK, 'decor_ombres.png')).convert('RGB').resize((W, H), Image.LANCZOS)
BG = Image.blend(d0.filter(ImageFilter.GaussianBlur(6)), Image.new('RGB', (W, H), (10, 20, 60)), 0.25).convert('RGBA')
def spot():
    im = BG.copy(); yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt((xx - CX) ** 2 + (yy - CY) ** 2)
    a = np.clip((R + 40 - d) / 80, 0, 1) * 0.92
    lay = np.zeros((H, W, 4), np.uint8); lay[..., :3] = (225, 238, 255); lay[..., 3] = (a * 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(lay)); return im
SPOT = spot()
COL = {n: S.fit(S.cut(n), 440, 420) for n, *_ in ROUNDS}
SIL = {n: S.silhouette(c).resize(c.size, Image.LANCZOS) for n, c in COL.items()}

def paste_c(im, obj, cx, cy, sc=1.0):
    if sc != 1.0: obj = obj.resize((max(1, int(obj.width * sc)), max(1, int(obj.height * sc))), Image.LANCZOS)
    im.alpha_composite(obj, (int(cx - obj.width / 2), int(cy - obj.height / 2)))
_cartes = {}
def cartes(i, state):
    k = (i, state)
    if k not in _cartes:
        n, nom, ch = ROUNDS[i][:3]; lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cw, chh = 300, 250
        for j, p in enumerate(ch):
            st = None if state != 'rep' else ('ok' if p == n else 'no')
            c = S.card(S.fit(S.cut(p), cw - 50, chh - 50), st, cw, chh)
            if st == 'ok': c = c.resize((int(cw * 1.08), int(chh * 1.08)), Image.LANCZOS)
            x = CX + (j - 1) * 350; lay.alpha_composite(c, (int(x - c.width / 2), 885 - c.height // 2))
        _cartes[k] = lay
    return _cartes[k]

def frame(tt):
    e = next((x for x in ev if x[0] <= tt < x[1]), ev[-1]); kind, i = e[2], e[3]; lt = tt - e[0]
    im = SPOT.copy() if kind in ('intro', 'q', 'cd', 'rep') else BG.copy()
    d = ImageDraw.Draw(im)
    if kind == 'intro':
        sc = min(1, 0.3 + lt / 0.5) + (0.06 * np.sin(lt * 4) if lt > 0.5 else 0)
        G.txt(d, (CX, CY - 70), 'Qui se', int(140 * sc), sw=max(2, int(12 * sc)))
        G.txt(d, (CX, CY + 80), 'cache ?', int(140 * sc), sw=max(2, int(12 * sc)))
    if kind in ('q', 'cd', 'rep'):
        n = ROUNDS[i][0]
        G.txt(d, (CX, 62), 'Qui se cache ?', 78)
        if kind == 'rep':
            a = min(1, lt / 0.4); sc = 1 + 0.08 * np.sin(min(lt, 0.5) / 0.5 * np.pi)
            paste_c(im, Image.blend(SIL[n], COL[n], a) if a < 1 else COL[n], CX, CY, sc)
            G.txt(d, (CX, 690), ROUNDS[i][1], 72)
        else:
            paste_c(im, SIL[n], CX, CY, 1 + 0.03 * np.sin(tt * 3))
        im.alpha_composite(cartes(i, kind))
        if kind == 'cd': S.countdown(d, CX, 690, CD - int(lt))
    if kind in ('outro', 'bravo'):
        for k, (n, *_r) in enumerate(ROUNDS):
            c = S.fit(S.cut(n), 230, 230); x = CX + (k % 4 - 1.5) * 300; y = 420 + (k // 4) * 290
            paste_c(im, c, x, y + 10 * np.sin(tt * 3 + k))
        if kind == 'bravo':
            sc = min(1, 0.3 + lt / 0.4); G.txt(d, (CX, 140), 'Bravo ! À bientôt !', int(100 * sc), sw=max(2, int(10 * sc)))
    im.alpha_composite(P.rgba(tt, h=LHT, mirror=True), (LX, LY))   # Noël : miroir comme Sous la mer (tourné vers l'ombre)
    out = cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR)
    if tt < 0.5: out = (out * (tt / 0.5)).astype(np.uint8)
    return out

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'plan':
        for e in ev: print(f'{e[0]:7.2f} {e[1]:7.2f} {e[2]} {e[3]}')
        print('TOTAL', round(TOTAL, 2)); sys.exit()
    if cmd == 'audio': audio_mix.mix(sys.argv[2], TOTAL, P.voice, ticks, dings); sys.exit()
    if cmd == 'apercu':
        dst = os.path.join(CFG.WORK, 'v2', 'j5'); os.makedirs(dst, exist_ok=True)
        pts = [('intro', 2.0)] + [(f'{e[2]}{e[3]}', min(e[1] - 0.05, e[0] + 1.0)) for e in ev if e[2] in ('q', 'cd')]
        pts += [(f'rep{e[3]}', e[1] - 0.3) for e in ev if e[2] == 'rep'] + [('outro', ev[-2][0] + 1.5), ('bravo', TOTAL - 1.5)]
        for nom, t in pts: cv2.imwrite(f'{dst}/apercu_jeu_{nom}.jpg', frame(t))
        print(len(pts)); sys.exit()
    out = sys.argv[2]; a = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0; b = float(sys.argv[4]) if len(sys.argv) > 4 else TOTAL
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for k in range(int(round(a * FPS)), int(round(b * FPS))): ff.stdin.write(frame(k / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print(out)
