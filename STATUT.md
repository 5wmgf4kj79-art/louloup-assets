# Statut des comptines

Chaque thème a son dossier `comptines/<theme>/` avec `kit.md` (textes à coller pour Ivan), `theme.json`, `paroles.txt` et `depot/` (fichiers d'Ivan).
Ivan peut préparer plusieurs thèmes d'avance (ex. les 6 tenues de Louloup en une fois) : l'agent traite chaque dossier dès qu'il est complet.

| Thème (dossier) | Production | Publication | Kit | Fichiers d'Ivan | Kaggle | Montage |
|---|---|---|---|---|---|---|
| sous-la-mer | sam. 5 déc. | 10 → 16 déc. | prêt | complet (12/12) | fini (2 déc., release res-sous-la-mer_anim-202612020008) → `comptines/sous-la-mer/anim/` | **J1 Chanson seule V10 VALIDÉE** ; **J2 Shorts quiz 1 V2 + ombres 1 V1 VALIDÉS** (4 déc.) ; 4 déc. soir : J4/J6/J7 Shorts (quiz 2-4, ombres 2-4) V1, J3 Chanson + quiz V1 (4 min 23, écrans des Shorts en 16:9 — maquette envoyée à Ivan), J5 Qui se cache ? V1 (2 min 13, ombre + 3 choix) livrés dans louloup-videos/sous-la-mer/ ; scripts `comptines/sous-la-mer/montage/` (`render_shorts_mer.py`, `chanson_j3.py`, `quiz_j3.py`, `jeu_j5.py`). 4 déc. 20 h : 11 miniatures + `TEXTES_YOUTUBE.md` livrés (louloup-videos/sous-la-mer/, script `miniatures_mer.py`). 4 déc. 20 h 15 : dossier **`louloup-videos/sous-la-mer/2_videos_pretes/`** (11 vidéos finales + 11 miniatures + textes datés 10→16 déc.) pour qu'Ivan programme. 5 déc. : **semaine complète numérotée 01 → 15** dans `2_videos_pretes/` (+ 3 différences J1/J3 et **2 Shorts 3 différences J5** : maquette validée « C'est parfait », miniatures loupe bleu/orange) ; ZIP unique `Louloup_sous_la_mer_15_publications.zip` (398 Mio) envoyé. Reste : avis d'Ivan sur J3/J5/Shorts J4-J7/miniatures |
| noel | sam. 12 déc. | 17 → 23 déc. | prêt | en attente | — | — |
| orchestre | sam. 19 déc. | 24 → 30 déc. | prêt | en attente | — | — |
| meteo | sam. 26 déc. | 31 déc. → 6 janv. | prêt | en attente | — | — |
| cuisine | sam. 2 janv. | 7 → 13 janv. | prêt | en attente | — | — |
| maison | sam. 9 janv. | 14 → 20 janv. | prêt | en attente | — | — |

Légende Kaggle : — / lancé (date) / fini (release) / à relancer. Montage : — / en cours / livré (date).

## Questions pour Ivan
- aucune

