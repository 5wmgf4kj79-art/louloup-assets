# Montage « Le Noël magique de Louloup » — tableau des temps (12 déc. 2026)

Débuts de ligne = sous-titres Suno (`paroles_suno.srt`) ; voix présente = voix isolée demucs (`transcriptions/env_db.npy`, -40 dB, 24 i/s) ; voix off = silences -40 dB + Whisper mot à mot (`transcriptions/vo_mots.json`, `vo_debut.json`).

## Chanson (`chanson.mp3`, 181,6 s, 129 bpm, temps de 0,4645 s : `transcriptions/beats.npy`)
| Section | Voix (demucs) |
|---|---|
| Carton titre | 0 → 3,9 |
| Intro parlée « Chut… c'est moi, Loulou ! » / « Écoute bien… réveiller tout ! » | 3,92 → 8,29 / 8,62 → 12,92 |
| Refrain 1 (Tourne, tourne / La magie… / La lune… / Cette nuit…) | 15,71 / 18,77 / 23,02 / 26,71 → 30,12 |
| Couplet 1 : bonhomme de neige / hibou | 30,59 → 37,9 / 38,09 → 45,5 |
| Couplet 2 : sapin / balai | 45,62 → 53,0 / 53,20 → 60,42 |
| Refrain 2 | 60,98 / 64,04 / 68,20 / 71,91 → 75,62 |
| Instrumental (15 s) | 75,62 → 90,62 |
| Couplet 3 : cadeau / chaudron | 90,68 → 97,8 / 97,92 → 105,3 |
| Couplet 4 : livre / baguette | 105,85 → 112,8 / 112,90 → 120,38 |
| Pont (vœu / tourne / danse / et maintenant… on chante) | 120,82 / 124,56 / 128,26 / 131,73 → 135,33 |
| Refrain final (Tourne, tourne / La magie…) | 135,71 / 138,67 → 142,46 |
| Phrase du quiz « Maintenant, petit malin… » | 142,79 → 151,12 |
| Instrumental final | 151,12 → 181,6 |

- Chanson seule : phrase du quiz retirée **CUT0 142,68 → CUT1 151,97** (20 temps = 5 mesures ; temps détectés 142,71 et 152,00, même décalage des deux côtés).
- Chanson + quiz : SONG_END = 151,97 (fin de la phrase du quiz). Musique de fond : instrumental final.

## Voix off (`voix_off.mp3`, 95,6 s) — phrases (silences -40 dB)
| Phrase | Temps |
|---|---|
| Coucou… le petit sorcier de Noël ! / Tu as bien chanté… ? | 0,00 → 3,65 / 3,91 → 6,01 |
| C'est l'heure du quiz ! / Ouvre grand tes yeux ! | 6,23 → 7,36 / 7,67 → 8,90 |
| Q1 couleur cadeau / Rouge ! Bravo ! | 9,24 → 10,57 / 10,92 → 12,19 |
| Q2 Où est le hibou ? / Le voilà ! Super ! | 12,56 → 13,31 / 13,68 → 15,17 |
| Q3 Combien de bonshommes de neige ? / Un, deux, trois ! / Trois bonshommes… Bien joué ! | 15,53 → 16,99 / 17,34 → 18,80 / 19,07 → 21,06 |
| Q4 couleur livre / Violet ! Génial ! | 21,45 → 23,29 / 23,59 → 25,08 |
| Q5 Où est le balai ? / Le voilà ! Bravo ! | 25,44 → 26,11 / 26,48 → 27,81 |
| Q6 Combien de baguettes ? / Un, deux ! / Deux baguettes ! Super ! | 28,23 → 29,59 / 29,95 → 30,75 / 30,94 → 32,57 |
| Q7 couleur sapin / Vert ! Bien joué ! | 32,94 → 34,30 / 34,62 → 35,95 |
| Q8 Où est le chaudron ? / Le voilà ! Génial ! | 36,31 → 37,07 / 37,40 → 38,91 |
| Bravo ! Tu es un champion ! / La semaine prochaine… musique… / À très bientôt ! | 39,10 → 41,12 / 41,35 → 44,01 / 44,30 → 45,06 |
| Coucou les amis ! / C'est l'heure du jeu Qui se cache ? / Regarde bien l'ombre (49,62) et devine qui c'est | 45,48 → 46,33 / 46,51 → 48,26 / 48,56 → 50,79 |
| Ombres Q / R : hibou 51,22–52,70 / 53,04–55,95 · cadeau 56,32–57,53 / 57,89–60,35 · balai 60,77–61,65 / 62,00–64,77 · sapin 65,18–67,29 / 67,63–70,56 · bonhomme 70,95–71,71 / 72,08–74,36 · baguette 74,75–75,29 / 75,62–78,69 · chaudron 79,09–80,51 / 80,87–83,75 · livre 84,14–85,79 / 86,08–88,90 | |
| Bravo… tout le monde ! / Tu es un vrai petit sorcier de Noël ! / À très bientôt avec Loulou ! | 89,17 → 91,34 / 91,56 → 93,60 / 93,90 → 95,21 |
