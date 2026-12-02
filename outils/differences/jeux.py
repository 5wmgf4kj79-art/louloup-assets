"""Génère les jeux (scènes A/B + 3 différences) à partir des éléments détourés d'un monde."""
import os, glob, random, json, numpy as np, cv2
from PIL import Image
from gfx import render_scene, hue_shift
EL = '/home/user/louloup-assets/comptines/3-differences/elements/'
W, H = 1600, 900
# zones par monde : sol (bas des personnages) et personnages qui volent / nagent
MONDES = {
    'sous-la-mer': dict(decors=['decor_chanson.png', 'decor_quiz.png', 'decor_ombres.png'], flottant=True, ymin=80, ymax=880),
    'dans-la-jungle': dict(decors=['decor_jungle.png'], flottant=False, sol=(640, 880), volants=['perroquet', 'singe'], ymin=60, ymax=880),
    'a-la-ferme': dict(decors=['decor_ferme.png'], flottant=False, sol=(560, 885), volants=[], ymin=60, ymax=885, k=0.8),
    'espace': dict(decors=['decor_espace.png'], flottant=True, ymin=60, ymax=760),
}
_cache = {}
def perso(monde):
    if monde not in _cache:
        d = {}
        for f in sorted(glob.glob(EL + monde + '/perso_*.png')):
            im = Image.open(f).convert('RGBA'); a = np.asarray(im)
            m = a[..., 3] > 128; hsv = cv2.cvtColor(np.ascontiguousarray(a[..., :3]), cv2.COLOR_RGB2HSV)
            sat = float(hsv[..., 1][m].mean()) / 255
            mm = m.astype(np.float32); asym = float(np.abs(mm - mm[:, ::-1]).mean() / max(mm.mean(), 1e-6))
            d[os.path.basename(f)[6:-4]] = dict(img=im, sat=sat, asym=asym)
        _cache[monde] = d
    return _cache[monde]

_dc = {}
def decor_arr(monde, dec):
    if (monde, dec) not in _dc: _dc[(monde, dec)] = np.asarray(Image.open(EL + monde + '/' + dec).convert('RGB').resize((W, H), Image.LANCZOS))
    return _dc[(monde, dec)]

def lab_mean(arr, mask):
    lab = cv2.cvtColor(np.ascontiguousarray(arr[..., :3]), cv2.COLOR_RGB2LAB).astype(np.float32)
    return lab[mask].mean(0)

def best_hue(img, decor_arr, box):
    """Décalage de teinte qui rend le personnage le plus visible : loin du décor autour ET loin de l'original."""
    a = np.asarray(img); m = a[..., 3] > 128; orig = lab_mean(a, m)
    x0, y0, x1, y1 = [int(v) for v in box]; pad = 60
    reg = decor_arr[max(0, y0 - pad):min(H, y1 + pad), max(0, x0 - pad):min(W, x1 + pad)]
    bg = cv2.cvtColor(np.ascontiguousarray(reg[..., :3]), cv2.COLOR_RGB2LAB).astype(np.float32).reshape(-1, 3).mean(0)
    best = None
    for deg in range(60, 301, 30):
        nl = lab_mean(np.asarray(hue_shift(img, deg)), m)
        score = min(np.linalg.norm(nl[1:] - bg[1:]) * 1.0 + abs(nl[0] - bg[0]) * 0.3, np.linalg.norm(nl[1:] - orig[1:]))
        if best is None or score > best[0]: best = (score, deg)
    return best   # (score, degrés)

def size_for(img, area):
    return int(np.sqrt(area * img.height / img.width))

def overlap(b, c, m=24):
    return not (b[2] + m < c[0] or c[2] + m < b[0] or b[3] + m < c[1] or c[3] + m < b[1])

