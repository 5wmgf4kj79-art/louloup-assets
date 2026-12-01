"""Chemins du montage. Changer LOULOUP_WORK (dossier de travail du thème) au lieu de modifier les scripts."""
import os
WORK = os.environ.get('LOULOUP_WORK', '/home/claude/montage')          # dossier de travail du thème
CLIPS = os.environ.get('LOULOUP_CLIPS', '/home/claude/res/astronaute')  # 7 clips de Louloup en tenue (fond vert)
CLIP_PREFIX = os.environ.get('LOULOUP_CLIP_PREFIX', 'astronaute_')      # ex. astronaute_5_chante.mp4
ANIM = os.environ.get('LOULOUP_ANIM', '/home/claude/anim')              # 8 personnages animés (1_xxx.mp4)
CUT = os.path.join(WORK, 'cut')                                         # personnages détourés (PNG)
DECOR = os.path.join(WORK, 'decor_chanson.png')
CHANSON = os.path.join(WORK, 'chanson.mp3')
VOIX = os.path.join(WORK, 'vo_a.mp3')
MINI = os.path.join(WORK, 'miniatures')
FONT = os.path.expanduser('~/.fonts/Fredoka-Bold.ttf')

# Temps de la chanson du thème (secondes) — à adapter à chaque thème
CUT0 = 118.0          # début de la phrase du quiz
INSTRU_DEBUT = 125.2  # début de l'instrumental final
INSTRU_FIN = 140.2    # fin de l'instrumental final
FIN_CHANSON = 140.4   # durée totale de la chanson (fin du MP3)
