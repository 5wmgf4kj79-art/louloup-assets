---
name: controle-qualite
description: Vérifier les vidéos, Shorts et miniatures Louloup avant livraison (planches d'images, durées, synchro des lèvres, raccords, textes) et corriger ce qui ne va pas.
---

# Contrôle qualité (obligatoire avant toute livraison)

Ivan a dit : « ne bâcle pas ». Il vérifie à la fin, mais il ne doit trouver que des détails. Pour chaque vidéo :

1. **Durées et format** : `ffprobe` → durée attendue (± 5 s par rapport à l'espace, sauf raison), 1920×1080 ou 1080×1920, 24 i/s, audio présent.
2. **Planche des moments clés** (extraire avec ffmpeg `-ss t -frames:v 1`, assembler en grille, **la regarder**) :
   - chanson : carton titre, 1er refrain (plan large / moyen / gros plan), chaque couplet (bon personnage pendant son couplet), pont, défilé final ;
   - quiz : le fondu, « C'est l'heure du quiz ! », chaque question (texte lisible, bonnes cartes), un compte à rebours, chaque réponse (bonne en vert, la bonne !), la fin ;
   - jeu : chaque ombre, chaque révélation (nom juste), la fin ;
   - Shorts : accroche, questions, réponses, fin.
3. **Lèvres = voix** : pour 3 phrases au hasard, planche de la tête de Louloup toutes les 0,2 s pendant la phrase et juste après → bouche qui bouge pendant, fermée après. Sur toute la chanson, calculer le % d'images où « bouche qui bouge » = « voix présente » (voix isolée) : viser au moins 95 % (v6 validée : 97 %). Si un changement de vitesse de Louloup se voit, revenir à la vitesse normale.
4. **Raccords de Louloup** : planche toutes les 1/24 s autour de 3 raccords de clips → pas de saut visible.
5. **Audio** : pas de coupure au milieu d'un mot, la voix off commence après le fondu, tics et ding présents, musique de fond pas trop forte (≈ 0,22), pas de voix dans le fond musical.
6. **Sous-titres** : paroles exactes (« Louloup » avec p), ne débordent pas, synchronisées.
7. **Miniatures** : planche des 11 ; rien ne chevauche, textes lisibles, couleurs différentes le même jour.
8. **Textes** : 11 entrées dans l'ordre J1→J7, chapitres = vrais temps, pas d'appel à commenter.

Si un point échoue : corriger, re-rendre, re-vérifier. Note dans `STATUT.md` ce qui a été vérifié. Si tu as un doute que tu ne peux pas trancher, livre quand même et signale-le clairement à Ivan dans la notification et en haut de `TEXTES_YOUTUBE.md`.
