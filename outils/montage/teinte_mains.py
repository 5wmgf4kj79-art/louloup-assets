"""Retire les reflets roses / jaunes que le fond vert laisse sur les mains blanches de Louloup (clips HD ×4, 1574×905).
Usage : teinte_mains.py <dossier hd> clip1 clip2 …   (remplace <clip>.mp4 ; l'alpha ne change pas)"""
import cv2, sys, os, numpy as np, subprocess
def corrige(f):
    f = f.astype(np.int16); b, g, r = f[..., 0], f[..., 1], f[..., 2]
    m = np.minimum(r, b); w = np.clip((m - 135) / 30, 0, 1)                    # clair seulement : langue, oreilles et queue grise gardées
    g2 = np.maximum(g, m - 10); f[..., 1] = g + (g2 - g) * w
    g = f[..., 1]; m = np.minimum(r, g); w = np.clip((m - 170) / 25, 0, 1); w[:400] = 0      # jaune : sous la tête (bonnet gardé)
    f[..., 0] = b + (np.maximum(b, m - 28) - b) * w
    return f.clip(0, 255).astype(np.uint8)
if __name__ == '__main__':
    for c in sys.argv[2:]:
        p = f'{sys.argv[1]}/{c}.mp4'; cap = cv2.VideoCapture(p); W, H = int(cap.get(3)), int(cap.get(4)); t = p + '.t.mp4'
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10', '-pix_fmt', 'yuv444p', t], stdin=subprocess.PIPE)
        while True:
            ok, f = cap.read()
            if not ok: break
            ff.stdin.write(corrige(f).tobytes())
        ff.stdin.close(); ff.wait(); os.replace(t, p); print('ok', c)
