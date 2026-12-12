"""Planche des logos pour Ivan : grand rond + aperçu YouTube (mode clair / sombre, petites tailles)."""
import sys
from PIL import Image, ImageDraw, ImageFont
FR = '/root/.fonts/Fredoka-Bold.ttf'; DJ = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; DJB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def f(p, s): return ImageFont.truetype(p, s)
def rond(im, s):
    im = im.convert('RGBA').resize((s * 4, s * 4), Image.LANCZOS); m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).ellipse((0, 0, im.width - 1, im.height - 1), fill=255); out = Image.new('RGBA', im.size, (0, 0, 0, 0)); out.paste(im, (0, 0), m)
    return out.resize((s, s), Image.LANCZOS)
def planche(logos, noms, out, W=1200):
    rows = []
    for k, (lg, nom) in enumerate(zip(logos, noms)):
        im = Image.open(lg); row = Image.new('RGBA', (W, 560), (246, 246, 248, 255)); d = ImageDraw.Draw(row)
        d.text((40, 44), f'{k + 1}. {nom}', font=f(FR, 58), fill='#1B3A6B', anchor='lm')
        g = rond(im, 440); row.alpha_composite(g, (40, 96))
        # YouTube clair : page de la chaîne
        x0 = 520; d.rounded_rectangle((x0, 96, W - 40, 300), 24, fill='white', outline=(225, 225, 230), width=2)
        row.alpha_composite(rond(im, 140), (x0 + 24, 128))
        d.text((x0 + 186, 168), 'Chante et apprends', font=f(DJB, 30), fill='#0F0F0F', anchor='lm')
        d.text((x0 + 186, 206), 'avec Louloup', font=f(DJB, 30), fill='#0F0F0F', anchor='lm')
        d.text((x0 + 186, 248), '@ChanteavecLouloup', font=f(DJ, 24), fill='#606060', anchor='lm')
        # YouTube sombre : sous une vidéo (petit rond)
        d.rounded_rectangle((x0, 320, W - 40, 536), 24, fill='#0F0F0F')
        d.rounded_rectangle((x0 + 24, 344, x0 + 24 + 270, 344 + 152), 14, fill=(60, 60, 70))
        d.text((x0 + 24 + 135, 420), '▶', font=f(DJB, 46), fill=(200, 200, 210), anchor='mm')
        row.alpha_composite(rond(im, 56), (x0 + 314, 344))
        d.text((x0 + 384, 360), 'Sous la mer avec', font=f(DJB, 23), fill='white', anchor='lm')
        d.text((x0 + 384, 391), 'Louloup', font=f(DJB, 23), fill='white', anchor='lm')
        d.text((x0 + 384, 428), 'Chante et apprends…', font=f(DJ, 20), fill='#AAAAAA', anchor='lm')
        row.alpha_composite(rond(im, 32), (x0 + 314, 470)); d.text((x0 + 356, 486), '← tout petit', font=f(DJ, 21), fill='#AAAAAA', anchor='lm')
        rows.append(row)
    H = sum(r.height for r in rows) + 14 * (len(rows) - 1); im = Image.new('RGB', (W, H), 'white'); y = 0
    for r in rows: im.paste(r.convert('RGB'), (0, y)); y += r.height + 14
    im.save(out, quality=90)
if __name__ == '__main__':
    n = len(sys.argv) - 2; planche(sys.argv[2:], ['Appli', 'Autocollant', 'Coucou'][:n] if n == 3 else ['Appli', 'Autocollant'][:n], sys.argv[1])
