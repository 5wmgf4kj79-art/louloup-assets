---
name: lipsync-louloup
description: Faire chanter/parler Louloup avec des lèvres synchronisées et FLUIDES (méthode validée pas à pas avec Ivan le 3 déc. 2026), à partir d'une vidéo Kling de Louloup qui parle + la voix (chanson séparée avec demucs ou voix off).
---
# Lip-sync de Louloup

## Ce qu'Ivan a refusé (ne jamais refaire)
1. **Bouche collée sur une tête fixe** (v1) : « les coins de la bouche ne bougent pas, ça saccade, c'est horrible ». Tout le bas du visage (coins, joues, menton) doit bouger ensemble.
2. **Sauter d'un endroit à l'autre de la vidéo Kling** (v2) : « trop coupé, on voit trop ».
3. **Ralentir pour lisser** (v3) : « on dirait du ralenti, il n'ouvre presque pas la bouche ». Il faut fluide ET vitesse normale ET bouche bien ouverte.
4. **Ignorer les voyelles** (v4) : « Loulou » doit faire une bouche en O ; les images existent dans la vidéo Kling.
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
5. **Trajet dans la vidéo Kling** (programmation dynamique, `trajet`) : on avance/recule en continu (quarts d'image), vitesse max 2,5, accélération pénalisée, + « raccords » seulement entre 2 images Kling quasi identiques (≤ 0,9 × l'écart naturel entre images voisines) : c'est ce qui permet d'atteindre vite une bouche fermée (images 0-13, 119-126, 229-240).
   - **Stabilisation** de la tête : la position des lunettes (`tete_position.json`) suit une trajectoire lissée (σ = 3 images) → aucun petit saut de position aux raccords.
6. **Rendu** : images intermédiaires par flot optique entre 2 images Kling voisines, SAUF si elles sont trop différentes (sinon dents « fantômes ») ; fond vert retiré (+ filigranes Kling coupés), posé sur le décor.

## Contrôles obligatoires avant d'envoyer
- Planche des bouches (crop sous le nez) sur les mots clés : O visible sur « Loulou », fermé dans les silences, pas de fantôme.
- Fluidité : écart moyen entre 2 images de sortie < écart de la vidéo Kling d'origine (Kling ≈ 10,5 moy / 31,8 max ; v8 ≈ 6,1 / 15,6).
- Synchro : corrélation ouverture / volume de la voix (`sync.py`, décalage 0-3 images) : v4 0,49 → v6 0,57 → v7 0,67 → v8 0,67 (0,61 sans décalage) (meilleur avec 1-2 images d'avance).

## Outils IA testés
- **LatentSync 1.5** (Apache 2.0, usage commercial OK) sur Kaggle : `notebooks/louloup_lipsync_ia.ipynb`. Le détecteur de visage humain (insightface) **ne trouve pas** le loup → on remplace le détecteur par nos repères (`ia/reperes_25fps.json`, échelle 5, masque `mask2`).
- **LivePortrait** : piloté par une vidéo (pas par la voix) ; mode animal basé sur X-Pose (licence probablement non commerciale, à vérifier) → pas pour une chaîne monétisée.
