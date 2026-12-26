"""Génère les jeux (scènes A/B + 3 différences) à partir des éléments détourés d'un monde.

Règles d'Ivan (LECONS.md, 3 déc.) appliquées AUTOMATIQUEMENT ici, pas à la main :
  1. Les 3 différences sont de 3 FAMILLES différentes :
       presence = un personnage disparaît ('cache') OU un personnage en plus ('ajout')  -> une seule par jeu
       couleur  = le personnage change de couleur
       taille   = nettement plus grand ('grand', x1,5)   ('petit' seulement en mode difficile)
       retourne = retourné gauche/droite (seulement les personnages qui regardent d'un côté)
     (vidéo 1 : 18 jeux sur 25 avaient « un qui disparaît » + « un en plus » -> on confondait qui manque où).
  2. Les 3 différences sont dans des ZONES BIEN SÉPARÉES : centres éloignés d'au moins MIN_DIST px
     (scène 1600x900) et les 3 cercles de réponse ne se touchent pas.
  3. Couleur : la nouvelle teinte est choisie loin de la couleur du DÉCOR AUTOUR du personnage
     (anneau de pixels autour de sa silhouette) et loin de la couleur d'origine
     (refusé : poisson-clown devenu bleu sur la mer bleue).
  4. Différences bien visibles pour les 2-6 ans : personnages assez grands, pas de 'petit' par défaut.
`controle(g)` revérifie un jeu (aussi ceux d'un ancien plan) et renvoie la liste des problèmes."""
import os, glob, itertools, numpy as np, cv2
from PIL import Image
from gfx import render_scene, hue_shift
EL = '/home/user/louloup-assets/comptines/3-differences/elements/'
W, H = 1600, 900
# zones par monde : sol (bas des personnages) et personnages qui volent / nagent
MONDES = {
    'sous-la-mer': dict(decors=['decor_chanson.png', 'decor_quiz.png', 'decor_ombres.png'], flottant=True, ymin=80, ymax=880),
    'dans-la-jungle': dict(decors=['decor_jungle.png'], flottant=False, sol=(640, 880), volants=['perroquet', 'singe'], ymin=60, ymax=880),
    'a-la-ferme': dict(decors=['decor_ferme.png'], flottant=False, sol=(560, 885), volants=[], ymin=60, ymax=885, k=0.8),
    'espace': dict(decors=['decor_espace.png'], flottant=True, ymin=60, ymax=760, pas_retourne=['soucoupe', 'saturne']),
    # super-héros (12 déc.) : toit de la ville la nuit ; jamais retourné (la lettre sur le costume serait à l'envers)
    'super-heros': dict(decors=['decor_chanson.png'], flottant=False, sol=(665, 885), volants=['aigle'], ymin=60, ymax=885, k=0.9,
                        pas_retourne=['aigle', 'chat', 'chien', 'elephant', 'guepard', 'kangourou', 'lion', 'souris']),
    # Noël (12 déc.) : salon de Noël (cheminée, sapin) ; personnages de face -> jamais retourné
    # 15 déc. (Ivan) : TOUTE la vidéo en Noël (3 décors de la semaine) + différences créatives, jamais 2 fois la même
    'noel': dict(decors=['decor_chanson.png', 'decor_quiz.png', 'decor_ombres.png'], flottant=False, sol=(665, 885), volants=['balai', 'baguette'],
                 ymin=60, ymax=885, k=0.9, creatif=True,
                 pas_retourne=['baguette', 'balai', 'bonhomme_de_neige', 'cadeau', 'chaudron', 'hibou', 'livre', 'sapin']),
    # Nouvel An (19 déc.) : salle de fête / salon / jardin la nuit ; personnages de face -> jamais retourné ; ballon qui flotte
    'nouvel-an': dict(decors=['decor_chanson.png', 'decor_quiz.png', 'decor_ombres.png'], flottant=False, sol=(665, 885), volants=['ballon'],
                      ymin=60, ymax=885, k=0.9, creatif=True,
                      pas_retourne=['ballon', 'boule_a_facettes', 'chapeau', 'feu_d_artifice', 'horloge', 'lampion', 'serpentin', 'trompette']),
    # La montagne (26 déc.) : neige de jour / forêt / nuit de lune ; renard et bouquetin presque de face -> jamais retourné
    'montagne': dict(decors=['decor_chanson.png', 'decor_quiz.png', 'decor_ombres.png'], flottant=False, sol=(610, 885), volants=[],
                     ymin=60, ymax=885, kn={3: 0.9, 4: 0.82, 5: 0.74, 6: 0.72},   # 8 amis tous posés : plus petits quand ils sont nombreux
                     creatif=True,
                     pas_retourne=['marmotte', 'bouquetin', 'renard', 'luge', 'telecabine', 'chocolat_chaud', 'chalet', 'montagne']),
}
# amis de l'écran titre / de fin : 2 par monde de la vidéo (rangée 1 = le 1er de chaque monde, rangée 2 = le 2e)
AMIS = {'sous-la-mer': ('poisson_clown', 'pieuvre'), 'dans-la-jungle': ('singe', 'perroquet'), 'a-la-ferme': ('cochon', 'poule'),
        'espace': ('fusee', 'alien'), 'super-heros': ('guepard', 'lion'), 'noel': ('bonhomme_de_neige', 'cadeau'), 'nouvel-an': ('lampion', 'ballon'), 'montagne': ('marmotte', 'renard')}
def amis(mondes):
    """8 amis (monde, nom) pour l'écran de début / de fin. Règle d'Ivan (15 déc.) : vidéo d'un seul monde (celui de la
    semaine) -> ses 8 personnages, jamais ceux des autres semaines. Ancien mode (plusieurs mondes) : 2 par monde."""
    ms = list(dict.fromkeys(mondes))
    if len(ms) == 1:
        noms = list(perso(ms[0]))[:8]
        return [(ms[0], n) for n in noms]
    for m in ('dans-la-jungle', 'espace', 'sous-la-mer', 'a-la-ferme', 'super-heros'):
        if len(ms) >= 4: break
        if m not in ms: ms.append(m)
    ms = ms[:4]
    return [(m, AMIS[m][0]) for m in ms] + [(m, AMIS[m][1]) for m in ms]
FAMILLE = {'cache': 'presence', 'ajout': 'presence', 'remplace': 'presence', 'couleur': 'couleur', 'grand': 'taille', 'petit': 'taille',
           'retourne': 'orientation', 'penche': 'orientation', 'saute': 'position', 'detail': 'detail', 'decor': 'decor'}

