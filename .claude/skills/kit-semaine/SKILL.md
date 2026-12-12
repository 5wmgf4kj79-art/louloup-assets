---
name: kit-semaine
description: Le lundi, préparer le kit de la prochaine comptine Louloup pour Ivan (paroles + style Suno, textes des images sur fond vert, texte de la voix off ElevenLabs, liste de ses tâches et des fichiers à déposer).
---

# Kit de la semaine (lundi)

But : Ivan reçoit tout ce qu'il doit coller dans Suno, son outil d'images et ElevenLabs, et la liste exacte des fichiers à déposer avant samedi.

## 1. Choisir le thème
- Prends le prochain thème de `THEMES.md` (celui annoncé à la fin de la voix off précédente : « La semaine prochaine, on … avec Loulou ! »). Garde toujours 2 thèmes d'avance dans `THEMES.md` ; ajoute-en si besoin (idées : sous la mer, banquise, pompier, chevalier, dinosaures, couleurs, famille…).
- Crée `comptines/<theme>/` avec `depot/` vide (fichier `.gitkeep`) et `kit.md`.

## 2. Paroles (inspiration : `comptines/sous-la-mer/paroles.txt`, à ne pas copier)
Structure ~2 min 20, en français simple pour 2-6 ans :
- `[Intro]` 2 lignes de Loulou qui lancent l'aventure, **sans « 3, 2, 1 »** (règle d'Ivan du 12 déc.) ni « Allô, allô ».
- `[Chorus]` 4 lignes sur Loulou (« Vole, vole avec Loulou, … »).
- `[Verse 1]` à `[Verse 4]` : **8 personnages, 2 par couplet**. Chaque personnage = 2 lignes : *adjectif + action* puis *un détail amusant ou étonnant sur lui, qui colle au thème + fin de rime*. **Jamais de cri d'animal ni d'onomatopée** (règle d'Ivan du 12 déc. : chantés par une voix humaine, c'est très mal fait). Structure : « <Personnage> est <adjectif>, il <action>, / <un détail amusant sur lui, qui rime> ! »
- `[Chorus]` entre les couplets 2 et 3.
- `[Bridge]` « Tout le monde compte : 5, 4, 3, 2, 1 ! / Tout le monde [action] … / Et maintenant… on chante ! »
- `[Final Chorus]` 2 lignes du refrain + « Maintenant, petit malin, / Réponds aux questions de Loulou, à la fin ! »
- Terminer par `[Instrumental outro]` (≈15 s sans voix = musique de fond du quiz).
- Écrire **Loulou** (sans p). Vérifier que chaque personnage a bien adjectif, action et détail (le quiz en dépend).
- **Créativité (consignes d'Ivan, 6 et 12 déc.)** : jamais de description des vêtements ni des couleurs. Des paroles imaginatives qui collent au thème de la semaine. **Règles génériques pour tous les thèmes** : pas forcément de la magie, seulement si le thème s'y prête. Le refrain doit faire rêver, pas décrire Louloup. Relire et retravailler les paroles des kits faits d'avance avant de les donner à Ivan (règles du 12 déc. comprises : pas de « 3, 2, 1 » au début, pas de cris).
- Style Suno : vérifier qu'il ne ressemble pas à celui de la semaine d'avant (ex. super-héros = synthwave → Noël = electro swing, pas electro-pop).
- ⚠️ Cris des personnages : la conversation du 2-5 déc. les utilisait (quiz « Qui fait… ? », ombres) ; règle du 12 déc. : plus de cris. **À confirmer avec Ivan.**

## 3. Style Suno
Une ligne, < 200 caractères, avec : **genre musical moderne et différent chaque semaine** (électro, pop-rock 2000, disco-funk, house, hip-hop orchestral…), jamais de style « comptine » (pas de « children's song », ukulélé, glockenspiel), + « catchy chorus, French lyrics, instrumental outro ». Voix : **toujours rappeler à Ivan de choisir la persona Suno « Voix de Louloup »** (en tête de la section Suno du kit ET dans la liste des tâches), sinon la voix change et il perd des crédits. Titre : « <Thème> avec Louloup ».

## 4. Textes pour les images (outil d'Ivan, avec l'image de référence de Louloup)
- **Louloup de la semaine** : même loup (référence), tenue du thème, pose neutre debout de face, bras le long du corps, vu en entier, **fond vert uni (#00FF00)**, sans ombre, sans texte, 16:9.
- **Personnages** : chaque texte commence par « Use the attached image (Louloup en tenue sur fond vert) ONLY as a style reference… Do NOT draw the wolf. » (Ivan joint Louloup en tenue).
- **3 décors** (Ivan peut n'en faire qu'un) : `decor_chanson.png`, `decor_quiz.png`, `decor_ombres.png` : paysage du thème, sans personnage, sans texte, 16:9, couleurs douces. Variantes : quiz = coin calme avec de la place pour les cartes ; ombres = ambiance plus sombre/mystérieuse.
- **8 personnages** (un texte chacun) : personnage mignon du thème avec visage souriant, style illustration enfants, contours propres, couleurs unies, vu en entier, **fond vert uni (#00FF00)** — **fond magenta (#FF00FF) si le personnage est vert** —, sans ombre, sans sol, sans texte, 16:9.
- Style commun à rappeler dans chaque texte : « Illustration sobre pour enfants, contours propres, couleurs douces et unies, pas de reflets brillants, pas d'effets, pas de texte. »

## 5. Texte de la voix off (ElevenLabs, voix « Nolan », Eleven v4, stabilité ~40 %)
UN seul texte (une seule génération par semaine), modèle : `comptines/espace/reference/voix_off.txt`. Balises d'émotion déjà incluses ([excited], [curious], [happy]…). Une phrase par ligne, avec une courte pause entre chaque.
> ⚠️ **Format du quiz à confirmer avec Ivan avant de générer la voix off** : règle du 2-4 déc. (réponses en 3 images, jamais de mot à lire, « Ouvre grand tes yeux ») contre règles du 6-12 déc. (2 choix, mots, « plus de cris »). Voir `STATUT.md`, questions.
1. Quiz : « Coucou les amis ! C'est moi Loulou ! / Tu as bien chanté avec moi <thème> ? / Alors maintenant, c'est l'heure du quiz ! / Ouvre grand tes oreilles ! »
2. 8 questions qui alternent **adjectif / action / détail de la 2e ligne** (« Comment est … ? », « Que fait … ? », « Qui … ? »), chacune suivie de sa réponse + un encouragement (« Bravo ! », « Super ! », « Bien joué ! »). Jamais de cri d'animal. La 8e commence par « Et la dernière question, … ».
3. Fin du quiz : « Bravo ! Tu as répondu à toutes les questions ! / La semaine prochaine, on <thème suivant> avec Loulou ! / À très bientôt ! »
4. Jeu des ombres : « Coucou les amis ! / C'est l'heure du jeu Qui se cache ? / Regarde bien l'ombre et devine qui c'est. » puis pour chaque personnage (dans l'ordre de ton choix, varié) : une question courte (« Qui se cache derrière cette ombre ? », « Et celle-ci, qui est-ce ? ») puis « C'est <personnage> ! » + une petite phrase joyeuse sur lui (jamais de cri).
   - Variante du 2-4 déc. (à confirmer) :
     1. Quiz : « Coucou les amis ! C'est moi Loulou ! / Tu as bien chanté avec moi <thème> ? / C'est l'heure du quiz ! / Ouvre grand tes yeux ! » (les Shorts ne gardent que « C'est l'heure du quiz ! Ouvre grand tes yeux ! »).
     2. 8 questions **pour un enfant de 2-4 ans qui ne sait pas lire** : chaque réponse se voit sur l'écran parmi **3 images** (jamais de mot à lire, jamais d'adjectif abstrait comme « Comment est… ? rapide/endormi »). Types à alterner : « De quelle couleur est … ? » (3 pastilles de couleur), « Qui fait « … » ? » (3 personnages), « Où est … ? » (3 personnages), « Combien de … ? » (1, 2 ou 3, la réponse compte à voix haute « Un, deux, trois ! »). Réponse courte + encouragement. Pas de « première/dernière question » : chaque question doit pouvoir vivre seule dans un Short.
     3. Fin du quiz : « Bravo ! Tu es un champion ! / La semaine prochaine, on <thème suivant> avec Loulou ! / À très bientôt ! » (les Shorts ne gardent que « À très bientôt ! »).
     4. Jeu des ombres : « Coucou les amis ! / C'est l'heure du jeu Qui se cache ? / Regarde bien l'ombre et devine qui c'est. » puis pour chaque personnage (dans l'ordre de ton choix, varié) : une question courte (« Qui se cache derrière cette ombre ? », « Et celle-ci, qui est-ce ? ») puis « C'est <personnage> ! <cri> ! ».
5. Fin du jeu : « Bravo ! Tu as trouvé tout le monde ! / Tu es un vrai champion <thème> ! / À très bientôt avec Loulou ! »
Écrire **Loulou** sans p.
**Pour que les Shorts se montent tout seuls** (validé le 4 déc.) :
- accroches en phrases courtes et séparées : « C'est l'heure du quiz ! » / « Ouvre grand tes yeux ! » et « C'est l'heure du jeu Qui se cache ? » / « Regarde bien l'ombre » (≤ 5 s à elles deux) ;
- « Combien ? » : le compte « Un, deux, trois ! » dans une phrase à part (les numéros apparaissent sur ces mots) ;
- « De quelle couleur ? » : seulement pour un personnage d'UNE couleur nette ; la bonne couleur (hex dans `theme.json`) = sa vraie couleur sur l'image d'Ivan, les 2 autres bien différentes ;
- jamais une question qui renvoie à la chanson (« que fait la pieuvre dans la chanson ? ») : elle doit se comprendre seule en regardant l'écran.
- Dans la chanson (Suno), mettre des mots en « ou / o » faciles à montrer (Loulou, glouglou…) et des passages « tout le monde danse » : au montage, Louloup y fait la fête avec les animaux.
Note dans `kit.md` la liste des 8 questions avec les 2 choix et la bonne réponse (servira au montage).

## 6. Liste des tâches d'Ivan (à mettre en tête du kit)
1. Suno : coller les paroles, le style, le titre ; choisir la meilleure version ; télécharger le MP3.
2. Images : générer Louloup, le(s) décor(s), les 8 personnages (un par un, avec les textes).
3. ElevenLabs : coller le texte de la voix off, générer UNE fois, télécharger le MP3.
4. Déposer sur GitHub, dans `comptines/<theme>/depot/` (navigateur web, bouton « Add file » → « Upload files ») :
   - `chanson.mp3`, `voix_off.mp3`
   - `louloup.png` (fond vert)
   - `decor_chanson.png` (+ `decor_quiz.png` et `decor_ombres.png` s'il les fait)
   - `1_<nom>.png` … `8_<nom>.png` dans l'ordre de la chanson (fond vert)
   Lien direct : `https://github.com/5wmgf4kj79-art/louloup-assets/upload/main/comptines/<theme>/depot`
5. Dès que Louloup + les 8 personnages sont déposés, l'agent lance Kaggle tout seul. Tout doit être déposé **avant samedi 13 h**.

## 7. Écrire aussi
- `comptines/<theme>/theme.json` (modèle complet : `comptines/sous-la-mer/theme.json`) : theme, titre, dossier_pc, personnages (noms de fichiers sans extension), suivant, `tenue_en` (tenue de Louloup en anglais, avec « black glasses »), `actions` (une phrase anglaise par personnage = sa 1re ligne, sans parler du fond), **`extras` = la 2e action de chaque personnage** (règle d'Ivan : 2 actions par personnage, moins répétitif) : `"<n>_<nom>_b": ["<n>_<nom>", "<action 2 = le détail de sa 2e ligne>. Then it comes back to the exact same pose as the first frame."]` (modèle : `comptines/super-heros/theme.json`), `quiz` (8 × [question, [2 choix], 'mot'|'img', personnage au centre, index bonne réponse]), `ombres_ordre`.
  - Variante du 2-4 déc. (quiz en 3 images, à confirmer) : `comptines/<theme>/theme.json` (modèle complet : `comptines/sous-la-mer/theme.json`) : theme, titre, dossier_pc, personnages (noms de fichiers sans extension), suivant, `tenue_en` (tenue de Louloup en anglais, avec « black glasses »), `actions` (une phrase anglaise par personnage, sans parler du fond), `quiz` (8 × [question, [3 choix : couleurs hex | personnages | nombres], 'couleur'|'img'|'combien', personnage montré, index bonne réponse] — modèle : `comptines/noel/theme.json`), `ombres_ordre`.
- `comptines/<theme>/paroles.txt` (paroles exactes, servira aux sous-titres).
- Mettre à jour `STATUT.md` (thème de la semaine, kit envoyé, fichiers attendus).

## 8. Envoyer
Commit + push. Notification à Ivan : « Le kit <thème> est prêt » + lien vers `comptines/<theme>/kit.md` sur GitHub. Le kit lui-même doit avoir chaque texte à coller dans son propre bloc de code, avec au-dessus le nom du champ où le coller.
