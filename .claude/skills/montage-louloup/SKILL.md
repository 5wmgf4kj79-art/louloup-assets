---
name: montage-louloup
description: Le samedi, monter les 3 vidéos longues (Chanson seule, Chanson + quiz, jeu Qui se cache ?) et les 8 Shorts d'une comptine Louloup à partir des fichiers d'Ivan et des animations Kaggle, en adaptant les scripts validés de outils/montage.
---

# Montage de la semaine

**Relis d'abord `LECONS.md`** (règles validées par Ivan). Les scripts de `outils/montage/` ont été validés sur l'espace : tu les **adaptes** au thème (constantes marquées ci-dessous), tu ne changes pas leur logique sans raison. Prends ton temps : tu as la journée.

## 0. Préparer la machine (≈5 min)
```bash
pip install --break-system-packages faster-whisper "rembg[cpu]" opencv-python-headless pillow numpy scipy fonttools brotli
mkdir -p ~/.fonts ~/.u2net && cd /tmp && npm pack @fontsource/fredoka && tar xzf fontsource-fredoka-*.tgz
python3 -c "from fontTools.ttLib import TTFont; f=TTFont('package/files/fredoka-latin-700-normal.woff2'); f.flavor=None; f.save('$HOME/.fonts/Fredoka-Bold.ttf')" && fc-cache -f
# (seulement si personnages sur fond chargé) curl -sL -o ~/.u2net/isnet-anime.onnx https://huggingface.co/tomjackson2023/rembg/resolve/main/isnet-anime.onnx
```

## 1. Dossier de travail
```bash
export LOULOUP_WORK=/tmp/<theme>            # tout le travail ici
export LOULOUP_CLIPS=$LOULOUP_WORK/clips LOULOUP_CLIP_PREFIX=""   # 7 clips : 1_attente_coucou.mp4 … 7_parle_ecoute.mp4
export LOULOUP_ANIM=$LOULOUP_WORK/anim       # 1_xxx.mp4 … 8_xxx.mp4 (Kaggle)
```
Récupérer les animations : `gh`/`curl` sur la release `res-<theme>_anim-…` du dépôt louloup-assets (fichier `<theme>_anim.zip` : `louloup/` 7 clips, `personnages/` 8 boucles). Copier dedans : `chanson.mp3`, `vo_a.mp3` (= voix_off.mp3), les décors (1920×1080 ; redimensionner si besoin). **Décors : `decor_chanson.png` pour la chanson, `decor_quiz.png` pour le quiz et les Shorts quiz, `decor_ombres.png` pour le jeu et les Shorts ombres ; s'il en manque, utiliser `decor_chanson.png` partout** (changer `CFG.DECOR` par vidéo ou faire un config par vidéo), les clips et animations de la release Kaggle. Copier aussi `outils/montage/*.py` dans `$LOULOUP_WORK/scripts/` (tu modifies cette copie, puis tu remonteras les améliorations génériques dans le dépôt).

## 1 bis. Personnages sur fond vert (à partir de « Sous la mer »)
Les personnages d'Ivan et leurs animations Kaggle sont maintenant **sur fond vert** (magenta si le personnage est vert). Donc :
- Couplets de la chanson : incruster l'animation du personnage (chroma vert ou magenta, même méthode que Louloup) **sur le décor de la chanson** (légèrement flouté), personnage centré et grand — au lieu de l'animation plein écran de l'espace. Faire une maquette d'une image et l'envoyer à Ivan la première fois.
- Cartes du quiz, ombres, miniatures : détourage par chroma (propre), plus besoin de rembg.

