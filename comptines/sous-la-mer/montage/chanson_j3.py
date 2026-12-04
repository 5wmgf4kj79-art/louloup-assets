"""J3 « Chanson + quiz » (sous la mer) — partie CHANSON, sans sous-titres.
Images 0..2445 (avant la phrase du quiz) = celles de J1 V10 validée (déjà rendues : v10a.mp4 + v10b.mp4).
Ensuite la phrase du quiz « Maintenant, petit malin, réponds aux questions de Loulou, à la fin ! » (absente de J1) :
3 plans vraie bouche (natif2.py, bouche ronde tenue sur « Loulou ») puis la fête avec les 8 amis, jusqu'à 113 s
(fondu enchaîné d'1 s vers le quiz fait par ffmpeg au montage final).
Usage : python3 chanson_j3.py sortie.mp4"""
import sys, json, subprocess, cv2
sys.path.insert(0, '/home/user/work_mer/scripts')
import render_chanson as RC          # = render_chanson_v10.py
FPS = 24
SONG_END, XF = 112.0, 1.0
COPIE = 2446                          # images i/24 < CUT0 (101.88) : identiques à J1 V10
AMIS = '5_tortue,6_meduse,7_etoile_de_mer,8_dauphin,1_poisson_clown,2_pieuvre,3_baleine,4_crabe'
NOUV = [(101.88, 103.80, 'N:?P'),     # « Maintenant, »
        (103.80, 107.20, 'N:?Q'),     # « petit malin, réponds aux questions de Loulou, » (bouche ronde tenue sur Loulou)
        (107.20, 110.20, 'N:?R'),     # « à la fin ! » + note tenue
        (110.20, SONG_END + XF + 0.5, f'F:6_danse_marche:0:1.0:{AMIS}')]   # fête finale avant le quiz
RC.T = [e for e in RC.T_BRUT if e[1] <= RC.CUT0 + 1e-6] + NOUV
RC.NATIF.update({int(k): tuple(v) for k, v in json.load(open('/home/user/work_mer/ls/natif_j3_fin.json')).items()})
dern = [e for e in RC.T_BRUT if e[2].startswith('N:')][-1]
alt = {'M': 'L', 'L': 'M'}; f = RC.FRAMING[dern]
for e in NOUV[:3]:
    f = alt[f]; RC.FRAMING[e] = f

if __name__ == '__main__':
    out = sys.argv[1]; fin = int(round((SONG_END + XF) * FPS))
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    n = 0
    for src in ('/home/user/work_mer/v10a.mp4', '/home/user/work_mer/v10b.mp4'):
        cap = cv2.VideoCapture(src)
        while n < COPIE:
            ok, im = cap.read()
            if not ok: break
            ff.stdin.write(im.tobytes()); n += 1
    assert n == COPIE, n
    for i in range(COPIE, fin):
        ff.stdin.write(RC.render(i / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print(out, fin, 'images')
