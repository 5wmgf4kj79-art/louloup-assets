# Bouche de 5_chante calée sur la voix isolée : toujours vers l'avant (avance 0, 1 ou 2 images), fermée hors de la voix
import numpy as np
OP = np.load(__file__.rsplit('/', 1)[0] + '/op_chante.npy').astype(float)
DB = np.load(__file__.rsplit('/', 1)[0] + '/env_db.npy')
def seq(a, b, S0=14, S1=89):
    A = int(round(a * 24)); N = int(round(b * 24)) - A
    v = np.clip((DB[A:A + N] + 50) / 25, 0, 1); m = np.clip((OP - 490) / 200, 0, 1)
    act = np.nonzero(DB[A:A + N] > -40)[0]
    k0 = int(act[0]); k1 = int(act[-1]) + 1
    n = k1 - k0; L = S1 - S0
    if n > L:   # phrase plus longue que la zone de bouche : vitesse constante (quelques images répétées, réparties)
        path = [int(i * L / (n - 1)) for i in range(n)]; jend = L
        out = [max(0, S0 - k0 + i) for i in range(k0)] + [S0 + p for p in path]
        out += [min(118, S0 + jend + 1 + i) for i in range(N - len(out))]
        return out, float(np.corrcoef(v, m[out])[0, 1])
    INF = 1e9; D = np.full((n + 1, L + 1), INF); P = np.zeros((n + 1, L + 1), int); D[0, 0] = 0
    for k in range(1, n + 1):
        for j in range(L + 1):
            for s, pen in ((1, 0), (2, .02)) + (((0, .5),) if n > L else ()):
                if j - s >= 0 and D[k - 1, j - s] < INF:
                    c = D[k - 1, j - s] + (v[k0 + k - 1] - m[S0 + j]) ** 2 + pen
                    if c < D[k, j]: D[k, j] = c; P[k, j] = s
    jend = L if D[n, L] < INF else int(np.argmin(D[n]))
    j = jend; path = [j]
    for k in range(n, 0, -1): j -= P[k, j]; path.append(j)
    path = path[::-1][1:]
    out = [max(0, S0 - k0 + i) for i in range(k0)] + [S0 + p for p in path]
    out += [min(118, S0 + jend + 1 + i) for i in range(N - len(out))]
    return out, float(np.corrcoef(v, m[out])[0, 1])

def seq2(a, b, S0=14, S1=89, vmax=1.5, vmin=0.75):
    """Noël (12 déc.) : vitesse CONSTANTE pendant la phrase (pas d'alternance 1/2 images = pas d'à-coups),
    la zone où la bouche bouge (14 -> 89) couvre exactement la voix ; avant/après : vitesse 1, images entières, toujours vers l'avant."""
    A = int(round(a * 24)); N = int(round(b * 24)) - A
    act = np.nonzero(DB[A:A + N] > -40)[0]; k0 = int(act[0]); k1 = int(act[-1]) + 1; n = k1 - k0
    v = min(vmax, max(vmin, (S1 - S0) / max(n, 1)))
    j0 = max(S0, S1 - v * n)                      # phrase courte : on commence dans la zone pour finir pile à 89
    out = [int(round(j0 - k0 + i)) for i in range(k0)]
    out += [int(round(j0 + v * i)) for i in range(n)]
    last = out[-1] if out else S1
    out += [min(118, max(last + 1, S1 + 1) + i) for i in range(N - len(out))]
    out = [max(0, min(118, x)) for x in out]
    vv = np.clip((DB[A:A + N] + 50) / 25, 0, 1); m = np.clip((OP - 490) / 200, 0, 1)
    return out, float(np.corrcoef(vv, m[out])[0, 1]), v

