import sys, subprocess, numpy as np, cv2
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import config as CFG
from PIL import Image, ImageDraw
import quiz_gfx as G
from plan_lou import Plan
import audio_mix
import render_ombres as O
import render_shorts as S

W, H, FPS = 1080, 1920, 24
CD = 5
CX, CY, R = 540, 620, 360
def spot():
    im = S.BG.copy()
    yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt((xx - CX) ** 2 + (yy - CY) ** 2)
    a = np.clip((R + 40 - d) / 80, 0, 1) * 0.92
    layer = np.zeros((H, W, 4), np.uint8); layer[..., :3] = (225, 238, 255); layer[..., 3] = (a * 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(layer)); return im
SPOT = spot()
SC = 0.9   # ombres un peu plus petites qu'en 16:9

def build(pair):
    P = Plan(0.3); ev = []; ticks = []; dings = []
    P.talk('7_parle_ecoute', 55.22, 56.96); P.talk('5_chante', 57.17, 59.42)   # C'est l'heure du jeu… / Regarde bien l'ombre…
    ev.append((0, P.t, 'hook', None))
    for i in pair:
        n, name, qv, av = O.ROUNDS[i]
        q0 = P.t; vs, ve = P.talk('7_parle_ecoute', *qv)
        c0 = ve + 0.2; rv = c0 + CD; P.countdown(rv)
        ticks += [c0 + s for s in range(CD)]; dings.append(rv)
        P.talk('5_chante', *av)
        ev += [(q0, c0, 'q', i), (c0, rv, 'cd', i), (rv, P.t, 'rep', i)]
    e0 = P.t; P.talk('5_chante', 98.10, 99.40); ev.append((e0, P.t, 'end', None))   # À très bientôt avec Loulou !
    b0 = P.t; P.idle('4_applaudit_saute', 2.6, 2, 64); ev.append((b0, P.t, 'bravo', None))
    total = P.t
    ev = [(e[0], ev[k + 1][0] if k + 1 < len(ev) else total + 1, e[2], e[3]) for k, e in enumerate(ev)]
    return P, ev, ticks, dings, total

def make_frame(P, ev):
    def frame(tt):
        e = next((x for x in ev if x[0] <= tt < x[1]), ev[-1]); kind, i = e[2], e[3]; lt = tt - e[0]
        im = SPOT.copy() if kind in ('hook', 'q', 'cd', 'rep') else S.BG.copy()
        d = ImageDraw.Draw(im)
        G.txt(d, (W // 2, 140), 'Qui se cache ?', 100)
        sc = min(1, 0.3 + lt / 0.4) + (0.05 * np.sin(lt * 5) if lt > 0.4 else 0)
        if kind == 'hook':
            G.txt(d, (CX, CY - 60), 'Regarde', int(110 * sc), sw=max(2, int(10 * sc)))
            G.txt(d, (CX, CY + 70), "bien l'ombre !", int(110 * sc), sw=max(2, int(10 * sc)))
        if kind in ('q', 'cd', 'rep'):
            n = O.ROUNDS[i][0]
            if kind == 'rep':
                a = min(1, lt / 0.4); k = SC * (1 + 0.08 * np.sin(min(lt, 0.5) / 0.5 * np.pi))
                O.paste_c(im, Image.blend(O.SIL[n], O.COL[n], a) if a < 1 else O.COL[n], CX, CY, k)
                G.txt(d, (W // 2, 1040), O.ROUNDS[i][1], 84)
            else:
                O.paste_c(im, O.SIL[n], CX, CY, SC * (1 + 0.03 * np.sin(tt * 3)))
            if kind == 'cd':
                y = 1040; d.ellipse((W // 2 - 66, y - 66, W // 2 + 66, y + 66), fill='white', outline='#1B3A6B', width=8)
                G.txt(d, (W // 2, y), str(CD - int(lt)), 90, fill='#E8413C', sw=0)
        if kind in ('end', 'bravo'): G.txt(d, (W // 2, 700), 'À très bientôt !', int(100 * sc), sw=max(2, int(10 * sc)))
        L = P.rgba(tt, h=950, mirror=False)
        im.alpha_composite(L, ((W - L.width) // 2, H - 950 + 60))
        out = cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR)
        if tt < 0.3: out = (out * (tt / 0.3)).astype(np.uint8)
        return out
    return frame

PAIRS = [(0, 1), (2, 3), (4, 5), (6, 7)]
if __name__ == '__main__':
    k = int(sys.argv[1]); P, ev, ticks, dings, total = build(PAIRS[k])
    out = f'{CFG.WORK}/short_ombres_{k + 1}.mp4'
    audio_mix.mix(f'{CFG.WORK}/so{k}.wav', total, P.voice, ticks, dings, fade_in=0.3, fade_out=1.0)
    fr = make_frame(P, ev)
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', f'{CFG.WORK}/so{k}.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '192k', '-shortest', out], stdin=subprocess.PIPE)
    for n in range(int(total * FPS)): ff.stdin.write(fr(n / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print(out, round(total, 1))
