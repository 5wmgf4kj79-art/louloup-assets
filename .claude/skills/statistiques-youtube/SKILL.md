---
name: statistiques-youtube
description: Le premier lundi du mois (ou quand Ivan rapporte ses chiffres), relever en lecture seule les statistiques YouTube de la chaîne Louloup, les noter dans louloup-videos (privé), comparer au mois précédent et proposer UNE amélioration.
---

# Statistiques YouTube du mois (demande d'Ivan, 24 déc. 2026)

**Lis d'abord `REGLES.md`** (elle prime sur ce fichier).

## 1. Demander
Le premier lundi du mois : « Est-ce que je peux regarder les statistiques de ta chaîne ? » Pas de réponse = pas de relance avant le mois suivant. Rien relever sans son oui.

## 2. Relever (mois précédent complet)
- **Avec accès à son navigateur Edge** : uniquement les statistiques de YouTube Studio. Lecture seule : ne rien publier, modifier ni supprimer, n'ouvrir ni les commentaires ni les réglages, ne jamais se connecter à sa place. Fermer l'onglet à la fin.
- **Sans accès** (cas d'une conversation cloud) : le dire et lui donner le texte du point 4, dans un bloc copiable. Il rapporte le résultat.

Pour chaque vidéo publiée dans le mois, **longues et Shorts dans 2 tableaux** : vues, durée moyenne de visionnage, % regardé, taux de clic de la miniature, moment où les enfants décrochent. Chiffre absent = « non affiché », jamais inventé (pour les Shorts, YouTube peut montrer « regardée / passée » à la place du taux de clic).

## 3. Noter et conclure
- Chiffres dans `louloup-videos` (privé), branche `main` : `statistiques/AAAA-MM.md`. **Jamais un chiffre dans `louloup-assets` (public)** : ni mémoire, ni statut, ni journal, ni message de commit.
- Comparer au mois précédent (même type de vidéo ; premier mois : le dire). Donner 3 choses : ce qui marche, ce qui fait décrocher, **UNE** amélioration à tester.
- Trop peu de vues pour conclure (repère : moins de 100) : le dire, ne rien en déduire. Une vidéo sortie en fin de mois a eu moins de temps.
- Pour chaque décrochage, regarder la vidéo à ce moment-là et nommer le défaut (`REGLES.md`, règles 33 à 41). Ces chiffres servent à choisir le prochain défaut à traiter.
- Rien changer aux vidéos sans l'accord d'Ivan.

## 4. Texte à coller dans une conversation Claude normale
```
Aide-moi à relever les statistiques de ma chaîne YouTube « Chante et apprends avec Louloup » (@ChanteavecLouloup) pour le mois de [MOIS].

Si tu as accès à mon navigateur : va uniquement dans les statistiques de YouTube Studio (studio.youtube.com). Lecture seule : ne publie, ne modifie et ne supprime rien, n'ouvre ni les commentaires ni les réglages. Si je ne suis pas connecté, arrête-toi et dis-le-moi. Ferme l'onglet à la fin.
Si tu n'as pas accès à mon navigateur : dis-le et guide-moi, une étape à la fois, pour t'envoyer des captures d'écran.

Pour chaque vidéo publiée pendant ce mois, relève :
- titre et date de publication
- vues
- durée moyenne de visionnage
- pourcentage regardé
- taux de clic de la miniature
- moment où les spectateurs décrochent (minute:seconde, sur la courbe de rétention)

Fais 2 tableaux séparés : vidéos longues, puis Shorts. Si un chiffre n'est pas affiché, écris « non affiché ». N'invente rien et n'arrondis pas.
Termine par un seul bloc de texte à copier, avec les 2 tableaux, que je rapporterai à mon agent Louloup.
```
