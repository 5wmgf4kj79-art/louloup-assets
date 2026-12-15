---
name: lipsync-louloup
description: Faire chanter/parler Louloup avec des lèvres synchronisées et FLUIDES (méthode validée pas à pas avec Ivan le 3 déc. 2026), à partir d'une vidéo Kling de Louloup qui parle + la voix (chanson séparée avec demucs ou voix off).
---
# Lip-sync de Louloup

> **À retenir d'abord (4 déc.)** — Louloup EN TENUE (clips Kaggle, pas de vidéo Kling de face) : **méthode V10 validée = sa vraie bouche des clips `5_chante` / `7_parle_ecoute`, calée par `outils/lipsync/greffe/natif2.py`** (recette complète : skill `montage-louloup` § 4). Jamais de greffe sur ces clips. Mots en « ou / o » : bouche ronde tenue tout le mot (images rondes mesurées par tenue avec `forme_bouche.py` + planche). Là où la synchro est faible (corrélation < 0,5) : **faire danser Louloup ou faire la fête avec les animaux** au lieu de forcer les lèvres (conseil d'Ivan : « pas obligé que la synchro soit parfaite… fais-le danser, fais un zoom »).
> La méthode ci-dessous (`lipsync_fluide.py`) reste celle d'un gros plan Kling de face qui parle.

