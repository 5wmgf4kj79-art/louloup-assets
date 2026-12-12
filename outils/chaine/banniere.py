"""Bannières YouTube 2560x1440 style « Autocollant » (logo 2, bouche fermée, choisi par Ivan le 5 déc.).
Louloup dans ses tenues (astronaute, plongeur, explorateur — JAMAIS professeur / micro), contour noir + ombre dure, fond jaune à pois.
Zone visible partout (téléphone) : x 507-2053, y 509-931 ; ordinateur : toute la largeur, y 509-931 ; télé : tout.
Usage : python3 banniere.py [1 2 3] -> comptines/chaine/bannieres/banniere_<n>.png"""
import os, sys, math, re
from PIL import Image
import logo as L, logo_vrai as LV
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', '..', 'comptines')
TEN = os.path.join(A, 'chaine', 'tenues'); OUT = os.path.join(A, 'chaine', 'bannieres')
TMP = os.environ.get('LOULOUP_TMP', '/tmp/louloup_bannieres'); os.makedirs(TMP, exist_ok=True); os.makedirs(OUT, exist_ok=True)
W, H = 2560, 1440; ZX0, ZX1, ZY0, ZY1 = 507, 2053, 509, 931
NOIR, JAUNE, ROUGE, BLEU, VERT, VIOLET, ORANGE, ROSE, TURQ, BLANC = ('#16141C', '#FFD23F', '#FF5A5F', '#4D96FF', '#3DD68C',
                                                                    '#9B5DE5', '#FF9F1C', '#FF8FAB', '#2EC4B6', '#FFFFFF')
TITAN_EM = {'L': .544, 'O': .756, 'U': .726, 'P': .707}

def fond():
    return f"""<defs><pattern id="pois" width="40" height="40" patternUnits="userSpaceOnUse"><circle cx="20" cy="20" r="5.5" fill="#1A1A1A" fill-opacity="0.10"/></pattern></defs>
<rect width="{W}" height="{H}" fill="{JAUNE}"/><rect width="{W}" height="{H}" fill="url(#pois)"/>"""

# ------------------------------------------------------------------ Louloup en autocollant
def sticker(nom, h, T=9, d=13, miroir=False):
    im = Image.open(os.path.join(TEN, nom + '.png'))
    if miroir: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    s = LV.contour(im, T, (22, 20, 28, 255), ombre=(d, d, (22, 20, 28, 255)))
    p = os.path.join(TMP, f's_{nom}{"_m" if miroir else ""}_{h}.png'); s.save(p)
    return p, s.width, s.height, T + d + 4

def louloup(nom, h, cx, bas, rot=0, miroir=False, clip=None):
    """Louloup (corps h px) posé pieds en (cx, bas), tourné de rot° autour du centre du corps."""
    p, sw, sh, pad = sticker(nom, h, miroir=miroir); bw, bh = sw - 2 * pad, sh - 2 * pad
    c = f' clip-path="url(#{clip})"' if clip else ''
    return f'<g{c}><g transform="rotate({rot} {cx} {bas - bh / 2:.0f})">{LV.img(p, round(cx - pad - bw / 2), round(bas - pad - bh), sw, sh)}</g></g>'

# ------------------------------------------------------------------ étiquettes
def etiquette(x, y, texte, taille, fond=ROUGE, rot=0, coul=BLANC, police='Titan', em=None, padx=None, h=None, trait=None, ombre=None, rx=None, contour_txt=True):
    em = em or len(texte) * 0.62; tw = em * taille; padx = taille * 0.5 if padx is None else padx
    w = tw + 2 * padx; h = h or taille * 1.25; trait = trait or max(6, taille * 0.09); ombre = ombre if ombre is not None else max(8, taille * 0.11)
    rx = h * 0.28 if rx is None else rx
    st = f' stroke="{NOIR}" stroke-width="{trait:.1f}" paint-order="stroke" stroke-linejoin="round"' if contour_txt else ''
    return (f'<g transform="translate({x} {y}) rotate({rot})">'
            f'<rect x="{-w / 2 + ombre:.1f}" y="{-h / 2 + ombre:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx:.1f}" fill="{NOIR}"/>'
            f'<rect x="{-w / 2:.1f}" y="{-h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx:.1f}" fill="{fond}" stroke="{NOIR}" stroke-width="{trait:.1f}"/>'
            f'<text x="0" y="{taille * 0.355:.1f}" text-anchor="middle" font-family="{police}" font-size="{taille}" textLength="{tw:.1f}" lengthAdjust="spacingAndGlyphs" fill="{coul}"{st}>{texte}</text></g>')

