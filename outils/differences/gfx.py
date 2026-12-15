"""Jeu des 3 différences : détourage, scènes, écran 1920x1080."""
import os, colorsys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FONT = os.path.expanduser('~/.fonts/Fredoka-Bold.ttf')
BLEU, JAUNE, ROUGE = '#1B3A6B', '#FFD23F', '#E8413C'
def font(s): return ImageFont.truetype(FONT, s)
def txt(d, xy, s, size, fill=JAUNE, anchor='mm', sw=9):
    d.text(xy, s, font=font(size), fill=fill, stroke_width=sw, stroke_fill=BLEU, anchor=anchor)

def cut_green(path):
    """Personnage sur fond vert -> RGBA recadré (méthode validée quiz_gfx)."""
    f = cv2.imread(path).astype(int); b, g, r = f[..., 0], f[..., 1], f[..., 2]
    if r[2, 2] > 150 and b[2, 2] > 150 and g[2, 2] < 100:      # fond magenta (personnage vert)
        key = (r > 120) & (b > 120) & (g < r - 50) & (g < b - 50)
        spill = (r > g) & (b > g) & ~key & (np.minimum(r, b) > g + 30)
        m = np.minimum(r, b); f[..., 2] = np.where(spill, np.minimum(r, g + 20), r); f[..., 0] = np.where(spill, np.minimum(b, g + 20), b)
    else:
        key = (g > 120) & (g > r + 50) & (g > b + 50)
        spill = (g > r) & (g > b) & ~key; f[..., 1] = np.where(spill, np.maximum(r, b), g)
    a = np.where(key, 0, 255).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(a)       # garder le gros morceau
    if n > 1:
        big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); keep = st[:, cv2.CC_STAT_AREA] > st[big, cv2.CC_STAT_AREA] * 0.02
        keep[0] = False; a = np.where(keep[lab], 255, 0).astype(np.uint8)
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (3, 3), 0)
    im = Image.fromarray(cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_BGR2RGB)).convert('RGBA'); im.putalpha(Image.fromarray(a))
    return im.crop(im.getbbox())

def hue_shift(im, deg):
    a = np.asarray(im).astype(np.float32) / 255; rgb = a[..., :3]
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV); hsv[..., 0] = (hsv[..., 0] + deg) % 360
    out = np.concatenate([cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB), a[..., 3:]], -1)
    return Image.fromarray((out * 255).clip(0, 255).astype(np.uint8), 'RGBA')

def render_scene(decor, items, W=1600, H=900, shadow=True):
    """items: liste de dict(img, x, y (centre bas), h, flip, hue, hidden). Retourne image + boîtes."""
    sc = decor.convert('RGBA').resize((W, H), Image.LANCZOS); boxes = []
    for it in items:
        im = it['img']
        if it.get('hue'): im = hue_shift(im, it['hue'])
        if it.get('flip'): im = im.transpose(Image.FLIP_LEFT_RIGHT)
        h = int(it['h']); w = int(im.width * h / im.height); im = im.resize((w, h), Image.LANCZOS)
        if it.get('rot'): im = im.rotate(it['rot'], resample=Image.BICUBIC, expand=True)      # penché (15 déc.)
        w2, h2 = im.size; lift = int(it.get('lift') or 0)                                      # saute (15 déc.)
        x, y = int(it['x'] - w2 / 2), int(it['y'] - h2 - lift)
        boxes.append((x, y, x + w2, y + h2))
        if not it.get('hidden'):
            if it.get('shadow', shadow):
              sh = Image.new('RGBA', (w, h // 6), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((w * .15, 0, w * .85, h // 6 - 1), fill=(0, 20, 50, 70))
              sc.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)), (int(it['x'] - w / 2), int(it['y']) - h // 12))
            sc.alpha_composite(im, (x, y))
    return sc, boxes

def rays_bg(c1=(110, 200, 250), c2=(70, 160, 235), W=1920, H=1080, n=20, rot=0):
    im = Image.new('RGB', (W, H), c1); d = ImageDraw.Draw(im); cx, cy = W / 2, H * 0.55; R = 2000
    for k in range(n):
        if k % 2: continue
        a0 = np.radians(rot + k * 360 / n); a1 = np.radians(rot + (k + 1) * 360 / n)
        d.polygon([(cx, cy), (cx + R * np.cos(a0), cy + R * np.sin(a0)), (cx + R * np.cos(a1), cy + R * np.sin(a1))], fill=c2)
    return im.convert('RGBA')

def panel(scene, w, h, border=12, radius=34):
    img = scene.resize((w, h), Image.LANCZOS); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=255)
    out = Image.new('RGBA', (w + 2 * border, h + 2 * border), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle((0, 0, out.width - 1, out.height - 1), radius + border, fill='white', outline=BLEU, width=5)
    out.paste(img, (border, border), m); return out

def circle(d, box, scale, off, pad=18, prog=1.0, width=11):
    x0, y0, x1, y1 = [v * scale for v in box]; cx, cy = off[0] + (x0 + x1) / 2, off[1] + (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2 + pad, (y1 - y0) / 2 + pad; r = max(rx, ry) * prog
    bb = (cx - r, cy - r, cx + r, cy + r)
    d.ellipse(bb, outline='white', width=width + 8); d.ellipse(bb, outline=ROUGE, width=width)
