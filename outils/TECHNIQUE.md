# Technique (pièges et réglages encore valables)

Pas de règles ici : elles sont dans `REGLES.md`. Origine et dates : `LECONS.md`.

## Clips de Louloup
- 7 clips maîtres Kling d'Ivan (`notebooks/maitres/`), réutilisés chaque semaine ; Kaggle ne fait que l'habiller. Ne jamais demander à Ivan de les refaire.
- `1_attente_coucou`, `2_montre`, `3_reflechit_pouce`, `4_applaudit_saute`, `5_chante`, `6_danse_marche`, `7_parle_ecoute` : 640×368, fond vert, 121 images, 24 i/s. Ils commencent et finissent sur la même pose : enchaîner des clips entiers. Images utiles 2 à 118, fondu de 3 images au raccord.
- Bouche qui bouge : `5_chante` 14→89 sans arrêt (choix par défaut) ; `7_parle_ecoute` 33→50 et 61→86, seulement si la phrase tient dedans. À revérifier sur une planche à chaque nouvelle tenue.
- Agrandir ×4 (Real-ESRGAN, `louloup_hd.py`), environ 5 min par clip sur 2 CPU. Poids `realesr-animevideov3.pth` à retélécharger à chaque session.
- Tenue avec chapeau : cadrage moyen centré plus haut. Tenue avec une lettre : jamais en miroir.
- N'animer Louloup qu'avec ses 7 clips (Wan 2.2 I2V abîme les yeux et les lunettes). LatentSync ne reconnaît pas son visage.

## Détourage
- Vert : `key=(g>150)&(g>r+60)&(g>b+60)`, retrait du vert sur les bords, alpha réduit de 2 px en plan proche. Magenta si le personnage est vert. Mains blanches, grises ou translucides : zone la plus fragile, la regarder en pleine taille.
- Fond chargé : rembg `isnet-anime`, puis GrabCut, puis retrait du sol et des petits objets.
- Miniatures : agrandir l'alpha avant le contour blanc, sinon effet « boîte » au bord.
- Personnage qui sort par le haut de son clip : caler le haut du clip sur le haut de l'écran.

## Son
- Voix isolée : demucs `--two-stems=vocals`. Elle peut être décalée d'environ 23 ms : mesurer. Synchro : `comptines/noel/montage/sync.py`, `seq3`, sur toute la chanson, phrases longues coupées en 2. **La table d'ouverture de la bouche (`op_chante.npy`) est à refaire pour la tenue de la semaine**, jamais recopiée.
- Quiz long : +4 dB si la voix off est plus basse que la chanson. Cible -16 LUFS, crêtes sous -1,5 dB.
- Whisper : `faster-whisper` `small`, audio en numpy float32 16 kHz, `word_timestamps=True`. Le .m4a de Suno contient les paroles minutées.

## Machine
- 2 rendus lourds au plus en même temps (2 CPU / 7 Go), `DIFF_K=1` pour les 3 différences si un autre rendu tourne. `np.ascontiguousarray` pour les alpha HD.
- ffmpeg dans une boucle : `-nostdin`. Jamais `| head` derrière une commande qui écrit un fichier. Attendre un rendu : `while kill -0 <pid>; do sleep 10; done`.
- Police Fredoka : `npm pack @fontsource/fredoka`, conversion en TTF, `~/.fonts`.

## Kaggle
- Lit la branche `main`. Une seule demande à la fois (sinon Hugging Face refuse). Durée vue pour le Nouvel An et Noël : 4 h 38 (7 clips + 16 animations), environ 2 h 15 pour 8 danses : tout mettre dans la même demande.
- Après avoir poussé une demande `runs/*.json`, ne rien pousser sur `main` pendant 1 minute.

## Plan de fête
- Danseurs du fond posés à y ≥ 845, zoom arrière ancré en bas (pieds jamais coupés).
