# Leçons apprises (mémoire de l'agent)

Tout ce qu'Ivan a validé ou refusé depuis « À la ferme », « Dans la jungle » et « Dans l'espace » (répétition générale du 29 nov. au 1er déc. 2026). **Ces règles priment sur tes idées.** Ajoute les nouvelles en bas (Journal) et remonte les règles durables dans la bonne section.

## Ce qu'Ivan aime / déteste (général)
- Il veut un travail soigné : « ne bâcle pas ». Vérifie toi-même avant d'envoyer.
- Mouvements de Louloup **fluides**. Il déteste : les allers-retours (« robotique »), les saccades, les images figées, la synchro syllabe par syllabe, les coupes trop nombreuses, les coupes visibles sur Louloup.
- Il aime : les changements de plan (large / moyen / gros plan) utilisés avec mesure, les zooms lents, les animations douces, le style coloré et lisible pour les petits.
- Maquette avant tout nouvel écran.
- **S'inspirer, ne pas copier** (12 déc.) : les versions finales validées (espace, Sous la mer, super-héros v6) servent d'inspiration. Chaque chanson est différente : le montage suit la nouvelle chanson. Ne pas ajouter pour autant d'effets nouveaux qu'Ivan n'a pas demandés (ex. retouche des clignements).

## Suno
- **Paroles : de l'imagination qui colle au thème de la semaine, jamais de description des vêtements/couleurs** (refusé le 6 déc.). Chaque personnage = 2 lignes : adjectif + action, puis un détail amusant ou étonnant sur lui, qui colle au thème. **Règles génériques, valables pour tous les thèmes** (Ivan, 12 déc.) : pas forcément de la magie, seulement si le thème s'y prête.
- **Plus de cris d'animaux ni d'onomatopées dans les paroles** (règle d'Ivan du 12 déc.) : chantés par une voix humaine, c'est « très mal fait ». Trouver d'autres paroles (le détail amusant de la 2e ligne). Pareil dans la voix off du quiz et du jeu.
- **Jamais de « 3, 2, 1 » pour commencer une chanson** (règle d'Ivan du 12 déc., « c'est nul ») : l'intro démarre autrement.
- **Style musical moderne, jamais « comptine »** : on modernise (espace = électro). Un genre actuel différent chaque semaine (pop-rock 2000, électro-pop, disco-funk, house…). Ne pas écrire « children's song », ukulélé, glockenspiel.
- **Super-héros (9 déc.) : musique « horrible » et paroles « très mauvaises »** (style « 80s synthwave superhero anthem », paroles qui listent les costumes, les lettres et des onomatopées « zoum zoum zoum / boing boing boing », intro parlée « Allô, allô… 3, 2, 1 »). **Plus jamais ce genre de paroles ni ce style.** S'inspirer de Sous la mer (validée), sans la copier.
- **Toujours la persona Suno « Voix de Louloup »** (la voix des premières comptines). Le kit doit le rappeler en gros avant de générer, sinon la voix change et Ivan gaspille ses crédits.

## Les images d'Ivan
- **Personnages / animaux générés sur fond vert uni** (fond magenta si le personnage est vert). Le décor est une image séparée sans personnage. Sinon le détourage est sale (morceaux de sol, petites planètes, contours en escalier).
- Louloup de la semaine : sur fond vert, pose neutre (sert à l'habillage Kaggle).
- Décors (1er déc.) : jusqu'à 3 décors (chanson, quiz, ombres). S'il n'en envoie qu'un, l'utiliser partout. Ivan laisse l'agent faire les adaptations (flou, recadrage).

## Clips de Louloup (habillage Kaggle, 7 clips)
- Clips : `1_attente_coucou`, `2_montre`, `3_reflechit_pouce`, `4_applaudit_saute`, `5_chante`, `6_danse_marche`, `7_parle_ecoute`. 640×368, fond vert, 121 images à 24 i/s.
- Tous commencent ET finissent sur la même pose neutre → enchaîner des clips **entiers** = aucune coupe visible. Utiliser les images 2 à 118 (l'image 0 est plus claire). Fondu de 3 images au raccord.
- **Toujours jouer vers l'avant.** Jamais d'aller-retour, jamais de changement de sens.
- **Vitesse (règle ultime d'Ivan, 12 déc.)** : accélérer ou ralentir un clip est autorisé seulement si c'est bien fait et que ça ne se voit pas (changements progressifs, entre 0,75× et 1,7×). Vérifier sur une planche image par image ; si ça se voit (comme la « synchro horrible » du 9 déc.), revenir à la vitesse normale.
- Bouche qui bouge : `5_chante` images 14→89, sans arrêt. `7_parle_ecoute` images 33→50 et 61→86 (bouche fermée 50→61 et après 86). Les autres clips ont la bouche fermée ou figée.
- **Règle d'or de la bouche** : la bouche bouge pendant toute la voix et seulement quand on l'entend (vérifié sur la voix isolée). Donc `5_chante` par défaut pour chanter et parler ; `7_parle_ecoute` seulement si la phrase tient dans 33→50 (≈ 0,7 s) ou si une pause de la voix tombe pendant sa fermeture 50→61.
- Rendre en **24 i/s** (en 30 i/s, images doublées = saccades).
- Détourage vert : `key=(g>150)&(g>r+60)&(g>b+60)`, + suppression du débordement vert. Code dans `outils/montage/quiz_gfx.py`.
- **Ne jamais retoucher les clignements des yeux de Louloup** : la correction du 9 déc. (yeux d'une image voisine) a été jugée « ultra bizarre ». Garder ses 7 clips tels quels.
- **Synchro labiale** : clip à vitesse normale (24 i/s), images entières, par défaut. Vitesse variable seulement selon la règle ultime ci-dessus (la vitesse auto + fondu du 9 déc. se voyait = « synchro horrible »).
- **Passages parlés (intro)** : `7_parle_ecoute` ferme la bouche 2 fois au milieu (images 50→61 et après 86) → synchro « catastrophique » sur une phrase continue. Pour une phrase parlée continue : `5_chante` (bouche qui bouge sans arrêt 14→89), calé sur la **voix isolée** (demucs `--two-stems=vocals`) : bouche ouverte = voix présente, bouche fermée quand la voix s'arrête (jamais Louloup qui danse bouche fermée pendant qu'il parle).
- Gros plans : liseré vert visible → alpha érodé de 2 px + suppression du vert sur le bord (sans toucher au jaune).
- Personnage qui sort par le haut de son clip (saut, envol) : caler le haut du clip sur le haut de l'écran (sinon la tête disparaît au milieu du décor, « très bizarre »). Fait dans `chars.py` (super-héros).
- **Louloup avec une lettre sur la tenue (« LL ») : jamais en miroir** (quiz, jeu, miniatures), sinon la lettre se lit à l'envers. `quiz_gfx.lou_rgba(..., mirror=False)` ; pendant le compte à rebours du quiz, `1_attente_coucou` au lieu de `2_montre` (non miroir, il montrerait le bord de l'écran).
- Ne pas animer Louloup avec Wan 2.2 I2V (clé `extras`) : yeux et lunettes abîmés, refusé le 9 déc. Seulement ses 7 clips Wan Animate.

## Chanson seule (validée en V5)
- Carton titre (décor flou + titre jaune qui rebondit) jusqu'à la 1re parole.
- Louloup sur le décor (échelle 0,82 du cadre 640×368 → 1574×905, centré, remonté de 130 px).
- Une coupe à chaque phrase chantée, chaque plan démarre bouche qui bouge : `5_chante` (départ image 14) ; `7_parle_ecoute` (départ 33) seulement selon la règle d'or de la bouche.
- **Toute la chanson calée sur la voix isolée** (règle d'Ivan du 12 déc.) : `demucs --two-stems=vocals` sur chanson.mp3, puis repérer quand la voix est présente. Quand Louloup est à l'écran : dès que la voix démarre, il a déjà la bouche qui bouge et regarde la caméra (jamais bouche fermée pendant qu'il chante) ; quand la voix s'arrête (musique seule), bouche fermée, il danse ou se balance. Vérifier sur la voix isolée que la bouche bouge pendant toute la phrase (règle d'or de la bouche). Contrôle qualité : % d'images où bouche qui bouge = voix présente.
- **Changement de plan à chaque coupe** : large (1,0), moyen (×1,3 centré sur le corps), gros plan (×1,8 sur la tête, rare : ~3 fois). Jamais 2 fois le même cadrage de suite. Zoom lent +5 % pendant chaque plan.
- Couplets : chaque personnage incrusté sur le décor de la chanson (fond vert, `chars.py`, depuis Sous la mer). Pont : alternance rapide.
- **2 actions par personnage** (règle d'Ivan, 9 et 12 déc.) : moins répétitif. Action 1 = sa 1re ligne, action 2 = le détail de sa 2e ligne. Enchaînées sans coupure (même image au début et à la fin), même cadrage. Prévoir dès le kit (`extras` de theme.json).
- La phrase qui annonce le quiz est retirée : fondu 0,25 s vers la fin instrumentale, défilé des 8 personnages (1,2 s chacun), Louloup applaudit + titre.
- Paroles : sous-titres ASS brûlés, Fredoka 78, blanc, contour #1B3A6B 7 px, en bas. Petit titre jaune #FFD23F en haut à droite.
- Script : `outils/montage/render_chanson.py`.

## Chanson + quiz (validée en V2)
- La chanson (avec la phrase du quiz), fondu 1 s vers le quiz. Louloup ne parle qu'après.
- Écran : décor flouté et assombri, question jaune en haut, Louloup **en miroir** en bas à gauche (tourné vers les réponses), cartes images ou cartes mots blanches, rond blanc du compte à rebours (chiffre rouge). Réponse : bonne en vert avec coche, mauvaise assombrie.
- 8 questions qui alternent adjectif / action / détail de la 2e ligne (plus de cri depuis le 12 déc.) ; 2 choix ; la bonne réponse change de côté.
- **Synchro labiale par clip** : pour chaque phrase de voix off, la zone où la bouche bouge dure exactement la phrase (vitesse ajustée, sans que ça se voie : règle ultime), la voix démarre pile au début de la zone. Règle d'or de la bouche : si la question ne tient pas dans la zone sans fermeture de `7_parle_ecoute`, prendre `5_chante`. La timeline s'adapte aux clips, pas l'inverse.
- Question = `7_parle_ecoute` (main à l'oreille) → compte à rebours **7 s** (tic chaque seconde) : `2_montre` puis `3_reflechit_pouce` 2→70 pour que **le pouce se lève pile au ding** → 70→118 → réponse avec `5_chante`.
- Fin : « Bravo… » + annonce du thème suivant (chante + parle), puis `4_applaudit_saute` + « Bravo ! À bientôt ! ».
- Musique de fond : fin instrumentale de la chanson en boucle à 0,22.
- Scripts : `render_quiz.py` (moteur) + `render_quiz2.py` (plan de Louloup) + `plan_lou.py`.

## Jeu « Qui se cache ? » (validé)
- Rond de lumière au centre-droite, ombre bleu nuit (#1B2450) du personnage qui bouge un peu, compte à rebours **5 s**, ding, l'ombre se colore avec un petit rebond + nom en jaune. Fin : les 8 personnages qui flottent + « Bravo ! À bientôt ! ». Louloup = même méthode que le quiz.
- Script : `render_ombres.py`.

## Shorts (validés)
- 1080×1920, ~36-41 s, 2 questions (ou 2 ombres) chacun, compte à rebours 5 s, Louloup face caméra en bas (pas de miroir).
- Quiz : « Le quiz de Louloup » en haut ; accroche « C'est l'heure du quiz ! Ouvre grand tes oreilles ! » (couper « Alors maintenant ») ; questions sans numéro (couper « Et la dernière question ») ; fin « À très bientôt ! » + applaudit.
- Ombres : « Qui se cache ? » + rond de lumière ; accroche du jeu ; fin « À très bientôt avec Loulou ! ».
- Scripts : `render_shorts.py`, `render_shorts_ombres.py`.

## Miniatures (validées)
- Longues 1280×720 : fond en rayons, Louloup détouré avec contour blanc, personnages ou cartes, gros titre jaune contour bleu.
- Shorts 1080×1920 : **les 2 Shorts d'un même jour ont des couleurs différentes**, **chaque miniature a une pose de Louloup différente**.
- Script : `miniatures.py`.

## Ordre de publication (fixe, toutes les semaines)
J1 Chanson seule · J2 Short quiz 1 + Short ombres 1 · J3 Chanson + quiz · J4 Shorts 2 · J5 Jeu « Qui se cache ? » · J6 Shorts 3 · J7 Shorts 4. Les comptines démarrent le jeudi (espace : 3 → 9 déc.).
Fichiers livrés nommés avec leur jour : `J1_Chanson_seule.mp4`, `J2_Short_quiz_1.mp4`, `J2_Short_ombres_1.mp4`… et miniatures `J1_Chanson_seule.jpg`, etc.

## Textes YouTube
- Un seul fichier `TEXTES_YOUTUBE.md`, dans l'ordre J1 → J7. Pour chaque vidéo : nom du fichier, puis **Titre** (une ligne) et **Description**, chacun dans son propre bloc de code séparé (Ivan copie d'un double/triple clic). Pas d'explication collée au texte.
- Titre avec émoji. Description chaleureuse pour les parents (ce que l'enfant apprend, les personnages), jamais d'appel à commenter, chapitres pour les vidéos longues à questions, `#Shorts` pour les Shorts. Vidéos « conçues pour les enfants ».

## Technique (pièges déjà rencontrés)
- Whisper : `faster-whisper` modèle `small`, passer l'audio en tableau numpy float32 16 kHz (le chargement par fichier plante avec PyAV). `word_timestamps=True`.
- Police : `npm pack @fontsource/fredoka`, convertir `fredoka-latin-700-normal.woff2` en TTF avec fontTools (+ `pip install brotli`). Nom interne « Fredoka Light », style Bold. Installer dans `~/.fonts`.
- ffmpeg dans une boucle : toujours `-nostdin`.
- Détourage sur fond chargé : rembg `isnet-anime` (https://huggingface.co/tomjackson2023/rembg/resolve/main/isnet-anime.onnx dans `~/.u2net/`) puis GrabCut initialisé par le masque, puis retirer sol et petits objets. Sur fond vert : chroma simple.
- Rendu : 2 processus en parallèle (2 CPU) en coupant la timeline en deux, puis concat.
- Synchro labiale « vraie » : LatentSync (Kaggle) ne reconnaît pas le visage de Louloup → ne pas réessayer. Kling Lip Sync pas encore testé.
- Kaggle : les lancements en arrière-plan peuvent rester des heures en file d'attente. **Si QUEUED plus de 12 h : relancer la demande** (workflow kaggle-lancer en workflow_dispatch avec run_file) → nouvelle version, partie en RUNNING en 1 min le 8 déc. (après 66 h bloquée). Pas besoin d'Ivan.

## Journal
- 2026-11-29 : Chanson seule V1→V5 (lèvres, allers-retours refusés, coupes + changements de plan validés).
- 2026-11-30 : Quiz V1 refusé (coupes visibles, lèvres décalées) → V2 validée (clips entiers, synchro par clip).
- 2026-12-01 : Jeu « Qui se cache ? » et Shorts validés ; personnages sur fond vert à l'avenir ; ordre de publication et format des textes décidés ; couleurs/poses différentes pour les miniatures des Shorts.
- 2026-12-01 : Ivan peut envoyer une planche de plusieurs choix et dire lequel garder → l'agent recadre le choix (fond vert complété en 16:9) et garde la planche dans `depot/originaux/`.
- 2026-12-01 : Sous la mer, chanson Suno générée avec la mauvaise voix (le kit ne rappelait pas la persona « Voix de Louloup ») → rappel ajouté dans tous les kits.
- 2026-12-01 : style Suno de Sous la mer refusé (« trop enfant, du réchauffé ») → styles modernes différents pour tous les kits (sous la mer = pop-punk rock 2000).
- 2026-12-01 : le fichier .m4a de Suno contient les paroles minutées (piste sous-titres) → extraites dans `paroles_suno.srt`, utile pour le montage.
- 2026-12-01 : Ivan joint l'image de Louloup en tenue (fond vert) quand il génère les personnages → les textes des personnages commencent par « utiliser l'image jointe seulement comme référence de style, ne pas dessiner le loup ».
- 2026-12-01 : le notebook Kaggle clone la branche **main** → les fichiers d'Ivan doivent être sur main (Ivan a autorisé le push sur main). Sous la mer : 12 fichiers reçus dans la conversation, animations lancées le soir même.
- 2026-12-02 : contrôle du soir — animations Sous la mer prêtes et vérifiées. Test robot échoué (Hugging Face 429 car 2 demandes Kaggle lancées en même temps) : espacer les lancements.
- 2026-12-05 : Sous la mer montée et livrée (samedi, session planifiée). 1re semaine fond vert : personnages incrustés sur le décor pendant les couplets (maquette envoyée à Ivan, en attente de son avis), cartes du quiz = personnage détouré sur le décor. Détourage chroma doux : enlever aussi le vert très sombre des recoins (entre les pattes du crabe) et ne pas boucher les « trous » (ce sont du fond).
- 2026-12-05 : chanson Suno à 150 bpm avec 40 s d'instrumental final → phrase du quiz coupée sur 4 mesures exactes (102,15 → 108,55), fin = défilé + applaudit + fondu (Chanson seule 1:58). Bon réflexe : vérifier la coupe en retranscrivant la fin de la vidéo.
- 2026-12-05 : phrases de voix off de plus de 3,2 s → clip `5_chante` (la zone bouche de `7_parle_ecoute` est trop courte, même à 0,75×). Cartes mots longues (« elle marche de côté ») sur 2 lignes ; questions des Shorts coupées en 2 lignes équilibrées, jamais « ? » seul.
- 2026-12-05 : création de release refusée dans les sessions planifiées (403) → vidéos poussées dans le dossier `louloup-videos/sous-la-mer/`. Fichiers d'Ivan du dossier `depot/` gardés (pas de suppression).

- 2026-12-05 : Ivan ajoute « super-héros » (semaine de la sortie d'Avengers) à la place de Noël, Noël et la suite décalés d'une semaine. Il a refusé les « objets du quotidien super-héros » (super-chaussette…) ; il a choisi des super-animaux : guépard, lion, éléphant, aigle, kangourou, chat, chien, souris. Proposer 2 options quand il refuse une idée. Jamais de marque (Avengers, Marvel) dans les vidéos ni les textes.
- 2026-12-05 : annonce « la semaine prochaine, Noël » dans le quiz Sous la mer devenue fausse → Ivan : « pas grave », on laisse. Un petit décalage d'annonce ne justifie pas de refaire une vidéo.
- 2026-12-05 : Louloup super-héros = armure rouge et or avec un double « LL » doré sur la poitrine (choix d'Ivan). Rester original : pas de rond lumineux sur la poitrine, pas de casque à visière.
- 2026-12-06 : costumes des super-animaux choisis par Ivan (guépard argent G, lion tout doré, éléphant rouge E, aigle blanc et or A, kangourou bleu K + gants de boxe, chat jaune C, chien bleu et rouge cape C, souris noire masque noir). Écusson rond (pas de losange) pour le chien, pas de chauve-souris pour la souris : rester original.
- 2026-12-06 : la demande Kaggle super-héros est partie 2 fois (push sur la branche de session ET sur main) → workflow kaggle-lancer limité à main. Pousser les runs/*.json sur main.
- 2026-12-06 : décor super-héros = ville de nuit style dessin animé peint des années 90 (gratte-ciel art déco, ciel bleu nuit étoilé) d'après une image de référence d'Ivan.
- 2026-12-06 : maquette des décors super-héros (ville de nuit) validée par Ivan (A).
- 2026-12-06 : Ivan veut que la chanson et la voix off parlent des costumes des personnages (couleur, lettre, cape, masque) → paroles et voix off super-héros réécrites. À faire dès le kit quand les personnages ont un look marqué. **ANNULÉ le même jour** (voir plus bas).
- 2026-12-06 : voix off : « Alors maintenant… » et « Et la dernière question ! » sur des lignes séparées → coupe propre pour les Shorts (à faire dans tous les kits).
- 2026-12-06 : Noël devient « Le Noël magique de Louloup » (Noël + magie, semaine du nouveau Harry Potter, rien de la marque). Personnages choisis par Ivan : bonhomme de neige, sapin, hibou, balai magique, chaudron, livre magique, cadeau, baguette. Louloup en sorcier de Noël. Ivan aime surfer sur les grosses sorties ciné/séries : le proposer quand une sortie tombe sur une semaine.
- 2026-12-06 : Ivan : « arrête de décrire les vêtements dans les paroles, c'est mauvais. De la magie, de l'imagination. » → paroles = ce que fait le personnage, avec une chute rigolote ou magique (le cadeau cache un petit dragon, la baguette change la neige en caramel). Jamais de couleurs ni de vêtements dans les paroles ni dans la voix off.
- 2026-12-06 : consigne durable d'Ivan : créativité dans les chansons (paroles imaginatives, styles variés). Noël magique = electro swing (super-héros était en synthwave).
- 8 déc. 2026 : Ivan ne veut plus de rappel tous les soirs. Notification seulement 1 fois par problème (demande Kaggle bloquée plus de 12 h, ou vrai problème nouveau), jamais répétée. Le blocage Kaggle super-héros est géré par sa session Claude Code.
- 2026-12-08 : super-héros bloqué 66 h en QUEUED sur Kaggle (sans doute à cause du double envoi du 6 déc.) → relancé par workflow_dispatch, RUNNING tout de suite.
- 2026-12-08 : bug robot : un commit de fusion faisait relire runs/fini/… (KeyError 'notebook') → kaggle-lancer ne prend plus que les nouveaux fichiers runs/<nom>.json ajoutés depuis le push précédent.
- 2026-12-09 : Kaggle : pour un personnage masqué, préciser « its big eyes stay wide open » dans l'action (sinon il ferme les yeux longtemps) ; pour une lettre sur la poitrine, garder les bras le long du corps (sinon la lettre se déforme). Retouche de 2 personnages = ~1 h avec SEULEMENT + FAIRE_LOULOUP false.
- 2026-12-09 : Ivan demande de monter la Chanson seule en avance (mardi) pour pouvoir corriger avant samedi. Montée avec les réglages validés + vitesse auto pour la bouche, danse sans aller-retour.
- 2026-12-09 : Chanson seule super-héros : « très bien ». Mais boucles de 5 s des animaux trop répétitives → **2 actions par animal** (la 2e illustre la 2e ligne du couplet / le cri), enchaînées sans coupure (même image au début et à la fin). Intro de la chanson (paroles parlées, synchro labiale fausse) : utiliser de **nouvelles animations de Louloup** (s'envole et revient, danse, pose de héros) faites comme les personnages (Wan 2.2 I2V, clé `extras` de theme.json : nom -> [image du dépôt, action]).
- 2026-12-09 : Chanson seule v2 : intro (paroles parlées) = louloup_heros → louloup_danse → louloup_envol (décolle sur « on s'envole », plan large) ; instrumentaux = danse / héros ; couplets = boucles entières action 1 / action 2 en alternance (même cadrage pour les deux, sans saut de taille) ; pont = action 2 ; défilé final = action 1.
- 2026-12-09 : **refusé** : Chanson seule v2 avec les animations Wan 2.2 de Louloup (envol, danse, pose de héros) : « horrible », yeux bizarres (Wan 2.2 I2V abîme les yeux et les lunettes de Louloup). **Ne plus animer Louloup avec Wan 2.2 I2V** ; garder ses 7 clips Wan Animate. Modèle validé = Sous la mer : mélange Louloup chante / parle / danse + plans courts des amis qui bougent.
- 2026-12-09 : **refusé** : retouche des clignements de Louloup (« ultra bizarre, tu ajoutes des nouveautés que je n'ai pas demandées »). Règle : faire comme Sous la mer, ne rien inventer, ne changer que ce qu'Ivan demande.
- 2026-12-09 : Chanson seule v4 : liseré vert sur les gros plans de Louloup, tête de l'aigle (et d'autres) coupée dans le décor quand il saute, synchro labiale « horrible », musique et paroles « horribles » (gardées car déjà faites) → v5 : synchro comme Sous la mer, bord nettoyé, haut des clips calé sur le haut de l'écran.
- 2026-12-10 : v5 « presque bien » mais synchro du début (premières phrases parlées) « catastrophique » → v6 : intro calée sur la voix isolée (5_chante, 97 % des images bouche = voix).
- 2026-12-10 : Chanson seule super-héros v6 **validée** (« parfait ») : intro calée sur la voix isolée. Ivan : monter tout le reste sans attendre samedi.
- 2026-12-10 : super-héros livré (Ivan : « pas besoin d'attendre samedi »). Quiz : phrase du quiz calée sur la voix isolée ; « LL » à l'envers repéré dans le quiz et le jeu (miroir) → corrigé avant livraison ; sous-titres « Loulou » → « Louloup » (Chanson seule re-sous-titrée). Fichiers d'Ivan du dépôt gardés.
- 2026-12-12 : Ivan : les images de Louloup ne collent pas toujours à la musique (bouche fermée quand il commence à chanter). Nouvelle règle : toute la Chanson seule (pas seulement l'intro) calée sur la voix isolée (demucs). À appliquer dès la prochaine comptine.
- 2026-12-12 : nœuds des règles démêlés avec Ivan : plus de « 3, 2, 1 » au début des chansons ; plus de cris d'animaux (paroles, quiz, jeu) → détail amusant qui colle au thème (règles génériques, pas forcément magiques) ; 2 actions par personnage = règle ; vitesse variable autorisée seulement si ça ne se voit pas (règle ultime) ; `5_chante` par défaut (règle d'or de la bouche) ; versions validées = inspiration, pas copie.
