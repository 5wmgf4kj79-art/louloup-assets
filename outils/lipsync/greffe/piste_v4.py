"""Piste « bouche greffée » V4 (4 déc.) : les règles du lip-sync de face (skill lipsync-louloup) appliquées à la greffe.
- tête stabilisée : nez lissé (σ=1), écart des yeux / angle / pose lissés (σ=3) -> la bouche ne tremble pas, ne glisse pas
- bouche greffée sur TOUTES les images des plans chantés (jamais d'alternance greffée / pas greffée = bouche qui « s'efface »)
- trajet dans les images donneuses comme en v9 : image par image (-2…+2), raccords seulement entre bouches quasi identiques
- cible = voix séparée + marqueurs de phrases (mots_v2.json), fermeture dès que la voix retombe (cibles_precises)"""
import os, sys, json, subprocess, numpy as np, cv2
from scipy.ndimage import gaussian_filter1d
sys.path.insert(0, '/home/user/louloup-assets/outils/lipsync'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, '/home/user/work_mer/scripts')
from lipsync_fluide import cibles_precises
from greffe import greffer3
import render_chanson as RC
W0 = '/home/user/work_mer'
VOC = '/home/user/sep/955717e8/chanson/vocals.wav'; MOTS = f'{W0}/ls/mots_v2.json'
FPS = 24
lib = json.load(open(f'{W0}/ls/biblio.json')); L = {(l['clip'], l['i']): l for l in lib}
CLIPS = sorted(set(l['clip'] for l in lib))
def okr(l): return bool(l and l['ok'] and l.get('yeux') and 32 < l['d'] < 42 and abs(l['ang']) < 14 and 0.45 < l['pitch'] < 0.72)
def combler(v):
    v = np.array(v, float); ok = ~np.isnan(v)
    if ok.sum() == 0: return v
    return np.interp(np.arange(len(v)), np.where(ok)[0], v[ok])

# --- repères lissés par clip (tête stabilisée)
TAB = {}
for c in CLIPS:
    n = 121; raw = [L.get((c, i)) for i in range(n)]
    nez = np.array([l['nez'] if l and l['ok'] else [np.nan, np.nan] for l in raw], float)
    bad = np.zeros(n, bool)
    for i in range(n):
        if np.isnan(nez[i, 0]): continue
        vn = [nez[j] for j in (i - 2, i - 1, i + 1, i + 2) if 0 <= j < n and not np.isnan(nez[j, 0])]
        if vn and np.hypot(*(nez[i] - np.median(vn, 0))) > 6: bad[i] = True
    nez[bad] = np.nan
    nez_s = np.stack([gaussian_filter1d(combler(nez[:, k]), 1.0, mode='nearest') for k in range(2)], 1)
    val = np.array([okr(l) for l in raw])
    def pose(k): return gaussian_filter1d(combler([l[k] if v else np.nan for l, v in zip(raw, val)]), 3.0, mode='nearest')
    tab = dict(nez=nez_s, d=pose('d'), ang=pose('ang'), yaw=pose('yaw'), pitch=pose('pitch'))
    okn = [i for i in range(n) if raw[i] and raw[i]['ok'] and not bad[i]]
    box = []
    for i in range(n):
        j = min(okn, key=lambda j: abs(j - i)); b = list(raw[j]['nez_box'])
        b[0] += nez_s[i, 0] - raw[j]['nez'][0]; b[1] += nez_s[i, 1] - raw[j]['nez'][1]; box.append(b)
    tab['box'] = box; TAB[c] = tab

# --- images de Louloup chanté
N = int(RC.CUT0 * FPS)
refs = [(fi, RC.lou_ref(fi / FPS)) for fi in range(N)]
refs = [(fi, r) for fi, r in refs if r is not None]
cible, voy = cibles_precises(VOC, MOTS, 0.0, RC.CUT0)
g = np.exp(-0.5 * (np.arange(-6, 7) / 1.0) ** 2); g /= g.sum()
cible = np.convolve(np.pad(cible, 6, mode='edge'), g, 'valid') * 1.2

# --- donneuses (bouche mesurée sur l'image brute, pose lissée)
DON = ['1_attente_coucou', '2_montre', '5_chante', '6_danse_marche', '7_parle_ecoute']   # pas 3 / 4 : main près du museau
good = []
for c in DON:
    tb = TAB[c]
    for i in range(121):
        l = L.get((c, i))
        if okr(l) and 'rouge' in l and 32 < tb['d'][i] < 42 and abs(tb['ang'][i]) < 14 and 0.45 < tb['pitch'][i] < 0.7: good.append((c, i))
