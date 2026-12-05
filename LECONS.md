# Leçons apprises (mémoire de l'agent)

Tout ce qu'Ivan a validé ou refusé depuis « À la ferme », « Dans la jungle » et « Dans l'espace » (répétition générale du 29 nov. au 1er déc. 2026). **Ces règles priment sur tes idées.** Ajoute les nouvelles en bas (Journal) et remonte les règles durables dans la bonne section.

## Ce qu'Ivan aime / déteste (général)
- Il veut un travail soigné : « ne bâcle pas ». Vérifie toi-même avant d'envoyer.
- Mouvements de Louloup **fluides**. Il déteste : les allers-retours (« robotique »), les saccades, les images figées, la synchro syllabe par syllabe, les coupes trop nombreuses, les coupes visibles sur Louloup.
- Il aime : les changements de plan (large / moyen / gros plan) utilisés avec mesure, les zooms lents, les animations douces, le style coloré et lisible pour les petits.
- Maquette avant tout nouvel écran.
- **Produire dès que possible, sans attendre le samedi** (Ivan, 4 déc. : « une fois que tu as tout et qu'on a tout validé, tu peux y aller, même maintenant ; si c'est prêt demain, c'est parfait, comme ça je peux programmer la publication sur YouTube »). Dès que ses fichiers sont là et que les formats sont validés : monter toute la semaine (11 vidéos + 2 × 3 différences) et livrer le dossier `2_videos_pretes` (vidéos finales sans numéro de version, miniatures du même nom, `TEXTES_YOUTUBE.md` avec la date de chaque publication).
- Lèvres : sur les sons **« ou » / « o »** (Loulou, plongeon, glouglou), Louloup a la **bouche en rond pendant tout le mot**, bien visible (rien devant : ni bulles ni chiffres). (Ivan, 4 déc.)
- Chanson : Louloup n'est pas obligé de chanter à chaque plan. Là où la synchro est faible : il **danse** (zoom, mouvement) ou **fait la fête avec les animaux** qui dansent en rythme. (Ivan, 4 déc.)

## Suno
- **Style musical moderne, jamais « comptine »** : on modernise (espace = électro). Un genre actuel différent chaque semaine (pop-rock 2000, électro-pop, disco-funk, house…). Ne pas écrire « children's song », ukulélé, glockenspiel.
- **Toujours la persona Suno « Voix de Louloup »** (la voix des premières comptines). Le kit doit le rappeler en gros avant de générer, sinon la voix change et Ivan gaspille ses crédits.

## Les images d'Ivan
- **Personnages / animaux générés sur fond vert uni** (fond magenta si le personnage est vert). Le décor est une image séparée sans personnage. Sinon le détourage est sale (morceaux de sol, petites planètes, contours en escalier).
- Louloup de la semaine : sur fond vert, pose neutre (sert à l'habillage Kaggle).
- Décors (1er déc.) : jusqu'à 3 décors (chanson, quiz, ombres). S'il n'en envoie qu'un, l'utiliser partout. Ivan laisse l'agent faire les adaptations (flou, recadrage).

## Clips de Louloup (habillage Kaggle, 7 clips)
- Clips : `1_attente_coucou`, `2_montre`, `3_reflechit_pouce`, `4_applaudit_saute`, `5_chante`, `6_danse_marche`, `7_parle_ecoute`. 640×368, fond vert, 121 images à 24 i/s.
- Tous commencent ET finissent sur la même pose neutre → enchaîner des clips **entiers** = aucune coupe visible. Utiliser les images 2 à 118 (l'image 0 est plus claire). Fondu de 3 images au raccord.
- **Toujours jouer vers l'avant.** Jamais d'aller-retour, jamais de changement de sens ou de vitesse brusque. Vitesse entre 0,75× et 1,7×, fondu entre images voisines pour les positions non entières.
- Bouche qui bouge : `5_chante` images 14→90, `7_parle_ecoute` 33→90 (fermée vers 50→66). Les autres clips ont la bouche fermée ou figée.
- Rendre en **24 i/s** (en 30 i/s, images doublées = saccades).
- Détourage vert : `key=(g>150)&(g>r+60)&(g>b+60)`, + suppression du débordement vert. Code dans `outils/montage/quiz_gfx.py`.

## Chanson seule (validée en V5 ; méthode sous la mer V10 validée le 4 déc. = référence, voir skill montage-louloup)
- Carton titre (décor flou + titre jaune) jusqu'à la 1re parole : **apparition en fondu + petit zoom doux, puis fondu enchaîné vers Louloup**. Plus de rebond (Ivan, 4 déc. : « à-coup bizarre »).
- Louloup sur le décor (échelle 0,82 du cadre 640×368 → 1574×905, centré, remonté de 130 px).
- Une coupe à chaque phrase chantée, en alternant `5_chante` (départ image 14) et `7_parle_ecoute` (départ 30) : chaque plan démarre bouche qui bouge.
- **Changement de plan à chaque coupe** : large (1,0), moyen (×1,3 centré sur le corps), gros plan (×1,8 sur la tête, rare : ~3 fois). Jamais 2 fois le même cadrage de suite. Zoom lent +5 % pendant chaque plan.
- Couplets : chaque personnage en plein écran (animation Kaggle en boucle parfaite). Pont : alternance rapide.
- La phrase qui annonce le quiz est retirée : fondu 0,25 s vers la fin instrumentale, défilé des 8 personnages (1,2 s chacun), Louloup applaudit + titre.
- Paroles : sous-titres ASS brûlés, Fredoka 78, blanc, contour #1B3A6B 7 px, en bas. Petit titre jaune #FFD23F en haut à droite.
- Script : `outils/montage/render_chanson.py`.

## Chanson + quiz (validée en V2)
- La chanson (avec la phrase du quiz), fondu 1 s vers le quiz. Louloup ne parle qu'après.
- Écran : décor flouté et assombri, question jaune en haut, Louloup **en miroir** en bas à gauche (tourné vers les réponses), cartes images ou cartes mots blanches, rond blanc du compte à rebours (chiffre rouge). Réponse : bonne en vert avec coche, mauvaise assombrie.
- 8 questions qui alternent adjectif / cri / action ; 2 choix ; la bonne réponse change de côté.
- **Synchro labiale par clip** : pour chaque phrase de voix off, la zone où la bouche bouge dure exactement la phrase (vitesse ajustée), la voix démarre pile au début de la zone. La timeline s'adapte aux clips, pas l'inverse.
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

## Jeu des 3 différences (maquette validée le 2 déc.)
- Ivan 3 déc. : vidéo 1 « presque parfaite », publiée telle quelle. Pour la suite, qualité de vrai « jeu des différences » : ne jamais mettre 2 différences du même type (ex. 2 personnages qui disparaissent) proches l'une de l'autre, sinon on confond qui manque où. Répartir les différences dans des zones bien séparées de l'image, varier les types. S'inspirer des meilleurs jeux des 7 différences.
- Écran 1920×1080 : fond en rayons, titre jaune « Trouve les 3 différences ! », 2 images côte à côte (900×506, cadre blanc), Louloup en bas à gauche, compte à rebours au centre, 3 ronds qui se cochent à droite. Réponses : cercles rouges contour blanc sur les 2 images, un par un.
- **Couleurs** : un personnage qui change de couleur doit rester bien visible sur son décor et bien différent de l'original (refusé : poisson-clown devenu bleu sur la mer bleue). Choisir la nouvelle couleur automatiquement loin de la couleur du décor autour.
- Différences bien visibles pour les 2-6 ans : disparition, couleur, taille nettement plus grande, retourné, personnage en plus.
- **Automatique dans `jeux.py`** (4 déc.) : 3 types de familles différentes par jeu (disparition et « en plus » = même famille, jamais ensemble), différences à ≥ 470 px l'une de l'autre (scène 1600×900) et cercles qui ne se touchent pas, couleur refusée si elle ressemble au décor autour (même famille de teinte, ex. bleu sur bleu), retourné seulement pour les personnages qui regardent d'un côté (pas soucoupe/Saturne), pas de « plus petit ». `jeux.controle(g)` revérifie un plan (la vidéo 1 échoue sur les 25 jeux : 18 avaient « disparu » + « en plus »).
- Intro **très courte** (~5 s, une seule phrase) : l'intro de 20 s a été refusée (« beaucoup trop longue »).
- Script : `outils/differences/`.

## Ordre de publication (fixe, toutes les semaines) — 15 publications (Ivan, 5 déc.)
| Jour | Publications |
|---|---|
| J1 jeudi | Chanson seule + 3 différences (longue) |
| J2 vendredi | Short quiz 1 + Short ombres 1 |
| J3 samedi | Chanson + quiz + 3 différences (longue) |
| J4 dimanche | Short quiz 2 + Short ombres 2 |
| J5 lundi | Jeu « Qui se cache ? » + **2 Shorts « 3 différences »** (verticaux, 2 jeux des vidéos longues chacun, ~1 min 40, `outils/differences/render_short.py` ; **format validé par Ivan le 5 déc. : « C'est parfait »** ; miniatures = les 2 images + Louloup pouce en l'air, `miniature_short.py`) |
| J6 mardi | Short quiz 3 + Short ombres 3 |
| J7 mercredi | Short quiz 4 + Short ombres 4 |
Les comptines démarrent le jeudi (espace : 3 → 9 déc.).
**Fichiers livrés numérotés dans l'ordre de publication** (Ivan, 5 déc. : « je veux tout dans l'ordre » ; le tri alphabétique mettait « ombres » avant « quiz ») : `01_J1_Chanson_seule.mp4`, `02_J1_3_differences.mp4`, `03_J2_Short_quiz_1.mp4`, `04_J2_Short_ombres_1.mp4`, `05_J3_Chanson_quiz.mp4`, `06_J3_3_differences.mp4`, `07_J4_Short_quiz_2.mp4`, `08_J4_Short_ombres_2.mp4`, `09_J5_Jeu_Qui_se_cache.mp4`, `10_J5_Short_differences_1.mp4`, `11_J5_Short_differences_2.mp4`, `12_J6_Short_quiz_3.mp4`, `13_J6_Short_ombres_3.mp4`, `14_J7_Short_quiz_4.mp4`, `15_J7_Short_ombres_4.mp4` ; miniature = même nom en `.jpg` ; `TEXTES_YOUTUBE` dans le même ordre, chaque section titrée avec le nom du fichier. Un seul ZIP pour la semaine (`00_TEXTES_YOUTUBE.txt` en tête), **400 Mio maximum** pour l'envoyer dans la conversation.
**3 différences (règle d'Ivan, 5 déc.) : les 2 vidéos de la semaine sortent le jour de la Chanson seule (J1) et le jour de la Chanson + quiz (J3).** Livrées dans le dossier de la semaine sous les noms `J1_3_differences.mp4` / `J3_3_differences.mp4` (+ `.jpg`), avec leurs textes à leur jour dans `TEXTES_YOUTUBE.md`.
Heures : **Shorts à 9 h** (Ivan, 3 déc.) ; 3 différences à 11 h jusqu'ici (vidéo 1 : ven. 4 déc. 11 h). Heure des vidéos longues pas encore fixée (proposé : 17 h, sortie d'école).

## Textes YouTube
- Un seul fichier `TEXTES_YOUTUBE.md`, dans l'ordre J1 → J7. Pour chaque vidéo : nom du fichier, puis **Titre** (une ligne) et **Description**, chacun dans son propre bloc de code séparé (Ivan copie d'un double/triple clic). Pas d'explication collée au texte.
- Titre avec émoji. Description chaleureuse pour les parents (ce que l'enfant apprend, les personnages), jamais d'appel à commenter, chapitres pour les vidéos longues à questions, `#Shorts` pour les Shorts. Vidéos « conçues pour les enfants ».
- Chapitres YouTube : 0:00 en premier, au moins 3, **chacun ≥ 10 s** (sinon YouTube n'en affiche aucun) → si l'intro dure moins de 10 s, la fusionner avec le 1er chapitre (« 0:00 C'est l'heure du jeu ! Ombre 1 »). Temps arrondis vers le bas, tirés de la timeline `ev` des scripts.

## Technique (pièges déjà rencontrés)
- Whisper : `faster-whisper` modèle `small`, passer l'audio en tableau numpy float32 16 kHz (le chargement par fichier plante avec PyAV). `word_timestamps=True`.
- Police : `npm pack @fontsource/fredoka`, convertir `fredoka-latin-700-normal.woff2` en TTF avec fontTools (+ `pip install brotli`). Nom interne « Fredoka Light », style Bold. Installer dans `~/.fonts`.
- ffmpeg dans une boucle : toujours `-nostdin`.
- Détourage sur fond chargé : rembg `isnet-anime` (https://huggingface.co/tomjackson2023/rembg/resolve/main/isnet-anime.onnx dans `~/.u2net/`) puis GrabCut initialisé par le masque, puis retirer sol et petits objets. Sur fond vert : chroma simple.
- Rendu : 2 processus en parallèle (2 CPU) en coupant la timeline en deux, puis concat.
- Synchro labiale « vraie » : LatentSync (Kaggle) ne reconnaît pas le visage de Louloup → ne pas réessayer. Kling Lip Sync pas encore testé.
- Kaggle : les lancements en arrière-plan peuvent rester des heures en file d'attente (novembre 2026) mais ont fini par passer. Lancer le plus tôt possible.
- Attendre la fin d'un rendu en arrière-plan : `while kill -0 <pid>; do sleep 10; done`, jamais `pgrep -f <motif>` (la boucle contient le motif, se trouve elle-même et ne s'arrête jamais).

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
- 2026-12-02 : nouvelle série « Jeu des 3 différences » décidée : 2 vidéos longues de 20 min par semaine (~22 jeux chacune), montées le samedi avec la comptine, Ivan programme le dimanche. 7 vidéos/semaine déconseillées (risque YouTube « contenu répétitif » + qualité). Musique = instrumentales des comptines (envoyées par Ivan via CapCut) à ~20 %. Voix off générique générée une seule fois (25 phrases, réutilisée toutes les semaines). Maquette à valider avant de produire.
- 2026-12-02 : maquette 3 différences validée (« parfait ») avec une règle : attention aux couleurs (pas de bleu sur fond bleu).
- 2026-12-02 : vidéo 1 « 3 différences » montée (script `outils/differences/render_long.py`). Pièges : rendu 4 processus = manque de mémoire (un morceau tué) → caches réduits ; liseré vert autour de Louloup → despill g≤max(r,b)+8 + érosion 1 px ; Hugging Face demande us.aws.cdn.hf.co + cas-server.xethub.hf.co (environnement « louloup-assets »).
- 2026-12-02 : Ivan a revu les Shorts espace : **texte qui déborde des cartes-réponses** (inacceptable, la taille du texte doit s'adapter au cadre) ; **jeu des ombres à revoir** (une ombre seule, l'enfant ne peut pas deviner) et détourages à soigner ; intro des 3 différences trop longue.
- 2026-12-02 : Ivan garde TOUTES les vidéos longues (dont espace) ; on ne retravaille que les Shorts. Cartes du quiz : texte auto-ajusté (taille réduite puis 2 lignes, `quiz_gfx.fit_lines`). Ombres : maquette « ombre + 3 choix en couleur » envoyée, en attente de validation.
- 2026-12-02 : Ivan : quiz « ridicules » pour un enfant de 3 ans (« Comment est la fusée ? rapide/endormie » : il ne sait pas lire, question trop abstraite). Règle : réponses TOUJOURS en images, jamais de mots à lire ; questions concrètes (« Qui fait ce bruit ? », « Où est… ? », « Combien… ? », « De quelle couleur… ? »). Maquette quiz en images envoyée, en attente de validation.
- 2026-12-02 : Ivan : les Shorts doivent être des **Shorts à part entière**, pas la suite de la vidéo longue (pas de « tu as bien chanté avec moi ? », pas de « dernière question »). Mot d'ordre pour toutes les semaines. Pour l'espace et sous la mer (voix déjà faites) : faire au mieux, au plus malin.
- 2026-12-02 : toujours vérifier un MP3 reçu par transcription : la « voix off espace » envoyée était celle de la jungle (rangée dans `dans-la-jungle/depot/`).
- 2026-12-03 : robot Kaggle lancé depuis la branche de session (paramètre `BRANCHE` du notebook) ; suivi = lancer le workflow kaggle-suivi à la main sur cette branche. Louloup seul (7 clips) ≈ 2 h 45 (≈ 21 min/clip).
- 2026-12-03 : 8 Shorts espace refaits (quiz en images, ombres à 3 choix, à part entière, son normalisé -16 LUFS) et envoyés ; en attente de l'avis d'Ivan.

## Shorts (règles durables, Ivan 3 déc.)
- **Un Short = une vidéo à part entière**, sans lien avec la vidéo longue : il doit se suffire à lui-même (pas de « tu as bien chanté ? », pas de « la semaine prochaine », pas de « dernière question »).
- **La réponse doit se VOIR à l'écran** (Ivan, 4 déc. : « la question de la pieuvre, indépendamment, elle veut rien dire ») : jamais 3 versions du même personnage en 3 couleurs. « De quelle couleur est X ? » = X en grand au milieu + 3 ronds de couleur ; « Combien de X ? » = les X au milieu + chiffres 1/2/3 avec points, un numéro apparaît sur chaque X quand la voix compte. Avant chaque Short, se demander : un enfant qui n'a jamais vu la chanson peut-il répondre ?
- Quiz : questions simples pour un enfant qui ne sait pas lire, réponse toujours visible en image parmi 3 choix : couleur (« De quelle couleur est l'alien ? » vert/rose/bleu), cri (« Qui fait… ? »), « Où est… ? », « Combien… ? ». Plus jamais « Comment est… ? rapide/endormi ».
- 2026-12-03 : Ivan trouve les quiz espace sans sens (question de base mauvaise) ; on les garde cette semaine. Noël réécrit avec les nouvelles questions.
- 2026-12-03 : Ivan accepte de refaire la voix off « Sous la mer » (exception à la règle 1 génération/semaine) pour avoir le nouveau quiz dès cette semaine. À la réception : garder l'ancienne sous voix_off_ancienne.mp3.
- 2026-12-03 : YouTube Studio ne permet PAS de remplacer le fichier d'une vidéo déjà mise en ligne : il faut ajouter la nouvelle (même titre, description, date) puis supprimer l'ancienne. Ivan a supprimé les 4 Shorts quiz espace ; il remplace les 4 Shorts ombres.
- 2026-12-03 : Ivan demande une introspection globale → idées dans `IDEES.md` (rien appliqué sans son accord).
- 2026-12-03 : Ivan veut que l'agent soit autonome sur les bruitages (ElevenLabs lit « cot cot » au lieu de faire le cri). Outil `outils/sons/chercher_son.py` : BigSoundBank (licence libre type CC0, pas de crédit) très bon pour ferme/maison/objets ; Wikimedia Commons (vérifier la licence, CC-BY = créditer) ; peu de sons marins (baleine, dauphin) libres → plan B : ElevenLabs « Effets sonores » par Ivan, une fois. `outils/sons/extrait.py` garde le meilleur moment + volume égal. Sources notées dans `outils/sons/bibliotheque/SOURCES.md`. L'agent n'entend pas : faire valider un essai sonore par Ivan.
- 2026-12-03 : bibliothèque de bruitages : catalogue complet BigSoundBank (3 504 sons, ~6,6 Go si tout téléchargé → trop lourd pour GitHub) + pack de 83 extraits de 4 s classés par thème (3,5 Mo). Manquent en libre : lion, éléphant, singe, perroquet, loup, baleine, dauphin, xylophone, piano, grelots.
- 2026-12-03 : abonnements : Ivan finit ses crédits ElevenLabs (~17 000) puis on passera à une voix off gratuite (voir IDEES.md §7). Refus de cloner la voix Nolan (droits du comédien).
- 2026-12-03 : Lip-sync — vidéo Kling 10 s d'Ivan = parfaite (toutes les bouches). Marionnette faite (8 bouches + clignement, outils/lipsync/), voix de la chanson séparée avec demucs, essai 10 s sous-la-mer envoyé à Ivan : attendre sa validation avant d'utiliser dans les montages.
- 2026-12-03 : Lip-sync v1 (bouche collée sur tête fixe) REFUSÉ par Ivan : « les coins de la bouche ne bougent pas, ça saccade, c'est horrible ». Règle : ne jamais coller une bouche seule sur un visage figé ; tout le bas du visage doit bouger ensemble. v2 = on recompose la vraie vidéo Kling (images entières choisies selon les syllabes, suites naturelles, ralenti au lieu d'image figée) : envoyée, en attente d'avis.
- 2026-12-03 : Lip-sync v2 (recomposition Kling avec sauts) REFUSÉ : « trop coupé, ça saccade, on voit trop ». Règle : AUCUN saut d'image, mouvements de bouche lents ; Ivan veut voir le rendu de loin. v3 = on glisse en continu dans la vidéo Kling (avant/arrière, vitesse douce ≈ 0,6), bouche fermée quand il ne chante pas, plan éloigné. Envoyée, en attente.
- 2026-12-03 : Lip-sync v3 : fluidité meilleure mais « on dirait du ralenti, il n'ouvre presque pas la bouche ». Règle : garder la vitesse naturelle et des bouches bien ouvertes ; fluidité ET amplitude. v4 = même méthode sans coupe, vitesse ≈ 1,2× Kling, bouche qui suit chaque syllabe (corrélation 0,89). Envoyée, en attente.
- 2026-12-03 : Lip-sync v5 (bouche ronde sur « ou/o ») : « mieux, mais tu peux encore faire mieux » + « retiens bien tous les skills ». v6 = voyelles calées sur les vrais pics de la voix, anticipation 1 image, plus de fondus fantômes. Méthode complète dans la skill `lipsync-louloup`.
- 2026-12-03 : Lip-sync v6 : « dès que le mot finit, la bouche reste en haut trop longtemps (ex. Loulou) ». v7 = fermeture dès que la voix retombe, vraies bouches fermées dans les silences, stabilisation de la tête. Skill lipsync-louloup mise à jour.
- 2026-12-03 : Lip-sync v7 : « c'est de mieux en mieux » mais les « è » (belle, mer) dérangent. v8 = vrais phonèmes français (eSpeak) au lieu des lettres : « è » = bouche ouverte et étirée, plus jamais ronde.
- 2026-12-03 : Lip-sync v8 : « parties saccadées, haut de la bouche doublé voire triplé, horrible ». Règle durable : jamais de fondu / image fabriquée entre 2 images Kling. v9 = uniquement de vraies images Kling, raccords réduits (50 → 12).
- 2026-12-03 : Lip-sync v9 VALIDÉ par Ivan (« déjà très très correct ») : à utiliser dès le montage du samedi, et rendre à chaque fois un résultat de cette qualité. Skills lipsync-louloup + montage-louloup mises à jour.
- 2026-12-03 : Ivan demande un test de 20 s sur une vidéo déjà faite avant samedi → `test_espace_20s_lipsync.mp4` (début de « Dans l'espace » : gros plans lip-sync qui rebondissent / glissent / zooment, en alternance avec les plans en pied). Outil réutilisable : classe `Tete` + `poser()` dans outils/lipsync/lipsync_fluide.py.
- 2026-12-03 : test lipsync sur gros plans de Louloup SANS tenue = refusé (« à poil, de face »). Ce qu'Ivan veut : un modèle de base qui chante, transposé à Louloup EN TENUE dans toutes les vidéos. Le modèle de base = `comptines/louloup-bouches/modele_base_2026-11-28.mp4` (vidéo de pose du robot Kaggle). Toujours expliquer le plan à Ivan AVANT de lancer un essai.
- 2026-12-03 : Ivan a donné son accord pour : bouche v9 posée sur le modèle de base (sans lunettes : suivi par le nez noir) puis habillage par le robot Kaggle (Wan Animate 2 recopie gestes + visage). Essai en cours.
- 2026-12-03 : Sous la mer, J1 Chanson seule montée tout de suite à la demande d'Ivan (format espace validé, sans lip-sync ; personnages incrustés sur le décor flouté ; phrase du quiz retirée 101,88→112,0 ; fin fondue à 2 min 02 car l'instrumental final dure 40 s). Script : `comptines/sous-la-mer/montage/`. « Ouuuh » et « Zzz » ne sont pas chantés par Suno → retirés des sous-titres.
- 2026-12-03 : Sous la mer J1 V1 REFUSÉE : « gros zooms = image horrible, lip sync horrible ×4 ». Règles : plus de gros plan ×1,8 sur les clips 640 px ; les clips sont agrandis ×4 (Real-ESRGAN) ; la bouche doit suivre la voix sur TOUS les plans chantés. V2 = museau greffé depuis les propres images du Louloup en tenue (outils/lipsync/greffe/), corps pris dans des clips bouche fermée. Envoyée, en attente.
- 2026-12-03 : Sous la mer J1 V2 : « avant le début de la chanson c'est catastrophique » (bouche qui s'efface, pas synchro) + bug juste avant le poisson-clown. Causes : temps des mots Whisper faux jusqu'à 0,5 s ; corps de clips où la tête est de 3/4 (greffe impossible → bouche figée) ; clignements = bouche qui saute. V3 : **marqueurs de phrases** = Whisper avec les vraies paroles en invite, sur la voix séparée ET le mix (`comptines/sous-la-mer/marqueurs_phrases.json`) ; plans calés sur les marqueurs ; corps choisis par `outils/lipsync/greffe/choisir_plans.py` (toutes les images greffables) ; repères interpolés aux clignements ; contrôle par `planche_bouche.py` (bouche + mot chanté image par image). Envoyée, en attente. Test LatentSync (IA lèvres) : change à peine la bouche Kling → pas utile.
- 2026-12-04 : Sous la mer J1 V3 : « le début me gêne beaucoup, rends l'image juste cool à voir, pas obligé d'avoir une synchro parfaite au début, fais un montage rapide avec tous les animaux » + « la bouche s'efface ou apparaît bizarrement, ne saccade pas, retiens tout ce que tu as appris sur Louloup de face ». V4 : début = titre + coupes rapides des 8 animaux calées sur les mots, Louloup fait coucou sur « ici Louloup », chiffres 3-2-1, vague de bulles sur « plongeon » ; lip-sync = règles v9 appliquées à la greffe (tête stabilisée, greffe sur toutes les images, 0 raccord). Règles remontées dans les skills `lipsync-louloup` et `montage-louloup`. Envoyée, en attente.
- 2026-12-04 : Sous la mer J1 V4 : « la bouche au début est horrible », « trop de cuts avec les animaux, fais-en moins, tranquille, c'est une chanson pour enfants », « au tout début il crie trop » (Glouglou… ici Loulou). V5 : 3 animaux seulement dans les 20 premières secondes (dauphin, méduse, tortue, ≥ 1,4 s), Louloup avec sa vraie bouche (clips qui chantent, vitesse constante calée sur la voix), voix du « Glouglou » baissée de 4,5 dB (piste voix demucs, musique intacte).
- 2026-12-04 : J1 V5 : « Mieux. Enlève le dauphin au tout début, il ne sert à rien, et améliore encore la synchro ». V6 : plus de dauphin (Louloup reste jusqu'au refrain, les bulles passent sur lui), vitesse du clip qui varie doucement pour suivre la voix (natif2.py).
- 2026-12-04 : J1 V6 : « J'aime bien… continue à améliorer ». V7 : tous les refrains passent à la vraie bouche (natif2.py, alternance 5_chante / 7_parle_ecoute, plus aucune bouche collée dans la vidéo) + gros chiffres 5-4-3-2-1 sur « Tout le monde compte », comme le 3-2-1 du début.
- 2026-12-04 : J1 V7 → Ivan : « bouche en rond sur glouglou », « le titre jaune fait un à-coup bizarre, je veux une transition normale », « améliore tout comme un monteur pro ». V8 : vraie bouche ronde de 5_chante (78-87) au ralenti en plan moyen sur « Glouglou, glouglou », titre en fondu + zoom doux puis fondu enchaîné vers Louloup, lente avancée de caméra sur les couplets.
- 2026-12-04 : J1 V8 → Ivan : « quand il dit Loulou, bouche en rond ; et sur plongeon, garde la bouche en rond tout le temps qu'il dit plongeon ». V9 : bouche ronde tenue sur chaque « Loulou » (5 fois) et sur « plongeon » ; la vague de bulles arrive juste après « plongeon » pour ne pas cacher la bouche.
- 2026-12-04 : Conseil d'Ivan sur la V9 : pas besoin de montrer Louloup en train de chanter tout le temps ; là où la synchro galère, le faire danser / bouger / zoomer, même avec les animaux qui dansent (joyeux, festif). V10 : 2 plans de danse solo + 5 plans de fête (Louloup + 4 ou 8 animaux qui rebondissent en rythme).
- 2026-12-04 : **J1 Chanson seule V10 VALIDÉE** (« J'adore… très très bien ») : on la garde, on améliorera au fil des semaines. Méthode V10 (vraie bouche là où elle marche + rond tenu sur ou/o + danse/fête avec les animaux ailleurs + titre en fondu) = la référence pour toutes les chansons.
- 2026-12-04 : Ivan demande des « petites V1 » des Shorts et du jeu des 3 différences pour les juger avant de tout produire. Shorts sous la mer : nouveaux écrans « De quelle couleur ? » (le personnage en 3 couleurs, la bonne = l'original) et « Combien ? » (1, 2 ou 3 personnages bien séparés) ; Louloup en HD (clips ×4) et sans image fondue ; accroche ≤ 5 s.
- 2026-12-04 : 3 différences vidéo 2 : petite V1 de test (4 jeux : mer, jungle, ferme, espace ; 3 types différents par jeu, zones séparées, couleurs loin du décor) → en attente de l'avis d'Ivan avant la vidéo complète.
- 2026-12-04 : Short quiz 1 V1 refusé (« le Short doit se suffire à lui-même ; la question de la pieuvre, indépendamment, elle veut rien dire »). V2 : sujet montré au milieu, réponses = ronds de couleur / chiffres avec points, comptage animé.
- 2026-12-04 : **VALIDÉS par Ivan (« parfait, nickel, bravo »)** : Short quiz 1 V2 (sujet montré + ronds de couleur / chiffres), Short « Qui se cache ? » 1 V1 (ombre + 3 choix, accroche 5 s), test 3 différences vidéo 2 (règles automatiques de `jeux.py`). Ces formats sont la référence pour toutes les semaines.
- 2026-12-04 : à la demande d'Ivan (« note bien tout dans tes skills »), tout ce qui a été validé (chanson V10, Shorts, 3 différences) est rangé en recettes : `montage-louloup` § 4 et Shorts, `lipsync-louloup`, `controle-qualite` (+ `qc_saccades.py`), `kit-semaine` (voix off prête pour les Shorts), `livraison` (session cloud), nouvelle skill `jeu-differences`.
- 2026-12-04 (soir) : Shorts J4-J7 faits avec la recette validée ; choix corrigés : jamais 2 personnages qui se ressemblent dans les mêmes choix (baleine + dauphin). J3 Chanson + quiz : chanson J1 V10 réutilisée image pour image jusqu'à la phrase du quiz, puis 3 plans vraie bouche + fête, fondu 1 s, quiz 16:9 avec les écrans des Shorts (maquette envoyée). Le quiz était 4 LU plus bas que la chanson (-21,5 contre -17,2 LUFS) → +4 dB sur voix + fond + tics. J5 : jeu des ombres avec 3 choix comme le Short validé.
- 2026-12-04 (soir) : 3 différences vidéo 2 complète : la 1re planche répétait les mêmes différences (chat bleu 3 jeux de suite, soleil vert 3 fois) → règle ajoutée dans `render_long.make_plan` : même différence (type + personnage) jamais 2 fois dans la vidéo.
- 2026-12-04 (soir) : Sous la mer : 11 miniatures (dune de sable + bulles à la place de la colline, 11 poses de Louloup toutes différentes) + `TEXTES_YOUTUBE.md` (chapitres J3/J5 tirés des timelines) livrés. 3 différences vidéo 2 : le 2e tirage répétait encore « retourne dauphin » 3 fois (5 combinaisons sur 7 contiennent « retourne », peu de personnages retournables) → `make_game(interdits=…)` exclut directement les différences déjà utilisées.
- 2026-12-04 (soir) : 3 différences vidéo 2 : tirage avec `interdits` → 1 seule répétition (la ferme n'a que 6 personnages et ses scènes à 5 étaient déjà prises) → jeu refait à 3 personnages ; jeux rangés du plus facile au plus dur dans chaque monde ; 25 planches regardées (les « retourné » zoomés : tous visibles). Rendu 20 min 08 lancé.
- 2026-12-04 (soir) : Ivan : produire dès que tout est là et validé, même avant le samedi, pour qu'il programme les publications → Sous la mer : dossier `louloup-videos/sous-la-mer/2_videos_pretes/` (11 vidéos finales + 11 miniatures + textes datés du 10 au 16 déc.) ; 3 différences vidéo 3 lancée dans la foulée (2 vidéos par semaine).
- 2026-12-04 (soir) : 3 différences vidéos 2 et 3 livrées le même soir (20 min, 25 jeux, 0 répétition chacune). Compression : avec le son à 192k la vidéo faisait 97 Mo → son à 128k (88 Mo, image identique).
- 2026-12-05 : Ivan publie depuis son PC : liens GitHub = « trop long ». Il veut un dossier `Chante avec Louloup/Louloup sous la mer` sur son bureau ; son dossier n'est pas accessible depuis le cloud → un seul ZIP à extraire (216 Mo, envoyé dans la conversation sans souci).
- 2026-12-05 : règle d'Ivan : les 3 différences sortent le jour de la Chanson seule et le jour de la Chanson + quiz (Sous la mer : vidéo 2 jeudi 10, vidéo 3 samedi 12) ; ajoutées au dossier de la semaine (`J1_3_differences`, `J3_3_differences`) + 2e ZIP envoyé.
- 2026-12-05 : Ivan : fichiers à numéroter dans l'ordre de publication (les Shorts ombres passaient avant les Shorts quiz dans le dossier) ; **2 Shorts « 3 différences » en plus le lundi (jour du « Qui se cache ? », seul jour à 1 publication)** → 15 publications par semaine ; « fais comme tu le sens, ils peuvent être plus longs, prends des exemples sur les vidéos longues ». Maquette verticale envoyée (2 jeux des vidéos longues par Short, ~1 min 40, bleu / violet), en attente de son avis.
- 2026-12-05 : maquette des Shorts 3 différences **validée** (« C'est parfait ») + « fais des miniatures originales » → miniatures avec Louloup qui tient une loupe sur une différence (pose inédite), fond bleu / orange (le « Qui se cache ? » du même jour est violet). ZIP de la semaine numéroté 01 → 15 envoyé (398 Mio : la limite d'envoi est 400 Mio, les 2 Shorts 3 différences passés en crf 23 pour tenir).
- 2026-12-05 : miniatures « loupe » des Shorts 3 différences REFUSÉES (« horribles avec la main que t'as grossie ») → règle : **jamais d'accessoire dessiné dans la main de Louloup** ; Ivan veut « juste Loulou qui fait le pouce en l'air, c'est parfait ». Refaites et envoyées seules dans la conversation (pas besoin de refaire le ZIP pour 2 images).
- 2026-12-05 : Ivan demande une nouvelle bannière + image de chaîne, 3 propositions → `outils/chaine/chaine.py` (1 Rayons bleus, 2 Ciel et arc-en-ciel, 3 Les 4 mondes ; texte et tête de Louloup dans la zone visible sur téléphone 1546×423). Image de chaîne : gros plan Kling de Louloup à lunettes **sans tenue** (`louloup-bouches/kling_parle.mp4`, image 32 grand sourire / 0 sourire doux) ou buste qui chante (ferme). Planche envoyée, choix d'Ivan en attente.
- 2026-12-05 : les 3 propositions bannière + image de chaîne REFUSÉES : « tous très très ringards », Ivan veut **ultra moderne** (rayons, nuages, arc-en-ciel, autocollants à contour blanc = ringard). **Louloup au micro (veste orange) : Ivan le déteste → ne plus jamais l'utiliser.** Le gros plan de face seul = « nul, il n'y a rien, pas reconnaissable ». Ordre : **le logo d'abord**, les bannières après ; bannière = Louloup dans plein des tenues déjà créées.
- 2026-12-05 : logos en dessin vectoriel (tête de Louloup redessinée) REFUSÉS : « on ne reconnaît plus du tout le Loulou » → **toujours la vraie tête de Louloup (ses images), avec ses lunettes** ; jamais le costume-nœud papillon « du professeur » (= Louloup au micro). Ivan aime le fond de la 2 (jaune à pois) et hésite entre 1 (dégradé violet-bleu) et 2 (autocollant jaune) → refaits avec la vraie tête (gros plan Kling, grand sourire, pointes des oreilles reconstruites) : `outils/chaine/logo_vrai.py`.
- 2026-12-05 : Ivan garde les logos 1 ET 2 (vraie tête) et veut choisir l'expression à la fin : bouche fermée (image Kling 240), clin d'œil (image 32 + œil fermé en arc ⌒ comme ses dessins, verre rempli couleur paupière), 3e au choix → petite langue (image 168). Planche `comptines/chaine/logos/expressions/`.
