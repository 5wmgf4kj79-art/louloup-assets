"""Début V5 : Louloup avec SA VRAIE BOUCHE (clips 5_chante / 7_parle_ecoute, aucune greffe).
Pour chaque plan 'N:<clip>', on choisit à quelle vitesse le clip avance (toujours vers l'avant, 0,75× à ~1,7× en moyenne,
images entières, jamais de fondu) pour que l'ouverture de SA bouche suive la voix (cibles_precises)."""
import sys, json, numpy as np
sys.path.insert(0, '/home/user/louloup-assets/outils/lipsync'); sys.path.insert(0, '/home/user/work_mer/scripts')
from lipsync_fluide import cibles_precises
import render_chanson as RC
W0 = '/home/user/work_mer'; FPS = 24
L = {(l['clip'], l['i']): l for l in json.load(open(f'{W0}/ls/biblio.json'))}
cible, _ = cibles_precises('/home/user/sep/955717e8/chanson/vocals.wav', f'{W0}/ls/mots_v2.json', 0.0, 20.0)
g = np.exp(-0.5 * (np.arange(-6, 7) / 1.0) ** 2); g /= g.sum()
cible = np.convolve(np.pad(cible, 6, mode='edge'), g, 'valid') * 1.2
def ouv(clip):
    o = np.array([np.clip((L[(clip, i)]['rouge'] - 40) / 180, 0, 1) if L.get((clip, i)) and L[(clip, i)]['ok'] and 'rouge' in L[(clip, i)] else np.nan for i in range(121)])
    ok = ~np.isnan(o); return np.interp(np.arange(121), np.where(ok)[0], o[ok])
PAS = {1: 0.0, 2: 0.2, 0: 0.6}
res = {}; bilan = []
for a, b, k in RC.T:
    if not k.startswith('N:'): continue
    clip = k[2:]; o = ouv(clip); f0, f1 = int(np.ceil(a * FPS - 1e-9)), int(np.ceil(b * FPS - 1e-9))   # images f avec a <= f/24 < b
    n = f1 - f0; n = f1 - f0
    # vitesse CONSTANTE sur tout le plan (Ivan : « ne saccade pas ») : on cherche le départ et la vitesse
    cc = cible[f0:f1]; best = None
    for v in np.arange(0.8, 1.31, 0.05):
        for p0 in range(2, 119):
            path = np.round(p0 + v * np.arange(n)).astype(int)
            if path[-1] > 118: break
            oc = o[path]; sc = np.sum((oc - cc) ** 2) - 0.6 * n * max(np.corrcoef(oc, cc)[0, 1], 0) * np.std(cc) + 2 * abs(v - 1)
            if best is None or sc < best[0]: best = (sc, path)
    path = list(best[1])
    for t, p in enumerate(path): res[f0 + t] = [clip, int(p)]
    oc = o[path]; cc = cible[f0:f1]
    bilan.append((k, a, path[0], path[-1], round((path[-1] - path[0]) / max(n - 1, 1), 2), round(float(np.corrcoef(oc, cc)[0, 1]), 2)))
for x in bilan: print(x)
json.dump(res, open(f'{W0}/ls/natif_v5.json', 'w'))