## Série « Jeu des 3 différences » (en discussion, 2 déc.)
- Décidé : 2 vidéos longues de 20 min par semaine (~22 jeux chacune), montées le samedi avec la comptine. L'agent compose les scènes à partir des décors et personnages détourés.
- Images d'origine reçues le 2 déc. : `comptines/a-la-ferme/depot/originaux/` (canard, chat, chien + mouton, cochon, mouton, poule, Louloup chante ; fond bleu uni) et `comptines/dans-la-jungle/depot/originaux/` (les 8 animaux + 4 Louloup explorateur, sur le décor jungle).
- Manque pour la ferme : vache et cheval sur fond vert (le décor est là). Avec 6 animaux, presque toutes les scènes de la ferme sont déjà faites (vidéos 1-3) : à demander à Ivan avant la vidéo 4.
- Reçus le 2 déc. : 4 instrumentales (ferme, jungle, espace, sous la mer) + voix off générique ElevenLabs (à vérifier). Pas encore sur GitHub (dépôt bloqué par le système, à refaire).
- Voix off vérifiée (25 phrases OK, transcription dans `comptines/3-differences/voix/`).
- Maquette validée le 2 déc. Vidéo 1 montée le 2 déc. (20 min 18, 25 jeux : sous la mer 7, jungle 6, ferme 6, espace 6 ; plan `comptines/3-differences/plan_video_01.json`) ; refaite avec intro courte le 3 déc. et envoyée : Ivan la publie ven. 4 déc. (miniature + textes dans louloup-videos/3-differences/). Ensuite : miniature + texte YouTube, puis 2 vidéos chaque samedi.
- Vidéo 2 : petite V1 de test (4 jeux, 3 min 26) faite le 4 déc. avec les nouvelles règles automatiques de `jeux.py` (plan `comptines/3-differences/plan_video_02_test.json`, vidéo `/home/user/work_mer/livraison/3_differences_video_02_test_V1.mp4`). **VALIDÉE par Ivan le 4 déc.** (« parfait ») : on peut faire la vidéo complète de 20 min avec les mêmes règles. Vidéo 2 complète (25 jeux, plan `comptines/3-differences/plan_video_02.json`) : en cours le 4 déc. au soir (nouvelle règle : jamais 2 fois la même différence type + personnage dans une vidéo ; 1er tirage refusé : « retourne dauphin » 3 fois → `jeux.make_game(interdits=…)` exclut maintenant directement les différences déjà utilisées). Plan final (graine 2002 + jeu 16 refait, 0 répétition, 25/25 au contrôle, 25 planches regardées) : `comptines/3-differences/plan_video_02.json` ; rendu lancé à 20 h 06 (20 min 08) ; miniature `miniature_3_differences_02.jpg` + texte dans `louloup-videos/3-differences/TEXTES_YOUTUBE.md`.
- Vidéo 3 (2e vidéo de la semaine, Ivan 4 déc. : « tu peux y aller même maintenant ») : graine 2003 + `reparer` (2 jeux refaits) → 0 répétition, 25/25, 25 planches regardées ; plan `comptines/3-differences/plan_video_03.json` ; rendu lancé à 20 h 20 (20 min 09) ; miniature `miniature_3_differences_03.jpg` (ferme, cochon bleu) + texte.
- **4 déc. 20 h 45 : vidéos 2 et 3 livrées** (`louloup-videos/3-differences/3_differences_video_02.mp4` et `_03.mp4`, 88 Mo chacune, 18 images clés + son vérifiés, miniatures + textes dans `TEXTES_YOUTUBE.md`). Règle d'Ivan (5 déc.) : elles sortent le jour de la Chanson seule et le jour de la Chanson + quiz → vidéo 2 jeudi 10 déc., vidéo 3 samedi 12 déc. (dans le dossier de la semaine : `J1_3_differences`, `J3_3_differences` ; ZIP envoyé).
- Livraison : les releases GitHub sont refusées dans les sessions cloud → envoyer la vidéo dans la conversation (+ copie compressée dans `louloup-videos/3-differences/`).

## Comptines terminées
- Dans l'espace : livrée le 1er déc. 2026 (publication du 3 au 9 déc.). Référence complète dans `comptines/espace/`.
- Chaîne : **logo choisi = 2 « Autocollant », bouche fermée** (`comptines/chaine/logos/expressions/logo_2_fermee.png`, 800×800, prêt pour YouTube). Bannières : 3 propositions dans ce style avec Louloup astronaute / plongeur / explorateur → `comptines/chaine/bannieres/planche_bannieres.jpg` ; **attente du choix d'Ivan (1, 2 ou 3)**. Jamais le Louloup au micro / costume du professeur.
- Test robot Kaggle : `comptines/test-robot` — échoué le 1er déc. (Hugging Face 429 « trop de requêtes » au téléchargement des modèles, lancé en même temps que Sous la mer). Pas relancé : la vraie demande Sous la mer a validé tout le robot. À supprimer lors d'une prochaine séance si Ivan est d'accord. Leçon : ne pas lancer 2 demandes Kaggle en même temps (limite Hugging Face sans jeton).

