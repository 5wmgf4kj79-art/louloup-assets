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
from lipsync import enveloppe, norme_globale, voyelles
import re

# ---------- phonèmes français (eSpeak via pip : espeakng-loader + phonemizer-fork) ----------
_CACHE = {}
def phonemes(mot):
    if mot not in _CACHE:
        try:
            import espeakng_loader
            from phonemizer.backend.espeak.wrapper import EspeakWrapper
            EspeakWrapper.set_library(espeakng_loader.get_library_path()); EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
            from phonemizer import phonemize
            _CACHE[mot] = phonemize(mot, language='fr-fr', backend='espeak', strip=True)
        except Exception:
            _CACHE[mot] = None
    return _CACHE[mot]

# classe de bouche par voyelle (API) : ouverture max, et forme (rond / large / neutre)
VOY = {'a': 'A', 'ɑ': 'A', 'ɛ': 'È', 'e': 'E', 'i': 'I', 'o': 'O', 'ɔ': 'O', 'u': 'OU', 'w': 'OU', 'y': 'Y',
       'ø': 'EU', 'œ': 'EU', 'ə': 'Ə'}
PIC = {'A': 1.0, 'È': 0.8, 'E': 0.6, 'I': 0.45, 'O': 0.8, 'OU': 0.55, 'Y': 0.5, 'EU': 0.6, 'Ə': 0.45,
       'U': 0.5}   # U = ancien codage par lettres
ROND = {'O': 1.35, 'OU': 1.2, 'Y': 1.25, 'EU': 1.5}          # largeur/hauteur max (bouche ronde)
LARGE = {'A': 1.9, 'È': 2.1, 'E': 2.1, 'I': 2.2}            # largeur/hauteur min (bouche étirée)

def voyelles_ipa(mot):
    ph = phonemes(mot)
    if not ph:
        return [{'O': 'O', 'E': 'E', 'A': 'A', 'U': 'Ə'}[c] for c in voyelles(mot)], bool(re.match(r'[mbp]', mot))
    v = [VOY[c] for c in ph if c in VOY and not (c == 'w')]   # w = semi-voyelle (« poi »), pas une syllabe
    return (v or ['Ə']), ph[:1] in ('m', 'b', 'p')