def make_game(monde, rng, n=5, difficile=False, decor=None):
    cfg = MONDES[monde]; P = perso(monde); names = list(P)
    for _ in range(400):
        rng.shuffle(names); pick = names[:n]; extra = names[n] if len(names) > n else None
        dec = decor or rng.choice(cfg['decors'])
        darr = decor_arr(monde, dec)
        area = {3: 115000, 4: 102000, 5: 84000, 6: 70000}[n] * cfg.get('k', 1.0)
        items, boxes = [], []
        ok = True
        for nm in pick + ([extra] if extra else []):
            im = P[nm]['img']; h = size_for(im, area * rng.uniform(0.85, 1.2)); w = int(im.width * h / im.height)
            big = 1.0
            for _t in range(200):
                x = rng.uniform(90 + w * big / 2, W - 90 - w * big / 2)
                vol = cfg['flottant'] or nm in cfg.get('volants', [])
                if vol: y = rng.uniform(cfg['ymin'] + h * big, cfg['ymax'])
                else: y = rng.uniform(*cfg['sol'])
                if y - h * big < cfg['ymin']: continue
                bb = (x - w * big / 2, y - h * big, x + w * big / 2, y)      # place réservée pour la version agrandie
                if all(not overlap(bb, c) for c in boxes): break
            else:
                ok = False; break
            boxes.append(bb); items.append(dict(name=nm, x=x, y=y, h=h))
        if not ok: continue
        # 3 différences sur 3 personnages différents
        main = items[:n]; xtra = items[n] if extra else None
        kinds = ['cache', 'couleur', 'grand', 'ajout'] + (['retourne', 'petit'] if difficile else [])
        rng.shuffle(kinds); chosen = []; used = set()
        for k in kinds:
            if len(chosen) == 3: break
            if k == 'ajout':
                if xtra is None or any(c[0] == 'ajout' for c in chosen): continue
                chosen.append(('ajout', n)); continue
            cand = [i for i in range(n) if i not in used]
            rng.shuffle(cand)
            for i in cand:
                pp = P[main[i]['name']]
                if k == 'couleur':
                    if pp['sat'] < 0.28: continue
                    sc, deg = best_hue(pp['img'], darr, (main[i]['x'] - 150, main[i]['y'] - main[i]['h'], main[i]['x'] + 150, main[i]['y']))
                    if sc < 45: continue
                    main[i]['hue'] = deg
                if k == 'retourne' and pp['asym'] < 0.45: continue
                if k == 'grand':
                    it = main[i]; w2 = boxes[i][2] - boxes[i][0]; h2 = it['h'] * 1.45; w2 *= 1.45
                    bb = (it['x'] - w2 / 2, it['y'] - h2, it['x'] + w2 / 2, it['y'])
                    if bb[0] < 20 or bb[2] > W - 20 or bb[1] < 20 or any(overlap(bb, c, 10) for j, c in enumerate(boxes) if j != i): continue
                chosen.append((k, i)); used.add(i); break
        if len(chosen) < 3: continue
        A = [dict(it) for it in items]; B = [dict(it) for it in items]
        if xtra is not None: A[n]['hidden'] = True; B[n]['hidden'] = True
        diffs = []
        for k, i in chosen:
            side = rng.choice(['A', 'B'])
            if k == 'cache': (B if side == 'B' else A)[i]['hidden'] = True
            elif k == 'ajout': (B if side == 'B' else A)[i]['hidden'] = False
            elif k == 'couleur': B[i]['hue'] = items[i]['hue']; A[i].pop('hue', None)
            elif k == 'grand': B[i]['h'] = items[i]['h'] * 1.45
            elif k == 'petit': B[i]['h'] = items[i]['h'] * 0.62
            elif k == 'retourne': B[i]['flip'] = True
            diffs.append(dict(kind=k, idx=i))
        for it in A: it.pop('hue', None)
        for j, it in enumerate(B):
            if not any(d['kind'] == 'couleur' and d['idx'] == j for d in diffs): it.pop('hue', None)
        return dict(monde=monde, decor=dec, A=A, B=B, diffs=diffs)
    raise RuntimeError('pas de jeu possible')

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