# ---------------- 14 déc. (Ivan : « retravaille un peu la synchro labiale du tout début ») ----------------
# seq2 (vitesse constante) suivait mal la voix PARLÉE de l'intro (corrélation 0,2 / 0,35 / -0,2) : la bouche se fermait
# pendant la voix (images 51-52, 63-64, 75-77 du clip) et restait ouverte dans les pauses.
# seq3 = méthode V10 validée (Sous la mer, natif2) : vitesse qui change DOUCEMENT (accélération ≤ 1/8 d'image par image,
# 0,75×-1,5×), toujours vers l'avant, images entières, cible avancée d'1 image, bouche ronde TENUE sur « Loulou »
# (images rondes 78-89 de 5_chante montagne, vitesse jusqu'à 0,375× seulement là).
# Ouverture de la bouche de 5_chante notée à l'œil sur la planche des bouches (0 fermée … 1 grande ouverte) :
OUV_CHANTE = np.zeros(121)     # MONTAGNE (26 déc.) : clip au bonnet, noté à l'œil sur la planche des bouches
for (i0, i1), o in {(14, 14): 0.7, (15, 16): 0.9, (17, 18): 0.95, (19, 19): 0.7, (20, 20): 0.4, (21, 21): 0.5, (22, 24): 0.8, (25, 25): 0.6, (26, 26): 0.5, (27, 27): 0.35, (28, 28): 0.7, (29, 30): 0.85, (31, 33): 0.95, (34, 34): 0.8, (35, 35): 0.6, (36, 36): 0.4, (37, 37): 0.5, (38, 43): 0.95, (44, 45): 0.6, (46, 46): 0.7, (47, 48): 0.9, (49, 49): 0.7, (50, 50): 0.45, (51, 51): 0.35, (52, 52): 0.5, (53, 53): 0.7, (54, 57): 0.95, (58, 58): 0.6, (59, 59): 0.4, (60, 60): 0.3, (61, 61): 0.35, (62, 62): 0.4, (63, 63): 0.8, (64, 67): 0.95, (68, 68): 0.6, (69, 69): 0.35, (70, 70): 0.5, (71, 73): 0.95, (74, 74): 0.45, (75, 75): 0.35, (76, 76): 0.3, (77, 77): 0.35, (78, 78): 0.7, (79, 89): 0.65, (90, 90): 0.3}.items():
    OUV_CHANTE[i0:i1 + 1] = o
ROND_CHANTE = set(range(78, 90))

def seq3(a, b, ronds=(), Q=8):
    """ronds = [(t0, t1)] : mots en « ou / o » (bouche ronde tenue). Renvoie (images, corrélation, vitesse moyenne)."""
    f0 = int(round(a * 24)); n = int(round(b * 24)) - f0
    db = DB[f0:f0 + n + 1]
    c = np.where(db < -33, 0.0, 0.5 + 0.5 * np.clip((db + 30) / 12, 0, 1))      # pause = bouche fermée
    c = np.convolve(np.pad(c, 1, mode='edge'), [0.25, 0.5, 0.25], 'valid')
    c = c[1:n + 1]                                                               # une image d'avance
    zone = np.array([any(t0 <= (f0 + t) / 24 < t1 for t0, t1 in ronds) for t in range(n)])
    QS = np.arange(0, 118 * Q + 1); iq = np.round(QS / Q).astype(int); oq = OUV_CHANTE[iq]
    rok = np.isin(iq, list(ROND_CHANTE))
    VS = np.arange(3, 13); NQ, NV = len(QS), len(VS); INF = 1e18
    def loc(t):
        x = 10 * (oq - c[t]) ** 2 + 10 * np.clip(oq - c[t] - 0.15, 0, None)
        if zone[t]: x = x * 0.2 + np.where(rok, 0, 20.0)
        return x
    cost = np.repeat(loc(0)[:, None], NV, 1) + 0.01 * (VS[None] - Q) ** 2 + np.where(VS[None] >= 6, 0, 50)
    back = np.zeros((n, NQ, NV), np.int8)
    for t in range(1, n):
        new = np.full((NQ, NV), INF); arg = np.zeros((NQ, NV), np.int8)
        for j, v in enumerate(VS):
            for acc in (-1, 0, 1):
                jp = j - acc
                if not 0 <= jp < NV: continue
                src = np.full(NQ, INF); src[v:] = cost[:NQ - v, jp]
                tot = src + (0.03 if acc else 0) + 0.01 * (v - Q) ** 2 + (0 if v >= 6 or zone[t] else 50)
                m = tot < new[:, j]; new[m, j] = tot[m]; arg[m, j] = acc
        cost = new + loc(t)[:, None]; back[t] = arg
    qi, j = np.unravel_index(np.argmin(cost), cost.shape); qs = []
    for t in range(n - 1, -1, -1):
        qs.append(QS[qi])
        if t: acc = back[t, qi, j]; qi -= VS[j]; j -= acc
    path = np.round(np.array(qs[::-1]) / Q).astype(int)
    vit = (path[-1] - path[0]) / max(n - 1, 1)
    return [int(p) for p in path], float(np.corrcoef(OUV_CHANTE[path], c)[0, 1]), vit
