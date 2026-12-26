"""Son de la Chanson seule : début coupé (HEAD), phrase du quiz retirée (CUT0 -> CUT1, 4 mesures), fondu de sortie. Usage : audio_j1.py chanson.mp3 sortie.wav"""
import numpy as np, subprocess, sys
SR = 48000; HEAD, CUT0, CUT1, FIN = 2.55, 138.05, 146.13, 138.05 + 13.2
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)
n = int(0.05 * SR); a = x[:int(CUT0 * SR) + n].copy(); b = x[int(CUT1 * SR) - n:].copy(); w = np.linspace(0, 1, 2 * n)[:, None]
a2 = x[int(CUT0 * SR) - n:int(CUT0 * SR) + n]; mid = a2 * (1 - w) + b[:2 * n] * w
y = np.concatenate([a[:int(CUT0 * SR) - n], mid, b[2 * n:]])[int(HEAD * SR):int(FIN * SR)]
f = int(0.03 * SR); y[:f] *= np.linspace(0, 1, f)[:, None]; f = int(2.5 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None]
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'pcm_s16le', sys.argv[2]], input=y.astype(np.float32).tobytes()); print(len(y) / SR)
