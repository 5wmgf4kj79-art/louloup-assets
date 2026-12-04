"""Greffe du bas du museau (bouche) d'une image donneuse du même Louloup en tenue sur l'image cible."""
import cv2, numpy as np
def peau(img):
    c = img.astype(int); b, g, r = c[..., 0], c[..., 1], c[..., 2]
    vert = (g > 140) & (g > r + 40) & (g > b + 40)
    bleu = (b > r + 25) & (b > 100)          # combinaison
    jaune = (r > 150) & (g > 120) & (b < 90)  # gilet
    return ~(vert | bleu | jaune)
def masque(shape, n, d, ech=1.0):
    m = np.zeros(shape[:2], np.float32)
    cv2.ellipse(m, (int(n[0]), int(n[1] + 0.55 * d)), (int(0.95 * d), int(0.62 * d)), 0, 0, 360, 1, -1)
    m[:int(n[1] - 0.25 * d)] = 0
    return m
def greffer(T, LT, D, LD, ech=1.0):
    """T, D : images (même échelle ech par rapport à 640) ; LT, LD : dicts nez/og/od en coordonnées 640."""
    src = np.float32([LD['og'], LD['od'], LD['nez']]) * ech; dst = np.float32([LT['og'], LT['od'], LT['nez']]) * ech
    M, _ = cv2.estimateAffinePartial2D(src, dst)
    h, w = T.shape[:2]
    Dw = cv2.warpAffine(D, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    d = np.hypot(*(np.array(LT['od']) - LT['og'])) * ech; n = np.array(LT['nez']) * ech
    m = masque(T.shape, n, d)
    # on ne pose pas en dehors du visage (ni sur la combinaison ni sur le fond), ni sur le nez
    m *= (peau(T) & peau(Dw)).astype(np.float32)
    x, y, bw, bh = [v * ech for v in LT['nez_box']]
    cv2.rectangle(m, (int(x - 1 * ech), int(y - 3 * ech)), (int(x + bw + 1 * ech), int(y + bh - 1.5 * ech)), 0, -1)
    k = max(1, int(1.5 * ech)) * 2 + 1
    m = cv2.GaussianBlur(cv2.erode(m, np.ones((k, k), np.uint8)), (0, 0), 1.2 * ech)[..., None]
    return (T * (1 - m) + Dw * m).astype(np.uint8)

def zone_museau(img, n, d, nez_box, ech):
    """museau crème + bouche (traits, intérieur, langue) sous le nez : tout ce qui doit être remplacé"""
    c = img.astype(int); b, g, r = c[..., 0], c[..., 1], c[..., 2]
    creme = (r > 190) & (g > 165) & (b > 140) & (r >= g) & (np.abs(g - b) < 45)
    encre = (c.max(2) < 110) | ((r > g + 40) & (r > 110))
    ell = np.zeros(img.shape[:2], np.uint8)
    cv2.ellipse(ell, (int(n[0]), int(n[1] + 0.5 * d)), (int(1.15 * d), int(0.72 * d)), 0, 0, 360, 1, -1)
    ell[:int(n[1] - 0.3 * d)] = 0
    m = ((creme | encre) & (ell > 0)).astype(np.uint8)
    k = max(3, int(2 * ech)) | 1
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((k, k), np.uint8))
    # composante reliée au dessous du nez
    nn, lab, st, _ = cv2.connectedComponentsWithStats(m)
    px, py = int(n[0]), int(min(n[1] + 0.25 * d, img.shape[0] - 1))
    lb = lab[py, px]
    if lb == 0:
        ys, xs = np.where(lab > 0)
        if len(xs) == 0: return m
        j = np.argmin((xs - px) ** 2 + (ys - py) ** 2); lb = lab[ys[j], xs[j]]
    m = (lab == lb).astype(np.uint8)
    # remplir les trous (bouche ouverte, dents)
    h, w = m.shape; ff = m.copy() * 255; msk = np.zeros((h + 2, w + 2), np.uint8); cv2.floodFill(ff, msk, (0, 0), 255)
    return ((m > 0) | (ff == 0)).astype(np.uint8)

def greffer2(T, LT, D, LD, ech=1.0):
    src = np.float32([LD['og'], LD['od'], LD['nez']]) * ech; dst = np.float32([LT['og'], LT['od'], LT['nez']]) * ech
    M, _ = cv2.estimateAffinePartial2D(src, dst)
    h, w = T.shape[:2]
    Dw = cv2.warpAffine(D, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    d = np.hypot(*(np.array(LT['od']) - LT['og'])) * ech; n = np.array(LT['nez']) * ech
    mt = zone_museau(T, n, d, None, ech); md = zone_museau(Dw, n, d, None, ech)
    m = (mt | md).astype(np.float32)
    k = max(3, int(1.5 * ech)) | 1
    m = cv2.dilate(m, np.ones((k, k), np.uint8))
    m *= (peau(T) & peau(Dw)).astype(np.float32)
    x, y, bw, bh = [v * ech for v in LT['nez_box']]
    cv2.rectangle(m, (int(x - 1 * ech), int(y - 3 * ech)), (int(x + bw + 1 * ech), int(y + bh - 1.5 * ech)), 0, -1)
    m = cv2.GaussianBlur(m, (0, 0), 0.9 * ech)[..., None]
    return (T * (1 - m) + Dw * m).astype(np.uint8)

def greffer3(T, nT, dT, aT, boxT, D, nD, dD, aD, ech=1.0):
    """V4 : alignement par le nez + échelle et angle LISSÉS (pas les pupilles image par image, qui tremblent)."""
    nT = np.array(nT) * ech; nD = np.array(nD) * ech
    M = cv2.getRotationMatrix2D((float(nD[0]), float(nD[1])), -(aT - aD), dT / dD)
    M[:, 2] += nT - nD
    h, w = T.shape[:2]
    Dw = cv2.warpAffine(D, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    d = dT * ech
    mt = zone_museau(T, nT, d, None, ech); md = zone_museau(Dw, nT, d, None, ech)
    m = (mt | md).astype(np.float32)
    k = max(3, int(1.5 * ech)) | 1
    m = cv2.dilate(m, np.ones((k, k), np.uint8))
    m *= (peau(T) & peau(Dw)).astype(np.float32)
    x, y, bw, bh = [v * ech for v in boxT]
    cv2.rectangle(m, (int(x - 1 * ech), int(y - 3 * ech)), (int(x + bw + 1 * ech), int(y + bh - 1.5 * ech)), 0, -1)
    m = cv2.GaussianBlur(m, (0, 0), 0.9 * ech)[..., None]
    return (T * (1 - m) + Dw * m).astype(np.uint8)
