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

## Voix off (`voix_off.mp3`, 99,6 s) — coupes dans les silences (-40 dB)
| Phrase | Temps |
|---|---|
| Coucou… rouge et or ! / Tu as bien chanté… ? | 0,00 → 3,85 / 3,95 → 6,35 |
| Alors maintenant, c'est l'heure du quiz ! (« c'est » 7,66 ; coupe Shorts 7,62) | 6,55 → 8,88 |
| Ouvre grand tes oreilles ! | 9,00 → 10,50 |
| Q/R guépard · lion · éléphant · aigle | 10,80–12,20 / 12,40–14,98 · 15,28–17,00 / 17,20–19,48 · 19,80–20,85 / 21,10–24,08 · 24,35–26,08 / 26,30–28,38 |
| Q/R chat · kangourou · souris · chien | 28,68–29,60 / 29,92–32,38 · 32,68–33,82 / 34,12–36,95 · 37,24–38,24 / 38,50–41,38 · 41,62–44,52 (sans l'annonce : 43,12) / 44,80–47,06 |
| Bravo… / La semaine prochaine… Noël… À très bientôt ! (seul : 52,98) | 47,30 → 49,80 / 50,03 → 53,80 |
| Coucou… c'est l'heure du jeu… (« c'est » 55,22) / Regarde bien l'ombre… | 54,15 → 56,96 / 57,17 → 59,42 |
| Ombres Q/R : chat 59,75–61,43 / 61,70–63,85 · aigle 64,11–65,47 / 65,76–68,35 · guépard 68,63–69,66 / 69,94–72,25 · souris 72,51–74,72 / 74,95–76,94 · lion 77,22–78,14 / 78,42–80,94 · chien 81,12–81,76 / 82,04–84,31 · éléphant 84,63–86,24 / 86,49–88,77 · kangourou 89,04–91,03 / 91,28–93,79 | |
| Bravo… / Tu es un vrai super-héros ! À très bientôt avec Loulou ! (seul : 98,10) | 93,95 → 96,07 / 96,18 → 99,40 |

- Chanson + quiz : `SONG_END = 200,50` ; phrase du quiz (voix 192,0 → 200,1) : 5_chante calé sur la voix isolée (demucs). Musique de fond : boucle **203,99 → 218,46** (8 mesures + 0,5 s).
- Louloup **sans miroir** dans le quiz et le jeu (sinon le « LL » se lit à l'envers) ; pendant le compte à rebours, `1_attente_coucou` au lieu de `2_montre` (qui montrerait le bord de l'écran).
- Sous-titres : « Louloup » avec p à l'écran (corrigé le 10 déc. aussi dans la Chanson seule).
