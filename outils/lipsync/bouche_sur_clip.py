"""Modèle de bouches Kling transposé sur Louloup en tenue (méthode de départ, 3 déc.) :
efface la bouche d'origine du clip (couleur du museau) et pose la bouche Kling choisie (v9), déformée selon la tête (verres + nez)."""
import cv2, numpy as np, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from suivi_tete import reperes
from preparer_bouches import nez as nez_kling

def remplir_trous(m):
    h, w = m.shape; ff = m.copy(); msk = np.zeros((h + 2, w + 2), np.uint8)
    cv2.floodFill(ff, msk, (0, 0), 255); return m | cv2.bitwise_not(ff)

def pts_kling(f):
    r = reperes(f)
    if r is None: return None
    gl, dr, _ = r; x, y, yb = nez_kling(f)
    return np.float32([gl, dr, [x, (y + yb) / 2]])

def bouche_kling(f, d=None):
    """masque de la bouche (traits + intérieur + dents) sous le nez, image Kling 1920x1080.
    d = écart des verres (si les verres ne sont pas trouvés, ex. yeux fermés : donner la médiane ≈ 397)"""
    x, y, yb = nez_kling(f)
    if d is None: gl, dr, _ = reperes(f); d = dr[0] - gl[0]
    c = f.astype(int); b, g, r = c[..., 0], c[..., 1], c[..., 2]
    encre = (c.max(2) < 120) | ((r - g > 40) & (r > 120))
    zone = np.zeros(encre.shape, np.uint8)
    cv2.ellipse(zone, (int(x), int(yb + 0.15 * d)), (int(0.52 * d), int(0.37 * d)), 0, 0, 360, 255, -1)
    zone[:int(yb + 4), int(x - 0.22 * d):int(x + 0.22 * d)] = 0          # pas le nez (les coins du sourire remontent)
    zone[:int(yb - 0.12 * d)] = 0
    m = (encre & (zone > 0)).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    m = remplir_trous(m)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n <= 1: return m
    # seulement la bouche : la composante la plus proche du point sous le nez (pas le menton, pas les joues)
    px, py = x, yb + 0.1 * d
    def dist(j):
        ys, xs = np.where(lab == j); return np.min(np.hypot(xs - px, ys - py)) - 1e-4 * st[j, 4]
    i = min(range(1, n), key=dist)
    return np.where(lab == i, 255, 0).astype(np.uint8)

def effacer_bouche(img, pts):
    """img : clip agrandi ; pts : verres + nez dans img. Retourne l'image sans bouche + le masque effacé."""
    gl, dr, nz = pts; d = np.hypot(*(dr - gl))
    c = img.astype(int); b, g, r = c[..., 0], c[..., 1], c[..., 2]
    encre = (c.max(2) < 130) | ((r - g > 35) & (r > 120)) | ((r > 200) & (b > 150) & (g < 170))   # traits, langue rose
    zone = np.zeros(img.shape[:2], np.uint8)
    cv2.ellipse(zone, (int(nz[0] - 0.12 * d), int(nz[1] + 0.42 * d)), (int(0.55 * d), int(0.34 * d)), 0, 0, 360, 255, -1)
    cv2.circle(zone, (int(nz[0]), int(nz[1])), int(0.2 * d), 0, -1)          # pas le nez
    m = (encre & (zone > 0)).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((5, 5), np.uint8))
    m = remplir_trous(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)))
    m = m & zone
    out = cv2.inpaint(img, m, 5, cv2.INPAINT_TELEA)
    return out, m

def ancre_clip(m, pts):
    """haut-centre de la bouche d'origine (masque effacé) = là où poser la nouvelle bouche"""
    gl, dr, nz = pts; d = np.hypot(*(dr - gl))
    ys, xs = np.where(m > 0)
    if len(xs) < 30: return np.array([nz[0] - 0.08 * d, nz[1] + 0.15 * d])
    top = np.percentile(ys, 8); cx = (np.percentile(xs, 5) + np.percentile(xs, 95)) / 2
    return np.array([cx, top])

def poser_bouche(img, pts, kf, ancre, ecrase=0.8, kmask=None):
    """pose la bouche Kling kf : échelle = écart des verres, angle = ligne des verres, ancrée sur la bouche d'origine.
    ecrase : la tête est souvent de 3/4 -> bouche un peu moins large."""
    kmask = bouche_kling(kf) if kmask is None else kmask
    kr = reperes(kf); kgl, kdr, _ = kr; x, y, yb = nez_kling(kf)
    gl, dr, nz = pts
    s = np.hypot(*(dr - gl)) / np.hypot(*(kdr - kgl))
    ang = np.arctan2(dr[1] - gl[1], dr[0] - gl[0]) - np.arctan2(kdr[1] - kgl[1], kdr[0] - kgl[0])
    ka = np.array([x, yb + 6.0])                       # haut-centre de la bouche Kling (sous le nez)
    c, si = np.cos(ang), np.sin(ang)
    A = np.array([[c * s * ecrase, -si * s], [si * s * ecrase, c * s]])
    t = ancre - A @ ka
    M = np.float32(np.hstack([A, t[:, None]]))
    h, w = img.shape[:2]
    wb = cv2.warpAffine(kf, M, (w, h), flags=cv2.INTER_AREA)
    wm = cv2.warpAffine(kmask, M, (w, h), flags=cv2.INTER_LINEAR)
    wm = cv2.GaussianBlur(wm, (0, 0), 1.0).astype(np.float32)[..., None] / 255
    return (img * (1 - wm) + wb * wm).astype(np.uint8)
