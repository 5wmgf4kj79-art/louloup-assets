"""Début V6 : Louloup avec SA VRAIE BOUCHE (clips 5_chante / 7_parle_ecoute, aucune greffe).
Le clip avance toujours vers l'avant ; sa vitesse change DOUCEMENT (accélération limitée à 1/8 d'image par image,
vitesse 0,75× à 1,5×) pour que l'ouverture de sa bouche suive la voix. Images entières, jamais de fondu.
Voix séparée (demucs) en retard de 23 ms sur la chanson -> cible avancée d'une image (≈ 1,5 image d'anticipation)."""
import sys, os, json, numpy as np
sys.path.insert(0, '/home/user/louloup-assets/outils/lipsync'); sys.path.insert(0, '/home/user/work_mer/scripts')
from lipsync_fluide import cibles_precises
import render_chanson as RC
W0 = os.environ.get('LOULOUP_WORK', '/home/user/work_mer'); FPS = 24; Q = 8   # dossier de travail du thème (ls/mots_v2.json, ls/biblio.json, ls/forme.json)
VOCALS = os.environ.get('LOULOUP_VOCALS', '/home/user/sep/955717e8/chanson/vocals.wav')   # voix séparée par demucs
L = {(l['clip'], l['i']): l for l in json.load(open(f'{W0}/ls/biblio.json'))}
cible, voy = cibles_precises(VOCALS, f'{W0}/ls/mots_v2.json', 0.0, RC.CUT0 + 1)
g = np.exp(-0.5 * (np.arange(-6, 7) / 1.0) ** 2); g /= g.sum()
cible = np.convolve(np.pad(cible, 6, mode='edge'), g, 'valid') * 1.2
cible = np.append(cible[1:], cible[-1])          # une image d'avance
voy = voy[1:] + ['']
# forme de la bouche (largeur / hauteur de l'intérieur, forme_bouche.py) : ronde sur ou / o / u / eu, étirée sur a / è / é / i
FORME = json.load(open(f'{W0}/ls/forme.json'))
from lipsync_fluide import ROND, LARGE
def rapport(clip):
    return np.array([x['w'] / x['h'] if x and x['a'] > 150 and x['h'] > 0 else np.nan for x in FORME[clip]])
def ouv(clip):
    o = np.array([np.clip((L[(clip, i)]['rouge'] - 40) / 180, 0, 1) if L.get((clip, i)) and L[(clip, i)]['ok'] and 'rouge' in L[(clip, i)] else np.nan for i in range(121)])
    ok = ~np.isnan(o); return np.interp(np.arange(121), np.where(ok)[0], o[ok])
W_ROND = 6.0
# À ADAPTER à chaque tenue (mesurer avec forme_bouche.py + regarder la planche). V9 (Ivan) : bouche ronde TENUE pendant tout « Loulou » et tout « plongeon ». Vraies images rondes, yeux ouverts :
ROND_OK = {'5_chante': set(range(78, 88)), '7_parle_ecoute': {35, 36, 37, 72, 73, 74}}
_M = json.load(open(f'{W0}/ls/mots_v2.json'))
MOTS_RONDS = os.environ.get('LOULOUP_MOTS_RONDS', 'oulou,plongeon').split(',')   # À ADAPTER : mots chantés en « ou / o » où la bouche reste ronde tout le mot
ZONES = [(a - 0.06, b - 0.04) for sg in _M for a, b, w in sg['w'] if any(m in w.lower() for m in MOTS_RONDS)]
def en_zone(f): return any(a <= f / FPS < b for a, b in ZONES)
VS = np.arange(3, 13)            # vitesses en 1/8 d'image par image : 0,375× (pour tenir le rond) … 1,5×
QS = np.arange(2 * Q, 118 * Q + 1)
def trajet(clip, f0, n):
    o = ouv(clip); iq = np.round(QS / Q).astype(int); oq = o[iq]; cc = cible[f0:f0 + n]
    rq = np.nan_to_num(rapport(clip)[iq], nan=-1.0)          # -1 = bouche fermée / trop petite : pas de forme
    NQ, NV = len(QS), len(VS); INF = 1e18
    def loc(t):
        c = cc[t]; v = voy[f0 + t]; x = 10 * (oq - c) ** 2 + 10 * np.clip(oq - c - 0.15, 0, None)
        if c > 0.1 and v in ROND: x = x + np.where(rq > 0, W_ROND * np.clip(rq - 1.3, 0, None) ** 2, 0)
        elif c > 0.1 and v in LARGE: x = x + np.where(rq > 0, 3 * np.clip(1.7 - rq, 0, None) ** 2, 0)
        if en_zone(f0 + t): x = x * 0.2 + np.where(np.isin(iq, list(ROND_OK[clip])), 0, 20.0)
        return x
    cost = np.repeat(loc(0)[:, None], NV, 1) + 0.01 * (VS[None] - Q) ** 2
    back = np.zeros((n, NQ, NV), np.int8)
    for t in range(1, n):
        new = np.full((NQ, NV), INF); arg = np.zeros((NQ, NV), np.int8)
        for j, v in enumerate(VS):
            for acc in (-1, 0, 1):
                jp = j - acc
                if not 0 <= jp < NV: continue
                src = np.full(NQ, INF); src[v:] = cost[:NQ - v, jp]
                tot = src + (0.03 if acc else 0) + 0.01 * (v - Q) ** 2 + (0 if v >= 6 or en_zone(f0 + t) else 50)   # très lent seulement pour tenir le rond
                m = tot < new[:, j]; new[m, j] = tot[m]; arg[m, j] = acc
        cost = new + loc(t)[:, None]; back[t] = arg
    qi, j = np.unravel_index(np.argmin(cost), cost.shape); qs = []
    for t in range(n - 1, -1, -1):
        qs.append(QS[qi])
        if t: acc = back[t, qi, j]; qi -= VS[j]; j -= acc
    qs = np.array(qs[::-1]); path = np.round(qs / Q).astype(int)
    r = rapport(clip)[path]; ronds = [t for t in range(n) if voy[f0 + t] in ROND and cc[t] > 0.1]
    trajet.rond = np.nanmean(r[ronds]) if ronds else float('nan')
    return path, float(np.corrcoef(o[path], cc)[0, 1]), float(cost.min())
