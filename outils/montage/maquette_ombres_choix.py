import sys, numpy as np, cv2
sys.path.insert(0, '/home/user/louloup-assets/outils/differences')
from gfx import *
import jeux
S = sys.argv[1]; W, H = 1080, 1920
P = jeux.perso('sous-la-mer')
def sil(im):
    a = np.asarray(im); out = np.zeros_like(a); out[..., :3] = (27, 36, 80); out[..., 3] = a[..., 3]; return Image.fromarray(out)
def fit(im, w, h):
    s = min(w / im.width, h / im.height); return im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
def lou(clip, i, h):
    cap = cv2.VideoCapture(f'/home/user/louloup-assets/comptines/sous-la-mer/anim/louloup/{clip}.mp4'); cap.set(1, i); ok, f = cap.read(); f = f.astype(np.int16)
    b, g, r = f[..., 0], f[..., 1], f[..., 2]; key = (g > 150) & (g > r + 60) & (g > b + 60); f[..., 1] = np.minimum(g, np.maximum(r, b) + 8)
    a = cv2.GaussianBlur(cv2.erode(np.where(key, 0, 255).astype(np.uint8), np.ones((3, 3), np.uint8)), (3, 3), 0)
    im = Image.fromarray(np.dstack([cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_BGR2RGB), a])); return im.resize((int(640 * h / 368), h), Image.LANCZOS)
def screen(reveal):
    im = rays_bg(W=W, H=H); d = ImageDraw.Draw(im)
    txt(d, (W // 2, 130), 'Qui se cache ?', 104)
    # rond de lumière + ombre (ou personnage en couleur)
    cx, cy, R = W // 2, 560, 330
    yy, xx = np.mgrid[0:H, 0:W]; dd = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    lay = np.zeros((H, W, 4), np.uint8); lay[..., :3] = (230, 240, 255); lay[..., 3] = (np.clip((R + 30 - dd) / 60, 0, 1) * 235).astype(np.uint8)
    im.alpha_composite(Image.fromarray(lay))
    good = 'tortue'; obj = fit(P[good]['img'], 480, 420)
    o = obj if reveal else sil(obj); im.alpha_composite(o, (cx - o.width // 2, cy - o.height // 2))
    # 3 cartes-réponses en couleur
    names = ['crabe', 'tortue', 'pieuvre']; cw, ch = 310, 290; xs = [190, 540, 890]; y = 1175
    for k, n in enumerate(names):
        card = Image.new('RGBA', (cw, ch), (0, 0, 0, 0)); dc = ImageDraw.Draw(card)
        dc.rounded_rectangle((0, 0, cw - 1, ch - 1), 40, fill='white', outline=BLEU, width=6)
        p = fit(P[n]['img'], cw - 50, ch - 50); card.alpha_composite(p, ((cw - p.width) // 2, (ch - p.height) // 2))
        if reveal:
            if n == good:
                g = Image.new('RGBA', card.size, (0, 0, 0, 0)); dg = ImageDraw.Draw(g); dg.rounded_rectangle((0, 0, cw - 1, ch - 1), 40, outline='#3CC85A', width=16)
                dg.ellipse((cw - 88, -8, cw + 8, 88), fill='#3CC85A', outline='white', width=6); dg.line([(cw - 64, 42), (cw - 46, 60), (cw - 14, 22)], fill='white', width=13, joint='curve')
                card.alpha_composite(g); card = card.resize((int(cw * 1.08), int(ch * 1.08)), Image.LANCZOS)
            else:
                a = card.getchannel('A'); card = Image.eval(card.convert('RGB'), lambda v: int(v * 0.4)).convert('RGBA'); card.putalpha(a)
        im.alpha_composite(card, (xs[k] - card.width // 2, y - card.height // 2))
    if reveal: txt(d, (W // 2, 920), 'La tortue !', 96)
    else:
        d.ellipse((W // 2 - 70, 920 - 70, W // 2 + 70, 920 + 70), fill='white', outline=BLEU, width=8); d.text((W // 2, 920), '3', font=font(96), fill=ROUGE, anchor='mm')
    L = lou('4_applaudit_saute' if reveal else '3_reflechit_pouce', 60 if reveal else 40, 640)
    im.alpha_composite(L, ((W - L.width) // 2, H - 640 + 40))
    return im.convert('RGB')
screen(False).save(f'{S}/ombres_1_question.jpg', quality=92); screen(True).save(f'{S}/ombres_2_reponse.jpg', quality=92)