# ---------------------------------------------------------------- différences créatives (Ivan, 15 déc. : « sois créatif sur les
# différences », ex. 3 boules de Noël sur le sapin ; jamais 2 fois la même différence dans une vidéo de 20 min)
import accessoires as ACC
# détails dessinés sur un personnage : (dessin, réglages en fraction de l'image du personnage) — placés à l'œil sur une planche
DETAILS = {'montagne': {
    'bouquetin': [('lunettes', dict(yeux=[(0.47, 0.3), (0.71, 0.29)], r=0.09)), ('moustache', dict(u=0.635, v=0.375, w=0.3)),
        ('noeud', dict(u=0.6, v=0.54, w=0.36))],
    'chalet': [('lunettes', dict(yeux=[(0.371, 0.484), (0.629, 0.484)], r=0.08)), ('moustache', dict(u=0.5, v=0.565, w=0.26)),
        ('noeud', dict(u=0.5, v=0.7, w=0.28))],
    'chocolat_chaud': [('lunettes', dict(yeux=[(0.302, 0.475), (0.569, 0.475)], r=0.085)), ('moustache', dict(u=0.435, v=0.555, w=0.24)),
        ('noeud', dict(u=0.435, v=0.72, w=0.3))],
    'luge': [('lunettes', dict(yeux=[(0.4, 0.31), (0.62, 0.31)], r=0.085)), ('moustache', dict(u=0.51, v=0.375, w=0.28)),
        ('noeud', dict(u=0.53, v=0.52, w=0.4, couleur=(45, 105, 215, 255))), ('bonnet_laine', dict(u=0.52, v=0.06, w=0.62, pad=0.25))],
    'marmotte': [('lunettes', dict(yeux=[(0.4, 0.222), (0.66, 0.222)], r=0.09)), ('moustache', dict(u=0.535, v=0.3, w=0.3)),
        ('noeud', dict(u=0.53, v=0.47, w=0.38)), ('bonnet_laine', dict(u=0.54, v=0.085, w=0.52, pad=0.25))],
    'montagne': [('lunettes', dict(yeux=[(0.385, 0.45), (0.62, 0.45)], r=0.075)), ('moustache', dict(u=0.5, v=0.525, w=0.26)),
        ('noeud', dict(u=0.5, v=0.68, w=0.3)), ('bonnet_laine', dict(u=0.5, v=0.12, w=0.36, pad=0.25))],
    'renard': [('lunettes', dict(yeux=[(0.5, 0.27), (0.715, 0.265)], r=0.085)), ('moustache', dict(u=0.665, v=0.35, w=0.28)),
        ('noeud', dict(u=0.63, v=0.485, w=0.36))],
    'telecabine': [('lunettes', dict(yeux=[(0.43, 0.55), (0.69, 0.55)], r=0.08)), ('moustache', dict(u=0.56, v=0.625, w=0.26)),
        ('noeud', dict(u=0.56, v=0.75, w=0.3)), ('bonnet_laine', dict(u=0.48, v=0.05, w=0.44, pad=0.25))],
},
'noel': {
    'baguette': [('lunettes', dict(yeux=[(0.37, 0.205), (0.62, 0.205)], r=0.095)), ('moustache', dict(u=0.48, v=0.245, w=0.36)),
                 ('noeud', dict(u=0.47, v=0.62, w=0.45))],
    'balai': [('lunettes', dict(yeux=[(0.29, 0.33), (0.51, 0.33)], r=0.13)), ('bonnet', dict(u=0.235, v=0.05, w=0.6, pente=-10, pad=0.14))],
    'bonhomme_de_neige': [('lunettes', dict(yeux=[(0.42, 0.30), (0.61, 0.30)], r=0.075)), ('moustache', dict(u=0.50, v=0.395, w=0.30)),
                          ('noeud', dict(u=0.47, v=0.105, w=0.36))],
    'cadeau': [('lunettes', dict(yeux=[(0.38, 0.545), (0.64, 0.545)], r=0.085)), ('moustache', dict(u=0.51, v=0.615, w=0.36))],
    'chaudron': [('lunettes', dict(yeux=[(0.355, 0.505), (0.645, 0.505)], r=0.08)), ('moustache', dict(u=0.5, v=0.585, w=0.26)),
                 ('bonnet', dict(u=0.5, v=0.12, w=0.5, pente=-12, pad=0.22)), ('noeud', dict(u=0.5, v=0.215, w=0.36))],
    'hibou': [('lunettes', dict(yeux=[(0.335, 0.255), (0.665, 0.255)], r=0.135)), ('moustache', dict(u=0.5, v=0.385, w=0.34)),
              ('bonnet', dict(u=0.5, v=0.10, w=0.5, pente=-15, pad=0.2)), ('noeud', dict(u=0.5, v=0.07, w=0.36))],
    'livre': [('lunettes', dict(yeux=[(0.455, 0.47), (0.715, 0.47)], r=0.08)), ('moustache', dict(u=0.585, v=0.53, w=0.28)),
              ('bonnet', dict(u=0.52, v=0.15, w=0.45, pente=-18, pad=0.2)), ('noeud', dict(u=0.78, v=0.25, w=0.32))],
    'sapin': [('lunettes', dict(yeux=[(0.40, 0.465), (0.60, 0.465)], r=0.07)), ('moustache', dict(u=0.5, v=0.525, w=0.28)),
              ('boules', dict(pts=[(0.64, 0.38), (0.57, 0.70), (0.35, 0.87)], r=0.055))],
},
'nouvel-an': {
    'ballon': [('lunettes', dict(yeux=[(0.36, 0.30), (0.645, 0.30)], r=0.085)), ('moustache', dict(u=0.5, v=0.385, w=0.32)),
               ('chapeau_fete', dict(u=0.5, v=0.07, w=0.5, pad=0.3)), ('noeud', dict(u=0.42, v=0.63, w=0.30))],
    'boule_a_facettes': [('lunettes', dict(yeux=[(0.375, 0.34), (0.62, 0.34)], r=0.075)), ('moustache', dict(u=0.5, v=0.46, w=0.26)),
                         ('chapeau_fete', dict(u=0.5, v=0.07, w=0.42, pad=0.3)), ('noeud', dict(u=0.5, v=0.66, w=0.30))],
    'chapeau': [('lunettes', dict(yeux=[(0.38, 0.555), (0.60, 0.555)], r=0.07)), ('moustache', dict(u=0.49, v=0.635, w=0.28)),
                ('noeud', dict(u=0.5, v=0.79, w=0.30))],
    'feu_d_artifice': [('lunettes', dict(yeux=[(0.35, 0.456), (0.64, 0.456)], r=0.095)), ('moustache', dict(u=0.5, v=0.52, w=0.34)),
                       ('noeud', dict(u=0.5, v=0.62, w=0.42))],
    'horloge': [('lunettes', dict(yeux=[(0.41, 0.215), (0.585, 0.215)], r=0.06)), ('moustache', dict(u=0.5, v=0.275, w=0.24)),
                ('noeud', dict(u=0.5, v=0.37, w=0.36)), ('chapeau_fete', dict(u=0.5, v=0.04, w=0.62, pad=0.25))],
    'lampion': [('lunettes', dict(yeux=[(0.38, 0.457), (0.65, 0.457)], r=0.08)), ('moustache', dict(u=0.515, v=0.56, w=0.26)),
                ('noeud', dict(u=0.5, v=0.80, w=0.30))],
    'serpentin': [('lunettes', dict(yeux=[(0.39, 0.27), (0.645, 0.27)], r=0.085)), ('moustache', dict(u=0.52, v=0.33, w=0.30)),
                  ('chapeau_fete', dict(u=0.44, v=0.05, w=0.55, pad=0.3))],
    'trompette': [('lunettes', dict(yeux=[(0.46, 0.343), (0.68, 0.343)], r=0.08)), ('moustache', dict(u=0.57, v=0.415, w=0.26))],
}}
# réserve approximative de différences par famille dans un monde créatif (Noël : 8 personnages, 3 décors)
FAM_CAP = {'presence': 24, 'couleur': 14, 'taille': 8, 'orientation': 8, 'position': 6, 'detail': 19, 'decor': 11}
DETAIL_MAX = {'lunettes': 5, 'moustache': 5}      # un même dessin au plus 4 fois par vidéo (variété)
# une PARTIE du personnage change de couleur : (partie, règle du masque, (opération, valeurs), touche le bord de la silhouette)
PARTIES = {'montagne': {      # réglé à l'œil le 26 déc.
    'marmotte': [('pelage', dict(h=(10, 45), smin=0.18), ('teinte', [180, 230]), True),
                 ('ventre', dict(h=(20, 45), smin=0.15, smax=0.5, vmin=0.75, box=(0.2, 0.42, 0.85, 0.92)), ('colorise', [330, 200], 0.45), False)],
    'bouquetin': [('cornes', dict(h=(5, 45), smin=0.25, vmax=0.75, box=(0, 0, 1, 0.215)), ('colorise', [350, 260], 0.7), True)],
    'renard': [('pelage', dict(h=(10, 38), smin=0.55), ('teinte', [190, 250, 110]), True),
               ('pattes', dict(h=(0, 360), smin=0.0, vmax=0.36, box=(0.2, 0.52, 1, 1)), ('colorise', [215, 350], 0.8), True)],
    'luge': [('corps', dict(h=(340, 18), smin=0.35, vmin=0.4), ('teinte', [120, 280, 40]), True)],
    'telecabine': [('corps', dict(h=(28, 62), smin=0.45), ('teinte', [280, 70, 220]), True),
                   ('vitre', dict(h=(170, 205), smin=0.2, vmin=0.6), ('teinte', [140, 270]), False)],
    'chocolat_chaud': [('tasse', dict(h=(265, 310), smin=0.25), ('teinte', [170, 270, 230]), True),
                       ('guimauve', dict(h=(0, 360), smin=0.0, smax=0.22, vmin=0.62, box=(0.35, 0, 0.66, 0.21)), ('colorise', [335], 0.5), True)],
    'chalet': [('bois', dict(h=(8, 45), smin=0.35, vmin=0.25), ('teinte', [190, 250]), True),
               ('neige', dict(h=(0, 360), smin=0.0, smax=0.22, vmin=0.62, box=(0, 0, 1, 0.42)), ('colorise', [335, 45], 0.5), True)],
    'montagne': [('corps', dict(h=(190, 235), smin=0.12, vmax=0.8), ('colorise', [130, 25], 0.55), True),
                 ('neige', dict(h=(0, 360), smin=0.0, smax=0.22, vmin=0.7, box=(0.2, 0, 0.8, 0.34)), ('colorise', [335, 45], 0.5), True)],
},
'noel': {
    'baguette': [('etoile', dict(h=(35, 65), smin=0.35), ('teinte', [150, 270]), True),
                 ('manche', dict(h=(8, 42), smin=0.3, vmax=0.75, box=(0, 0.45, 1, 1)), ('teinte', [180, 120]), True)],
    'balai': [('noeud', dict(h=(340, 15), smin=0.45), ('teinte', [220, 120]), False),
              ('paille', dict(h=(30, 55), smin=0.30, box=(0, 0.45, 1, 1)), ('teinte', [170, 260]), True)],
    'bonhomme_de_neige': [('echarpe', dict(h=(190, 230), smin=0.35), ('teinte', [150, 270]), False),
                          ('chapeau', dict(h=(0, 360), smin=0.0, smax=0.3, vmax=0.42, box=(0.15, 0, 0.85, 0.2)), ('colorise', [0, 215]), True)],   # chapeau noir -> rouge
    'cadeau': [('boite', dict(h=(345, 15), smin=0.45, vmin=0.5), ('teinte', [120, 220]), True),
               ('ruban', dict(h=(32, 55), smin=0.40), ('teinte', [180, 270]), False)],
    'chaudron': [('potion', dict(h=(255, 300), smin=0.25), ('teinte', [-160, 80]), False)],
    'hibou': [('echarpe', dict(h=(345, 15), smin=0.45, box=(0, 0.38, 1, 0.9)), ('teinte', [120, 220]), False),
              ('plumes', dict(h=(10, 45), smin=0.25, vmax=0.8, box=(0, 0, 1, 0.88)), ('teinte', [230, 180]), True)],      # hibou violet
    'livre': [('couverture', dict(h=(255, 295), smin=0.35), ('teinte', [-65, 95]), True)],
    'sapin': [('branches', dict(h=(75, 160), smin=0.30), ('teinte', [90, 180]), True),
              ('etoile', dict(h=(35, 65), smin=0.4, box=(0.3, 0, 0.7, 0.13)), ('teinte', [150, 270]), True)],
},
'nouvel-an': {
    'trompette': [('noeud', dict(h=(340, 20), smin=0.45, box=(0.45, 0.46, 1, 0.64)), ('teinte', [210, 120]), False),
                  ('corps', dict(h=(36, 62), smin=0.35, vmin=0.45), ('teinte', [290, 170]), True)],
    'feu_d_artifice': [('etoiles', dict(h=(38, 65), smin=0.4), ('teinte', [150, 300]), False),
                       ('fusee', dict(h=(250, 300), smin=0.3), ('teinte', [-120, -60]), True)],
    'chapeau': [('pois', dict(h=(38, 65), smin=0.4), ('teinte', [170, 140]), False),
                ('corps', dict(h=(320, 360), smin=0.3, vmin=0.4, box=(0.1, 0, 0.9, 0.85)), ('teinte', [-130, 150]), True)],
    'horloge': [('balancier', dict(h=(35, 60), smin=0.4, box=(0, 0.4, 1, 0.95)), ('teinte', [-40, 300]), False),
                ('caisse', dict(h=(195, 230), smin=0.3, vmin=0.2), ('teinte', [140, 100]), True)],
    'serpentin': [('bandes_roses', dict(h=(320, 360), smin=0.15), ('teinte', [120, 200]), False)],
}}
# un élément du DÉCOR change : (nom, boîte dans la scène 1600x900, règle du masque, opération). Même nom = même différence.
_VERT = dict(h=(70, 200), smin=0.10, vmax=0.72)
DECOR_EL = {'montagne': {      # réglé à l'œil le 26 déc.
    'decor_chanson.png': [
        ('grand_sapin', (20, 130, 315, 655), dict(_VERT, poly=[(171, 135), (215, 300), (255, 430), (300, 560), (315, 645), (15, 650), (40, 560), (85, 420), (125, 290)]), ('colorise', 335, 0.55)),
        ('grand_sapin_droite', (1310, 145, 1580, 620), dict(_VERT, poly=[(1437, 150), (1480, 290), (1530, 420), (1580, 560), (1575, 615), (1310, 615), (1320, 560), (1360, 420), (1395, 290)]), ('colorise', 25, 0.65)),
        ('drapeau', (1090, 70, 1240, 215), None, ('objet', 'drapeau')),
        ('soleil', (690, 25, 890, 225), None, ('objet', 'soleil'))],
    'decor_quiz.png': [
        ('sapin_foret', (345, 65, 560, 565), dict(_VERT, poly=[(440, 65), (470, 180), (510, 320), (545, 450), (560, 560), (345, 560), (355, 450), (385, 320), (412, 180)]), ('colorise', 280, 0.5)),
        ('boules_du_sapin', (1070, 200, 1290, 560), None, ('objet', 'boules')),
        ('montgolfiere', (700, 40, 900, 300), None, ('objet', 'montgolfiere'))],
    'decor_ombres.png': [
        ('lune', (950, 95, 1075, 225), dict(h=(0, 360), smin=0.0, smax=0.35, vmin=0.6), ('colorise', 25, 0.7)),
        ('sapin_de_nuit', (335, 120, 590, 565), dict(h=(170, 260), smin=0.2, vmax=0.62, poly=[(451, 125), (478, 240), (515, 350), (555, 460), (590, 560), (335, 560), (345, 460), (385, 350), (425, 240)]), ('colorise', 330, 0.6)),
        ('etoiles', (560, 40, 900, 230), None, ('etoiles', 3))],
},
'noel': {
    'decor_chanson.png': [
        ('feu', (345, 555, 482, 662), dict(h=(8, 62), smin=0.45, vmin=0.86), ('teinte', 190)),
        ('fauteuil', (60, 560, 345, 845), dict(h=(5, 45), smin=0.25, vmin=0.12, poly=[(80, 600), (130, 568), (215, 575), (255, 600), (262, 672), (318, 680), (340, 712), (300, 760), (240, 790), (205, 835), (150, 840), (110, 800), (88, 740)]), ('teinte', 200)),
        ('chaussettes', (280, 420, 565, 530), dict(h=(345, 12), smin=0.45, vmin=0.3), ('teinte', 120)),
        ('paquets', (1320, 770, 1595, 880), dict(h=(345, 12), smin=0.45, vmin=0.2), ('teinte', 220)),
        ('potions', (40, 370, 130, 545), dict(h=(290, 20), smin=0.45, vmin=0.3), ('teinte', 140)),
        ('tapis', (395, 685, 765, 815), dict(h=(15, 50), smin=0.15, vmin=0.2, poly=[(402, 745), (440, 712), (600, 700), (690, 712), (758, 742), (700, 770), (560, 800), (430, 808)]), ('teinte', 180)),
        ('couronne', (340, 195, 485, 340), dict(h=(60, 170), smin=0.2, vmin=0.12), ('teinte', 150)),
        ('sapin_du_fond', (1320, 355, 1600, 790), dict(h=(60, 170), smin=0.2, vmin=0.12), ('teinte', 170)),
        ('fenetre', (950, 220, 1295, 565), dict(h=(195, 250), smin=0.2, vmin=0.12), ('teinte', 120))],
    'decor_quiz.png': [
        ('paquets', (25, 405, 370, 650), dict(h=(345, 15), smin=0.4, vmin=0.2), ('teinte', 220)),
        ('tapis', (850, 620, 1350, 900), dict(h=(345, 40), smin=0.2, vmin=0.2, poly=[(862, 640), (1060, 622), (1270, 612), (1340, 900), (900, 900), (888, 760), (965, 710), (940, 650)]), ('teinte', 200)),
        ('sapin_du_fond', (1190, 30, 1570, 610), dict(h=(70, 170), smin=0.2, vmin=0.15), ('teinte', 170)),
        ('fenetre', (985, 125, 1272, 378), dict(h=(195, 250), smin=0.15, vmin=0.12), ('teinte', 120))],
    'decor_ombres.png': [
        ('lune', (920, 95, 1080, 255), dict(h=(0, 360), smin=0.0, smax=0.25, vmin=0.6), ('colorise', 45, 0.65)),
        ('etoiles', (560, 40, 900, 230), None, ('etoiles', 3))],
},
'nouvel-an': {      # réglés à l'œil le 19 déc. (gâteau, pots, coussin, fleurs refusés : rien ne se voit ou rectangle visible)
    'decor_chanson.png': [
        ('plante', (90, 405, 240, 600), dict(h=(45, 170), smin=0.1, vmin=0.08), ('teinte', 220)),
        ('plante_droite', (860, 430, 1000, 565), dict(h=(45, 170), smin=0.1, vmin=0.08), ('teinte', 220)),
        ('feu_rose', (325, 330, 435, 435), dict(h=(315, 30), smin=0.3, vmin=0.3), ('teinte', 130)),
        ('punch', (1280, 505, 1345, 562), dict(h=(340, 25), smin=0.35, vmin=0.3), ('teinte', 200)),
        ('etoiles', (600, 225, 820, 330), None, ('etoiles', 3))],
    'decor_quiz.png': [
        ('plante', (680, 320, 830, 545), dict(h=(45, 170), smin=0.1, vmin=0.08), ('teinte', 220)),
        ('guirlande', (585, 100, 770, 300), dict(h=(35, 62), smin=0.6, vmin=0.5), ('teinte', 300)),
        ('guirlande_gauche', (0, 60, 350, 290), dict(h=(35, 62), smin=0.5, vmin=0.5), ('teinte', 300)),
        ('etoiles', (945, 195, 1280, 325), None, ('etoiles', 3))],
    'decor_ombres.png': [
        ('lune', (940, 88, 1058, 198), dict(h=(0, 360), smin=0.0, smax=0.35, vmin=0.6), ('colorise', 25, 0.7)),
        ('feu_rouge', (772, 305, 852, 392), dict(h=(320, 25), smin=0.3, vmin=0.3), ('teinte', 130)),
        ('etoiles', (500, 25, 880, 180), None, ('etoiles', 3))],
}}
MIN_DIST = 470          # distance mini entre 2 différences (centres, px de la scène 1600x900)
CERCLE_PAD = 18         # marge des cercles de réponse (= 10 px du panneau 900 px)
GRAND = 1.5             # « nettement plus grand »
ASYM_MIN = 0.55         # retourné seulement si la silhouette est bien asymétrique (+ liste pas_retourne par monde :
                        # soucoupe / Saturne penchées = retournement trop discret pour un petit)
