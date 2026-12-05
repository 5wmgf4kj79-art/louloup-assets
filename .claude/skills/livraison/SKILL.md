---
name: livraison
description: Livrer les vidéos Louloup finies (dépôt privé louloup-videos, dossier du PC d'Ivan), notifier Ivan, nettoyer, et mettre à jour LECONS.md et STATUT.md.
---

# Livraison

1. **Dépôt privé** `5wmgf4kj79-art/louloup-videos` : créer une release `semaine-<theme>` (`gh release create … --repo 5wmgf4kj79-art/louloup-videos`) et y joindre les 11 vidéos `J1_…` à `J7_…`, les 11 miniatures et `TEXTES_YOUTUBE.md`. Jamais dans le dépôt public. Commit aussi `TEXTES_YOUTUBE.md` dans `louloup-videos/<theme>/`. **Si la création de release est refusée (403, sessions planifiées)** : commit + push des 23 fichiers dans le dossier `louloup-videos/<theme>/` (chaque fichier < 100 Mo), c'est ce qui a été fait pour Sous la mer.
2. **PC d'Ivan** : quand son PC est allumé, une tâche locale copie la release dans `Bureau/Chante avec Louloup/Louloup <thème>/2_videos_pretes/` (nouvel essai toutes les 2 h). Si tu as accès à son ordinateur dans la session, copie directement.
3. **Notification à Ivan** (courte) : « Les 11 vidéos <thème> sont prêtes ✅ » + où les trouver + ce qu'il doit vérifier en priorité (tes doutes) + la date de la 1re publication (J1 = jeudi suivant).
4. **Nettoyage** : une fois le montage livré, supprimer les gros fichiers d'entrée du dépôt **public** (`comptines/<theme>/depot/*.mp3`, images) — ce sont des copies, Ivan garde ses originaux. Garder `paroles.txt`, `theme.json`, `montage.md`, transcriptions, détourages. Supprimer la release de la semaine précédente dans `louloup-videos` une fois sa dernière vidéo publiée (mercredi).
5. **Mémoire** : ajouter une ligne datée au Journal de `LECONS.md` (ce qui a été fait, ce qui a posé problème, ce qu'Ivan a corrigé). Si tu as amélioré un script de façon générique, le remonter dans `outils/montage/`. Mettre `STATUT.md` à jour (semaine livrée, prochaine étape).
6. Commit + push du dépôt public (sans vidéos).