## 2. Comprendre l'audio (le plus important pour la synchro)
- `python transcrire.py chanson.mp3 ch.json` puis `python transcrire.py vo_a.mp3 vo.json`.
- Sur la chanson, repère : intro parlée, refrains, chaque couplet (début/fin par personnage), pont, refrain final, **phrase du quiz** (« Maintenant, petit malin… »), début de l'**instrumental final** (vérifier avec `ffmpeg -af volumedetect` qu'il n'y a plus de voix).
- Sur la voix off : début/fin de chaque phrase (intro quiz, 8 questions, 8 réponses, fin, intro du jeu, 8 ombres question/réponse, fin du jeu). Coupe aux silences, jamais au milieu d'un mot. Whisper déforme les mots (« Rompch » pour « Ron pchhh ») : c'est normal, seuls les temps comptent.
- Note tout dans `comptines/<theme>/montage.md` (tableau des temps) : c'est ta source pour toutes les vidéos.

## 3. Détourer les personnages → `$LOULOUP_WORK/cut/<n>.png`
- Fond vert/magenta : chroma (même seuils que Louloup), garder la plus grande forme + petites formes collées, lisser le bord.
- Sinon : rembg isnet-anime + GrabCut (voir `LECONS.md` › Technique), puis retirer sol et petits objets.
- Faire une planche des 8 (en couleur + en ombre) et la regarder.

