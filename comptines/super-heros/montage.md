# Montage « Les super-héros » — tableau des temps (9 déc. 2026)

Débuts de ligne = sous-titres Suno (`paroles_suno.srt`, fiables) ; fins de voix = faster-whisper small (`transcriptions/transcription_chanson.json`).

## Chanson (`chanson.mp3`, 233,2 s, ~137 bpm en fin de morceau — le tempo de Suno accélère : 132 → 137 bpm)
| Section | Temps |
|---|---|
| Carton titre | 0 → 4,55 |
| Intro « Allô, allô… » / « Armure rouge et or… on s'envole ! » | 4,63 → 8,1 / 11,15 → 17,6 (instrumental 8,1 → 11,1 et 17,6 → 20,2 : Louloup danse) |
| Refrain 1 | 20,29 / 23,54 / 27,57 / 30,97 → 35,6 |
| Couplet 1 : guépard / lion | 38,35 → 52,8 / 52,8 → 66,6 |
| Couplet 2 : éléphant / aigle | 66,66 → 81,0 / 81,05 → 94,6 |
| Refrain 2 | 96,38 / 99,54 / 103,55 / 106,81 → 111,4 |
| Couplet 3 : kangourou / chat | 113,64 → 127,8 / 127,86 → 141,6 |
| Couplet 4 : chien / souris | 141,66 → 155,7 / 155,8 → 168,9 |
| Pont | 170,18 / 173,94 / 177,47 / 180,77 → 185,0 |
| Refrain final | 185,09 / 188,17 → 191,2 |
| Phrase du quiz | 192,12 → 200,1 |
| Instrumental final | 200,5 → 233,2 |

- Chanson seule : phrase du quiz retirée **CUT0 191,77 → CUT1 200,50** (20 temps détectés = 5 mesures, vérifié : battements réguliers à travers la coupe, plus de voix). Fin : défilé 8 × 1,2 s + Louloup applaudit 6,4 s, fondu 3,5 s. Durée **3:27,75**.
- Nouveau dans `render_chanson.py` : vitesse de chaque plan de Louloup calculée pour que la bouche bouge pendant toute la phrase (0,75 → 1,3) ; instrumentaux = `6_danse_marche` joué vers l'avant (plus d'aller-retour) ; fondu entre images voisines.
