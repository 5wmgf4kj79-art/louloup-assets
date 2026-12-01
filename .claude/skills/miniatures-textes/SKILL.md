---
name: miniatures-textes
description: Créer les 11 miniatures et le fichier TEXTES_YOUTUBE.md (titres, descriptions, chapitres) d'une comptine Louloup, dans l'ordre de publication J1 à J7.
---

# Miniatures + textes YouTube

## Ordre de publication (fixe)
| Jour | Vidéo | Nom du fichier |
|---|---|---|
| J1 | Chanson seule | `J1_Chanson_seule.mp4` |
| J2 | Short quiz 1 + Short ombres 1 | `J2_Short_quiz_1.mp4`, `J2_Short_ombres_1.mp4` |
| J3 | Chanson + quiz | `J3_Chanson_quiz.mp4` |
| J4 | Short quiz 2 + Short ombres 2 | `J4_Short_quiz_2.mp4`, `J4_Short_ombres_2.mp4` |
| J5 | Jeu « Qui se cache ? » | `J5_Jeu_Qui_se_cache.mp4` |
| J6 | Short quiz 3 + Short ombres 3 | `J6_…_3.mp4` |
| J7 | Short quiz 4 + Short ombres 4 | `J7_…_4.mp4` |
Miniatures : même nom en `.jpg`. Les comptines sortent du jeudi au mercredi.

## Miniatures (`outils/montage/miniatures.py`)
- Longues 1280×720 : Chanson seule (rayons bleus, colline, « Chante avec Louloup » en blanc en haut, « <Thème> ! » en gros jaune en bas, Louloup qui chante au centre, 8 personnages détourés autour avec contour blanc) ; Chanson + quiz (rayons orange, « Chanson + Quiz ! », Louloup qui montre, 2 cartes + gros « ? » rouge) ; Jeu (rayons violets, « Qui se cache ? », une ombre dans un rond de lumière, Louloup qui réfléchit).
- Shorts 1080×1920 : « Le quiz de Louloup » ou « Qui se cache ? », les 2 personnages de la vidéo en cartes (en ombre pour les Shorts ombres), « ? », Louloup en bas. **2 Shorts du même jour = couleurs différentes ; chaque miniature = pose de Louloup différente.**
- Regarder une planche des 11 avant de livrer (texte qui chevauche Louloup, « ? » sur une tête, personnage coupé).

## Textes (`TEXTES_YOUTUBE.md`, à la racine du dossier livré)
Dans l'ordre J1 → J7. Pour chaque vidéo, exactement ce format (chaque texte dans son propre bloc, rien d'autre dedans) :

    ## J1 — J1_Chanson_seule.mp4
    Titre
    ```
    <Thème> avec Louloup 🚀 Comptine pour enfants
    ```
    Description
    ```
    ...
    ```

Règles :
- Titre avec un émoji du thème. Longues : « <Thème> avec Louloup <émoji> Comptine pour enfants », « … Comptine + Quiz des <personnages> », « Qui se cache ? <émoji> Le jeu des ombres <du thème> avec Louloup ». Shorts : « Le quiz de Louloup <émoji> <perso A> et <perso B> », « Qui se cache ? 🌑 <perso A> et <perso B> ».
- Description chaleureuse pour les parents : ce que l'enfant apprend, la liste des personnages avec émoji et adjectif, « Pour les enfants de 2 à 6 ans. », 3-4 hashtags. **Jamais d'appel à commenter ou à s'abonner en commentaire** (vidéos pour enfants).
- Chapitres pour Chanson + quiz (« 0:00 La chanson », « m:ss C'est l'heure du quiz ! », une ligne par question, « Bravo ! ») et pour le jeu (une ligne par ombre). Les temps viennent de la timeline réelle des scripts (`ev`), jamais estimés.
- Shorts : description de 2 lignes + `#Shorts`.
- Rappel en fin de fichier : « Pour chaque vidéo : Public → Oui, elle est conçue pour les enfants. Miniature : le fichier du même nom. »
- Modèle complet : `comptines/espace/reference/textes_youtube.md`.
