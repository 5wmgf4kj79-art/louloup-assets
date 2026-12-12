import sys, cv2, numpy as np
from gfx import *
S = sys.argv[1]; D = '/home/user/louloup-assets/comptines/sous-la-mer/'
P = lambda n: Image.open(f'{S}/{n}.png').convert('RGBA')
decor = Image.open(D + 'depot/decor_chanson.png')
A = [dict(img=P('3_baleine'), x=330, y=650, h=430), dict(img=P('5_tortue'), x=760, y=330, h=190),
     dict(img=P('1_poisson_clown'), x=1260, y=330, h=190), dict(img=P('2_pieuvre'), x=820, y=760, h=330),
     dict(img=P('4_crabe'), x=1260, y=860, h=230), dict(img=P('7_etoile_de_mer'), x=470, y=870, h=170)]
import copy
B = copy.deepcopy(A)
B[5]['hidden'] = True; B[2]['hue'] = 200; B[4]['h'] = 330
diffs = [5, 2, 4]
sa, ba = render_scene(decor, A); sb, bb = render_scene(decor, B)
def lou(clip, i, h=430):
    cap = cv2.VideoCapture(f'{D}anim/louloup/{clip}.mp4'); cap.set(cv2.CAP_PROP_POS_FRAMES, i); ok, f = cap.read(); f = f.astype(int)
    b, g, r = f[..., 0], f[..., 1], f[..., 2]; key = (g > 150) & (g > r + 60) & (g > b + 60)
    spill = (g > r) & (g > b) & ~key; f[..., 1] = np.where(spill, np.maximum(r, b), g)
    im = Image.fromarray(cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_BGR2RGB)).convert('RGBA'); im.putalpha(Image.fromarray(cv2.GaussianBlur(np.where(key, 0, 255).astype(np.uint8), (3, 3), 0)))
    return im.resize((int(640 * h / 368), h), Image.LANCZOS)
PW, PH = 900, 506; XS = [24, 996]; Y0 = 165
def screen(reveal, count, found, lclip, li):
    im = rays_bg(); d = ImageDraw.Draw(im)
    txt(d, (960, 85), 'Trouve les 3 différences !', 84)
    for k, sc in enumerate([sa, sb]):
        im.alpha_composite(panel(sc, PW, PH), (XS[k], Y0))
    if reveal:
        sc = PW / 1600
        for k in range(2):
            lay = Image.new('RGBA', (PW, PH), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
            for j in diffs[:found]:
                u = (min(ba[j][0], bb[j][0]), min(ba[j][1], bb[j][1]), max(ba[j][2], bb[j][2]), max(ba[j][3], bb[j][3]))
                circle(dl, u, sc, (0, 0), pad=10)
            m = Image.new('L', (PW, PH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, PW - 1, PH - 1), 34, fill=255)
            lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.getchannel('A')), np.asarray(m))))
            im.alpha_composite(lay, (XS[k] + 12, Y0 + 12))
    im.alpha_composite(lou(lclip, li, 460), (-150, 1080 - 460 + 40))
    if count is not None:
        d.ellipse((960 - 80, 880 - 80, 960 + 80, 880 + 80), fill='white', outline=BLEU, width=9); txt(d, (960, 880), str(count), 110, fill=ROUGE, sw=0)
    for j in range(3):                                   # 3 ronds à remplir
        cx = 1500 + j * 130; cy = 880
        d.ellipse((cx - 50, cy - 50, cx + 50, cy + 50), fill=ROUGE if j < found else 'white', outline=BLEU, width=8)
        if j < found: d.line([(cx - 24, cy + 2), (cx - 6, cy + 22), (cx + 26, cy - 20)], fill='white', width=13, joint='curve')
    return im.convert('RGB')
screen(False, 12, 0, '3_reflechit_pouce', 40).save(f'{S}/maquette_1_recherche.jpg', quality=92)
screen(True, None, 3, '4_applaudit_saute', 60).save(f'{S}/maquette_2_reponses.jpg', quality=92)