SAT_MIN = 0.28          # couleur seulement si le personnage est assez coloré
# seuils couleur (Lab)
COUL_CHANGE_MIN = 60    # écart moyen par pixel entre l'original et la nouvelle couleur
COUL_FOND_MIN = 40      # écart moyen entre les pixels colorés du personnage et la couleur du décor la plus proche
COUL_MELANGE_MAX = 0.20 # part maxi des pixels colorés du personnage qui ressemblent à une couleur du décor autour

_cache = {}
def perso(monde):
    if monde not in _cache:
        d = {}
        for f in sorted(glob.glob(EL + monde + '/perso_*.png')):
            im = Image.open(f).convert('RGBA'); a = np.asarray(im)
            m = a[..., 3] > 128; hsv = cv2.cvtColor(np.ascontiguousarray(a[..., :3]), cv2.COLOR_RGB2HSV)
            sat = float(hsv[..., 1][m].mean()) / 255
            mm = m.astype(np.float32); asym = float(np.abs(mm - mm[:, ::-1]).mean() / max(mm.mean(), 1e-6))
            small = im.copy(); small.thumbnail((160, 160), Image.LANCZOS)
            d[os.path.basename(f)[6:-4]] = dict(img=im, sat=sat, asym=asym, small=small)
        _cache[monde] = d
    return _cache[monde]