## Ce qu'Ivan a refusé (ne jamais refaire)
1. **Bouche collée sur une tête fixe** (v1) : « les coins de la bouche ne bougent pas, ça saccade, c'est horrible ». Tout le bas du visage (coins, joues, menton) doit bouger ensemble.
2. **Sauter d'un endroit à l'autre de la vidéo Kling** (v2) : « trop coupé, on voit trop ».
3. **Ralentir pour lisser** (v3) : « on dirait du ralenti, il n'ouvre presque pas la bouche ». Il faut fluide ET vitesse normale ET bouche bien ouverte.
4. **Ignorer les voyelles** (v4) : « Loulou » doit faire une bouche en O ; les images existent dans la vidéo Kling.
7. **Lèvres doublées / triplées, passages saccadés** (v8) : « le haut de la bouche est doublé, voire triplé… c'est horrible ». Cause : les images intermédiaires fabriquées en mélangeant 2 images Kling (flot optique) + trop de raccords. → **JAMAIS de fondu ni d'image fabriquée** : uniquement de vraies images Kling, positions entières, peu de raccords.
6. **Sons « è » (belle, mer, est) mal faits** (v7) : deviner les sons à partir des lettres ne marche pas en français (« belle » donnait une bouche ronde). → vrais phonèmes avec eSpeak.
5. **Bouche qui reste ouverte après le mot** (v6) : « dès que le mot finit, la bouche reste en haut trop longtemps ». La bouche doit se refermer dès que la voix retombe (pas à la fin du mot de whisper, souvent trop tardive) et vraiment se fermer dans les silences.
Validation toujours sur un **extrait de 10 s, vu de loin** (tête ≈ moitié de l'écran), puis Ivan juge.

## Méthode qui marche (v5-v6, `outils/lipsync/lipsync_fluide.py`)
1. **Source** : une vidéo Kling de 10 s, gros plan de Louloup face caméra qui parle (Ivan la génère : ~200 crédits). Une par tenue si besoin.
2. **Mesures par image Kling** (`comptines/louloup-bouches/`) :
   - `ouverture_v2.json` : aire / largeur / hauteur de l'intérieur de la bouche, mesurée sous le nez (nez trouvé avec une ouverture morphologique 21×21 pour ignorer les lunettes). **Vérifier à l'œil sur une planche** : la 1re mesure était fausse.
   - `yeux.json` : yeux fermés (clignements) → zones interdites pour ne pas rester les yeux fermés.
3. **Voix** :
   - chanson : séparer la voix avec demucs (`outils/lipsync/LISEZMOI.md` : modèle htdemucs depuis Hugging Face `anchor-flux/demucs-htdemucs`, empreinte 8726e21a vérifiée) ; voix off : le MP3 directement ;
   - mots + temps : `outils/montage/transcrire.py vocals.wav mots.json`.
4. **Cible d'ouverture image par image** (`cibles_precises`) :
   - chaque voyelle calée sur le **vrai pic de volume** de la voix dans le mot (pas répartie au hasard) ;
   - ouverture qui monte puis redescend en douceur (ease in / ease out), fermée entre les syllabes et sur m/b/p ;
   - **anticipation** : la bouche s'ouvre 1 image AVANT le son (règle des studios) ;
   - **fin réelle du mot** = quand la voix retombe sous 30 % du dernier pic → la bouche se ferme là ;
   - fermer coûte moins cher qu'ouvrir (pénalité forte si la bouche est plus ouverte que voulu) ;
   - **phonèmes français réels** avec eSpeak (`pip install espeakng-loader phonemizer-fork`, pas besoin d'apt) : « mer » = mɛʁ, « belle » = bɛl, « dansent » = dɑ̃s (1 syllabe). Classes : A (a, ɑ, an) grand ouvert étiré ; È (ɛ) ouvert étiré ; E (é) / I (i) étiré peu ouvert ; O (o, ɔ, on) rond ; OU (u) / Y (u français) petit rond ; EU (ø, œ) rond moyen ; Ə (le) petit neutre. Bouches rondes = images Kling 157-166, 188-195 ; m/b/p (phonème) = fermée.
5. **Trajet dans la vidéo Kling** (programmation dynamique, `trajet`) : on avance/recule image par image (positions ENTIÈRES, `PAS = 1`), vitesse −2…+2, accélération pénalisée, raccord coûteux (0,3), + « raccords » seulement entre 2 images Kling quasi identiques (≤ 0,9 × l'écart naturel entre images voisines) : c'est ce qui permet d'atteindre vite une bouche fermée (images 0-13, 119-126, 229-240).
   - **Stabilisation** de la tête : la position des lunettes (`tete_position.json`) suit une trajectoire lissée (σ = 3 images) → aucun petit saut de position aux raccords.
6. **Rendu** : uniquement des vraies images Kling (aucun fondu), stabilisées, fond vert retiré (+ filigranes Kling coupés), posées sur le décor. Seuil des raccords : 0,75 × l'écart naturel.

## Contrôles obligatoires avant d'envoyer
- Planche des bouches (crop sous le nez) sur les mots clés : O visible sur « Loulou », fermé dans les silences, pas de fantôme.
- Fluidité : écart moyen entre 2 images de sortie < écart de la vidéo Kling d'origine (Kling ≈ 10,5 moy / 31,8 max ; v9 ≈ 6,0 / 15,2).
- Synchro : corrélation ouverture / volume de la voix (`sync.py`, décalage 0-3 images) : v4 0,49 → v6 0,57 → v7 0,67 → v8 0,67 → v9 0,66 (meilleur avec 1-2 images d'avance).

## Outils IA testés
- **LatentSync 1.5** (Apache 2.0, usage commercial OK) sur Kaggle : `notebooks/louloup_lipsync_ia.ipynb`. Le détecteur de visage humain (insightface) **ne trouve pas** le loup → on remplace le détecteur par nos repères (`ia/reperes_25fps.json`, échelle 5, masque `mask2`).
- **LivePortrait** : piloté par une vidéo (pas par la voix) ; mode animal basé sur X-Pose (licence probablement non commerciale, à vérifier) → pas pour une chaîne monétisée.

- Contrôle anti-fantôme : planche des bouches EN GROS PLAN (crop 300×240 sous le nez) sur 2 passages, y compris dans les silences : aucun trait de lèvre doublé.

## Dans un montage
`from lipsync_fluide import Tete, poser` : `T = Tete(kling, ouverture_v2.json, vocals.wav, mots.json, t0, t1)` calcule tout une fois ; `im, al = T.tete(i)` donne l'image i ; `poser(fond, im, al, echelle, cx, bas)` la pose où on veut (on peut faire glisser cx, zoomer avec l'échelle, rebondir avec bas). Exemple complet : `outils/lipsync/test_espace.py`. Le décor doit être en 1920×1080 (redimensionner sinon).

## Greffe sur Louloup en tenue (clips Kaggle en pied) — chanson « Sous la mer », V2 → V4 (3-4 déc.)
Quand il n'y a pas de vidéo Kling de face dans la tenue : on garde le corps des clips Kaggle (agrandis ×4 Real-ESRGAN) et on **greffe le bas du museau** d'une autre image du même Louloup en tenue, choisie selon la voix. Scripts : `outils/lipsync/greffe/` (`piste_v4.py`, `greffe.py`, `choisir_plans.py`, `planche_v4.py`, `transcrire_marqueurs.py`).
Ce qu'Ivan a refusé en route (ne pas refaire) :
- V2 « catastrophique au début, la bouche s'efface, pas synchro » : temps des mots Whisper faux jusqu'à 0,5 s, images non greffées au milieu d'images greffées, pupilles qui tremblent.
- V3 « la bouche s'efface ou apparaît bizarrement » : ~200 sauts entre bouches donneuses différentes, greffe sautée aux clignements / quand la bouche d'origine était déjà fermée.
Règles (V4) :
1. **Marqueurs de phrases** d'abord : Whisper avec les vraies paroles en invite (`initial_prompt`), sur la voix séparée ET sur la chanson, alignés mot à mot sur les paroles (`transcrire_marqueurs.py` → `marqueurs_phrases.json`). Les plans et les sous-titres sont calés dessus.
2. **Corps** : morceaux de clips bouche fermée où TOUTES les images sont greffables (tête de face, nez stable) : `choisir_plans.py`. Pas de clips avec la main près du museau (3, 4) comme donneuses.
3. **Tête stabilisée** : nez lissé (σ = 1 image), écart des yeux / angle / pose lissés (σ = 3) ; alignement nez + échelle + angle lissés (jamais les pupilles image par image).
4. **Greffer TOUTES les images** des plans chantés (même bouche fermée, même clignement) : sinon la bouche « s'efface ».
5. **Trajet comme v9** : dans les images donneuses on avance/recule de −2 à +2 images, raccord seulement entre bouches quasi identiques (≤ 0,9 × écart naturel) : V4 = 0 raccord, corrélation ouverture/voix 0,96.
6. Contrôle : planche des bouches avec le mot chanté sous chaque image (intro, avant chaque personnage, fin), puis planche de la vidéo finale.

### V5 (4 déc.) — quand la greffe ne va pas
- V4 refusée au début : « la bouche est horrible » sur les plans où la tête est de 3/4 (bouche greffée décalée sur le côté, largeur qui change entre bouche fermée large et bouche ouverte petite).
- Solution validée pour le début : **vraie bouche du clip** (5_chante, 7_parle_ecoute), vitesse constante par plan, départ/vitesse choisis selon la voix (`natif.py`). Synchro moins précise (corrélation 0,4-0,7) mais aucune bouche collée. Ivan : « pas obligé d'avoir une synchro parfaite ».
- Jamais de vitesse qui change d'une image à l'autre (0,5× puis 2×) : ça saccade.
- V6 (4 déc., Ivan : « mieux… améliore encore la synchro ») : `natif2.py` = vitesse qui change DOUCEMENT (accélération ≤ 1/8 d'image par image, 0,75×-1,5×, positions arrondies, pas de fondu) + cible avancée d'1 image (voix demucs en retard de 23 ms). Corrélation bouche/voix 0,55-0,85 (contre 0,42-0,74 à vitesse constante).
- **V8 → V10 (4 déc., VALIDÉE)** : V8 bouche ronde sur glouglou + titre en fondu ; V9 bouche ronde **tenue** sur « Loulou » et tout « plongeon » (zones = mots ronds, seules images rondes permises, vitesse jusqu'à 0,375× seulement là, 2e plan sur le même clip en miroir) ; V10 = V9 + plans de danse / fête là où la synchro était faible. Ivan : « j'adore la V10… tu gardes bien le skill ».
- **14 déc. (Noël)** : la vitesse constante (`seq2`) au début de la chanson = synchro jugée à retravailler par Ivan. Refait avec `comptines/noel/montage/sync.py` → `seq3` (même méthode V10 en programmation dynamique : ouverture de la bouche de `5_chante` notée à l'œil image par image, vitesse 0,75×-1,5×, bouche fermée dans les pauses, ronde tenue sur « Loulou »). À réutiliser pour les phrases du début des prochaines chansons (noter l'ouverture du clip de la semaine sur une planche). **Validé par Ivan le 15 déc. : « vraiment parfait, bravo ».**
