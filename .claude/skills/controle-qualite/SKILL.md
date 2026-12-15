---
name: controle-qualite
description: Vérifier les vidéos, Shorts et miniatures Louloup avant livraison (planches d'images, durées, synchro des lèvres, raccords, textes) et corriger ce qui ne va pas.
---

# Contrôle qualité (obligatoire avant toute livraison)

Ivan a dit : « ne bâcle pas ». Il vérifie à la fin, mais il ne doit trouver que des détails. Pour chaque vidéo :

1. **Durées et format** : `ffprobe` → durée attendue (± 5 s par rapport à l'espace, sauf raison), 1920×1080 ou 1080×1920, 24 i/s, audio présent.
2. **Planche des moments clés** (extraire avec ffmpeg `-ss t -frames:v 1`, assembler en grille, **la regarder**) :
   - chanson : carton titre, 1er refrain (plan large / moyen, jamais de gros plan ×1,8), chaque couplet (bon personnage pendant son couplet), pont, défilé final ;
   - quiz : le fondu, « C'est l'heure du quiz ! », chaque question (texte lisible, bonnes cartes), un compte à rebours, chaque réponse (bonne en vert, la bonne !), la fin ;
   - jeu : chaque ombre, chaque révélation (nom juste), la fin ;
   - Shorts : accroche, questions, réponses, fin. **Question test : « un enfant qui n'a jamais vu la chanson peut-il répondre en regardant l'écran ? »** (le sujet est montré, la bonne réponse est parmi 3 images, couleur = vraie couleur du personnage, compte animé sur « un, deux, trois »). Accroche ≤ 5 s, aucun renvoi à la vidéo longue.
   - Plans de fête/danse : pieds visibles, personne coupé au bord, animaux qui ne se chevauchent pas.
   - 3 différences : **tout est de la semaine** (Ivan, 15 déc.) : Louloup en tenue de la semaine (vidéos, Shorts, miniatures), seulement les personnages de la semaine dans tous les jeux et sur l'écran de début/fin (aucun poisson, pieuvre, autre monde). `jeux.controle(g)` sur le plan (0 erreur), puis planche de chaque réponse : les 3 cercles sont sur les vraies différences, aux 2 endroits, bien séparés.
3. **Lèvres = voix** : pour 3 phrases au hasard, planche de la tête de Louloup toutes les 0,2 s pendant la phrase et juste après → bouche qui bouge pendant, fermée après. Sur toute la chanson, calculer le % d'images où « bouche qui bouge » = « voix présente » (voix isolée) : viser au moins 95 % (v6 validée : 97 %). Si un changement de vitesse de Louloup se voit, revenir à la vitesse normale.
   - **Mots en « ou / o »** (Loulou, plongeon, glouglou…) : crop de la bouche (autour du nez) 8 images par mot → bouche ronde tout le mot, yeux ouverts.
4. **Saccades** : `python3 outils/montage/qc_saccades.py video.mp4` → liste les pics de mouvement entre 2 images ; chaque pic doit être une coupe voulue ou un changement de sous-titre (≈ 6-7 par chanson). Un pic au milieu d'un plan = saut à corriger.
   **Raccords de Louloup** : planche toutes les 1/24 s autour de 3 raccords de clips → pas de saut visible.
5. **Audio** : pas de coupure au milieu d'un mot, la voix off commence après le fondu, tics et ding présents, musique de fond pas trop forte (≈ 0,22), pas de voix dans le fond musical.
6. **Sous-titres** : paroles exactes (« Louloup » avec p), ne débordent pas, synchronisées.
7. **Miniatures** : planche des 15 ; rien ne chevauche, textes lisibles, couleurs différentes le même jour.
8. **Textes** : 15 entrées dans l'ordre 01→15 (J1→J7, ordre de la skill `miniatures-textes`), chapitres = vrais temps, pas d'appel à commenter.

**Mémoire** : ne jamais lancer plus de 2 rendus HD à la fois pendant les corrections.

Si un point échoue : corriger, re-rendre, re-vérifier. Note dans `STATUT.md` ce qui a été vérifié. Si tu as un doute que tu ne peux pas trancher, livre quand même et signale-le clairement à Ivan dans la notification et en haut de `TEXTES_YOUTUBE.md`.
