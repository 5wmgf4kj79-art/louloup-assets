"""Logo Louloup (image de chaîne) : nouveau dessin vectoriel plat et moderne de la tête de Louloup (lunettes noires = sa signature).
Ivan (5 déc.) : 1res propositions « ringardes », Louloup au micro détesté, gros plan de face « nul, pas reconnaissable » -> logo d'abord.
Rendu SVG -> PNG avec Chromium (Playwright, render.js). Usage : python3 logo.py <dossier>  -> logo_a/b/c/d.png (800x800)
a Appli (dégradé violet-bleu), b Autocollant (jaune, contour noir), c Badge (non montré), d Coucou (derrière son nom, fond corail)."""
import os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); FONTS = os.path.join(HERE, 'polices')   # polices libres (OFL) : Bagel Fat One, Titan One, Baloo 2
GRIS, GRIS_F, C_CREME, ROSE, TRAIT, NOIR = '#8C879A', '#6F6A80', '#FFF4E8', '#F5B1A6', '#2B2733', '#16141C'

def miroir(pts):            # moitié gauche (haut->bas) -> contour complet symétrique (x -> 1000 - x)
    return pts + [(1000 - x, y) for x, y in reversed(pts)]
def poly(pts): return 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ' Z'
def mx(path_left):          # chemin SVG simple (M/L/Q/C/Z, coordonnées absolues) -> son miroir
    out, toks = [], path_left.replace(',', ' ').split(); i = 0; xs = True
    for t in toks:
        if t.isalpha(): out.append(t); xs = True; continue
        v = float(t); out.append(f'{1000 - v:.1f}' if xs else f'{v:.1f}'); xs = not xs
    return ' '.join(out)

def m(p): return (1000 - p[0], p[1])
def sym(depart, segs):
    """Moitié gauche (de l'axe en haut à l'axe en bas) : depart (x, y), segs = [(ctrl|None, point), ...] -> chemin fermé symétrique."""
    P = [depart] + [p for _, p in segs]; d = f'M {depart[0]} {depart[1]} '
    for c, p in segs: d += (f'Q {c[0]} {c[1]} {p[0]} {p[1]} ' if c else f'L {p[0]} {p[1]} ')
    for i in range(len(segs), 0, -1):
        c, p0 = segs[i - 1][0], m(P[i - 1])
        d += (f'Q {m(c)[0]} {m(c)[1]} {p0[0]} {p0[1]} ' if c else f'L {p0[0]} {p0[1]} ')
    return d + 'Z'
def ferme(depart, segs):
    d = f'M {depart[0]} {depart[1]} '
    for c, p in segs: d += (f'Q {c[0]} {c[1]} {p[0]} {p[1]} ' if c else f'L {p[0]} {p[1]} ')
    return d + 'Z'

# ------------------------------------------------------------------ formes (repère 1000 x 1000)
OREILLE = 'M 300 432 L 252 176 Q 246 128 290 150 L 458 300 Z'
OREILLE_IN = 'M 316 388 L 281 212 Q 279 188 299 200 L 422 302 Z'
TOUFFE = 'M 418 268 Q 430 205 462 186 Q 462 228 482 244 Q 494 176 540 158 Q 522 214 546 244 Q 566 214 598 208 Q 580 250 588 272 Z'
JOUE_GRISE = ferme((272, 420), [((236, 468), (192, 494)), ((222, 508), (252, 510)), ((212, 544), (182, 566)), ((222, 578), (258, 576)),
                                ((236, 606), (226, 638)), ((276, 626), (318, 598))])
CREME = sym((500, 552), [((450, 546), (400, 566)), ((338, 584), (288, 556)), ((248, 588), (206, 604)), ((238, 618), (262, 622)),
                         ((228, 650), (212, 674)), ((254, 680), (286, 678)), ((266, 704), (262, 728)), ((304, 730), (338, 720)),
                         ((380, 772), (440, 786)), ((470, 794), (500, 794))])
SOURCIL = 'M 318 372 Q 368 336 430 360'