## 4. Constantes à adapter, script par script
| Script | À changer |
|---|---|
| `render_chanson.py` | `CUT0, CUT1` (début phrase du quiz → début instrumental) ; textes du carton titre (`title_img`) ; la liste `T` (temps des sections : titre, intro, refrains, chaque couplet → personnage, pont, refrain final) ; `names` (8 personnages) ; la chaîne `SEQ` des cadrages (une lettre par plan de Louloup, jamais 2 fois la même de suite, G rare). |
| sous-titres | `lignes.json` = [[début, fin, "ligne exacte des paroles"], …] tiré de `ch.json` + `paroles.txt`, puis `python sous_titres.py lignes.json chanson.ass "<Titre>" <CUT0>`. Pour la vidéo quiz, garder les 2 lignes de la phrase du quiz et titre jusqu'à la fin de la chanson. |
| `render_quiz.py` | `SONG_END` (= début instrumental) ; les 3 dernières entrées de `T2` (refrain final + phrase du quiz) ; `QS` : 8 × (question, [2 choix], 'img' ou 'mot', personnage au centre si 'mot', index bonne réponse, (début, fin) voix question, (début, fin) voix réponse). La bonne réponse change de côté. |
| `render_quiz2.py` | temps de l'intro (2 morceaux), `QUIZTXT` (« c'est l'heure du quiz » dans la voix), temps de la fin du quiz (2 morceaux). |
| `render_ombres.py` | `ROUNDS` : 8 × (personnage, « Le nom ! », (voix question), (voix réponse)) dans l'ordre de la voix off ; temps intro/fin du jeu. |
| `render_shorts.py` | accroche (de « c'est l'heure du quiz » à « oreilles »), `QV[7]` (question 8 sans « Et la dernière question »), phrase de fin « À très bientôt ». |
| `render_shorts_ombres.py` | accroche du jeu, phrase de fin. |
| `audio_mix.py` / `render_quiz.py` | `125.2` / `140.2` = début / fin de l'instrumental final de la chanson (musique de fond). |
| `miniatures.py` | titres (« Dans l'espace ! » → thème), personnages des cartes, couleurs (2 Shorts du même jour = couleurs différentes, poses de Louloup toutes différentes). |

Avant de rendre une vidéo entière, rends **6 images clés** (`python -c "import render_x as r; cv2.imwrite(..., r.frame(t))"`) et regarde-les.

## 5. Rendu (24 i/s, libx264 crf 19 veryfast)
- Chanson seule : `render_chanson.py out.mp4`, puis ffmpeg : audio de la chanson avec la phrase du quiz retirée (`atrim` + `acrossfade=d=0.25`) + `ass=chanson.ass`.
- Chanson + quiz : `render_quiz2.py audio quiz.wav`, puis la vidéo en 2 moitiés en parallèle (`render_quiz2.py partA.mp4 0 <milieu>` et `… partB.mp4 <milieu>` ; le milieu × 24 doit être entier), concat + `ass=quiz.ass` + `quiz.wav`.
- Jeu : `render_ombres.py audio jeu.wav`, puis 2 moitiés, concat.
- Shorts : `render_shorts.py 0..3` et `render_shorts_ombres.py 0..3` (2 à la fois).
- Durées de l'espace pour comparer : chanson 2 min 13, quiz 4 min 35, jeu 2 min 12, Shorts 35-41 s.

## 6. Ensuite
Skill `miniatures-textes`, puis `controle-qualite`, puis `livraison`. Note dans `STATUT.md` chaque vidéo terminée (si la session s'arrête, la suivante reprend là).

## Bruitages (depuis le 3 déc.)
- Vrais cris et bruits : `outils/sons/bibliotheque/<thème>/<nom>.mp3` (83 extraits de 4 s, liste dans `INDEX.md`). Tout autre son : `outils/sons/catalogue_bigsoundbank.json` (3 504 sons) puis `python outils/sons/chercher_son.py prendre <n°> <nom>` et `extrait.py`. Sons rares (baleine, dauphin, lion…) : Wikimedia Commons (`chercher_son.py commons <mots>`, vérifier la licence) ou ElevenLabs « Effets sonores » par Ivan.
- Ne jamais faire dire un cri par la voix off : la voix pose la question, le vrai bruitage répond. L'agent n'entend pas : faire écouter un essai à Ivan pour tout nouveau son important.

## Lèvres synchronisées sur Louloup en tenue (greffe du museau — V4 sous la mer, 4 déc.)
- Ivan a REFUSÉ : gros plans sans tenue (marionnette Kling), bouche Kling collée sur le modèle de base, bouches des clips qui bougent au hasard (V1), gros zooms flous (V1), début non synchro / bouche qui s'efface (V2, V3).
- Méthode : skill `lipsync-louloup`, section « Greffe sur Louloup en tenue », et `outils/lipsync/greffe/LISEZMOI.md`.
- Cadrages : seulement large (1,0) et moyen (1,25). **Plus de gros plan ×1,8** (flou).
- **Début de la vidéo (V5, 4 déc.)** : dynamique mais **calme** (chanson pour enfants). V4 refusée : « trop de cuts » (8 animaux en 20 s). Règle : au plus 3 animaux dans les 20 premières secondes, ≥ 1,4 s chacun, entrée douce (petit zoom qui se pose). Gros chiffres 3-2-1 calés sur la voix et vague de bulles sur « plongeon » : gardés.
- **V6 aimée par Ivan (4 déc.)** ; V7 = la même méthode sur TOUS les refrains (plus de greffe). Comptes chantés (3-2-1, 5-4-3-2-1) = gros chiffres jaunes calés sur chaque mot.
- **V8 (4 déc.)** — demandes d'Ivan sur la V7 :
  - **Bouche en rond sur les « glou » / « ou » / « o »** : les clips n'ont presque pas de bouche ronde. Mesurer la forme (`outils/lipsync/greffe/forme_bouche.py` → largeur/hauteur par image, petit = rond), trouver la vraie série ronde (sous la mer : `5_chante` images 78-87) et la jouer au ralenti sur le mot, en plan moyen (1,25) pour qu'on la voie. Éviter les images où il cligne des yeux. `natif2.py` ajoute aussi un coût « rondeur » (O/OU) et « largeur » (A/É/I).
  - **Titre** : JAMAIS de rebond qui saute (« à-coup bizarre »). Apparition = fondu 0,5 s + petit zoom 0,90→1,00 lissé (smoothstep), puis très lente avancée, puis **fondu enchaîné** ≈0,3 s vers le premier plan de Louloup.
  - **Couplets** : lente avancée de caméra 1,00→1,06 (lissée) sur chaque personnage, pour que l'image vive.
  - **V9 (Ivan) : bouche ronde TENUE pendant tout le mot sur « Loulou » et « plongeon »** (pas seulement une image). `natif2.py` : zones = ces mots (mots_v2.json) ; dans une zone, seules les vraies images rondes yeux ouverts sont permises (`ROND_OK`), vitesse jusqu'à 0,375× autorisée UNIQUEMENT dans la zone ; un plan qui contient une zone prend `5_chante` ; deux `5_chante` de suite → le 2e en miroir. Les effets (bulles, chiffres) ne doivent jamais cacher la bouche pendant ces mots : bulles APRÈS « plongeon ».
  - **V10 VALIDÉE par Ivan (« j'adore ») = méthode de référence pour toutes les chansons.** Script : `comptines/sous-la-mer/montage/render_chanson_v10.py` + `outils/lipsync/greffe/natif2.py`.
  - **V10 — conseil d'Ivan (4 déc.)** : « Pas obligé de le montrer en train de chanter. Là où tu galères avec la synchro, fais-le danser, bouger, fais un zoom, même avec les autres animaux qui dansent : joyeux, festif. » Donc :
    - garder la vraie bouche seulement là où elle marche bien (corrélation ≥ 0,6) ou sur les mots clés (« Loulou », glouglou, comptes) ;
    - plans faibles → `D:<clip>:<début>:<vitesse>` = Louloup qui danse (`6_danse_marche`, `4_applaudit_saute`) avec zoom avant doux (pieds visibles) ;
    - « tout le monde », « avec les poissons », fin de chanson → `F:<clip>:<début>:<vitesse>:<amis>` = fête : Louloup danse au centre, 4 ou 8 animaux autour (rang du fond plus petit), chacun rebondit sur le temps (librosa beat_track → `ls/beats.npy`, ici 152 BPM) et se balance sur 2 temps, lent zoom arrière ;
    - après les couplets 1-4, ce sont ces 4 amis qui dansent ; sur la fin, les 8.
  - Contrôle « à-coups » : différence moyenne entre images consécutives ; tout pic qui n'est pas une coupe (ni un changement de sous-titre) = à corriger.
- **Bouche au début = la VRAIE bouche des clips** `5_chante` / `7_parle_ecoute` (aucune greffe : sur une tête de 3/4 la greffe est « horrible »), clip joué vers l'avant à **vitesse constante par plan** (0,8-1,3×), départ et vitesse choisis pour que sa bouche suive la voix : `outils/lipsync/greffe/natif.py`.
- **Voix trop forte** (« il crie trop » sur « Glouglou… ici Loulou ! ») : baisser seulement la voix avec la piste demucs (mix + (g−1)·voix, ici −4,5 dB) ; attention, la voix demucs est décalée de 1105 échantillons à 48 kHz (23 ms) par rapport au MP3 : mesurer le décalage par corrélation avant.
- Toujours regarder les planches de bouche (`planche_v4.py`, mot chanté sous chaque image) avant le rendu complet.

## Shorts (validés par Ivan le 4 déc. sur sous la mer : « parfait, nickel »)
- Script de référence : `comptines/sous-la-mer/montage/render_shorts_mer.py` (copier, changer QUIZ / OMBRES / accroches / fin pour le thème). Variables : `LOULOUP_CLIPS_HD` (Louloup net, clips ×4), `LOULOUP_BED=<début>,<fin>` (fin instrumentale de la chanson en musique de fond).
- **Un Short se suffit à lui-même : la réponse doit se VOIR à l'écran.** Couleur = le personnage en grand au milieu + 3 ronds de couleur ; Combien = les personnages au milieu + chiffres 1/2/3 avec points, un numéro jaune apparaît sur chaque personnage quand la voix compte ; « Où est… ? » / « Qui fait… ? » = 3 personnages. Refusé : 3 fois le même personnage en 3 couleurs (n'a de sens que si on a vu la chanson).
- Ombres : ombre dans le rond de lumière + 3 choix ; accroche ≤ 5 s (couper « Coucou les amis » et la fin de phrase si besoin).
- Louloup : image Kling entière la plus proche, jamais de fondu entre 2 images. Son normalisé −16 LUFS.