# ------------------------------------------------------------------ petits autocollants vectoriels (~100 px, centrés sur 0,0)
def _etoile(R=50, r=22, n=5):
    return ' '.join(f'{(R if i % 2 == 0 else r) * math.cos(math.radians(-90 + i * 180 / n)):.1f},{(R if i % 2 == 0 else r) * math.sin(math.radians(-90 + i * 180 / n)):.1f}' for i in range(2 * n))

def _rafale(R=60, r=50, n=16):
    return ' '.join(f'{(R if i % 2 == 0 else r) * math.cos(math.radians(i * 180 / n)):.1f},{(R if i % 2 == 0 else r) * math.sin(math.radians(i * 180 / n)):.1f}' for i in range(2 * n))

ICONES = {  # nom -> (couches [[(forme, couleur)…]…], détails dessinés par-dessus)
    'etoile': ([[(f'<polygon points="{_etoile()}" {{a}}/>', BLANC)]], ''),
    'etoile_r': ([[(f'<polygon points="{_etoile()}" {{a}}/>', ROUGE)]], ''),
    'eclat': ([[('<path d="M0,-50 Q7,-7 50,0 Q7,7 0,50 Q-7,7 -50,0 Q-7,-7 0,-50Z" {a}/>', BLANC)]], ''),
    'note': ([[('<ellipse cx="-24" cy="32" rx="17" ry="13" transform="rotate(-20 -24 32)" {a}/>', VIOLET),
               ('<ellipse cx="29" cy="19" rx="17" ry="13" transform="rotate(-20 29 19)" {a}/>', VIOLET),
               ('<rect x="-15" y="-33" width="10" height="64" {a}/>', VIOLET), ('<rect x="37" y="-47" width="10" height="64" {a}/>', VIOLET),
               ('<polygon points="-15,-33 47,-48 47,-29 -15,-14" {a}/>', VIOLET)]], ''),
    'planete': ([[('<path d="M-66,0 A66,21 0 1,0 66,0 A66,21 0 1,0 -66,0Z M-49,0 A49,11 0 1,0 49,0 A49,11 0 1,0 -49,0Z" fill-rule="evenodd" transform="rotate(-18)" {a}/>', ORANGE)],
                 [('<circle r="35" {a}/>', VIOLET)],
                 [('<path d="M-66,0 A66,21 0 0,0 66,0 L49,0 A49,11 0 0,1 -49,0Z" transform="rotate(-18)" {a}/>', ORANGE)]],
                '<circle cx="-12" cy="-14" r="6" fill="white" fill-opacity="0.55"/>'),
    'fusee': ([[('<path d="M-18,4 L-40,40 L-15,31Z" {a}/>', ROUGE), ('<path d="M18,4 L40,40 L15,31Z" {a}/>', ROUGE), ('<path d="M-11,30 Q0,74 11,30Z" {a}/>', ORANGE)],
               [('<path d="M0,-64 C27,-40 27,6 18,33 L-18,33 C-27,6 -27,-40 0,-64Z" {a}/>', BLANC)],
               [('<circle cx="0" cy="-14" r="12" {a}/>', BLEU)]], ''),
    'poisson': ([[('<path d="M26,0 L60,-28 L53,0 L60,28Z" {a}/>', ORANGE), ('<ellipse cx="-6" cy="0" rx="42" ry="28" {a}/>', ORANGE)]],
                '<path d="M-16,-26 Q-6,0 -16,26" stroke="white" stroke-width="11" fill="none"/>'
                '<circle cx="-30" cy="-7" r="6.5" fill="#16141C"/><circle cx="-28" cy="-9" r="2.2" fill="white"/>'),
    'bulle': ([[('<circle r="28" {a}/>', '#DDF5FF')]], '<path d="M-14,-9 A16,16 0 0,1 2,-17" stroke="white" stroke-width="6" fill="none" stroke-linecap="round"/>'),
    'feuille': ([[('<path d="M0,-60 C38,-36 38,32 0,60 C-38,32 -38,-36 0,-60Z" {a}/>', VERT)]],
                '<path d="M0,-46 L0,50 M0,-18 L16,-30 M0,-18 L-16,-30 M0,8 L18,-6 M0,8 L-18,-6 M0,32 L14,20 M0,32 L-14,20" stroke="#16141C" stroke-width="5" stroke-linecap="round" fill="none"/>'),
    'coeur': ([[('<path d="M0,40 C-62,2 -40,-50 0,-20 C40,-50 62,2 0,40Z" {a}/>', ROSE)]], ''),
}