def silhouettes():
    """Formes qui font le contour extérieur de la tête (pour le contour noir et l'ombre)."""
    return [OREILLE, mx(OREILLE), 'ELLIPSE', TOUFFE, JOUE_GRISE, mx(JOUE_GRISE), CREME]

def forme(d, **a):
    attrs = ' '.join(f'{k.replace("_", "-")}="{v}"' for k, v in a.items())
    if d == 'ELLIPSE': return f'<ellipse cx="500" cy="470" rx="250" ry="226" {attrs}/>'
    return f'<path d="{d}" {attrs}/>'

def oeil(cx, cy, regard=6):
    px = cx + regard
    return (f'<ellipse cx="{cx}" cy="{cy}" rx="60" ry="64" fill="white"/>'
            f'<circle cx="{px}" cy="{cy + 6}" r="42" fill="#7B4A26"/><circle cx="{px + 2}" cy="{cy + 8}" r="24" fill="{NOIR}"/>'
            f'<circle cx="{px + 15}" cy="{cy - 8}" r="12" fill="white"/><circle cx="{px - 10}" cy="{cy + 22}" r="6" fill="white"/>')

DEFS = ('<defs><linearGradient id="fourrure" gradientUnits="userSpaceOnUse" x1="0" y1="160" x2="0" y2="700"><stop offset="0" stop-color="#9C97AC"/><stop offset="1" stop-color="#7F7A92"/></linearGradient>'
        '<linearGradient id="creme" gradientUnits="userSpaceOnUse" x1="0" y1="540" x2="0" y2="800"><stop offset="0" stop-color="#FFF9F1"/><stop offset="1" stop-color="#FBEADB"/></linearGradient></defs>')
def tete(style='plat', ombre=(0, 0), ombre_coul='#000', trait=14, expr='ouverte', verres='creme'):
    s = [DEFS]
    if style == 'contour':
        if ombre != (0, 0):
            s.append(f'<g transform="translate({ombre[0]} {ombre[1]})">' + ''.join(forme(d, fill=ombre_coul, stroke=ombre_coul, stroke_width=2 * trait, stroke_linejoin='round') for d in silhouettes()) + '</g>')
        s.append(''.join(forme(d, fill=NOIR, stroke=NOIR, stroke_width=2 * trait, stroke_linejoin='round') for d in silhouettes()))
    elif ombre != (0, 0):
        s.append(f'<g transform="translate({ombre[0]} {ombre[1]})" opacity="0.25">' + ''.join(forme(d, fill=ombre_coul) for d in silhouettes()) + '</g>')
    # oreilles
    for d, di in [(OREILLE, OREILLE_IN), (mx(OREILLE), mx(OREILLE_IN))]:
        s.append(forme(d, fill=GRIS_F)); s.append(forme(di, fill=ROSE))
    s.append(forme('ELLIPSE', fill='url(#fourrure)')); s.append(forme(TOUFFE, fill='url(#fourrure)'))
    s.append(forme(JOUE_GRISE, fill='url(#fourrure)')); s.append(forme(mx(JOUE_GRISE), fill='url(#fourrure)'))
    s.append(forme(CREME, fill='url(#creme)'))
    # joues roses
    s.append('<ellipse cx="300" cy="622" rx="38" ry="21" fill="#F79AAA" opacity="0.55"/><ellipse cx="700" cy="622" rx="38" ry="21" fill="#F79AAA" opacity="0.55"/>')
    # sourcils
    s.append(f'<path d="{SOURCIL}" stroke="{TRAIT}" stroke-width="28" stroke-linecap="round" fill="none"/>')
    s.append(f'<path d="{mx(SOURCIL)}" stroke="{TRAIT}" stroke-width="28" stroke-linecap="round" fill="none"/>')
    # yeux + lunettes
    for x in (282, 522):
        if verres == 'creme': s.append(f'<rect x="{x}" y="398" width="196" height="150" rx="52" fill="#DEDAE8"/>')
    s.append(oeil(382, 470, 6) + oeil(618, 470, -6))
    for x in (282, 522):
        s.append(f'<rect x="{x}" y="398" width="196" height="150" rx="52" fill="white" fill-opacity="0.10" stroke="{NOIR}" stroke-width="26"/>')
        s.append(f'<path d="M {x + 36} {440} L {x + 66} {412}" stroke="white" stroke-opacity="0.55" stroke-width="10" stroke-linecap="round"/>')
    s.append(f'<path d="M 478 458 Q 500 444 522 458" stroke="{NOIR}" stroke-width="22" fill="none" stroke-linecap="round"/>')
    s.append(f'<path d="M 282 452 L 236 438" stroke="{NOIR}" stroke-width="20" stroke-linecap="round"/><path d="M 718 452 L 764 438" stroke="{NOIR}" stroke-width="20" stroke-linecap="round"/>')
    # nez + bouche
    s.append(f'<path d="M 500 636 L 500 652" stroke="{TRAIT}" stroke-width="9" stroke-linecap="round"/>')
    if expr == 'ouverte':
        s.append('<clipPath id="bouche"><path d="M 430 650 C 450 670 482 672 500 652 C 518 672 550 670 570 650 C 568 734 432 734 430 650 Z"/></clipPath>')
        s.append(f'<path d="M 430 650 C 450 670 482 672 500 652 C 518 672 550 670 570 650 C 568 734 432 734 430 650 Z" fill="#7A1E2E" stroke="{TRAIT}" stroke-width="7" stroke-linejoin="round"/>')
        s.append('<ellipse cx="500" cy="716" rx="42" ry="24" fill="#F27D8E" clip-path="url(#bouche)"/>')
    else:
        s.append(f'<path d="M 428 646 C 450 676 484 676 500 652 C 516 676 550 676 572 646" stroke="{TRAIT}" stroke-width="10" fill="none" stroke-linecap="round"/>')
    s.append(f'<path d="M 450 588 Q 500 568 550 588 Q 554 606 524 628 Q 500 644 476 628 Q 446 606 450 588 Z" fill="{NOIR}"/>')
    s.append('<ellipse cx="483" cy="591" rx="15" ry="7" fill="white" opacity="0.7"/>')
    return '\n'.join(s)

