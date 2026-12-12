"""Synchronisation des lèvres de Louloup (méthode « studio » : formes de bouche + marionnette).
1) timeline(voix.wav, mots.json, t0, t1) : choisit une bouche par image (24 i/s) d'après
   - le volume de la voix seule (chanson : voix séparée avec demucs ; voix off : le MP3 directement)
   - les voyelles des mots (whisper) : « ou / o » = bouche ronde, « i / é » = dents, « a » = grande ouverte
   - m / b / p en début de mot = bouche fermée
   Chaque bouche reste au moins 2 images (max 12 changements/s) : c'est ce qui rend le mouvement fluide.
2) Marionnette : tête fixe + bouches collées + clignements + balancement doux de la tête en rythme.
Usage test : python lipsync.py essai voix.wav mots.json audio_mix.mp3 decor.png t0 t1 sortie.mp4"""
import sys, os, json, math, subprocess, re, cv2, numpy as np

FPS = 24
DOSSIER = os.environ.get('LOULOUP_MARIONNETTE', os.path.join(os.path.dirname(__file__), '../../comptines/louloup-bouches/marionnette'))

def enveloppe(wav, t0, t1):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-ss', str(t0), '-to', str(t1), '-i', wav,
                          '-af', 'highpass=f=150,lowpass=f=4000', '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.float32); hop = 16000 // FPS
    n = len(a) // hop
    rms = np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2)) for i in range(n)])
    return rms

def norme_globale(wav):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-i', wav, '-af', 'highpass=f=150,lowpass=f=4000',
                          '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32); hop = 16000 // FPS
    r = np.sqrt(np.mean(a[:len(a) // hop * hop].reshape(-1, hop) ** 2, 1))
    return np.percentile(r[r > r.max() * 0.05], 90)

def voyelles(mot):
    m = mot.lower()
    m = re.sub(r'eau|au|ou|o|ô|on|om', 'O', m)
    m = re.sub(r'ai|é|è|ê|ei|i|y|ez|er\b', 'E', m)
    m = re.sub(r'an|en|am|a|à|in|un', 'A', m)
    m = re.sub(r'u|eu|e', 'U', m)
    v = [c for c in m if c in 'OEAU']
    return v or ['A']

def timeline(wav, mots_json, t0, t1):
    rms = enveloppe(wav, t0, t1); ref = norme_globale(wav)
    o = np.clip(rms / ref, 0, 1.3)
    o = np.convolve(o, [0.25, 0.5, 0.25], 'same')
    n = len(o); voy = ['A'] * n; ferme = np.zeros(n, bool)
    mots = [w for seg in json.load(open(mots_json)) for w in seg['w']]
    for s, e, w in mots:
        if e < t0 or s > t1: continue
        v = voyelles(w.strip()); dur = (e - s) / len(v)
        for j, c in enumerate(v):
            a, b = int((s + j * dur - t0) * FPS), int((s + (j + 1) * dur - t0) * FPS)
            for i in range(max(a, 0), min(b + 1, n)): voy[i] = c
        if re.match(r"\s*[mbp]", w.lower()):
            i = int((s - t0) * FPS)
            if 0 <= i < n: ferme[i] = True
    tab = {'O': ['O_petit', 'O_moyen', 'O_grand'], 'E': ['E_dents', 'A_petit', 'A_moyen'],
           'A': ['A_petit', 'A_moyen', 'A_grand'], 'U': ['O_petit', 'A_petit', 'O_moyen']}
    res = []
    for i in range(n):
        if o[i] < 0.12 or ferme[i]: res.append('X_ferme'); continue
        lvl = 0 if o[i] < 0.35 else 1 if o[i] < 0.7 else 2
        res.append(tab[voy[i]][lvl])
    # tenir chaque bouche au moins 2 images
    out = res[:]; i = 0
    while i < n:
        j = i
        while j + 1 < n and res[j + 1] == res[i]: j += 1
        if j == i and i + 1 < n: out[i + 1] = out[i]; i += 2
        else: i = j + 1
    return out

class Marionnette:
    def __init__(self, dossier=DOSSIER, hauteur=1080):
        self.info = json.load(open(f'{dossier}/marionnette.json'))
        t = cv2.imread(f'{dossier}/tete.png', -1)
        ys, xs = np.where(t[..., 3] > 10); self.box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        x0, y0, x1, y1 = self.box
        c = lambda im: im[y0:y1, x0:x1].astype(np.float32)
        self.tete = c(t)
        self.bouches = {os.path.basename(p)[:-4]: c(cv2.imread(f'{dossier}/bouches/{p}', -1)) for p in os.listdir(f'{dossier}/bouches')}
        self.cligne = c(cv2.imread(f'{dossier}/clignement.png', -1))

    @staticmethod
    def colle(dst, src):
        a = src[..., 3:] / 255
        dst[..., :3] = dst[..., :3] * (1 - a) + src[..., :3] * a

    def image(self, bouche, cligne=0.0):
        im = self.tete.copy()
        self.colle(im, self.bouches[bouche])
        if cligne > 0:
            s = self.cligne.copy(); s[..., 3] *= cligne; self.colle(im, s)
        return im

def balance(im, t, bpm=100, amp=1.0):
    """Mouvement doux de la tête : léger balancement + rebond sur le tempo."""
    h, w = im.shape[:2]; f = bpm / 60
    ang = amp * 2.2 * math.sin(2 * math.pi * t * f / 2)
    dy = amp * 10 * abs(math.sin(math.pi * t * f))
    M = cv2.getRotationMatrix2D((w / 2, h), ang, 1.0); M[1, 2] -= dy
    return cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))

def clignements(n, seed=3):
    rng = np.random.default_rng(seed); c = np.zeros(n); i = int(FPS * 1.5)
    while i < n - 3:
        c[i] = 0.5; c[i + 1] = 1; c[i + 2] = 1; c[i + 3] = 0.5
        i += int(FPS * rng.uniform(2.5, 4.5))
    return c

def essai(wav, mots, mix, decor, t0, t1, sortie, bpm=76):
    t0, t1, bpm = float(t0), float(t1), float(bpm)
    bouches = timeline(wav, mots, t0, t1); n = len(bouches)
    mar = Marionnette(); cl = clignements(n)
    fond = cv2.resize(cv2.imread(decor), (1920, 1080)).astype(np.float32)
    x0, y0, x1, y1 = mar.box; ech = 1.0
    tmp = sortie + '.video.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', tmp], stdin=subprocess.PIPE)
    for i, b in enumerate(bouches):
        tete = balance(mar.image(b, cl[i]), i / FPS, bpm)
        fr = fond.copy()
        reg = fr[y0:y1, x0:x1]; Marionnette.colle(reg, tete)
        p.stdin.write(fr.clip(0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-ss', str(t0), '-t', str(t1 - t0), '-i', mix,
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', sortie])
    os.remove(tmp)
    from collections import Counter
    print(n, 'images', Counter(bouches).most_common())

if __name__ == '__main__' and sys.argv[1] == 'essai':
    essai(*sys.argv[2:])
