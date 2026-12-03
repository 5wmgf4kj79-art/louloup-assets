"""Lip-sync v3 « fluide » (après 2 refus d'Ivan : trop coupé, trop saccadé).
Principe des studios : jamais de coupe, des mouvements de bouche lents et liés (« ease in / ease out »),
on n'articule pas chaque syllabe mais les voyelles fortes.
- On se promène DANS la vidéo Kling, en avant ou en arrière, à vitesse variable et douce (pas de saut possible).
- Position continue (quarts d'image) ; vitesse max limitée ; accélération pénalisée => mouvement lié.
- Les images intermédiaires sont fabriquées par flot optique entre 2 images voisines de Kling (quasi identiques).
- Cible d'ouverture lissée (≈ 0,25 s) : la bouche bouge moins souvent et plus doucement.
Usage : python lipsync_fluide.py essai kling.mp4 mesures.json vocals.wav mots.json chanson.mp3 decor.png t0 t1 sortie.mp4 [echelle] [vitesse_max]"""
import sys, os, json, subprocess, cv2, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from lipsync import FPS
from lipsync_video import lire, cibles, fondu_flot, alpha_vert, despill

PAS = 0.25

def trajet(ouv_k, cible, vmax=0.75, interdit=None, chante=None):
    K = len(ouv_k); P = np.arange(0, K - 1 + 1e-9, PAS); S = len(P)
    o = np.interp(P, np.arange(K), ouv_k)
    V = np.arange(-vmax, vmax + 1e-9, PAS); nv = len(V); dv = np.round(V / PAS).astype(int)
    n = len(cible); INF = 1e9
    bloque = np.zeros(S) if interdit is None else np.interp(P, np.arange(K), interdit.astype(float)) * 1e6
    loc = lambda i: 10.0 * (o - cible[i]) ** 2 + bloque
    # quand Louloup chante, on préfère que la vidéo Kling « joue » (vitesse ~0,7) : sa bouche bouge naturellement
    pref = lambda i: (0.6 * np.clip(0.6 - np.abs(V), 0, None) ** 2) if (chante is not None and chante[i]) else np.zeros(nv)
    # état = (position, vitesse) ; coût d'accélération + petite préférence pour avancer (aspect naturel)
    acc = 0.8 * (V[:, None] - V[None, :]) ** 2          # [v_prec, v]
    cost = np.tile(loc(0), (nv, 1)); back = np.zeros((n, nv, S, 2), np.int32)
    for i in range(1, n):
        new = np.full((nv, S), INF); arg = np.zeros((nv, S, 2), np.int32)
        for j, d in enumerate(dv):           # nouvelle vitesse
            # arriver en s depuis s-d avec une vitesse précédente quelconque
            tot = cost + acc[:, j][:, None]  # [v_prec, S_prev]
            best = tot.min(0); bi = tot.argmin(0)
            src = np.arange(S) - d; ok = (src >= 0) & (src < S)
            new[j, ok] = best[src[ok]] + 0.02 * (V[j] < 0)
            arg[j, ok, 0] = bi[src[ok]]; arg[j, ok, 1] = src[ok]
        cost = new + loc(i)[None, :] + pref(i)[:, None]; back[i] = arg
    j, s = np.unravel_index(cost.argmin(), cost.shape); path = [s]
    for i in range(n - 1, 0, -1):
        j, s = back[i, j, s]; path.append(s)
    return P[np.array(path[::-1])]

def rendre(F, pos):
    out = []; K = len(F)
    for x in pos:
        a = int(np.floor(x)); t = x - a
        out.append(F[a] if t < 0.02 or a + 1 >= K else fondu_flot(F[a], F[a + 1], t))
    return out

def essai(kling, mesures, wav, mots, mix, decor, t0, t1, sortie, echelle='0.5', vmax='0.75'):
    t0, t1, ech, vmax = float(t0), float(t1), float(echelle), float(vmax)
    F = lire(kling)
    a = np.array(json.load(open(mesures))['aire_bouche'], float)   # ouverture_v2.json (mesure vérifiée à l'œil)
    lo, hi = np.percentile(a, 2), np.percentile(a, 98); ouv_k = np.clip((a - lo) / (hi - lo), 0, 1)
    ouv_k = np.convolve(np.pad(ouv_k, 1, mode='edge'), [0.25, 0.5, 0.25], 'valid')
    cible, _ = cibles(wav, mots, t0, t1)
    g = np.exp(-0.5 * (np.arange(-6, 7) / 2.5) ** 2); g /= g.sum()
    cible = np.convolve(np.pad(cible, 6, mode='edge'), g, 'valid') * 1.15   # plus lent, plus doux
    yeux = np.array(json.load(open(os.path.join(os.path.dirname(mesures), 'yeux.json')))['yeux'])
    interdit = np.convolve(yeux < 38000, np.ones(5), 'same') > 0      # yeux fermés : on n'y reste pas
    pos = trajet(ouv_k, cible, vmax, interdit, cible > 0.05)
    print('vitesse moy %.2f max %.2f' % (np.abs(np.diff(pos)).mean(), np.abs(np.diff(pos)).max()))
    seq = rendre(F, pos)
    fond = cv2.resize(cv2.imread(decor), (1920, 1080)).astype(np.float32)
    W, H = int(1920 * ech), int(1080 * ech); X, Y = (1920 - W) // 2, 1080 - H
    tmp = sortie + '.video.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', tmp], stdin=subprocess.PIPE)
    for f in seq:
        al = alpha_vert(f); im = despill(f)
        al = cv2.resize(al, (W, H), interpolation=cv2.INTER_AREA)[..., None].astype(np.float32) / 255
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
        fr = fond.copy(); fr[Y:Y + H, X:X + W] = fr[Y:Y + H, X:X + W] * (1 - al) + im * al
        p.stdin.write(fr.clip(0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-ss', str(t0), '-t', str(t1 - t0), '-i', mix,
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', sortie])
    os.remove(tmp)
    json.dump({'t0': t0, 't1': t1, 'positions_kling': [round(float(x), 2) for x in pos]}, open(sortie + '.json', 'w'))

if __name__ == '__main__' and sys.argv[1] == 'essai':
    essai(*sys.argv[2:])
