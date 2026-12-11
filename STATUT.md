# Statut des comptines

Chaque thème a son dossier `comptines/<theme>/` avec `kit.md` (textes à coller pour Ivan), `theme.json`, `paroles.txt` et `depot/` (fichiers d'Ivan).
Ivan peut préparer plusieurs thèmes d'avance (ex. les 6 tenues de Louloup en une fois) : l'agent traite chaque dossier dès qu'il est complet.

| Thème (dossier) | Production | Publication | Kit | Fichiers d'Ivan | Kaggle | Montage |
|---|---|---|---|---|---|---|
| sous-la-mer | sam. 5 déc. | 10 → 16 déc. | prêt | complet (12/12) | fini (2 déc., release res-sous-la-mer_anim-202612020008, vérifié : 7 clips + 8 personnages OK) → `comptines/sous-la-mer/anim/` | **livré (5 déc.)** → dépôt privé `louloup-videos/sous-la-mer/`, contrôle qualité passé |
| super-heros | sam. 12 déc. | 17 → 23 déc. | prêt (5 déc.) | complet 12/12 (6 déc. ; décors : toit = chanson + quiz, rue = ombres ; chanson 3:53 dont 35 s d'outro, paroles minutées dans `paroles_suno.srt` ; voix off 99,6 s vérifiée, tout y est) | fini le 8 déc. 23 h 30 UTC (release res-super-heros_anim-202612082330) → `comptines/super-heros/anim/`, vérifié par planche : 7 clips de Louloup OK, 6 personnages OK ; **souris** (yeux fermés sous le masque ~2 s) et **kangourou** (le K devient X pendant le coup de poing) retouchés (release res-super-heros_retouche-202612090033) : K toujours lisible, souris yeux ouverts presque tout le temps (2 clignements courts) → **animations complètes, prêtes pour le montage** (anciennes versions dans `anim/personnages/v1/`) | **en cours** : J1 Chanson seule montée le 9 déc. (3:28, contrôle qualité fait), envoyée à Ivan (« très bien »). 9 déc. : Ivan demande **une 2e action par animal** + **nouvelles animations de Louloup** (envol, danse, pose de héros) pour l'intro et les passages musicaux → faites sur Kaggle (release res-super-heros_extras-202612091121, `anim/personnages/*_b.mp4` + `anim/louloup_extras/`), vérifiées par planche ; J1 Chanson seule v2 (intro avec les animations Wan de Louloup) **refusée** (« horrible », yeux bizarres) → v3 façon Sous la mer (intro : Louloup parle / danse + les amis sur « 3, 2, 1 » ; couplets : action 1 / action 2) mais retouche des clignements **refusée** → v4 (Louloup d'origine) : liseré vert, têtes coupées, synchro « horrible » → v5 « presque bien » sauf synchro du début → **v6 validée le 10 déc.** → **livré le 10 déc.** : 11 vidéos + 11 miniatures + `TEXTES_YOUTUBE.md` dans le dépôt privé `louloup-videos/super-heros/` (contrôle qualité fait : planches quiz / réponses / jeu / Shorts, voix transcrite, lèvres, durées : chanson 3:28, quiz 5:54, jeu 2:07, Shorts 36-40 s). **11 déc. : nouvelle version livrée** (mêmes noms de fichiers, mêmes durées) : Chanson seule au nouveau style (intro v9 validée « nickel », reste de la chanson pas encore vu par Ivan) + Louloup net (×4 Real-ESRGAN) dans les 11 vidéos ; contrôle qualité fait (planches, lèvres, durées) |
| noel | sam. 19 déc. | 24 → 30 déc. | prêt | en attente (0/12 au 9 déc.) | — | — |
| orchestre | sam. 26 déc. | 31 déc. → 6 janv. | prêt | en attente (0/12 au 9 déc.) | — | — |
| meteo | sam. 2 janv. | 7 → 13 janv. | prêt | en attente (0/12 au 9 déc.) | — | — |
| cuisine | sam. 9 janv. | 14 → 20 janv. | prêt | en attente (0/12 au 9 déc.) | — | — |
| maison | sam. 16 janv. | 21 → 27 janv. | prêt | en attente (0/12 au 9 déc.) | — | — |

Légende Kaggle : — / lancé (date) / fini (release) / à relancer. Montage : — / en cours / livré (date).

## À faire
- Avant de donner les kits orchestre, météo, cuisine, maison : retravailler les paroles avec plus d'imagination (consigne d'Ivan du 6 déc.).

## Questions pour Ivan
- Sous la mer : maquette des personnages incrustés sur le décor pendant les couplets, en attente de son avis.

## Comptines terminées
- Sous la mer : livrée le 5 déc. 2026 (publication du jeu. 10 au mer. 16 déc.). Vidéos dans le dépôt privé `louloup-videos/sous-la-mer/` (pas de release : création refusée pour cette session). Fichiers d'Ivan laissés dans `depot/` (pas supprimés). Scripts de la semaine : `comptines/sous-la-mer/scripts/`.
- Dans l'espace : livrée le 1er déc. 2026 (publication du 3 au 9 déc.). Référence complète dans `comptines/espace/`.
- Test robot Kaggle : `comptines/test-robot` — échoué le 1er déc. (Hugging Face 429 « trop de requêtes » au téléchargement des modèles, lancé en même temps que Sous la mer). Pas relancé : la vraie demande Sous la mer a validé tout le robot. À supprimer lors d'une prochaine séance si Ivan est d'accord. Leçon : ne pas lancer 2 demandes Kaggle en même temps (limite Hugging Face sans jeton).