def cibles_precises(wav, mots_json, t0, t1, avance=1):
    """Comme les studios : chaque voyelle est calée sur le vrai pic de la voix (pas répartie au hasard dans le mot),
    la bouche s'ouvre 1 image AVANT le son (anticipation), se ferme entre les syllabes et sur m/b/p."""
    rms = enveloppe(wav, t0, t1); ref = norme_globale(wav)
    vol = np.clip(rms / ref, 0, 1.3); n = len(vol)
    vs = np.convolve(vol, [0.25, 0.5, 0.25], 'same')
    ouv = np.zeros(n); voy = [''] * n
    mots = [w for seg in json.load(open(mots_json)) for w in seg['w'] if not (w[1] < t0 or w[0] > t1)]
    for m, (s, e, wd) in enumerate(mots):
        txt = re.sub(r"[^\w'-]", '', wd.strip().lower()); v, bilab = voyelles_ipa(txt)
        a, b = max(int((s - t0) * FPS), 0), min(int((e - t0) * FPS) + 1, n)
        if b - a < 2: continue
        seg = vs[a:b]
        pics = [i for i in range(1, len(seg) - 1) if seg[i] >= seg[i - 1] and seg[i] >= seg[i + 1] and seg[i] > 0.08]
        pics = sorted(sorted(pics, key=lambda i: -seg[i])[:len(v)])
        if len(pics) < len(v):        # pas assez de pics : répartition régulière
            pics = [int((j + 0.5) * (b - a) / len(v)) for j in range(len(v))]
        bornes = [0] + [(pics[j] + pics[j + 1]) // 2 for j in range(len(pics) - 1)] + [b - a]
        suivant = re.sub(r"[^\w'-]", '', mots[m + 1][2].strip().lower()) if m + 1 < len(mots) else ''
        bilab_suiv = voyelles_ipa(suivant)[1] if suivant else False
        # fin réelle du mot = quand la voix retombe sous 30 % du dernier pic (whisper rallonge souvent les mots)
        fin = len(seg)
        for i in range(pics[-1] + 1, len(seg)):
            if seg[i] < 0.3 * seg[pics[-1]]: fin = i; break
        bornes[-1] = min(bornes[-1], fin + 1)
        for j, c in enumerate(v):
            lo, hi, pk = bornes[j], bornes[j + 1], pics[j]
            ferme_debut = j == 0 and bilab
            ferme_fin = j == len(v) - 1 and bilab_suiv
            for i in range(lo, hi):
                if i <= pk: u = (i - lo + 1) / max(pk - lo + 1, 1); bas = 0.0 if ferme_debut else 0.15
                else: u = 1 - (i - pk) / max(hi - pk, 1); bas = 0.0 if ferme_fin else 0.15
                f = 0.5 - 0.5 * np.cos(np.pi * np.clip(u, 0, 1))        # ease in / ease out
                ouv[a + i] = bas + (PIC[c] * np.clip(0.6 + 0.45 * vs[a + i], 0.6, 1.15) - bas) * f
                voy[a + i] = c
    ouv[vs < 0.05] = 0
    if avance:   # anticipation
        ouv = np.concatenate([ouv[avance:], np.zeros(avance)]); voy = voy[avance:] + [''] * avance
    return ouv, voy


PAS = 1.0        # uniquement de vraies images Kling (les fondus entre 2 images dédoublaient les lèvres)
SEUIL_RACCORD = float(os.environ.get('LOULOUP_SEUIL_RACCORD', '0.75'))

def trajet(ouv_k, cible, vmax=0.75, interdit=None, chante=None, rond=None, voy=None, sauts=None):
    K = len(ouv_k); P = np.arange(0, K - 1 + 1e-9, PAS); S = len(P)
    o = np.interp(P, np.arange(K), ouv_k)
    V = np.arange(-vmax, vmax + 1e-9, PAS); nv = len(V); dv = np.round(V / PAS).astype(int)
    n = len(cible); INF = 1e9
    bloque = np.zeros(S) if interdit is None else np.interp(P, np.arange(K), interdit.astype(float)) * 1e6
    rd = np.interp(P, np.arange(K), rond) if rond is not None else np.full(S, 2.0)
    def loc(i):
        c = 30.0 * (o - cible[i]) ** 2 + 40.0 * np.clip(o - cible[i] - 0.1, 0, None) ** 2 + bloque
        if voy is not None and cible[i] > 0.1:
            if voy[i] in ROND: c = c + 8.0 * np.clip(rd - ROND[voy[i]], 0, None) ** 2      # « ou / o / u / eu » : ronde
            elif voy[i] in LARGE: c = c + 5.0 * np.clip(LARGE[voy[i]] - rd, 0, None) ** 2  # « a / è / é / i » : étirée
        return c
    # quand Louloup chante, on préfère que la vidéo Kling « joue » (vitesse ~0,7) : sa bouche bouge naturellement
    pref = lambda i: (0.6 * np.clip(0.6 - np.abs(V), 0, None) ** 2) if (chante is not None and chante[i]) else np.zeros(nv)
    # état = (position, vitesse) ; coût d'accélération + petite préférence pour avancer (aspect naturel)
    acc = 0.2 * (V[:, None] - V[None, :]) ** 2          # [v_prec, v]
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
        if sauts is not None:            # raccords invisibles : entre 2 images Kling presque identiques
            for (s1, s2) in sauts:
                c2 = cost[:, s1] + 0.3; m = c2 < new[:, s2]
                new[m, s2] = c2[m]; arg[m, s2, 0] = np.arange(nv)[m]; arg[m, s2, 1] = s1
        cost = new + loc(i)[None, :] + pref(i)[:, None]; back[i] = arg
    j, s = np.unravel_index(cost.argmin(), cost.shape); path = [s]
    for i in range(n - 1, 0, -1):
        j, s = back[i, j, s]; path.append(s)
    return P[np.array(path[::-1])]

def rendre(F, pos, Dv=None, seuil=None):
    """Images intermédiaires par flot optique, SAUF entre 2 images Kling trop différentes
    (le fondu ferait des dents « fantômes ») : là on prend l'image la plus proche."""
    out = []; K = len(F)
    for x in pos:
        a = int(np.floor(x)); t = x - a
        if Dv is not None and a + 1 < K and Dv[a, a + 1] > seuil:
            a, t = (a + 1, 0.0) if t >= 0.5 else (a, 0.0)
        out.append(F[a] if t < 0.02 or a + 1 >= K else fondu_flot(F[a], F[a + 1], t))
    return out

class Tete:
    """Calcule une fois le trajet dans la vidéo Kling pour [t0, t1] ; tete(i) donne l'image i (BGR + alpha), stabilisée.
    À utiliser dans les montages : on pose ce calque où on veut (et on peut le déplacer / zoomer)."""
    def __init__(self, kling, mesures, wav, mots, t0, t1, vmax=2.5):
        self.t0, self.t1 = t0, t1
        F = lire(kling); self.F = F
        yeux = np.array(json.load(open(os.path.join(os.path.dirname(mesures), 'yeux.json')))['yeux'])
        interdit_k = np.convolve(yeux < 38000, np.ones(5), 'same') > 0      # yeux fermés : on n'y reste pas
        d = json.load(open(mesures)); a = np.array(d['aire_bouche'], float)  # ouverture_v2.json (vérifiée à l'œil)
        lo, hi = np.percentile(a, 2), np.percentile(a, 98); ouv_k = np.clip((a - lo) / (hi - lo), 0, 1)
        ouv_k = np.convolve(np.pad(ouv_k, 1, mode='edge'), [0.25, 0.5, 0.25], 'valid')
        cible, voy = cibles_precises(wav, mots, t0, t1)
        rond = np.array(d['largeur'], float) / np.maximum(np.array(d['hauteur'], float), 1)
        rond = np.where(a > np.percentile(a, 30), rond, 2.5)
        vis = np.array([cv2.resize(cv2.cvtColor(f[150:1080, 480:1440], cv2.COLOR_BGR2GRAY), (48, 46)).astype(np.float32).ravel() / 255 for f in F])
        Dv = np.sqrt(((vis[:, None, :] - vis[None, :, :]) ** 2).mean(2))
        pas_nat = np.mean([Dv[k, k + 1] for k in range(len(F) - 1)])
        sauts = [(int(k1 / PAS), int(k2 / PAS)) for k1 in range(len(F) - 1) for k2 in range(len(F) - 1)
                 if abs(k1 - k2) > 2 and Dv[k1, k2] < SEUIL_RACCORD * pas_nat and not interdit_k[k1] and not interdit_k[k2]]
        g = np.exp(-0.5 * (np.arange(-6, 7) / 1.0) ** 2); g /= g.sum()
        cible = np.convolve(np.pad(cible, 6, mode='edge'), g, 'valid') * 1.2   # bouche bien ouverte
        self.pos = pos = trajet(ouv_k, cible, vmax, interdit_k, cible > 0.05, rond, voy, sauts)
        # stabilisation : la position de la tête (lunettes) suit une trajectoire lissée -> pas de petit saut aux raccords
        tp = json.load(open(os.path.join(os.path.dirname(mesures), 'tete_position.json')))
        tx = np.array([t['x'] for t in tp], float); ty = np.array([t['y'] for t in tp], float)
        hx, hy = np.interp(pos, np.arange(len(tx)), tx), np.interp(pos, np.arange(len(ty)), ty)
        gs = np.exp(-0.5 * (np.arange(-8, 9) / 3.0) ** 2); gs /= gs.sum()
        lisse = lambda v: np.convolve(np.pad(v, 8, mode='edge'), gs, 'valid')
        self.dxs, self.dys = lisse(hx) - hx, lisse(hy) - hy

    def __len__(self): return len(self.pos)

    def tete(self, i):
        i = min(max(i, 0), len(self.pos) - 1)
        f = self.F[int(round(self.pos[i]))]          # jamais de fondu
        M = np.float32([[1, 0, self.dxs[i]], [0, 1, self.dys[i]]])
        f = cv2.warpAffine(f, M, (f.shape[1], f.shape[0]), borderMode=cv2.BORDER_REPLICATE)
        return despill(f), alpha_vert(f)

def poser(fond, im, al, ech, cx, bas):
    """Pose la tête (image Kling 1920x1080 réduite à `ech`) centrée en x=cx, bas de l'image à y=bas."""
    H0, W0 = fond.shape[:2]; W, H = int(1920 * ech), int(1080 * ech)
    X, Y = int(cx - W / 2), int(bas - H)
    al = cv2.resize(al, (W, H), interpolation=cv2.INTER_AREA)[..., None].astype(np.float32) / 255
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
    x0, y0, x1, y1 = max(X, 0), max(Y, 0), min(X + W, W0), min(Y + H, H0)
    sa, si = al[y0 - Y:y1 - Y, x0 - X:x1 - X], im[y0 - Y:y1 - Y, x0 - X:x1 - X]
    fond[y0:y1, x0:x1] = fond[y0:y1, x0:x1] * (1 - sa) + si * sa
    return fond

def essai(kling, mesures, wav, mots, mix, decor, t0, t1, sortie, echelle='0.5', vmax='2.5'):
    t0, t1, ech = float(t0), float(t1), float(echelle)
    T = Tete(kling, mesures, wav, mots, t0, t1, float(vmax))
    fond0 = cv2.resize(cv2.imread(decor), (1920, 1080)).astype(np.float32)
    tmp = sortie + '.video.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', tmp], stdin=subprocess.PIPE)
    for i in range(len(T)):
        im, al = T.tete(i)
        fr = poser(fond0.copy(), im, al, ech, 960, 1080)
        p.stdin.write(fr.clip(0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-ss', str(t0), '-t', str(t1 - t0), '-i', mix,
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', sortie])
    os.remove(tmp)
    json.dump({'t0': t0, 't1': t1, 'positions_kling': [round(float(x), 2) for x in T.pos]}, open(sortie + '.json', 'w'))

if __name__ == '__main__' and sys.argv[1] == 'essai':
    essai(*sys.argv[2:])
