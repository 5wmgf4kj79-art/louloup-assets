---
name: miniatures-textes
description: Créer les 15 miniatures et le fichier TEXTES_YOUTUBE.md (titres, descriptions, chapitres) d'une comptine Louloup, dans l'ordre de publication 01 à 15 (J1 à J7).
---

# Miniatures + textes YouTube

## Ordre de publication (fixe) — 15 publications par semaine (Ivan, 12 déc. : une vidéo longue chaque jour sauf J3 et J7 = Shorts seuls ; Chanson + quiz le J4, jeu « Qui se cache ? » le J6)
| N° | Jour | Vidéo (heure) | Nom du fichier |
|---|---|---|---|
| 01-02 | J1 jeudi | Chanson seule (9 h) + Short quiz 1 (13 h) | `01_J1_Chanson_seule.mp4`, `02_J1_Short_quiz_1.mp4` |
| 03-04 | J2 vendredi | 3 différences n° 1 (9 h) + Short 3 différences 1 (13 h) | `03_J2_3_differences_1.mp4`, `04_J2_Short_differences_1.mp4` |
| 05-06 | J3 samedi | Short quiz 2 (12 h) + Short ombres 1 (16 h) | `05_J3_Short_quiz_2.mp4`, `06_J3_Short_ombres_1.mp4` |
| 07-08 | J4 dimanche | Chanson + quiz (9 h) + Short ombres 2 (13 h) | `07_J4_Chanson_quiz.mp4`, `08_J4_Short_ombres_2.mp4` |
| 09-10 | J5 lundi | 3 différences n° 2 (9 h) + Short 3 différences 2 (13 h) | `09_J5_3_differences_2.mp4`, `10_J5_Short_differences_2.mp4` |
| 11-12 | J6 mardi | Jeu « Qui se cache ? » (9 h) + Short quiz 3 (13 h) | `11_J6_Jeu_Qui_se_cache.mp4`, `12_J6_Short_quiz_3.mp4` |
| 13-15 | J7 mercredi | Short ombres 3 (9 h) + Short quiz 4 (12 h) + Short ombres 4 (16 h) | `13_J7_Short_ombres_3.mp4`, `14_J7_Short_quiz_4.mp4`, `15_J7_Short_ombres_4.mp4` |
Les 2 Shorts (ou 3) d'un même jour n'ont jamais la même couleur de miniature (Ivan, 1er déc.) ni le même animal (ajouté par l'agent le 12 déc.) : répartir les Shorts en conséquence (super-héros : J3 quiz kangourou-chat + ombres guépard-souris ; J4 ombres lion-chien ; J6 quiz aigle-souris ; J7 ombres chat-aigle + quiz lion-chien + ombres éléphant-kangourou).
**Heures (Ivan, 12 déc. : « c'est parfait » ; remplace « Shorts à 9 h » du 3 déc. et « 3 différences à 11 h »)** : **vidéo longue toujours à 9 h** ; un seul Short dans la journée → **13 h** ; 2 Shorts (J3) → **12 h et 16 h** ; 3 Shorts (J7) → **9 h, 12 h et 16 h**. Les heures sont écrites dans `TEXTES_YOUTUBE` (titre de chaque section) et dans les textes des 2 ZIP.
**Toujours numéroter les fichiers dans l'ordre de publication** (Ivan : « je veux tout dans l'ordre » ; sans numéro, le tri alphabétique met « ombres » avant « quiz »). Miniatures : même nom en `.jpg`. Les comptines sortent du jeudi au mercredi. Vidéos des 3 différences et Shorts 3 différences (J2 et J5) : skill `jeu-differences`.

## Miniatures (`outils/montage/miniatures.py`)
- Longues 1280×720 : Chanson seule (rayons bleus, colline, « Chante avec Louloup » en blanc en haut, « <Thème> ! » en gros jaune en bas, Louloup qui chante au centre, 8 personnages détourés autour avec contour blanc) ; Chanson + quiz (rayons orange, « Chanson + Quiz ! », Louloup qui montre, 2 cartes + gros « ? » rouge) ; Jeu (rayons violets, « Qui se cache ? », une ombre dans un rond de lumière, Louloup qui réfléchit).
- Shorts 1080×1920 : « Le quiz de Louloup » ou « Qui se cache ? », les 2 personnages de la vidéo en cartes (en ombre pour les Shorts ombres), « ? », Louloup en bas. **2 Shorts du même jour = couleurs différentes ; chaque miniature = pose de Louloup différente.**
- Regarder une planche des 15 avant de livrer (texte qui chevauche Louloup, « ? » sur une tête, personnage coupé).
- Script de la semaine : copier `comptines/sous-la-mer/montage/miniatures_mer.py` (dernier modèle validé : clips HD de Louloup en tenue via `render_shorts_*.py`, cartes des Shorts = sujet montré ou bonne réponse de chaque question, ombres = silhouettes) et changer : élément de décor du thème (`sable()` + `bulles()` pour la mer, colline pour l'espace…), titres, personnages, et les poses `POSES_Q` / `POSES_O` (clip, image) pour que les 11 soient toutes différentes.
- Sous la mer (4 déc.) : J1 Louloup `5_chante` au centre, J3 `2_montre` en miroir, J5 `3_reflechit_pouce` ; Shorts quiz `1_attente_coucou` 75, `7_parle_ecoute` 75, `4_applaudit_saute` 96, `4_applaudit_saute` 84 ; Shorts ombres `3_reflechit_pouce` 90, `4_applaudit_saute` 60, `6_danse_marche` 84, `7_parle_ecoute` 45.
- Livrer aussi `planche_miniatures.jpg` (les 15 sur une image, dans l'ordre) : Ivan regarde tout d'un coup d'œil sur son téléphone.

## Textes (`TEXTES_YOUTUBE.md`, à la racine du dossier livré)
Dans l'ordre 01 → 15. Pour chaque vidéo, exactement ce format (chaque texte dans son propre bloc, rien d'autre dedans) :

    ## 01 · J1 (jeudi 10 déc.) · 9 h — 01_J1_Chanson_seule.mp4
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
- Chapitres pour Chanson + quiz (« 0:00 La chanson », « m:ss C'est l'heure du quiz ! », une ligne par question, « Bravo ! ») et pour le jeu (une ligne par ombre). Les temps viennent de la timeline réelle des scripts (`ev`), jamais estimés. Pour la Chanson + quiz (J4) : temps vidéo = début du quiz (fin de la chanson, ex. 112 s) + `ev` de `quiz_<x>.py plan` ; pour le jeu (J6) : `jeu_<x>.py plan` ; pour les 3 différences (J2, J5) : un chapitre par niveau (⭐ → ⭐⭐⭐⭐). **Chaque chapitre ≥ 10 s** (sinon YouTube n'en affiche aucun) : une intro de moins de 10 s se fusionne avec le 1er chapitre. Temps arrondis vers le bas.
- Shorts : description de 2 lignes + `#Shorts`. Shorts 3 différences : « Trouve les 3 différences ! 🔍 <thème de la semaine> <émoji> » (ex. « Spécial Noël 🎄 », jamais un autre monde), « 2 jeux avec Louloup et ses amis <de la semaine> : regarde bien les deux images et trouve les 3 différences ! » + `#Shorts #3differences #Louloup`.
- Rappel en fin de fichier : « Pour chaque vidéo : Public → Oui, elle est conçue pour les enfants. Miniature : le fichier du même nom. »
- Modèle complet : `comptines/espace/reference/textes_youtube.md`.
