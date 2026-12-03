"""Piste « bouche greffée » des plans chantés de la chanson (V2, 3 déc.) :
pour chaque image de Louloup chantant, on garde le corps du clip et on greffe le bas du museau d'une image
(du même Louloup en tenue) dont la bouche a l'ouverture voulue par la voix (méthode v9 : cibles_precises + chemin optimal)."""
import os, sys, json, subprocess, numpy as np, cv2
sys.path.insert(0, '/home/user/louloup-assets/outils/lipsync'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, '/home/user/work_mer/scripts')
from lipsync_fluide import cibles_precises
from greffe import greffer2 as greffer
import render_chanson as RC
W0 = '/home/user/work_mer'
VOC = '/home/user/sep/955717e8/chanson/vocals.wav'; MOTS = '/home/user/work_mer/ls/mots_v2.json'   # transcription v2 (vraies paroles en invite, marqueurs de phrases)
FPS = 24
lib = json.load(open(f'{W0}/ls/biblio.json'))
L = {(l['clip'], l['i']): l for l in lib}

# --- images de Louloup chanté dans la chanson
N = int(RC.CUT0 * FPS)
refs = [(fi, RC.lou_ref(fi / FPS)) for fi in range(N)]
refs = [(fi, r) for fi, r in refs if r is not None]
# --- cible d'ouverture (voix séparée)
cible, voy = cibles_precises(VOC, MOTS, 0.0, RC.CUT0)
g = np.exp(-0.5 * (np.arange(-6, 7) / 1.0) ** 2); g /= g.sum()
cible = np.convolve(np.pad(cible, 6, mode='edge'), g, 'valid') * 1.2

# --- repères des images cibles (interpolés dans le clip si les yeux manquent)
def reperes_cible(clip, i):
    def ok(l): return l.get('yeux') and 32 < l['d'] < 42 and abs(l['ang']) < 14 and 0.45 < l['pitch'] < 0.72
    for dd in range(0, 15):
        for j in (i - dd, i + dd):
            l = L.get((clip, j))
            if l and l['ok'] and ok(l):
                if dd == 0: return l
                # même décalage que le nez
                l2 = L.get((clip, i))
                if l2 and l2['ok']:
                    dx = np.array(l2['nez']) - np.array(l['nez'])
                    return dict(l2, og=(np.array(l['og']) + dx).tolist(), od=(np.array(l['od']) + dx).tolist(), yaw=l['yaw'], pitch=l['pitch'], d=l['d'])
                return l
    return None
cibles_rep = [reperes_cible(*r) for _, r in refs]

# --- donneuses
good = [l for l in lib if l.get('yeux') and 32 < l['d'] < 42 and abs(l['ang']) < 14 and 0.45 < l['pitch'] < 0.7
        and l['clip'] not in ('3_reflechit_pouce', '4_applaudit_saute')]   # pas de main près du museau
print('donneuses', len(good))
K = len(good)
o_d = np.clip((np.array([l['rouge'] for l in good]) - 40) / 180.0, 0, 1)
yaw_d = np.array([l['yaw'] for l in good]); pit_d = np.array([l['pitch'] for l in good])
C640 = np.load(f'{W0}/clips640.npz')
def desc(l):   # aspect de la bouche, recadré sur le nez
    f = cv2.cvtColor(C640[l['clip']][l['i']], cv2.COLOR_BGR2GRAY).astype(np.float32)
    s = 36.0 / l['d']; nx, ny = l['nez']
    M = np.float32([[s, 0, 20 - s * nx], [0, s, 2 - s * ny]])
    return cv2.warpAffine(f, M, (40, 26)).ravel() / 255
Dsc = np.array([desc(l) for l in good])
Dv = np.sqrt(((Dsc[:, None] - Dsc[None]) ** 2).mean(2))
idx = {(l['clip'], l['i']): k for k, l in enumerate(good)}
suiv = np.full(K, -1)
for k, l in enumerate(good):
    suiv[k] = idx.get((l['clip'], l['i'] + 1), -1)
# coût de transition
TR = 1.0 + 6.0 * Dv
TR[np.arange(K), np.arange(K)] = 0.25                 # garder la même bouche
for k in range(K):
    if suiv[k] >= 0: TR[k, suiv[k]] = 0.0             # suite naturelle du clip
# --- chemin optimal (Viterbi)
n = len(refs); cost = np.zeros(K); back = np.zeros((n, K), np.int32)
prev_fi = None
for t, (fi, r) in enumerate(refs):
    c = cible[fi]; R = cibles_rep[t]
    loc = 30 * (o_d - c) ** 2 + 40 * np.clip(o_d - c - 0.1, 0, None)
    if R is not None: loc = loc + 300 * ((yaw_d - R['yaw']) ** 2 + (pit_d - R['pitch']) ** 2)
    if t == 0 or fi != prev_fi + 1:     # nouveau plan : pas de contrainte de continuité
        back[t] = np.argmin(cost); cost = cost.min() + loc
    else:
        tot = cost[:, None] + TR; back[t] = np.argmin(tot, 0); cost = tot[back[t], np.arange(K)] + loc
    prev_fi = fi
