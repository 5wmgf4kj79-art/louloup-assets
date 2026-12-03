"""Planche de contrôle : bouche (piste greffée) image par image entre t0 et t1, avec cible et mot chanté."""
import sys, json, numpy as np, cv2
sys.argv += []
t0, t1, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
step = int(sys.argv[4]) if len(sys.argv) > 4 else 2
src = open('piste.py').read().split('if os.environ.get("DP_ONLY")')[0]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(src)
ech = RC.LS[0] / 640
idx = {int(k): v for k, v in json.load(open(W0 + '/piste_bouche.mp4.json')).items()}
cap = cv2.VideoCapture(W0 + '/piste_bouche.mp4'); frames = {}
want = set(idx[fi] for fi in idx if t0 * 24 <= fi < t1 * 24)
k = 0
while True:
    ok, f = cap.read()
    if not ok: break
    if k in want: frames[k] = f
    k += 1
mots = [w for s in json.load(open(MOTS)) for w in s.get('w', [])]
def mot(t):
    for w in mots:
        if w[0] - 0.02 <= t < w[1]: return w[2].strip()
    return ''
tiles = []
for t, (fi, (clip, i)) in enumerate(refs):
    if not (t0 * 24 <= fi < t1 * 24) or (fi - int(t0 * 24)) % step: continue
    R = cibles_rep[t] or L[(clip, i)]; nx, ny = np.array(R['nez']) * ech
    f = frames[idx[fi]]; s = int(55 * ech)
    c = f[max(0, int(ny - s * 0.6)):int(ny + s * 1.1), max(0, int(nx - s)):int(nx + s)]
    c = cv2.resize(c, (200, 170))
    cv2.putText(c, f'{fi/24:.2f} c{cible[fi]:.1f}', (3, 14), 0, 0.45, (0, 0, 0), 2); cv2.putText(c, f'{fi/24:.2f} c{cible[fi]:.1f}', (3, 14), 0, 0.45, (255, 255, 255), 1)
    m = mot(fi / 24)
    cv2.putText(c, m, (3, 163), 0, 0.55, (0, 0, 0), 3); cv2.putText(c, m, (3, 163), 0, 0.55, (0, 255, 255), 1)
    tiles.append(c)
while len(tiles) % 10: tiles.append(np.zeros_like(tiles[0]))
rows = [np.hstack(tiles[j:j + 10]) for j in range(0, len(tiles), 10)]
cv2.imwrite(out, np.vstack(rows)); print(len(tiles))
