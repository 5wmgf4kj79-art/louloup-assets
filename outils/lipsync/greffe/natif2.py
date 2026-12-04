"""Début V6 : Louloup avec SA VRAIE BOUCHE (clips 5_chante / 7_parle_ecoute, aucune greffe).
Le clip avance toujours vers l'avant ; sa vitesse change DOUCEMENT (accélération limitée à 1/8 d'image par image,
vitesse 0,75× à 1,5×) pour que l'ouverture de sa bouche suive la voix. Images entières, jamais de fondu.
Voix séparée (demucs) en retard de 23 ms sur la chanson -> cible avancée d'une image (≈ 1,5 image d'anticipation)."""
import sys, json, numpy as np
sys.path.insert(0, '/home/user/louloup-assets/outils/lipsync'); sys.path.insert(0, '/home/user/work_mer/scripts')
from lipsync_fluide import cibles_precises
import render_chanson as RC
W0 = '/home/user/work_mer'; FPS = 24; Q = 8
L = {(l['clip'], l['i']): l for l in json.load(open(f'{W0}/ls/biblio.json'))}
cible, _ = cibles_precises('/home/user/sep/955717e8/chanson/vocals.wav', f'{W0}/ls/mots_v2.json', 0.0, 21.0)
g = np.exp(-0.5 * (np.arange(-6, 7) / 1.0) ** 2); g /= g.sum()
cible = np.convolve(np.pad(cible, 6, mode='edge'), g, 'valid') * 1.2
cible = np.append(cible[1:], cible[-1])          # une image d'avance
def ouv(clip):
    o = np.array([np.clip((L[(clip, i)]['rouge'] - 40) / 180, 0, 1) if L.get((clip, i)) and L[(clip, i)]['ok'] and 'rouge' in L[(clip, i)] else np.nan for i in range(121)])
    ok = ~np.isnan(o); return np.interp(np.arange(121), np.where(ok)[0], o[ok])
VS = np.arange(6, 13)            # vitesses en 1/8 d'image par image : 0,75× … 1,5×
QS = np.arange(2 * Q, 118 * Q + 1)
def trajet(clip, f0, n):
    o = ouv(clip); oq = o[np.round(QS / Q).astype(int)]; cc = cible[f0:f0 + n]
    NQ, NV = len(QS), len(VS); INF = 1e18
    def loc(c): return 10 * (oq - c) ** 2 + 10 * np.clip(oq - c - 0.15, 0, None)
    cost = np.repeat(loc(cc[0])[:, None], NV, 1) + 0.01 * (VS[None] - Q) ** 2
    back = np.zeros((n, NQ, NV), np.int8)
    for t in range(1, n):
        new = np.full((NQ, NV), INF); arg = np.zeros((NQ, NV), np.int8)
        for j, v in enumerate(VS):
            for acc in (-1, 0, 1):
                jp = j - acc
                if not 0 <= jp < NV: continue
                src = np.full(NQ, INF); src[v:] = cost[:NQ - v, jp]
                tot = src + (0.03 if acc else 0) + 0.01 * (v - Q) ** 2
                m = tot < new[:, j]; new[m, j] = tot[m]; arg[m, j] = acc
        cost = new + loc(cc[t])[:, None]; back[t] = arg
    qi, j = np.unravel_index(np.argmin(cost), cost.shape); qs = []
    for t in range(n - 1, -1, -1):
        qs.append(QS[qi])
        if t: acc = back[t, qi, j]; qi -= VS[j]; j -= acc
    qs = np.array(qs[::-1]); path = np.round(qs / Q).astype(int)
    return path, float(np.corrcoef(o[path], cc)[0, 1]), float(cost.min())
res = {}
for a, b, k in RC.T:
    if not k.startswith('N:'): continue
    f0, f1 = int(np.ceil(a * FPS - 1e-9)), int(np.ceil(b * FPS - 1e-9)); n = f1 - f0
    out = {c: trajet(c, f0, n) for c in ('5_chante', '7_parle_ecoute')}
    clip = k[2:]; path, r, _ = out[clip]
    v = np.diff(path); print(k, a, b, 'corr', round(r, 2), '| autre clip', {c: round(x[1], 2) for c, x in out.items()}, 'images', path[0], '->', path[-1], 'pas', np.bincount(v, minlength=3)[:3])
    for t, p in enumerate(path): res[f0 + t] = [clip, int(p)]
json.dump(res, open(f'{W0}/ls/natif_v6.json', 'w'))
