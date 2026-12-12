"""Garde le meilleur moment d'un bruitage (fenêtre la plus forte), avec fondus et volume égalisé.
Usage : python extrait.py bibliotheque/vache.mp3 2.5 sortie.wav"""
import sys, subprocess, numpy as np
SR = 48000
def load(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32).copy()
def extrait(p, dur=2.5):
    a = load(p); n = int(dur * SR)
    if len(a) > n:
        e = np.convolve(a ** 2, np.ones(SR // 10), 'same'); c = np.cumsum(e); s = int(np.argmax(c[n:] - c[:-n]))
        a = a[s:s + n].copy()
    f = int(0.05 * SR); a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    rms = np.sqrt(np.mean(a ** 2)) + 1e-9; pk = np.abs(a).max() + 1e-9; a = a * min(0.12 / rms, 0.9 / pk); return a   # pas de saturation
if __name__ == '__main__':
    a = extrait(sys.argv[1], float(sys.argv[2]))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', sys.argv[3]], input=a.astype(np.float32).tobytes())
