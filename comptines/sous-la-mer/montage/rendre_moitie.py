import sys, subprocess, render_chanson as r
out, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '24', '-i', '-',
                       '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
for i in range(a, b): ff.stdin.write(r.render(i / 24).tobytes())
ff.stdin.close(); ff.wait()
