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
