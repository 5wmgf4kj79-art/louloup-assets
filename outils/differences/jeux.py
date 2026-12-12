"""Génère les jeux (scènes A/B + 3 différences) à partir des éléments détourés d'un monde.

Règles d'Ivan (LECONS.md, 3 déc.) appliquées AUTOMATIQUEMENT ici, pas à la main :
  1. Les 3 différences sont de 3 FAMILLES différentes :
       presence = un personnage disparaît ('cache') OU un personnage en plus ('ajout')  -> une seule par jeu
       couleur  = le personnage change de couleur
       taille   = nettement plus grand ('grand', x1,5)   ('petit' seulement en mode difficile)
       retourne = retourné gauche/droite (seulement les personnages qui regardent d'un côté)
     (vidéo 1 : 18 jeux sur 25 avaient « un qui disparaît » + « un en plus » -> on confondait qui manque où).
  2. Les 3 différences sont dans des ZONES BIEN SÉPARÉES : centres éloignés d'au moins MIN_DIST px
     (scène 1600x900) et les 3 cercles de réponse ne se touchent pas.
  3. Couleur : la nouvelle teinte est choisie loin de la couleur du DÉCOR AUTOUR du personnage
     (anneau de pixels autour de sa silhouette) et loin de la couleur d'origine
     (refusé : poisson-clown devenu bleu sur la mer bleue).
  4. Différences bien visibles pour les 2-6 ans : personnages assez grands, pas de 'petit' par défaut.
`controle(g)` revérifie un jeu (aussi ceux d'un ancien plan) et renvoie la liste des problèmes."""
import os, glob, itertools, numpy as np, cv2
from PIL import Image
from gfx import render_scene, hue_shift
EL = '/home/user/louloup-assets/comptines/3-differences/elements/'
W, H = 1600, 900
# zones par monde : sol (bas des personnages) et personnages qui volent / nagent
MONDES = {
    'sous-la-mer': dict(decors=['decor_chanson.png', 'decor_quiz.png', 'decor_ombres.png'], flottant=True, ymin=80, ymax=880),
    'dans-la-jungle': dict(decors=['decor_jungle.png'], flottant=False, sol=(640, 880), volants=['perroquet', 'singe'], ymin=60, ymax=880),
    'a-la-ferme': dict(decors=['decor_ferme.png'], flottant=False, sol=(560, 885), volants=[], ymin=60, ymax=885, k=0.8),
    'espace': dict(decors=['decor_espace.png'], flottant=True, ymin=60, ymax=760, pas_retourne=['soucoupe', 'saturne']),
    # super-héros (12 déc.) : toit de la ville la nuit ; jamais retourné (la lettre sur le costume serait à l'envers)
    'super-heros': dict(decors=['decor_chanson.png'], flottant=False, sol=(665, 885), volants=['aigle'], ymin=60, ymax=885, k=0.9,
                        pas_retourne=['aigle', 'chat', 'chien', 'elephant', 'guepard', 'kangourou', 'lion', 'souris']),
    # Noël (12 déc.) : salon de Noël (cheminée, sapin) ; personnages de face -> jamais retourné
    'noel': dict(decors=['decor_chanson.png'], flottant=False, sol=(665, 885), volants=['balai', 'baguette'], ymin=60, ymax=885, k=0.9,
                 pas_retourne=['baguette', 'balai', 'bonhomme_de_neige', 'cadeau', 'chaudron', 'hibou', 'livre', 'sapin']),
}
# amis de l'écran titre / de fin : 2 par monde de la vidéo (rangée 1 = le 1er de chaque monde, rangée 2 = le 2e)
AMIS = {'sous-la-mer': ('poisson_clown', 'pieuvre'), 'dans-la-jungle': ('singe', 'perroquet'), 'a-la-ferme': ('cochon', 'poule'),
        'espace': ('fusee', 'alien'), 'super-heros': ('guepard', 'lion'), 'noel': ('bonhomme_de_neige', 'cadeau')}
