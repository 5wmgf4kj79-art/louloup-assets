"""Miniatures des 4 Shorts quiz SUPER-HÉROS refaits le 12 déc. (nouveau quiz en 3 images : les 2 personnages de chaque Short).
Même style que les miniatures validées (comptines/super-heros/scripts/miniatures.py, format Sous la mer).
Usage : (env de super-heros/scripts/env.sh) python3 miniatures_quiz_sh.py dossier_sortie"""
import sys, os
sys.path.insert(0, '/home/user/louloup-assets/comptines/super-heros/scripts')
import miniatures as M
PAIRES = [('3_elephant', '1_guepard'), ('4_aigle', '8_souris'), ('5_kangourou', '6_chat'), ('2_lion', '7_chien')]   # = Shorts quiz 1 → 4
POSES = [('2_montre', 75), ('1_attente_coucou', 60), ('1_attente_coucou', 95), ('7_parle_ecoute', 60)]
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for k, pair in enumerate(PAIRES):
    im = M.rays(1080, 1920, *M.COLS[k], cy=900)
    M.T(im, (540, 170), 'Le quiz', 130); M.T(im, (540, 320), 'de Louloup', 130)
    for j, n in enumerate(pair): M.put(im, M.card(n, 440, 400), 290 + j * 500, 680)
    M.qmark(im, 540, 950, 170)
    L = M.fit(M.lou(*POSES[k]), 820, 820); M.put(im, M.outline(L, 10), 540, 1920 - L.height / 2 - 30)
    im.convert('RGB').save(f'{out}/miniature_short_quiz_{k + 1}.jpg', quality=92)
print('ok')
