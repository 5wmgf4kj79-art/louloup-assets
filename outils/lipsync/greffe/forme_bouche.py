"""Forme de la bouche ouverte (largeur / hauteur de l'intérieur) image par image, mesurée sur les clips HD.
Petit rapport = bouche RONDE (« ou », « o »)."""
import sys, json, numpy as np, cv2
sys.path.insert(0, '/home/user/work_mer/scripts')
import render_chanson as RC
L = {(l['clip'], l['i']): l for l in json.load(open('biblio.json'))}
ech = RC.LS[0] / 640; res = {}
for clip in sys.argv[1:]:
    fr = RC.load_hd(RC.HD + clip + '.mp4'); out = []
    for i, f in enumerate(fr):
        l = L.get((clip, i))
        if not l or not l['ok']: out.append(None); continue
        nx, ny = np.array(l['nez']) * ech; d = (l.get('d') or 36) * ech
        x0, x1, y0, y1 = int(nx - 0.7 * d), int(nx + 0.7 * d), int(ny + 0.12 * d), int(ny + 0.85 * d)
        c = f[y0:y1, x0:x1].astype(int); b, g, r = c[..., 0], c[..., 1], c[..., 2]
        m = (((r - g > 45) & (r > 110)) | (c.max(2) < 95)).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))      # enlève les traits fins
        n, lab, st, _ = cv2.connectedComponentsWithStats(m)
        if n <= 1: out.append(dict(w=0, h=0, a=0)); continue
        j = 1 + np.argmax(st[1:, 4]); w, h, a = st[j, 2], st[j, 3], st[j, 4]
        out.append(dict(w=int(w), h=int(h), a=int(a)))
    res[clip] = out
    print(clip, 'ok', flush=True)
old = json.load(open('forme.json')) if __import__('os').path.exists('forme.json') else {}
old.update(res); json.dump(old, open('forme.json', 'w'))