res = {}
plans = [(a, b, k) for a, b, k in RC.T if k.startswith('N:')]
calc = {}
for a, b, k in plans:
    f0, f1 = int(np.ceil(a * FPS - 1e-9)), int(np.ceil(b * FPS - 1e-9))
    calc[(a, k)] = (f0, {c: trajet(c, f0, f1 - f0) for c in ('5_chante', '7_parle_ecoute')})
# clips imposés (début, validé V6) ; '?' : alternance 5_chante / 7_parle_ecoute, on garde le sens qui suit le mieux la voix
groupes, cur = [], []
for a, b, k in plans:
    if k.startswith('N:?') and cur and abs(cur[-1][1] - a) < 1e-6: cur.append((a, b, k))
    else:
        if cur: groupes.append(cur)
        cur = [(a, b, k)]
groupes.append(cur)
A, B = '5_chante', '7_parle_ecoute'
prec = None
for gr in groupes:
    if not gr[0][2].startswith('N:?'):   # plan imposé, puis les '?' collés alternent en commençant par l'autre clip
        c0 = gr[0][2][2:]; autre = B if c0 == A else A
        choix = [c0] + [(autre, c0)[i % 2] for i in range(len(gr) - 1)]
    else:
        alts = [[(A, B)[i % 2] for i in range(len(gr))], [(B, A)[i % 2] for i in range(len(gr))]]
        choix = max(alts, key=lambda al: sum(calc[(a, k)][1][c][1] for (a, b, k), c in zip(gr, al)))
    force = [any(a <= z0 < b for z0, _ in ZONES) for a, b, k in gr]
    if gr[0][2].startswith('N:?'):   # alternance qui respecte le mieux les plans forcés (5_chante pour tenir le rond)
        alts = [[(A, B)[i % 2] for i in range(len(gr))], [(B, A)[i % 2] for i in range(len(gr))]]
        choix = min(alts, key=lambda al: (sum(f and c != A for f, c in zip(force, al)), -sum(calc[(a, k)][1][c][1] for (a, b, k), c in zip(gr, al))))
    choix = [A if f else c for f, c in zip(force, choix)]
    for i in range(1, len(choix)):   # un plan non forcé ne répète pas le clip d'avant
        if not force[i] and choix[i] == choix[i - 1]: choix[i] = B if choix[i] == A else A
    for (a, b, k), clip in zip(gr, choix):
        f0, out = calc[(a, k)]; path, r, _ = out[clip]
        if abs(a - 1.68) < 1e-6 and clip == '5_chante':   # À ADAPTER (propre à sous la mer) — V8 « Glouglou, glouglou » : la seule vraie bouche en O (images 78-87, sans le clin d'œil de 88+), jouée lentement
            path = np.round(np.linspace(78, 87, len(path))).astype(int); r = float('nan')
        mir = bool(prec and prec[0] == clip and not prec[1] and abs(prec[2] - a) < 1e-6)
        prec = (clip, mir, b)
        trajet(clip, f0, len(path)); zr = [t for t in range(len(path)) if en_zone(f0 + t)]
        print(k, a, b, clip, 'miroir' if mir else '', 'corr', round(r, 2), 'images', path[0], '->', path[-1], 'rond tenu', (sum(path[t] in ROND_OK[clip] for t in zr), len(zr)) if zr else '')
        for t, p in enumerate(path): res[f0 + t] = [clip, int(p), mir]
json.dump(res, open(os.environ.get('LOULOUP_NATIF_OUT', f'{W0}/ls/natif_v10.json'), 'w'))
