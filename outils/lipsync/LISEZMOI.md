# Lip-sync de Louloup (méthode studio)
1. `preparer_bouches.py kling_parle.mp4 marionnette/` : tête + 8 bouches + clignement (fait une fois, à partir de la vidéo Kling d'Ivan).
2. Chanson : séparer la voix avec demucs (modèle htdemucs officiel, récupéré sur Hugging Face `anchor-flux/demucs-htdemucs`, renommé `955717e8-8726e21a.th`, empreinte vérifiée) :
   `python -m demucs --repo <dossier_modele> -n 955717e8 --two-stems vocals -d cpu -o sep chanson.mp3` (1 min pour 2 min 30).
   Voix off : utiliser directement le MP3.
3. `transcrire.py vocals.wav mots.json` (whisper, temps de chaque mot).
4. `lipsync.py essai vocals.wav mots.json chanson.mp3 decor.png t0 t1 sortie.mp4 [bpm/2]`.
Règles de fluidité : une bouche tient au moins 2 images (≤ 12 changements/s), pas de fondu entre bouches, tête qui se balance doucement en rythme, clignement toutes les 2,5-4,5 s.

## v2 (après refus de la v1 par Ivan : coins de bouche figés = saccadé)
`lipsync_video.py essai kling.mp4 mesures_bouches.json vocals.wav mots.json chanson.mp3 decor.png t0 t1 sortie.mp4`
On ne colle plus de bouche : on recompose la vidéo Kling entière. Pour chaque image, on choisit l'image Kling dont tout le visage
correspond à l'ouverture voulue (chaque syllabe ouvre puis referme la bouche), en privilégiant les suites naturelles de Kling
et les sauts entre images presque identiques (programmation dynamique). Les images « tenues » deviennent un ralenti (flot optique).
Contrôle : l'écart moyen entre deux images de la sortie (6,4) est plus faible que dans la vidéo Kling elle-même (10,5).

## v3 « fluide » (après refus de la v2 : sauts visibles)
`lipsync_fluide.py essai kling.mp4 ouverture_v2.json vocals.wav mots.json chanson.mp3 decor.png t0 t1 sortie.mp4 [echelle=0.5] [vitesse_max=1.0]`
Aucun saut : la position dans la vidéo Kling avance/recule en continu (quarts d'image, flot optique), accélération pénalisée,
la vidéo « joue » (~0,6×) quand Louloup chante, va vers une bouche fermée dans les silences, évite les clignements longs (yeux.json).
Réglages v4 (après « trop ralenti ») : accélération 0,2, poids ouverture 30, vitesse max 2,5, cible ×1,35 peu lissée. Écart moyen 7,4 (Kling 10,5), corrélation syllabes 0,89.
