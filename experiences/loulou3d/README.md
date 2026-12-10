# Louloup en 3D (test du 10 déc. 2026)

Louloup construit et animé entièrement par du code dans Blender (aucun crédit vidéo IA) :
arrivée façon animateur télé, synchro labiale calée mot à mot sur `transcription_chanson.json`,
10 premières secondes de « Sous la mer ».

- `build.py` : modèle 3D + squelette + lumières + caméra → `loulou.blend`
- `anim.py` : animation (marche, bras écartés, masque, 3-2-1, plongeon, nage) + bouche + clignements
- `render_gpu.py` : rendu Cycles GPU 1920×1080 (Kaggle T4)
- `compose.py` : incrustation sur `decor_chanson.png` + musique → MP4
- Lancement : `runs/loulou3d-test_anim.json` → notebook `notebooks/louloup_3d_test.ipynb`