def amis(mondes):
    """8 amis (monde, nom) pour les mondes de la vidéo, dans l'ordre où ils passent ; complété jusqu'à 4 mondes."""
    ms = list(dict.fromkeys(mondes))
    for m in ('dans-la-jungle', 'espace', 'sous-la-mer', 'a-la-ferme', 'super-heros'):
        if len(ms) >= 4: break
        if m not in ms: ms.append(m)
    ms = ms[:4]
    return [(m, AMIS[m][0]) for m in ms] + [(m, AMIS[m][1]) for m in ms]
FAMILLE = {'cache': 'presence', 'ajout': 'presence', 'couleur': 'couleur', 'grand': 'taille', 'petit': 'taille', 'retourne': 'retourne'}
MIN_DIST = 470          # distance mini entre 2 différences (centres, px de la scène 1600x900)
CERCLE_PAD = 18         # marge des cercles de réponse (= 10 px du panneau 900 px)
GRAND = 1.5             # « nettement plus grand »
ASYM_MIN = 0.55         # retourné seulement si la silhouette est bien asymétrique (+ liste pas_retourne par monde :
                        # soucoupe / Saturne penchées = retournement trop discret pour un petit)
SAT_MIN = 0.28          # couleur seulement si le personnage est assez coloré
# seuils couleur (Lab)
COUL_CHANGE_MIN = 60    # écart moyen par pixel entre l'original et la nouvelle couleur
COUL_FOND_MIN = 40      # écart moyen entre les pixels colorés du personnage et la couleur du décor la plus proche
COUL_MELANGE_MAX = 0.20 # part maxi des pixels colorés du personnage qui ressemblent à une couleur du décor autour

_cache = {}
def perso(monde):
    if monde not in _cache:
        d = {}
        for f in sorted(glob.glob(EL + monde + '/perso_*.png')):
            im = Image.open(f).convert('RGBA'); a = np.asarray(im)
            m = a[..., 3] > 128; hsv = cv2.cvtColor(np.ascontiguousarray(a[..., :3]), cv2.COLOR_RGB2HSV)
            sat = float(hsv[..., 1][m].mean()) / 255
            mm = m.astype(np.float32); asym = float(np.abs(mm - mm[:, ::-1]).mean() / max(mm.mean(), 1e-6))
            small = im.copy(); small.thumbnail((160, 160), Image.LANCZOS)
            d[os.path.basename(f)[6:-4]] = dict(img=im, sat=sat, asym=asym, small=small)
        _cache[monde] = d
    return _cache[monde]

_dc = {}
def decor_arr(monde, dec):
    if (monde, dec) not in _dc: _dc[(monde, dec)] = np.asarray(Image.open(EL + monde + '/' + dec).convert('RGB').resize((W, H), Image.LANCZOS))
    return _dc[(monde, dec)]

def to_lab(rgb):
    return cv2.cvtColor(np.ascontiguousarray(rgb[..., :3]).astype(np.float32) / 255, cv2.COLOR_RGB2LAB)

# ---------------------------------------------------------------- géométrie
def box_of(P, it, h=None):
    im = P[it['name']]['img']; h = h or it['h']; w = im.width * h / im.height
    return (it['x'] - w / 2, it['y'] - h, it['x'] + w / 2, it['y'])

def size_for(img, area):
    return int(np.sqrt(area * img.height / img.width))

def overlap(b, c, m=24):
    return not (b[2] + m < c[0] or c[2] + m < b[0] or b[3] + m < c[1] or c[3] + m < b[1])

def cercle(box):
    """Cercle de réponse (centre, rayon) tel que render_long le dessine."""
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    return cx, cy, max(box[2] - box[0], box[3] - box[1]) / 2 + CERCLE_PAD

def union(a, b): return (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))

