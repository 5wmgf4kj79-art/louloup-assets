import sys, os, json, numpy as np
sys.path.insert(0, '/home/user/louloup-assets/outils/differences')
from gfx import *
import jeux
# Usage : python3 miniature.py <n° du jeu dans le plan (0…)> [plan.json] [sortie.jpg]
PLAN = sys.argv[2] if len(sys.argv) > 2 else '/home/user/louloup-assets/comptines/3-differences/plan_video_01.json'
OUT = sys.argv[3] if len(sys.argv) > 3 else None
G = json.load(open(PLAN))
idx = int(sys.argv[1]); g = G[idx]
sa, sb, circ = jeux.render_game(g)
W, H = 1920, 1080
im = rays_bg(c1=(255, 200, 60), c2=(255, 170, 30))
pw, ph = 880, 495
pa, pb = panel(sa, pw, ph), panel(sb, pw, ph)
y = 255
im.alpha_composite(pa, (40, y)); im.alpha_composite(pb, (W - 40 - pb.width, y))
d = ImageDraw.Draw(im)
# un cercle rouge sur une différence (image de droite) pour donner envie
sc = pw / 1600; b = circ[0]; circle(d, b, sc, (W - 40 - pb.width + 12, y + 12), width=12)
txt(d, (W // 2, 120), 'Trouve les 3 différences !', 128, fill='white', sw=12)
d.text((W // 2, 120), 'Trouve les 3 différences !', font=font(128), fill=JAUNE, anchor='mm', stroke_width=12, stroke_fill=BLEU)
# badge : environ 18 min depuis la règle 42
d.rounded_rectangle((W - 420, H - 220, W - 60, H - 70), 50, fill=ROUGE, outline='white', width=8)
d.text((W - 240, H - 145), os.environ.get('DIFF_MIN', '18') + ' MIN', font=font(96), fill='white', anchor='mm')
# texte bas
d.text((W // 2 + 60, H - 140), f'{len(G)} jeux !', font=font(110), fill='white', anchor='mm', stroke_width=12, stroke_fill=BLEU)
# Louloup dans la tenue de la semaine (DIFF_THEME=noel ; Ivan, 15 déc.)
L = cut_green(f"/home/user/louloup-assets/comptines/{os.environ.get('DIFF_THEME', 'sous-la-mer')}/depot/louloup.png")
L = L.crop(L.getbbox()); s = 470 / L.height; L = L.resize((int(L.width * s), 470), Image.LANCZOS)
im.alpha_composite(L, (60, H - 470 + 10))
if OUT is None: os.makedirs('/tmp/claude-0/mini', exist_ok=True); OUT = f'/tmp/claude-0/mini/mini_{idx}.jpg'
im.convert('RGB').save(OUT, quality=92); print(OUT)