def page(corps, w, h, fond='transparent', extra_css=''):
    faces = ''.join(f"@font-face{{font-family:'{n}';src:url('{FONTS}/{f}') format('woff2');}}"
                    for n, f in [('Bagel', 'bagel-fat-one-latin-400-normal.woff2'), ('Titan', 'titan-one-latin-400-normal.woff2'),
                                 ('Baloo', 'baloo-2-latin-800-normal.woff2')])
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{faces}
html,body{{margin:0;padding:0;background:{fond};}} svg{{display:block}} {extra_css}</style></head>
<body><svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{corps}</svg></body></html>"""

def rendre(html, png, w, h):
    f = png[:-4] + '.html'; open(f, 'w').write(html)
    subprocess.run(['node', os.path.join(HERE, 'render.js'), f, png, str(w), str(h)], check=True)


# ------------------------------------------------------------------ 3 logos (800 x 800, lisibles dans le rond)
def place(t, x, y, k, rot=0):   # tête (repère 1000) -> centre (x, y), échelle k
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({k}) translate(-500 -470)">{t}</g>'

def logo_a():
    """« Appli » : dégradé violet-bleu, tête plate, nom en blanc."""
    return f"""<defs><linearGradient id="fa" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8B5CF6"/><stop offset="1" stop-color="#22B8FF"/></linearGradient>
<radialGradient id="lum" cx="0.5" cy="0.42" r="0.45"><stop offset="0" stop-color="white" stop-opacity="0.35"/><stop offset="1" stop-color="white" stop-opacity="0"/></radialGradient>
<filter id="oa" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="#2A1366" flood-opacity="0.35"/></filter></defs>
<rect width="800" height="800" fill="url(#fa)"/><rect width="800" height="800" fill="url(#lum)"/>
<g filter="url(#oa)">{place(tete('plat'), 400, 312, 0.66)}</g>
<text x="400" y="662" text-anchor="middle" font-family="Bagel" font-size="122" fill="white" filter="url(#oa)">Louloup</text>"""

def logo_b():
    """« Sticker » : jaune, gros contour noir + ombre dure, étiquette rouge."""
    return f"""<defs><pattern id="pois" width="34" height="34" patternUnits="userSpaceOnUse"><circle cx="17" cy="17" r="4.5" fill="#1A1A1A" fill-opacity="0.10"/></pattern></defs>