## Shorts espace refaits (livrés le 3 déc., 2 h)
- 8 Shorts v2 (`outils/montage/render_shorts_v2.py`) envoyés à Ivan dans la conversation + copie `louloup-videos/espace/shorts_v2/`. **En attente de son avis** ; Ivan remplace les Shorts programmés (3→9 déc.).
- Vidéos longues : on garde, rien à refaire.
- Quiz : débordement du texte corrigé dans `quiz_gfx.card_word` (à re-rendre).
- Ombres : nouveau concept (ombre + 3 choix) — maquette `comptines/espace/maquette_shorts/`, validé par Ivan le 2 déc. (« fais au mieux »).
- Reçus le 2 déc. : chanson, Louloup astronaute (la voix off reçue était celle de la JUNGLE → rangée dans dans-la-jungle/depot ; voix off espace reçue ensuite (prise 17:27:06 = celle de la référence)) (`comptines/espace/depot/`). Les 8 Shorts espace sont programmés (publication 3→9 déc.) : on les refait tous, Ivan les remplace.
- Kaggle : 7 clips Louloup astronaute finis le 3 déc. 1 h 50 (release res-espace_anim-202612030051) → `comptines/espace/anim/louloup/`, vérifiés.
- Quiz : nouveau concept « réponses en images » — maquette `comptines/espace/maquette_shorts/quiz_*.jpg`, validé par Ivan le 2 déc. (« fais au mieux »). Après validation : revoir les questions quiz des kits Noël et suivants (voix pas encore générées).

## Nouveau quiz (3 déc.)
- Noël : questions du quiz réécrites (couleur / qui fait / où est / combien, 3 choix en images) dans `comptines/noel/kit.md` + `theme.json`. Le rendu de ces nouveaux types (pastilles couleur, combien) est à coder avant le montage du 12 déc.
- Orchestre, météo, cuisine, maison : quiz à réécrire (avertissement en tête des kits).
- Sous la mer : quiz réécrit le 3 déc. (kit + theme.json, ancien gardé dans quiz_ancien) ; nouvelle voix off reçue le 3 déc. 7 h (91 s, transcription vérifiée : toutes les phrases OK → `comptines/sous-la-mer/transcription_voix_off.json` ; ancienne = voix_off_ancienne.mp3). Rendu couleur/combien à coder avant samedi.

## Lip-sync (3 déc.)
- v1 (`essai_lipsync_10s.mp4`) refusée (coins de bouche figés). v2 refusée (sauts visibles). v3 refusée (ralenti, bouche peu ouverte). v4 refusée (pas de O). v5 « mieux ». v9 VALIDÉE (`essai_lipsync_10s_v9.mp4`) : à utiliser au montage du samedi 5 déc. Essai IA LatentSync en cours sur Kaggle. Plan B si refus : outil IA de lip-sync sur Kaggle (LatentSync / LivePortrait).
- 3 déc. soir : gros plans SANS tenue refusés. Nouvelle méthode (accord d'Ivan) : le **modèle de base** (`modele_base_2026-11-28.mp4`) reçoit la bouche v9 (`outils/lipsync/modele_chante.py` → `poses/chante_*.mp4`), puis le robot Kaggle l'habille (run `chante_modele.json` : astronaute, 4 essais : 5 s, 5 s zoomé, 5 s suite, 10 s d'un coup). En attente du résultat Kaggle.
- Limite : la marionnette est un gros plan de face (Louloup à lunettes, sans tenue). Sur les clips en pied (petite tête, 3/4), la bouche fait ~15 px : à voir après validation.