_dc = {}
def decor_arr(monde, dec):
    if (monde, dec) not in _dc: _dc[(monde, dec)] = np.asarray(Image.open(EL + monde + '/' + dec).convert('RGB').resize((W, H), Image.LANCZOS))
    return _dc[(monde, dec)]

def to_lab(rgb):
    return cv2.cvtColor(np.ascontiguousarray(rgb[..., :3]).astype(np.float32) / 255, cv2.COLOR_RGB2LAB)

# ---------------------------------------------------------------- géométrie
def box_of(P, it, h=None):
    im = P[it['name']]['img']; h = h or it['h']; w = im.width * h / im.height
    return (it['x'] - w / 2, it['y'] - h, it['x'] + w / 2, it['y'])

def size_for(img, area):
    return int(np.sqrt(area * img.height / img.width))

def overlap(b, c, m=24):
    return not (b[2] + m < c[0] or c[2] + m < b[0] or b[3] + m < c[1] or c[3] + m < b[1])

def cercle(box):
    """Cercle de réponse (centre, rayon) tel que render_long le dessine."""
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    return cx, cy, max(box[2] - box[0], box[3] - box[1]) / 2 + CERCLE_PAD

def union(a, b): return (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))

def zones_ok(circ):
    """3 cercles : centres éloignés (MIN_DIST) et cercles qui ne se touchent pas. Renvoie (ok, distance mini)."""
    dmin = 1e9; ok = True
    for (x1, y1, r1), (x2, y2, r2) in itertools.combinations(circ, 2):
        d = np.hypot(x1 - x2, y1 - y2); dmin = min(dmin, d)
        if d < MIN_DIST or d < r1 + r2 + 20: ok = False
    return ok, dmin

