---
name: jeu-differences
description: Monter les vidéos longues « Le jeu des 3 différences » (20 min, ~22 jeux, 2 par semaine) avec les règles automatiques validées par Ivan (outils/differences/).
---

# Jeu des 3 différences (validé par Ivan le 4 déc. : « parfait les différences »)

**Relis `LECONS.md` › « Jeu des 3 différences »**. Scripts : `outils/differences/` (`jeux.py` = fabrication + contrôle des jeux, `render_long.py` = vidéo, `miniature.py`). Éléments : `comptines/3-differences/` (décors, personnages, voix générique, musiques).

## Écran (maquette validée le 2 déc., ne pas changer sans maquette)
Fond en rayons, titre jaune « Trouve les 3 différences ! », 2 images 900×506 cadre blanc côte à côte, Louloup **en tenue de la semaine** en bas à gauche (clips entiers vers l'avant, synchro labiale sur la voix générique, pouce levé au ding), compte à rebours au centre, 3 ronds qui se cochent à droite. Réponses : cercles rouges contour blanc sur les 2 images, un par un. **Intro courte** (Ivan : l'intro de la vidéo 1 était trop longue).

## Règles automatiques (`jeux.py`, ne jamais les retirer)
- 3 différences de **3 familles différentes** (disparu et « en plus » = même famille) ;
- centres à ≥ 470 px (scène 1600×900), cercles qui ne se touchent pas ;
- couleur changée seulement si sa teinte est à > 50° du décor autour (jamais bleu sur bleu) ;
- « retourné » seulement pour un personnage qui regarde d'un côté ; agrandi ×1,5 ; jamais « plus petit » ;
- **la même différence (type + personnage, ex. « couleur chat ») jamais 2 fois dans une vidéo** (`make_game(interdits=…)` l'exclut au tirage ; le plan affiche « répétitions dans la vidéo : 0 ») ;
- dans chaque monde, les jeux vont du plus facile (moins de personnages) au plus dur (`progression()`) ;
- la ferme n'a que 6 personnages : quand toutes les scènes à 5 sont déjà prises (vidéos précédentes), il ne reste que des jeux à 3-4 personnages. S'il reste une répétition : `python3 render_long.py reparer <dossier>` refait seulement les jeux en cause (même monde, même décor, de n personnages jusqu'à 3) puis remet la progression. Il faudra la vache et le cheval (à demander à Ivan) pour les prochaines vidéos ;
- les mondes et combinaisons tournent d'un jeu à l'autre, et `scenes_deja()` empêche de refaire une scène (même décor + mêmes personnages) des vidéos déjà faites.

## Faire une vidéo
```bash
cd outils/differences
python3 render_long.py plan  ../../comptines/3-differences <graine> [monde:nb,...]   # -> plan_video_XX.json
python3 render_long.py reparer <dossier>        # si « répétitions dans la vidéo » > 0
python3 -c "import json,jeux; P=json.load(open('<plan>')); print([jeux.controle(g) for g in P])"  # 0 erreur partout
python3 render_long.py video ../../comptines/3-differences 2 4    # TEST : 4 jeux, 2 processus
python3 render_long.py video ../../comptines/3-differences 2      # vidéo complète (~20 min, ~22 jeux)
```
- **Au plus 2 processus** (4 = manque de mémoire). Ne pas mettre `| head` derrière.
- Contrôle : planche de chaque jeu (`python3 planche.py <plan.json> <sortie.jpg>` : image A | image B avec les cercles ; découper le plan par 5 jeux pour que l'image reste lisible) → chaque cercle est sur une vraie différence, visible pour un enfant de 4 ans. Le tirage affiche « répétitions dans la vidéo : 0 » (sinon refaire avec une autre graine). Puis skill `controle-qualite`.
- Livraison : compressée < 95 Mo dans `louloup-videos/3-differences/3_differences_video_XX.mp4`, envoyée à Ivan (skill `livraison`). Recette (20 min → ~88 Mo, image identique à l'œil) :
  `ffmpeg -i video.mp4 -i audio.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 26 -pix_fmt yuv420p -af loudnorm=I=-16:TP=-1.5:LRA=11 -c:a aac -b:a 128k -ar 48000 -shortest -movflags +faststart video_final.mp4` (avec le son à 192k on dépasse : 97 Mo).
- Contrôle de la vidéo finie : 18 images clés (intro, début / recherche / 3 cercles des jeux 1, 8, 14, 20, 25, fin), `ebur128` (≈ -17 LUFS), `silencedetect` (aucun trou), durée ffprobe. Miniature : `python3 miniature.py <n° du jeu> <plan.json> <sortie.jpg>` (choisir un jeu d'un autre monde que la miniature de la vidéo précédente, avec un changement de couleur bien visible).
- **Publication (Ivan, 12 déc. ; remplace J1/J3 du 5 déc.)** : les 2 vidéos de la semaine sortent **J2 (vendredi) et J5 (lundi)**, chacune avec un Short 3 différences le même jour. Les livrer aussi dans le dossier de la semaine sous les noms `03_J2_3_differences_1.mp4` / `09_J5_3_differences_2.mp4` (+ miniatures `.jpg` du même nom ; numéros = ordre de publication, voir skill `livraison`) et mettre leurs textes à leur place dans `TEXTES_YOUTUBE.md` de la semaine.

## Monde de la semaine (règle d'Ivan du 15 déc., remplace « ~6 jeux puis les autres mondes »)
**TOUT est de la semaine, partout** : chaque semaine, un **monde avec les 8 personnages de la comptine de la semaine** sur ses décors (chanson, quiz, ombres). **Tous les jeux des 2 vidéos et des 2 Shorts viennent de ce monde** ; l'écran de début et de fin montre ses 8 personnages ; **Louloup est dans la tenue de la semaine** (clips `comptines/<theme>/anim/louloup/`, jamais Louloup plongeur de Sous la mer) dans les vidéos, les Shorts et les miniatures. Erreur du 15 déc. : Noël et super-héros avaient Louloup plongeur + poisson, pieuvre… (outil écrit la semaine Sous la mer, Louloup en dur). Musique = la chanson de la semaine **sans la voix** (demucs). **20 min gardées et jamais la même différence 2 fois dans une vidéo** (Ivan, 15 déc.) : avec seulement 8 personnages, être **créatif** sur les différences (détail ajouté comme 3 boules sur le sapin, une partie qui change de couleur, penché, élément du décor qui change…). Rien à demander à Ivan : tout vient de ses fichiers de la semaine. Personnage avec une lettre sur le costume : jamais « retourné ».

## 2 Shorts verticaux « 3 différences » par semaine (validés par Ivan le 5 déc. : « C'est parfait »)
Un le vendredi J2 avec la 3 différences n° 1 (`04_J2_Short_differences_1`), un le lundi J5 avec la n° 2 (`10_J5_Short_differences_2`) (ordre d'Ivan du 12 déc.).
- Écran 1080×1920 (maquette validée `comptines/3-differences/maquette/maquette_short_vertical.jpg`) : titre en haut, image A au-dessus de l'image B (1020 px de large), Louloup en bas à gauche tourné vers le jeu (clips HD ×4, image entière la plus proche, jamais d'image fondue), compte à rebours + 3 ronds à droite de Louloup (x < 940 : les boutons YouTube sont à droite ; rien d'important sous y = 1640 : titre YouTube en bas). Fin : « Bravo ! À bientôt ! » + 8 amis.
- Contenu : **2 jeux repris des 2 vidéos longues de la semaine** (Ivan : « prends des exemples sur les vidéos longues »), du monde de la semaine (jamais d'un autre monde), sans « retourné » (trop fin sur téléphone), différences bien visibles (couleur, grand, disparu, en plus). ~1 min 40 par Short (même rythme et même voix que la vidéo longue) ; accroche « Est-ce que tu peux trouver les 3 différences ? » sur l'image du 1er jeu dès la 1re seconde ; jamais « la dernière ». Noter les jeux pris dans `comptines/3-differences/shorts/shorts.json` (ne pas les reprendre).
- Couleurs : les 2 Shorts de la semaine de 2 couleurs différentes (bleu / violet en vidéo).
```bash
cd outils/differences
python3 render_short.py maquette <dossier> plan_video_03.json:0,plan_video_02.json:12 bleu    # 3 images clés
python3 render_short.py video    <dossier> plan_video_03.json:0,plan_video_02.json:12 bleu    # -> short.mp4 (~2 min de rendu, ~12 Mo)
```
- Contrôle : `jeux.controle` = [] pour les 2 jeux, planche (accroche, recherche, compte à 3, ding, 3 ronds de chaque jeu, fondu, fin), bouche de Louloup (3 phrases), `qc_saccades.py` (0 pic), -16,5 LUFS, 0 trou.
- Miniatures : `python3 miniature_short.py <1|2> <sortie.jpg>` (réglages `SHORTS` dans le script) = titre « Trouve les 3 différences ! », les 2 images du 1er jeu en cartes inclinées, **Louloup qui fait le pouce en l'air** en bas (`3_reflechit_pouce` 72, et 85 en miroir pour le 2e) + gros « ? » rouge de l'autre côté. **Pas de loupe ni d'accessoire dessiné dans la main de Louloup** (Ivan, 5 déc. : « horrible »). Couleur de fond : bleu (Short 1) + orange (Short 2), différente de la miniature de la vidéo longue 3 différences sortie le même jour.
- Musique : instrumentales des comptines (~20 %). Voix off générique réutilisée chaque semaine (ne pas en redemander).