ch = np.zeros(n, int); ch[-1] = int(np.argmin(cost))
for t in range(n - 1, 0, -1): ch[t - 1] = back[t][ch[t]]
o_ch = o_d[ch]; cs = np.array([cible[fi] for fi, _ in refs])
print('images', n, 'corr ouverture/cible', np.corrcoef(o_ch, cs)[0, 1].round(3), 'sauts', int(sum(1 for t in range(1, n) if ch[t] != ch[t-1] and ch[t] != suiv[ch[t-1]])))

if os.environ.get("DP_ONLY"): sys.exit(0)
# --- rendu de la piste (HD 1968 px)
LS = RC.LS; ech = LS[0] / 640
cache = {}
def hd(clip, i):
    if clip not in cache:
        cache.clear(); cache[clip] = RC.load_hd(RC.HD + clip + '.mp4')
    return cache[clip][i]
# lire chaque clip une fois : on regroupe par clip
hd_all = {}
for clip in sorted(set([r[0] for _, r in refs] + [good[k]['clip'] for k in ch])):
    hd_all[clip] = RC.load_hd(RC.HD + clip + '.mp4')
out = f'{W0}/piste_bouche.mp4'
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{LS[0]}x{LS[1]}', '-r', '24', '-i', '-',
                      '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-pix_fmt', 'yuv444p', out], stdin=subprocess.PIPE)
index = {}; n_saut = 0; n_taille = 0; n_interp = 0
def fiable(t):
    fi, (clip, i) = refs[t]; R = cibles_rep[t]; lt = L[(clip, i)]
    if R is None or not lt['ok'] or not lt.get('yeux'): return False
    voisins = [L.get((clip, j)) for j in (i - 2, i - 1, i + 1, i + 2)]
    vn = [v['nez'] for v in voisins if v and v['ok']]
    return not (vn and np.hypot(*(np.array(lt['nez']) - np.median(vn, 0))) > 6)
FI = [fiable(t) for t in range(len(refs))]
def interp(t):
    # clignement / nez mal vu : repères interpolés entre les images fiables voisines du même plan (max 4 images)
    a = next((u for u in range(t - 1, t - 5, -1) if u >= 0 and FI[u] and refs[t][0] - refs[u][0] == t - u), None)
    b = next((u for u in range(t + 1, t + 5) if u < len(refs) and FI[u] and refs[u][0] - refs[t][0] == u - t), None)
    if a is None or b is None: return None
    w = (t - a) / (b - a); Ra, Rb = cibles_rep[a], cibles_rep[b]
    mix = lambda k: ((1 - w) * np.array(Ra[k]) + w * np.array(Rb[k])).tolist()
    nz = mix('nez'); bx = list(Ra['nez_box']); bx[0] += nz[0] - Ra['nez'][0]; bx[1] += nz[1] - Ra['nez'][1]
    return dict(Ra, og=mix('og'), od=mix('od'), nez=nz, nez_box=bx)
for t, (fi, (clip, i)) in enumerate(refs):
    T = hd_all[clip][i]; R = cibles_rep[t]; D = good[ch[t]]
    lt = L[(clip, i)]; fi_c = cible[fi]
    sauter = R is None or not lt['ok']
    if not FI[t]:
        Ri = interp(t)
        if Ri is not None: R = Ri; sauter = False; n_interp += 1
        elif R is not None and lt['ok']:   # comme en V2 : repères du clip, sauf si le nez saute
            vn = [v['nez'] for v in (L.get((clip, j)) for j in (i - 2, i - 1, i + 1, i + 2)) if v and v['ok']]
            sauter = bool(vn and np.hypot(*(np.array(lt['nez']) - np.median(vn, 0))) > 6)
        else: sauter = True
    if not sauter and lt['ok'] and abs(np.clip((lt.get('rouge', 40) - 40) / 180, 0, 1) - fi_c) < 0.12 and fi_c < 0.15: sauter = True   # sa propre bouche est déjà juste (fermée)
    if not sauter:   # contrôle de taille / angle de l'alignement
        M_, _ = cv2.estimateAffinePartial2D(np.float32([D['og'], D['od'], D['nez']]), np.float32([R['og'], R['od'], R['nez']]))
        sc = np.hypot(M_[0, 0], M_[1, 0]); an = abs(np.degrees(np.arctan2(M_[1, 0], M_[0, 0])))
        if not (0.85 < sc < 1.18 and an < 12): sauter = True; n_taille += 1
    img = T if sauter else greffer(T, R, hd_all[D['clip']][D['i']], D, ech)
    n_saut += sauter
    p.stdin.write(img.tobytes()); index[fi] = t
p.stdin.close(); p.wait()
json.dump(index, open(out + '.json', 'w')); print('images sans greffe', n_saut, 'dont contrôle taille', n_taille, 'repères interpolés', n_interp)
json.dump(dict(refs=[[fi, list(r)] for fi, r in refs], donneuses=[[good[k]['clip'], good[k]['i']] for k in ch], cible=[float(x) for x in cs], ouv=[float(x) for x in o_ch]), open(f'{W0}/ls/choix.json', 'w'))