def zones_ok(circ):
    """3 cercles : centres éloignés (MIN_DIST) et cercles qui ne se touchent pas. Renvoie (ok, distance mini)."""
    dmin = 1e9; ok = True
    for (x1, y1, r1), (x2, y2, r2) in itertools.combinations(circ, 2):
        d = np.hypot(x1 - x2, y1 - y2); dmin = min(dmin, d)
        if d < MIN_DIST or d < r1 + r2 + 20: ok = False
    return ok, dmin

# ---------------------------------------------------------------- couleur
def fond_autour(monde, dec, P, it):
    """Couleurs du décor autour de la silhouette du personnage (anneau de 30 px) : jusqu'à 4 couleurs
    principales (k-moyennes en Lab), chacune avec sa part. Un décor mêlé (ciel bleu + feuillage vert)
    garde ses 2 couleurs au lieu d'une moyenne trompeuse."""
    im = P[it['name']]['img']; x0, y0, x1, y1 = [int(round(v)) for v in box_of(P, it)]
    w, h = max(1, x1 - x0), max(1, y1 - y0)
    m = np.zeros((H, W), np.uint8)
    a = cv2.resize(np.asarray(im.getchannel('A')), (w, h)) > 128
    xs, ys = max(0, x0), max(0, y0); xe, ye = min(W, x1), min(H, y1)
    m[ys:ye, xs:xe] = a[ys - y0:ye - y0, xs - x0:xe - x0]
    ring = (cv2.dilate(m, np.ones((61, 61), np.uint8)) > 0) & (m == 0)
    px = to_lab(decor_arr(monde, dec))[ring]
    if len(px) > 6000: px = px[np.random.default_rng(0).choice(len(px), 6000, replace=False)]
    K = min(4, len(px))
    _, lab, cen = cv2.kmeans(px.astype(np.float32), K, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5), 3, cv2.KMEANS_PP_CENTERS)
    part = np.bincount(lab.ravel(), minlength=K) / len(lab)
    return [(cen[k], float(part[k])) for k in range(K) if part[k] >= 0.12]

def _px(img):
    a = np.asarray(img); hsv = cv2.cvtColor(np.ascontiguousarray(a[..., :3]), cv2.COLOR_RGB2HSV)
    sel = (a[..., 3] > 128) & (hsv[..., 1] > 70) & (hsv[..., 2] > 60)        # pixels vraiment colorés
    return to_lab(a)[sel], sel

def couleur_score(small, deg, fonds):
    """Mesures de visibilité d'un changement de teinte de `deg` degrés sur les couleurs de décor `fonds`."""
    orig, sel = _px(small)
    if len(orig) < 30: return None
    shifted = np.asarray(hue_shift(small, deg)); new = to_lab(shifted)[sel]
    change = float(np.linalg.norm(new[:, 1:] - orig[:, 1:], axis=1).mean())
    hsv_n = cv2.cvtColor(np.ascontiguousarray(shifted[..., :3]).astype(np.float32) / 255, cv2.COLOR_RGB2HSV)[sel]
    dmin = np.full(len(new), 1e9); melange = 0.0; tot = sum(p for _b, p in fonds)
    for bg, part in fonds:
        d = np.linalg.norm(new - bg, axis=1); dmin = np.minimum(dmin, d); proche = d < 30
        # même famille de teinte que le décor, même plus foncée ou plus claire (ex. bleu sur la mer ou le ciel bleus) :
        # teinte TSV (proche du nom de la couleur pour un enfant) à moins de 50°
        hb, sb_, _v = cv2.cvtColor(cv2.cvtColor(bg.reshape(1, 1, 3).astype(np.float32), cv2.COLOR_LAB2RGB), cv2.COLOR_RGB2HSV)[0, 0]
        if sb_ > 0.15:
            dh = np.abs((hsv_n[:, 0] - hb + 180) % 360 - 180)
            proche |= (dh < 50) & (hsv_n[:, 1] > 0.3)
        melange += part / tot * float(proche.mean())   # pondéré par la place de cette couleur autour du personnage
    return dict(change=round(change, 1), fond=round(float(dmin.mean()), 1), melange=round(melange, 3))

