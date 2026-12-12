"""Test avant samedi (3 déc.) : 20 s du début de « Dans l'espace » (Chanson seule) en alternant
plans en pied (montage validé) et gros plans de Louloup qui chante (lip-sync v9), qui bougent dans l'écran."""
import os, sys, subprocess, numpy as np, cv2
R = '/home/user/louloup-assets'
os.environ.setdefault('LOULOUP_WORK', '/home/user/work_espace')
os.environ.setdefault('LOULOUP_CLIPS', f'{R}/comptines/espace/anim/louloup')
os.environ.setdefault('LOULOUP_CLIP_PREFIX', '')
os.environ.setdefault('LOULOUP_ANIM', '/nonexistent')
sys.path.insert(0, f'{R}/outils/montage'); sys.path.insert(0, f'{R}/outils/lipsync')
import render_chanson as RC
from lipsync_fluide import Tete, poser
B = f'{R}/comptines/louloup-bouches'
T0, T1 = 2.38, 23.0
tete = Tete(f'{B}/kling_parle.mp4', f'{B}/ouverture_v2.json', '/home/user/sep_espace/955717e8/chanson/vocals.wav',
            f'{R}/comptines/espace/transcription_chanson_voix.json', T0, T1)
fond = cv2.resize(RC.bg, (1920, 1080), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
ease = lambda x: 0.5 - 0.5 * np.cos(np.pi * np.clip(x, 0, 1))
# gros plans : (début, fin, mouvement)
GP = [(2.38, 5.70, 'rebond'), (9.38, 15.36, 'glisse'), (19.0, 22.26, 'zoom')]
def image(t):
    for a, b, mv in GP:
        if a <= t < b:
            u = (t - a) / (b - a); i = int(round((t - T0) * 24))
            im, al = tete.tete(i)
            if mv == 'rebond': ech, cx, bas = 0.55, 960, 1080 + 8 * np.sin(t * 2 * np.pi * 0.8)
            elif mv == 'glisse': ech, cx, bas = 0.55, 700 + 520 * ease(u), 1080   # de gauche à droite
            else: ech, cx, bas = 0.5 + 0.12 * ease(u), 960, 1080                  # zoom doux
            return poser(fond.copy(), im, al, ech, cx, bas).clip(0, 255).astype(np.uint8)
    return RC.render(t)
out = sys.argv[1]; tmp = out + '.v.mp4'
p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '24', '-i', '-',
                      '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
for i in range(int((T1 - T0) * 24)):
    p.stdin.write(image(T0 + i / 24).tobytes())
p.stdin.close(); p.wait()
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-ss', str(T0), '-t', str(T1 - T0), '-i', f'{R}/comptines/espace/depot/chanson.mp3',
                '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out]); os.remove(tmp)
