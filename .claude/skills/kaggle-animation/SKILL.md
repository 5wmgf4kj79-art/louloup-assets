---
name: kaggle-animation
description: Lancer les animations Louloup sur Kaggle (GPU gratuit) via le robot GitHub dès que Louloup en tenue et les 8 personnages sont déposés, puis suivre et récupérer les résultats.
---

# Animations sur Kaggle (via le robot GitHub)

**Lis d'abord `REGLES.md`** (elle prime sur ce fichier).

Kaggle = GPU T4 gratuit, **30 h par semaine, remis à zéro le samedi à 1 h**. Une comptine ≈ 7 h (vu à Noël et au Nouvel An : 4 h 38 pour 7 clips + 16 animations, puis environ 2 h 15 pour 8 danses) : tout mettre dans la même demande. Les lancements en arrière-plan peuvent attendre des heures en file : **lancer dès que les fichiers sont là**, ne pas attendre samedi.

## Quand lancer
Dans `comptines/<theme>/depot/` : `louloup.png` + les 8 personnages `1_*.png`…`8_*.png` présents, et pas déjà de demande en cours ou finie pour ce thème (`runs/en_cours/`, `runs/fini/`).

## Comment ça marche
1. Tu crées un fichier `runs/<theme>_anim.json` puis commit + push :
   ```json
   {"notebook": "notebooks/louloup_semaine.ipynb", "slug": "louloup-<theme>", "title": "louloup-<theme>",
    "params": {"COMPTINE": "<theme>"}}
   ```
2. Le workflow `.github/workflows/kaggle.yml` envoie le notebook à Kaggle (`kaggle kernels push`, secret `KAGGLE_API_TOKEN`, utilisateur `navi1492`) et écrit `runs/en_cours/<theme>_anim.json`.
3. `.github/workflows/kaggle-suivi.yml` (toutes les 30 min en théorie, mais le cron de GitHub passe rarement : le lancer à la main en workflow_dispatch toutes les 10 min) regarde l'état ; quand c'est fini il publie la sortie en **release GitHub** `res-<slug>` et déplace la demande dans `runs/fini/`.
4. La release s'appelle `res-<theme>_anim-<date>` ; tu la télécharges via l'API REST GitHub (`curl -L` sur l'URL de l'asset ; `gh release` en GraphQL ne marche pas ici), tu décompresses dans `comptines/<theme>/anim/` : `louloup/<clip>.mp4` (7 clips fond vert 640×368, 121 images) et `personnages/<n>.mp4` (768×432, 81 images à 16 i/s, boucle parfaite).

## Le notebook
- `notebooks/louloup_semaine.ipynb` = habillage de Louloup (Wan Animate 2 distillé int8, ComfyUI, `--lowvram --reserve-vram 1`, 640×368, length 121, cache_device cpu) **+** animation des 8 personnages (Wan 2.2 I2V A14B GGUF Q4_K_M + LoRA lightx2v 4 étapes, WanFirstLastFrameToVideo avec la même image au début et à la fin = boucle parfaite, 768×432, 81 images). Il lit les images depuis ce dépôt public (`comptines/<theme>/depot/`) et les actions depuis `comptines/<theme>/theme.json`.
- Paramètres possibles dans la demande : `COMPTINE`, `FAIRE_LOULOUP` (true/false), `FAIRE_PERSOS` (true/false), `SEULEMENT` (liste de personnages). Exemple : relancer un seul personnage raté.
- Il lit `comptines/<theme>/theme.json` : `personnages` (noms des fichiers), `actions` (anglais), `tenue_en` (description anglaise de la tenue de Louloup).
- Les 7 clips maîtres sont dans `notebooks/maitres/`.

## Si ça bloque
- En file d'attente > 12 h : **relancer soi-même** la demande (workflow kaggle-lancer en workflow_dispatch avec run_file).
- **2 essais au plus** par demande, en attente ou en erreur : noter chaque essai et le message d'erreur exact dans `STATUT.md`. Après 2 échecs, arrêter et prévenir Ivan (règle 5) avec le message d'erreur. Une demande en erreur rangée dans `runs/fini/` n'est PAS finie : lire l'ETAT dans le titre de la release.
- Erreur mémoire GPU : garder `--lowvram`, 640×368, cache_device cpu.
- Fond néon / clip trop court : prompts 604/605 neutres, length 121.
- ComfyUI tué par l'arrêt d'une cellule : le lancer avec `start_new_session=True`.

## Après
Mettre à jour `STATUT.md` (lancé à …, fini à …, résultats dans `comptines/<theme>/anim/`). Vérifier quelques images de chaque clip (planche) avant le montage : bon personnage, boucle sans saut, fond vert propre, et en pleine taille : visage entier, mains et pieds de la bonne couleur. **Bouche de l'ami fermée du début à la fin (règle 40)** et rien de détaché (règle 41), sinon l'action est ratée. Action ratée : la refaire une fois (`SEULEMENT`), sinon prendre sa danse (règle 21).
