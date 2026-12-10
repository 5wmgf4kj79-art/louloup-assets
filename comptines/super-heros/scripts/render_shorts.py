import sys, subprocess, numpy as np, cv2
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import config as CFG
from PIL import Image, ImageDraw, ImageFilter
import quiz_gfx as G
from plan_lou import Plan
import audio_mix
from render_quiz import QS

W, H, FPS = 1080, 1920, 24
CD = 5
d0 = Image.open(CFG.DECOR_FOND).convert('RGB')
d0 = d0.resize((int(d0.width * H / d0.height), H), Image.LANCZOS)
x0 = (d0.width - W) // 2 + 150
BG = d0.crop((x0, 0, x0 + W, H)).filter(ImageFilter.GaussianBlur(6))
BG = Image.blend(BG, Image.new('RGB', BG.size, (10, 20, 60)), 0.3).convert('RGBA')
QV = {i: q[5] for i, q in enumerate(QS)}; QV[7] = (43.12, 44.52)   # sans « Et la dernière question »

def wrap(s, maxw, size):
    """Coupe la question en lignes équilibrées ; « ? » et « » » restent collés au mot."""
    f = G.font(size)
    s = s.replace(' ?', '\u00a0?').replace(' !', '\u00a0!').replace('« ', '«\u00a0').replace(' »', '\u00a0»')
    words = s.split(' ')
    if f.getlength(s) <= maxw or len(words) < 2: return [s]
    k = min(range(1, len(words)), key=lambda k: max(f.getlength(' '.join(words[:k])), f.getlength(' '.join(words[k:]))))
    return [' '.join(words[:k]), ' '.join(words[k:])]

def build(pair):
    P = Plan(0.3); ev = []; ticks = []; dings = []
    P.talk('7_parle_ecoute', 7.62, 10.50)   # C'est l'heure du quiz ! Ouvre grand tes oreilles !
    ev.append((0, P.t, 'hook', None))
    for i in pair:
        q0 = P.t; vs, ve = P.talk('7_parle_ecoute', *QV[i])
        c0 = ve + 0.2; rv = c0 + CD; P.countdown(rv)
        ticks += [c0 + s for s in range(CD)]; dings.append(rv)
        P.talk('5_chante', *QS[i][6])
        ev += [(q0, c0, 'q', i), (c0, rv, 'cd', i), (rv, P.t, 'rep', i)]
    e0 = P.t; P.talk('5_chante', 52.98, 53.80); ev.append((e0, P.t, 'end', None))   # À très bientôt !
    b0 = P.t; P.idle('4_applaudit_saute', 2.6, 2, 64); ev.append((b0, P.t, 'bravo', None))
    total = P.t
    ev = [(e[0], ev[k + 1][0] if k + 1 < len(ev) else total + 1, e[2], e[3]) for k, e in enumerate(ev)]
    return P, ev, ticks, dings, total

cache = {}
def screen(kind, i, cnt=None):
    key = (kind, i, cnt)
    if key in cache: return cache[key]
    im = BG.copy(); d = ImageDraw.Draw(im)
    G.txt(d, (W // 2, 140), 'Le quiz de Louloup', 92)
    if i is not None:
        q, ch, mode, cen, good, _, _ = QS[i]
        for k, ln in enumerate(wrap(q, 980, 76)): G.txt(d, (W // 2, 290 + k * 90), ln, 76, fill='white')
        states = (None, None)
        if kind == 'rep': states = tuple('ok' if k == good else 'no' for k in range(2))
        xs = [285, 795]
        if mode == 'img':
            for k, c in enumerate(ch):
                cd = G.mark(G.card_img(c, 460, 259), states[k]); im.alpha_composite(cd, (xs[k] - cd.width // 2, 660 - cd.height // 2))
        else:
            c = G.card_img(cen, 520, 292); im.alpha_composite(c, (W // 2 - c.width // 2, 570 - c.height // 2))
            for k, c in enumerate(ch):
                cd = G.mark(G.card_word(c, 470, 160), states[k]); im.alpha_composite(cd, (xs[k] - cd.width // 2, 860 - cd.height // 2))
        if cnt is not None:
            y = 1040; d.ellipse((W // 2 - 66, y - 66, W // 2 + 66, y + 66), fill='white', outline='#1B3A6B', width=8)
            G.txt(d, (W // 2, y), str(cnt), 90, fill='#E8413C', sw=0)
    cache[key] = im; return im

def make_frame(P, ev):
    def frame(tt):
        e = next((x for x in ev if x[0] <= tt < x[1]), ev[-1]); kind, i = e[2], e[3]; lt = tt - e[0]
        if kind == 'cd': im = screen('cd', i, CD - int(lt)).copy()
        elif kind in ('q', 'rep'): im = screen(kind, i).copy()
        else: im = screen('vide', None).copy()
        d = ImageDraw.Draw(im)
        sc = min(1, 0.3 + lt / 0.4) + (0.05 * np.sin(lt * 5) if lt > 0.4 else 0)
        if kind == 'hook':
            G.txt(d, (W // 2, 560), "C'est l'heure", int(110 * sc), sw=max(2, int(10 * sc)))
            G.txt(d, (W // 2, 690), 'du quiz !', int(110 * sc), sw=max(2, int(10 * sc)))
            if lt > 1.3: G.txt(d, (W // 2, 850), 'Ouvre grand tes oreilles !', 64, fill='white')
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
    out = f'{CFG.WORK}/short_quiz_{k + 1}.mp4'
    audio_mix.mix(f'{CFG.WORK}/sh{k}.wav', total, P.voice, ticks, dings, fade_in=0.3, fade_out=1.0)
    fr = make_frame(P, ev)
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', f'{CFG.WORK}/sh{k}.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '192k', '-shortest', out], stdin=subprocess.PIPE)
    for n in range(int(total * FPS)): ff.stdin.write(fr(n / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print(out, round(total, 1))
