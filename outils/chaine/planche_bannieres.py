"""Planche des bannières pour Ivan : vue ordinateur (bande 2560x423) + téléphone (appli YouTube, logo choisi) + télé.
Usage : python3 planche_bannieres.py sortie.jpg logo.png banniere_1.png banniere_2.png ..."""
import sys
from PIL import Image, ImageDraw, ImageFont
from planche_logos import rond, f, FR, DJ, DJB
NOMS = ['La bande', 'Les cartes', 'Le grand titre']

def ligne(k, ban, logo, W=1200):
    im = Image.open(ban).convert('RGB'); row = Image.new('RGB', (W, 820), (246, 246, 248)); d = ImageDraw.Draw(row)
    d.text((30, 40), f'{k + 1}. {NOMS[k] if k < len(NOMS) else ""}', font=f(FR, 54), fill='#1B3A6B', anchor='lm')
    # ordinateur : toute la largeur, hauteur 509-931
    d.text((30, 98), 'Ordinateur', font=f(DJB, 24), fill='#555', anchor='lm')
    bande = im.crop((0, 509, 2560, 931)).resize((W - 60, round((W - 60) * 422 / 2560)), Image.LANCZOS); row.paste(bande, (30, 116))
    y0 = 116 + bande.height + 24
    # téléphone : appli YouTube, page de la chaîne
    d.text((30, y0 + 10), 'Téléphone', font=f(DJB, 24), fill='#555', anchor='lm')
    px, py, pw = 30, y0 + 30, 560
    d.rounded_rectangle((px, py, px + pw, py + 290), 28, fill='white', outline=(30, 30, 30), width=6)
    tel = im.crop((507, 509, 2053, 931)).resize((pw - 24, round((pw - 24) * 422 / 1546)), Image.LANCZOS); row.paste(tel, (px + 12, py + 14))
    ty = py + 14 + tel.height + 14; lg = rond(Image.open(logo), 92); row.paste(lg, (px + 20, ty), lg)
    d.text((px + 128, ty + 22), 'Chante et apprends avec Louloup', font=f(DJB, 20), fill='#0F0F0F', anchor='lm')
    d.text((px + 128, ty + 56), '@ChanteavecLouloup', font=f(DJ, 18), fill='#606060', anchor='lm')
    # télé : tout
    tx = px + pw + 40; d.text((tx, y0 + 10), 'Télé', font=f(DJB, 24), fill='#555', anchor='lm')
    tv = im.resize((W - 30 - tx, round((W - 30 - tx) * 1440 / 2560)), Image.LANCZOS); row.paste(tv, (tx, py)); d.rectangle((tx, py, tx + tv.width, py + tv.height), outline=(30, 30, 30), width=3)
    return row.crop((0, 0, W, max(py + 290, py + tv.height) + 24))

if __name__ == '__main__':
    out, logo, bans = sys.argv[1], sys.argv[2], sys.argv[3:]
    rows = [ligne(k, b, logo) for k, b in enumerate(bans)]
    H = sum(r.height for r in rows) + 14 * (len(rows) - 1); im = Image.new('RGB', (rows[0].width, H), 'white'); y = 0
    for r in rows: im.paste(r, (0, y)); y += r.height + 14
    im.save(out, quality=90); print(out, im.size)
