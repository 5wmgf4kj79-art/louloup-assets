"""Lip-sync v2 : on ne colle plus une bouche sur une tête fixe (coins de bouche figés = saccadé).
On recompose la vidéo Kling entière : pour chaque image de la chanson, on choisit l'image Kling dont
TOUT le visage (bouche, coins, joues, menton, tête) correspond à l'ouverture voulue, en préférant
les suites d'images naturelles de Kling (k, k+1, k+2...) et les sauts entre images très proches.
Choix optimal sur toute la chanson (programmation dynamique, comme les « video textures »).
Les rares sauts restants sont adoucis par un fondu guidé par le mouvement (flot optique).
Usage : python lipsync_video.py essai kling.mp4 mesures.json vocals.wav mots.json chanson.mp3 decor.png t0 t1 sortie.mp4"""
import sys, os, json, re, subprocess, cv2, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from lipsync import enveloppe, norme_globale, voyelles, FPS

def lire(src):
    cap = cv2.VideoCapture(src); F = []
    while True:
        ok, f = cap.read()
        if not ok: return F
        F.append(f)

def descripteurs(F, mes):
    a = np.array([m['a'] for m in mes], float); w = np.array([m['w'] for m in mes], float)
    h = np.maximum(np.array([m['h'] for m in mes], float), 1)
    ouv = np.clip((a - 3800) / (24000 - 3800), 0, 1)
    rond = np.where(ouv > 0.05, w / h, 3.0)
    vis = np.array([cv2.resize(cv2.cvtColor(f[150:1080, 480:1440], cv2.COLOR_BGR2GRAY), (48, 46)).astype(np.float32).ravel() / 255 for f in F])
    D = np.sqrt(((vis[:, None, :] - vis[None, :, :]) ** 2).mean(2))
    return ouv, rond, D

def cibles(wav, mots_json, t0, t1):
    """Ouverture voulue image par image : chaque syllabe ouvre puis referme la bouche (articulation),
    l'ouverture max dépend de la voyelle (a > o > é > u) et du volume ; m/b/p = bouche fermée."""
    rms = enveloppe(wav, t0, t1); ref = norme_globale(wav)
    vol = np.convolve(np.clip(rms / ref, 0, 1.2), np.ones(3) / 3, 'same')
    n = len(vol); ouv = np.zeros(n); voy = [''] * n
    PIC = {'A': 0.95, 'O': 0.75, 'E': 0.55, 'U': 0.5}
    mots = [w for seg in json.load(open(mots_json)) for w in seg['w'] if not (w[1] < t0 or w[0] > t1)]
    for m, (s, e, wd) in enumerate(mots):
        txt = wd.strip().lower(); v = voyelles(txt); d = (e - s) / len(v)
        suivant = mots[m + 1][2].strip().lower() if m + 1 < len(mots) else ''
        for j, c in enumerate(v):
            a0, a1 = s + j * d, s + (j + 1) * d
            fin_fermee = (j == len(v) - 1 and re.match(r'[mbp]', suivant)) or (j == 0 and re.match(r'[mbp]', txt))
            for i in range(max(int((a0 - t0) * FPS), 0), min(int((a1 - t0) * FPS) + 1, n)):
                u = np.clip(((i + 0.5) / FPS + t0 - a0) / max(a1 - a0, 1e-3), 0, 1)
                forme = np.sin(np.pi * min(u * 1.25, 1.0)) ** 0.8      # ouvre vite, referme en fin de syllabe
                bas = 0.0 if fin_fermee else 0.12
                ouv[i] = bas + (PIC[c] * np.clip(0.55 + 0.5 * vol[i], 0.6, 1.1) - bas) * forme
                voy[i] = c
    ouv[vol < 0.06] = 0
    return ouv, voy

def choisir(ouv, rond, D, cible, voy):
    K = len(ouv); n = len(cible)
    def local(i):
        c = 8.0 * (ouv - cible[i]) ** 2
        if voy[i] == 'O': c += 0.6 * np.clip(rond - 1.7, 0, None) ** 2
        elif voy[i] in 'AE' and voy[i]: c += 0.3 * np.clip(2.0 - rond, 0, None) ** 2
        return c
    T = 6.0 * D + 0.25 + 60.0 * np.clip(D - 0.12, 0, None)                       # saut = coût visuel + petite pénalité
    idx = np.arange(K - 1); T[idx, idx + 1] = 0.0   # suite naturelle Kling : gratuite
    T[np.arange(K), np.arange(K)] = 0.03     # rester figé : un peu cher
    cost = local(0); back = np.zeros((n, K), int)
    for i in range(1, n):
        tot = cost[:, None] + T; back[i] = tot.argmin(0); cost = tot.min(0) + local(i)
    ch = [int(cost.argmin())]
    for i in range(n - 1, 0, -1): ch.append(int(back[i][ch[-1]]))
    return ch[::-1]

