"""Prépare les éléments du jeu des 3 différences : personnages détourés (PNG) + décors, par monde.
Sortie : comptines/3-differences/elements/<monde>/{perso_*.png, decor_*.png}"""
import os, sys, shutil, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from gfx import cut_green
R = '/home/user/louloup-assets/comptines/'; OUT = R + '3-differences/elements/'
def out(monde): d = OUT + monde + '/'; os.makedirs(d, exist_ok=True); return d

def clean_alpha(im, keep_frac=0.03):
    a = np.asarray(im.getchannel('A')); m = (a > 128).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 1:
        big = st[1:, cv2.CC_STAT_AREA].max(); keep = st[:, cv2.CC_STAT_AREA] >= big * keep_frac; keep[0] = False
        a = np.where(keep[lab], a, 0).astype(np.uint8)
    im = im.copy(); im.putalpha(Image.fromarray(a)); return im.crop(im.getbbox())

_sess = None
def rembg_cut(img, box=None):
    """Personnage dessiné sur un décor : rembg isnet-anime puis GrabCut (méthode LECONS)."""
    global _sess
    from rembg import remove, new_session
    if _sess is None: _sess = new_session('isnet-anime')
    rgb = img.convert('RGB'); m = np.asarray(remove(rgb, session=_sess, only_mask=True))
    arr = cv2.cvtColor(np.asarray(rgb), cv2.COLOR_RGB2BGR)
    gc = np.where(m > 200, cv2.GC_PR_FGD, cv2.GC_PR_BGD).astype(np.uint8)
    gc[cv2.erode((m > 240).astype(np.uint8), np.ones((15, 15), np.uint8)) > 0] = cv2.GC_FGD
    gc[cv2.dilate((m > 30).astype(np.uint8), np.ones((25, 25), np.uint8)) == 0] = cv2.GC_BGD
    bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    cv2.grabCut(arr, gc, None, bg, fg, 4, cv2.GC_INIT_WITH_MASK)
    a = np.where((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    a = cv2.GaussianBlur(a, (3, 3), 0)
    im = rgb.convert('RGBA'); im.putalpha(Image.fromarray(a)); return clean_alpha(im)

def cut_blue(path):
    """Fond bleu ciel uni (ferme) : remplissage depuis les bords sur les pixels proches du bleu de fond."""
    rgb = np.asarray(Image.open(path).convert('RGB')).astype(int); h, w, _ = rgb.shape
    bgc = np.median(np.concatenate([rgb[:5].reshape(-1, 3), rgb[-5:].reshape(-1, 3), rgb[:, :5].reshape(-1, 3), rgb[:, -5:].reshape(-1, 3)]), 0)
    hsv = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(int); bh = cv2.cvtColor(np.uint8([[bgc]]), cv2.COLOR_RGB2HSV)[0, 0].astype(int)
    near = (np.abs(hsv[..., 0] - bh[0]) < 12) & (hsv[..., 1] > bh[1] * 0.45) & (hsv[..., 2] > 120)   # bleu ciel + ombre
    n, lab = cv2.connectedComponents(near.astype(np.uint8))
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bgm = np.isin(lab, list(border))
    a = np.where(bgm, 0, 255).astype(np.uint8); a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (3, 3), 0)
    im = Image.fromarray(rgb.astype(np.uint8)).convert('RGBA'); im.putalpha(Image.fromarray(a)); return clean_alpha(im)

def sous_la_mer():
    d = out('sous-la-mer'); D = R + 'sous-la-mer/depot/'
    for n in ['1_poisson_clown', '2_pieuvre', '3_baleine', '4_crabe', '5_tortue', '6_meduse', '7_etoile_de_mer', '8_dauphin']:
        cut_green(D + n + '.png').save(d + 'perso_' + n[2:] + '.png')
    for n in ['decor_chanson', 'decor_quiz', 'decor_ombres']: shutil.copy(D + n + '.png', d + n + '.png')

def espace():
    d = out('espace')
    for f in sorted(os.listdir(R + 'espace/detoures')):
        clean_alpha(Image.open(R + 'espace/detoures/' + f).convert('RGBA')).save(d + 'perso_' + f[2:])

def ferme():
    d = out('a-la-ferme'); D = R + 'a-la-ferme/depot/originaux/'
    for n in ['canard', 'chat', 'chien_et_mouton', 'cochon', 'mouton', 'poule']:
        cut_blue(D + n + '.webp').save(d + 'perso_' + n + '.png')

def jungle():
    d = out('dans-la-jungle'); D = R + 'dans-la-jungle/depot/originaux/'
    for n in ['crocodile', 'elephant', 'gorille', 'grenouille', 'serpent', 'singe', 'tigre']:
        rembg_cut(Image.open(D + n + '.webp')).save(d + 'perso_' + n + '.png')
    pl = Image.open(D + 'planche_singe_perroquet_serpent_tigre.webp').convert('RGB')
    rembg_cut(pl.crop((962, 0, 1920, 538))).save(d + 'perso_perroquet.png')

def super_heros():
    d = out('super-heros'); D = R + 'super-heros/depot/'
    for n in ['1_guepard', '2_lion', '3_elephant', '4_aigle', '5_kangourou', '6_chat', '7_chien', '8_souris']:
        clean_alpha(cut_green(D + n + '.png')).save(d + 'perso_' + n[2:] + '.png')
    shutil.copy(D + 'decor_chanson.png', d + 'decor_chanson.png')

def noel():
    d = out('noel'); D = R + 'noel/depot/'
    for n in ['1_bonhomme_de_neige', '2_hibou', '3_sapin', '4_balai', '5_cadeau', '6_chaudron', '7_livre', '8_baguette']:
        clean_alpha(cut_green(D + n + '.png')).save(d + 'perso_' + n[2:] + '.png')
    shutil.copy(D + 'decor_chanson.png', d + 'decor_chanson.png')

if __name__ == '__main__':
    for f in sys.argv[1:]: globals()[f]()
