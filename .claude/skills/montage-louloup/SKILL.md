---
name: montage-louloup
description: Dès que tous les fichiers d'Ivan sont là (sans attendre le samedi), monter LES 15 PUBLICATIONS de la semaine : 3 vidéos longues (Chanson seule, Chanson + quiz, jeu Qui se cache ?), 8 Shorts, ET les 4 vidéos « 3 différences » (2 longues + 2 Shorts, skill jeu-differences), à partir des fichiers d'Ivan et des animations Kaggle, en adaptant les scripts validés de outils/montage.
---

# Montage de la semaine

**Relis d'abord `LECONS.md`** (règles validées par Ivan). Les scripts de `outils/montage/` sont tes outils : tu les réutilises et tu les adaptes. **Les versions finales validées (espace, Sous la mer, super-héros v6) sont une inspiration, pas un modèle à copier** (règle d'Ivan du 12 déc.) : chaque chanson est différente, construis le montage à partir de la nouvelle chanson. Prends ton temps : tu as la journée.

**Liste des 15 publications à livrer (ordre d'Ivan du 12 déc. ; ne jamais en oublier : le 12 déc., les 4 « 3 différences » avaient été oubliées)** : 01 Chanson seule · 02 Short quiz 1 · 03 3 différences 1 (longue) · 04 Short 3 différences 1 · 05 Short quiz 2 · 06 Short ombres 1 · 07 Chanson + quiz · 08 Short ombres 2 · 09 3 différences 2 (longue) · 10 Short 3 différences 2 · 11 Qui se cache ? · 12 Short quiz 3 · 13 Short ombres 3 · 14 Short quiz 4 · 15 Short ombres 4 (noms exacts : skill `miniatures-textes`). **Les 4 vidéos 3 différences (03, 04, 09, 10) se font avec la skill `jeu-differences`, en même temps que le reste.** + 15 miniatures + `TEXTES_YOUTUBE.md` (skill `miniatures-textes`).

**Formats validés par Ivan (4 déc., sous la mer) = la référence à reproduire chaque semaine** : Chanson seule V10, Shorts quiz V2 et ombres V1, jeu des 3 différences (skill `jeu-differences`). Scripts de référence : `comptines/sous-la-mer/montage/` (`render_chanson_v10.py`, `render_shorts_mer.py`) + `outils/lipsync/greffe/natif2.py`.

## 0. Préparer la machine (≈5 min)
```bash
pip install --break-system-packages faster-whisper "rembg[cpu]" opencv-python-headless pillow numpy scipy fonttools brotli demucs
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
- **Fait et validé en maquette pour Sous la mer (5 déc.)** : `outils/montage/chroma.py` (détourage doux vert/magenta, `python chroma.py entree.png cut/<n>.png`) et `outils/montage/chars.py` (personnage animé incrusté, centré, décor flouté, zoom lent). Scripts complets adaptés de la semaine : `comptines/sous-la-mer/scripts/` (+ `env.sh`) = outils fond vert (un décor par vidéo via `LOULOUP_DECOR` / `LOULOUP_DECOR_FOND`, musique de fond via `LOULOUP_BED0/1`). Dernière Chanson seule validée : `comptines/super-heros/scripts/` (v6, intro calée sur la voix isolée) : s'en inspirer.
- **2 actions par personnage** : la release Kaggle contient aussi `<n>_<nom>_b.mp4` (clé `extras`). Pendant son couplet, enchaîner action 1 (1re ligne) puis action 2 (le détail de la 2e ligne), sans coupure, même cadrage. **Avant, regarder chaque `_b` image par image** (planche) : si l'objet se déforme ou vole dans tous les sens (balai de Noël, Ivan 14 déc. : « horrible »), ne pas l'utiliser (retirer le fichier du dossier ANIM : `chars.py` reprend l'action 1).
- Phrase du quiz retirée : choisir CUT1 − CUT0 = un nombre entier de mesures (tempo par autocorrélation) pour garder le rythme. Fin instrumentale longue : défilé + applaudit (clip joué une fois) puis fondu de la musique.

## 2. Comprendre l'audio (le plus important pour la synchro)
- **Isoler la voix de la chanson** : `python -m demucs --two-stems=vocals -n htdemucs -o sep chanson.mp3` → `sep/htdemucs/chanson/vocals.wav`. Repérer quand la voix est présente (énergie de `vocals.wav`) : c'est la référence pour la bouche de Louloup dans toute la chanson (règle d'or de la bouche, `LECONS.md`).
- `python transcrire.py chanson.mp3 ch.json` puis `python transcrire.py vo_a.mp3 vo.json` (pour le texte et le début des phrases ; si Ivan a déposé le .m4a de Suno, `paroles_suno.srt` donne des débuts de ligne fiables).
- **Marqueurs précis** (indispensables pour la bouche) : Whisper avec les vraies paroles en invite, sur la voix séparée (demucs) ET sur le mix → `mots_v2.json` (`outils/lipsync/greffe/transcrire_marqueurs.py`). Toujours **vérifier un MP3 reçu par transcription** (une voix off reçue était celle d'un autre thème).
- Sur la chanson, repère : intro parlée, refrains, chaque couplet (début/fin par personnage), pont, refrain final, **phrase du quiz** (« Maintenant, petit malin… »), début de l'**instrumental final** (vérifier sur `vocals.wav` qu'il n'y a plus de voix).
- Sur la voix off : début/fin de chaque phrase (intro quiz, 8 questions, 8 réponses, fin, intro du jeu, 8 ombres question/réponse, fin du jeu). Coupe aux silences, jamais au milieu d'un mot. Whisper déforme les mots (« Rompch » pour « Ron pchhh ») : c'est normal, seuls les temps comptent.
- Note tout dans `comptines/<theme>/montage.md` (tableau des temps) : c'est ta source pour toutes les vidéos.

## 3. Détourer les personnages → `$LOULOUP_WORK/cut/<n>.png`
- Fond vert/magenta : chroma (même seuils que Louloup), garder la plus grande forme + petites formes collées, lisser le bord.
- Sinon : rembg isnet-anime + GrabCut (voir `LECONS.md` › Technique), puis retirer sol et petits objets.
- Faire une planche des 8 (en couleur + en ombre) et la regarder.

## 4. Chanson seule — recette V10 (VALIDÉE par Ivan le 4 déc. : « j'adore, c'est très très bien »)
**Dernière Chanson seule validée : Noël (15 déc., « vraiment parfait »)** : `comptines/noel/montage/chanson_noel.py` + `sync.py` (`seq3` pour les phrases parlées-chantées du début). Le nouveau style (11 déc. : Louloup chante peu, gestes de ses 7 clips) et la règle d'or de la bouche (`5_chante` par défaut) **priment** sur la recette V10 ci-dessous, gardée pour ses outils (bouche ronde, contrôles).
Script V10 : copier `comptines/sous-la-mer/montage/render_chanson_v10.py` (+ `rendre_moitie.py`) et adapter les constantes. Ordre de travail :

**4.1 Audio**
- Retirer la phrase du quiz (« Maintenant, petit malin… ») : `CUT0` (début de la phrase) → `CUT1` (début de l'instrumental), `atrim` + `acrossfade=d=0.25`, fondu de sortie 2,5 s.
- Intro parlée trop forte (« il crie trop ») : baisser SEULEMENT la voix avec la piste demucs : `mix + (g − 1) · voix` (−4,5 dB, rampes 0,1 s). La voix demucs est **décalée** par rapport au MP3 (sous la mer : 1105 échantillons à 48 kHz = 23 ms) : mesurer le décalage par corrélation avant. Vérifier hors zone que les échantillons sont identiques (volumedetect avec -ss trompe).
- Tempo : `librosa.beat.beat_track` → `ls/beats.npy` (sous la mer 152 BPM) pour les plans de fête.

**4.2 Les plans (liste `T`)** — types :
| Code | Plan | Quand |
|---|---|---|
| `titre` | carton titre : fondu 0,5 s + zoom 0,90→1,00 lissé (smoothstep), très lente avancée, puis **fondu enchaîné ≈ 0,3 s** vers Louloup. JAMAIS de rebond (« à-coup bizarre ») | jusqu'à la 1re parole |
| `N:<clip>` / `N:?x` | Louloup chante avec SA VRAIE BOUCHE (clips `5_chante` / `7_parle_ecoute`), clip choisi et calé par `natif2.py` | là où la bouche suit bien la voix (corrélation ≥ 0,6) et sur les mots clés (« Loulou », glouglou, les comptes) |
| `D:<clip>:<début>:<vitesse>` | Louloup **danse** seul (`6_danse_marche`, `4_applaudit_saute`), zoom avant doux 1,00→1,12, pieds toujours visibles | là où la synchro est faible |
| `F:<clip>:<début>:<vitesse>:<amis>` | **fête** (Ivan, 19 déc. : **à chaque passage de musique seule, tous ensemble**, chaque ami avec sa vraie animation `<n>_danse` s'il l'a) : Louloup danse au centre + 4 ou 8 animaux autour (rang du fond plus petit, larges plafonnés), chacun **rebondit sur le temps** et se balance sur 2 temps, lent zoom arrière 1,10→1,00 | « tout le monde… », « avec les poissons… », fin de chanson ; après les couplets 1-4, ces 4 amis ; à la fin, les 8 |
| `A:<perso>` | animal en entrée douce (petit zoom qui se pose), ≥ 1,4 s | au plus 3 dans les 20 premières secondes |
| `C:<perso>` | couplet : animation du personnage incrustée sur le décor flouté, **lente avancée 1,00→1,06** | chaque couplet |
- Cadrages de Louloup : seulement large (1,0) et moyen (1,25), en alternance ; lente avancée +5 % dans chaque plan. **Jamais de gros plan ×1,8** (flou). Clips HD (×4 Real-ESRGAN, `clips_hd/`).
- Rythme : calme (chanson pour enfants) ; une coupe par phrase au plus, pas de montage rapide.
- Effets calés sur la voix : comptes chantés (3-2-1, 5-4-3-2-1) = gros chiffres jaunes (Fredoka 420, contour bleu) qui apparaissent sur chaque mot ; vague de bulles **après** « plongeon ». **Aucun effet ne doit cacher la bouche** pendant un mot clé.

**4.3 La bouche (`outils/lipsync/greffe/natif2.py`)**
- Mesurer la forme de la bouche de chaque image des clips : `forme_bouche.py` (largeur/hauteur de l'intérieur ; petit = rond) → **regarder la planche** et noter les vraies séries rondes yeux ouverts (`ROND_OK` ; sous la mer : `5_chante` 78-87, `7_parle_ecoute` 35-37 et 72-74). C'est propre à chaque tenue.
- Trajet dans le clip par programmation dynamique : toujours vers l'avant, positions entières (JAMAIS de fondu ni d'image fabriquée), vitesse 0,75×-1,5× qui change doucement (±1/8 d'image par image), cible avancée d'1 image.
- **Mots en « ou / o » (`LOULOUP_MOTS_RONDS`, ex. Loulou, plongeon, glouglou) : bouche ronde TENUE pendant tout le mot**, bien visible : dans ces zones seules les images `ROND_OK` sont permises, vitesse jusqu'à 0,375× (seulement là). Un plan qui contient un mot rond prend le clip qui a assez d'images rondes ; deux plans de suite sur le même clip → le 2e en **miroir**. Mot rond très long sans assez d'images (ex. « Glouglou, glouglou ») : série ronde jouée au ralenti en plan moyen, sans les images où il cligne des yeux.
- Clip : `5_chante` par défaut ; `7_parle_ecoute` seulement si la phrase tient dans sa zone bouche (règle d'or de la bouche, 12 déc.).
- Variables : `LOULOUP_WORK`, `LOULOUP_VOCALS`, `LOULOUP_MOTS_RONDS`, `LOULOUP_NATIF_OUT`. Le script affiche la corrélation par plan et « rond tenu (n, n) » pour chaque mot rond : tout plan < 0,5 → le passer en `D:` ou `F:`.

**4.4 Contrôles avant rendu complet**
- Images clés (titre, chaque type de plan) + **gros plans de la bouche sur chaque mot rond** (crop autour du nez, 8 images par mot) : rond tout le long, yeux ouverts.
- Après rendu : `python3 outils/montage/qc_saccades.py video.mp4` → tous les pics doivent être des coupes ou des changements de sous-titre.

**4.5 Refusé par Ivan sur la chanson (ne jamais refaire)** : bouche greffée/collée (« horrible » sur tête de 3/4) ; bouches de clips qui bougent au hasard ; gros zooms flous ; trop de coupes / 8 animaux en 20 s ; dauphin « qui ne sert à rien » au début ; vitesse qui saute 0,5×/2× (saccade) ; titre qui rebondit ; bulles qui cachent la bouche.

## 5. Autres vidéos : constantes à adapter
| Script | À changer |
|---|---|
| sous-titres | `lignes.json` = [[début, fin, "ligne exacte des paroles"], …] tiré de `mots_v2.json` + `paroles.txt` (fin = min(fin, début suivant − 0,02)), puis `python sous_titres.py lignes.json chanson.ass "<Titre>" <CUT0>`. « Louloup » avec p à l'écran. Retirer les mots que Suno n'a pas chantés. |
| Chanson + quiz (J4) | **référence sous la mer** : `chanson_j3.py` (images de la Chanson seule réutilisées jusqu'à la phrase du quiz, puis plans `N:`/`F:` + `natif_j3.py`), `quiz_j3.py` (écrans des Shorts en 16:9, Louloup en miroir en bas à gauche, compte 7 s, +4 dB sur le quiz), fondu 1 s + sous-titres par ffmpeg (`xfade`, `ass`). À changer : `QZ`, `INTRO`, `OUTRO`, `SONG_END`, `BED`, les plans de la phrase du quiz. |
| Jeu « Qui se cache ? » (J6) | **référence sous la mer** : `jeu_j5.py` (rond de lumière + ombre + 3 choix + compte 5 s, fin avec les 8). Reprend `OMBRES` des Shorts ; changer `INTRO`, `OUTRO`. Son : `audio_mix.mix` puis loudnorm -16. |
| `render_shorts_mer.py` (Shorts) | `QUIZ`, `QUIZ_HOOK`, `QUIZ_FIN`, `OMBRES`, `OMB_HOOK`, `OMB_FIN` (voir § Shorts). |
| `audio_mix.py` | `LOULOUP_BED=<début>,<fin>` = 15 s de l'instrumental final (musique de fond, ≈ 0,22). |
| `miniatures.py` | titres, personnages des cartes, couleurs (2 Shorts du même jour = couleurs différentes, poses de Louloup toutes différentes). |
Avant de rendre une vidéo entière, rends **6 images clés** et regarde-les.

## 6. Rendu (24 i/s, libx264 crf 19 veryfast)
- **Mémoire (15 Go partagés)** : un processus de chanson charge 4 clips HD (≈ 3,2 Go) → **au plus 2 rendus en même temps** (4 = processus tués). Rendre en morceaux (`rendre_moitie.py out a b`, en images), puis `ffmpeg -f concat` + audio + `ass=`. Ne jamais mettre `| head` derrière une commande qui doit écrire un fichier (elle est coupée avant).
- Chanson seule : morceaux 0-1468 / 1468-fin, concat + `audio_chanson_v5.wav` + `ass=chanson.ass`.
- Chanson + quiz : `chanson_j3.py chanson.mp4` (crf 16) ; `quiz_j3.py video quizA.mp4 0 <milieu>` et `… quizB.mp4 <milieu>` en parallèle ; `quiz_j3.py audio j3.wav` ; concat des 2 moitiés puis `ffmpeg -i chanson.mp4 -i quiz.mp4 -i j3.wav -filter_complex "[0:v]settb=1/24,fps=24[a];[1:v]settb=1/24,fps=24[b];[a][b]xfade=transition=fade:duration=1:offset=<SONG_END>[x];[x]ass=quiz_j3.ass[v]"` (≈ 2 min).
- Jeu : `jeu_j5.py audio`, 2 moitiés `jeu_j5.py video`, concat + son avec `loudnorm=I=-16`.
- Shorts : un par un (`render_shorts_mer.py quiz|ombres k`, `apercu` en 3e argument pour les images clés).
- Durées de référence : chanson 2 min 02 (sous la mer), quiz ≈ 4 min 35, jeu ≈ 2 min 12, Shorts 36-42 s.

## 7. Ensuite
Skill `miniatures-textes`, puis `controle-qualite`, puis `livraison`. Note dans `STATUT.md` chaque vidéo terminée (si la session s'arrête, la suivante reprend là).

## Bruitages (depuis le 3 déc.)
- Vrais cris et bruits : `outils/sons/bibliotheque/<thème>/<nom>.mp3` (83 extraits de 4 s, liste dans `INDEX.md`). Tout autre son : `outils/sons/catalogue_bigsoundbank.json` (3 504 sons) puis `python outils/sons/chercher_son.py prendre <n°> <nom>` et `extrait.py`. Sons rares (baleine, dauphin, lion…) : Wikimedia Commons (`chercher_son.py commons <mots>`, vérifier la licence) ou ElevenLabs « Effets sonores » par Ivan.
- Ne jamais faire dire un cri par la voix off : la voix pose la question, le vrai bruitage répond. L'agent n'entend pas : faire écouter un essai à Ivan pour tout nouveau son important.

## Shorts (validés par Ivan le 4 déc. sur sous la mer : « parfait, nickel »)
- Script de référence : `comptines/sous-la-mer/montage/render_shorts_mer.py` (copier, changer QUIZ / OMBRES / accroches / fin pour le thème). Variables : `LOULOUP_CLIPS_HD` (Louloup net, clips ×4 ramenés à 1280×736), `LOULOUP_BED=<début>,<fin>`. Personnages détourés par chroma dans `$LOULOUP_WORK/cut/` (planche à regarder).
- **Un Short se suffit à lui-même : la réponse doit se VOIR à l'écran.** Question à se poser : « un enfant qui n'a jamais vu la chanson peut-il répondre ? ».
  - Couleur = le personnage en grand au milieu + 3 ronds de couleur (la bonne = sa vraie couleur) ;
  - Combien = les personnages au milieu + chiffres 1/2/3 avec points ; quand la voix compte « un, deux, trois », un numéro jaune apparaît sur chaque personnage (temps des mots dans le 7e champ) ;
  - « Où est… ? » / « Qui fait… ? » = 3 personnages (icône haut-parleur pour « Qui fait ») ;
  - Jamais 2 personnages qui se ressemblent dans les mêmes choix (baleine + dauphin, deux poissons gris…) : regarder la planche des choix.
  - Refusé : 3 fois le même personnage en 3 couleurs, ou 1/2/3 personnages sans rien à compter au milieu.
- Pas de lien avec la vidéo longue : pas de « tu as bien chanté », pas de « dernière question », pas de « la semaine prochaine ».
- Accroche ≤ 5 s : quiz « C'est l'heure du quiz ! Ouvre grand tes yeux ! » ; ombres « C'est l'heure du jeu Qui se cache ! Regarde bien l'ombre » (couper « Coucou les amis » et « et devine qui c'est »). Le texte de l'accroche ne répète pas le titre. Fin « À très bientôt ! » + Louloup applaudit.
- Ombres : ombre dans le rond de lumière + 3 choix ; révélation en couleur + nom.
- Louloup : image Kling entière la plus proche, jamais de fondu entre 2 images. Compte à rebours 5 s, tic + ding. Son normalisé −16 LUFS.
- Nom des fichiers : voir l'ordre de publication dans la skill `miniatures-textes` (Ivan, 12 déc.).