K = len(good); idx = {k: j for j, k in enumerate(good)}
o_d = np.clip((np.array([L[k]['rouge'] for k in good]) - 40) / 180.0, 0, 1)
yaw_d = np.array([TAB[c]['yaw'][i] for c, i in good]); pit_d = np.array([TAB[c]['pitch'][i] for c, i in good])
C640 = np.load(f'{W0}/clips640.npz')
def desc(c, i):
    f = cv2.cvtColor(C640[c][i], cv2.COLOR_BGR2GRAY).astype(np.float32)
    s = 36.0 / TAB[c]['d'][i]; nx, ny = TAB[c]['nez'][i]
    M = np.float32([[s, 0, 20 - s * nx], [0, s, 2 - s * ny]])
    return cv2.warpAffine(f, M, (40, 26)).ravel() / 255
Dsc = np.array([desc(c, i) for c, i in good])
Dv = np.sqrt(((Dsc[:, None] - Dsc[None]) ** 2).mean(2))
nat = [Dv[j, idx[(c, i + 1)]] for j, (c, i) in enumerate(good) if (c, i + 1) in idx]
gap = float(np.median(nat)); SEUIL = 0.9 * gap
TR = np.full((K, K), np.inf)
ok_r = Dv <= SEUIL; TR[ok_r] = 0.3 + 2.0 * Dv[ok_r] / gap          # raccord : seulement entre bouches quasi identiques
for j, (c, i) in enumerate(good):
    for v, cv in ((0, 0.1), (1, 0.0), (-1, 0.05), (2, 0.3), (-2, 0.35)):
        k = idx.get((c, i + v))
        if k is not None: TR[j, k] = min(TR[j, k], cv)
print('donneuses', K, 'écart naturel', round(gap, 4), 'raccords possibles / image', round(ok_r.sum() / K, 1))

# --- chemin optimal
n = len(refs); cost = np.zeros(K); back = np.zeros((n, K), np.int32); prev = None
for t, (fi, (c, i)) in enumerate(refs):
    tb = TAB[c]; cc = cible[fi]
    loc = 30 * (o_d - cc) ** 2 + 40 * np.clip(o_d - cc - 0.1, 0, None) + 300 * ((yaw_d - tb['yaw'][i]) ** 2 + (pit_d - tb['pitch'][i]) ** 2)
    if t == 0 or fi != prev + 1: back[t] = np.argmin(cost); cost = cost.min() + loc
    else:
        tot = cost[:, None] + TR; back[t] = np.argmin(tot, 0); cost = tot[back[t], np.arange(K)] + loc
    prev = fi
ch = np.zeros(n, int); ch[-1] = int(np.argmin(cost))
for t in range(n - 1, 0, -1): ch[t - 1] = back[t][ch[t]]
cs = np.array([cible[fi] for fi, _ in refs]); o_ch = o_d[ch]
coupe = [t for t in range(1, n) if refs[t][0] == refs[t - 1][0] + 1]
rac = sum(1 for t in coupe if good[ch[t]][0] != good[ch[t - 1]][0] or abs(good[ch[t]][1] - good[ch[t - 1]][1]) > 2)
print('images', n, 'corr ouverture/cible', np.corrcoef(o_ch, cs)[0, 1].round(3), 'raccords', rac)
if os.environ.get('DP_ONLY'): sys.exit(0)

# --- rendu (HD 1968 px), greffe sur toutes les images
LS = RC.LS; ech = LS[0] / 640
hd_all = {c: RC.load_hd(RC.HD + c + '.mp4') for c in sorted(set([r[0] for _, r in refs] + [good[k][0] for k in ch]))}
out = f'{W0}/piste_bouche.mp4'
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{LS[0]}x{LS[1]}', '-r', '24', '-i', '-',
                      '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-pix_fmt', 'yuv444p', out], stdin=subprocess.PIPE)
index = {}
for t, (fi, (c, i)) in enumerate(refs):
    dc, di = good[ch[t]]; A, B = TAB[c], TAB[dc]
    img = greffer3(hd_all[c][i], A['nez'][i], A['d'][i], A['ang'][i], A['box'][i],
                   hd_all[dc][di], B['nez'][di], B['d'][di], B['ang'][di], ech)
    p.stdin.write(img.tobytes()); index[fi] = t
p.stdin.close(); p.wait()
json.dump(index, open(out + '.json', 'w'))
json.dump(dict(refs=[[fi, list(r)] for fi, r in refs], donneuses=[list(good[k]) for k in ch], cible=[float(x) for x in cs], ouv=[float(x) for x in o_ch]),
          open(f'{W0}/ls/choix_v4.json', 'w'))
print('ok')