def icone(nom, x, y, s=1.0, rot=0, d=10, sw=7, coul=None):
    couches, details = ICONES[nom]; e = sw / s
    def att(f, c, w): return f'fill="{c}"' + (f' stroke="{NOIR}" stroke-width="{w:.1f}" stroke-linejoin="round"' if w else '')
    ombre = ''.join(f.replace('{a}', att(f, NOIR, 2 * e)) for cou in couches for f, c in cou)
    corps = ''.join(''.join(f.replace('{a}', att(f, NOIR, 2 * e)) for f, c in cou) + ''.join(f.replace('{a}', att(f, coul or c, 0)) for f, c in cou) for cou in couches)
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})"><g transform="rotate({-rot}) translate({d / s:.1f} {d / s:.1f}) rotate({rot})">{ombre}</g>'
            f'{corps}{details}</g>')

def badge(x, y, r, haut, bas, fond=BLEU, rot=0):
    pts = _rafale(r, r * 0.86, 14)
    return (f'<g transform="translate({x} {y}) rotate({rot})"><polygon points="{pts}" fill="{NOIR}" transform="translate(13 13)"/>'
            f'<polygon points="{pts}" fill="{fond}" stroke="{NOIR}" stroke-width="10" stroke-linejoin="round"/>'
            f'<text x="0" y="{-r * 0.02:.0f}" text-anchor="middle" font-family="Titan" font-size="{r * 0.62:.0f}" fill="white" stroke="{NOIR}" stroke-width="10" paint-order="stroke">{haut}</text>'
            f'<text x="0" y="{r * 0.50:.0f}" text-anchor="middle" font-family="Titan" font-size="{r * 0.36:.0f}" fill="white" stroke="{NOIR}" stroke-width="8" paint-order="stroke">{bas}</text></g>')

def deco_cotes(gauche, droite, tele):
    """Petits autocollants sur les côtés (ordinateur) et au-dessus / en dessous (télé)."""
    return ''.join(icone(*a) for a in gauche + droite + tele)

DECO_G = [('planete', 290, 640, 1.55, -8), ('fusee', 120, 815, 1.05, 32), ('note', 430, 860, 0.8, 8), ('eclat', 95, 585, 0.5, 0), ('etoile', 450, 560, 0.55, 12)]
DECO_D = [('poisson', 2300, 640, 1.45, 6), ('bulle', 2135, 560, 0.62), ('bulle', 2480, 545, 0.45), ('bulle', 2150, 880, 0.5),
          ('feuille', 2470, 805, 1.05, 32), ('note', 2290, 860, 0.75, -10)]
DECO_TV = [('etoile', 180, 230, 0.9, -10), ('note', 640, 330, 1.0, 10), ('eclat', 1120, 170, 0.7), ('planete', 1620, 300, 1.1, 8), ('etoile_r', 2050, 190, 0.8, 14),
           ('coeur', 2420, 380, 0.8, -8), ('eclat', 2300, 1120, 0.6), ('feuille', 1880, 1250, 1.0, -25), ('bulle', 1380, 1180, 0.7), ('note', 900, 1260, 0.9, -6),
           ('etoile', 420, 1150, 0.75, 8), ('coeur', 120, 1330, 0.6, 10)]

def rendre(corps, n):
    tmp = os.path.join(TMP, f'banniere_{n}.png'); png = os.path.join(OUT, f'banniere_{n}.png')
    L.rendre(L.page(corps, W, H), tmp, W, H)
    Image.open(tmp).convert('RGB').save(png, optimize=True); return png

