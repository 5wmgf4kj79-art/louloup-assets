# Incruste les images de Loulou sur le décor + 10 premières secondes de la chanson.
# python compose.py FRAMES_DIR FPS LARGEUR HAUTEUR SORTIE.mp4 [DECOR] [CHANSON]
import subprocess, sys, os
d, fps, w, h, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
here = os.path.dirname(os.path.abspath(__file__))
decor = sys.argv[6] if len(sys.argv) > 6 else os.path.join(here, 'decor_chanson.png')
song = sys.argv[7] if len(sys.argv) > 7 else os.path.join(here, 'chanson.mp3')
n = fps * 10
fc = (f"[1]scale={w*2}:-2,zoompan=z='1+0.035*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={w}x{h}:fps={fps},"
      f"gblur=sigma={w/1920*1.6:.2f}[bg];[bg][0]overlay=shortest=1:format=auto,format=yuv420p[v];"
      f"[2]atrim=0:10,afade=t=out:st=9.4:d=0.6[a]")
cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-pattern_type', 'glob', '-i', os.path.join(d, 'f_*.png'),
       '-loop', '1', '-framerate', str(fps), '-i', decor, '-i', song, '-filter_complex', fc,
       '-map', '[v]', '-map', '[a]', '-t', '10', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17',
       '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out]
subprocess.run(cmd, check=True)
print('COMPOSE OK', out)
