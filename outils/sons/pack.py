"""Pack de bruitages de base (extraits de 4 s, volume égalisé) → bibliotheque/<theme>/<nom>.mp3
Choisis d'après les titres de BigSoundBank (licence libre type CC0). Relancer = ne refait que les manquants."""
import os, sys, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extrait as E
PACK = {
 'ferme': {'vache': '0546', 'poule': '0453', 'coq': '0283', 'poussin': '0672', 'cochon': '1658', 'mouton': '2343', 'chevre': '0279',
           'cheval': '0284', 'cheval_galop': '0611', 'ane': '1549', 'canard': '0276', 'tracteur': '0499'},
 'maison_animaux': {'chien': '2954', 'chat': '1890', 'chat_ronron': '0436', 'grenouille': '0819', 'oiseaux': '0222', 'grillon': '1020', 'cigale': '3002', 'pigeon_envol': '0840'},
 'meteo': {'pluie': '1290', 'pluie_terrasse': '1019', 'orage': '0820', 'tonnerre_pluie': '1296', 'pas_neige': '0208', 'vagues': '0698', 'mer_mouettes': '0267'},
 'maison': {'reveil': '1373', 'aspirateur': '0722', 'bouilloire': '0660', 'machine_a_laver': '0423', 'porte_grince': '3205', 'toc_toc': '0095',
            'sonnette': '2365', 'telephone': '0253', 'ronflement': '1810', 'baillement': '1406', 'horloge_tictac': '1567', 'robinet': '0042', 'douche': '0171'},
 'cuisine': {'grille_pain': '0055', 'micro_ondes_ding': '1631', 'friture': '0143', 'couper_pain': '1247', 'croquer_pomme': '1113', 'croquer_carotte': '1594',
             'pop_corn': '0413', 'bouchon': '0211'},
 'musique': {'tambour_roulement': '2402', 'triangle': '1687', 'maracas': '2527', 'tambourin': '0463', 'cymbale': '2311', 'gong': '1482',
             'guitare': '1563', 'violon': '1559', 'boite_a_musique': '1867', 'cloche_eglise': '0830'},
 'vehicules': {'helicoptere': '0263', 'avion': '3004', 'train': '1062', 'train_vapeur': '3016', 'klaxon': '0258', 'moto': '0281',
               'ambulance': '2031', 'sirene': '2731', 'sonnette_velo': '0974', 'corne_bateau': '0261'},
 'eau': {'bulles': '0150', 'bulles_eclatent': '1074', 'plouf': '1519', 'petit_plouf': '1529'},
 'rigolo': {'boing': '2277', 'ballon_eclate': '0551', 'gonfler_ballon': '1129', 'whoosh': '1796', 'fermeture_eclair': '0014', 'feux_artifice': '0831',
            'rires_enfants': '1660', 'applaudissements': '2363', 'bisou': '2196', 'rot': '1708', 'papier_dechire': '0018'},
}
BIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bibliotheque')
if __name__ == '__main__':
    tmp = '/tmp/_son.mp3'; lignes = []
    for th, d in PACK.items():
        os.makedirs(f'{BIB}/{th}', exist_ok=True)
        for nom, num in d.items():
            out = f'{BIB}/{th}/{nom}.mp3'
            if not os.path.exists(out):
                subprocess.run(['curl', '-sL', '-m', '120', f'https://bigsoundbank.com/UPLOAD/mp3/{num}.mp3', '-o', tmp])
                a = E.extrait(tmp, 4.0).astype(np.float32)
                subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(E.SR), '-ac', '1', '-i', '-', '-b:a', '96k', out], input=a.tobytes())
            lignes.append(f'| {th} | {nom} | {num} |')
            print(th, nom, flush=True)
    open(f'{BIB}/INDEX.md', 'w').write('# Bruitages (extraits 4 s, BigSoundBank, licence libre type CC0)\n\nTout autre son : `catalogue_bigsoundbank.json` (3 504 sons) + `chercher_son.py prendre <n°> <nom>`.\n\n| Thème | Nom | N° BigSoundBank |\n|---|---|---|\n' + '\n'.join(lignes) + '\n')
