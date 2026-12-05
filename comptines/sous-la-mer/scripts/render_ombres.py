import sys, subprocess, numpy as np, cv2
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import config as CFG
from PIL import Image, ImageDraw, ImageFilter
import quiz_gfx as G
from plan_lou import Plan
import audio_mix

W, H, FPS = 1920, 1080, 24
CD = 5
ROUNDS = [('4_crabe', 'Le crabe !', (51.15, 52.90), (52.95, 55.15)),
          ('3_baleine', 'La baleine !', (55.20, 56.70), (56.75, 59.35)),
          ('1_poisson_clown', 'Le poisson-clown !', (59.45, 60.60), (60.65, 63.10)),
          ('2_pieuvre', 'La pieuvre !', (63.20, 65.60), (65.65, 67.90)),
          ('7_etoile_de_mer', "L'étoile de mer !", (67.95, 69.00), (69.05, 71.85)),
          ('5_tortue', 'La tortue !', (71.90, 72.70), (72.75, 75.10)),
          ('6_meduse', 'La méduse !', (75.15, 76.80), (76.85, 79.25)),
          ('8_dauphin', 'Le dauphin !', (79.35, 81.45), (81.55, 83.48))]
CUT = {n: Image.open(f'{CFG.CUT}/{n}.png') for n, *_ in ROUNDS}
def fit(im, box):
    s = min(box / im.width, box / im.height); return im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
SIL = {}; COL = {}
for n, im in CUT.items():
    c = fit(im, 600); COL[n] = c
    s = Image.new('RGBA', c.size, (27, 36, 80, 255)); al = c.getchannel('A').filter(ImageFilter.GaussianBlur(2.5)).point(lambda v: 0 if v < 60 else (255 if v > 190 else int((v - 60) * 255 / 130))); s.putalpha(al); SIL[n] = s
    c.putalpha(al); COL[n] = c
CX, CY, R = 1200, 540, 360
def spot():
    im = G.BG.copy()
    yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt((xx - CX) ** 2 + (yy - CY) ** 2)
    a = np.clip((R + 40 - d) / 80, 0, 1) * 0.92
    layer = np.zeros((H, W, 4), np.uint8); layer[..., :3] = (225, 238, 255); layer[..., 3] = (a * 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(layer)); return im
SPOT = spot()

# ---------------- plan
P = Plan(0.6)
ev = []; ticks = []; dings = []
P.talk('5_chante', 45.75, 48.65); P.talk('7_parle_ecoute', 48.70, 51.05)   # Coucou… Qui se cache ? / Regarde bien l'ombre…
ev.append((0, P.t, 'intro', None))
for i, (n, name, qv, av) in enumerate(ROUNDS):
    q0 = P.t
    vs, ve = P.talk('7_parle_ecoute', *qv)
    c0 = ve + 0.2; reveal = c0 + CD
    P.countdown(reveal)
    ticks += [c0 + s for s in range(CD)]; dings.append(reveal)
    P.talk('5_chante', *av)
    ev += [(q0, c0, 'q', i), (c0, reveal, 'cd', i), (reveal, P.t, 'rep', i)]
o0 = P.t
P.talk('7_parle_ecoute', 83.50, 85.70); P.talk('5_chante', 85.72, 89.30)   # Bravo… / champion de la mer ! À très bientôt avec Loulou !
ev.append((o0, P.t, 'outro', None))
b0 = P.t; P.idle('4_applaudit_saute', 118 / 24); ev.append((b0, P.t, 'bravo', None))
TOTAL = P.t + 0.4
ev = [(e[0], ev[k + 1][0] if k + 1 < len(ev) else TOTAL + 1, e[2], e[3]) for k, e in enumerate(ev)]

def paste_c(im, obj, cx, cy, sc=1.0):
    if sc != 1.0: obj = obj.resize((max(1, int(obj.width * sc)), max(1, int(obj.height * sc))), Image.LANCZOS)
    im.alpha_composite(obj, (int(cx - obj.width / 2), int(cy - obj.height / 2)))

def frame(tt):
    e = next((x for x in ev if x[0] <= tt < x[1]), ev[-1]); kind, i = e[2], e[3]; lt = tt - e[0]
    im = SPOT.copy() if kind in ('intro', 'q', 'cd', 'rep') else G.BG.copy()
    d = ImageDraw.Draw(im)
    if kind == 'intro':
        sc = min(1, 0.3 + lt / 0.5) + (0.06 * np.sin(lt * 4) if lt > 0.5 else 0)
        G.txt(d, (CX, CY - 40), 'Qui se', int(150 * sc), sw=max(2, int(12 * sc)))
        G.txt(d, (CX, CY + 120), 'cache ?', int(150 * sc), sw=max(2, int(12 * sc)))
    elif kind in ('q', 'cd', 'rep'):
        G.txt(d, (CX, 90), 'Qui se cache ?', 86)
    if kind in ('q', 'cd', 'rep'):
        n = ROUNDS[i][0]
        if kind == 'rep':
            a = min(1, lt / 0.4); sc = 1 + 0.08 * np.sin(min(lt, 0.5) / 0.5 * np.pi)
            paste_c(im, Image.blend(SIL[n], COL[n], a) if a < 1 else COL[n], CX, CY, sc)
            G.txt(d, (CX, 985), ROUNDS[i][1], 84)
        else:
            sc = 1 + 0.03 * np.sin(tt * 3)
            paste_c(im, SIL[n], CX, CY, sc)
        if kind == 'cd':
            num = CD - int(lt); y = 985
            d.ellipse((CX - 66, y - 66, CX + 66, y + 66), fill='white', outline='#1B3A6B', width=8)
            G.txt(d, (CX, y), str(num), 90, fill='#E8413C', sw=0)
    if kind in ('outro', 'bravo'):
        names = [r[0] for r in ROUNDS]
        for k, n in enumerate(names):
            c = fit(CUT[n], 240); x = 760 + (k % 4) * 300; y = 420 + (k // 4) * 300
            bob = 10 * np.sin(tt * 3 + k)
            paste_c(im, c, x, y + bob)
        if kind == 'bravo':
            sc = min(1, 0.3 + lt / 0.4)
            G.txt(d, (1210, 150), 'Bravo ! À bientôt !', int(100 * sc), sw=max(2, int(10 * sc)))
    im.alpha_composite(P.rgba(tt), (G.LX, G.LY))
    out = cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR)
    if tt < 0.5: out = (out * (tt / 0.5)).astype(np.uint8)
    return out

if __name__ == '__main__':
    if sys.argv[1] == 'audio':
        audio_mix.mix(sys.argv[2], TOTAL, P.voice, ticks, dings); sys.exit()
    if sys.argv[1] == 'info':
        print('TOTAL', TOTAL); [print(e) for e in ev[:6]]; sys.exit()
    out = sys.argv[1]; s = float(sys.argv[2]); e = float(sys.argv[3]) if len(sys.argv) > 3 else TOTAL
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for k in range(int(round(s * FPS)), int(round(e * FPS))): ff.stdin.write(frame(k / FPS).tobytes())
    ff.stdin.close(); ff.wait()