# ---------------------------------------------------------------- couleur
def fond_autour(monde, dec, P, it):
    """Couleurs du décor autour de la silhouette du personnage (anneau de 30 px) : jusqu'à 4 couleurs
    principales (k-moyennes en Lab), chacune avec sa part. Un décor mêlé (ciel bleu + feuillage vert)
    garde ses 2 couleurs au lieu d'une moyenne trompeuse."""
    im = P[it['name']]['img']; x0, y0, x1, y1 = [int(round(v)) for v in box_of(P, it)]
    w, h = max(1, x1 - x0), max(1, y1 - y0)
    m = np.zeros((H, W), np.uint8)
    a = cv2.resize(np.asarray(im.getchannel('A')), (w, h)) > 128
    xs, ys = max(0, x0), max(0, y0); xe, ye = min(W, x1), min(H, y1)
    m[ys:ye, xs:xe] = a[ys - y0:ye - y0, xs - x0:xe - x0]
    ring = (cv2.dilate(m, np.ones((61, 61), np.uint8)) > 0) & (m == 0)
    px = to_lab(decor_arr(monde, dec))[ring]
    if len(px) > 6000: px = px[np.random.default_rng(0).choice(len(px), 6000, replace=False)]
    K = min(4, len(px))
    _, lab, cen = cv2.kmeans(px.astype(np.float32), K, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5), 3, cv2.KMEANS_PP_CENTERS)
    part = np.bincount(lab.ravel(), minlength=K) / len(lab)
    return [(cen[k], float(part[k])) for k in range(K) if part[k] >= 0.12]

def _px(img):
    a = np.asarray(img); hsv = cv2.cvtColor(np.ascontiguousarray(a[..., :3]), cv2.COLOR_RGB2HSV)
    sel = (a[..., 3] > 128) & (hsv[..., 1] > 70) & (hsv[..., 2] > 60)        # pixels vraiment colorés
    return to_lab(a)[sel], sel

