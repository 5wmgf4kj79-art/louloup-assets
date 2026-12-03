# Lip-sync de Louloup (méthode studio)
1. `preparer_bouches.py kling_parle.mp4 marionnette/` : tête + 8 bouches + clignement (fait une fois, à partir de la vidéo Kling d'Ivan).
2. Chanson : séparer la voix avec demucs (modèle htdemucs officiel, récupéré sur Hugging Face `anchor-flux/demucs-htdemucs`, renommé `955717e8-8726e21a.th`, empreinte vérifiée) :
   `python -m demucs --repo <dossier_modele> -n 955717e8 --two-stems vocals -d cpu -o sep chanson.mp3` (1 min pour 2 min 30).
   Voix off : utiliser directement le MP3.
3. `transcrire.py vocals.wav mots.json` (whisper, temps de chaque mot).
4. `lipsync.py essai vocals.wav mots.json chanson.mp3 decor.png t0 t1 sortie.mp4 [bpm/2]`.
Règles de fluidité : une bouche tient au moins 2 images (≤ 12 changements/s), pas de fondu entre bouches, tête qui se balance doucement en rythme, clignement toutes les 2,5-4,5 s.
