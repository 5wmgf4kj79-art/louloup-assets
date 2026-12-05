# Montage « Sous la mer » — tableau des temps (5 déc. 2026)

Transcriptions : faster-whisper small + `paroles_suno.srt` (temps de début de ligne de Suno, fiables) + silences ffmpeg (-45 dB).

## Chanson (`chanson.mp3`, 148,0 s, ~150 bpm, mesure 1,6 s)
| Section | Temps |
|---|---|
| Carton titre | 0 → 1,30 |
| Intro « Glouglou… » / « Mets ton masque… plongeon ! » | 1,30 → 3,90 → 7,2 (puis instrumental → 8,05) |
| Refrain 1 (4 lignes) | 8,05 / 11,10 / 14,00 / 16,85 → 20,40 |
| Couplet 1 : poisson-clown / pieuvre | 20,40 → 27,06 / 27,06 → 33,19 |
| Couplet 2 : baleine / crabe | 33,19 → 39,68 / 39,68 → 46,26 |
| Refrain 2 | 46,26 / 49,17 / 51,98 / 54,77 → 58,4 |
| Couplet 3 : tortue / méduse | 58,60 → 64,77 / 64,77 → 70,90 |
| Couplet 4 : étoile de mer / dauphin | 70,90 → 77,56 / 77,56 → 83,90 |
| Pont | 83,90 / 87,18 / 90,21 / 93,01 → 96,6 |
| Refrain final | 96,60 / 99,59 |
| Phrase du quiz « Maintenant, petit malin… à la fin ! » | 102,30 / 105,27 → 107,98 |
| Instrumental final (pas de voix) | 108 → 147 |

- Chanson seule : phrase du quiz retirée = **CUT0 102,15 → CUT1 108,55** (6,4 s = 4 mesures, le rythme reste calé), fondu 0,25 s. Fin : défilé 8 × 1,2 s + Louloup applaudit 6,4 s (clip joué une fois vers l'avant), fondu de la musique. Durée 118,15 s.
- Chanson + quiz : `SONG_END = 108,55`.
- Musique de fond (quiz, jeu, Shorts) : boucle **110,15 → 123,45** (8 mesures + 0,5 s de fondu), volume 0,22.

## Voix off (`voix_off.mp3`, 89,4 s) — coupes dans les silences
| Phrase | Temps |
|---|---|
| Coucou… / Tu as bien chanté sous la mer ? | 0,00 → 4,15 |
| Alors maintenant, c'est l'heure du quiz ! (« c'est » à 5,30 ; coupe Shorts 5,10) | 4,20 → 6,40 |
| Ouvre grand tes oreilles ! | 6,45 → 8,10 |
| Q1 poisson-clown / R | 8,20 → 9,75 / 9,85 → 11,75 |
| Q2 Sploutch / R pieuvre | 11,85 → 13,70 / 13,80 → 16,40 |
| Q3 baleine / R chante | 16,50 → 17,62 / 17,72 → 19,50 |
| Q4 Clic clac clic / R crabe | 19,60 → 21,55 / 21,66 → 23,35 |
| Q5 tortue / R tranquille | 23,45 → 24,65 / 24,75 → 26,75 |
| Q6 méduse / R danse (+ « Bravo ! ») | 26,85 → 28,00 / 28,10 → 30,25 |
| Q7 étoile de mer / R câline | 30,40 → 31,85 / 31,95 → 33,90 |
| Q8 « Et la dernière question, qui fait Hi hi hi ? » (sans l'annonce : 35,18) / R dauphin | 33,95 → 36,80 / 36,85 → 38,65 |
| Bravo ! Tu as répondu… | 38,70 → 41,45 |
| La semaine prochaine, on prépare Noël… / À très bientôt ! (seul : 44,55) | 41,50 → 45,65 |
| Coucou… c'est l'heure du jeu Qui se cache ? (« c'est » : 46,76) | 45,75 → 48,65 |
| Regarde bien l'ombre… | 48,70 → 51,05 |
| Ombres (question / réponse) : crabe 51,15–52,90 / 52,95–55,15 · baleine 55,20–56,70 / 56,75–59,35 · poisson-clown 59,45–60,60 / 60,65–63,10 · pieuvre 63,20–65,60 / 65,65–67,90 · étoile 67,95–69,00 / 69,05–71,85 · tortue 71,90–72,70 / 72,75–75,10 · méduse 75,15–76,80 / 76,85–79,25 · dauphin 79,35–81,45 / 81,55–83,48 | |
| Bravo ! Tu as trouvé tout le monde ! | 83,50 → 85,70 |
| Champion de la mer ! À très bientôt avec Loulou ! (seul : 87,65) | 85,72 → 89,30 |

## Nouveautés de la semaine
- Personnages sur fond vert (tortue sur magenta) : détourage chroma doux (`chroma.py`), couplets = personnage animé incrusté sur le décor flouté (`chars.py`), cartes du quiz = personnage détouré sur le décor de la chanson.
- Cartes mots trop longues (« elle marche de côté ») : passent sur 2 lignes.