def couleur_score(small, deg, fonds):
    """Mesures de visibilité d'un changement de teinte de `deg` degrés sur les couleurs de décor `fonds`."""
    orig, sel = _px(small)
    if len(orig) < 30: return None
    shifted = np.asarray(hue_shift(small, deg)); new = to_lab(shifted)[sel]
    change = float(np.linalg.norm(new[:, 1:] - orig[:, 1:], axis=1).mean())
    hsv_n = cv2.cvtColor(np.ascontiguousarray(shifted[..., :3]).astype(np.float32) / 255, cv2.COLOR_RGB2HSV)[sel]
    dmin = np.full(len(new), 1e9); melange = 0.0; tot = sum(p for _b, p in fonds)
    for bg, part in fonds:
        d = np.linalg.norm(new - bg, axis=1); dmin = np.minimum(dmin, d); proche = d < 30
        # même famille de teinte que le décor, même plus foncée ou plus claire (ex. bleu sur la mer ou le ciel bleus) :
        # teinte TSV (proche du nom de la couleur pour un enfant) à moins de 50°
        hb, sb_, _v = cv2.cvtColor(cv2.cvtColor(bg.reshape(1, 1, 3).astype(np.float32), cv2.COLOR_LAB2RGB), cv2.COLOR_RGB2HSV)[0, 0]
        if sb_ > 0.15:
            dh = np.abs((hsv_n[:, 0] - hb + 180) % 360 - 180)
            proche |= (dh < 50) & (hsv_n[:, 1] > 0.3)
        melange += part / tot * float(proche.mean())   # pondéré par la place de cette couleur autour du personnage
    return dict(change=round(change, 1), fond=round(float(dmin.mean()), 1), melange=round(melange, 3))

def couleur_ok(s):
    return s is not None and s['change'] >= COUL_CHANGE_MIN and s['fond'] >= COUL_FOND_MIN and s['melange'] <= COUL_MELANGE_MAX

def best_hue(P, name, fonds):
    """Décalage de teinte le plus visible (loin du décor autour ET de l'original). None si aucun ne passe."""
    best = None
    for deg in range(60, 301, 15):
        s = couleur_score(P[name]['small'], deg, fonds)
        if not couleur_ok(s): continue
        sc = min(s['change'], s['fond']) * (1 - s['melange'])
        if best is None or sc > best[0]: best = (sc, deg, s)
    return best

# ---------------------------------------------------------------- modifications créatives (images)
_pm = {}; _im = {}; _dm = {}
def part_spec(monde, name, part):
    return next(x for x in PARTIES[monde][name] if x[0] == part)

def sat_part(monde, name, part):
    op = part_spec(monde, name, part)[2]; return op[2] if len(op) > 2 else 0.8

def part_mask(monde, name, part):
    k = (monde, name, part)
    if k not in _pm:
        im = perso(monde)[name]['img']; a = np.asarray(im); rule = dict(part_spec(monde, name, part)[1])
        bx = rule.pop('box', None)
        if bx: bx = (int(bx[0] * im.width), int(bx[1] * im.height), int(bx[2] * im.width), int(bx[3] * im.height))
        _pm[k] = ACC.masque_teinte(a[..., :3], a[..., 3], box=bx, **rule)
    return _pm[k]

def detail_spec(monde, name, acc):
    return next(x for x in DETAILS[monde][name] if x[0] == acc)

def img_mod(monde, it):
    """Image du personnage avec sa partie recolorée et/ou son détail dessiné. Renvoie (image, marge du haut)."""
    name = it['name']; part = tuple(it['part']) if it.get('part') else None; det = it.get('det')
    k = (monde, name, part, det)
    if k not in _im:
        if len(_im) > 60: _im.clear()
        im = perso(monde)[name]['img']; pad = 0
        if part:
            a = np.asarray(im); m = part_mask(monde, name, part[0]); op = part_spec(monde, name, part[0])[2][0]
            rgb = ACC.teinte(a[..., :3], m, part[1]) if op == 'teinte' else ACC.colorise(a[..., :3], m, part[1], sat_part(monde, name, part[0]), vmin=0.45 if sat_part(monde, name, part[0]) > 0.6 else 0.0)
            im = Image.fromarray(np.dstack([rgb, a[..., 3]]), 'RGBA')
        if det:
            spec = detail_spec(monde, name, det); pad = spec[1].get('pad', 0); im = ACC.ajoute(im, spec)
        _im[k] = (im, pad)
    return _im[k]

def decor_mod(monde, dec, el):
    """Décor (1600x900, PIL) avec l'élément `el` changé."""
    k = (monde, dec, el)
    if k not in _dm:
        base = decor_arr(monde, dec); nom, box, rule, op = next(x for x in DECOR_EL[monde][dec] if x[0] == el)
        if op[0] == 'etoiles': out = ACC.etoiles(base, box, op[1])
        elif op[0] == 'objet': out = ACC.objet(base, box, op[1])
        else:
            r = dict(rule); m = ACC.masque_teinte(base, None, box=box, **r)
            out = ACC.teinte(base, m, op[1]) if op[0] == 'teinte' else ACC.colorise(base, m, op[1], op[2])
        _dm[k] = Image.fromarray(out)
    return _dm[k]

def decor_box(monde, dec, el):
    return next(x for x in DECOR_EL[monde][dec] if x[0] == el)[1]

def box_item(P, it, monde=None):
    """Boîte réelle d'un personnage dans la scène (marge du bonnet, penché, saut compris) : comme render_scene la dessine."""
    im = P[it['name']]['img']; pad = 0
    if it.get('det') and monde: pad = detail_spec(monde, it['name'], it['det'])[1].get('pad', 0)
    h = it['h'] * (1 + pad); w = im.width * it['h'] / im.height
    if it.get('rot'):
        t = np.radians(abs(it['rot'])); w, h = w * np.cos(t) + h * np.sin(t), w * np.sin(t) + h * np.cos(t)
    lift = it.get('lift', 0)
    return (it['x'] - w / 2, it['y'] - h - lift, it['x'] + w / 2, it['y'] - lift)

def part_val(monde, dec, P, it, part, fonds=None):
    """Valeur (décalage de teinte / teinte imposée) la plus visible pour cette partie ; None si rien ne se voit bien."""
    spec = part_spec(monde, it['name'], part); op, vals = spec[2][:2]; bord = spec[3]
    if not bord: return vals[0]
    fonds = fonds or fond_autour(monde, dec, P, it); m = part_mask(monde, it['name'], part) > 0.5
    a = np.asarray(P[it['name']]['img'])
    for v in vals:
        rgb = ACC.teinte(a[..., :3], m.astype(np.float32), v) if op == 'teinte' else ACC.colorise(a[..., :3], m.astype(np.float32), v, sat_part(monde, it['name'], part), vmin=0.45 if sat_part(monde, it['name'], part) > 0.6 else 0.0)
        px = to_lab(rgb)[m]
        if len(px) < 50: return None
        px = px[np.random.default_rng(0).choice(len(px), min(4000, len(px)), replace=False)]
        dmin = np.full(len(px), 1e9)
        for bg, _p in fonds: dmin = np.minimum(dmin, np.linalg.norm(px - bg, axis=1))
        if float(dmin.mean()) >= 38: return v
    return None