# ------------------------------------------------------------------ 1. « La bande » : les 3 Louloup ensemble derrière l'étiquette rouge (comme le logo)
def banniere_1():
    c = fond() + deco_cotes(DECO_G, DECO_D, DECO_TV)
    c += louloup('plongeur_saute', 530, 1282, 1058, rot=-1)
    c += louloup('astro_coucou', 505, 985, 1040, rot=-6)
    c += louloup('explo_applaudit', 515, 1585, 1050, rot=6, miroir=True)
    c += etiquette(1280, 838, 'LOULOUP', 124, ROUGE, rot=-1.5, em=4.759, padx=44, h=148, trait=12, ombre=15, rx=36)
    c += etiquette(683, 612, 'COMPTINES', 46, BLEU, rot=-5, em=6.007, padx=24, h=78, ombre=11)
    c += etiquette(664, 714, 'QUIZ', 46, VERT, rot=3, em=2.458, padx=26, h=78, ombre=11)
    c += etiquette(684, 816, 'JEUX', 46, VIOLET, rot=-3, em=2.467, padx=26, h=78, ombre=11)
    c += badge(1905, 690, 118, '2-6', 'ANS', ROSE, rot=8)
    c += icone('eclat', 1795, 840, 0.55) + icone('etoile', 2010, 860, 0.5, 10)
    return rendre(c, 1)

# ------------------------------------------------------------------ 2. « Les cartes » : une carte par aventure, Louloup sort de sa carte
def carte(cx, cy, w, h, rot, couleur, motif, nom_ll, hl, tag, miroir=False):
    x0, y0 = cx - w / 2, cy - h / 2
    s = f'<g transform="rotate({rot} {cx} {cy})">'
    s += f'<rect x="{x0 + 16}" y="{y0 + 16}" width="{w}" height="{h}" rx="30" fill="{NOIR}"/>'
    s += f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="30" fill="{couleur}" stroke="{NOIR}" stroke-width="11"/>'
    k = f'carte{int(cx)}'
    s += f'<defs><clipPath id="{k}"><rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="30"/></clipPath></defs>'
    s += f'<g clip-path="url(#{k})"><g transform="translate({x0} {y0})">{motif}</g></g>'
    s += f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="30" fill="none" stroke="{NOIR}" stroke-width="11"/>'
    s += louloup(nom_ll, hl, cx, y0 + h - 14, rot=0, miroir=miroir)
    s += etiquette(cx, y0 + h - 2, tag, 40, NOIR, rot=-2 if rot > 0 else 2, em=len(tag) * 0.66, padx=22, h=64, trait=7, ombre=9)
    return s + '</g>'

def motif_espace(w, h):
    import random; r = random.Random(3)
    s = ''.join(f'<circle cx="{r.uniform(0, w):.0f}" cy="{r.uniform(0, h):.0f}" r="{r.choice([2.5, 3.5, 5])}" fill="white" fill-opacity="{r.uniform(.5, .95):.2f}"/>' for _ in range(40))
    return s + f'<circle cx="{w - 46}" cy="{58}" r="26" fill="#FFD23F" stroke="{NOIR}" stroke-width="7"/><circle cx="{w - 54}" cy="{50}" r="6" fill="#16141C" fill-opacity="0.25"/>'

def motif_mer(w, h):
    import random; r = random.Random(5)
    s = ''.join(f'<circle cx="{r.uniform(0, w):.0f}" cy="{r.uniform(0, h):.0f}" r="{r.uniform(5, 15):.0f}" fill="none" stroke="white" stroke-opacity="0.7" stroke-width="4"/>' for _ in range(16))
    for k in range(3):
        y = 70 + k * 85
        s += f'<path d="M-10,{y} q30,-18 60,0 t60,0 t60,0 t60,0 t60,0" fill="none" stroke="white" stroke-opacity="0.25" stroke-width="8" stroke-linecap="round"/>'
    return s