<rect width="800" height="800" fill="#FFD23F"/><rect width="800" height="800" fill="url(#pois)"/>
{place(tete('contour', ombre=(16, 16), trait=13), 400, 318, 0.62, rot=-4)}
<g transform="translate(400 632) rotate(-4)">
<rect x="-236" y="-70" width="490" height="146" rx="34" fill="#16141C"/>
<rect x="-250" y="-82" width="490" height="146" rx="34" fill="#FF5A5F" stroke="#16141C" stroke-width="12"/>
<text x="-5" y="32" text-anchor="middle" font-family="Titan" font-size="94" textLength="410" lengthAdjust="spacingAndGlyphs" fill="white" stroke="#16141C" stroke-width="12" paint-order="stroke">LOULOUP</text></g>"""

PATTE = ('<g><ellipse cx="0" cy="-4" rx="58" ry="36" fill="#8C879A"/>'
         '<circle cx="-34" cy="24" r="21" fill="#8C879A"/><circle cx="0" cy="30" r="22" fill="#8C879A"/><circle cx="34" cy="24" r="21" fill="#8C879A"/>'
         '<path d="M -17 22 L -17 40 M 17 22 L 17 40" stroke="#6F6A80" stroke-width="6" stroke-linecap="round"/>'
         '<ellipse cx="-8" cy="-18" rx="26" ry="9" fill="white" opacity="0.18"/></g>')
def logo_d():
    """« Coucou » : Louloup dépasse derrière son nom (pancarte blanche), pattes posées dessus, fond corail."""
    return f"""<defs><linearGradient id="fd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FF8A4C"/><stop offset="1" stop-color="#FF3D7F"/></linearGradient>
<radialGradient id="lumd" cx="0.5" cy="0.35" r="0.5"><stop offset="0" stop-color="white" stop-opacity="0.30"/><stop offset="1" stop-color="white" stop-opacity="0"/></radialGradient>
<filter id="od" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="12" stdDeviation="12" flood-color="#7A1238" flood-opacity="0.35"/></filter></defs>
<rect width="800" height="800" fill="url(#fd)"/><rect width="800" height="800" fill="url(#lumd)"/>
<g filter="url(#od)">{place(tete('plat'), 400, 300, 0.64)}</g>
<g filter="url(#od)"><rect x="95" y="468" width="610" height="178" rx="62" fill="white"/></g>
<text x="400" y="600" text-anchor="middle" font-family="Bagel" font-size="124" fill="#1B2559">Louloup</text>
<g transform="translate(262 470)">{PATTE}</g><g transform="translate(538 470)">{PATTE}</g>"""

def logo_c():
    """« Badge » : anneau bleu nuit avec le nom en rond, disque turquoise, tête plate."""
    r = 318
    return f"""<defs><linearGradient id="fc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2DE1C2"/><stop offset="1" stop-color="#0EA5E9"/></linearGradient>
<path id="cercle" d="M 400 {400 + r} A {r} {r} 0 1 1 400.1 {400 + r}"/>
<filter id="oc" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="10" stdDeviation="10" flood-color="#06324A" flood-opacity="0.35"/></filter></defs>
<rect width="800" height="800" fill="#1B2559"/>
<circle cx="400" cy="400" r="268" fill="url(#fc)"/>
<circle cx="400" cy="400" r="268" fill="none" stroke="#FFD23F" stroke-width="10"/>
<g filter="url(#oc)">{place(tete('plat'), 400, 420, 0.56)}</g>
<text font-family="Baloo" font-size="62" fill="white" letter-spacing="6"><textPath href="#cercle" startOffset="50%" text-anchor="middle">CHANTE ET APPRENDS ★ AVEC LOULOUP ★</textPath></text>"""

if __name__ == '__main__':
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else HERE
    for n, f in [('a', logo_a), ('b', logo_b), ('c', logo_c), ('d', logo_d)]:
        rendre(page(f(), 800, 800), f'{out}/logo_{n}.png', 800, 800)