def cle(g, d):
    """Identité d'une différence (règle d'Ivan : jamais 2 fois la même dans une vidéo)."""
    k = d['kind']
    if k == 'decor': return ('decor', d['el'])
    nm = g['A'][d['idx']]['name']
    if k == 'couleur' and d.get('part'): return ('couleur', nm, d['part'])
    if k == 'detail': return ('detail', nm, d['acc'])
    return (k, nm)

def etiquette(g, d):
    """Texte court d'une différence (planches, journal)."""
    c = cle(g, d); return ' '.join(str(x) for x in c)

def sorte(d):
    """Sorte de différence (pour varier : un même dessin au plus DETAIL_MAX fois par vidéo)."""
    return 'detail:' + d['acc'] if d['kind'] == 'detail' else d['kind']

# ---------------------------------------------------------------- jeu
def _eligible(monde, dec, P, items, boxes, n, xtra, difficile, rempl=None, rng=None):
    """Pour chaque personnage : les différences possibles (dict : i, kind, val, box + réglages)."""
    cfg = MONDES[monde]; opts = []; crea = cfg.get('creatif')
    def add(i, kind, box, val=None, **kw): opts.append(dict(i=i, kind=kind, val=val, box=box, **kw))
    def libre(bb, i, marge=10):
        return bb[0] >= 20 and bb[2] <= W - 20 and bb[1] >= 20 and bb[3] <= H - 5 and not any(overlap(bb, c, marge) for j, c in enumerate(boxes) if j != i)
    for i in range(n):
        it = items[i]; nm = it['name']; pp = P[nm]; b = boxes[i]
        add(i, 'cache', b)
        if nm in PARTIES.get(monde, {}):
            fonds = fond_autour(monde, dec, P, it)
            for part, *_r in PARTIES[monde][nm]:
                v = part_val(monde, dec, P, it, part, fonds)
                if v is not None: add(i, 'couleur', b, v, part=part)
        elif pp['sat'] >= SAT_MIN:
            bh = best_hue(P, nm, fond_autour(monde, dec, P, it))
            if bh: add(i, 'couleur', b, bh[1])
        if pp['asym'] >= ASYM_MIN and nm not in cfg.get('pas_retourne', []): add(i, 'retourne', b)
        bg = box_of(P, it, it['h'] * GRAND)
        if libre(bg, i): add(i, 'grand', union(b, bg))
        if difficile: add(i, 'petit', b)
        if crea:
            ang = 22 if (i + int(it['x'])) % 2 else -22
            rb = box_item(P, dict(it, rot=ang))
            if libre(rb, i): add(i, 'penche', union(b, rb), ang)
            if nm not in cfg.get('volants', []):
                lb = box_item(P, dict(it, lift=it['h'] * 0.25))
                if libre(lb, i): add(i, 'saute', union(b, lb), it['h'] * 0.25)
            for acc, _kw in DETAILS.get(monde, {}).get(nm, []):
                db = box_item(P, dict(it, det=acc), monde)
                if libre(db, i): add(i, 'detail', union(b, db), acc=acc)
    if xtra is not None: add(n, 'ajout', boxes[n])
    if crea and rempl is not None:
        vol = cfg.get('volants', [])
        for i in range(n):
            if (items[i]['name'] in vol) != (rempl in vol): continue      # un volant remplacé par un volant, un posé par un posé
            im = P[rempl]['img']; bw, bh = boxes[i][2] - boxes[i][0], boxes[i][3] - boxes[i][1]
            h = size_for(im, bw * bh); rbox = box_of(P, dict(items[i], name=rempl, h=h))
            if libre(rbox, i): add(i, 'remplace', union(boxes[i], rbox), h, rname=rempl)
    if crea:
        for el, box, *_r in DECOR_EL.get(monde, {}).get(dec, []):
            if not any(overlap(box, c, 12) for c in boxes): add(None, 'decor', tuple(box), el=el)
    return opts

def _cle_opt(items, o):
    if o['kind'] == 'decor': return ('decor', o['el'])
    nm = items[o['i']]['name']
    if o['kind'] == 'couleur' and o.get('part'): return ('couleur', nm, o['part'])
    if o['kind'] == 'detail': return ('detail', nm, o['acc'])
    return (o['kind'], nm)

