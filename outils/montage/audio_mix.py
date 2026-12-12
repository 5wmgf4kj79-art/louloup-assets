import config as CFG
import subprocess, os, numpy as np
BED = tuple(map(float, os.environ.get('LOULOUP_BED', '125.2,140.2').split(',')))   # fin instrumentale de la chanson (musique de fond)
SR = 48000
def load(path, a=None, b=None):
    cmd = ['ffmpeg', '-v', 'error', '-nostdin']
    if a is not None: cmd += ['-ss', str(a), '-t', str(b - a)]
    cmd += ['-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
_song = None; _vo = None
def mix(out, total, voice, ticks=(), dings=(), bed_vol=0.22, fade_in=0.5, fade_out=2.0):
    global _song, _vo
    if _song is None: _song = load(CFG.CHANSON); _vo = load(CFG.VOIX)
    n = int(total * SR); m = np.zeros((n + SR, 2), np.float32)
    _b = BED if os.environ.get('LOULOUP_BED') else (CFG.BED0, CFG.BED1)   # LOULOUP_BED (3 différences, sous la mer) sinon config
    bed = _song[int(_b[0] * SR):int(_b[1] * SR)] * bed_vol; ov = int(0.5 * SR)
    p = 0
    while p < n:
        b = bed.copy(); b[:ov] *= np.linspace(0, 1, ov)[:, None]; b[-ov:] *= np.linspace(1, 0, ov)[:, None]
        mm = min(len(b), n + SR - p); m[p:p + mm] += b[:mm]; p += len(b) - ov
    fi = int(fade_in * SR); m[:fi] *= np.linspace(0, 1, fi)[:, None]
    fo = int(fade_out * SR); m[n - fo:n] *= np.linspace(1, 0, fo)[:, None]; m[n:] = 0
    for t0, a, b in voice:
        c = _vo[int(a * SR):int(b * SR)].copy(); f = int(0.01 * SR)
        c[:f] *= np.linspace(0, 1, f)[:, None]; c[-f:] *= np.linspace(1, 0, f)[:, None]
        q = int(t0 * SR); m[q:q + len(c)] += c[:max(0, len(m) - q)]
    tt = np.arange(int(0.05 * SR)) / SR
    tick = (np.sin(2 * np.pi * 1800 * tt) * np.exp(-tt * 90) * 0.35).astype(np.float32)
    td = np.arange(int(1.2 * SR)) / SR
    ding = (sum(np.sin(2 * np.pi * f * td) * w for f, w in [(1318, 1), (2637, 0.4), (3951, 0.15)]) * np.exp(-td * 4) * 0.35).astype(np.float32)
    for x in ticks: q = int(x * SR); m[q:q + len(tick)] += tick[:, None]
    for x in dings: q = int(x * SR); m[q:q + len(ding)] += ding[:, None][:max(0, len(m) - q)]
    m = np.clip(m[:n], -1, 1)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'pcm_s16le', out], input=m.tobytes())
