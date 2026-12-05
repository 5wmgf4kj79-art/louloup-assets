"""Chemins du montage. Changer LOULOUP_WORK (dossier de travail du thème) au lieu de modifier les scripts."""
import os
WORK = os.environ.get('LOULOUP_WORK', '/home/claude/montage')          # dossier de travail du thème
CLIPS = os.environ.get('LOULOUP_CLIPS', '/home/claude/res/astronaute')  # 7 clips de Louloup en tenue (fond vert)
CLIP_PREFIX = os.environ.get('LOULOUP_CLIP_PREFIX', 'astronaute_')      # ex. astronaute_5_chante.mp4
ANIM = os.environ.get('LOULOUP_ANIM', '/home/claude/anim')              # 8 personnages animés (1_xxx.mp4)
CUT = os.path.join(WORK, 'cut')                                         # personnages détourés (PNG)
DECOR = os.path.join(WORK, os.environ.get('LOULOUP_DECOR', 'decor_chanson.png'))  # décor par vidéo (chanson / quiz / ombres)
DECOR_FOND = os.path.join(WORK, os.environ.get('LOULOUP_DECOR_FOND', os.environ.get('LOULOUP_DECOR', 'decor_chanson.png')))  # écrans quiz / jeu / Shorts
CHANSON = os.path.join(WORK, 'chanson.mp3')
VOIX = os.path.join(WORK, 'vo_a.mp3')
MINI = os.path.join(WORK, 'miniatures')
FONT = os.path.expanduser('~/.fonts/Fredoka-Bold.ttf')
# Fin instrumentale de la chanson (musique de fond du quiz / jeu / Shorts) : boucle BED0 -> BED1
BED0 = float(os.environ.get('LOULOUP_BED0', '125.2'))
BED1 = float(os.environ.get('LOULOUP_BED1', '140.2'))