def make_game(monde, rng, n=5, difficile=False, decor=None, types=None, deja=(), interdits=(), tours=400, usage=None):
    """types : 3 familles ou types imposés ; deja : scènes à ne pas refaire ; interdits : différences déjà utilisées dans la vidéo
    (jamais 2 fois la même) ; usage : sortes déjà utilisées (Counter) pour varier et plafonner les dessins (DETAIL_MAX)."""
    cfg = MONDES[monde]; P = perso(monde); names = list(P); usage = usage or {}
    for _ in range(tours):
        rng.shuffle(names); pick = names[:n]; extra = names[n] if len(names) > n else None
        rempl = names[n + 1] if len(names) > n + 1 else None
        dec = decor or rng.choice(cfg['decors'])
        if (monde, dec, frozenset(pick + ([extra] if extra else []))) in deja: continue
        area = {3: 115000, 4: 102000, 5: 84000, 6: 70000}[n] * (cfg['kn'][n] if 'kn' in cfg else cfg.get('k', 1.0))
        items, boxes = [], []
        reserve = []                   # mode créatif : 2 fois sur 3, on garde libre un élément du décor pas encore utilisé
        if cfg.get('creatif') and rng.random() < 0.67:
            libres = [x[1] for x in DECOR_EL.get(monde, {}).get(dec, []) if ('decor', x[0]) not in interdits]
            if libres: reserve = [tuple(libres[rng.randrange(len(libres))])]
        ok = True
        for nm in pick + ([extra] if extra else []):
            im = P[nm]['img']; h = size_for(im, area * rng.uniform(0.85, 1.2)); w = int(im.width * h / im.height)
            for _t in range(200):
                x = rng.uniform(90 + w / 2, W - 90 - w / 2)
                vol = cfg['flottant'] or nm in cfg.get('volants', [])
                if vol: y = rng.uniform(cfg['ymin'] + h, cfg['ymax'])
                else: y = rng.uniform(*cfg['sol'])
                if y - h < cfg['ymin']: continue
                bb = (x - w / 2, y - h, x + w / 2, y)
                if all(not overlap(bb, c) for c in boxes) and all(not overlap(bb, c, 14) for c in reserve): break
            else:
                ok = False; break
            boxes.append(bb); items.append(dict(name=nm, x=x, y=y, h=h))
        if not ok: continue
        xtra = items[n] if extra else None
        opts = _eligible(monde, dec, P, items, boxes, n, xtra, difficile, rempl, rng)
        opts = [o for o in opts if _cle_opt(items, o) not in interdits]
        opts = [o for o in opts if not (o['kind'] == 'detail' and usage.get('detail:' + o['acc'], 0) >= DETAIL_MAX.get(o['acc'], 99))]
        trios = []
        for t in itertools.combinations(opts, 3):
            if len({('d' if o['i'] is None else o['i']) for o in t}) < 3: continue
            fam = [FAMILLE[o['kind']] for o in t]
            if len(set(fam)) < 3: continue
            if types and sorted(o['kind'] if o['kind'] in types else FAMILLE[o['kind']] for o in t) != sorted(types): continue
            if difficile is False and any(o['kind'] == 'petit' for o in t): continue
            okz, dmin = zones_ok([cercle(o['box']) for o in t])
            if okz:
                # familles les moins entamées (par rapport à leur réserve) : la vidéo garde des différences pour la fin
                deja_vu = sum(usage.get('fam:' + FAMILLE[o['kind']], 0) / FAM_CAP.get(FAMILLE[o['kind']], 8) for o in t)
                trios.append((deja_vu, -dmin, t))
        if not trios: continue
        trios.sort(key=lambda z: (round(z[0], 2), z[1])); trios = trios[:max(3, len(trios) // 6)]      # sortes les moins utilisées, bien réparties
        _, _, chosen = rng.choice(trios)
        A = [dict(it) for it in items]; B = [dict(it) for it in items]
        if xtra is not None: A[n]['hidden'] = True; B[n]['hidden'] = True
        diffs = []
        for o in chosen:
            i, k, val = o['i'], o['kind'], o['val']; side = rng.choice(['A', 'B']); S = B if side == 'B' else A
            d = dict(kind=k, idx=i)
            if k == 'cache': S[i]['hidden'] = True
            elif k == 'ajout': S[i]['hidden'] = False
            elif k == 'couleur':
                if o.get('part'): B[i]['part'] = [o['part'], val]; d['part'] = o['part']
                else: B[i]['hue'] = val
            elif k == 'grand': B[i]['h'] = items[i]['h'] * GRAND
            elif k == 'petit': B[i]['h'] = items[i]['h'] * 0.62
            elif k == 'retourne': B[i]['flip'] = True
            elif k == 'penche': B[i]['rot'] = val
            elif k == 'saute': B[i]['lift'] = val
            elif k == 'detail': S[i]['det'] = o['acc']; d['acc'] = o['acc']
            elif k == 'remplace': B[i] = dict(items[i], name=o['rname'], h=val)
            elif k == 'decor': d['el'] = o['el']; d['side'] = side
            diffs.append(d)
        g = dict(monde=monde, decor=dec, A=A, B=B, diffs=diffs)
        pb = controle(g)
        if pb: continue
        return g
    raise RuntimeError('pas de jeu possible')

def cle_scene(g):
    """Identité d'une scène : même décor + mêmes personnages = même scène (à ne pas refaire d'une vidéo à l'autre)."""
    return (g['monde'], g['decor'], frozenset(it['name'] for it in g['A']))

def boite_diff(g, d):
    P = perso(g['monde'])
    if d['kind'] == 'decor': return tuple(decor_box(g['monde'], g['decor'], d['el']))
    return union(box_item(P, g['A'][d['idx']], g['monde']), box_item(P, g['B'][d['idx']], g['monde']))

def controle(g):
    """Revérifie un jeu selon les règles d'Ivan. Renvoie la liste des problèmes (vide = OK)."""
    P = perso(g['monde']); pb = []
    fams = [FAMILLE[d['kind']] for d in g['diffs']]
    if len(g['diffs']) != 3: pb.append('pas 3 différences')
    if len(set(fams)) < len(fams): pb.append('2 différences du même type : ' + ', '.join(d['kind'] for d in g['diffs']))
    circ = []
    for d in g['diffs']:
        circ.append(cercle(boite_diff(g, d)))
        if d['kind'] == 'couleur' and not d.get('part'):
            a, b = g['A'][d['idx']], g['B'][d['idx']]
            hue = b.get('hue') or a.get('hue')
            s = couleur_score(P[a['name']]['small'], hue, fond_autour(g['monde'], g['decor'], P, a))
            if not couleur_ok(s): pb.append(f"couleur peu visible ({a['name']} {hue}° : {s})")
        if d['kind'] == 'decor':        # aucun personnage ne cache l'élément du décor qui change
            bx = decor_box(g['monde'], g['decor'], d['el'])
            for L in (g['A'], g['B']):
                if any(not it.get('hidden') and overlap(box_item(P, it, g['monde']), bx, 8) for it in L): pb.append(f"décor {d['el']} caché par un personnage")
    vis = [[box_item(P, it, g['monde']) for it in L if not it.get('hidden')] for L in (g['A'], g['B'])]
    for bs in vis:                      # personnages qui se chevauchent (agrandi, penché, bonnet…)
        if any(overlap(p, q, -4) for p, q in itertools.combinations(bs, 2)): pb.append('personnages qui se chevauchent'); break
    okz, dmin = zones_ok(circ)
    if not okz: pb.append(f'différences trop proches (distance mini {dmin:.0f} px < {MIN_DIST} ou cercles qui se touchent)')
    return pb

def render_game(g):
    P = perso(g['monde']); M = g['monde']; dimg = Image.open(EL + M + '/' + g['decor'])
    cfg = MONDES[M]; sh = not cfg['flottant']
    def items(L):
        out = []
        for it in L:
            img, pad = img_mod(M, it)
            out.append(dict(img=img, x=it['x'], y=it['y'], h=it['h'] * (1 + pad), hue=it.get('hue'), flip=it.get('flip'), hidden=it.get('hidden'),
                            rot=it.get('rot'), lift=it.get('lift', 0), shadow=sh and it['name'] not in cfg.get('volants', [])))
        return out
    decs = {'A': dimg, 'B': dimg}
    for d in g['diffs']:
        if d['kind'] == 'decor': decs[d['side']] = decor_mod(M, g['decor'], d['el'])
    sa, ba = render_scene(decs['A'], items(g['A']), shadow=sh); sb, bb = render_scene(decs['B'], items(g['B']), shadow=sh)
    circles = []
    for d in g['diffs']:
        if d['kind'] == 'decor': circles.append(tuple(decor_box(M, g['decor'], d['el']))); continue
        a, b = ba[d['idx']], bb[d['idx']]
        circles.append((min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])))
    return sa, sb, circles