def fondu_flot(a, b, t):
    ga, gb = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
    s = 0.5; sa, sb = cv2.resize(ga, None, fx=s, fy=s), cv2.resize(gb, None, fx=s, fy=s)
    fab = cv2.resize(cv2.calcOpticalFlowFarneback(sa, sb, None, 0.5, 4, 25, 4, 7, 1.5, 0), (a.shape[1], a.shape[0])) / s
    fba = cv2.resize(cv2.calcOpticalFlowFarneback(sb, sa, None, 0.5, 4, 25, 4, 7, 1.5, 0), (a.shape[1], a.shape[0])) / s
    h, w = ga.shape; gx, gy = np.meshgrid(np.arange(w), np.arange(h)); gx = gx.astype(np.float32); gy = gy.astype(np.float32)
    t = np.float32(t)
    wa = cv2.remap(a, (gx + t * fba[..., 0]).astype(np.float32), (gy + t * fba[..., 1]).astype(np.float32), cv2.INTER_LINEAR)
    wb = cv2.remap(b, (gx + (1 - t) * fab[..., 0]).astype(np.float32), (gy + (1 - t) * fab[..., 1]).astype(np.float32), cv2.INTER_LINEAR)
    return cv2.addWeighted(wa, 1 - t, wb, t, 0)

def alpha_vert(f):
    h = cv2.cvtColor(f, cv2.COLOR_BGR2HSV).astype(int)
    vert = (h[..., 0] > 40) & (h[..., 0] < 85) & (h[..., 1] > 90) & (h[..., 2] > 60)
    a = (~vert).astype(np.uint8) * 255
    a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    a[1000:, 1500:] = 0; a[:60, :80] = 0
    return cv2.GaussianBlur(a, (0, 0), 1.2)

def despill(f):
    f = f.astype(int); b, g, r = f[..., 0], f[..., 1], f[..., 2]
    return np.dstack([b, np.minimum(g, np.maximum(r, b) + 10), r]).clip(0, 255).astype(np.uint8)

def positions(ch):
    """Les images tenues deviennent un ralenti (on glisse doucement vers l'image suivante) : jamais de visage figé."""
    n = len(ch); p = np.array(ch, float); i = 0
    while i < n:
        j = i
        while j + 1 < n and ch[j + 1] == ch[i]: j += 1
        L = j - i + 1
        if L > 1:
            fin = 1.0 if (j + 1 < n and ch[j + 1] == ch[i] + 1) else 0.6
            p[i:j + 1] = ch[i] + fin * np.arange(L) / L
        i = j + 1
    return p

def rendre_sequence(F, ch, D):
    p = positions(ch); K = len(F); seq = []
    def img(x):
        a = int(np.floor(x)); t = x - a
        if t < 0.05 or a + 1 >= K: return F[min(a, K - 1)]
        return fondu_flot(F[a], F[a + 1], t)
    for i, x in enumerate(p): seq.append(img(x))
    # raccords (saut dans la vidéo Kling) : 2 images de transition morphées
    for i in range(1, len(ch)):
        if ch[i] != ch[i - 1] and ch[i] != ch[i - 1] + 1:
            pass   # coupe franche entre deux images presque identiques (un morphing ferait des traits fantômes)
    return seq

def essai(kling, mesures, wav, mots, mix, decor, t0, t1, sortie):
    t0, t1 = float(t0), float(t1)
    F = lire(kling); mes = json.load(open(mesures))
    ouv, rond, D = descripteurs(F, mes)
    cible, voy = cibles(wav, mots, t0, t1)
    ch = choisir(ouv, rond, D, cible, voy)
    sauts = [(i, ch[i - 1], ch[i]) for i in range(1, len(ch)) if ch[i] != ch[i - 1] + 1]
    print('images Kling choisies :', ch); print(len(sauts), 'raccords')
    fond = cv2.resize(cv2.imread(decor), (1920, 1080)).astype(np.float32)
    seq = rendre_sequence(F, ch, D)
    tmp = sortie + '.video.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', tmp], stdin=subprocess.PIPE)
    for f in seq:
        al = alpha_vert(f)[..., None].astype(np.float32) / 255
        fr = fond * (1 - al) + despill(f).astype(np.float32) * al
        p.stdin.write(fr.clip(0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-ss', str(t0), '-t', str(t1 - t0), '-i', mix,
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', sortie])
    os.remove(tmp)
    json.dump({'t0': t0, 't1': t1, 'images_kling': ch}, open(sortie + '.json', 'w'))

if __name__ == '__main__' and sys.argv[1] == 'essai':
    essai(*sys.argv[2:])
