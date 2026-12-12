"""Planche : pour chaque jeu, image A | image B avec les cercles de réponse et le nom des différences."""
import sys, json
sys.path.insert(0, '/home/user/louloup-assets/outils/differences')
import jeux
from PIL import Image, ImageDraw
plan, out = sys.argv[1], sys.argv[2]
G = json.load(open(plan)); S = 0.4; w, h = int(1600 * S), int(900 * S)
sheet = Image.new('RGB', (2 * w + 30, len(G) * (h + 40)), 'white'); d0 = ImageDraw.Draw(sheet)
for i, g in enumerate(G):
    sa, sb, circ = jeux.render_game(g)
    for k, sc in enumerate([sa, sb]):
        im = sc.convert('RGB').resize((w, h)); d = ImageDraw.Draw(im)
        for c in circ:
            x0, y0, x1, y1 = [v * S for v in c]; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; r = max(x1 - x0, y1 - y0) / 2 + 18 * S
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline='red', width=4)
        sheet.paste(im, (k * (w + 30), i * (h + 40) + 30))
    d0.text((5, i * (h + 40) + 8), f"{i+1} {g['monde']} {g['decor']} : " + ', '.join(dd['kind'] + ' ' + g['A'][dd['idx']]['name'] for dd in g['diffs']) + '   ' + str(jeux.controle(g) or 'OK'), fill='black')
sheet.save(out, quality=88)
