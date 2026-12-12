# Bouche greffée sur Louloup en tenue (V2 chanson sous la mer, 3 déc. 2026)

Remplace la synchro « bouche qui bouge au hasard » des clips Kaggle par une vraie synchro, avec les bouches du Louloup de la semaine.

1. `outils/montage/upscale_esrgan.py` : les 7 clips 640×368 → ×4 (Real-ESRGAN animevideov3, poids `realesr-animevideov3.pth` des releases GitHub xinntao/Real-ESRGAN v0.2.5.0, ~3 min/clip sur 4 CPU). Plus de flou en plan moyen.
2. `visage.py` : nez (tache noire) + pupilles + ouverture de la bouche (pixels rouges sous le nez) pour chaque image des 7 clips → `biblio.json`.
3. Corps des plans chantés = clips où la bouche est FERMÉE (1_attente_coucou, 2_montre, 6_danse_marche…), départ choisi pour éviter les bouches ouvertes et varier (`plans.json`). Greffer une bouche ouverte sur une bouche fermée = propre ; l'inverse laisse des traces.
4. `piste.py` : cible d'ouverture = `lipsync_fluide.cibles_precises` (méthode v9) sur la voix séparée par demucs ; chemin optimal parmi ~580 images donneuses (même angle de tête, suite naturelle du clip préférée) ; `greffe.greffer2` colle tout le museau (crème + bouche) de l'image donneuse, alignée sur pupilles + nez. Pas de greffe si le nez est mal repéré (tête qui tourne vite) ou si la bouche d'origine est déjà juste (fermée).
5. `render_chanson.py` lit la piste (`piste_bouche.mp4` + `.json`) pour les plans chantés.

## V4 (4 déc.) — à utiliser
`piste_v4.py` remplace `piste.py` : tête stabilisée (repères lissés par clip), greffe sur toutes les images, trajet image par image dans les donneuses (0 raccord). Corps choisis par `choisir_plans.py plans_v4.json` ; contrôle `planche_v4.py t0 t1 sortie.jpg [pas]`. Règles complètes : skill `lipsync-louloup`, section « Greffe sur Louloup en tenue ».