def motif_jungle(w, h):
    s = ''
    for (x, y, sc, rt) in [(30, 60, 1.1, -30), (w - 20, 110, 1.2, 35), (40, h - 120, 1.0, -60), (w - 40, h - 70, 1.0, 50), (w / 2, 30, 0.8, 5)]:
        s += f'<g transform="translate({x} {y}) rotate({rt}) scale({sc})"><path d="M0,-60 C38,-36 38,32 0,60 C-38,32 -38,-36 0,-60Z" fill="#1F8A4C"/><path d="M0,-46 L0,50" stroke="#2FAE66" stroke-width="6"/></g>'
    return s

def banniere_2():
    c = fond() + deco_cotes(DECO_G, DECO_D, DECO_TV)
    c += etiquette(842, 606, 'CHANTE ET APPRENDS AVEC', 38, NOIR, rot=-3, em=14.38, padx=22, h=66, ombre=10)
    c += etiquette(850, 738, 'LOULOUP', 120, ROUGE, rot=-3, em=4.759, padx=40, h=152, trait=12, ombre=16, rx=36)
    c += etiquette(862, 872, 'COMPTINES • QUIZ • JEUX', 36, BLANC, rot=2, em=12.582, padx=22, h=62, ombre=10, coul=NOIR, contour_txt=False)
    cw, ch = 250, 280
    c += carte(1335, 744, cw, ch, -5, '#2B2A6B', motif_espace(cw, ch), 'astro_pouce', 345, 'ESPACE', miroir=True)
    c += carte(1605, 750, cw, ch, 3, '#1FA8D6', motif_mer(cw, ch), 'plongeur_coucou', 345, 'MER')
    c += carte(1873, 742, cw, ch, -3, '#2FAE66', motif_jungle(cw, ch), 'explo_coucou', 345, 'JUNGLE')
    return rendre(c, 2)

# ------------------------------------------------------------------ 3. « Le grand titre » : lettres géantes, Louloup autour (le plongeur sort de derrière)
def lettres(mot, x0, base, taille, couleurs, rots, dys, esp=12):
    s = ''; x = x0
    for ch, coul, rt, dy in zip(mot, couleurs, rots, dys):
        w = TITAN_EM[ch] * taille; cx = x + w / 2; y = base + dy
        t = f'<text x="{cx:.0f}" y="{y:.0f}" text-anchor="middle" font-family="Titan" font-size="{taille}"'
        s += (f'<g transform="rotate({rt} {cx:.0f} {y - taille * 0.35:.0f})">'
              f'{t} transform="translate(15 15)" fill="{NOIR}" stroke="{NOIR}" stroke-width="18" stroke-linejoin="round">{ch}</text>'
              f'{t} fill="{coul}" stroke="{NOIR}" stroke-width="18" stroke-linejoin="round" paint-order="stroke">{ch}</text></g>')
        x += w + esp
    return s

def banniere_3():
    taille = 205; mot = 'LOULOUP'; tw = sum(TITAN_EM[c] for c in mot) * taille + 6 * 12; x0 = W / 2 - tw / 2
    c = fond() + deco_cotes(DECO_G, DECO_D, DECO_TV)
    c += '<defs><clipPath id="cache_bas"><rect x="0" y="0" width="2560" height="790"/></clipPath></defs>'
    c += louloup('plongeur_saute', 365, 1540, 898, rot=4, clip='cache_bas')
    c += lettres(mot, x0, 832, taille, [ROUGE, BLEU, VERT, VIOLET, ORANGE, TURQ, ROSE], [-6, 4, -3, 5, -5, 3, -4], [0, -10, 6, -8, 10, -6, 4])
    c += etiquette(1078, 588, 'CHANTE ET APPRENDS AVEC', 38, NOIR, rot=-3, em=14.38, padx=22, h=66, ombre=10)
    c += etiquette(1290, 878, 'COMPTINES • QUIZ • JEUX', 38, BLANC, rot=2, em=12.582, padx=22, h=64, ombre=10, coul=NOIR, contour_txt=False)
    c += louloup('astro_coucou', 395, 640, 922, rot=-4)
    c += louloup('explo_applaudit', 400, 1925, 925, rot=4, miroir=True)
    return rendre(c, 3)

if __name__ == '__main__':
    for n in (sys.argv[1:] or ['1', '2', '3']):
        print(globals()['banniere_' + n]())