def couleur_ok(s):
    return s is not None and s['change'] >= COUL_CHANGE_MIN and s['fond'] >= COUL_FOND_MIN and s['melange'] <= COUL_MELANGE_MAX

def best_hue(P, name, fonds):
    """Décalage de teinte le plus visible (loin du décor autour ET de l'original). None si aucun ne passe."""
    best = None
    for deg in range(60, 301, 15):
        s = couleur_score(P[name]['small'], deg, fonds)
        if not couleur_ok(s): continue
        sc = min(s['change'], s['fond']) * (1 - s['melange'])
        if best is None or sc > best[0]: best = (sc, deg, s)
    return best

# ---------------------------------------------------------------- jeu
def _eligible(monde, dec, P, items, boxes, n, xtra, difficile):
    """Pour chaque personnage : les différences possibles (type, réglage, boîte du cercle)."""
    opts = []
    for i in range(n):
        it = items[i]; pp = P[it['name']]; b = boxes[i]
        opts.append((i, 'cache', None, b))
        if pp['sat'] >= SAT_MIN:
            bh = best_hue(P, it['name'], fond_autour(monde, dec, P, it))
            if bh: opts.append((i, 'couleur', bh[1], b))
        if pp['asym'] >= ASYM_MIN and it['name'] not in MONDES[monde].get('pas_retourne', []): opts.append((i, 'retourne', None, b))
        bg = box_of(P, it, it['h'] * GRAND)
        if bg[0] >= 20 and bg[2] <= W - 20 and bg[1] >= 20 and not any(overlap(bg, c, 10) for j, c in enumerate(boxes) if j != i):
            opts.append((i, 'grand', None, union(b, bg)))
        if difficile: opts.append((i, 'petit', None, b))
    if xtra is not None: opts.append((n, 'ajout', None, boxes[n]))
    return opts

def make_game(monde, rng, n=5, difficile=False, decor=None, types=None, deja=(), interdits=(), tours=400):
    """types : 3 familles ou types imposés (ex. ['presence', 'couleur', 'taille'] ou ['ajout', 'retourne', 'couleur']) ; deja : scènes à ne pas refaire
    (ensemble de cle_scene(g) des vidéos déjà faites) ; interdits : différences (type, personnage) déjà utilisées dans la vidéo
    (règle du 4 déc. : jamais 2 fois la même, ex. « retourne dauphin »)."""
    cfg = MONDES[monde]; P = perso(monde); names = list(P)
    for _ in range(tours):
        rng.shuffle(names); pick = names[:n]; extra = names[n] if len(names) > n else None
        dec = decor or rng.choice(cfg['decors'])
        if (monde, dec, frozenset(pick + ([extra] if extra else []))) in deja: continue
        area = {3: 115000, 4: 102000, 5: 84000, 6: 70000}[n] * cfg.get('k', 1.0)
        items, boxes = [], []
        ok = True
        for nm in pick + ([extra] if extra else []):
            im = P[nm]['img']; h = size_for(im, area * rng.uniform(0.85, 1.2)); w = int(im.width * h / im.height)
            for _t in range(200):
                x = rng.uniform(90 + w / 2, W - 90 - w / 2)
                vol = cfg['flottant'] or nm in cfg.get('volants', [])
                if vol: y = rng.uniform(cfg['ymin'] + h, cfg['ymax'])
                else: y = rng.uniform(*cfg['sol'])
                if y - h < cfg['ymin']: continue
                bb = (x - w / 2, y - h, x + w / 2, y)
                if all(not overlap(bb, c) for c in boxes): break
            else:
                ok = False; break
            boxes.append(bb); items.append(dict(name=nm, x=x, y=y, h=h))
        if not ok: continue
        xtra = items[n] if extra else None
        opts = _eligible(monde, dec, P, items, boxes, n, xtra, difficile)
        if interdits: opts = [o for o in opts if (o[1], items[o[0]]['name']) not in interdits]
        # tous les trios valides : 3 personnages différents, 3 familles différentes, zones séparées
        trios = []
        for t in itertools.combinations(opts, 3):
            if len({o[0] for o in t}) < 3: continue
            fam = [FAMILLE[o[1]] for o in t]
            if len(set(fam)) < 3: continue
            if types and sorted(o[1] if o[1] in types else FAMILLE[o[1]] for o in t) != sorted(types): continue
            if difficile is False and any(o[1] == 'petit' for o in t): continue
            okz, dmin = zones_ok([cercle(o[3]) for o in t])
            if okz: trios.append((dmin, t))
        if not trios: continue
        trios.sort(key=lambda z: -z[0]); trios = trios[:max(3, len(trios) // 3)]      # garder les mieux répartis
        _, chosen = rng.choice(trios)
        A = [dict(it) for it in items]; B = [dict(it) for it in items]
        if xtra is not None: A[n]['hidden'] = True; B[n]['hidden'] = True
        diffs = []
        for i, k, val, _b in chosen:
            side = rng.choice(['A', 'B'])
            if k == 'cache': (B if side == 'B' else A)[i]['hidden'] = True
            elif k == 'ajout': (B if side == 'B' else A)[i]['hidden'] = False
            elif k == 'couleur': B[i]['hue'] = val
            elif k == 'grand': B[i]['h'] = items[i]['h'] * GRAND
            elif k == 'petit': B[i]['h'] = items[i]['h'] * 0.62
            elif k == 'retourne': B[i]['flip'] = True
            diffs.append(dict(kind=k, idx=i))
        g = dict(monde=monde, decor=dec, A=A, B=B, diffs=diffs)
        pb = controle(g)
        if pb: continue
        return g
    raise RuntimeError('pas de jeu possible')

def cle_scene(g):
    """Identité d'une scène : même décor + mêmes personnages = même scène (à ne pas refaire d'une vidéo à l'autre)."""
    return (g['monde'], g['decor'], frozenset(it['name'] for it in g['A']))

def controle(g):
    """Revérifie un jeu selon les règles d'Ivan. Renvoie la liste des problèmes (vide = OK)."""
    P = perso(g['monde']); pb = []
    fams = [FAMILLE[d['kind']] for d in g['diffs']]
    if len(g['diffs']) != 3: pb.append('pas 3 différences')
    if len(set(fams)) < len(fams): pb.append('2 différences du même type : ' + ', '.join(d['kind'] for d in g['diffs']))
    circ = []
    for d in g['diffs']:
        a, b = g['A'][d['idx']], g['B'][d['idx']]
        circ.append(cercle(union(box_of(P, a), box_of(P, b))))
        if d['kind'] == 'couleur':
            hue = b.get('hue') or a.get('hue')
            s = couleur_score(P[a['name']]['small'], hue, fond_autour(g['monde'], g['decor'], P, a))
            if not couleur_ok(s): pb.append(f"couleur peu visible ({a['name']} {hue}° : {s})")
    okz, dmin = zones_ok(circ)
    if not okz: pb.append(f'différences trop proches (distance mini {dmin:.0f} px < {MIN_DIST} ou cercles qui se touchent)')
    return pb

def render_game(g):
    P = perso(g['monde']); dimg = Image.open(EL + g['monde'] + '/' + g['decor'])
    cfg = MONDES[g['monde']]; sh = not cfg['flottant']
    def items(L): return [dict(img=P[it['name']]['img'], x=it['x'], y=it['y'], h=it['h'], hue=it.get('hue'), flip=it.get('flip'), hidden=it.get('hidden'),
                               shadow=sh and it['name'] not in cfg.get('volants', [])) for it in L]
    sa, ba = render_scene(dimg, items(g['A']), shadow=sh); sb, bb = render_scene(dimg, items(g['B']), shadow=sh)
    circles = []
    for d in g['diffs']:
        a, b = ba[d['idx']], bb[d['idx']]
        circles.append((min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])))
    return sa, sb, circles
